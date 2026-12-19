# Agent 32 (часть 2): проекты 14–26

**Статус:** completed (2026-12-19); runtime headless smoke дополнительно
выполнен главным агентом.

## Созданные файлы

- `examples/projects/14-production-chain` … `26-minimal-rts` (267 файлов):
  `modinfo.lua`, `gamedata/{unitdefs,weapondefs,movedefs,sidedata,modrules}.lua`,
  `LuaRules/{main,draw}.lua`, гаджеты, `LuaUI/main.lua`, виджеты, `pack.sh`,
  README; для большинства проектов — процедурные S3O/TGA и
  `tools/generate_assets.py`; для 15 — `.rml`/`.rcss`, для 22 — GLSL-шейдеры,
  для 23–25 — start scripts / LuaAI.

## Проверки

- Все `.lua` синтаксически валидны (`luac -p`), Lua-5.1-несовместимых
  конструкций не найдено.
- Согласованность `buildOptions`, `weapons`, `movementclass`, моделей и
  `startUnit` проверена; 41 S3O-модель провалидирована (`errors=0`).
- `./pack.sh sdz`/`sd7` проверены, архивы очищены от `tools/` и `dist/`.

## Runtime-статус (интегратор)

- Все 13 проектов прошли headless runtime smoke в `spring-headless` 2026.11.11
  с `InitBlank=1` (`VERIFIED_RUNTIME` для загрузки и инициализации Lua).
- Исправлены лишние символы `yardmap` для построек 2×2 (`"oooo oooo"` →
  `"oooo"`), устранено предупреждение `CreateYardMap`; выполнен повторный
  smoke-прогон затронутых проектов.
- Рендер, HUD, сетевое взаимодействие и баланс в полном матче не проверялись
  (`PARTIAL`).
