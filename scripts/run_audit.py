#!/usr/bin/env python3
"""Run all automated checks and write reports/AUDIT_CHECKS.md.

Usage:
    python3 scripts/run_audit.py [--engine-dir /tmp/opencode/RecoilEngine]
                                 [--mkdocs /path/to/mkdocs]
"""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(name: str, cmd: list[str], cwd: Path = ROOT, timeout: int = 300) -> dict:
    start = time.time()
    try:
        res = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)
        rc = res.returncode
        out = (res.stdout + "\n" + res.stderr).strip()
    except subprocess.TimeoutExpired as exc:
        rc = 124
        out = f"TIMEOUT after {timeout}s: {exc}"
    except Exception as exc:
        rc = 127
        out = f"ERROR running command: {exc}"
    return {
        "name": name,
        "cmd": " ".join(str(x) for x in cmd),
        "rc": rc,
        "seconds": round(time.time() - start, 2),
        "output": out,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--engine-dir", type=Path, default=None)
    ap.add_argument("--mkdocs", default=None)
    ap.add_argument("--out", type=Path, default=ROOT / "reports" / "AUDIT_CHECKS.md")
    args = ap.parse_args()
    py = sys.executable
    mkdocs = args.mkdocs or shutil.which("mkdocs")

    steps = [
        ("validate_inventory", [py, "scripts/validate_inventory.py"], 120),
        ("generate_docs", [py, "scripts/generate_docs.py"], 120),
        ("generate_projects_docs", [py, "scripts/generate_projects_docs.py"], 120),
        ("update_nav", [py, "scripts/update_nav.py"], 60),
        ("check_examples", [py, "scripts/check_examples.py"], 180),
        ("generate_coverage", [py, "scripts/generate_coverage.py"], 60),
        ("check_docs", [py, "scripts/check_docs.py"], 180),
        ("check_stale_docs", [py, "scripts/check_stale_docs.py"], 60),
        ("unittest", [py, "-m", "unittest", "discover", "-s", "tests", "-v"], 300),
    ]
    if args.engine_dir:
        steps.append(("verify_source_links", [py, "scripts/verify_source_links.py", "--engine-dir", str(args.engine_dir)], 180))
    else:
        steps.append(("verify_source_links", [py, "scripts/verify_source_links.py"], 180))
    if mkdocs:
        steps.append(("mkdocs_build_strict", [mkdocs, "build", "--strict", "--site-dir", "/tmp/opencode/recoil-docs-audit-site"], 300))

    results = []
    for name, cmd, timeout in steps:
        print(f"==> {name} ...", flush=True)
        r = run(name, cmd, timeout=timeout)
        results.append(r)
        print(f"    rc={r['rc']} ({r['seconds']}s)")
        # Stop after failures that affect subsequent generated files only if generation fails
        if name in ("generate_docs", "update_nav") and r["rc"] != 0:
            break

    md = []
    md.append("# Automated audit checks\n")
    md.append(f"Сформировано: {dt.datetime.now().isoformat(timespec='seconds')}\n")
    md.append("Команда: `python3 scripts/run_audit.py`" + (f" --engine-dir {args.engine_dir}" if args.engine_dir else "") + "\n")
    md.append("| Шаг | Код возврата | Время, с | Статус |")
    md.append("|---|---:|---:|---|")
    for r in results:
        md.append(f"| `{r['name']}` | {r['rc']} | {r['seconds']} | {'OK' if r['rc'] == 0 else 'FAIL'} |")
    md.append("")
    for r in results:
        md.append(f"## {r['name']}\n")
        md.append(f"Команда: `{r['cmd']}`\n")
        md.append(f"Код возврата: `{r['rc']}`; время: {r['seconds']} с.\n")
        md.append("```text")
        out_lines = r["output"].splitlines()
        if len(out_lines) > 120:
            out_lines = out_lines[:60] + [f"... ({len(out_lines)-120} lines omitted) ..."] + out_lines[-60:]
        md.append("\n".join(out_lines))
        md.append("```\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(md) + "\n", encoding="utf-8")
    failed = [r["name"] for r in results if r["rc"] != 0]
    print(f"Audit checks written to {args.out}; failed steps: {failed or 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
