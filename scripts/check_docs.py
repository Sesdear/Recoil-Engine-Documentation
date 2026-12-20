#!/usr/bin/env python3
"""Check documentation Markdown structure, relative links, anchors, nav and statuses."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
ENGINE_COMMIT = "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00"
VALID_STATUSES = {
    "VERIFIED_RUNTIME", "VERIFIED_SOURCE", "VERIFIED_TEST", "DOCUMENTED",
    "PARTIAL", "UNVERIFIED", "EXPERIMENTAL", "DEPRECATED", "REMOVED",
    "UNSUPPORTED",
}
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_LINK_RE = re.compile(r"<(?:a|img)\b[^>]*(?:href|src)=\"([^\"]+)\"", re.I)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
ADMONITION_RE = re.compile(r"^\s*(?:!!!|\?\?\?\+?)\s+\w+")
LEARNING_PAGES = [
    "introduction/index.md", "introduction/what-is-recoil.md", "introduction/learning-roadmap.md",
    "getting-started/index.md", "getting-started/first-steps.md", "getting-started/hello-world.md",
    "tutorials/index.md",
    *[f"tutorials/{i:02d}-{name}.md" for i, name in [
        (1, "first-game"), (2, "first-unit"), (3, "first-weapon"), (4, "first-gadget"),
        (5, "first-widget"), (6, "hud-and-commands"), (7, "custom-economy"),
        (8, "ai-opponent"), (9, "multiplayer-test"), (10, "optimization"),
    ]],
    "installation/index.md", "project-structure/index.md", "lua/index.md", "lua-api/index.md",
    "units/index.md", "weapons/index.md", "projectiles/index.md", "features/index.md",
    "definitions/index.md", "models/index.md", "textures/index.md", "materials/index.md",
    "animations/index.md", "collision/index.md", "physics/index.md", "movement/index.md",
    "pathfinding/index.md", "maps/index.md", "terrain/index.md", "economy/index.md",
    "construction/index.md", "game-mechanics/index.md", "artificial-intelligence/index.md",
    "user-interface/index.md", "widgets/index.md", "gadgets/index.md", "rendering/index.md",
    "shaders/index.md", "audio/index.md", "multiplayer/index.md", "networking/index.md",
    "multithreading/index.md", "memory-management/index.md", "performance/index.md",
    "benchmarks/index.md", "configuration/index.md", "file-formats/index.md", "tools/index.md",
    "debugging/index.md", "troubleshooting/index.md", "engine-internals/index.md",
    "engine-development/index.md", "projects/index.md", "cookbook/index.md",
    "migration/index.md", "limitations/index.md", "glossary/index.md",
]


def collect_anchors(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    anchors: set[str] = set()
    # explicit {#id}
    for m in re.finditer(r"\{#([A-Za-z0-9_.:-]+)\}", text):
        anchors.add(m.group(1))
    # HTML id/name
    for m in re.finditer(r"\b(?:id|name)=\"([^\"]+)\"", text):
        anchors.add(m.group(1))
    counts: dict[str, int] = {}
    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if not m:
            continue
        title = m.group(2)
        title = re.sub(r"\{#[^}]+\}", "", title).strip()
        title = title.replace("`", "")
        title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title)
        title = re.sub(r"[*_~]", "", title)
        # Mirror MkDocs' configured slugify (pymdownx.slugs.slugify(case="lower")).
        slug = re.sub(r"</?[^>]*>", "", unicodedata.normalize("NFC", title)).strip().lower()
        slug = re.sub(r"[^\w\- ]", "", slug, flags=re.UNICODE)
        slug = slug.replace(" ", "-")
        if not slug:
            continue
        if slug in counts:
            counts[slug] += 1
            anchors.add(f"{slug}_{counts[slug]}")
        else:
            counts[slug] = 0
            anchors.add(slug)
    return anchors


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    md_files = sorted(DOCS.rglob("*.md"))
    if not md_files:
        print("No Markdown files found", file=sys.stderr)
        return 2
    anchors_cache: dict[Path, set[str]] = {}

    def anchors_for(p: Path) -> set[str]:
        if p not in anchors_cache:
            anchors_cache[p] = collect_anchors(p)
        return anchors_cache[p]

    link_count = 0
    source_pages = 0
    status_pages = 0
    mermaid_pages = 0
    generated_pages = 0
    total_words = 0

    for md in md_files:
        rel = md.relative_to(DOCS).as_posix()
        text = md.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            errors.append(f"{rel}: empty file")
            continue
        if "AUTO-GENERATED FILE" in text[:200]:
            generated_pages += 1
        if not re.search(r"^#\s+\S", text, re.M):
            errors.append(f"{rel}: missing H1 heading")
        if "```mermaid" in text:
            mermaid_pages += 1
        if ENGINE_COMMIT in text:
            source_pages += 1
        if any(s in text for s in VALID_STATUSES):
            status_pages += 1
        total_words += len(re.findall(r"\w+", text))
        if "TODO" in text or "FIXME" in text:
            warnings.append(f"{rel}: contains TODO/FIXME")

        # Check links (both markdown and HTML)
        raw_links = [m.group(1) for m in LINK_RE.finditer(text)]
        raw_links += [m.group(1) for m in IMG_RE.finditer(text)]
        raw_links += [m.group(1) for m in HTML_LINK_RE.finditer(text)]
        for target in raw_links:
            target = target.strip()
            if not target or target.startswith(("#", "mailto:", "tel:", "data:")):
                continue
            if target.startswith(("http://", "https://")):
                if "github.com/beyond-all-reason/RecoilEngine" in target and "/blob/" in target and ENGINE_COMMIT not in target:
                    errors.append(f"{rel}: unpinned RecoilEngine source link: {target}")
                continue
            if target.startswith("{{") or target.startswith("{%"):
                continue
            link_count += 1
            # split anchor/query
            path_part, _, frag = target.partition("#")
            path_part = unquote(path_part)
            frag = unquote(frag)
            if not path_part:
                # same-page anchor
                if frag and frag not in anchors_for(md):
                    errors.append(f"{rel}: missing same-page anchor #{frag}")
                continue
            dest = (md.parent / path_part).resolve()
            try:
                dest.relative_to(DOCS.resolve())
            except ValueError:
                errors.append(f"{rel}: link escapes docs/: {target}")
                continue
            if not dest.exists():
                errors.append(f"{rel}: broken link target: {target}")
                continue
            if dest.is_dir():
                dest = dest / "index.md"
                if not dest.exists():
                    errors.append(f"{rel}: link to directory without index.md: {target}")
                    continue
            if dest.suffix == ".md" and frag:
                if frag not in anchors_for(dest):
                    errors.append(f"{rel}: missing anchor #{frag} in {dest.relative_to(DOCS)}")

    # Navigation up to date?
    try:
        res = subprocess.run([sys.executable, str(ROOT / "scripts/update_nav.py"), "--check"], capture_output=True, text=True)
        if res.returncode != 0:
            errors.append("mkdocs.yml navigation is out of date: " + (res.stderr.strip() or res.stdout.strip()))
    except Exception as exc:
        errors.append(f"failed to run update_nav --check: {exc}")

    # Required root docs
    for f in ["index.md", "lua-api/index.md", "configuration/engine-config.md", "configuration/commands.md",
              "engine-internals/source-map.md", "definitions/unitdefs/reference.md",
              "definitions/weapondefs/reference.md", "definitions/featuredefs/reference.md",
              "definitions/movedefs/reference.md"]:
        if not (DOCS / f).exists():
            errors.append(f"missing required page docs/{f}")

    # Check generated pages anchors uniqueness within page (duplicate explicit ids)
    for md in md_files:
        text = md.read_text(encoding="utf-8", errors="replace")
        ids = re.findall(r"\{#([A-Za-z0-9_.:-]+)\}", text)
        if len(ids) != len(set(ids)):
            errors.append(f"{md.relative_to(DOCS)}: duplicate explicit anchor on page")

    # Check Markdown admonition/collapsible indentation and lesson navigation.
    nav_pages = 0
    collapsible_pages = 0
    for md in md_files:
        rel = md.relative_to(DOCS).as_posix()
        text = md.read_text(encoding="utf-8", errors="replace")
        if "lesson-nav" in text:
            nav_pages += 1
        if "???" in text:
            collapsible_pages += 1
        lines = text.splitlines()
        in_fence = False
        for idx, line in enumerate(lines):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence and ADMONITION_RE.match(line):
                j = idx + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and not (lines[j].startswith("    ") or lines[j].startswith("\t")):
                    errors.append(f"{rel}:{idx + 1}: admonition/collapsible content is not indented by 4 spaces")
        if in_fence:
            errors.append(f"{rel}: unclosed fenced code block (odd number of ``` fences)")
    for rel in LEARNING_PAGES:
        p = DOCS / rel
        if not p.exists():
            errors.append(f"missing learning page: docs/{rel}")
        elif "lesson-nav" not in p.read_text(encoding="utf-8", errors="replace"):
            errors.append(f"{rel}: learning page/index is missing .lesson-nav lesson navigation")

    print(f"Markdown files: {len(md_files)} (generated: {generated_pages}, authored: {len(md_files)-generated_pages})")
    print(f"Relative links/images checked: {link_count}")
    print(f"Pages with pinned source/commit links: {source_pages}; with statuses: {status_pages}; with Mermaid: {mermaid_pages}; with lesson nav: {nav_pages}; with collapsibles: {collapsible_pages}; words: {total_words}")
    for w in warnings[:30]:
        print("WARN:", w)
    if len(warnings) > 30:
        print(f"WARN: ... and {len(warnings)-30} more warnings")
    if errors:
        print(f"DOC CHECK FAILED: {len(errors)} error(s)")
        for e in errors[:120]:
            print("ERROR:", e)
        if len(errors) > 120:
            print(f"ERROR: ... and {len(errors)-120} more")
        return 1
    print("Documentation checks OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
