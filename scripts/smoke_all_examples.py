#!/usr/bin/env python3
"""Run headless runtime smoke test for all examples/projects/*.

Each project's modinfo.lua is parsed for name/version; the game is mounted in a
temporary copy of the official headless engine and started with the built-in
blank map generator. A successful run means the engine loaded the game's
modinfo, defs, LuaRules and LuaUI and reached in-game state without Lua errors
related to loading (headless does not render).

Usage:
    python3 scripts/smoke_all_examples.py --engine-dir /tmp/opencode/engine-bin \
        --workers 1 --timeout 35

For headless runs use one worker: parallel engine startups contend for CPU and
can miss the start-of-match window on slower machines. The script can stop
each instance early once all markers are observed (the match itself keeps
running in the engine).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "examples" / "projects"


def parse_modinfo(path: Path) -> tuple[str | None, str | None]:
    text = path.read_text(encoding="utf-8", errors="replace")
    name = re.search(r'^\s*name\s*=\s*"([^"]+)"', text, re.M)
    version = re.search(r'^\s*version\s*=\s*"([^"]+)"', text, re.M)
    return (name.group(1) if name else None, version.group(1) if version else None)


def run_one(proj: Path, engine_dir: Path, timeout: float, out_dir: Path, port: int) -> dict:
    modinfo = proj / "modinfo.lua"
    if not modinfo.exists():
        return {"project": proj.name, "ok": False, "reason": "no modinfo.lua"}
    name, version = parse_modinfo(modinfo)
    if not name or not version:
        return {"project": proj.name, "ok": False, "reason": f"cannot parse modinfo name/version ({name}/{version})"}
    game_type = f"{name} {version}"
    log_path = out_dir / f"{proj.name}.log"
    cmd = [
        sys.executable, str(ROOT / "scripts" / "run_runtime_smoke.py"),
        "--engine-dir", str(engine_dir),
        "--project-dir", str(proj),
        "--game-type", game_type,
        "--timeout", str(timeout),
        "--port", str(port),
        "--markers", "finished loading and is now ingame",
        "--out-log", str(log_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 60)
    ok = res.returncode == 0 and log_path.exists()
    errors = []
    if log_path.exists():
        txt = log_path.read_text(encoding="utf-8", errors="replace")
        for line in txt.splitlines():
            if "Error" not in line and "Failed" not in line:
                continue
            if any(skip in line for skip in ("BlockUserWidgets.lua", "groundFX texture atlas", "IsPathOnSpinningDisk", "ArchiveCache", "ReadCacheData")):
                continue
            errors.append(line.strip()[:240])
    return {
        "project": proj.name,
        "game_type": game_type,
        "ok": ok,
        "returncode": res.returncode,
        "log": str(log_path.relative_to(ROOT)) if log_path.exists() else None,
        "errors": errors[:10],
        "output_tail": (res.stdout + res.stderr).strip().splitlines()[-6:],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--engine-dir", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--timeout", type=float, default=45.0)
    ap.add_argument("--out-dir", type=Path, default=ROOT / "reports" / "runtime" / "examples")
    ap.add_argument("--json-out", type=Path, default=ROOT / "reports" / "runtime" / "examples-smoke.json")
    ap.add_argument("--only", nargs="*", default=None, help="Optional project directory names to test")
    args = ap.parse_args()

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    args.json_out = args.json_out.resolve()
    projects = sorted([p for p in PROJECTS.iterdir() if p.is_dir() and re.match(r"^\d+-", p.name)], key=lambda p: p.name)
    if args.only:
        projects = [p for p in projects if p.name in args.only]
    results = []
    start = time.time()
    base_port = 8600
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = []
        for i, p in enumerate(projects):
            futs.append(ex.submit(run_one, p, args.engine_dir, args.timeout, out_dir, base_port + i))
        for fut in concurrent.futures.as_completed(futs):
            try:
                r = fut.result()
            except Exception as exc:
                r = {"project": "?", "ok": False, "reason": str(exc)}
            results.append(r)
            print(f"{'OK  ' if r.get('ok') else 'FAIL'} {r.get('project')}: {r.get('game_type', r.get('reason',''))}", flush=True)
            for e in r.get("errors", [])[:3]:
                print("     ", e, flush=True)
    results.sort(key=lambda r: r.get("project", ""))
    summary = {
        "engine_version": "2026.11.11",
        "engine_commit": "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00",
        "elapsed_seconds": round(time.time() - start, 1),
        "total": len(results),
        "passed": sum(1 for r in results if r.get("ok")),
        "failed": sum(1 for r in results if not r.get("ok")),
        "results": results,
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Smoke: {summary['passed']}/{summary['total']} passed in {summary['elapsed_seconds']}s; report {args.json_out}")
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
