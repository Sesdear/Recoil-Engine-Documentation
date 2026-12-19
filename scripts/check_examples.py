#!/usr/bin/env python3
"""Validate examples: required projects, README fields, Lua/Python/JSON, examples.json."""

from __future__ import annotations

import json
import py_compile
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
INV = ROOT / "inventory"
ENGINE_VERSION = "2026.11.11"
ENGINE_COMMIT = "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00"

REQUIRED_PROJECTS = [
    "01-hello-world", "02-minimal-game", "03-first-unit", "04-first-unit-model",
    "05-first-weapon-unit", "06-tank-rotating-turret", "07-animated-unit",
    "08-infantry-unit", "09-air-unit", "10-naval-unit", "11-factory",
    "12-resource-extractor", "13-custom-economy", "14-production-chain",
    "15-game-hud", "16-custom-widget", "17-custom-gadget", "18-detection-system",
    "19-custom-command", "20-factions", "21-tech-tree", "22-custom-shader",
    "23-simple-game-ai", "24-multiplayer-match", "25-benchmark-project",
    "26-minimal-rts",
]
README_REQUIRED_HINTS = {
    "назначение": ["назначен"],
    "требования": ["требован"],
    "структура": ["структур"],
    "запуск": ["запуск"],
    "результат": ["результат"],
    "статус тестирования": ["статус"],
}


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def check_lua_syntax(errors: list[str], warnings: list[str]) -> tuple[int, int]:
    lua_files = (
        sorted(EXAMPLES.rglob("*.lua"))
        + sorted((ROOT / "docs").rglob("*.lua"))
        + sorted((ROOT / "tools").rglob("*.lua"))
    )
    luac = shutil.which("luac") or shutil.which("luac5.4") or shutil.which("luac5.1")
    checked = 0
    failed = 0
    if not lua_files:
        warnings.append("no Lua files found under examples/")
        return 0, 0
    if not luac:
        warnings.append("luac not found; Lua files checked only by basic lexical heuristics")
        for p in lua_files:
            txt = read_text(p)
            if txt.count("function") < txt.count("end") - 5:
                warnings.append(f"{p.relative_to(ROOT)}: suspicious function/end balance")
            checked += 1
        return checked, failed
    for p in lua_files:
        rel = p.relative_to(ROOT).as_posix()
        checked += 1
        res = subprocess.run([luac, "-p", str(p)], capture_output=True, text=True)
        if res.returncode != 0:
            # Try system lua loadfile? Keep as error: syntax must be valid Lua.
            errors.append(f"Lua syntax error in {rel}: {res.stderr.strip()[:300]}")
            failed += 1
    return checked, failed


def check_python_and_json(errors: list[str], warnings: list[str]) -> tuple[int, int]:
    py_checked = 0
    json_checked = 0
    py_files = (
        sorted(EXAMPLES.rglob("*.py"))
        + sorted((ROOT / "docs").rglob("*.py"))
        + sorted((ROOT / "tools").rglob("*.py"))
        + sorted((ROOT / "scripts").rglob("*.py"))
    )
    for p in py_files:
        if "__pycache__" in p.parts:
            continue
        py_checked += 1
        try:
            py_compile.compile(str(p), doraise=True)
        except Exception as exc:
            errors.append(f"Python syntax error in {p.relative_to(ROOT)}: {exc}")
    json_files = (
        list(EXAMPLES.rglob("*.json"))
        + list((ROOT / "docs").rglob("*.json"))
        + list((ROOT / "inventory").rglob("*.json"))
        + list((ROOT / "benchmarks").rglob("*.json"))
    )
    for p in json_files:
        json_checked += 1
        try:
            json.loads(read_text(p))
        except Exception as exc:
            errors.append(f"JSON error in {p.relative_to(ROOT)}: {exc}")
    return py_checked, json_checked


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    if not EXAMPLES.exists():
        print("examples/ directory missing", file=sys.stderr)
        return 1

    # Project directories and READMEs
    projects_dir = EXAMPLES / "projects"
    project_entries = []
    for name in REQUIRED_PROJECTS:
        d = projects_dir / name
        if not d.is_dir():
            errors.append(f"missing required project examples/projects/{name}/")
            continue
        readme = d / "README.md"
        if not readme.exists():
            errors.append(f"{name}: missing README.md")
            continue
        text = read_text(readme)
        low = text.lower()
        missing_sections = [label for label, hints in README_REQUIRED_HINTS.items() if not any(h in low for h in hints)]
        if missing_sections:
            errors.append(f"{name}: README missing required sections/topics: {', '.join(missing_sections)}")
        files = [p.relative_to(ROOT).as_posix() for p in sorted(d.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
        status = "not_tested"
        if re.search(r"статическ", low):
            status = "statically_checked"
        if re.search(r"не провер|не запускал|не тестир|не выполнял", low):
            if status == "statically_checked":
                status = "statically_checked_runtime_not_run"
            else:
                status = "not_tested"
        if re.search(r"проверен[оа]? (запуском|в движке)|успешно запущ", low):
            status = "runtime_reported"
        has_lua = any(f.endswith(".lua") for f in files)
        project_entries.append({
            "id": name,
            "title": name,
            "path": f"examples/projects/{name}",
            "kind": "project",
            "readme": f"examples/projects/{name}/README.md",
            "files": files,
            "file_count": len(files),
            "has_lua": has_lua,
            "status": status,
            "runtimeTested": status == "runtime_reported",
            "readmeSectionsOk": not missing_sections,
        })

    # Templates and s3o examples (informational in examples.json)
    other_entries = []
    for sub, kind in [(EXAMPLES / "templates", "template"), (ROOT / "examples" / "s3o", "s3o_example")]:
        if sub.exists():
            for d in sorted(sub.iterdir()):
                if d.is_dir():
                    files = [p.relative_to(ROOT).as_posix() for p in sorted(d.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
                    if files:
                        readme = d / "README.md"
                        low = read_text(readme).lower() if readme.exists() else ""
                        status = "statically_checked" if low else "not_tested"
                        if "verified_runtime" in low or re.search(r"проверен[оа]? (запуском|в движке)|успешно запущ", low):
                            status = "runtime_reported"
                        elif re.search(r"не провер|не запускал|не тестир|не выполнял", low):
                            status = "statically_checked_runtime_not_run"
                        other_entries.append({
                            "id": d.name,
                            "title": d.name,
                            "path": d.relative_to(ROOT).as_posix(),
                            "kind": kind,
                            "files": files,
                            "file_count": len(files),
                            "readme": f"{d.relative_to(ROOT).as_posix()}/README.md" if readme.exists() else None,
                            "status": status,
                            "runtimeTested": status == "runtime_reported",
                        })

    # Check templates have README
    for d in sorted((EXAMPLES / "templates").iterdir()) if (EXAMPLES / "templates").exists() else []:
        if d.is_dir() and not (d / "README.md").exists():
            errors.append(f"template {d.name}: missing README.md")

    lua_checked, lua_failed = check_lua_syntax(errors, warnings)
    py_checked, json_checked = check_python_and_json(errors, warnings)

    # S3O tests presence
    if not (ROOT / "tests" / "test_s3o.py").exists():
        warnings.append("tests/test_s3o.py not found")
    if not (ROOT / "tools" / "s3o" / "s3o.py").exists():
        warnings.append("tools/s3o/s3o.py not found")

    projects_all = project_entries + other_entries
    stats = {
        "projects": len(project_entries),
        "total_entries": len(projects_all),
        "templates": sum(1 for x in other_entries if x["kind"] == "template"),
        "s3o_examples": sum(1 for x in other_entries if x["kind"] == "s3o_example"),
        "tested_runtime": sum(1 for x in projects_all if x.get("runtimeTested")),
        "tested_static": sum(1 for x in projects_all if not x.get("runtimeTested") and x.get("status")),
        "not_tested": sum(1 for x in project_entries if x.get("status") == "not_tested"),
        "lua_files_checked": lua_checked,
        "python_files_checked": py_checked,
        "json_files_checked": json_checked,
    }
    out = {
        "metadata": {
            "engine_version": ENGINE_VERSION,
            "engine_commit": ENGINE_COMMIT,
            "generated_at": "2026-12-19",
            "generator": "scripts/check_examples.py",
            "note": "status is derived from README statements; runtimeTested is true only if README explicitly reports a successful engine run.",
        },
        "stats": stats,
        "projects": projects_all,
    }
    INV.mkdir(exist_ok=True)
    (INV / "examples.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Projects found: {len(project_entries)}/{len(REQUIRED_PROJECTS)}; templates: {stats['templates']}; s3o examples: {stats['s3o_examples']}")
    print(f"Checked: Lua={lua_checked} (errors {lua_failed}), Python={py_checked}, JSON={json_checked}")
    for w in warnings[:30]:
        print("WARN:", w)
    if len(warnings) > 30:
        print(f"WARN: ... and {len(warnings)-30} more")
    if errors:
        print(f"EXAMPLES CHECK FAILED: {len(errors)} error(s)")
        for e in errors[:100]:
            print("ERROR:", e)
        if len(errors) > 100:
            print(f"ERROR: ... and {len(errors)-100} more")
        return 1
    print("Examples checks OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
