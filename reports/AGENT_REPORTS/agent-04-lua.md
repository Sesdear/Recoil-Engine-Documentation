# Agent 04: курс Lua и контексты

**Статус:** completed (2026-12-19)

## Созданные файлы

- `docs/lua/index.md`, `syntax-basics.md`, `types-tables.md`,
  `functions-closures-metatables.md`, `coroutines.md`, `modules-errors.md`,
  `memory-gc.md`, `implementation.md`, `contexts-overview.md`,
  `synced-vs-unsynced.md`, `luarules.md`, `luaui.md`, `luagaia.md`,
  `luamenu.md`, `luaintro.md`, `unit-scripts.md`, `lua-cpp-interaction.md`,
  `sandboxing-security.md`, `limitations.md`, `debugging-performance.md`.
- `docs/lua/examples/README.md`, `gadget-counter.lua`,
  `widget-resource-overlay.lua`, `calls-between-contexts.lua`.

## Проверки

- 55 встроенных Lua-блоков и 3 файла примеров проверены через LuaJIT/`luac -p`.
- 1018 ссылок на исходники проверены на pinned commit, существование файлов и
  диапазоны строк.
- Локальные ссылки/якоря внутри `docs/lua/**` валидны.
- Отмечены ключевые runtime-находки: `CallAsTeam` и `SendToUnsynced` —
  глобальные функции (не `Spring.*`); `Spring.GetUnitCOBValue`/
  `SetUnitCOBValue` находятся в `Spring`, а не `Spring.UnitScript`;
  `require` отсутствует, `dofile`/`loadfile` остаются в unsynced-контекстах и
  удалены в split synced/unsynced; `debug` в synced по умолчанию пуст.

## Ограничения/пробелы

- Примеры в реальном матче не запускались (статическая проверка + ссылки на
  runtime-факты отдельных зондов).
- Требуется проверка runtime-утверждений при итоговом аудите.
