# Читать и записывать RulesParams (данные игры для UI)

**Статус:** `VERIFIED_SOURCE` для `Set*RulesParam`, `Get*RulesParam`, `Get*RulesParams`, `losAccess`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Передать из synced-логики произвольные числа/строки/флаги в LuaUI (и другие контексты), не создавая отдельного сетевого протокола: счёт, фазу игры, уровень юнита, прогресс исследования.

## Контекст

- `Spring.SetGameRulesParam`, `SetTeamRulesParam`, `SetPlayerRulesParam`, `SetUnitRulesParam`, `SetFeatureRulesParam` — **synced-only** (`LuaSyncedCtrl.cpp`).
- `Spring.GetGameRulesParam(s)`, `GetTeamRulesParam(s)`, `GetPlayerRulesParam(s)`, `GetUnitRulesParam(s)`, `GetFeatureRulesParam(s)` — доступны для чтения во всех окружениях (с учётом `losAccess` для команд/юнитов/фич).
- `RulesParam` не вызывает событий: UI должен опрашивать их в `DrawScreen`/`Update`/`GameFrame` или получать отдельное уведомление (`SendToUnsynced`/`Script.LuaUI`/сообщения).

## Минимальный пример

### Synced-гаджет

```lua
-- LuaRules/Gadgets/rules_params_example.lua
function gadget:GetInfo()
    return {
        name    = "RulesParams Example",
        desc    = "Публикует фазу игры, счёт команды и уровень юнита",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local scores = {}

function gadget:GameStart()
    -- GameRulesParam: глобальное значение, читается через GetGameRulesParam.
    Spring.SetGameRulesParam("phase", "build")
    Spring.SetGameRulesParam("round", 1, { public = true })

    for _, teamID in ipairs(Spring.GetTeamList()) do
        scores[teamID] = 0
        Spring.SetTeamRulesParam(teamID, "score", 0, { public = true })
    end
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam)
    local ud = UnitDefs[unitDefID]
    if ud and ud.name == "pulse_tank" then
        Spring.SetUnitRulesParam(unitID, "veteran_level", 1, { public = true })
        -- приватный параметр: виден только своей команде/союзникам (по умолчанию private)
        Spring.SetUnitRulesParam(unitID, "secret_plan", "alpha")
    end
end

function gadget:UnitDestroyed(unitID, unitDefID, unitTeam, attackerID, attackerDefID, attackerTeam)
    if attackerTeam and attackerTeam ~= unitTeam and not Spring.AreTeamsAllied(attackerTeam, unitTeam) then
        scores[attackerTeam] = (scores[attackerTeam] or 0) + 1
        Spring.SetTeamRulesParam(attackerTeam, "score", scores[attackerTeam], { public = true })
    end
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("phase", function(cmd, line, words, playerID)
        local nextPhase = words[1] or "battle"
        Spring.SetGameRulesParam("phase", nextPhase, { public = true })
        Spring.Echo("[rules] phase =", nextPhase)
        return true
    end, " <phase>: установить фазу игры")
end
```

### LuaUI-виджет

```lua
-- LuaUI/Widgets/rules_params_ui.lua
function widget:GetInfo()
    return {
        name    = "RulesParams UI",
        desc    = "Показывает phase, score и уровень выбранного юнита",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end
    local vsx, vsy = Spring.GetViewGeometry()
    local phase = Spring.GetGameRulesParam("phase") or "?"
    local teamID = Spring.GetMyTeamID()
    local score = Spring.GetTeamRulesParam(teamID, "score") or 0
    local line = string.format("phase=%s  score=%s", tostring(phase), tostring(score))

    local selected = Spring.GetSelectedUnits()
    local unitID = selected[1]
    if unitID then
        local level = Spring.GetUnitRulesParam(unitID, "veteran_level")
        line = line .. string.format("  selected level=%s", tostring(level))
    end

    gl.Color(1, 1, 1, 1)
    gl.Text(line, 20, vsy - 50, 14, "v")
end
```

## Пояснение

### API

| Функция (synced) | Чтение | Значение и видимость |
|---|---|---|
| `Spring.SetGameRulesParam(name, value?, losAccess?)` | `Spring.GetGameRulesParam(name)`, `Spring.GetGameRulesParams()` | глобальное; `GetGameRulesParam` читает с маской `PRIVATE_MASK` (фактически доступно всем) ([`LuaSyncedCtrl.cpp#L1614`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1614), [`LuaSyncedRead.cpp#L1165`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1165)) |
| `Spring.SetTeamRulesParam(teamID, name, value?, losAccess?)` | `Spring.GetTeamRulesParam(teamID, name)`, `GetTeamRulesParams(teamID)` | для своей/союзной команды — private+allied+public; для врага — только public ([`LuaSyncedCtrl.cpp#L1628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1628), [`LuaSyncedRead.cpp#L1187`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1187)) |
| `Spring.SetUnitRulesParam(unitID, name, value?, losAccess?)` | `Spring.GetUnitRulesParam(unitID, name)`, `GetUnitRulesParams(unitID)` | с учётом `losAccess` и LOS/радара для LuaUI ([`LuaSyncedCtrl.cpp#L1669`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1669), [`LuaSyncedRead.cpp#L1237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1237)) |
| `Spring.SetPlayerRulesParam(playerID, name, value?, losAccess?)` | `Spring.GetPlayerRulesParam(playerID, name)` | только для synced-игроков (`IsPlayerSynced`) ([`LuaSyncedCtrl.cpp#L1654`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1654)) |
| `Spring.SetFeatureRulesParam(featureID, name, value?, losAccess?)` | `Spring.GetFeatureRulesParam(featureID, name)` | аналогично unit, с LOS-масками |

- `value` может быть `number`, `boolean`, `string` или `nil` (nil удаляет параметр из таблицы) ([`LuaSyncedCtrl.cpp#L1557`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1557)). Храните число как число, а не строку, если потом сравниваете/складываете.
- `Get*RulesParams` возвращает таблицу всех доступных параметров (удобно для отладки/дампа).

### `losAccess` в `2026.11.11`: таблица флагов

`losAccess` — **таблица** с булевыми ключами, а не строка ([`LuaSyncedCtrl.cpp#L1583`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1583), [`LuaRulesParams.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14)):

```lua
local masks = {
    { public = true },              -- читается всеми
    { allied = true },              -- плюс союзные команды
    { inlos = true },               -- плюс юниты в LOS
    { inradar = true },             -- плюс юниты в радаре
    { typed = true },               -- плюс «типизированные» (radar/LOS-история)
    { allied = true, inlos = true },-- можно комбинировать
}
```

По умолчанию параметр создаётся с `RULESPARAMLOS_PRIVATE` (читается своей командой/союзниками для team-параметров). **Не передавайте строку `"public"`**: она попадёт в ветку `luaL_optint` и сформирует некорректную маску (часто `0`, из-за чего параметр не прочитается даже своим UI).

### Правила использования

- Для GameRulesParam `{ public = true }` не обязателен (глобальные читаются), но безопаснее указывать его явно для единообразия.
- Для UnitRulesParam, который должен видеть LuaUI, используйте `{ public = true }` (или `{ inlos = true }`/`{ inradar = true }` для скрытия информации от врага).
- Не храните в RulesParam таблицы/функции: только скалярные типы. Для сложных структур используйте несколько параметров или `SendToUnsynced` (см. [send-synced-to-unsynced.md](send-synced-to-unsynced.md)).
- Обновляйте параметры по событию/интервалу, а не каждый кадр без изменений; чтение параметра из LuaUI раз в draw-frame дешёвое, но тысячи параметров/юнитов могут накапливаться.

## Ограничения

- `RulesParam` не синхронизирует Lua-таблицы и не вызывает callback в UI; для событий используйте отдельный канал.
- После `/luarules reload` synced-таблица гаджета создаётся заново; если параметры должны сохраняться, читайте их перед перезаписью (`GetTeamRulesParam`/`GetGameRulesParam`) или храните в `GG`.
- `GetPlayerRulesParam`/`SetPlayerRulesParam` не работают для не-synced игроков (например, в некоторых режимах демо/наблюдателей); проверяйте `nil`.
- `GetUnitRulesParam` в LuaUI для вражеского юнита вне LOS/радара вернёт только параметры с `{ public = true }` (маска `PUBLIC`); с `{ inlos = true }`/`{ inradar = true }` параметр откроется только при соответствующем статусе юнита ([`LuaSyncedRead.cpp#L1088`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1088)).

## Связанные разделы

- [../gadgets/communication.md](../gadgets/communication.md) · [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md) · [../lua-api/constants/losmask.md](../lua-api/constants/losmask.md)
- [send-synced-to-unsynced.md](send-synced-to-unsynced.md) · [custom-resource.md](custom-resource.md) · [ui-panel.md](ui-panel.md)
