# Игровые механики

Храните правила матча в коде игры, а не в интерфейсе. Например, подсчёт очков должен работать и без открытого HUD: гаджет считает очки, виджет показывает результат.

Этот раздел объясняет, как в Recoil Engine `2026.11.11` устроены игровые правила на уровне движка и синхронизированного Lua: фракции, команды и альянсы, дипломатия, условия победы, видимость, маскировка, пользовательские команды, сохранения и опыт. Сначала вы соберёте одну сквозную механику — командный «полевой скан», объединяющий пользовательскую команду, дипломатию, видимость и опыт, — а затем найдёте карту остальных страниц раздела.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для описанных нативных механизмов Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`); расширения на Lua и отсутствующие нативные системы помечены отдельно (`UNSUPPORTED`, `PARTIAL`, `EXPERIMENTAL`). Сквозной пример `field_scan.lua` иллюстративный (`PARTIAL`: сверен с API, но отдельно в движке не запускался). Нативные системы, которых в движке нет (технологии, территории, миссии, баффы/статусы), разобраны как Lua-надстройки с указанием ограничений.

## Что это такое

**Игровая механика** — это правило, которое определяет, что игрок или юнит может делать и как меняется состояние мира: захват территории, исследование технологии, действие по команде, видимость врага, награда опытом.

В Recoil Engine часть правил уже реализована в C++ и доступна через конфигурацию (`UnitDef`, `modrules.lua`, стартовый скрипт) и готовые Lua API/call-in'ы:

- команды и альянсы (`CTeam`, `AllyTeam`);
- видимость (`CLosHandler`, LOS/радар/сонар), маскировка;
- опыт и ветеранство (`AddExperience`);
- условия завершения игры (`GameOver`);
- пользовательские команды и события (`AllowCommand`, `CommandFallback`);
- состояния в `RulesParams` и сохранения `.ssf`/`.slsf`.

Других «ожидаемых» стратегических систем — третьего ресурса, технологий, территорий, миссий, нативных условий победы и общей системы баффов/статусов — в ядре **нет** (`UNSUPPORTED`). Они собираются в synced `LuaRules` поверх перечисленных примитивов.

## Зачем это нужно

Представим RTS-механику **«полевой скан»** для юнита с радаром:

1. Игрок выделяет разведчика и видит кнопку **Scan** — пользовательская команда, добавленная в `possibleCommands`.
2. При нажатии команда проходит проверку кулдауна в `AllowCommand`, затем выполняется в `CommandFallback`.
3. Сканирование находит врагов в радиусе, но:
   - использует **дипломатию**, чтобы не считать союзников и правильно разослать отчёт союзным командам;
   - использует **видимость**, временно подсвечивая обнаруженные вражеские юниты своему `AllyTeam` через `SetUnitLosMask`/`SetUnitLosState`;
   - начисляет разведчику **опыт** через `Spring.AddUnitExperience` за найденные контакты.
4. Результат публикуется в `TeamRulesParam` для UI и других гаджетов.

Такой пример показывает, как одна механика комбинирует несколько нативных подсистем и не требует правки C++.

## Как это работает

Упрощённая схема правил игры:

```mermaid
flowchart TD
    SS["Стартовый скрипт + gameSetup<br/>[TEAM]/[ALLYTEAM]"] --> TH["CTeamHandler / CTeam / AllyTeam"]
    GD["gamedata/sidedata.lua"] --> SIDE["sideName / startUnit"]
    SIDE --> TH
    TH --> GS["game_spawn.lua<br/>CreateUnit + стартовые ресурсы"]
    TH --> DIP["Дипломатия: AllyTeam::allies + LOS"]
    TH --> END["game_end.lua → GameOver"]
    LUA["LuaRules (synced)"] --> RULES["RulesParams (Game/Team/Player/Unit/Feature)"]
    RULES --> CUSTOM["Технологии, территории, статусы, миссии,<br/>пользовательские механики (Lua)"]
    UNIT["CUnit: опыт, LOS-биты, маскировка"] --> CALLINS["UnitEnteredLos/LeftLos, UnitExperience,<br/>UnitCloaked/Decloaked, Allow* call-in'ы"]
```

Источники: [`TeamHandler.h#L15-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L15-L125), [`SideParser.cpp#L24-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L24-L75), [`game_spawn.lua#L27-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L27-L113), [`game_end.lua#L1-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L1-L280), [`LosHandler.cpp#L870-L990`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L870-L990), [`Unit.cpp#L1513-L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513-L1545) (`VERIFIED_SOURCE`).

### Базовые принципы

1. **Симуляция детерминирована и синхронизирована.** Игровые правила должны выполняться в `LuaRules`/`LuaGaia` (synced). `LuaUI`/`LuaUnsynced` не могут менять состояние симуляции напрямую — только через сетевые команды (`Spring.GiveOrderToUnit` из unsynced-контекста, `Spring.SendLuaRulesMsg` и т. п.) или синхронизируемые API-обёртки. В synced Lua `math.random`/`math.randomseed` подменяются движком на детерминированный генератор `gsRNG`; `os.time`/`os.clock` использовать нельзя.
2. **`RulesParams` — штатный контейнер расширяемого состояния.** `GameRulesParam`, `TeamRulesParam`, `PlayerRulesParam`, `UnitRulesParam`, `FeatureRulesParam` хранят `bool`/`number`/`string`; таблицы как значения не сериализуются ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), `VERIFIED_SOURCE`). Подробнее — [../economy/custom-resources.md](../economy/custom-resources.md).
3. **Call-in'ы `Allow*` — точки валидации, а не готовые механики.** `AllowCommand`, `AllowUnitCreation`, `AllowUnitBuildStep`, `AllowUnitTransfer`, `AllowUnitCloak`, `AllowUnitDecloak`, `AllowWeaponTarget` и т. д. по умолчанию разрешают действие, если функция не определена.
4. **Многие «ожидаемые» стратегические системы отсутствуют.** В ядре нет технологий, исследований, территориального контроля, миссий/кампаний, нативных win conditions, системы баффов/статусов, топлива и третьего ресурса. Всё это строится в Lua поверх `RulesParams` и call-in'ов; статус — `UNSUPPORTED` для нативного API.

## Карта раздела

| Страница | Что описывает | Ключевой статус |
|---|---|---|
| [support-matrix.md](support-matrix.md) | Сводная матрица: что нативно, что через конфиг, что только Lua, что требует C++ | Смешанный |
| [factions.md](factions.md) | Стороны (`side`), `sidedata.lua`/`sidedata.tdf`, стартовый юнит, `GetSideData`, `game_spawn.lua` | `VERIFIED_SOURCE` |
| [teams-allies-diplomacy.md](teams-allies-diplomacy.md) | `CTeam`, `AllyTeam`, дипломатия, `SetAlly`, `FixedAllies`, стартовые боксы, Gaia | `VERIFIED_SOURCE` |
| [victory-modes.md](victory-modes.md) | `Spring.GameOver`, `Callins:GameOver`, `game_end.lua`, `teamdeathmode`, `shareddynamicalliancevictory` | `VERIFIED_SOURCE` |
| [tech-tree-research-upgrades.md](tech-tree-research-upgrades.md) | Технологии и улучшения: нативной системы нет, реализация через `RulesParams`, `InsertUnitCmdDesc`, `Allow*` | `UNSUPPORTED` (нативно) / `EXPERIMENTAL` (Lua) |
| [territory-control.md](territory-control.md) | Территории и зоны контроля: нативной системы нет, Lua-паттерны и запросы | `UNSUPPORTED` (нативно) / `EXPERIMENTAL` (Lua) |
| [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md) | LOS, airLOS, радар, сонар, джаммеры, сейсмика, `losStatus`, туман войны, `ghostedBuildings` | `VERIFIED_SOURCE` |
| [cloaking-detection.md](cloaking-detection.md) | Маскировка (`cloakCost`, `decloakDistance`, `AllowUnitCloak`), обнаружение, `SetUnitCloak` | `VERIFIED_SOURCE` |
| [custom-commands-and-events.md](custom-commands-and-events.md) | `CMD.*`, опции, очереди, `CommandFallback`, `AllowCommand`, `CommandNotify`, `InsertUnitCmdDesc` | `VERIFIED_SOURCE` |
| [missions-campaigns-save.md](missions-campaigns-save.md) | Миссии/кампании (Lua), сохранения `.ssf`/`.slsf`, `Callins:Save/Load`, демо | `VERIFIED_SOURCE` / `UNSUPPORTED` |
| [experience-veterancy-statuses.md](experience-veterancy-statuses.md) | Опыт, `limExperience`, бонусы, `UnitExperience`, статусы/баффы | `VERIFIED_SOURCE` / `UNSUPPORTED` |

## Практическая реализация

Соберём механику «полевой скан» в учебной игре `minimal-game.sdd` из [урока 02](../tutorials/02-first-unit.md).

1. В `units/light_turret.lua` добавьте полю `radarDistance = 450` (радар нужен, чтобы гаджет выдал кнопку сканирования только юнитам с радаром; исходная турель из урока 02 остаётся неподвижной).
2. Создайте synced-гаджет `LuaRules/Gadgets/field_scan.lua` с кодом из раздела [«Пример кода»](#пример-кода). Это единственный новый файл; модель и `weapons/noweapon.lua` уже есть из урока 02.
3. Запустите игру, выполните `/cheat` и `/give light_turret`. Выделите юнит: в панели команд должна появиться кнопка **Scan**.
4. Нажмите **Scan** — в `infolog.txt` появится строка `[scan] team=... unit=... contacts=...`. Повторное нажатие в течение 10 секунд должно быть отклонено проверкой кулдауна.

Структура файлов:

```text
minimal-game.sdd/
├── units/light_turret.lua          # добавлено radarDistance = 450
├── LuaRules/Gadgets/field_scan.lua # пользовательская команда + правила
├── objects3d/starter_tank.s3o      # из урока 02
└── weapons/noweapon.lua            # из урока 02
```

Гаджет использует четыре нативные подсистемы:

| Подсистема | Где используется в примере | Что даёт |
|---|---|---|
| Пользовательские команды | `InsertUnitCmdDesc`, `AllowCommand`, `CommandFallback` | Кнопка Scan, проверка кулдауна, выполнение действия |
| Дипломатия | `Spring.GetUnitTeam`, `Spring.AreTeamsAllied`, `GetTeamList` | Отсев союзников и рассылка отчёта союзным командам |
| Видимость | `Spring.GetUnitLosState`, `SetUnitLosMask`, `SetUnitLosState` | Временная подсветка вражеских контактов своему `AllyTeam` |
| Опыт | `Spring.AddUnitExperience` | Награда разведчику за обнаруженные контакты |

## Пример кода

### Часть 1. Константы и кнопка Scan

```lua
-- LuaRules/Gadgets/field_scan.lua (иллюстративно; не запускалось в движке)
function gadget:GetInfo()
    return {
        name    = "Field Scan",
        desc    = "Пользовательская команда сканирования: команды, дипломатия, видимость, опыт",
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

local CMD_SCAN = 201              -- положительный custom ID > 150, не пересекается с Command.h
local SCAN_RADIUS = 700
local SCAN_COOLDOWN_SECONDS = 10
local SCAN_REVEAL_FRAMES = 150    -- 5 секунд при GAME_SPEED = 30
local SCAN_XP_REWARD = 0.5

local function currentFrame()
    -- Первый возврат GetGameFrame: frame % (30 * 86400); для обычного матча совпадает с frame.
    return Spring.GetGameFrame() or 0
end

local function addScanButton(unitID)
    if Spring.FindUnitCmdDesc(unitID, CMD_SCAN) then
        return
    end
    Spring.InsertUnitCmdDesc(unitID, {
        id       = CMD_SCAN,
        type     = CMDTYPE.ICON,
        name     = "Scan",
        action   = "custom_scan",
        tooltip  = "Scan nearby area",
        queueing = true,       -- можно ставить в очередь через SHIFT
    })
end

function gadget:UnitFinished(unitID, unitDefID, teamID)
    local ud = UnitDefs[unitDefID]
    if ud and ud.radarDistance and ud.radarDistance > 0 then
        addScanButton(unitID)
    end
end
```

`UnitFinished` проверяет `ud.radarDistance` (в Lua-таблице `UnitDefs` это поле-число, а не функция) и добавляет описание кнопки в `possibleCommands` конкретного юнита. `queueing = true` означает, что команда ведёт себя как обычная очередь: при `SHIFT` встанет в очередь и будет выполнена в свой черёд через `CommandFallback`.

### Часть 2. Проверка команды в `AllowCommand`

```lua
function gadget:AllowCommand(unitID, unitDefID, unitTeam, cmdID, cmdParams,
                             cmdOptions, cmdTag, playerID, fromSynced, fromLua)
    if cmdID == CMD_SCAN then
        local readyFrame = Spring.GetUnitRulesParam(unitID, "scanReadyFrame") or 0
        if currentFrame() < readyFrame then
            return false
        end
    end
    return true
end
```

`AllowCommand` фактически получает **10 аргументов** (`playerID` — восьмой), хотя doc-комментарий и инвентаризация перечисляют 9. Колбэк вызывается для всех команд, поэтому проверка должна быть дешёвой: здесь читается один `UnitRulesParam`. Возврат `false` отбрасывает команду и не меняет очередь.

### Часть 3. Выполнение сканирования

```lua
local function revealToAllyTeam(enemyID, allyTeamID)
    local state = Spring.GetUnitLosState(enemyID, allyTeamID, true) or 0
    -- Lua 5.1 в Recoil не поддерживает оператор &; используем math.bit_and.
    if math.bit_and(state, 1) ~= 0 or math.bit_and(state, 2) ~= 0 then
        return -- уже виден в LOS или радаре, ничего не меняем
    end
    -- Замораживаем LOS/радар для этого альянса и принудительно выставляем видимость.
    Spring.SetUnitLosMask(enemyID, allyTeamID, { los = true, radar = true })
    Spring.SetUnitLosState(enemyID, allyTeamID, { los = true, radar = true })
    Script.DelayByFrames(SCAN_REVEAL_FRAMES, function()
        if Spring.ValidUnitID(enemyID) then
            -- Снимаем маску — движок снова сам пересчитывает видимость.
            Spring.SetUnitLosMask(enemyID, allyTeamID, { los = false, radar = false })
        end
    end)
end

local function performScan(unitID)
    local x, y, z = Spring.GetUnitPosition(unitID)
    if not x then return end

    local myTeam = Spring.GetUnitTeam(unitID)
    if not myTeam then return end
    local myAllyTeam = Spring.GetTeamAllyTeamID(myTeam)
    local gaiaTeam = Spring.GetGaiaTeamID()

    -- В LuaRules (FullRead) без фильтра команды возвращаются все юниты в радиусе.
    local found = Spring.GetUnitsInCylinder(x, z, SCAN_RADIUS) or {}
    local contacts = 0

    for _, enemyID in ipairs(found) do
        if enemyID ~= unitID then
            local enemyTeam = Spring.GetUnitTeam(enemyID)
            if enemyTeam and enemyTeam ~= gaiaTeam
               and enemyTeam ~= myTeam
               and not Spring.AreTeamsAllied(myTeam, enemyTeam) then
                contacts = contacts + 1
                revealToAllyTeam(enemyID, myAllyTeam)
            end
        end
    end

    -- Опыт разведчику (в synced Lua).
    if contacts > 0 then
        Spring.AddUnitExperience(unitID, SCAN_XP_REWARD)
    end

    -- Публикуем результат своей команде и союзникам.
    Spring.SetUnitRulesParam(unitID, "scanContacts", contacts)
    Spring.SetUnitRulesParam(unitID, "scanReadyFrame",
        currentFrame() + SCAN_COOLDOWN_SECONDS * Game.gameSpeed)
    Spring.SetTeamRulesParam(myTeam, "scanContacts", contacts)
    for _, otherTeam in ipairs(Spring.GetTeamList()) do
        if otherTeam ~= myTeam and Spring.AreTeamsAllied(myTeam, otherTeam) then
            Spring.SetTeamRulesParam(otherTeam, "allyScanContacts", contacts)
        end
    end

    Spring.Echo(string.format("[scan] team=%d unit=%d contacts=%d",
        myTeam, unitID, contacts))
end

function gadget:CommandFallback(unitID, unitDefID, unitTeam,
                                cmdID, cmdParams, cmdOptions, cmdTag)
    if cmdID == CMD_SCAN then
        performScan(unitID)
        return true -- удалить команду из очереди
    end
    return true     -- неизвестные команды не держим в очереди
end
```

Разбор по подсистемам:

- **Дипломатия:** `Spring.AreTeamsAllied(myTeam, enemyTeam)` отсекает союзные команды; для рассылки отчёта перебираются `Spring.GetTeamList()` и союзники получают `allyScanContacts`. Gaia исключается отдельно.
- **Видимость:** `Spring.GetUnitLosState(enemyID, allyTeamID, true)` возвращает битовую маску (`LOS_INLOS = 1`, `LOS_INRADAR = 2`); если враг уже виден, маска не трогается. Иначе `SetUnitLosMask` запрещает движку перезаписывать биты, `SetUnitLosState` выставляет видимость, а `Script.DelayByFrames` через 150 кадров снимает маску, возвращая естественный расчёт видимости.
- **Опыт:** `Spring.AddUnitExperience(unitID, 0.5)` начисляет опыт в synced-контексте; `limExperience` и бонусы пересчитываются в `CUnit::AddExperience`. `UnitExperience` вызывается только при ненулевом `experienceGrade` в `modrules.lua`.
- **Правила/данные:** результаты лежат в `UnitRulesParam`/`TeamRulesParam` и доступны LuaUI (для своей команды/союзников); таблицы в `RulesParams` не поддерживаются.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `CMD_SCAN` | int | `201` в примере | Положительный custom ID команды вне диапазона встроенных `Command.h` | `CMD_SCAN = 201` |
| `SCAN_RADIUS` | number | `700` в примере | Радиус поиска юнитов | `Spring.GetUnitsInCylinder(x, z, SCAN_RADIUS)` |
| `SCAN_COOLDOWN_SECONDS` | number | `10` в примере | Кулдаун команды в секундах | `currentFrame() + SCAN_COOLDOWN_SECONDS * Game.gameSpeed` |
| `SCAN_REVEAL_FRAMES` | int | `150` в примере | Время временной подсветки (5 с при 30 Гц) | `Script.DelayByFrames(SCAN_REVEAL_FRAMES, ...)` |
| `SCAN_XP_REWARD` | number | `0.5` в примере | Опыт за успешный скан | `Spring.AddUnitExperience(unitID, SCAN_XP_REWARD)` |
| `radarDistance` (UnitDef) | int | `0` | Радиус радара; в примере определяет наличие кнопки Scan | `radarDistance = 450` |
| `queueing` (описание команды) | bool | — (не задано явно) | Ставить ли команду в очередь; `true` — `CommandFallback` вызывается по очереди | `queueing = true` |
| `scanReadyFrame` (`UnitRulesParam`) | number | `0` | Кадр, с которого снова разрешён скан | `Spring.SetUnitRulesParam(unitID, "scanReadyFrame", frame)` |
| `scanContacts` / `allyScanContacts` | number | — | Число найденных контактов для UI/логики | `Spring.SetTeamRulesParam(teamID, "scanContacts", n)` |
| `losAccess` для `RulesParam` | table/number | `PRIVATE` | Кто видит параметр (`allied`, `inlos`, `typed`, `inradar`, `public`) | `{ public = true }` для общих данных |

## Проверка в игре

1. Убедитесь, что в `units/light_turret.lua` добавлено `radarDistance = 450` и файл `LuaRules/Gadgets/field_scan.lua` лежит в вашей игре.
2. Запустите `minimal-game.sdd` как в [уроке 01](../tutorials/01-first-game.md); в логе не должно быть ошибок Lua и `Failed to load gadget`.
3. Выполните `/cheat`, затем `/give light_turret`; выделите турель — в панели команд должна быть кнопка **Scan**.
4. Нажмите **Scan**. В `infolog.txt` появится строка вида `[scan] team=0 unit=<id> contacts=<число>`. Если в радиусе нет врагов, `contacts=0`, опыт не начисляется.
5. Нажмите **Scan** повторно сразу: `AllowCommand` должен вернуть `false`, новой строки `[scan]` не будет; через 10 секунд кнопка снова сработает.
6. Для проверки опыта создайте врага в радиусе (например, второй командой/юнитом) и выполните скан; проверьте `Spring.GetUnitExperience(unitID)` до/после (прирост на `0.5`) и `Spring.GetUnitRulesParam(unitID, "scanContacts")`.
7. Для проверки видимости убедитесь, что враг вне LOS/радара после скана временно виден вашему `AllyTeam` (через UI/`GetUnitLosState`), а через 5 секунд возвращается к естественной видимости.
8. Проверка синтаксиса без движка: `luac -p LuaRules/Gadgets/field_scan.lua units/light_turret.lua`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Кнопки Scan нет у юнита | У `UnitDef` нет `radarDistance > 0` или `UnitFinished` не вызвался для уже созданного юнита | Добавьте `radarDistance = 450`, перезапустите матч; для теста можно вызвать `addScanButton(unitID)` вручную из гаджета |
| Команда не выполняется или падает в `CommandFallback` | `queueing`/`nonQueingCommands` настроены неверно, либо команда не вставлена в `possibleCommands` | Оставляйте `queueing = true` для очереди; проверьте `FindUnitCmdDesc`/`InsertUnitCmdDesc` из synced-контекста |
| `AllowCommand` получает не 9 аргументов | Фактически передаётся 10 аргументов (`playerID` — 8-й) | Объявляйте все 10 параметров |
| `AllowCommand`/`CommandFallback` вызываются из LuaUI? | Это synced-call-in'ы; UI использует `CommandNotify` | Логику правил держите в `LuaRules`/`LuaGaia` |
| `GetUnitsInCylinder` в `LuaRules` возвращает всех юнитов | В FullRead отрицательные значения `allegiance` трактуются как `AllUnits` | Фильтруйте вручную по `GetUnitTeam`/`AreTeamsAllied`, как в примере |
| Скан считает союзников врагами | Нет проверки `AreTeamsAllied` или неверные команды | Сравнивайте `myTeam` и `enemyTeam` через `Spring.AreTeamsAllied`; Gaia исключайте отдельно |
| Подсветка врага остаётся навсегда | `SetUnitLosMask` включён без последующего снятия маски | Снимайте маску (`{ los = false, radar = false }`) через `Script.DelayByFrames` или по событию; без маски движок перезапишет выставленные биты |
| `SetUnitLosState` не действует | Не выставлена маска `SetUnitLosMask`; движок пересчитывает LOS на следующем обновлении | Сначала включите маску, затем состояние, затем снимите маску |
| Опыт не начисляется | Вызов `AddUnitExperience` не из synced-кода или `contacts == 0` | Вызывайте из `LuaRules`/`LuaGaia`; проверьте `GetUnitExperience` |
| `UnitExperience` не вызывается после начисления опыта | `experience.experienceGrade` по умолчанию `0` | Задайте ненулевой `experienceGrade` в `modrules.lua`; см. [experience-veterancy-statuses.md](experience-veterancy-statuses.md) |
| `TeamRulesParam` с таблицей не работает | `RulesParams` поддерживают только скалярные значения | Храните несколько чисел/строк или сериализуйте вручную |
| Слишком частый `GameFrame`/тяжёлый скан тормозит симуляцию | Скан вызывается по команде, но обработчики/UI-циклы могут быть тяжёлыми | Держите `AllowCommand` и `CommandFallback` дешёвыми; не перебирайте всех юнитов каждый кадр |
| Desync в мультиплеере | Использование `os.time`/`os.clock`, unsynced-данных или недетерминированного порядка | Используйте frame-based время и детерминированный Lua; `math.random` в synced Lua заменён движком на `gsRNG` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Архитектура игровых правил.** Полная схема из исходников:

    ```mermaid
    flowchart TD
        SS["Стартовый скрипт + gameSetup<br/>[TEAM]/[ALLYTEAM]"] --> TH["CTeamHandler / CTeam / AllyTeam"]
        GD["gamedata/sidedata.lua (sideParser)"] --> SIDE["sideName / startUnit"]
        SIDE --> TH
        TH --> GS["game_spawn.lua<br/>CreateUnit + стартовые ресурсы"]
        TH --> DIP["Видимость и дипломатия<br/>AllyTeam::allies + LOS"]
        TH --> END["game_end.lua<br/>teamdeathmode / GameOver"]
        GAME["CGame::GameEnd"] --> CALLOUT["Callins:GameOver"]
        LUA["LuaRules (synced)"] --> RULES["RulesParams (Game/Team/Player/Unit/Feature)"]
        RULES --> CUSTOM["Технологии, территории, статусы, миссии<br/>(Lua-реализация; нативно UNSUPPORTED)"]
        UNIT["CUnit: опыт, LOS-биты, маскировка"] --> CALLINS["UnitEnteredLos/LeftLos, UnitExperience,<br/>UnitCloaked/Decloaked, Allow* call-in'ы"]
    ```

    Источники: [`TeamHandler.h#L15-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L15-L125), [`SideParser.cpp#L24-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L24-L75), [`game_spawn.lua#L27-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L27-L113), [`game_end.lua#L1-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L1-L280), [`LosHandler.cpp#L870-L990`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L870-L990), [`Unit.cpp#L1513-L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513-L1545) (`VERIFIED_SOURCE`).

    **Команды.** `Spring.InsertUnitCmdDesc` регистрирует описание в `possibleCommands` и требует `FullCtrl` в synced-контексте. `CCommandAI::GiveCommand` вызывает `AllowCommand` (Lua получает 10 аргументов: `unitID, unitDefID, unitTeam, cmdID, cmdParams, cmdOptions, cmdTag, playerID, fromSynced, fromLua`), затем `UnitCommand`, `AllowedCommand`, `GiveAllowedCommand`; `CommandFallback` для неизвестных команд вызывается из `SlowUpdate` раз в 15 кадров, возврат `true` удаляет команду. Если `queueing = false`, ID попадает в `nonQueingCommands` и `CommandFallback` вызывается сразу при выдаче, а возврат игнорируется ([`LuaSyncedCtrl.cpp#L8056-L8102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8056-L8102), [`LuaHandleSynced.cpp#L575-L649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L575-L649), [`CommandAI.cpp#L823-L1070`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L823-L1070), [`CommandAI.cpp#L1544-L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1544-L1591), `VERIFIED_SOURCE`).

    **Дипломатия.** `Spring.SetAlly(a, b, bool)` меняет только ячейку `allyTeams[a].allies[b]` (односторонне), не проверяет `FixedAllies`, не останавливает атаки и не вызывает `TeamChanged`; сетевой `NETMSG_ALLIANCE` проверяет `FixedAllies`, останавливает атаки через `StopAttackingAllyTeam` и вызывает `TeamChanged`. `Spring.AreTeamsAllied` читает матрицу `AllyTeam::allies` ([`LuaSyncedCtrl.cpp#L888-L910`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L888-L910), [`TeamHandler.h#L98-L108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L98-L108), [`LuaSyncedRead.cpp#L2371-L2410`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2371-L2410), `VERIFIED_SOURCE`). Подробнее — [teams-allies-diplomacy.md](teams-allies-diplomacy.md).

    **Видимость.** `SetUnitLosMask` задаёт старшие биты маски «не обновлять движком» для указанного `allyTeam`; `SetUnitLosState` выставляет младшие биты `LOS_INLOS=1`, `LOS_INRADAR=2`, `LOS_PREVLOS=4`, `LOS_CONTRADAR=8`; оба требуют synced-контекста и валидного `allyTeam`. Без маски состояние перезаписывается `CalcLosStatus` при следующем обновлении ([`LuaSyncedCtrl.cpp#L2910-L3003`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2910-L3003), [`LuaSyncedRead.cpp#L8546-L8600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8546-L8600), [`Unit.cpp#L958-L1026`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L958-L1026), `VERIFIED_SOURCE`). Подробнее — [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md).

    **Опыт.** `CUnit::AddExperience` начисляет опыт, пересчитывает `limExperience = experience / (experience + 1)`, масштабирует `power`/`reloadSpeed`/`maxHealth` по коэффициентам `modrules.experience` и вызывает `Callins:UnitExperience` при смене целой части `experience / expGrade`, если `expGrade != 0` ([`Unit.cpp#L1513-L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513-L1545), [`LuaHandle.cpp#L1506-L1539`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1506-L1539), [`LuaSyncedCtrl.cpp#L2819-L2837`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2819-L2837), `VERIFIED_SOURCE`). Подробнее — [experience-veterancy-statuses.md](experience-veterancy-statuses.md).

    **`Script.DelayByFrames`.** Откладывает вызов Lua-функции на указанное число кадров без опроса в `GameFrame`; функция хранится по номеру кадра (`gs->GetLuaSimFrame() + delay`) и сериализуется в `.ssf` через `delayedCallsByFrame` ([`LuaHandle.cpp#L4681-L4708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681-L4708), `VERIFIED_SOURCE`). Не создавайте тысячи отложенных замыканий.

??? info "Источники и проверка достоверности"

    - Архитектура и нативные подсистемы: [`TeamHandler.h#L15-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L15-L125), [`SideParser.cpp#L24-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L24-L75), [`game_spawn.lua#L27-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L27-L113), [`game_end.lua#L1-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L1-L280), [`LosHandler.cpp#L870-L990`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L870-L990), [`Unit.cpp#L958-L1026`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L958-L1026), [`Unit.cpp#L1513-L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513-L1545).
    - Команды и `RulesParams`: [`CommandAI.cpp#L823-L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L823-L1591), [`LuaHandleSynced.cpp#L575-L649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L575-L649), [`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35).
    - Использованные в примере API: [`LuaSyncedCtrl.cpp#L2819-L2837`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2819-L2837), [`LuaSyncedCtrl.cpp#L2910-L3003`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2910-L3003), [`LuaSyncedCtrl.cpp#L8056-L8102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L8056-L8102), [`LuaSyncedRead.cpp#L2371-L2410`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2371-L2410), [`LuaSyncedRead.cpp#L8546-L8600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8546-L8600), [`LuaHandle.cpp#L4681-L4708`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681-L4708).
    - `VERIFIED_SOURCE`: нативные механизмы, API и ограничения подтверждены по pinned-исходникам; `UNSUPPORTED`: технологии, территории, миссии, статусы, топливо и третий ресурс не имеют нативной системы; `PARTIAL`: пример `field_scan.lua` иллюстративный и в движке отдельно не запускался.

## Связанные материалы

- [support-matrix.md](support-matrix.md) — сводная матрица поддержки механик.
- [factions.md](factions.md), [teams-allies-diplomacy.md](teams-allies-diplomacy.md), [victory-modes.md](victory-modes.md) — команды, альянсы, дипломатия и завершение игры.
- [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md), [cloaking-detection.md](cloaking-detection.md) — видимость, сенсоры и маскировка.
- [custom-commands-and-events.md](custom-commands-and-events.md) — пользовательские команды, `AllowCommand`, `CommandFallback`, `InsertUnitCmdDesc`.
- [experience-veterancy-statuses.md](experience-veterancy-statuses.md) — опыт, ветеранство и статусы.
- [tech-tree-research-upgrades.md](tech-tree-research-upgrades.md), [territory-control.md](territory-control.md), [missions-campaigns-save.md](missions-campaigns-save.md) — Lua-механики поверх `RulesParams`.
- [../economy/custom-resources.md](../economy/custom-resources.md) — `RulesParams` и пользовательские ресурсы.
- [../configuration/commands.md](../configuration/commands.md) — команды движка.
- [../lua-api/index.md](../lua-api/index.md) — справочник Lua API.

## Следующий шаг

[Перейти к разделу «Искусственный интеллект» →](../artificial-intelligence/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Строительство](../construction/index.md){ .md-button }

[Далее: Искусственный интеллект →](../artificial-intelligence/index.md){ .md-button .md-button--primary .lesson-next }

</div>
