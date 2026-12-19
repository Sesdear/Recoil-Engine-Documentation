# Agent 01–03: введение, установка, структура проекта, шаблоны

**Статус:** completed (2026-12-19)

## Созданные файлы

- `docs/introduction/*` — 9 страниц (index, what-is-recoil, history-and-spring, platforms, architecture-overview, comparison, capabilities-and-limitations, learning-roadmap, development-process).
- `docs/getting-started/*` — 6 страниц (index, first-steps, cli, hello-world, editor-setup, workflow).
- `docs/installation/*` — 11 страниц (index, prebuilt, build-from-source, linux-fedora, linux-debian-ubuntu, linux-other, windows, macos, docker-build-v2, ide-vscode-luals, troubleshooting-build).
- `docs/project-structure/*` — 9 страниц (index, directory-layout, load-order, naming-rules, archives, lua-code-organization, assets-organization, packaging-and-distribution, templates).
- `examples/templates/minimal-game/` — modinfo, gamedata/modrules.lua, LuaRules/{main,draw}.lua, Gadgets/hello_world.lua, LuaUI/{main.lua,Widgets/hello_hud.lua}, pack.sh, README.
- `examples/templates/rts-starter/` — modinfo, gamedata/{unitdefs,weapondefs,movedefs,featuredefs,modrules}.lua, LuaRules + Gadget, LuaUI + HUD, 5 S3O-моделей, TGA-текстура, `tools/generate_assets.py`, pack.sh, README.

## Проверки

- `luac -p` для Lua-файлов шаблонов — успешно.
- `pack.sh sdz` / `pack.sh sd7` — проверены, временные архивы удалены.
- S3O/TGA сгенерированы и сверены с `s3o.h`/`S3OParser.cpp`.
- 260 локальных ссылок и 511 pinned-ссылок в зоне агента валидны.
- Главным агентом дополнительно выполнен runtime smoke-test обоих шаблонов в
  `spring-headless` 2026.11.11 с генератором пустой карты: подтверждены
  загрузка, инициализация LuaRules/LuaUI, `GameStart`, спавн
  `aurora_builder`, `frame=0`. Логи:
  `reports/runtime/minimal-game-headless.log`,
  `reports/runtime/rts-starter-headless.log`. README шаблонов и
  `docs/project-structure/templates.md` обновлены до `VERIFIED_RUNTIME` с
  оговоркой об отсутствии OpenGL-рендера в headless.

## Ограничения/пробелы

- Fedora: официальный список пакетов не подтверждён, помечен `UNVERIFIED`,
  рекомендована контейнерная сборка.
- EmmyLua/recoil-lua-library — `PARTIAL`; GDB/LLDB — `PARTIAL`/`UNVERIFIED`.
- Визуальная часть HUD в headless не проверялась.
- Наблюдалось нефатальное предупреждение `BlockUserWidgets.lua` отсутствует в
  релизном basecontent 2026.11.11 (см. runtime-логи).
