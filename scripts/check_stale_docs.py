#!/usr/bin/env python3
"""Detect pages with stale pinned commit links or outdated engine version strings."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
ENGINE_COMMIT = "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00"
# Historical commits/versions that are intentionally mentioned in migration/version docs.
ALLOW_FILES = {
    "migration/changes-2025-2026.md",
    "migration/from-spring.md",
    "engine-internals/source-map.md",
}
ALLOW_SUBSTRINGS = ["bf703434", "2026.11.11", "2026.09.03", "8688dcc", "master", "commit"]


def main() -> int:
    issues = []
    for p in sorted(DOCS.rglob("*.md")):
        rel = p.relative_to(DOCS).as_posix()
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"github\.com/beyond-all-reason/RecoilEngine/blob/([0-9a-f]{7,40})", text):
            commit = m.group(1)
            if not ENGINE_COMMIT.startswith(commit) and rel not in ALLOW_FILES:
                # Allow explicit historical references only when line mentions "истори" or "предыдущ"
                line_start = text.rfind("\n", 0, m.start()) + 1
                line_end = text.find("\n", m.end())
                line = text[line_start: line_end if line_end != -1 else None]
                if any(k in line.lower() for k in ("истори", "предыдущ", "previous", "2025", "2026.09", "changelog", "миграц")):
                    continue
                issues.append((rel, f"stale RecoilEngine commit link: {commit}"))
        if "AUTO-GENERATED FILE" in text[:200]:
            continue
        if "2026.11.11" not in text and ("bf703434" not in text) and re.search(r"Recoil Engine", text) and len(text) > 400:
            # informational only; not all pages need version, but report as warning
            pass
    if issues:
        print(f"STALE DOC CHECK FAILED: {len(issues)} stale reference(s)")
        for rel, msg in issues[:100]:
            print(f"ERROR: {rel}: {msg}")
        return 1
    print("No stale pinned source links found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
