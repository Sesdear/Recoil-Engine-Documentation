# Строительство

Чтобы проверить стройку, сначала добейтесь, чтобы один строитель смог поставить одно здание. Если команда есть, но прогресс стоит, проверьте запас ресурсов. Если кнопки нет — проверьте список построек, а не скорость строительства.

Этот раздел объясняет нативную систему строительства Recoil Engine `2026.11.11`: как `UnitDef` становится строителем или фабрикой, как `yardMap` и `buildOptions` определяют площадку и доступные заказы, как строитель ставит здание, а фабрика ведёт очередь и выпускает юнитов. Сначала вы создадите строителя, фабрику и простого юнита, проверите очередь в игре, а затем найдёте карту остальных страниц раздела.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Раздел описывает нативную систему строительства: `CBuilder`, `CFactory`, `CBuilderCAI`, `CFactoryCAI`, `CUnitLoader`, `UnitDef`, `BuildInfo`, `CGameHelper` и синхронизированные `Allow*` call-in'ы. Примеры ниже иллюстративные (`PARTIAL`: сверены с API и исходниками, но отдельно в движке не запускались).

## Что это такое

**Строительство** — процесс создания юнита или здания за ресурсы команды с течением времени. В Recoil Engine есть два исполнителя:

- **Строитель** (`builder = true`) — обычно мобильный или неподвижный юнит, который ставит здания и может ремонтировать/реклеймить/ассистить. Он получает команду с отрицательным `cmdID = -unitDefID` и координатами площадки.
- **Фабрика** — неподвижный строитель с непустым `yardMap`; по умолчанию движок сам выставляет `isFactory = true`. Фабрика принимает заказы `-unitDefID` без координат, строит нанофрейм внутри двора и выпускает готового юнита.

Во время стройки существует **нанофрейм** — недостроенный `CUnit` с `beingBuilt = true`, который растёт по мере вливания **build power** (`workerTime` строителя или фабрики) и списания стоимости.

## Зачем это нужно

В RTS-игре нужно, чтобы:

- мобильный строитель мог поставить фабрику или солнечную панель на подходящей площадке;
- фабрика показывала кнопки доступных юнитов (`buildOptions`) и держала очередь производства;
- `yardMap` обозначал, где может стоять здание, а где фабрика выпускает юнитов через открытый двор (`c`);
- игра могла запретить постройку через `AllowUnitCreation`/`AllowCommand`, разблокировать кнопку технологии или проверить очередь через Lua.

Понимание этих полей и порядка вызовов избавляет от классических проблем: «строитель не строи́т», «фабрика не появляется», «заказ не ставится в очередь» или «юнит застрял в воротах».

## Как это работает

Упрощённая последовательность:

```mermaid
flowchart TD
    UD["UnitDef: builder, workertime, builddistance,<br/>yardmap, buildoptions"] --> KIND{"Какой это юнит?"}
    KIND -->|"builder + immobile + yardMap"| FACT["CFactory + CFactoryCAI"]
    KIND -->|"builder + workerTime > 0"| BUILD["CBuilder + CBuilderCAI"]
    KIND -->|"иначе"| UNIT["CUnit + CCommandAI"]
    BUILD --> PLACE["Заказ -unitDefID + позиция<br/>TestBuildOrder → StartBuild"]
    FACT --> QUEUE["Очередь -unitDefID<br/>QueueBuild → StartBuild"]
    PLACE --> NANO["Нанофрейм (beingBuilt)<br/>AddBuildPower(buildSpeed)"]
    QUEUE --> NANO
    NANO -->|"buildProgress >= 1"| DONE["FinishedBuilding → UnitFinished"]
    QUEUE -->|"FinishBuild"| OUT["AssignBuildeeOrders → UnitFromFactory"]
```

Ключевые понятия:

- **`builder = true`** сам по себе ещё не делает юнит строителем: движок проверяет `IsBuilderUnit()` = `builder && buildSpeed > 0 && buildDistance > 0`.
- **`workertime`** задаёт скорость строительства; в Lua `UnitDefs[id]` это поле называется `buildSpeed`.
- **`builddistance`** — дистанция, с которой строитель начинает работу (по умолчанию `128`, минимум `38`).
- **`yardmap`** — карта клеток площадки здания/фабрики; пустая строка означает, что юнит не считается зданием.
- **`buildoptions`** — список имён `UnitDef`, которые строитель или фабрика могут строить. Для фабрики каждая опция становится кнопкой с `id = -unitDefID`.
- **Фабрика по умолчанию** — это `IsBuilderUnit() && IsBuildingUnit()`, то есть неподвижный строитель с непустым `yardmap`; явный `isFactory = true` без этих условий сбрасывается с предупреждением.
- **Заказ строителя** обязан содержать минимум три координаты позиции (`x, y, z`) и опционально `facing`. Заказ фабрики параметров позиции не требует.
- **Очередь и rally**: у фабрики есть `commandQue` (заказы производства и служебные команды) и `newUnitCommands` (приказы, которые получат выпущенные юниты). Множители: `SHIFT` ×5, `CTRL` ×20.

### Символы `yardmap`

`xsize`/`zsize` задаются `footprintX`/`footprintZ` в единицах TA (умножаются на `SPRING_FOOTPRINT_SCALE = 2`). Строка `yardMap` может начинаться с `h` (high-res: один символ на клетку `SQUARE_SIZE`); без `h` карта в 2 раза грубее и затем апскейлится 2:1. Символы ([`UnitDef.cpp#L848-L895`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L848-L895), [`SolidObject.h#L36-L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.h#L36-L55), `VERIFIED_SOURCE`):

| Символ | `YardmapStates` | Смысл |
|---|---|---|
| `y` | `YARDMAP_OPEN` (0) | Всегда свободно: проходимо и застраиваемо |
| `s` | `YARDMAP_STACKABLE` (1) | Можно ставить поверх заблокированной клетки |
| `j` | `YARDMAP_GEOSTACKABLE` (2) | То же + требуется геотермаль (`needGeo`) |
| `c` | `YARDMAP_YARD` (4) | Проходимо, когда двор фабрики открыт |
| `i` | `YARDMAP_YARDINV` (8) | Проходимо, когда двор закрыт |
| `u` | `YARDMAP_UNBUILDABLE` (16) | Проходимо, но не застраиваемо |
| `b` | `YARDMAP_BUILDONLY` (32) | Застраиваемо, но не проходимо |
| `e` | `YARDMAP_EXITONLY` (64) | Закрыто для входа и для застройки |
| `g` | `YARDMAP_GEO` (= `BLOCKED`) | Блокирует, выставляет `needGeo = true` |
| `w`, `x`, `f`, `o` | `YARDMAP_BLOCKED` | Всегда блокирует (по умолчанию для незаданных клеток) |

`buildingMask` (по умолчанию `1`) — 16-битная маска, проверяемая по `buildingMaskMap` при размещении; клетки можно менять в Lua через `Spring.SetSquareBuildingMask(x, z, mask)` ([`LuaSyncedCtrl.cpp#L7266-L7285`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7266-L7285), `VERIFIED_SOURCE`).

## Практическая реализация

Создадим в `minimal-game.sdd` (из [урока 01](../tutorials/01-first-game.md) и [урока 02](../tutorials/02-first-unit.md)) три `UnitDef` и проверочный гаджет:

- `factory_builder` — мобильный строитель, который умеет построить фабрику;
- `factory` — здание 4×4 с `yardMap` и `buildOptions = { "factory_tank" }`; движок автоматически считает его фабрикой;
- `factory_tank` — мобильный продукт фабрики (пока без оружия);
- `build_check` — synced-гаджет, который находит фабрику, печатает очередь и заказывает один танк.

Структура файлов:

```text
minimal-game.sdd/
├── units/
│   ├── factory_builder.lua     # мобильный строитель (builder = true)
│   ├── factory.lua             # фабрика: builder + yardMap + buildOptions
│   └── factory_tank.lua        # продукт фабрики
├── gamedata/
│   └── movedefs.lua            # класс движения ground_small (из урока 03)
├── LuaRules/Gadgets/
│   └── build_check.lua         # проверка очереди фабрики
├── objects3d/starter_tank.s3o  # уже есть из урока 02
└── weapons/noweapon.lua        # уже есть из урока 02
```

Порядок действий:

1. Убедитесь, что в `gamedata/movedefs.lua` есть класс `ground_small` (как в [уроке 03](../tutorials/03-first-weapon.md) или в проекте [`11-factory`](../projects/11-factory.md)).
2. Создайте `units/factory_builder.lua`, `units/factory.lua` и `units/factory_tank.lua` из раздела [«Пример кода»](#пример-кода).
3. Создайте `LuaRules/Gadgets/build_check.lua` (там же).
4. Запустите игру, выполните `/cheat` и `/give factory_builder`. Выберите строителя: в панели команд должна появиться кнопка постройки `Factory`. Поставьте её на ровную площадку и дождитесь завершения.
5. Гаджет сам заметит фабрику и закажет один `factory_tank`; следите за `infolog.txt`. Для быстрой проверки без постройки можно сразу выполнить `/give factory`.

### Проверка в игре

В `infolog.txt` должны появиться строки вида:

```text
[build-check] factory <unitID> factory queue 0
[build-check] order factory_tank ok=true
[build-check] factory <unitID> factory queue 1
```

Ожидаемое поведение:

- После `/give factory_builder` в игре есть мобильный строитель с кнопкой постройки фабрики.
- Поставленная фабрика занимает площадку 4×4 (низкоуровневый `yardmap` 4×4 символа) и после завершения получает `isFactory() == true`.
- Гаджет видит пустую `commandQue`, ставит заказ `-UnitDefNames["factory_tank"].id`, после чего `Spring.GetFactoryCommandCount(factoryID)` становится `1`.
- Через несколько секунд фабрика выпускает танк; если в моде нет оружия у танка, он просто остаётся управляемой единицей.

## Пример кода

### 1. Мобильный строитель `units/factory_builder.lua`

```lua
-- units/factory_builder.lua (иллюстративно; использует starter_tank.s3o и noweapon)
return {
    factory_builder = {
        name        = "Factory Builder",
        description = "Мобильный строитель: строит фабрику factory.",
        objectname  = "starter_tank.s3o",
        script      = "none.lua",

        health    = 350,
        metalcost = 70,
        energycost = 40,
        buildtime = 120,
        sightdistance = 350,
        footprintx = 1,
        footprintz = 1,

        canmove       = true,
        speed         = 72,
        maxacc        = 0.2,
        maxdec        = 0.25,
        turnrate      = 900,
        movementclass = "ground_small",

        canattack  = false,
        canguard   = true,
        canpatrol  = true,
        canrepair  = true,
        canreclaim = true,
        canassist  = true,

        builder       = true,
        workertime    = 30,
        builddistance = 160,
        buildoptions  = { "factory" },

        explodeas      = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

`builder = true` вместе с `workertime > 0` и `builddistance > 0` делает юнит `IsBuilderUnit()`. Наличие `speed`/`canmove`/`movementclass` делает его мобильным; без `MoveDef` `ground_small` юнит не движется и не сможет подойти к площадке.

### 2. Фабрика `units/factory.lua`

```lua
-- units/factory.lua (иллюстративно; использует starter_tank.s3o и noweapon)
return {
    factory = {
        name        = "Factory",
        description = "Фабрика: производит factory_tank.",
        objectname  = "starter_tank.s3o",
        script      = "none.lua",

        health    = 1500,
        metalcost = 300,
        energycost = 250,
        buildtime = 400,
        sightdistance = 380,

        footprintx = 4,
        footprintz = 4,
        yardmap    = "oocc oocc oocc oocc",

        canmove   = false,
        canattack = false,

        builder       = true,
        workertime    = 80,
        builddistance = 160,
        buildoptions  = { "factory_tank" },

        explodeas      = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

Что важно в этом определении:

- `canmove = false` (и отсутствие `speed`/`movementclass`) делает юнит неподвижным.
- `footprintx = footprintz = 4` даёт размер площадки `8×8` клеток движка; низкоуровневый `yardmap` содержит `4×4 = 16` символов. Пробелы игнорируются: строка `"oocc oocc oocc oocc"` задаёт по две заблокированные клетки `o` и две клетки двора `c` в каждой строке.
- `builder = true`, `workertime = 80`, `builddistance = 160` и непустой `yardmap` автоматически дают `isFactory = true`; задавать `isfactory = true` вручную не обязательно (и вредно, если не выполнены условия).
- `buildoptions = { "factory_tank" }` создаёт в `CFactoryCAI` кнопку заказа с `id = -UnitDefNames["factory_tank"].id`.

### 3. Продукт фабрики `units/factory_tank.lua`

```lua
-- units/factory_tank.lua (иллюстративно; использует starter_tank.s3o и noweapon)
return {
    factory_tank = {
        name        = "Factory Tank",
        description = "Простой танк, выпускаемый фабрикой.",
        objectname  = "starter_tank.s3o",
        script      = "none.lua",

        health    = 400,
        metalcost = 100,
        energycost = 80,
        buildtime = 120,
        sightdistance = 340,
        footprintx = 2,
        footprintz = 2,

        canmove       = true,
        speed         = 80,
        maxacc        = 0.2,
        maxdec        = 0.2,
        turnrate      = 700,
        movementclass = "ground_small",

        canattack = false,

        explodeas      = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

Этот юнит является продуктом `factory`; он мобилен, но пока не умеет стрелять. Чтобы добавить оружие, подключите `WeaponDef` из [урока 03](../tutorials/03-first-weapon.md) через поле `weapons`.

### 4. Гаджет проверки `LuaRules/Gadgets/build_check.lua`

```lua
-- LuaRules/Gadgets/build_check.lua
function gadget:GetInfo()
    return {
        name    = "Build Check",
        desc    = "Проверяет фабрику и ставит один factory_tank в очередь",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local TANK_DEF = UnitDefNames["factory_tank"]
local ordered = {} -- factoryID -> true

function gadget:GameFrame(frame)
    if frame % 30 ~= 0 then -- раз в секунду при GAME_SPEED = 30
        return
    end

    for _, teamID in ipairs(Spring.GetTeamList()) do
        for _, unitID in ipairs(Spring.GetTeamUnits(teamID) or {}) do
            local defID = Spring.GetUnitDefID(unitID)
            local ud = defID and UnitDefs[defID]
            if ud and ud.isFactory() and not ordered[unitID] then
                local count = Spring.GetFactoryCommandCount(unitID) or 0
                Spring.Echo("[build-check] factory", unitID, ud.name, "queue", count)
                if count == 0 and TANK_DEF then
                    local ok = Spring.GiveOrderToUnit(unitID, -TANK_DEF.id, {}, 0)
                    Spring.Echo("[build-check] order", TANK_DEF.name, "ok=" .. tostring(ok))
                    ordered[unitID] = true
                end
            end
        end
    end
end
```

Обратите внимание на `ud.isFactory()`: в Lua `UnitDefs[id].isFactory` — это функция-предикат, а не булево поле. Если написать `if ud.isFactory then`, условие всегда будет истинным.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `builder` | bool | `false` | Разрешает юниту строить; итоговый `IsBuilderUnit()` требует ещё `buildSpeed > 0` и `buildDistance > 0` | `builder = true` |
| `workertime` (`workerTime`) | number | `0` | Скорость строительства (в Lua `UnitDefs[id].buildSpeed`); для фабрики — её build power | `workertime = 80` |
| `builddistance` (`buildDistance`) | number | `128` (минимум `38`) | Дистанция, с которой строитель работает | `builddistance = 160` |
| `buildrange3d` (`buildRange3D`) | bool | `false` | 3D-проверка дистанции (сфера) вместо 2D-цилиндра | `buildrange3d = true` |
| `yardmap` | string | `""` | Карта клеток здания/двора; непустая строка нужна для `IsBuildingUnit()` | `yardmap = "oocc oocc oocc oocc"` |
| `footprintx`, `footprintz` | int | `1` | Размер площадки в единицах TA (умножается на `SPRING_FOOTPRINT_SCALE = 2`) | `footprintx = 4` |
| `buildoptions` (`buildOptions`) | table | `{}` | Список имён `UnitDef`, доступных для постройки | `buildoptions = { "factory_tank" }` |
| `isfactory` (`isFactory`) | bool | `IsBuilderUnit() && IsBuildingUnit()` | Делает юнит фабрикой; явный `true` без условий сбрасывается с предупреждением | не задавать вручную |
| `canassist` (`canAssist`) | bool | `builder` | Разрешает помогать другим строителям/фабрикам | `canassist = true` |
| `canbeassisted` (`canBeAssisted`) | bool | `true` | Можно ли ассистить стройку этого юнита | `canbeassisted = false` для уникальных зданий |
| `canrepair` / `canreclaim` | bool | `builder && скорость > 0` | Разрешает ремонт/реклейм | `canrepair = true` |
| `canmove`, `speed`, `movementclass` | bool/number/string | `false`/`0`/— | Для мобильного строителя/продукта нужен `MoveDef` | `canmove = true`, `movementclass = "ground_small"` |
| `fullhealthfactory` (`fullHealthFactory`) | bool | `false` | Фабрика не выпускает юнит, пока не восстановит полное здоровье | `fullhealthfactory = true` |
| `maxThisUnit` | int | `MAX_UNITS` | Лимит юнитов данного типа у команды | `maxThisUnit = 10` |
| `levelground` (`levelGround`) | bool | `true` | Выравнивать рельеф под зданием при постройке | `levelground = true` |
| `canCapture`, `canResurrect` | bool | `false` | Разрешают захват/ресёррект строителем | `canCapture = true` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Строитель создан, но не строит | `builder = true`, но `workertime = 0` или `builddistance` слишком мал | Проверьте `UnitDefs[id].buildSpeed > 0` и `buildDistance >= 38`; добавьте `workertime` и `builddistance` |
| Фабрика не считается фабрикой | Нет неподвижности, пустой `yardmap` или `workertime = 0`; либо задан только `isfactory = true` | Убедитесь, что `canmove = false`, `footprintx/z` и `yardmap` заданы, есть `builder` и `workertime`; проверьте `ud.isFactory()` и `infolog.txt` |
| Кнопки постройки отсутствуют | В `buildoptions` указано неверное имя `UnitDef` или список пуст | Имена должны совпадать с ключами `units/*.lua`; неизвестное имя даёт `content_error` при загрузке фабрики |
| Здание не помещается на площадку | Размер `yardmap` не совпадает с низкоуровневым размером footprint | Для `footprintx = 4` нужно `4×4` символов (например, `"oocc oocc oocc oocc"`); пустой yardmap делает юнит не-зданием |
| Заказ фабрики не появляется в очереди | `AllowUnitCreation`/`AllowCommand` запретили, достигнут `maxThisUnit`/лимит, нет ресурсов или заказ на не-фабрику | Проверьте `Spring.GetFactoryCommandCount`, лог `AllowUnitCreation`, `GetTeamResources`, `ud.isFactory()` |
| Очередь читается пустой, хотя заказы есть | `GetUnitCommands` у фабрики читает `newUnitCommands` (rally), а не производство | Используйте `Spring.GetFactoryCommands`/`GetFactoryCommandCount`/`GetFactoryCounts` |
| Удаление заказа снимает rally, а не производство | `CMD.REMOVE` без `CMD.OPT_CTRL` работает с `newUnitCommands` | Передавайте `CMD.OPT_CTRL` (+ `CMD.OPT_ALT` для фильтра по `-unitDefID`) |
| `ud.isBuilder` всегда истинно в Lua | Это функция, а не boolean | Вызывайте `ud.isBuilder()` и `ud.isFactory()` |
| Отмена производства вернула меньше металла/энергии | `StopBuild` возвращает только металл `cost.metal * buildProgress` без энергии и множителя дохода | Учитывайте правило возврата в экономике и UI |
| Игра падает/предупреждает при `isFactory = true` | Явный `isFactory = true` без `IsBuilderUnit() && IsBuildingUnit()` | Уберите явный тег или добавьте неподвижность, `workertime` и `yardmap` |

## Проверка в игре

1. Соберите игру с файлами из раздела [«Пример кода»](#пример-кода) и классом движения `ground_small` в `gamedata/movedefs.lua`.
2. Запустите матч как в [уроке 01](../tutorials/01-first-game.md), выполните `/cheat`.
3. Проверьте строителя: `/give factory_builder`, выделите его — должна появиться кнопка постройки фабрики. Поставьте фабрику на ровное место; если она не ставится, проверьте `infolog.txt` и `TestBuildOrder`/`yardmap`.
4. После завершения постройки или после `/give factory` проверьте лог `[build-check]`: гаджет печатает `queue 0`, ставит заказ `factory_tank` и затем печатает `queue 1`.
5. Убедитесь, что танк появился рядом с фабрикой; для чтения очереди вручную используйте `Spring.GetFactoryCommandCount(factoryID)` и `Spring.GetFactoryCounts(factoryID)`.
6. Для проверки Lua-синтаксиса файлов выполните `luac -p units/factory_builder.lua units/factory.lua units/factory_tank.lua LuaRules/Gadgets/build_check.lua`.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Общая архитектура.** Полная схема из исходников:

    ```mermaid
    flowchart TD
        UD["UnitDef: builder / isFactory / yardMap / buildOptions / buildDistance / workerTime"] --> H["CUnitHandler::NewUnit"]
        H -->|isFactory| F["CFactory + CFactoryCAI"]
        H -->|IsBuilderUnit| B["CBuilder + CBuilderCAI"]
        H -->|IsBuildingUnit && IsExtractorUnit| E["CExtractorBuilding"]
        H -->|иначе| C["CUnit + CCommandAI"]
        B -->|"build-заказ (cmdID = -unitDefID)"| BC["CBuilderCAI::ExecuteBuildCmd"]
        F -->|build queue (отрицательный cmdID)| FC["CFactoryCAI::SlowUpdate → QueueBuild"]
        BC --> SB["CBuilder::StartBuild → TestUnitBuildSquare → LoadUnit(beingBuilt)"]
        FC --> FB["CFactory::Update → StartBuild → LoadUnit(beingBuilt)"]
        SB --> P["CUnit::AddBuildPower(builder, buildSpeed)"]
        FB --> P
        P --> R["cost * step, проверка ресурсов, AllowUnitBuildStep"]
        P -->|buildProgress >= 1| FIN["FinishedBuilding → UnitFinished"]
        FB -->|FinishBuild| FF["AssignBuildeeOrders → UnitFromFactory"]
    ```

    Источники: [`UnitHandler.cpp#L67-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L67-L82), [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), [`BuilderCAI.cpp#L606-L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L606-L720), [`FactoryCAI.cpp#L374-L437`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L374-L437), [`Factory.cpp#L179-L360`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L179-L360), [`Unit.cpp#L2071-L2143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2143) (`VERIFIED_SOURCE`).

    | Класс / файл | Роль | Статус |
    |---|---|---|
    | `CUnitLoader::NewCommandAI` | Выбирает тип CommandAI по `UnitDef`: `CFactoryCAI`, `CBuilderCAI`, `CAirCAI`, `CMobileCAI` или базовый `CCommandAI` | `VERIFIED_SOURCE` [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70) |
    | `CUnitHandler::NewUnit` | Выбирает C++-класс юнита: `CFactory`, `CBuilder`, `CExtractorBuilding`, `CUnit` | `VERIFIED_SOURCE` [`UnitHandler.cpp#L67-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L67-L82) |
    | `CBuilder` | Мобильный/статический строитель: `StartBuild`, `UpdateBuild`, `UpdateReclaim`, `UpdateResurrect`, `UpdateCapture`, `UpdateTerraform` | `VERIFIED_SOURCE` [`Builder.cpp#L103-L890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L103-L890) |
    | `CBuilderCAI` | Обработка команд строителя: `CMD_REPAIR` (в т. ч. assist), `CMD_RECLAIM`, `CMD_RESURRECT`, `CMD_CAPTURE`, `CMD_RESTORE`, `CMD_GUARD`, build-заказы | `VERIFIED_SOURCE` [`BuilderCAI.cpp#L529-L1418`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L529-L1418) |
    | `CFactory` / `CFactoryCAI` | Очередь производства, выход юнитов, `fullHealthFactory`, отмена с возвратом | `VERIFIED_SOURCE` [`Factory.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp), [`FactoryCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp) |

    **Предикаты `UnitDef`** ([`UnitDef.h#L66-L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L66-L89), `VERIFIED_SOURCE`):

    - `IsBuilderUnit()` = `builder && buildSpeed > 0 && buildDistance > 0`;
    - `IsMobileBuilderUnit()` — `IsBuilderUnit() && !IsImmobileUnit()`;
    - `IsStaticBuilderUnit()` — `IsBuilderUnit() && IsImmobileUnit()`;
    - `IsImmobileUnit()` = `pathType == -1 && !canfly && speed <= 0`;
    - `IsBuildingUnit()` = `IsImmobileUnit() && !yardmap.empty()`;
    - `IsFactoryUnit()` = `isFactory`;
    - `IsExtractorUnit()` = `extractsMetal > 0 && extractRange > 0`;
    - `IsAirUnit()` = `pathType == -1 && canfly`;
    - `RequireMoveDef()` = `canmove && speed > 0 && !canfly`.

    **Парсинг ключевых тегов** ([`UnitDef.cpp#L344-L421`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L344-L421), [`UnitDef.cpp#L674-L708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L674-L708), `VERIFIED_SOURCE`):

    - `builder = udTable.GetBool("builder", false) && IsBuilderUnit()`;
    - `workerTime` → `buildSpeed`; без него `builder` не проходит `IsBuilderUnit()`;
    - `buildDistance` default `128`, минимум `38`; `buildRange3D` переключает на сферу;
    - `canRepair = builder && repairSpeed > 0`, `canReclaim = builder && reclaimSpeed > 0`;
    - `canCapture = canCapture && captureSpeed > 0` (default `false`), `canResurrect = canResurrect && resurrectSpeed > 0` (default `false`);
    - `canRestore = builder && terraformSpeed > 0`; `canAssist` default `builder`;
    - `isFactory` default `IsBuilderUnit() && IsBuildingUnit()`, иначе сбрасывается с предупреждением;
    - `footprintX/Z` умножаются на `SPRING_FOOTPRINT_SCALE` (2) ([`UnitDef.cpp#L674-L675`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L674-L675));
    - `yardMap` парсится `CreateYardMap` (см. таблицу символов в основной части); при пустой строке `yardmap` пуст, `IsBuildingUnit() == false`;
    - `buildOptions` преобразуется в `UnitDef.buildOptions` (`std::unordered_map<int,std::string>`).

    **Размещение здания.** `BuildInfo` хранит `def`, `pos`, `buildFacing`; `Parse(Command)` требует минимум 3 параметра позиции и `cmdID < 0`, четвёртый параметр — `buildFacing % 4`; `GetXSize/GetZSize` меняют размеры местами при нечётном facing ([`BuildInfo.h#L11-L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/BuildInfo.h#L11-L59), [`BuildInfo.cpp#L38-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/BuildInfo.cpp#L38-L69), `VERIFIED_SOURCE`).

    1. **Сетка постройки.** `CGameHelper::Pos2BuildPos` привязывает позицию к сетке с шагом `BUILD_SQUARE_SIZE` (16 эльмов; `BUILD_GRID_RESOLUTION == 2`) и вычисляет высоту через `GetBuildHeight` ([`GameHelper.cpp#L992-L1012`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L992-L1012), `VERIFIED_SOURCE`). Lua-обёртка — `Spring.Pos2BuildPos(unitDefID, x, y, z [, facing])` ([`LuaSyncedRead.cpp#L8342-L8372`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8342-L8372), `VERIFIED_SOURCE`).
    2. **Проверка площадки.** `CGameHelper::TestUnitBuildSquare` перебирает клетки footprint и вызывает `TestBuildSquare` ([`GameHelper.cpp#L1252-L1470`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L1252-L1470), `VERIFIED_SOURCE`). Проверяются `needGeo`, `CheckTerrainConstraints` (`minWaterDepth`/`maxWaterDepth`, уклон/`maxHeightDif`, `floatOnWater`; [`GameHelper.cpp#L1566-L1628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L1566-L1628)), `buildingMaskMap` и эффекты yardmap, блокирующие объекты (фичи, неподвижные и мобильные юниты). Статусы: `BUILDSQUARE_BLOCKED = 0`, `OCCUPIED = 1`, `RECLAIMABLE = 2`, `OPEN = 3` ([`GameHelper.h#L122-L127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.h#L122-L127), `VERIFIED_SOURCE`). При `synced` дополнительно обновляются блокировочные карты соседних движущихся юнитов ([`GameHelper.cpp#L1308-L1330`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L1308-L1330), `VERIFIED_SOURCE`).
    3. **Lua-проверки.** `Spring.TestBuildOrder(unitDefID, x, y, z, facing)` → `blocking` и, если есть, `featureID` ([`LuaSyncedRead.cpp#L8228-L8296`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8228-L8296), `VERIFIED_SOURCE`). Нюанс: **значение 3 (`OPEN`) приводится к 2 (`RECLAIMABLE`)** для обратной совместимости, поэтому `3` эта функция фактически не возвращает; `2` без `featureID` означает свободно ([`LuaSyncedRead.cpp#L8248-L8258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8248-L8258), `VERIFIED_SOURCE`). `Spring.TestBuildOrderOverlap(queuedBuild, proposedBuild)` проверяет пересечение с очередью строителя/фабрики с учётом `system.useYardmapsForQueuedBuildOverlap` ([`LuaSyncedRead.cpp#L8310-L8340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8310-L8340), `VERIFIED_SOURCE`).
    4. **Старт постройки.** `CBuilderCAI::ExecuteBuildCmd` после сближения с площадкой вызывает `AllowUnitCreation(build.def, owner, &build)`, проверяет лимит команды и вызывает `CBuilder::StartBuild` ([`BuilderCAI.cpp#L606-L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L606-L720), `VERIFIED_SOURCE`). `StartBuild` ещё раз проверяет площадку (`TestUnitBuildSquare` с `allyteam = -1`, чтобы видеть замаскированные объекты), проверяет `maxThisUnit`, ждёт `inBuildStance` у скрипта, создаёт юнит через `UnitLoader::LoadUnit(..., beingBuilt=true)` и при необходимости запускает терраформирование ([`Builder.cpp#L748-L888`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L748-L888), `VERIFIED_SOURCE`). Если в точке уже стоит недостроенный нанофрейм, который можно ассистить, строитель начинает помогать (`CMD_REPAIR` internal) ([`BuilderCAI.cpp#L490-L540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L490-L540), `VERIFIED_SOURCE`).
    5. **Блокировка фичами.** Если площадка занята reclaimable-фичей, строитель автоматически кладёт `CMD_RECLAIM` на фичу (`ReclaimFeature`), а затем повторяет стройку; если фича не reclaimable — заказ отменяется ([`BuilderCAI.cpp#L573-L606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L573-L606), [`BuilderCAI.cpp#L690-L710`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L690-L710), `VERIFIED_SOURCE`).

    **Синхронизированные call-in'ы строительства** (вызываются только в `LuaRules`/`LuaGaia`; по умолчанию возвращают `true`/`allow`, если функция не определена; [`LuaHandleSynced.cpp#L587-L830`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L587-L830), [`LuaHandleSynced.cpp#L1094-L1135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1094-L1135), [`LuaHandleSynced.cpp#L1278-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1278-L1320), `VERIFIED_SOURCE`):

    | Call-in | Аргументы | Возврат | Где вызывается |
    |---|---|---|---|
    | `AllowUnitCreation` | `unitDefID, builderID, builderTeam [, x, y, z, facing]` | `allow, dropOrder` | Фабрика (`QueueBuild`, без координат) и строитель (`ExecuteBuildCmd`, с координатами) |
    | `AllowUnitBuildStep` | `builderID, builderTeam, unitID, unitDefID, part` | `allow` | Каждый шаг `CUnit::AddBuildPower`: стройка, ремонт, реклейм юнита; `part` — доля прогресса за шаг |
    | `AllowUnitCaptureStep` | `builderID, builderTeam, unitID, unitDefID, part` | `allow` | Дополнительно к `AllowUnitBuildStep` при захвате (`CBuilder::UpdateCapture`) |
    | `AllowFeatureBuildStep` | `builderID, builderTeam, featureID, featureDefID, part` | `allow` | Реклейм/ремонт/ресёррект фич; знак `part` зависит от операции |
    | `AllowUnitTransfer` | `unitID, unitDefID, oldTeam, newTeam, capture` | `allow` | `CUnit::ChangeTeam` (передача/захват) |
    | `AllowCommand` | 10 аргументов: `unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua` | `allowCmd` | Перед постановкой команды в очередь (`CCommandAI::GiveCommand`) |
    | `AllowBuilderHoldFire` | `unitID, unitDefID, action` (`-1` build, `CMD.REPAIR`, `CMD.RECLAIM`, `CMD.RESTORE`, `CMD.RESURRECT`, `CMD.CAPTURE`) | `actionAllowed` | `CUnit::TempHoldFire` при начале строительных действий |
    | `TerraformComplete` | `unitID, unitDefID, unitTeam, buildUnitID, buildUnitDefID, buildUnitTeam` | `stop` | После выравнивания грунта под здание (`levelGround`) |

    > `AllowCommand` в C++ получает `playerNum` восьмым аргументом (итого 10 значений), хотя doc-комментарий и инвентаризация перечисляют 9 ([`LuaHandleSynced.cpp#L625-L650`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L625-L650), [`LuaUtils.cpp#L970-L983`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L970-L983), `VERIFIED_SOURCE`; doc — `PARTIAL`). Подробнее — [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md).

??? info "Источники и проверка достоверности"

    - Типы юнитов и предикаты: [`UnitDef.h#L66-L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L66-L89), [`UnitDef.cpp#L344-L421`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L344-L421), [`UnitDef.cpp#L674-L708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L674-L708), [`UnitDef.cpp#L818-L895`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L818-L895).
    - Размещение и стройка: [`BuildInfo.h#L11-L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/BuildInfo.h#L11-L59), [`BuildInfo.cpp#L38-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/BuildInfo.cpp#L38-L69), [`GameHelper.cpp#L992-L1628`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L992-L1628), [`Builder.cpp#L146-L913`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L913), [`BuilderCAI.cpp#L466-L1418`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L466-L1418).
    - Фабрики и очереди: [`Factory.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp), [`FactoryCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp), [`LuaSyncedRead.cpp#L8228-L8372`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8228-L8372).
    - `VERIFIED_SOURCE`: предикаты, парсинг тегов, порядок размещения и call-in'ы подтверждены по pinned-исходникам; `PARTIAL`: примеры `factory_builder.lua`, `factory.lua`, `factory_tank.lua` и `build_check.lua` иллюстративные и отдельно в движке не запускались. Готовый проверенный headless-проект — [11-factory](../projects/11-factory.md).

## Карта раздела

| Страница | Содержание |
|---|---|
| [buildpower-assist.md](buildpower-assist.md) | `buildPower`/`buildSpeed`, `AddBuildPower`, несколько строителей, assist, лимиты, `GetUnitBuildParams` |
| [factories-and-queues.md](factories-and-queues.md) | Очереди `CFactoryCAI`, `GiveOrderToUnit`, отмена/возврат, `GetFactoryCommands`, `fullHealthFactory`, `InsertUnitCmdDesc` |
| [construction-decay.md](construction-decay.md) | `constructionDecay`/`constructionDecayTime`/`constructionDecaySpeed`, `Game.*`, формула распада |
| [repair-reclaim-assist.md](repair-reclaim-assist.md) | Ремонт, реклейм, ресёррект, assist/guard, `SetUnitResourcing`, `SetFeature*`, что нативно, а что нет |
| [capture.md](capture.md) | Захват: `canCapture`, `captureEnergyCostFactor`, `TransferUnit`, `UnitTaken/Given` |
| [terraforming.md](terraforming.md) | `craterMult`, `Spring.AdjustHeightMap`, `LevelHeightMap`, `SetHeightMapFunc`, `RevertHeightMap`, `CMD_RESTORE` |
| [examples.md](examples.md) | Завод с очередью, цепочка строительства, ремонт, техдерево и терраформинг |

## Связанные материалы

- [../tutorials/02-first-unit.md](../tutorials/02-first-unit.md) — первый `UnitDef` и модель.
- [../tutorials/03-first-weapon.md](../tutorials/03-first-weapon.md) — мобильный юнит и `MoveDef`.
- [../projects/11-factory.md](../projects/11-factory.md) — готовый проект с фабрикой, строителем и очередью.
- [../economy/construction-costs.md](../economy/construction-costs.md) — стоимость/время и `AddBuildPower`.
- [../economy/production.md](../economy/production.md) — фабрики и `stockpile`.
- [../units/builders-and-factories.md](../units/builders-and-factories.md) — обзорная страница по строителям/фабрикам.
- [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md) — рельеф и `SmoothHeightMesh`.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — команды, `AllowCommand`, `InsertUnitCmdDesc`.

## Следующий шаг

[Перейти к разделу «Игровые механики» →](../game-mechanics/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Экономика](../economy/index.md){ .md-button }

[Далее: Игровые механики →](../game-mechanics/index.md){ .md-button .md-button--primary .lesson-next }

</div>
