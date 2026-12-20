# Фракции и стороны (side)

Страница объясняет, как в Recoil Engine `2026.11.11` устроены фракции: строка `side` у команды, файл `gamedata/sidedata.lua`, связь стороны со стартовым юнитом и базовый гаджет `game_spawn.lua`. Практические данные, Lua API и примеры идут первыми, C++-детали парсинга и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). В движке «фракция» представлена строкой `side`: `SideParser` читает `gamedata/sidedata.lua` и связывает имя стороны со стартовым юнитом (`startUnit`). Отдельной нативной системы бонусов/технологий фракций **нет** (`UNSUPPORTED`); всё, кроме выбора стартового юнита, делается данными `UnitDef` и Lua-логикой.

## Что такое `side` в движке

```mermaid
flowchart LR
    TDF["gamedata/sidedata.tdf<br/>(legacy)"] --> LUA["gamedata/sidedata.lua<br/>(базовый конвертер)"]
    LUA --> SP["SideParser::Load"]
    SP --> SD["Spring.GetSideData()"]
    SS["стартовый скрипт<br/>[TEAM] Side=arm"] --> TB["TeamBase::SetValue('side', ...)<br/>нижний регистр"]
    TB --> TI["Spring.GetTeamInfo<br/>5-й возврат = side"]
    TI --> GS["game_spawn.lua<br/>select(5, GetTeamInfo)"]
    SD --> GS
    GS --> CU["Spring.CreateUnit(startUnit, ...)"]
```

- `SideParser::Load` парсит `gamedata/sidedata.lua` в VFS мода и читает корневую таблицу-массив элементов с полями `name` и `startUnit` ([`rts/Sim/Misc/SideParser.cpp#L24-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L24-L75), `VERIFIED_SOURCE`). Внутреннее `sideName` приводится к нижнему регистру (`StringToLower`), `caseName` сохраняет исходный регистр, `startUnit` тоже приводится к нижнему регистру.
- **Файла `gamedata/sides.lua` в движке нет** — используется именно `sidedata.lua`. Базовый `cont/base/springcontent/gamedata/sidedata.lua` не содержит списка сторон: он ищет `gamedata/sidedata.tdf`, парсит его через `gamedata/parse_tdf.lua`, переименовывает поле `commander` в `startunit` и переупаковывает секции `side0`, `side1`, … в Lua-массив с индексацией с 1; если TDF-файла нет, возвращает `{}` ([`cont/base/springcontent/gamedata/sidedata.lua#L1-L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sidedata.lua#L1-L48), `VERIFIED_SOURCE`).
- Команда в стартовом скрипте `[TEAM] Side=ARM` сохраняется в `TeamBase::sideName` в нижнем регистре (`arm`) через `TeamBase::SetValue` ([`rts/Sim/Misc/TeamBase.cpp#L55-L77`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamBase.cpp#L55-L77), `VERIFIED_SOURCE`). Пятый возврат `Spring.GetTeamInfo(teamID)` — `side` (строка в нижнем регистре) ([`LuaSyncedRead.cpp#L1773-L1814`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1773-L1814), `VERIFIED_SOURCE`).

## Формат `sidedata.lua`

Базовый загрузчик ожидает массив таблиц (индексы 1..N) с полями `name` (caseName) и `startUnit` ([`SideParser.cpp#L54-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L54-L69), `VERIFIED_SOURCE`):

```lua
-- gamedata/sidedata.lua — иллюстративный пример для мода (не запускалось).
return {
    { name = "Arm",  startUnit = "armcom" },
    { name = "Core", startUnit = "corcom" },
}
```

Если в моде есть `gamedata/sidedata.tdf` и вы не переопределяете `sidedata.lua`, сработает базовый конвертер: секции `[side0]`, `[side1]`, … с `name` и `commander` (переименовывается в `startunit`). Если значения `name`/`startUnit` пустые или дублируются, `SideParser` пишет ошибку в лог и пропускает элемент ([`SideParser.cpp#L65-L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L65-L72), `VERIFIED_SOURCE`).

> `SideParser` также подмешивает `Spring.GetModOptions` в окружение `sidedata.lua` в клиентской сборке (не в `unitsync`/`DEDICATED`), чтобы можно было выбирать стороны в зависимости от ModOptions ([`SideParser.cpp#L30-L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L30-L38), `VERIFIED_SOURCE`).

## Lua API сторон

| Функция | Фактическое поведение | Статус |
|---|---|---|
| `Spring.GetSideData()` | Без аргументов возвращает массив таблиц `{ sideName = ..., caseName = ..., startUnit = ... }` (индексы 1..N) | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L1490-L1525`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1490-L1525) |
| `Spring.GetSideData(sideName)` | Возвращает 2 значения: `startUnit, caseName`; если сторона не найдена/пустой `startUnit` — ничего не возвращает | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L1499-L1511`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1499-L1511) |
| `Spring.GetSideData(index)` | Возвращает 3 значения: `sideName (lowercase), startUnit, caseName`; индекс с 1, при неверном — ничего | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L1512-L1521`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1512-L1521) |
| `Spring.GetTeamInfo(teamID [, getTeamKeys])` | 5-й возврат — `side`; 7-й — `incomeMultiplier`; 8-й (если `getTeamKeys ~= false`) — `customTeamKeys` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L1773-L1814`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1773-L1814) |
| `Spring.SetTeamSide` / `Spring.SetSideData` | **Не существует**; сторона задаётся стартовым скриптом/лобби при создании команды и не меняется через Lua API | `UNSUPPORTED` (нет в `LuaSyncedCtrl.cpp`/`LuaSyncedRead.cpp` регистрациях) |

Пример чтения (иллюстративно, не запускалось):

```lua
-- LuaRules, synced
for _, teamID in ipairs(Spring.GetTeamList()) do
    local side = select(5, Spring.GetTeamInfo(teamID))
    local startUnit, caseName
    if side and side ~= "" then
        startUnit, caseName = Spring.GetSideData(side)
    end
    Spring.Echo(string.format("team %d: side=%q startUnit=%s (%s)",
        teamID, tostring(side), tostring(startUnit), tostring(caseName)))
end
```

## Кто и когда спавнит стартовый юнит

Движок **не создаёт** стартовый юнит сам по себе — это делает базовый синхронизированный гаджет `game_spawn.lua` ([`cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L27-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L27-L113), `VERIFIED_SOURCE`):

1. В `GameStart`, если в игре уже есть юниты (`#Spring.GetAllUnits() > 0`), гаджет ничего не делает (совместимость с модами, которые спавнят сами).
2. Для каждой команды, кроме Gaia (`Spring.GetGaiaTeamID()`), вычисляется стартовый юнит:
   - если `side` команды не пустая — `Spring.GetSideData(side)`;
   - если пустая — берётся сторона по кругу `sidedata[1 + teamID % #sidedata]`.
3. Позиция — `Spring.GetTeamStartPosition(teamID)`, привязка X/Z к сетке 16, `Y = Spring.GetGroundHeight(x, z)`, направление (`facing`) — к центру карты; затем `Spring.CreateUnit(startUnit, x, y, z, facing, teamID)`.
4. Стартовые ресурсы: `teamOptions.startmetal` / `startenergy` из `customTeamKeys` (8-й возврат `GetTeamInfo`) или `modOptions.startmetal` / `startenergy`, иначе `1000`. Гаджет выставляет склад (`SetTeamResource(teamID, "ms", m)`), обнуляет ресурс и добавляет его через `AddTeamResource` (чтобы старт учитывался как доход) ([`game_spawn.lua#L57-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L57-L113), `VERIFIED_SOURCE`).

Чтобы полностью заменить спавн, мод может отключить базовый гаджет или самостоятельно создать стартовые юниты до `GameStart` (тогда проверка `#Spring.GetAllUnits() > 0` в базовом гаджете отключит его). Сторона в стартовом скрипте задаётся в секции `[TEAM]` (`Side=...`), а также исторически как `Side` в настройке игры ([`GameSetup.cpp#L415-L430`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L415-L430), `VERIFIED_SOURCE`).

## Фракции как игровая механика

Нативно «фракция» — это только:

- строка `side` у команды (для интерфейса/логики Lua);
- пара `side -> startUnit` для стартового юнита (через `sidedata.lua` и базовый гаджет).

Чего **нет** нативно (`UNSUPPORTED`):

- отдельных бонусов/штрафов к экономике, оружию, зданию или опыту в зависимости от `side`;
- своих технологических деревьев или ограничений на постройку по стороне;
- принудительной проверки соответствия `startUnit` стороне (движок просто передаёт строку в `Spring.CreateUnit`).

Практическая реализация фракционных различий:

| Задача | Штатный способ | Статус |
|---|---|---|
| Разные стартовые юниты | `sidedata.lua` (`startUnit`) или собственный спавн в `LuaRules` | `VERIFIED_SOURCE` |
| Разные наборы зданий/юнитов | Разные `UnitDef.buildOptions` у строителей/фабрик каждой фракции (данные мода) | `DOCUMENTED` (данные, не отдельный API) |
| Ограничение постройки чужой фракции | `AllowCommand` / `AllowUnitCreation` проверяют `Spring.GetTeamInfo(teamID)` → `side` и `UnitDef` | `VERIFIED_SOURCE` (call-in) |
| Фракционные бонусы (доход, здоровье, оружие) | `TeamRulesParam`/`UnitRulesParam` + Lua-модификация при `UnitFinished` (`SetUnitMaxHealth`, `SetUnitWeaponState`, `SetUnitResourcing` и т. д.) или отдельные `UnitDef`/`WeaponDef` | `EXPERIMENTAL` (Lua-логика); нативно `UNSUPPORTED` |
| Фракционная дипломатия | `Spring.SetAlly`/`AreTeamsAllied` и собственные таблицы в `RulesParams` (нативных пактов/войн нет) | `PARTIAL` |

Пример запрета постройки «чужой» фракции (иллюстративно):

```lua
-- LuaRules, synced; не запускалось.
-- Пусть у каждого юнита в customParams.faction = "arm" / "core".
local function udFaction(defID)
    local ud = UnitDefs[defID]
    return (ud and ud.customParams and ud.customParams.faction) or nil
end

function AllowUnitCreation(unitDefID, builderID, builderTeam)
    local want = udFaction(unitDefID)
    if not want then return true, true end
    local teamSide = select(5, Spring.GetTeamInfo(builderTeam))
    if teamSide ~= "" and teamSide ~= string.lower(want) then
        return false, true
    end
    return true, true
end
```

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` (элемент `sidedata.lua`) | string | — | Отображаемое имя стороны (`caseName`) | `name = "Arm"` |
| `startUnit` (элемент `sidedata.lua`) | string | — | Имя `UnitDef` стартового юнита | `startUnit = "armcom"` |
| `[TEAM] Side` (стартовый скрипт) | string | `""` | Сторона команды; хранится в нижнем регистре | `Side=Arm` |
| `GetSideData()` | возврат | — | Массив таблиц с `sideName`/`caseName`/`startUnit` | `for _, s in ipairs(Spring.GetSideData()) do ... end` |
| `GetSideData(sideName)` | возврат | — | `startUnit, caseName` | `local startUnit, caseName = Spring.GetSideData("arm")` |
| `GetSideData(index)` | возврат | — | `sideName, startUnit, caseName` | `local side, unit, caseName = Spring.GetSideData(1)` |
| `startmetal` / `startenergy` | number/string | `1000` | Стартовые ресурсы из `customTeamKeys`/ModOptions; `game_spawn.lua` | `startmetal = 2000` |
| `customParams.faction` | string | — | Пользовательский тег фракции для Lua-логики | `faction = "arm"` |

## Проверка в игре

1. Добавьте в свою игру `gamedata/sidedata.lua` с массивом сторон (как в примере) и убедитесь, что указанные `startUnit` существуют в `units/`.
2. Запустите матч со стартовым скриптом, задающим `[TEAM0] Side=Arm`; в `infolog.txt` выведет список команд и сторон через пример чтения выше.
3. Проверьте, что в `GameStart` появился стартовый юнит, заданный `startUnit`; его позиция привязана к сетке 16, а ресурсы команды соответствуют `startmetal`/`startenergy`.
4. Вызовите `Spring.GetSideData()` и `Spring.GetSideData("arm")`; убедитесь, что возвращаются таблицы/пары значений, а не строки.
5. Проверьте ограничение постройки: задайте `customParams.faction` у юнита и попробуйте построить его командой другой стороны — `AllowUnitCreation` должен вернуть `false, true` (заказ будет удалён).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Сторона не находится в `GetSideData(side)` | Имя файла не `sidedata.lua` (например, ищут `sides.lua`), пустой `startUnit` или неверный регистр | Используйте `gamedata/sidedata.lua`; `FindSide` приводит имя к нижнему регистру, но `side` из `GetTeamInfo` уже в нижнем регистре |
| `GetSideData()` обрабатывают как массив строк | Без аргументов функция возвращает массив **таблиц** с полями `sideName`, `caseName`, `startUnit` | Используйте `sides[i].startUnit`/`sides[i].sideName` или `Spring.GetSideData(index)` для тройки значений |
| Стартовый юнит не появляется | Отключён `game_spawn.lua`, в игре уже есть юниты (`#GetAllUnits() > 0`) или `side` не задана и `sidedata` пуст | Проверьте лог и наличие стартового юнита; при собственном спавне создавайте юниты сами до `GameStart` |
| `GetTeamInfo` возвращает `side` в нижнем регистре | `TeamBase::SetValue` нормализует сторону | Сравнивайте с `string.lower("Arm")`, а не с `"ARM"` |
| `Spring.SetTeamSide`/`SetSideData` не найдены | Смена стороны в API отсутствует | Задавайте `Side` в стартовом скрипте/лобби до старта |
| Нативные бонусы фракции не работают | В движке нет системы бонусов фракций | Реализуйте через `UnitRulesParam`/Lua-сеттеры или отдельные `UnitDef`/`WeaponDef` |
| `startUnit` пустой/дублируется | `SideParser` пропускает такие элементы с ошибкой в лог | Проверьте `sidedata.lua` и `infolog.txt` |
| `customParams.faction` сравнивается с числом | `customParams` хранит строки | Используйте строки и `string.lower` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`SideParser`.** `Load` читает `gamedata/sidedata.lua` через VFS мода; в клиентской сборке в окружение добавляется `Spring.GetModOptions` (кроме `unitsync`/DEDICATED). `sideName` нормализуется `StringToLower`, `caseName` сохраняет исходный регистр, `startUnit` нормализуется в нижний регистр. Пустые/дублирующиеся `name` или `startUnit` пропускаются с записью в лог. `FindSide` также нормализует искомое имя ([`SideParser.cpp#L24-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L24-L94), [`SideParser.cpp#L83-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L83-L94), `VERIFIED_SOURCE`).

    **`Spring.GetSideData`.** Без аргументов создаёт таблицу из `sideParser.GetCount()` элементов, каждый — таблица с ключами `sideName`, `caseName`, `startUnit` (индексация с 1). С `sideName` возвращает `startUnit`, `caseName` (или ничего при пустом `startUnit`); с числом — `sideName`, `startUnit`, `caseName` (или ничего при неверном индексе) ([`LuaSyncedRead.cpp#L1490-L1525`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1490-L1525), `VERIFIED_SOURCE`).

    **`game_spawn.lua`.** В `GameStart` при `#Spring.GetAllUnits() > 0` выходит; иначе для каждой команды, кроме Gaia, выбирает стартовый юнит по `side` или по кругу `sidedata[1 + teamID % #sidedata]`, привязывает X/Z к сетке `16 * floor((x + 8) / 16)`, берёт `Y = GetGroundHeight`, направление к центру карты и вызывает `CreateUnit`. Ресурсы: `teamOptions.startmetal`/`startenergy` или `modOptions`, иначе `1000`; `SetTeamResource("ms", m)`/`SetTeamResource("m", 0)`/`AddTeamResource("m", m)` и аналогично для энергии ([`game_spawn.lua#L27-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L27-L113), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - `SideParser` и `sidedata`: [`SideParser.cpp#L24-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L24-L94), [`cont/base/springcontent/gamedata/sidedata.lua#L1-L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sidedata.lua#L1-L48).
    - `TeamBase`/`GetTeamInfo`/`GetSideData`: [`TeamBase.cpp#L55-L77`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamBase.cpp#L55-L77), [`LuaSyncedRead.cpp#L1490-L1525`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1490-L1525), [`LuaSyncedRead.cpp#L1773-L1814`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1773-L1814).
    - Стартовый спавн: [`game_spawn.lua#L27-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L27-L113), [`GameSetup.cpp#L415-L430`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L415-L430).
    - `VERIFIED_SOURCE`: парсинг сторон, API и логика спавна подтверждены по pinned-исходникам; `PARTIAL`: пример чтения и пример `AllowUnitCreation` иллюстративные и в движке не запускались. Уточнено: `GetSideData()` без аргументов возвращает массив таблиц с именованными полями, а не массив троек.

## Связанные материалы

- [index.md](index.md) — обзор игровых механик.
- [teams-allies-diplomacy.md](teams-allies-diplomacy.md) — команды, альянсы, стартовые позиции.
- [../configuration/start-scripts.md](../configuration/start-scripts.md) — формат стартового скрипта, секции `[TEAM]`, `[ALLYTEAM]`.
- [../economy/storage-and-income.md](../economy/storage-and-income.md) — стартовые ресурсы в `game_spawn.lua`.
- [victory-modes.md](victory-modes.md) — `game_end.lua`, учитывающий Gaia и LuaAI.

## Следующий шаг

[Условия победы и завершение игры →](victory-modes.md)
