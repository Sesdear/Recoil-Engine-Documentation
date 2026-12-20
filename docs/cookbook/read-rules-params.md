# Читать и записывать RulesParams (данные игры для UI)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Set*RulesParam`, `Get*RulesParam`, `Get*RulesParams`, `losAccess`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Передать из synced-логики произвольные числа/строки/флаги в LuaUI (и другие контексты), не создавая отдельного сетевого протокола: счёт, фазу игры, уровень юнита, прогресс исследования.

## Контекст

- `Spring.SetGameRulesParam`, `SetTeamRulesParam`, `SetPlayerRulesParam`, `SetUnitRulesParam`, `SetFeatureRulesParam` — **synced-only** (`LuaSyncedCtrl.cpp`).
- `Spring.GetGameRulesParam(s)`, `GetTeamRulesParam(s)`, `GetPlayerRulesParam(s)`, `GetUnitRulesParam(s)`, `GetFeatureRulesParam(s)` — доступны для чтения во всех окружениях (с учётом `losAccess` для команд/юнитов/фич).
- `RulesParam` не вызывает событий: UI должен опрашивать их в `DrawScreen`/`Update`/`GameFrame` или получать отдельное уведомление (`SendToUnsynced`/`Script.LuaUI`/сообщения).
- Каждый параметр — плоское значение `number`/`string`/`boolean`; `nil` при записи удаляет параметр. Таблицы/функции не поддерживаются.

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

Гаджет в `GameStart` публикует глобальные `phase`/`round` и обнуляет `score` команд, в `UnitCreated` выставляет параметры танка `veteran_level` (публичный) и `secret_plan` (приватный), в `UnitDestroyed` увеличивает счёт атакующей команды. Команда `/luarules phase <phase>` меняет глобальную фазу и пишет её в лог.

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

Виджет читает `GameRulesParam` `phase`, `TeamRulesParam` `score` своей команды и `UnitRulesParam` `veteran_level` выделенного юнита, затем рисует одну строку в верхней части экрана (в графическом клиенте; headless `DrawScreen` не вызывает).

## Проверка результата

1. Запустите матч с гаджетом и виджетом; в `infolog.txt` не должно быть ошибок загрузки. В графическом клиенте вверху экрана должна появиться строка `phase=build  score=0`.
2. Выполните `/luarules phase battle` — в логе `[rules] phase = battle`, а в HUD строка обновится на `phase=battle`.
3. Создайте `pulse_tank` (из урока 03) и выделите его — в HUD отобразится `selected level=1`; для юнита другого типа или без параметра значение будет `nil`.
4. Уничтожьте вражеский юнит танком другой команды — счёт атакующей команды увеличится, и HUD покажет новое значение `score`.
5. При попытке передать строку `"public"` третьим аргументом вместо таблицы ожидайте Lua-ошибку `number expected`; используйте `{ public = true }`.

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

По умолчанию параметр создаётся с `RULESPARAMLOS_PRIVATE` (читается своей командой/союзниками для team-параметров). **Не передавайте строку `"public"`**: проверка `lua_istable(L, losIndex)` не сработает, выполнится ветка `else` с `luaL_optint`, и передача нечисловой строки приведёт к Lua-ошибке `number expected` (а не к корректной публичной маске). Если нужен публичный доступ, всегда используйте `{ public = true }`.

### Правила использования

- Для GameRulesParam `{ public = true }` не обязателен (глобальные читаются), но безопаснее указывать его явно для единообразия.
- Для UnitRulesParam, который должен видеть LuaUI, используйте `{ public = true }` (или `{ inlos = true }`/`{ inradar = true }` для скрытия информации от врага).
- Не храните в RulesParam таблицы/функции: только скалярные типы. Для сложных структур используйте несколько параметров или `SendToUnsynced` (см. [send-synced-to-unsynced.md](send-synced-to-unsynced.md)).
- Обновляйте параметры по событию/интервалу, а не каждый кадр без изменений; чтение параметра из LuaUI раз в draw-frame дешёвое, но тысячи параметров/юнитов могут накапливаться.

??? note "Внутреннее устройство движка (C++): хранение и маски RulesParam"
    - `SetRulesParam` (`LuaSyncedCtrl.cpp` L1557–L1614) принимает пары `(key, value, losAccess)`; индекс значения проверяется на `number`, `boolean`, `string`, `nil`; для таблицы — `luaL_error("Incorrect arguments...")`, для `nil` — `params.erase(key)` и возврат. Ключ индекса для `GetRulesParam` (`LuaSyncedRead.cpp` L747–L790) проверяется на `losStatus` битовой маской.
    - Маска `losAccess`: если 4-й аргумент — таблица, начинается с `RULESPARAMLOS_PRIVATE` и OR-ит флаги `public` (32), `inlos` (4), `typed` (8), `inradar` (16), `allied` (2); критические два ключа `private` закомментированы. Иначе (не таблица) вызывается `luaL_optint(L, losIndex, param.los)` — для строки Lua 5.1-совместимый `luaL_checkinteger` выдаёт ошибку типа.
    - `LuaRulesParams.h` L14–L29: битовые значения `PRIVATE=1`, `ALLIED=2`, `INLOS=4`, `TYPED=8`, `INRADAR=16`, `PUBLIC=32`; маски `*_MASK` включают младшие состояния (например, `PRIVATE_MASK` включает все биты).
    - `GetTeamRulesParam`/`GetTeamRulesParams` (`LuaSyncedRead.cpp` L1022–L1040, L1187–L1203): для своей/союзной команды добавляют `PRIVATE_MASK`/`ALLIED_MASK`; для врага — только `PUBLIC`. `GetUnitRulesParam`/`GetUnitRulesParams` используют `GetUnitRulesParamLosMask` (`L1088–L1108`): союзный юнит — `PRIVATE_MASK`, союзная команда — `ALLIED_MASK`, `LOS_INLOS` → `INLOS_MASK`, `LOS_PREVLOS|LOS_CONTRADAR` → `TYPED_MASK`, `LOS_INRADAR` → `INRADAR_MASK`, иначе `PUBLIC_MASK`.
    - `GetGameRulesParam(s)` всегда читает с `PRIVATE_MASK` (`L1007–L1011`, L1171–L1175`), поэтому глобальные параметры видимы независимо от `losAccess`.
    - `SetPlayerRulesParam` требует `IsPlayerSynced`; `GetPlayerRulesParam` проверяет `IsPlayerSynced` и права (synced handle/свой игрок/FullRead/конец игры).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Lua-ошибка `number expected` при `Set*RulesParam(..., "public")` | Третий аргумент `losAccess` — таблица; строка попадает в ветку `luaL_optint` | Передавайте таблицу флагов: `{ public = true }` |
| HUD не видит параметр врага/юнита | Параметр без `{ public = true }` или скрыт LOS/радарной маской | Установите `{ public = true }` или нужный флаг (`inlos`, `inradar`) и проверьте видимость юнита |
| Команда `phase` не меняет HUD | Виджет не читает `phase` каждый кадр или не обновился; параметр не установлен | Проверьте `GameStart`/`AddChatAction`, чтение в `DrawScreen` и лог `[rules] phase = ...` |
| `score` не растёт | `UnitDestroyed` не пришёл, `attackerTeam`nil/равен `unitTeam` или команды союзные | Проверьте аргументы `UnitDestroyed` и `AreTeamsAllied`; ведите счёт в synced-гаджете |
| `veteran_level` отсутствует у выделенного юнита | Юнит не `pulse_tank` или параметр не установлен; в LuaUI для врага без LOS может быть скрыт | Проверьте имя `UnitDef`, `UnitCreated` и `{ public = true }` |
| `Set*RulesParam` не работает из LuaUI | Функции установки доступны только в synced | Отправьте запрос через `Spring.SendLuaRulesMsg` в synced-гаджет |

## Ограничения

- `RulesParam` не синхронизирует Lua-таблицы и не вызывает callback в UI; для событий используйте отдельный канал.
- После `/luarules reload` synced-таблица гаджета создаётся заново; если параметры должны сохраняться, читайте их перед перезаписью (`GetTeamRulesParam`/`GetGameRulesParam`) или храните в `GG`.
- `GetPlayerRulesParam`/`SetPlayerRulesParam` не работают для не-synced игроков (например, в некоторых режимах демо/наблюдателей); проверяйте `nil`.
- `GetUnitRulesParam` в LuaUI для вражеского юнита вне LOS/радара вернёт только параметры с `{ public = true }` (маска `PUBLIC`); с `{ inlos = true }`/`{ inradar = true }` параметр откроется только при соответствующем статусе юнита ([`LuaSyncedRead.cpp#L1088`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1088)).
- Скалярные значения ограничены `number`/`string`/`boolean`; `nil` удаляет параметр.

## Связанные разделы

- [../gadgets/communication.md](../gadgets/communication.md) · [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md) · [../lua-api/constants/losmask.md](../lua-api/constants/losmask.md)
- [send-synced-to-unsynced.md](send-synced-to-unsynced.md) · [custom-resource.md](custom-resource.md) · [ui-panel.md](ui-panel.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedCtrl.cpp` L1538–L1705; `rts/Lua/LuaSyncedRead.cpp` L720–L790, L1003–L1288, L1707–L1830; `rts/Lua/LuaRulesParams.h` L14–L39.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
