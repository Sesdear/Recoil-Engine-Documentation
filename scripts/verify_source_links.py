#!/usr/bin/env python3
"""Verify pinned GitHub source links in docs against a RecoilEngine checkout.

Usage:
    python3 scripts/verify_source_links.py --engine-dir /tmp/opencode/RecoilEngine
    python3 scripts/verify_source_links.py            # syntax/commit check only
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
ENGINE_COMMIT = "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00"
URL_RE = re.compile(r"https://github\.com/beyond-all-reason/RecoilEngine/(blob|tree)/([^/\s)#]+)(?:/([^\s)#]+))?(?:#(L\d+(?:-L\d+)?))?")
ALLOW_MASTER_PAGES = {
    "migration/changes-2025-2026.md",
    "migration/from-spring.md",
    "lua/index.md",
    "index.md",
    "SOURCES.md",
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--engine-dir", type=Path, default=None)
    args = ap.parse_args()

    engine_dir = args.engine_dir
    engine_files: dict[str, int] | None = None
    if engine_dir:
        if not (engine_dir / "rts").exists():
            print(f"error: {engine_dir} does not look like RecoilEngine checkout", file=sys.stderr)
            return 2
        engine_files = {}
        for p in engine_dir.rglob("*"):
            if p.is_file() and ".git" not in p.parts:
                try:
                    engine_files[p.relative_to(engine_dir).as_posix()] = sum(1 for _ in open(p, "rb"))
                except OSError:
                    engine_files[p.relative_to(engine_dir).as_posix()] = 0

    errors: list[str] = []
    warnings: list[str] = []
    total_links = 0
    checked_files = 0
    checked_lines = 0
    for md in sorted(DOCS.rglob("*.md")):
        rel = md.relative_to(DOCS).as_posix()
        text = md.read_text(encoding="utf-8", errors="replace")
        for m in URL_RE.finditer(text):
            total_links += 1
            kind, ref, path, linefrag = m.group(1), m.group(2), m.group(3), m.group(4)
            if ref != ENGINE_COMMIT:
                line_start = text.rfind("\n", 0, m.start()) + 1
                line_end = text.find("\n", m.end())
                line = text[line_start: line_end if line_end != -1 else None]
                if any(k in line.lower() for k in ("истори", "предыдущ", "previous", "2025", "2026.09", "changelog", "миграц", "master")):
                    continue
                errors.append(f"{rel}: source link not pinned to {ENGINE_COMMIT[:10]}: {m.group(0)[:120]}")
                continue
            if kind != "blob":
                continue
            if not path:
                errors.append(f"{rel}: source URL without path: {m.group(0)}")
                continue
            path = unquote(path).rstrip("/")
            if engine_files is not None:
                if path not in engine_files:
                    errors.append(f"{rel}: source file not found in engine checkout: {path}")
                    continue
                checked_files += 1
                if linefrag:
                    lm = re.match(r"L(\d+)(?:-L(\d+))?", linefrag)
                    if lm:
                        start = int(lm.group(1))
                        end = int(lm.group(2) or lm.group(1))
                        maxl = engine_files[path]
                        if start < 1 or end < start or end > maxl:
                            errors.append(f"{rel}: line range {linefrag} outside {path} (max {maxl})")
                        else:
                            checked_lines += 1
    print(f"Pinned source links scanned: {total_links}")
    if engine_files is not None:
        print(f"Checked source files: {checked_files} references; line ranges validated: {checked_lines}")
    for w in warnings[:20]:
        print("WARN:", w)
    if errors:
        print(f"SOURCE LINK CHECK FAILED: {len(errors)} error(s)")
        for e in errors[:120]:
            print("ERROR:", e)
        if len(errors) > 120:
            print(f"ERROR: ... and {len(errors)-120} more")
        return 1
    print("Source links OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
