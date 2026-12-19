# Agent 32 (часть 1): проекты 01–13

**Статус:** completed (2026-12-19); runtime headless smoke дополнительно
выполнен главным агентом.

## Созданные файлы

- `examples/projects/01-hello-world` … `13-custom-economy`: `modinfo.lua`,
  `pack.sh`, `gamedata/modrules.lua`, `LuaRules/main.lua` + `draw.lua`,
  `LuaUI/main.lua`, гаджеты/виджеты, README; для проектов 03–12 —
  процедурные S3O/TGA и `tools/generate_assets.py`.

## Проверки

- `luac -p` — 139 Lua-файлов, ошибок нет.
- Python-генераторы скомпилированы и запущены; 20 S3O-моделей прошли
  `tools/s3o/s3o_tool.py validate` (`errors=0`, ожидаемое `no_texture2`).
- `./pack.sh sdz` и `./pack.sh sd7` проверены; временные архивы удалены.
- Все API сверены с `inventory/lua-api.json`, контексты synced/unsynced/UI
  проверены; ссылки README существуют.

## Runtime-статус (интегратор)

- Все 13 проектов прошли headless runtime smoke в официальном
  `spring-headless` 2026.11.11 со встроенной blank-map (`InitBlank=1`):
  загрузка `modinfo.lua`, `gamedata/`, synced-гаджетов и `LuaUI` до состояния
  `finished loading and is now ingame` (`VERIFIED_RUNTIME` для загрузки).
- Рендер, отображение HUD и игровой баланс на реальной карте не проверялись
  (`PARTIAL`).
- Попутно исправлен лишний `yardmap` 2×2 в проектах 14–26 (см. часть 2) и
  `examples/templates/rts-starter`.
