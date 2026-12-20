#!/usr/bin/env python3
"""Generate docs/projects/* pages from examples/projects/*/README.md."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
EXAMPLES = ROOT / "examples"
INV = ROOT / "inventory"
REPO = "https://github.com/Sesdear/Recoil-Engine-Documentation"
EDIT_BRANCH = "main"
HEADER = "<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->\n\n"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def first_paragraph(text: str) -> str:
    lines = text.splitlines()
    out = []
    started = False
    for ln in lines:
        if ln.startswith("#"):
            continue
        if not ln.strip():
            if started:
                break
            continue
        if ln.startswith(("```", "|", ">", "!!!", "---")):
            if started:
                break
            continue
        started = True
        out.append(ln.strip())
    para = " ".join(out)
    para = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", para)
    para = re.sub(r"[*`]", "", para)
    if len(para) > 260:
        para = para[:257].rstrip() + "..."
    return para


def status_label(text: str) -> tuple[str, str]:
    low = text.lower()
    if "verified_runtime" in low or "headless runtime smoke" in low:
        return "runtime", "headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись"
    if "verified_test" in low:
        return "test", "проверен тестами (VERIFIED_TEST); запуск в графическом движке не выполнялся"
    if re.search(r"проверен[оа]? (запуском|в движке)|успешно запущ", low):
        return "runtime", "проверен запуском в движке (по README)"
    if "не запускал" in low or "не провер" in low or "не тестир" in low:
        return "static", "проверен статически; запуск в движке не выполнялся"
    if "статическ" in low:
        return "static", "проверен статически"
    return "unknown", "статус не указан явно"


def convert_links(text: str, doc_rel: str, project_rel: str, project_id: str) -> str:
    """Convert relative links in an included README to working site/GitHub links."""
    doc_dir = Path(doc_rel).parent
    project_github = f"{REPO}/blob/{EDIT_BRANCH}/{project_rel}/"
    project_tree = f"{REPO}/tree/{EDIT_BRANCH}/{project_rel}/"

    import os

    def repl(m: re.Match) -> str:
        label, target = m.group(1), m.group(2)
        if target.startswith(("http://", "https://", "mailto:", "#", "{{")):
            return m.group(0)
        frag = ""
        if "#" in target:
            path, frag = target.split("#", 1)
            frag = "#" + frag
        else:
            path = target
        path = path.strip()
        if not path:
            return f"[{label}]({frag})"
        # Absolute-ish repository path (e.g. examples/... or docs/...)
        if path.startswith(("examples/", "docs/", "inventory/", "reports/", "benchmarks/")):
            resolved = (ROOT / path).resolve()
        else:
            resolved = (ROOT / project_rel / path).resolve()
        # If it points to a documentation page, link within the site
        try:
            docs_res = DOCS.resolve()
            rel_doc = resolved.relative_to(docs_res).as_posix()
            if resolved.exists():
                relp = os.path.relpath(resolved, (ROOT / "docs" / doc_rel).parent)
                return f"[{label}]({relp}{frag})"
        except ValueError:
            pass
        # Otherwise link to the file in the source repository if it exists in the repo
        try:
            rel_repo = resolved.relative_to(ROOT.resolve()).as_posix()
            if resolved.exists() or rel_repo.startswith("examples/"):
                return f"[{label}]({REPO}/blob/{EDIT_BRANCH}/{quote(rel_repo)}{frag})"
        except ValueError:
            pass
        # Fallback: link inside project folder
        return f"[{label}]({project_github}{quote(path.lstrip('/'))}{frag})"

    # Process outside fenced code blocks only
    out = []
    lines = text.splitlines(keepends=True)
    in_code = False
    for ln in lines:
        if ln.lstrip().startswith("```"):
            in_code = not in_code
            out.append(ln)
            continue
        if in_code:
            out.append(ln)
        else:
            out.append(re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", repl, ln))
    return "".join(out)


def example_source_blocks(project: Path, files: list[Path]) -> list[str]:
    """Show the actual game sources, without duplicating assets or build tools."""
    paths = [p for p in files if p.is_relative_to(project)]
    roots = {"gamedata", "units", "scripts", "weapons", "features", "LuaRules", "LuaUI", "effects"}
    files = [
        p for p in paths
        if not p.is_symlink() and p.suffix.lower() in {".lua", ".rml", ".rcss"}
        and (p.parent == project or p.relative_to(project).parts[0] in roots)
    ]
    if not files:
        return []
    out = [
        "## Файлы примера на этой странице",
        "",
        "Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: "
        "одноимённые файлы в разных каталогах выполняют разные задачи. "
        "Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.",
        "",
    ]
    for p in files:
        source = read(p).rstrip("\n")
        runs = re.findall(r"`+", source)
        fence = "`" * max(3, 1 + max(map(len, runs), default=0))
        language = {".lua": "lua", ".rml": "html", ".rcss": "css"}[p.suffix.lower()]
        out.extend([
            f'??? example "`{p.relative_to(project).as_posix()}`"',
            "",
            f"    {fence}{language}",
            *["    " + re.sub(r"^[ \t]+", lambda m: m[0].expandtabs(4), line).rstrip()
              if line.strip() else "" for line in source.splitlines()],
            f"    {fence}",
            "",
        ])
    return out


def main() -> int:
    projects_dir = EXAMPLES / "projects"
    if not projects_dir.exists():
        print("examples/projects/ not found; skipping project docs", file=sys.stderr)
        return 0
    out_dir = DOCS / "projects"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Remove previous generated project pages
    manifest_path = INV / "generated-projects.json"
    prev = []
    if manifest_path.exists():
        try:
            prev = json.loads(manifest_path.read_text(encoding="utf-8")).get("pages", [])
        except Exception:
            prev = []
    for item in prev:
        p = DOCS / item["path"]
        if p.exists():
            p.unlink()

    project_dirs = sorted([d for d in projects_dir.iterdir() if d.is_dir() and re.match(r"^\d+-", d.name)], key=lambda p: p.name)
    entries = []
    summary_rows = []
    for d in project_dirs:
        readme = d / "README.md"
        text = read(readme) if readme.exists() else ""
        title = d.name
        m = re.search(r"^#\s+(.+)$", text, re.M)
        if m:
            title = re.sub(r"[`*_]", "", m.group(1)).strip()
        desc = first_paragraph(text) if text else ""
        st_code, st_label = status_label(text)
        files = [p for p in sorted(d.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
        files_rel = [p.relative_to(ROOT).as_posix() for p in files]
        page_rel = f"projects/{d.name}.md"
        body = convert_links(text, page_rel, d.relative_to(ROOT).as_posix(), d.name)
        # Avoid duplicate H1? Keep README content but ensure title in header; drop first H1 if present
        body_lines = body.splitlines()
        if body_lines and body_lines[0].startswith("# "):
            body = "\n".join(body_lines[1:]).lstrip("\n")
        page = [HEADER, f"# {title}", ""]
        page.append(f"**Каталог проекта:** [`examples/projects/{d.name}/`]({REPO}/tree/{EDIT_BRANCH}/examples/projects/{d.name}/) · **Статус:** {st_label}")
        page.append("")
        page.append(body if body else "_README не найден._")
        page.append("")
        page.extend(example_source_blocks(d, files))
        page.append('??? info "Все файлы проекта и ресурсы"')
        page.append("")
        for rel in files_rel:
            project_path = (ROOT / rel).relative_to(d).as_posix()
            page.append(f"    - [`{project_path}`]({REPO}/blob/{EDIT_BRANCH}/{quote(rel)})")
        page.append("")
        (DOCS / page_rel).write_text("\n".join(page), encoding="utf-8")
        entries.append({"path": page_rel, "title": title, "project": d.name})
        summary_rows.append((d.name, title, desc, st_code, st_label, page_rel))

    # Add explicit lesson navigation between consecutive practical projects.
    for i, (name, title, desc, st_code, st_label, page_rel) in enumerate(summary_rows):
        if i == 0:
            prev_link, prev_title = "index.md", "К списку проектов"
        else:
            prev_link, prev_title = f"{summary_rows[i - 1][0]}.md", summary_rows[i - 1][1]
        if i == len(summary_rows) - 1:
            next_link, next_title = "../cookbook/index.md", "Cookbook: типовые рецепты"
        else:
            next_link, next_title = f"{summary_rows[i + 1][0]}.md", summary_rows[i + 1][1]
        nav = [
            "",
            '<div class="lesson-nav" markdown>',
            "",
            f"[← {prev_title}]({prev_link}){{ .md-button }}",
            "",
            f"[Далее: {next_title} →]({next_link}){{ .md-button .md-button--primary .lesson-next }}",
            "",
            "</div>",
            "",
        ]
        page_path = DOCS / page_rel
        page_path.write_text(page_path.read_text(encoding="utf-8").rstrip() + "\n" + "\n".join(nav), encoding="utf-8")

    # Templates and S3O examples pages
    for sub, page_name, heading in [
        (EXAMPLES / "templates", "templates.md", "Шаблоны игровых проектов"),
        (EXAMPLES / "s3o", "s3o-examples.md", "Примеры и генераторы S3O"),
    ]:
        rows = []
        body_parts = []
        if sub.exists():
            # Flat example directory with its own README (e.g. examples/s3o/README.md).
            root_readme = sub / "README.md"
            if root_readme.exists():
                text = read(root_readme)
                title = sub.name
                m = re.search(r"^#\s+(.+)$", text, re.M)
                if m:
                    title = re.sub(r"[`*_]", "", m.group(1)).strip()
                desc = first_paragraph(text)
                st_code, st_label = status_label(text)
                rel_folder = sub.relative_to(ROOT).as_posix()
                converted = convert_links(text, f"projects/{page_name}", rel_folder, sub.name)
                c_lines = converted.splitlines()
                if c_lines and c_lines[0].startswith("# "):
                    converted = "\n".join(c_lines[1:]).lstrip("\n")
                body_parts.append(f"## {title}\n\n")
                body_parts.append(f"Каталог: [`{rel_folder}/`]({REPO}/tree/{EDIT_BRANCH}/{rel_folder}/) · Статус: {st_label}\n\n")
                body_parts.append(converted + "\n")
                rows.append((title, desc, st_label, rel_folder))
            for d in sorted(sub.iterdir()):
                if not d.is_dir() or d.name == "generated":
                    continue
                readme = d / "README.md"
                if not readme.exists():
                    continue
                text = read(readme)
                title = d.name
                m = re.search(r"^#\s+(.+)$", text, re.M)
                if m:
                    title = re.sub(r"[`*_]", "", m.group(1)).strip()
                desc = first_paragraph(text)
                st_code, st_label = status_label(text)
                rel_folder = d.relative_to(ROOT).as_posix()
                converted = convert_links(text, f"projects/{page_name}", rel_folder, d.name)
                c_lines = converted.splitlines()
                if c_lines and c_lines[0].startswith("# "):
                    converted = "\n".join(c_lines[1:]).lstrip("\n")
                body_parts.append(f"## {title}\n\n")
                body_parts.append(f"Каталог: [`{rel_folder}/`]({REPO}/tree/{EDIT_BRANCH}/{rel_folder}/) · Статус: {st_label}\n\n")
                body_parts.append(converted + "\n")
                rows.append((title, desc, st_label, rel_folder))
        page = [HEADER, f"# {heading}", ""]
        if rows:
            page.append("| Пример | Описание | Статус | Каталог |")
            page.append("|---|---|---|---|")
            for title, desc, st, rel_folder in rows:
                esc_desc = desc.replace("|", "\\|")
                page.append(f"| {title} | {esc_desc} | {st} | [`{rel_folder}/`]({REPO}/tree/{EDIT_BRANCH}/{rel_folder}/) |")
            page.append("")
            page.extend(body_parts)
        else:
            page.append("_Материалы ещё не добавлены._")
        (out_dir / page_name).write_text("\n".join(page) + "\n", encoding="utf-8")
        entries.append({"path": f"projects/{page_name}", "title": heading, "project": None})

    # Index page
    runtime_count = sum(1 for row in summary_rows if row[3] == "runtime")
    idx = [HEADER, "# Практические проекты", ""]
    idx.append("Постепенно усложняющиеся примеры для Recoil Engine **2026.11.11**. Каждый проект — самостоятельная папка с `README.md`, `modinfo.lua`, определениями и Lua-кодом.")
    idx.append("")
    idx.append("## Что это такое")
    idx.append("")
    idx.append("**Практический проект** — это небольшая законченная Recoil-игра, которую можно скопировать в `games/<name>.sdd`, запустить и разобрать по шагам. Проекты идут от минимального Hello World до небольшой RTS с двумя фракциями, экономикой, ИИ и мультиплеером.")
    idx.append("")
    idx.append("## Зачем это нужно")
    idx.append("")
    idx.append("Если вы уже прошли [первые уроки](../tutorials/index.md), проекты помогут закрепить материал на готовых примерах: посмотреть, как устроены реальные `UnitDef`, оружие, модели S3O, гаджеты, виджеты, HUD и сценарии тестирования.")
    idx.append("")
    idx.append("## Как работать с проектами")
    idx.append("")
    idx.append("1. Выберите проект по таблице ниже и откройте его страницу.")
    idx.append("2. Прочитайте разделы «Назначение», «Структура» и «Запуск» в карточке проекта.")
    idx.append("3. Скопируйте папку в `games/<имя>.sdd` или упакуйте её через `pack.sh`.")
    idx.append("4. Запустите движок и сравните ожидаемый результат из раздела «Ожидаемый результат» с фактическим.")
    idx.append("5. Меняйте параметры по одному и наблюдайте эффект в игре или в `infolog.txt`.")
    idx.append("")
    idx.append("## Статус проверки")
    idx.append("")
    idx.append(
        f"По README проектов **{runtime_count} из {len(summary_rows)}** прошли headless runtime smoke (`spring-headless`, встроенная blank-map `InitBlank=1`): "
        f"движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджеты и `LuaUI` и дошёл до `finished loading and is now ingame`. "
        f"Это не проверяет OpenGL-рендер, отображение HUD и игровой баланс на реальной карте — эта часть остаётся `PARTIAL`."
    )
    idx.append("")
    idx.append("## Список проектов")
    idx.append("")
    idx.append("| № | Проект | Описание | Статус |")
    idx.append("|---|---|---|---|")
    for name, title, desc, st_code, st_label, page_rel in summary_rows:
        esc_desc = desc.replace("|", "\\|")
        idx.append(f"| {name.split('-', 1)[0]} | [{title}]({name}.md) | {esc_desc} | {st_label} |")
    idx.append("")
    idx.append("## Дополнительно")
    idx.append("")
    idx.append("- [Шаблоны проектов](templates.md) — минимальный и расширенный шаблоны.")
    idx.append("- [Примеры и генераторы S3O](s3o-examples.md) — процедурные модели и конвертация.")
    idx.append("- [Cookbook](../cookbook/index.md) и [Tutorials](../tutorials/index.md).")
    idx.append("")
    idx.append("## Следующий шаг")
    idx.append("")
    idx.append("После разбора проектов переходите к [Cookbook: типовые рецепты](../cookbook/index.md) — коротким решениям конкретных задач.")
    idx.append("")
    idx.append('<div class="lesson-nav" markdown>')
    idx.append("")
    idx.append("[← Разработка движка](../engine-development/index.md){ .md-button }")
    idx.append("")
    idx.append("[Далее: Cookbook →](../cookbook/index.md){ .md-button .md-button--primary .lesson-next }")
    idx.append("")
    idx.append("</div>")
    idx.append("")
    (out_dir / "index.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    entries.insert(0, {"path": "projects/index.md", "title": "Практические проекты", "project": None})

    manifest_path.write_text(json.dumps({"pages": entries, "projects": len(project_dirs)}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Root README for examples/projects/ (linked from repo, generated)
    root_readme = ["# Examples: projects", "", "26 постепенно усложняющихся проектов для Recoil Engine 2026.11.11.", "", "| № | Проект | Статус |", "|---|---|---|"]
    for name, title, desc, st_code, st_label, page_rel in summary_rows:
        root_readme.append(f"| {name.split('-', 1)[0]} | [{title}]({name}/README.md) | {st_label} |")
    root_readme.append("")
    root_readme.append("Полная документация проектов включена в сайт (`docs/projects/`).")
    root_readme.append("")
    (projects_dir / "README.md").write_text("\n".join(root_readme), encoding="utf-8")

    print(f"Generated {len(entries)} project/template pages from {len(project_dirs)} projects.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
