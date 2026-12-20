# Создать юнит

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для сигнатуры и ограничений `Spring.CreateUnit`; пример проверен статически (`luac -p`), **в движке не запускался** (`PARTIAL`).

## Задача

Создать юнит в заданной точке карты из synced-кода (гаджета `LuaRules`), например при старте матча, по событию или из скриптового AI.

## Контекст

- Только **synced** (`LuaRules/Gadgets/*.lua`, `LuaGaia` synced): в `LuaUI` и unsynced-части `LuaRules` функции `Spring.CreateUnit` нет.
- Функция требует прав на управление командой: в synced `LuaRules` обычно `FullCtrl`; иначе `teamID` должен совпадать с управляемой командой.
- Учитывается лимит юнитов команды (`CanBuildUnit`); при достижении лимита или ошибке загрузки возвращается `nil`.
- `Spring.CreateUnit` **не вызывает** `AllowUnitCreation`: этот call-in срабатывает только в штатной постройке (фабрика/строитель). Если нужно запретить и скриптовый спавн, проверяйте условие в своём коде до вызова `CreateUnit` или реагируйте на `UnitCreated`.

## Минимальный пример

```lua
-- LuaRules/Gadgets/spawn_starter.lua
function gadget:GetInfo()
    return {
        name    = "Spawn Starter",
        desc    = "Создаёт по одному юниту на стартовой позиции каждой команды",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local UNIT_NAME = "light_turret"

function gadget:GameStart()
    if #Spring.GetAllUnits() > 0 then
        return
    end
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then
            local x, y, z = Spring.GetTeamStartPosition(teamID)
            if x and z then
                y = y or Spring.GetGroundHeight(x, z)
                local unitID = Spring.CreateUnit(UNIT_NAME, x, y, z, "south", teamID)
                if unitID then
                    Spring.Echo("[spawn] created", UNIT_NAME, unitID, "for team", teamID)
                end
            end
        end
    end
end
```

В `GameStart` пример проверяет, что в матче ещё нет юнитов, затем для каждой команды, кроме Gaia, берёт стартовую позицию (`Spring.GetTeamStartPosition`), при необходимости высоту земли и создаёт `light_turret` (юнит из [урока 02](../tutorials/02-first-unit.md)). Если `CreateUnit` вернул `nil`, сообщение не выводится.

## Проверка результата

1. Убедитесь, что в игре определён `light_turret` (или замените `UNIT_NAME` на существующий `UnitDef`), а `LuaRules/main.lua` и `draw.lua` подключают обработчик гаджетов.
2. Запустите новый матч без предварительно созданных юнитов. Ожидаемо в `infolog.txt` для каждой не-Gaia команды появится строка `[spawn] created light_turret <unitID> for team <teamID>`, а на карте — юнит на стартовой позиции.
3. Если в матче уже есть юниты, `GameStart` завершится без спавна (условие `#Spring.GetAllUnits() > 0`).
4. Проверьте, что юнит виден и им можно управлять; при ошибке имени `UnitDef` в логе будет Lua-ошибка `bad unitDef name`, а при достигнутом лимите юнитов команды `CreateUnit` вернёт `nil`.

## Пояснение

### Сигнатура

Сигнатура `Spring.CreateUnit` ([`LuaSyncedCtrl.cpp#L1853`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1853)):

```text
Spring.CreateUnit(
    unitDef,          -- string (имя UnitDef) или integer (UnitDefID)
    posX, posY, posZ, -- координаты в elmos; позиция вне карты обрезается (clamp)
    facing,           -- "south" | "east" | "north" | "west" или 0..3
    teamID?,          -- по умолчанию CtrlTeam(L)
    build?,           -- true: нанофрейм с buildProgress = 0 (по умолчанию false)
    flattenGround?,   -- выравнивать ли землю под юнитом (по умолчанию true)
    unitID?,          -- запрошенный UnitID (по умолчанию -1 — автоматически)
    builderID?        -- ID строителя (по умолчанию -1)
) -> UnitID? unitID
```

- Строки `facing` разбираются по первой букве `S/E/N/W` без учёта регистра, числа ограничиваются диапазоном `0..3` ([`LuaUtils.cpp#L1258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1258)).
- Для неизвестного `unitDef` выбрасывается Lua-ошибка (`bad unitDef name/ID`); `nil` возвращается, если не пройден лимит или загрузка не удалась ([`LuaSyncedCtrl.cpp#L1860`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1860)).
- `Spring.GetTeamStartPosition(teamID)` возвращает стартовую позицию команды ([`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp)); при отсутствии валидной стартовой позиции координаты могут быть `nil`.
- Созданный юнит проходит `UnitCreated(unitID, unitDefID, teamID, builderID)`, а для готового юнита (`build = false`) сразу затем `UnitFinished(unitID, unitDefID, teamID)`. `AllowUnitCreation` при этом не вызывается: он относится к путям `CBuilderCAI::ExecuteBuildCmd` и `CFactory::QueueBuild` ([`LuaHandle.cpp#L1123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1123), [`Unit.cpp#L407`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L407)).

### Альтернатива: выдать команду строителю или фабрике

Если юнит должен строиться по правилам игры, вместо прямого `CreateUnit` отдайте приказ постройки. В Recoil приказ постройки кодируется **отрицательным** `cmdID = -unitDefID`; отдельной константы `CMD.BUILD` нет. Сначала найдите числовой `UnitDefID`:

```lua
-- UnitDefNames создаётся setupdefs.lua менеджера аддонов (basecontent):
local unitDefID = UnitDefNames[UNIT_NAME] and UnitDefNames[UNIT_NAME].id
```

`UnitDefs` индексируется числовым `UnitDefID`; если вы не уверены, что `UnitDefNames` доступна в вашем окружении, найдите ID один раз при инициализации:

```lua
local unitDefID
for id, ud in pairs(UnitDefs) do
    if ud.name == UNIT_NAME then
        unitDefID = id
        break
    end
end
```

После этого:

```lua
-- Строителю: обязательны координаты и facing (0..3)
Spring.GiveOrderToUnit(builderID, -unitDefID, { x, y, z, facing or 0 }, 0)

-- Фабрике: параметры не нужны, команда встаёт в commandQue
Spring.GiveOrderToUnit(factoryID, -unitDefID, {}, 0)
```

Для строителя `CBuilderCAI::GiveCommandReal` требует как минимум 3 параметра позиции (`x, y, z`) и принимает 4-й `facing`; фабрика (`CFactoryCAI`) обрабатывает отрицательный `cmdID` как заказ производства без параметров. Команда проходит через `AllowCommand`, а также может обрабатываться `CommandFallback`; подробнее — [../units/commands.md](../units/commands.md) и [../units/builders-and-factories.md](../units/builders-and-factories.md).

??? note "Внутреннее устройство движка (C++): CreateUnit и постройка"
    - `LuaSyncedCtrl::CreateUnit` (`LuaSyncedCtrl.cpp` L1853–L1950): `lua_israwstring`/`lua_israwnumber` выбирают `GetUnitDefByName`/`GetUnitDefByID` (при `nullptr` — Lua-ошибка `bad unitDef name/ID`); позиция читается через `luaL_checkfloat` (позже `CUnit::PreInit` клампит её в границы карты); `ParseFacing` разбирает направление; `teamID = luaL_optint(L, 6, CtrlTeam(L))`; без `FullCtrl` команда должна совпадать с `CtrlTeam`; `unitHandler.CanBuildUnit` проверяет лимит юнитов; `LoadUnit` создаёт юнит, затем возвращается `unit->id` или 0 значений (`nil`).
    - `LoadUnit` создаёт `CUnit`, который в `CUnit::Init` вызывает `eventHandler.UnitCreated(this, builder)`; для готового (`!beingBuilt`) юнита `FinishedBuilding(true)` вызывает `eventHandler.UnitFinished(this)` в том же кадре (`Unit.cpp` L402–L465).
    - `AllowUnitCreation` вызывается только в `CBuilderCAI::ExecuteBuildCmd` (`BuilderCAI.cpp` L606–L720, с `BuildInfo` и аргументами `x,y,z,facing`) и `CFactory::QueueBuild` (`Factory.cpp` L313–L335, с `buildInfo == nullptr`, только 3 аргумента; см. также [`LuaHandleSynced.cpp#L654`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L654)). В `CreateUnit` хука `AllowUnitCreation` нет.
    - Заказ постройки: `CBuilderCAI::GiveCommandReal` ищет `c.GetID()` в `buildOptions` (ключи — отрицательные `-unitDefID`), требует `GetNumParams() >= 3`, при 4 параметрах читает `facing`; `CFactoryCAI::GiveCommandReal` при `cmdID < 0`, отсутствующем в `buildOptions`, игнорирует заказ, а для известного отрицательного `cmdID` ставит его в очередь; `CMD_BUILD` в `Command.h`/`LuaConstCMD` отсутствует.
    - Источники: `LuaUtils.cpp` L1258 (`ParseFacing`); `LuaSyncedRead.cpp` (`GetTeamStartPosition` L1586–L1610); `BuilderCAI.cpp` L471–L525; `FactoryCAI.cpp` L162–L245; `Command.h`. Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `bad unitDef name` / Lua-ошибка | `UNIT_NAME` не совпадает с именем `UnitDef` или `UnitDef` удалён загрузчиком из-за отсутствующей модели | Проверьте `UnitDefs`/`UnitDefNames`, имя модели в `objects3d/` и лог `infolog.txt` |
| Юнит не появляется, сообщения `[spawn]` нет | `GameStart` не сработал, `#Spring.GetAllUnits() > 0`, нет стартовой позиции или достигнут лимит | Проверьте загрузку гаджета, `GameStart`, `GetTeamStartPosition` и лимит команды; `CreateUnit` возвращает `nil` |
| Гаджет спавнит юнитов в LuaUI/`draw.lua` | `CreateUnit` доступен только в synced | Добавьте `gadgetHandler:IsSyncedCode()` и перенесите вызов в synced-ветку |
| Другой гаджет с `AllowUnitCreation` не запрещает `CreateUnit` | `CreateUnit` не вызывает `AllowUnitCreation` | Проверьте условие в своём коде до `CreateUnit` или обработайте `UnitCreated` |
| Приказ `GiveOrderToUnit(factoryID, CMD.BUILD, ...)` не работает | `CMD.BUILD` не существует; нужен отрицательный `cmdID = -unitDefID` | Используйте `-unitDefID`; строителю передайте `{x,y,z,facing}`, фабрике `{}` |
| `CreateUnit` создаёт юнит вне видимой области/на другом конце карты | Координаты переданы в неверных единицах или перепутаны оси | Координаты `posX, posY, posZ` — мировые elmos; проверьте `x, y, z` и `Spring.GetGroundHeight(x, z)` |

## Ограничения

- `CreateUnit` не вызывает `AllowUnitCreation`, но проверяет `CanBuildUnit` (лимит юнитов команды); при достижении лимита возвращает `nil`. Если другой гаджет должен запрещать и скриптовый спавн, проверяйте условие самостоятельно.
- Не создавайте юниты из `DrawScreen`/`Update` LuaUI — там функции нет.
- Для детерминированного спавна в мультиплеере вызывайте `CreateUnit` из synced-логики в одинаковом порядке у всех клиентов (например, в `GameFrame`, `GameStart` или по сетевой команде), а не из локального таймера.
- Неизвестный `unitDef` вызывает Lua-ошибку, а не тихий возврат `nil`.

## Связанные разделы

- [../units/lifecycle.md](../units/lifecycle.md) · [../units/what-is-unit.md](../units/what-is-unit.md) · [../gadgets/lifecycle.md](../gadgets/lifecycle.md)
- [destroy-unit.md](destroy-unit.md) · [detect-unit-created.md](detect-unit-created.md) · [../units/builders-and-factories.md](../units/builders-and-factories.md)

??? info "Источники и проверка достоверности"
    - `LuaSyncedCtrl.cpp` L1853–L1950; `LuaSyncedRead.cpp` L1586–L1610; `Unit.cpp` L402–L465; `BuilderCAI.cpp` L471–L525, L606–L720; `Factory.cpp` L313–L335; `FactoryCAI.cpp` L162–L245; `BuilderCAI.cpp` L688; `LuaHandleSynced.cpp` L652–L700.
    - Статус: `VERIFIED_SOURCE`; пример проверен статически (`luac -p`), в движке не запускался (`PARTIAL`).
