# Runtime probe game (2026.11.11)

Мини-игра для воспроизводимой проверки фактов о Lua-контекстах в
`spring-headless` 2026.11.11:

```bash
python3 scripts/run_runtime_smoke.py \
  --engine-dir /path/to/recoil_2026.11.11_amd64-linux \
  --project-dir tests/runtime/probe-game \
  --game-type "Doc Probe 1.0" \
  --markers "[PROBE] DONE" \
  --out-log reports/runtime/probe-lua-facts.log
```

Гаджет `LuaRules/main.lua` (synced), `LuaRules/draw.lua` (unsynced) и
`LuaUI/main.lua` выводят наличие/отсутствие глобальных и табличных функций.
Ожидаемые результаты (подтверждены 2026-12-19):

- `CallAsTeam` — глобальная функция в synced/unsynced LuaRules, но
  `Spring.CallAsTeam == nil`;
- `SendToUnsynced` — глобальная функция только в synced LuaRules;
- `Spring.GetUnitCOBValue` / `Spring.SetUnitCOBValue` есть в `Spring`, а
  `Spring.UnitScript.*COBValue == nil`;
- `require`, `package`, `dofile`, `loadfile` удалены в split LuaRules
  synced/unsynced; `io`, `os` доступны только unsynced;
- `debug` в synced — пустая таблица (`debug.traceback == nil`), в unsynced —
  таблица с `traceback`, в LuaUI — с `debug.emulateKeyPress`;
- `SYNCED` доступна только в unsynced LuaRules (`SendToUnsynced` proxy).
