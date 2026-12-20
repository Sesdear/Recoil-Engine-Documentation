# Экономика

У команды есть два встроенных ресурса: металл и энергия. Для каждого отдельно проверяйте запас, доход и вместимость склада. На этой странице вы добавите добычу и генерацию, а затем проверите числа в логе.

Этот раздел объясняет встроенную экономику Recoil Engine `2026.11.11`: два нативных ресурса (`metal` и `energy`), склады команды, доход, расход, переполнение и шаринг. Сначала вы создадите добытчик металла и генератор энергии, проверите их работу через `Spring.GetTeamResources` и `Spring.GetUnitMetalExtraction`, а затем найдёте в конце страницы карту остальных материалов раздела.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для нативной модели ресурсов (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Материал описывает только встроенные в движок механизмы; всё, что выходит за два нативных ресурса, явно помечено как Lua-реализация или как требующее модификации C++. Примеры ниже — иллюстративные (`PARTIAL`: сверены с API и исходниками, но отдельно в движке не запускались).

## Что это такое

В Recoil Engine есть ровно **два нативных ресурса** — `metal` и `energy`. Они не задаются настройками мода: каждый `CTeam` хранит текущие количества в `SResourcePack res` и максимальные вместимости в `SResourcePack resStorage`, а константа `MAX_RESOURCES = 2` зафиксирована в C++ ([`rts/Sim/Misc/Resource.h#L11-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L24), `VERIFIED_SOURCE`).

Каждый юнит, фабрика или генератор пишет доход и расход в **общий котёл команды**. Игрок не распределяет металл между зданиями вручную: когда команде не хватает ресурсов, стройка и производство просто приостанавливаются до появления достаточной суммы.

## Зачем это нужно

Представьте начало матча в RTS:

1. У команды есть стартовый металл и энергия.
2. Строитель ставит металлоэкстрактор на металл-карту и солнечную панель рядом с базой.
3. Экстрактор начинает давать металл, панель — энергию, а склад увеличивает максимальный запас.
4. Игрок заказывает фабрику и танки: движок списывает `metalCost` и `energyCost` с общего склада, а при нехватке ресурсов ставит стройку на паузу.
5. Интерфейс показывает запас, лимит, доход и расход через `Spring.GetTeamResources`.

Понимание этой модели нужно для баланса, загрузки игр, создания собственных ресурсов и диагностики «почему ничего не строится».

## Как это работает

- **Запас** — сколько ресурса есть у команды сейчас.
- **Доход** — сколько она получает за секунду, пока источники работают.
- **Вместимость** — сколько помещается на складе. Большой доход не помогает, если склад переполнен.

Для первого теста создайте солнечную панель и отдельно сравните запас, доход и вместимость. Для добычи металла поставьте экстрактор на участок карты, где есть металл.

??? note "Внутреннее устройство движка (C++) и правила учёта"

    Упрощённый поток ресурсов команды:

    ```mermaid
    flowchart LR
        SRC["Экстракторы, генераторы,<br/>Lua-начисления"] --> RES["CTeam.res<br/>(metal, energy)"]
        RES --> LIM["CTeam.resStorage<br/>(лимит склада)"]
        RES --> SPEND["Стройка, производство,<br/>оружие, upkeep"]
        RES -->|"больше лимита"| EXCESS["Избыток за кадр<br/>→ ResourceExcess"]
        EXCESS --> SHARE["resDelayedShare<br/>→ автошаринг союзникам"]
        RES --> READ["Spring.GetTeamResources<br/>Statistics / UI"]
    ```

    Ключевые правила нативной экономики:

    - **Юнит сам добавляет ресурсы в котёл команды.** Доход задаётся полями `UnitDef` (`metalMake`, `energyMake`, `extractsMetal`, `windGenerator`, `tidalGenerator`, `makesMetal`) или Lua-функциями `Spring.AddTeamResource`/`Spring.SetUnitResourcing`.
    - **Доход и расход считаются в пересчёте на секунду.** `CUnit::SlowUpdate` выполняется раз в 15 кадров при 30 кадрах симуляции в секунду, поэтому значения `UnitDef` умножаются на `0.5` за обновление.
    - **Склады складываются из зданий.** `metalStorage` и `energyStorage` прибавляются к `resStorage` команды после завершения постройки здания и снимаются при превращении в нанофрейм, уничтожении или смене команды.
    - **Списание атомарно.** Перед шагом стройки или выстрелом движок проверяет наличие всей суммы; при нехватке ресурсов прогресс не идёт, а запрос учитывается в `pull` (см. [construction-costs.md](construction-costs.md)).
    - **Переполнение и шаринг.** Излишек сверх склада либо обрабатывается Lua-call-in'ом `ResourceExcess`, либо раздаётся союзникам по `AllyTeam` (см. [storage-and-income.md](storage-and-income.md)).
    - **Третий ресурс, топливо, рынок и технологии не нативны.** Единственный штатный контейнер расширяемого состояния — `RulesParam` (`Game`/`Team`/`Player`/`Unit`/`Feature`) плюс synced-call-in'ы; готовые Lua-паттерны собраны в [custom-resources.md](custom-resources.md) и [examples.md](examples.md).

    > **Важно про `Spring.GetTeamResources`.** Функция возвращает **девять** значений для запрошенного ресурса: `currentLevel, storage, pull, income, expense, share, sent, received, excess` ([`LuaSyncedRead.cpp#L1833-L1890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1890), `VERIFIED_SOURCE`). Если вам нужно только текущее количество, берите первый возврат: `local metal = Spring.GetTeamResources(teamID, "m")`.

## Практическая реализация

Создадим два здания для учебной игры `minimal-game.sdd` из [урока 01](../tutorials/01-first-game.md) и [урока 02](../tutorials/02-first-unit.md):

- `mex` — металлоэкстрактор с `extractsMetal` и небольшим расходом энергии;
- `solar` — солнечная панель с `energyMake` и прибавкой к складу энергии;
- `economy_report` — synced-гаджет, который раз в несколько секунд печатает состояние ресурсов и добычу экстракторов в `infolog.txt`.

Файлы размещаются в игре так:

```text
minimal-game.sdd/
├── units/
│   ├── mex.lua                 # новый металлоэкстрактор
│   └── solar.lua               # новая солнечная панель
├── LuaRules/Gadgets/
│   └── economy_report.lua      # проверка через Spring.GetTeamResources
├── objects3d/starter_tank.s3o  # уже есть из урока 02
└── weapons/noweapon.lua        # уже есть из урока 02
```

Модель `starter_tank.s3o` и заглушка `noweapon` переиспользуются из урока 02, чтобы пример запускался без новых ассетов. Для полноценного учебного стенда с готовыми моделями и автоматическим поиском металла смотрите проект [`examples/projects/12-resource-extractor`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/12-resource-extractor) ([описание](../projects/12-resource-extractor.md)).

Порядок действий:

1. Создайте `units/mex.lua` и `units/solar.lua` из раздела [«Пример кода»](#пример-кода).
2. Создайте гаджет `LuaRules/Gadgets/economy_report.lua` (там же).
3. Запустите игру командой из урока 01, включите читы и создайте здания в чате: `/cheat`, затем `/give mex` и `/give solar`. Экстрактор направляйте на светлое пятно металл-карты: без металла под ним добыча будет нулевой.
4. Подождите несколько секунд и проверьте `infolog.txt` (см. [«Проверка в игре»](#проверка-в-игре)).

### Проверка в игре

После `/give solar` и завершения постройки в логе должны появиться строки вида:

```text
[economy] team 0 metal=.../... pull=... income=... expense=... energy=.../... pull=... income=... expense=...
[economy] team 0 mex id=... extraction=.../s
```

Что проверить:

- **Энергия растёт.** После постройки `solar` (`energyMake = 10`) поле `energy` увеличивается, а `income` в окне последнего обновления становится положительным. Если постройка только началась, сначала списывается стоимость, а прибавка к складу появится после завершения.
- **Металл добывается только на металл-карте.** `Spring.GetUnitMetalExtraction(unitID)` вернёт `0` (или `nil`, если это не экстрактор), если здание стоит вне клеток с металлом либо ещё не активировано. Для `mex` указано `activateWhenBuilt = true`, поэтому он активируется автоматически после завершения постройки.
- **Склад изменился.** `storage` энергии увеличивается на `100` после постройки `solar`; стартовый лимит команды по умолчанию — `1000000` по каждому ресурсу.
- **При нехватке энергии экстрактор не добывает.** У `mex` есть `energyUse = 3`: если на счету команды нет энергии на upkeep, тик добычи пропускается.

Для проверки конкретного юнита можно прочитать `Spring.GetUnitResources(unitID)` (возвращает `metalMake, metalUse, energyMake, energyUse`) и `Spring.GetUnitStorage(unitID)`.

## Пример кода

### 1. Металлоэкстрактор `units/mex.lua`

```lua
-- units/mex.lua (иллюстративный UnitDef; требует model starter_tank.s3o и noweapon)
return {
    mex = {
        name        = "Metal Extractor",
        description = "Добывает металл из металл-карты.",
        objectname  = "starter_tank.s3o",
        script      = "none.lua",

        health    = 450,
        metalcost = 70,
        energycost = 40,
        buildtime = 120,

        footprintx = 2,
        footprintz = 2,
        sightdistance = 300,
        yardmap    = "oo oo",

        canmove   = false,
        canattack = false,

        extractsmetal     = 0.001, -- глубина добычи из металл-карты
        energyuse         = 3,     -- -3 энергии/с при activated
        activatewhenbuilt = true,  -- включить сразу после постройки
        onoffable         = true,

        explodeas      = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

Здесь важны четыре поля:

- `extractsmetal` включает экстрактор (`extractsMetal > 0` и `extractRange > 0`); радиус добычи берётся из `mapinfo.extractorRadius` карты, а не из UnitDef.
- `energyuse` — расход энергии в секунду, который действует только у активированного юнита.
- `activatewhenbuilt = true` автоматически вызывает активацию после завершения постройки; без этого `energyuse` и добыча не заработают, пока игрок не включит здание.
- `yardmap` и неподвижность (`canmove = false`) делают юнит зданием; без непустого `yardmap` это не здание и не фабрика.

### 2. Солнечная панель `units/solar.lua`

```lua
-- units/solar.lua (иллюстративный UnitDef; требует model starter_tank.s3o и noweapon)
return {
    solar = {
        name        = "Solar Panel",
        description = "Даёт энергию и увеличивает склад команды.",
        objectname  = "starter_tank.s3o",
        script      = "none.lua",

        health    = 400,
        metalcost = 80,
        energycost = 0,
        buildtime = 120,

        footprintx = 2,
        footprintz = 2,
        sightdistance = 260,
        yardmap    = "oo oo",

        canmove   = false,
        canattack = false,

        energymake    = 10,   -- +10 энергии/с (безусловно)
        energystorage = 100,  -- +100 к лимиту склада после постройки

        explodeas      = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

`energyMake` начисляется безусловно, даже если юнит выключен; `energyStorage` попадает в общий склад команды только после завершения постройки.

### 3. Гаджет проверки `LuaRules/Gadgets/economy_report.lua`

```lua
-- LuaRules/Gadgets/economy_report.lua
function gadget:GetInfo()
    return {
        name    = "Economy Report",
        desc    = "Печатает ресурсы команд и добычу экстракторов",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

-- Гаджет должен работать только в synced-части LuaRules.
if not gadgetHandler:IsSyncedCode() then
    return false
end

local REPORT_FRAMES = 150 -- раз в 5 секунд при GAME_SPEED = 30

local function reportTeam(teamID)
    -- Первые пять из девяти возвратов GetTeamResources:
    -- current, storage, pull, income, expense (далее share, sent, received, excess).
    local m, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
    local e, eStorage, ePull, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")
    if not m or not e then
        return
    end

    Spring.Echo(string.format(
        "[economy] team %d metal=%.1f/%.1f pull=%.1f income=%.2f expense=%.2f energy=%.1f/%.1f pull=%.1f income=%.2f expense=%.2f",
        teamID, m, mStorage or 0, mPull or 0, mIncome or 0, mExpense or 0,
        e, eStorage or 0, ePull or 0, eIncome or 0, eExpense or 0))

    for _, unitID in ipairs(Spring.GetTeamUnits(teamID) or {}) do
        local defID = Spring.GetUnitDefID(unitID)
        local ud = defID and UnitDefs[defID]
        if ud and ud.extractsMetal and ud.extractsMetal > 0 then
            local extraction = Spring.GetUnitMetalExtraction(unitID)
            Spring.Echo(string.format(
                "[economy] team %d mex id=%d extraction=%.4f/s",
                teamID, unitID, extraction or 0))
        end
    end
end

function gadget:GameFrame(frame)
    if frame % REPORT_FRAMES ~= 0 then
        return
    end
    for _, teamID in ipairs(Spring.GetTeamList()) do
        reportTeam(teamID)
    end
end
```

Гаджет вызывается в synced-контексте, поэтому может читать ресурсы любой команды и состояние юнитов. Проверка `frame % REPORT_FRAMES ~= 0` обязательна: `GameFrame` приходит каждый симуляционный кадр, а логирование чаще раза в несколько секунд создаёт лишнюю нагрузку и засоряет `infolog.txt`.

## Описание параметров

### Поля `UnitDef` для ресурсных зданий

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `extractsmetal` (`extractsMetal`) | number | `0` | Глубина добычи металла из металл-карты; `0` — не экстрактор. Радиус берётся из `mapinfo.extractorRadius` | `extractsmetal = 0.001` |
| `energymake` (`energyMake`) | number | `0` | Безусловный доход энергии в секунду; работает и при выключенном юните | `energymake = 10` |
| `metalmake` (`metalMake`) | number | `0` | Безусловный доход металла в секунду | `metalmake = 2` |
| `energyuse` / `energyupkeep` | number | `0` | Расход энергии в секунду при `activated`; при нехватке энергии условное производство не идёт | `energyuse = 3` |
| `metaluse` / `metalupkeep` | number | `0` | Расход металла в секунду при `activated` | `energyupkeep = 5` |
| `makesmetal` (`makesMetal`) | number | `0` | Производство металла при `activated` и успешной оплате upkeep | `makesmetal = 2` |
| `energystorage` (`energyStorage`) | number | `0` | Прибавка к складу энергии команды после завершения постройки | `energystorage = 100` |
| `metalstorage` (`metalStorage`) | number | `0` | Прибавка к складу металла команды после завершения постройки | `metalstorage = 500` |
| `windgenerator` (`windGenerator`) | number | `0` | Потолок выработки от ветра (энергия/с) при `activated` | `windgenerator = 10` |
| `tidalgenerator` (`tidalGenerator`) | number | `0` | Множитель выработки от прилива; в этой версии добавляется вне проверки `activated` | `tidalgenerator = 1` |
| `activatewhenbuilt` (`activateWhenBuilt`) | bool | `false` | Автоматически активировать юнит при завершении постройки | `activatewhenbuilt = true` |
| `onoffable` | bool | `false` | Разрешить игроку включать/выключать юнит командой `CMD.ONOFF` | `onoffable = true` |
| `yardmap` | string | `""` | Карта проходимости/застройки; непустая строка нужна, чтобы юнит считался зданием | `yardmap = "oo oo"` |
| `footprintx`, `footprintz` | int | `1` | Размер площадки в единицах TA; в движке умножается на 2 | `footprintx = 2` |

### Параметры карты (`mapinfo.lua`)

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `extractorRadius` | number | `500` | Радиус добычи экстракторов в эльмах | `extractorRadius = 500` |
| `maxMetal` | number | `0.02` | Масштаб значений металл-карты | `maxMetal = 0.02` |
| `tidalStrength` | number | `0` | Сила приливов на карте | `tidalStrength = 20` |
| `atmosphere.minWind` | number | `5` | Минимальная сила ветра | `minWind = 5` |
| `atmosphere.maxWind` | number | `25` | Максимальная сила ветра | `maxWind = 25` |

### Параметры примера-гаджета

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `REPORT_FRAMES` | int | `150` в примере | Период отчёта в симуляционных кадрах | `frame % REPORT_FRAMES ~= 0` |
| `teamID` | TeamID | — | Команда, ресурсы которой читаются | `Spring.GetTeamResources(teamID, "metal")` |
| `resource` | string | — | Имя ресурса: `"m"`, `"e"`, `"metal"` или `"energy"` | `"energy"` |

## Проверка в игре

1. Запустите `minimal-game.sdd` как в [уроке 01](../tutorials/01-first-game.md).
2. В чате локального матча выполните `/cheat`, затем `/give solar` и `/give mex` (экстрактор ставьте на металл-карту).
3. Откройте `infolog.txt` и найдите строки с меткой `[economy]`. Они должны повторяться раз в 5 секунд.
4. Убедитесь, что после завершения постройки `solar` выросло значение `energy` и `storage` энергии; после постройки `mex` на металле появляется `extraction` больше нуля.
5. Если хотите проверить добычу на карте без металла, поставьте `mex` в произвольную точку: `extraction = 0` — ожидаемое поведение, а не ошибка загрузки.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Экстрактор стоит, но не добывает металл | Под ним нет металл-карты, юнит не активирован или не хватает энергии на `energyUse` | Проверьте `Spring.GetUnitMetalExtraction(unitID)`, `Spring.GetUnitIsActive(unitID)` и `Spring.GetTeamResources(teamID, "energy")`; поставьте `activatewhenbuilt = true` и здание на светлое пятно металл-карты |
| `energyUse` не работает или поле не читается в Lua | В Lua-таблице `UnitDefs` поле называется `energyUpkeep`, а `energyUse` — только входной тег UnitDef | В UnitDef-файле используйте `energyUse`/`energyUpkeep`; в Lua читайте `UnitDefs[id].energyUpkeep` |
| Солнечная панель не даёт энергию, хотя `energyMake` задан | Ошибка в имени тега/файла, UnitDef не загрузился из-за модели или скрипта | Проверьте `infolog.txt` на ошибки загрузки `UnitDef` и имя модели в `objects3d/` |
| Склад не увеличился | Здание ещё строится (нанофрейм) или было уничтожено/превращено в нанофрейм | Проверьте `Spring.GetTeamResources(teamID, "m")` после завершения постройки; вклад склада добавляется в `FinishedBuilding` |
| Добыча двух экстракторов меньше ожидаемой суммы | Экстракторы перекрываются радиусом `extractorRadius` и делят клетки металл-карты | Разнесите экстракторы или проверьте `Spring.GetMetalExtraction(x, z)`/`GetUnitMetalExtraction`; суммарная добыча клетки не удваивается |
| В Lua читается не то значение ресурса | `GetTeamResources` возвращает 9 значений; второе — склад, третье — `pull`, а не доход | Явно перечисляйте нужные возвраты: `local cur, storage, pull, income, expense = Spring.GetTeamResources(teamID, "m")` |
| Попытка изменить ресурсы из LuaUI | `SetTeamResource`/`AddTeamResource` существуют только в synced-контексте (`LuaRules`/`LuaGaia`) | Отправьте запрос из `LuaUI` в `LuaRules` через `Spring.SendLuaRulesMsg`, а изменение выполняйте в synced-гаджете |
| Нужен третий ресурс, а его нет в API | В движке жёстко зашиты два ресурса `metal` и `energy` | Храните дополнительный ресурс в `TeamRulesParam` и реализуйте логику в Lua — см. [custom-resources.md](custom-resources.md) |
| Ветер или прилив равны нулю | Карта не задаёт ветер/прилив либо здание не активировано (для ветра) | Проверьте `Game.windMin`/`Game.windMax`, `Spring.GetWind()`, `Spring.GetTidal()` и `mapinfo.lua` |
| `tidalGenerator` даёт энергию у выключенного юнита | В `CUnit::SlowUpdate` прилив добавляется вне проверки `activated` (комментарий в исходнике отмечает это как возможную ошибку) | Не полагайтесь на отключение приливного генератора через `onoff` без проверки вашей версии движка |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Компоненты нативной модели.** Таблица из исходников (все строки `VERIFIED_SOURCE`):

    | Компонент | Назначение | Источник |
    |---|---|---|
    | `SResourcePack` | Пара `metal`/`energy`: количества, стоимости, доход, расход, лимиты; `MAX_RESOURCES = 2` | [`Resource.h#L11-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L24) |
    | `SResourceOrder` | Описание операции «списать use / добавить add» с режимами `quantum`, `overflow`, `separate`, `useIncomeMultiplier` | [`Resource.h#L120-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L120-L145) |
    | `CTeam` | Ресурсы, хранилище, доход/расход/запрос (`pull`), доля автошаринга, статистика команды | [`Team.h#L68-L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.h#L68-L99) |
    | `CTeamHandler` | Тик ресурсов и шаринга раз в `TEAM_SLOWUPDATE_RATE = 30` кадров, обработка `excess` каждый кадр | [`TeamHandler.cpp#L117-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L117-L155), [`GlobalConstants.h#L52-L67`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L67) |
    | `CUnit::SlowUpdate` | Учёт `metalMake`, `energyMake`, `upkeep`/`energyUse`, `makesMetal`, добычи металла, ветра и приливов | [`Unit.cpp#L1147-L1177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1147-L1177) |
    | `CExtractorBuilding` | Расчёт добычи металла из металл-карты с учётом перекрытия экстракторов | [`ExtractorBuilding.cpp#L92-L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L92-L162) |
    | `EnvResourceHandler` | Текущая сила ветра и приливов; ветер меняется плавно, обновление раз в 15 секунд | [`Wind.cpp#L95-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.cpp#L95-L145) |
    | Lua API команд | `Spring.GetTeamResources`, `AddTeamResource`, `UseTeamResource`, `SetTeamResource`, `SetTeamShareLevel`, `ShareTeamResource`, `SetTeamRulesParam` и др. | [`LuaSyncedCtrl.cpp#L128-L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L397), [`LuaSyncedRead.cpp#L118-L423`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L118-L423) |

    **Порядок и формулы.** Схема из исходников: [`Team.cpp#L130-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L146), [`Team.cpp#L274-L369`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L274-L369), [`TeamHandler.cpp#L117-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L117-L155).

    - Стартовая вместимость склада каждого ресурса — `1000000` ([`Team.cpp#L62-L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L62-L76)).
    - Склады добавляются в `resStorage` при завершении постройки и снимаются при превращении в нанофрейм/смене команды ([`Unit.cpp#L452`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L452), [`Unit.cpp#L2235-L2241`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2235-L2241)).
    - `CUnit::AddResources`/`UseResources` обращаются к `CTeam` и учитывают множитель дохода команды ([`Unit.cpp#L2251-L2271`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2251-L2271), [`Team.cpp#L130-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L157)).
    - `UNIT_SLOWUPDATE_RATE = 15` при `GAME_SPEED = 30`: доход из `UnitDef` умножается на `0.5` ([`GlobalConstants.h#L52-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L60), [`Unit.cpp#L1147-L1177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1147-L1177)).
    - При нехватке ресурсов `HaveResources` возвращает `false`, `resPull` увеличивается; частичного списания в `AddBuildPower` нет ([`Unit.cpp#L2071-L2143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2143)).
    - `TeamStatistics` накапливает произведённое/использованное/излишки/переданное/полученное и юнит-счётчики; срез истории пишется каждые `statsPeriod = 15` секунд ([`TeamStatistics.h#L10-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamStatistics.h#L10-L46), [`Team.cpp#L274-L369`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L274-L369)).
    - Заглушки `Spring.GetUnitFuel`/`Spring.SetUnitFuel` возвращают `0`/ничего не делают и помечены в исходниках как удаляемые ([`LuaSyncedRead.cpp#L5890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5890), [`LuaSyncedCtrl.cpp#L3600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3600), `UNSUPPORTED` как нативная система топлива).
    - Дополнительные ресурсы, топливо, налоги, торговля и исследования не нативны; точка расширения — `RulesParams` и synced-call-in'ы ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35)).

??? info "Источники и проверка достоверности"

    - Нативная модель: [`Resource.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L145), [`Team.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.h#L68-L99), [`Team.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L62-L369), [`Unit.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1147-L1177), [`ExtractorBuilding.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L92-L162), [`Wind.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.cpp#L95-L145).
    - Lua API: [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1890), [`LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L397).
    - `VERIFIED_SOURCE`: факты о формулах, полях и возвратах API подтверждены по pinned-исходникам. `PARTIAL`: примеры `mex.lua`, `solar.lua` и гаджета не запускались в движке в рамках этой правки; при использовании проверяйте `infolog.txt`.
    - Учебный проект с проверенным headless-запуском: [12-resource-extractor](../projects/12-resource-extractor.md) и [его лог](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/reports/runtime/examples/12-resource-extractor.log).

## Карта раздела

| Страница | Содержание |
|---|---|
| [resources-metal-energy.md](resources-metal-energy.md) | `metalMake`/`energyMake`, `upkeep`/`energyUse`, `makesMetal`, `extractsMetal`, `extractorRadius`, ветер и приливы, `Spring.SetTidal`/`SetWind`, `Game.tidal`, `Game.extractorRadius` |
| [storage-and-income.md](storage-and-income.md) | Склады, переполнение, `resExcessThisFrame`, `ResourceExcess`, `SetTeamResource`/`AddTeamResource`/`UseTeamResource`, автошаринг и `SetTeamShareLevel`, `GetTeamResources`, статистика |
| [construction-costs.md](construction-costs.md) | Формулы стоимости/времени (`buildTime`, `workerTime`/`buildSpeed`, `metalCost`, `energyCost`), `AddBuildPower`, `Spring.GetUnitBuildParams`, `GetTeamResources` |
| [production.md](production.md) | Очереди фабрик, `CFactoryCAI`, отмена/возврат, `stockpile`, `Spring.GetFactoryCommands` |
| [custom-resources.md](custom-resources.md) | Как делать дополнительные ресурсы, электричество, топливо, цепочки, склады, торговлю, налоги, технологии через Lua |
| [examples.md](examples.md) | Практические иллюстративные примеры: энергосеть, топливо, цепочка, склад, торговля, налоги, tech tree |

## Связанные материалы

- [resources-metal-energy.md](resources-metal-energy.md) — формулы дохода, ветер, приливы, конверсия энергии в металл и `SetUnitResourcing`.
- [storage-and-income.md](storage-and-income.md) — склады, переполнение, автошаринг и полное описание девяти возвратов `GetTeamResources`.
- [construction-costs.md](construction-costs.md) — стоимость и время постройки, `AddBuildPower`.
- [production.md](production.md) — очереди фабрик и `stockpile`.
- [custom-resources.md](custom-resources.md), [examples.md](examples.md) — Lua-надстройки над нативными ресурсами.
- [../tutorials/07-custom-economy.md](../tutorials/07-custom-economy.md) — учебный урок по пользовательскому ресурсу.
- [../projects/12-resource-extractor.md](../projects/12-resource-extractor.md) — готовый проект с экстрактором, солнечной панелью, приливным и ветровым генераторами.
- [../maps/mapinfo.md](../maps/mapinfo.md) — `tidalStrength`, `maxMetal`, `extractorRadius`, `minWind`/`maxWind`.
- [../units/unit-types-resource-extractors.md](../units/unit-types-resource-extractors.md) — обзор юнитов-экстракторов.
- [../construction/index.md](../construction/index.md) — следующий раздел: как строить здания и фабрики.
- [../lua-api/index.md](../lua-api/index.md) — справочник `Spring.GetTeamResources`, `Spring.AddTeamResource`, `Spring.SetUnitResourcing` и других функций.

## Следующий шаг

[Перейти к разделу «Строительство» →](../construction/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Рельеф](../terrain/index.md){ .md-button }

[Далее: Строительство →](../construction/index.md){ .md-button .md-button--primary .lesson-next }

</div>
