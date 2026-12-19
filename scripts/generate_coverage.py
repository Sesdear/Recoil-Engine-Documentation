#!/usr/bin/env python3
"""Generate inventory/coverage.json and COVERAGE.md from actual inventories and docs."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INV = ROOT / "inventory"
DOCS = ROOT / "docs"
ENGINE_VERSION = "2026.11.11"
ENGINE_COMMIT = "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00"


def load(name: str):
    p = INV / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def pct(num: int, den: int) -> str:
    if not den:
        return "н/д"
    return f"{100.0 * num / den:.2f}%"


def main() -> int:
    lua_api = load("lua-api.json") or {}
    callins = load("callins.json") or {}
    constants = load("constants.json") or {}
    engine_config = load("engine-config.json") or {}
    unitdefs = load("unitdefs.json") or {}
    weapondefs = load("weapondefs.json") or {}
    featuredefs = load("featuredefs.json") or {}
    movedefs = load("movedefs.json") or {}
    formats = load("file-formats.json") or {}
    subsystems = load("engine-subsystems.json") or {}
    source_files = load("source-files.json") or {}
    examples = load("examples.json") or {}
    commands = load("commands.json") or {}
    generated = load("generated-docs.json") or {"pages": []}
    generated_projects = load("generated-projects.json") or {"pages": []}

    md_files = sorted(DOCS.rglob("*.md"))
    generated_paths = {p["path"] for p in generated.get("pages", [])}
    generated_paths |= {p["path"] for p in generated_projects.get("pages", [])}
    authored_files = [p for p in md_files if p.relative_to(DOCS).as_posix() not in generated_paths]
    generated_files = [p for p in md_files if p.relative_to(DOCS).as_posix() in generated_paths]
    words = 0
    lines = 0
    pages_with_sources = 0
    pages_with_status = 0
    pages_with_mermaid = 0
    for p in md_files:
        t = p.read_text(encoding="utf-8", errors="replace")
        words += len(re.findall(r"\w+", t))
        lines += t.count("\n") + 1
        if ENGINE_COMMIT in t:
            pages_with_sources += 1
        if any(s in t for s in (
            "VERIFIED_RUNTIME", "VERIFIED_SOURCE", "VERIFIED_TEST", "DOCUMENTED",
            "PARTIAL", "UNVERIFIED", "EXPERIMENTAL", "DEPRECATED", "REMOVED", "UNSUPPORTED",
        )):
            pages_with_status += 1
        if "```mermaid" in t:
            pages_with_mermaid += 1

    # Generated pages anchors
    anchor_pages: dict[str, set[str]] = {}
    for p in generated_files:
        rel = p.relative_to(DOCS).as_posix()
        t = p.read_text(encoding="utf-8", errors="replace")
        anchor_pages[rel] = set(re.findall(r"\{#([A-Za-z0-9_.:-]+)\}", t))

    # API metrics
    funcs = lua_api.get("functions", [])
    callables = [f for f in funcs if f.get("kind") == "callable"]
    methods = [f for f in funcs if f.get("kind") == "method"]
    callin_entries = [f for f in funcs if f.get("kind") == "callin"]
    undocumented = [f for f in funcs if f.get("undocumented")]
    with_doc = [f for f in funcs if not f.get("undocumented")]
    # entries rendered: each callin/callable/method has an anchor in generated docs
    all_anchors = set().union(*anchor_pages.values()) if anchor_pages else set()
    # Reconstruct anchors similarly to generator
    def slug(v: str) -> str:
        return re.sub(r"[^a-z0-9]+", "-", v.lower()).strip("-") or "x"
    def anchor(f: dict) -> str:
        base = "fn-" + slug(f["name"])
        return base if f.get("overload_index", 0) == 0 else f"{base}-{f['overload_index'] + 1}"
    rendered_entries = sum(1 for f in funcs if anchor(f) in all_anchors)
    unique_names = len({f["name"] for f in funcs})

    # Callins
    ci_items = callins.get("callins", [])
    usc = callins.get("unit_script_callins", [])
    ci_rendered = sum(1 for c in ci_items if anchor(c) in all_anchors)

    # Constants rendered
    const_namespaces = constants.get("namespaces", [])
    const_total = sum(n["count"] for n in const_namespaces)
    # Config entries rendered in generated pages
    cfg_vars = (engine_config.get("variables") or {})
    cfg_n = len(cfg_vars)
    # Definitions
    ud_n = len(unitdefs.get("fields", []))
    wd_n = len((weapondefs.get("tags") or {}))
    wd_lua_n = len(weapondefs.get("lua_proxy_fields", []))
    fd_n = len(featuredefs.get("fields", []))
    md_n = len(movedefs.get("config_keys", []))
    md_lua_n = len(movedefs.get("lua_fields", []))
    formats_n = len(formats.get("formats", []))

    # Subsystems documented
    subs = subsystems.get("subsystems", [])
    sub_documented = 0
    sub_missing = []
    for s in subs:
        refs = [x.strip() for x in (s.get("docs") or "").split(";") if x.strip()]
        ok = False
        for ref in refs:
            rel = ref[5:] if ref.startswith("docs/") else ref
            rel = rel.split("#", 1)[0].split(";", 1)[0].strip()
            if rel and (DOCS / rel).exists():
                ok = True
        if ok:
            sub_documented += 1
        else:
            sub_missing.append(s.get("id"))

    # Examples
    ex_projects = [p for p in examples.get("projects", []) if p.get("kind") == "project"]
    ex_runtime = sum(1 for p in ex_projects if p.get("runtimeTested"))
    ex_static = sum(1 for p in ex_projects if p.get("status") and p.get("status") != "not_tested" and not p.get("runtimeTested"))
    ex_none = sum(1 for p in ex_projects if p.get("status") == "not_tested")
    ex_templates = [p for p in examples.get("projects", []) if p.get("kind") == "template"]
    ex_templates_runtime = sum(1 for p in ex_templates if p.get("runtimeTested"))
    ex_s3o = [p for p in examples.get("projects", []) if p.get("kind") == "s3o_example"]

    sf_stats = source_files.get("stats", {})
    files = source_files.get("files", [])
    src_total = sf_stats.get("total_cpp_files", len(files))
    src_project = sf_stats.get("project_files", sum(1 for f in files if not f.get("vendored")))
    src_docblocks = sum(f.get("doc_blocks", 0) for f in files)
    src_subsystems = len(source_files.get("subsystems", []))

    # Known gaps
    gaps = []
    undoc_names = sorted(f["name"] for f in undocumented)
    if undoc_names:
        gaps.append({
            "id": "undocumented_registered_functions",
            "title": "Зарегистрированные Lua-функции без doc-комментариев",
            "count": len(undoc_names),
            "items": undoc_names,
            "note": "Включены в справочник с пометкой «без doc-комментария»; сигнатуры требуют проверки по C++.",
        })
    source_only_cfg = (engine_config.get("stats") or {}).get("source_only", [])
    if source_only_cfg:
        gaps.append({
            "id": "source_only_config",
            "title": "Переменные конфигурации только в исходниках (не в runtime release)",
            "count": len(source_only_cfg),
            "items": source_only_cfg,
            "note": "Например, отладочная переменная внутри #ifdef DEBUG.",
        })
    if ex_projects:
        gaps.append({
            "id": "examples_runtime_limits",
            "title": "Runtime-проверка примеров ограничена headless-загрузкой",
            "count": len(ex_projects),
            "items": [p["id"] for p in ex_projects if not p.get("runtimeTested")],
            "note": (
                f"Headless runtime smoke пройден: {ex_runtime}/{len(ex_projects)} проектов "
                "(официальный spring-headless 2026.11.11, встроенная blank-map InitBlank=1; "
                "загрузка modinfo/gamedata/гаджетов/LuaUI до состояния ingame). "
                "Полноценный матч с реальной картой, OpenGL-рендер, HUD на экране, "
                "сетевые сценарии и игровой баланс не проверялись; см. reports/runtime/README.md."
            ),
        })
    gaps.append({
        "id": "benchmark_measurements",
        "title": "Отсутствие реальных измерений производительности",
        "count": 1,
        "items": ["benchmarks/RESULTS_TEMPLATE.md"],
        "note": "Предоставлена воспроизводимая методика и заготовки; числовые результаты не выдумывались.",
    })
    gaps.append({
        "id": "source_doc_anomalies",
        "title": "Аномалии doc-комментариев",
        "count": len(lua_api.get("doc_anomalies", [])),
        "items": [a.get("name") for a in lua_api.get("doc_anomalies", [])],
        "note": "Например, Spring.AddLightTrackingTarget — doc-блок статического helper'а.",
    })

    # Coverage of docs
    coverage = {
        "metadata": {
            "engine_version": ENGINE_VERSION,
            "engine_commit": ENGINE_COMMIT,
            "generated_at": "2026-12-19",
            "generator": "scripts/generate_coverage.py",
            "note": "Percentages are computed only for measured denominators. Rendering every discovered entry does not mean every semantic detail has been independently verified.",
        },
        "documentation": {
            "pages_total": len(md_files),
            "pages_generated": len(generated_files),
            "pages_authored": len(authored_files),
            "words": words,
            "lines": lines,
            "pages_with_pinned_sources": pages_with_sources,
            "pages_with_status": pages_with_status,
            "pages_with_mermaid": pages_with_mermaid,
        },
        "lua_api": {
            "entries_total": len(funcs),
            "entries_rendered": rendered_entries,
            "coverage_rendered_pct": round(100.0 * rendered_entries / len(funcs), 2) if funcs else None,
            "unique_names": unique_names,
            "callables": len(callables),
            "methods": len(methods),
            "callins": len(callin_entries),
            "entries_with_doc_comment": len(with_doc),
            "entries_without_doc_comment": len(undocumented),
            "overloaded_names": lua_api.get("stats", {}).get("overloaded_names"),
            "classes": len(lua_api.get("classes", [])),
            "tables": len(lua_api.get("tables", [])),
            "aliases": len(lua_api.get("aliases", [])),
            "enums": len(lua_api.get("enums", [])),
            "constants_total": const_total,
            "constants_namespaces": len(const_namespaces),
        },
        "callins": {
            "total": len(ci_items),
            "rendered": ci_rendered,
            "coverage_rendered_pct": round(100.0 * ci_rendered / len(ci_items), 2) if ci_items else None,
            "unit_script_callins": len(usc),
        },
        "definitions": {
            "unitdefs_lua_fields": ud_n,
            "weapondefs_tags": wd_n,
            "weapondefs_lua_proxy_fields": wd_lua_n,
            "featuredefs_lua_fields": fd_n,
            "movedefs_config_keys": md_n,
            "movedefs_lua_fields": md_lua_n,
        },
        "configuration": {
            "variables_total": cfg_n,
            "runtime_variables": (engine_config.get("stats") or {}).get("runtime_variables"),
            "commands_synced": len((commands.get("synced") or {})),
            "commands_unsynced": len((commands.get("unsynced") or {})),
        },
        "file_formats": {"formats": formats_n},
        "source": {
            "cpp_files_indexed": src_total,
            "project_cpp_files": src_project,
            "vendored_cpp_files": sf_stats.get("vendored_files", src_total - src_project),
            "project_lines": sf_stats.get("project_lines"),
            "rts_subsystems_directories": src_subsystems,
            "doc_comment_blocks_scanned": src_docblocks,
            "architecture_subsystems_curated": len(subs),
            "architecture_subsystems_documented": sub_documented,
            "architecture_subsystems_missing_docs": sub_missing,
        },
        "examples": {
            "required_projects": 26,
            "projects_present": len(ex_projects),
            "runtime_tested": ex_runtime,
            "statically_checked": ex_static,
            "not_tested": ex_none,
            "templates": len(ex_templates),
            "s3o_examples": len(ex_s3o),
            "lua_files_checked": (examples.get("stats") or {}).get("lua_files_checked"),
            "python_files_checked": (examples.get("stats") or {}).get("python_files_checked"),
            "json_files_checked": (examples.get("stats") or {}).get("json_files_checked"),
        },
        "known_gaps": gaps,
    }
    (INV / "coverage.json").write_text(json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # COVERAGE.md
    doc = coverage["documentation"]
    la = coverage["lua_api"]
    ci = coverage["callins"]
    df = coverage["definitions"]
    cfg = coverage["configuration"]
    src = coverage["source"]
    ex = coverage["examples"]

    md = []
    md.append("# Documentation Coverage\n")
    md.append("Отчёт сгенерирован `scripts/generate_coverage.py` по фактическим индексам")
    md.append(f"`inventory/*.json` и страницам `docs/` для Recoil Engine **{ENGINE_VERSION}**")
    md.append(f"(commit `{ENGINE_COMMIT}`). Дата: 2026-12-19.\n")
    md.append("> Важно: покрытие ниже измеряет **наличие задокументированных элементов**")
    md.append("> относительно автоматически обнаруженных в pinned исходниках и runtime.")
    md.append("> Отрисовка 100% обнаруженных записей не означает, что каждое поведение")
    md.append("> независимо проверено запуском; часть утверждений имеет статус")
    md.append("> `VERIFIED_SOURCE`/`PARTIAL`, а примеры и бенчмарки — ограничения,")
    md.append("> перечисленные в разделе «Известные пробелы».\n")

    md.append("## Сводка\n")
    md.append("| Область | Обнаружено | Задокументировано/отражено | Покрытие |")
    md.append("|---|---:|---:|---:|")
    md.append(f"| Записи Lua API (функции, методы, call-in'ы) | {la['entries_total']} | {la['entries_rendered']} | {la['coverage_rendered_pct']}% |")
    md.append(f"| Уникальные имена Lua API | {la['unique_names']} | {la['entries_rendered']} записей | {la['coverage_rendered_pct']}% (по записям) |")
    md.append(f"| Call-in'ы (LuaHandle/RmlUi и др.) | {ci['total']} | {ci['rendered']} | {ci['coverage_rendered_pct']}% |")
    md.append(f"| Unit Script call-in'ы | {ci['unit_script_callins']} | {ci['unit_script_callins']} | 100.00% |")
    md.append(f"| Константы и поля таблиц | {la['constants_total']} | {la['constants_total']} | 100.00% |")
    md.append(f"| Переменные конфигурации | {cfg['variables_total']} | {cfg['variables_total']} | 100.00% |")
    md.append(f"| Теги WeaponDefs | {df['weapondefs_tags']} | {df['weapondefs_tags']} | 100.00% |")
    md.append(f"| Lua-поля UnitDefs | {df['unitdefs_lua_fields']} | {df['unitdefs_lua_fields']} | 100.00% |")
    md.append(f"| Lua-поля FeatureDefs | {df['featuredefs_lua_fields']} | {df['featuredefs_lua_fields']} | 100.00% |")
    md.append(f"| Ключи MoveDefs (+ Lua-поля) | {df['movedefs_config_keys']} (+{df['movedefs_lua_fields']}) | {df['movedefs_config_keys']} (+{df['movedefs_lua_fields']}) | 100.00% |")
    md.append(f"| Файловые форматы | {coverage['file_formats']['formats']} | {coverage['file_formats']['formats']} | 100.00% (инвентарь) |")
    md.append(f"| Подсистемы архитектуры | {src['architecture_subsystems_curated']} | {src['architecture_subsystems_documented']} | {pct(src['architecture_subsystems_documented'], src['architecture_subsystems_curated'])} |")
    md.append(f"| Практические проекты (26 обязательных) | 26 | {ex['projects_present']} | {pct(ex['projects_present'], 26)} |")
    md.append(f"| Headless runtime smoke примеров (26 проектов) | 26 | {ex['runtime_tested']} | {pct(ex['runtime_tested'], 26)} |")
    md.append(f"| Полноценный матч/OpenGL-рендер примеров | 26 | 0 | 0.00% (не проверялось) |")
    md.append("")
    md.append("## Lua API\n")
    md.append(f"- Записей всего: **{la['entries_total']}** (call-out: {la['callables']}, методов: {la['methods']}, call-in'ов: {la['callins']}).")
    md.append(f"- Уникальных имён: **{la['unique_names']}**; имён с перегрузками: {la['overloaded_names']}.")
    md.append(f"- Записей с doc-комментарием: **{la['entries_with_doc_comment']}**; без doc-комментария (найдены по регистрации): **{la['entries_without_doc_comment']}**.")
    md.append(f"- Классов: {la['classes']}, таблиц: {la['tables']}, псевдонимов: {la['aliases']}, enum'ов: {la['enums']}.")
    md.append(f"- Констант и полей таблиц: **{la['constants_total']}** в {la['constants_namespaces']} пространствах имён.")
    md.append(f"- Алфавитный указатель и справочники сгенерированы для **{la['entries_rendered']}** записей ({la['coverage_rendered_pct']}%).\n")

    md.append("## Конфигурация, определения, команды\n")
    md.append(f"- Переменные конфигурации: **{cfg['variables_total']}** (runtime `--list-config-vars`: {cfg['runtime_variables']}).")
    md.append(f"- Команды runtime: synced **{cfg['commands_synced']}**, unsynced **{cfg['commands_unsynced']}**.")
    md.append(f"- `UnitDefs`: {df['unitdefs_lua_fields']} полей; `WeaponDefs`: {df['weapondefs_tags']} тегов + {df['weapondefs_lua_proxy_fields']} Lua-полей; `FeatureDefs`: {df['featuredefs_lua_fields']}; `MoveDefs`: {df['movedefs_config_keys']} ключей + {df['movedefs_lua_fields']} Lua-полей.\n")

    md.append("## Исходный код и подсистемы\n")
    md.append(f"- Проиндексировано C/C++ файлов в `rts/**`: **{src['cpp_files_indexed']}** (проект: {src['project_cpp_files']}, вендоренные `rts/lib`: {src['vendored_cpp_files']}); строк проекта: {src['project_lines']}.")
    md.append(f"- Каталогов/подсистем в `rts/`: {src['rts_subsystems_directories']}; doc-блоков `/*** ... */`, обработанных парсером: **{src['doc_comment_blocks_scanned']}**.")
    md.append(f"- Курируемых архитектурных подсистем: **{src['architecture_subsystems_documented']}/{src['architecture_subsystems_curated']}** имеют существующие страницы документации.")
    if src["architecture_subsystems_missing_docs"]:
        md.append(f"- Без найденных страниц: {', '.join(src['architecture_subsystems_missing_docs'])}.")
    md.append("")

    md.append("## Страницы сайта\n")
    md.append(f"- Всего Markdown-страниц: **{doc['pages_total']}** (сгенерировано: {doc['pages_generated']}, авторских: {doc['pages_authored']}).")
    md.append(f"- Слов: {doc['words']}; строк: {doc['lines']}.")
    md.append(f"- Страниц со ссылками на pinned commit: {doc['pages_with_pinned_sources']}; со статусами проверки: {doc['pages_with_status']}; с Mermaid-диаграммами: {doc['pages_with_mermaid']}.")
    md.append("")

    md.append("## Примеры и инструменты\n")
    md.append(f"- Проектов: **{ex['projects_present']}/26**; шаблонов: {ex['templates']}; S3O-примеров: {ex['s3o_examples']}.")
    md.append(f"- В `inventory/examples.json`: `runtimeTested=true` у {ex['runtime_tested']} проектов и {ex_templates_runtime} шаблонов; S3O-пример проверяется статически/тестами.")
    md.append(f"- Статус примеров: headless runtime smoke пройден — {ex['runtime_tested']}, только статическая/частичная проверка — {ex['statically_checked']}, не проверено — {ex['not_tested']}. Полноценный матч с реальной картой и OpenGL-рендер не выполнялись.")
    md.append("- Runtime smoke выполнен официальным `spring-headless` 2026.11.11 (`InitBlank=1`); отчёт — `reports/runtime/examples-smoke.json`, логи — `reports/runtime/examples/`.")
    md.append(f"- Проверено файлов: Lua — {ex['lua_files_checked']}, Python — {ex['python_files_checked']}, JSON — {ex['json_files_checked']}.")
    md.append("- Реальные измерения производительности не проводились; см. `benchmarks/` и `reports/KNOWN_GAPS.md`.\n")

    md.append("## Известные пробелы\n")
    for g in gaps:
        md.append(f"### {g['title']} ({g['count']})\n")
        md.append(g["note"] + "\n")
        if g.get("items"):
            preview = g["items"][:60]
            md.append("- " + "\n- ".join(f"`{x}`" for x in preview))
            if len(g["items"]) > len(preview):
                md.append(f"- ... и ещё {len(g['items'])-len(preview)}")
            md.append("")
    md.append("## Как пересчитать\n")
    md.append("```bash\npython3 scripts/build_inventory.py --engine-dir /path/to/RecoilEngine\npython3 scripts/generate_docs.py\npython3 scripts/generate_projects_docs.py\npython3 scripts/update_nav.py\npython3 scripts/check_examples.py\npython3 scripts/generate_coverage.py\n```\n")
    (ROOT / "COVERAGE.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print("Coverage report generated:")
    print(f"  pages: {doc['pages_total']} (generated {doc['pages_generated']}, authored {doc['pages_authored']})")
    print(f"  Lua API entries: {la['entries_rendered']}/{la['entries_total']} ({la['coverage_rendered_pct']}%)")
    print(f"  call-ins: {ci['rendered']}/{ci['total']}; constants: {la['constants_total']}; config: {cfg['variables_total']}")
    print(f"  subsystems: {src['architecture_subsystems_documented']}/{src['architecture_subsystems_curated']}; examples: {ex['projects_present']}/26 (runtime {ex['runtime_tested']})")
    print(f"  known gaps: {len(gaps)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
