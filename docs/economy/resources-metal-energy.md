# Добыча и производство metal/energy

Страница описывает, откуда в Recoil Engine берутся `metal` и `energy`: какие теги `UnitDef` задают безусловный доход, upkeep, конверсию, добычу из металл-карты, ветер и приливы, а также какими Lua-функциями это читать и менять. Сначала идут практические поля и примеры, затем — формулы и C++-подробности в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Все формулы ниже взяты из `CUnit::SlowUpdate`, `CExtractorBuilding`, `EnvResourceHandler` и парсера `UnitDef`.

## Теги `UnitDef`

Парсер `UnitDef::UnitDef(const LuaTable&, ...)` читает следующие ресурсные поля ([`rts/Sim/Units/UnitDef.cpp#L296-L326`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L296-L326), `VERIFIED_SOURCE`):

| Тег UnitDef (алиасы) | Поле C++ | Lua-поле `UnitDefs[id]` | Смысл |
|---|---|---|---|
| `metalMake` | `resourceMake.metal` | `metalMake` | Безусловное производство металла в секунду |
| `energyMake` | `resourceMake.energy` | `energyMake` | Безусловное производство энергии в секунду |
| `metalUpkeep` / `metalUse` | `upkeep.metal` | `metalUpkeep` | Расход металла в секунду (при `activated`) |
| `energyUpkeep` / `energyUse` | `upkeep.energy` | `energyUpkeep` | Расход энергии в секунду (при `activated`) |
| `makesMetal` | `makesResources.metal` | `makesMetal` | Производство металла при оплаченном положительном `upkeep` и `activated` |
| `extractsMetal` | `extractsMetal` | `extractsMetal` | Глубина добычи из металл-карты (0 = не экстрактор) |
| `metalStorage` | `storage.metal` | `metalStorage` | Прибавка к складу команды при завершении постройки |
| `energyStorage` | `storage.energy` | `energyStorage` | То же для энергии |
| `windGenerator` | `windGenerator.energy` | `windGenerator` | Потолок выработки от ветра (энергия/с) |
| `tidalGenerator` | `tidalGenerator.energy` | `tidalGenerator` | Множитель выработки от прилива |
| `activateWhenBuilt` | `activateWhenBuilt` | `activateWhenBuilt` | Автоматически вызвать `Activate()` при завершении постройки |
| `onoffable` | `onoffable` | `onOffable` | Разрешить игроку команду `CMD.ONOFF` |

`metalCost`/`energyCost` и `workerTime`/`buildTime` относятся к стоимости и строительству — см. [construction-costs.md](construction-costs.md) и [../construction/buildpower-assist.md](../construction/buildpower-assist.md). Значение `extractRange` не задаётся в UnitDef напрямую: оно вычисляется как `mapInfo->map.extractorRadius * int(extractsMetal > 0.0f)` ([`UnitDef.cpp#L591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L591), `VERIFIED_SOURCE`) и экспортируется в Lua как `extractRange` ([`LuaUnitDefs.cpp#L702`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L702)).

> **Ловушка `energyUse` vs `energyUpkeep`.** В UnitDef принимаются оба тега, но Lua-поле называется `energyUpkeep`; отдельного `UnitDefs[id].energyUse` нет ([`UnitDef.cpp#L316-L320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L316-L320), [`LuaUnitDefs.cpp#L692-L696`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L692-L696), `VERIFIED_SOURCE`).
>
> **Ловушка `tidal`.** Поля `UnitDef.tidal` нет: для приливов используется `tidalGenerator` (числовой множитель) и `Game.tidal`/`Spring.GetTidal()` ([`LuaConstGame.cpp#L109-L112`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L109-L112), `VERIFIED_SOURCE`).

## Как это работает на практике

### Доход за секунду и активация

- `metalMake` и `energyMake` работают **всегда**, даже при `activated == false` (источник: [`Unit.cpp#L1154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1154)).
- `metalUpkeep`/`energyUse`, `makesMetal`, добыча металла и ветер требуют `activated == true`. По умолчанию `CUnit::activated = false`; автоматическая активация при завершении постройки выполняется только при `activateWhenBuilt = true` ([`Unit.h#L498`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.h#L498), [`Unit.cpp#L449-L450`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L449-L450), `VERIFIED_SOURCE`). Включить/выключить юнит можно командой `CMD_ONOFF` (`onoffable`) или скриптом (`SetUnitValue(ACTIVATION, ...)`), проверить — `Spring.GetUnitIsActive(unitID)` ([`CommandAI.cpp#L897-L905`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L897-L905), [`UnitScript.cpp#L1552-L1564`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1552-L1564), [`LuaSyncedRead.cpp#L3827-L3834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3827-L3834)).
- `tidalGenerator` добавляется **вне** `if (activated)` — в коде оставлен комментарий-замечание, что приливную часть, возможно, стоит поместить под проверку `activated` ([`Unit.cpp#L1175-L1176`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1175-L1176), `VERIFIED_SOURCE`). Не полагайтесь на отключение приливного генератора через `onoff` без проверки этой версии.
- Если на счету команды не хватает ресурсов на `positiveUpkeep`, то `makesMetal` и добыча металла в этом тике **не** добавляются; `UseResources` при этом возвращает `false` и не списывает частично.
- Отрицательный upkeep (`metalUpkeep < 0` или `energyUse < 0`) обрабатывается как производство; в коде отдельно отмечено, что это legacy-способ условного производства, и рекомендуется `makesMetal`.

### Добыча металла (`extractsMetal`, `extractorRadius`)

`CExtractorBuilding` создаётся для зданий с `IsBuildingUnit() && IsExtractorUnit()` (`extractsMetal > 0 && extractRange > 0`) ([`UnitHandler.cpp#L67-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L67-L82), [`UnitDef.h#L69-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L69-L79), `VERIFIED_SOURCE`).

1. **Область добычи.** При активации перебираются клетки металл-карты в круге радиуса `extractionRange`; для каждой клетки вызывается `metalMap.RequestExtraction(x, z, depth)` и накапливается `metalExtract` ([`ExtractorBuilding.cpp#L85-L149`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L85-L149), `VERIFIED_SOURCE`).
2. **Перекрытие.** `RequestExtraction` хранит уже выбранную глубину: повторный запрос с той же/меньшей глубиной возвращает `0`, с большей — разницу ([`MetalMap.cpp#L98-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MetalMap.cpp#L98-L124), `VERIFIED_SOURCE`). Перекрывающиеся экстракторы **делят одну и ту же клетку**: суммарная выработка не удваивается; при смерти/деактивации соседа `ReCalculateMetalExtraction()` пересчитывает долю ([`ExtractorBuilding.cpp#L169-L187`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L169-L187)).
3. **Единицы.** `metalExtract` уже является величиной «в секунду»: в `SlowUpdate` он добавляется как `metalExtract * 0.5` ([`Unit.cpp#L1168-L1169`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1168-L1169), `VERIFIED_SOURCE`). `GetMetalAmount(x,z)` возвращает значение клетки металл-карты (`byte * metalScale`) ([`MetalMap.cpp#L76-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MetalMap.cpp#L76-L83)); `metalScale` берётся из `maxMetal` карты.
4. **Параметры карты.** Карта задаёт `extractorRadius` (по умолчанию `500`, минимум `0`) и `maxMetal` (по умолчанию `0.02`) в `mapinfo.lua` ([`MapInfo.cpp#L105-L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L105-L116), `VERIFIED_SOURCE`). В Lua это `Game.extractorRadius` ([`LuaConstGame.cpp#L109-L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L109-L110), `VERIFIED_SOURCE`). Подробнее о формате — [../maps/mapinfo.md](../maps/mapinfo.md).

Lua-управление добычей:

| API | Поведение | Статус |
|---|---|---|
| `Spring.GetUnitMetalExtraction(unitID)` | Возвращает `unit->metalExtract` (сырое значение в секунду); `nil`, если `extractsMetal == 0` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L4372-L4385`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4372-L4385) |
| `Spring.SetUnitMetalExtraction(unitID, depth [, range])` | Пересчитывает область добычи и глубину для `CExtractorBuilding`; работает только для экстрактора | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L3201-L3223`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3201-L3223) |
| `Spring.GetMetalAmount(x, z)` | Значение металл-карты в клетке (`x,z` в координатах `Game.metalMapSquareSize`) | `VERIFIED_SOURCE` [`LuaMetalMap.cpp#L49-L61`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L49-L61) |
| `Spring.SetMetalAmount(x, z, metal)` | Меняет клетку металл-карты (до `255 * maxMetal`) | `VERIFIED_SOURCE` [`LuaMetalMap.cpp#L63-L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L63-L80) |
| `Spring.GetMetalMapSize()`, `Spring.GetMetalExtraction(x,z)` | Размер карты в клетках и текущая глубина извлечения | `VERIFIED_SOURCE` [`LuaMetalMap.cpp#L35-L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L35-L47) |

### Ветер и приливы

`EnvResourceHandler` (`rts/Sim/Misc/Wind.h/.cpp`) хранит текущую скорость ветра и силу прилива; при загрузке игры вызываются `LoadTidal(mapInfo->map.tidalStrength)` и `LoadWind(mapInfo->atmosphere.minWind, mapInfo->atmosphere.maxWind)` ([`Game.cpp#L738-L739`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L738-L739), `VERIFIED_SOURCE`).

- **Ветер** задаётся в `mapinfo.lua` секцией `atmosphere`: `minWind` (по умолчанию `5`), `maxWind` (по умолчанию `25`) ([`MapInfo.cpp#L133-L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L133-L137), `VERIFIED_SOURCE`). `EnvResourceHandler::Update` меняет направление/силу плавно, генерируя новый вектор раз в `WIND_UPDATE_RATE = 15 * GAME_SPEED` кадров и интерполируя `smoothstep` ([`Wind.cpp#L95-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.cpp#L95-L124), [`Wind.h#L24-L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.h#L24-L55), `VERIFIED_SOURCE`).
- **Приливы** задаются одним числом `tidalStrength` в `mapinfo.lua` (по умолчанию `0`, не менее `0`) ([`MapInfo.cpp#L105-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L105-L115), `VERIFIED_SOURCE`).
- Выработка ветрогенератора: `min(currentWind, windGenerator) * 0.5` каждые 15 кадров, то есть `min(currentWind, windGenerator)` энергии в секунду при `activated` ([`Unit.cpp#L1172`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1172), `VERIFIED_SOURCE`).
- Выработка приливного генератора: `tidalGenerator * currentTidalStrength * 0.5` за `SlowUpdate`, то есть `tidalGenerator * tidalStrength` энергии в секунду ([`Unit.cpp#L1176`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1176), `VERIFIED_SOURCE`).

Lua API и `Game.*`:

| API | Описание | Статус |
|---|---|---|
| `Spring.SetTidal(strength?)` | Меняет текущую силу приливов; без аргумента оставляет текущую | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1170-L1174`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1170-L1174) |
| `Spring.SetWind(min?, max?)` | Перезагружает диапазон ветра (`LoadWind`) | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L1184-L1188`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1184-L1188) |
| `Spring.GetTidal()` | Текущая сила приливов | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L952-L960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L952-L960) |
| `Spring.GetWind()` | 7 значений: `windX, windY(0), windZ, strength, dirX, dirY(0), dirZ` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L963-L985`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L963-L985) |
| `Game.tidal` | Начальное `mapInfo->map.tidalStrength` (комментарий в коде: «NB: not constant»; при `Spring.SetTidal` значение в `Game.tidal` не пересчитывается) | `VERIFIED_SOURCE` [`LuaConstGame.cpp#L111`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L111) |
| `Game.extractorRadius` | Радиус добычи из `mapinfo.lua` | `VERIFIED_SOURCE` [`LuaConstGame.cpp#L109-L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L109-L110) |
| `Game.windMin`, `Game.windMax` | Текущие границы ветра | `VERIFIED_SOURCE` [`LuaConstGame.cpp#L78-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L78-L82) |

## Конверсия энергии в металл и `SetUnitResourcing`

### Конфигурационная конверсия (`energyUse`/`metalUpkeep` + `makesMetal`)

Отдельного поля «КПД конвертера» или `energyConvCapacity` в `UnitDef` этой версии **нет** (`UNSUPPORTED`: в парсере `UnitDef.cpp#L296-L326` такие теги отсутствуют). Штатный способ — задать положительный `energyUpkeep` (или `metalUpkeep`) и `makesMetal`:

```lua
-- units/converter.lua (иллюстративный UnitDef-файл, не запускался в движке)
return {
    converter = {
        -- ... обычные поля: objectName, script, footprintX/Z, yardMap ...
        builder = true, isFactory = false,
        activateWhenBuilt = true,     -- иначе upkeep/makesMetal не сработают
        energyUpkeep = 20,            -- -20 энергии/с
        makesMetal = 5,               -- +5 металла/с, если 20 энергии нашлись
        metalStorage = 500, energyStorage = 500,
    },
}
```

В `SlowUpdate` при `activated` движок сначала пытается списать `positiveUpkeep * 0.5`; только при успехе добавляет `makesResources * 0.5` ([`Unit.cpp#L1156-L1170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1156-L1170), `VERIFIED_SOURCE`). Курс конверсии не фиксирован движком — он определяется отношением `makesMetal / energyUpkeep`; при нехватке энергии конверсия в этом тике не происходит.

### Динамическое ресорсинг через Lua

`Spring.SetUnitResourcing(unitID, res, amount)` и табличная форма `{key=value}` меняют поля `resources*` юнита ([`LuaSyncedCtrl.cpp#L2229-L2267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2229-L2267), `VERIFIED_SOURCE`). Ключ — три символа `[u|c][u|m][m|e]`:

- `u`/`c` — безусловный (`unconditional`) или условный (`conditional`, только при `activated` и после успешной оплаты `condUse`);
- `u`/`m` — `use` (расход) или `make` (производство);
- `m`/`e` — metal или energy.

Значение задаётся **в секунду**: внутри `SetUnitResourceParam` оно умножается на `0.5`, чтобы применяться дважды в секунду ([`LuaSyncedCtrl.cpp#L2144-L2195`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2144-L2195), `VERIFIED_SOURCE`).

| Ключ | Что делает |
|---|---|
| `uum`, `uue` | Безусловный расход metal/energy |
| `umm`, `ume` | Безусловное производство metal/energy |
| `cum`, `cue` | Условный расход metal/energy (только при `activated`; если не оплачен — условное производство не идёт) |
| `cmm`, `cme` | Условное производство metal/energy |

```lua
-- Иллюстративный пример (не запускался в движке).
-- Солнечная электростанция: 10 энергии/с, только когда активирована и есть 1 металл/с на обслуживание.
Spring.SetUnitResourcing(unitID, {
    cum = 1.0,   -- conditional use metal, 1/с
    cme = 10.0,  -- conditional make energy, 10/с
})
```

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `metalMake` | number | `0` | Безусловный доход металла в секунду | `metalmake = 2` |
| `energyMake` | number | `0` | Безусловный доход энергии в секунду | `energymake = 12` |
| `metalUpkeep` / `metalUse` | number | `0` | Расход металла в секунду при `activated` | `metalupkeep = 1` |
| `energyUpkeep` / `energyUse` | number | `0` | Расход энергии в секунду при `activated` | `energyuse = 3` |
| `makesMetal` | number | `0` | Условное производство металла при `activated` и оплаченном upkeep | `makesmetal = 5` |
| `extractsMetal` | number | `0` | Глубина добычи из металл-карты | `extractsmetal = 0.001` |
| `metalStorage`, `energyStorage` | number | `0` | Прибавка к складу команды после завершения постройки | `energystorage = 100` |
| `windGenerator` | number | `0` | Потолок ветровой выработки (энергия/с) | `windgenerator = 10` |
| `tidalGenerator` | number | `0` | Множитель приливной выработки | `tidalgenerator = 1` |
| `activateWhenBuilt` | bool | `false` | Активировать юнит после завершения постройки | `activatewhenbuilt = true` |
| `onoffable` | bool | `false` | Разрешить команду `CMD.ONOFF` | `onoffable = true` |
| `SetUnitResourcing` ключ | string | — | Трёхбуквенный ключ `[u\|c][u\|m][m\|e]` | `"cme"` = условный доход энергии |
| `SetUnitResourcing` amount | number | — | Значение в секунду (внутри умножается на 0.5) | `{ cum = 1.0, cme = 10.0 }` |

## Проверка в игре

1. Соберите тестовую игру с `mex.lua`/`solar.lua` из [economy/index.md](index.md) или запустите проект [12-resource-extractor](../projects/12-resource-extractor.md).
2. Выполните `/cheat` и создайте здания: `/give solar`, `/give mex`. Для экстрактора выберите клетку металл-карты; в проекте 12 это делает гаджет `economy_demo.lua`.
3. Добавьте в synced-гаджет вывод:
   ```lua
   local m, mStorage, mPull, mIncome, mExpense = Spring.GetTeamResources(teamID, "metal")
   local e, eStorage, ePull, eIncome, eExpense = Spring.GetTeamResources(teamID, "energy")
   Spring.Echo("energy", e, "income", eIncome, "metal", m, "income", mIncome)
   ```
4. В `infolog.txt` убедитесь, что после завершения постройки `solar` растут `energy` и `income` энергии, а `mex` на металле возвращает `Spring.GetUnitMetalExtraction(unitID) > 0`.
5. Для проверки активации используйте `Spring.GetUnitIsActive(unitID)` и команду `CMD.ONOFF`; для конвертера — `energyUpkeep`/`makesMetal` и контроль роста металла при достаточной энергии.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `energyMake`/`metalMake` не работают у выключенного юнита, хотя ожидалось обратное | Эти поля безусловны; выключаемыми являются только `upkeep`/`makesMetal`/добыча/ветер (и прилив — с оговоркой) | Используйте `makesMetal` + `energyUpkeep` или `SetUnitResourcing` с `c*`-ключами |
| Экстрактор не добывает металл | Не активирован, не на металл-карте или нет энергии на `energyUse` | Проверьте `GetUnitIsActive`, `GetUnitMetalExtraction`, `Game.extractorRadius` и `GetMetalAmount` |
| Два экстрактора дают меньше денег, чем сумма по отдельности | Перекрытие областей добычи делит клетки металл-карты | Увеличьте расстояние или учитывайте суммарную добычу клетки через `Spring.GetMetalExtraction(x,z)` |
| Поле `UnitDefs[id].energyUse` равно `nil` | В Lua экспортируется как `energyUpkeep` | Читайте `UnitDefs[id].energyUpkeep` |
| `Game.tidal` не меняется после `Spring.SetTidal` | `Game.tidal` — начальное значение из `mapinfo.lua` | Для актуального значения используйте `Spring.GetTidal()` |
| Ветер/прилив дают 0 | Карта не задаёт ненулевые значения, либо юнит не активирован (ветер) | Проверьте `mapinfo.lua`/`Spring.GetWind`/`Spring.GetTidal` и `activateWhenBuilt` |
| Вызов `SetTidal`/`SetWind`/`SetUnitResourcing` из LuaUI не срабатывает | Это synced-функции (`rules.synced`/`gaia.synced`) | Вызывайте из `LuaRules`/`LuaGaia` |
| Сильные скачки ветра | `Spring.SetWind` на каждом кадре перезагружает диапазон | Вызывайте редко, по событиям |
| Хочется изменить `extractRange` через `UnitDefs` в runtime | `UnitDefs` защищены от записи без `/editdefs`; на существующем юните используйте `Spring.SetUnitMetalExtraction` | [`LuaUnitDefs.cpp#L190-L205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L190-L205), `VERIFIED_SOURCE` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Формула дохода за один `SlowUpdate`.** `CUnit::SlowUpdate` выполняется раз в `UNIT_SLOWUPDATE_RATE = 15` кадров; `GAME_SPEED = 30` ([`GlobalConstants.h#L52-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L60)). Поэтому всё, что задано «в секунду», умножается на `0.5` ([`Unit.cpp#L1147-L1177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1147-L1177), `VERIFIED_SOURCE`):

    ```text
    каждый SlowUpdate (15 кадров, кроме beingBuilt):
      AddResources(resourcesUncondMake)          -- из Spring.SetUnitResourcing
      UseResources(resourcesUncondUse)
      if activated and UseResources(resourcesCondUse):
          AddResources(resourcesCondMake)

      AddResources(unitDef.resourceMake * 0.5)   -- metalMake, energyMake

      if activated:
          AddResources(negativeUpkeep * 0.5)     -- отрицательный upkeep считается доходом
          if UseResources(positiveUpkeep * 0.5):
              AddResources(unitDef.makesResources * 0.5)   -- makesMetal
              if extractsMetal > 0:
                  AddResources({metalExtract * 0.5, 0})
          AddResources(min(currentWind, windGenerator) * 0.5 по энергии)

      AddResources(tidalGenerator * currentTidalStrength * 0.5)  -- вне if (activated)
    ```

    **Экстрактор.** При создании `extractionRange = unitDef->extractRange`, `extractionDepth = unitDef->extractsMetal` ([`ExtractorBuilding.cpp#L41-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L41-L50), `VERIFIED_SOURCE`). При `Activate()` перебираются клетки металл-карты в круге радиуса `extractionRange`; для каждой вызывается `metalMap.RequestExtraction(x, z, depth)` и `metalExtract += extractionDepth * GetMetalAmount(x, z)` ([`ExtractorBuilding.cpp#L85-L149`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L85-L149), `VERIFIED_SOURCE`). `RequestExtraction` возвращает разницу `available = toDepth - current` ([`MetalMap.cpp#L98-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MetalMap.cpp#L98-L124), `VERIFIED_SOURCE`).

    **Ветер.** `EnvResourceHandler::Update` генерирует новый вектор раз в `WIND_UPDATE_RATE = 15 * GAME_SPEED` кадров и интерполирует `smoothstep` ([`Wind.cpp#L95-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.cpp#L95-L124), [`Wind.h#L24-L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.h#L24-L55), `VERIFIED_SOURCE`). Ветрогенераторы пересчитываются при `StepWind`/`LoadWind`; вызов `Spring.SetWind` каждый кадр ломает плавное изменение.

    **Lua-детали:** `Spring.SetUnitMetalExtraction` работает только для `CExtractorBuilding` ([`LuaSyncedCtrl.cpp#L3201-L3223`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3201-L3223), `VERIFIED_SOURCE`), `Spring.GetUnitResources(unitID)` возвращает сглаженные значения `metalMake, metalUse, energyMake, energyUse`, а `Spring.GetUnitStorage(unitID)` — `metalStorage, energyStorage` юнита ([`LuaSyncedRead.cpp#L4285-L4320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4285-L4320), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - UnitDef и парсер: [`UnitDef.cpp#L296-L326`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L296-L326), [`UnitDef.cpp#L591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L591), [`UnitDef.h#L69-L79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L69-L79).
    - Lua-экспорт полей: [`LuaUnitDefs.cpp#L692-L704`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L692-L704).
    - Цикл `SlowUpdate`: [`Unit.cpp#L1147-L1177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1147-L1177), [`GlobalConstants.h#L52-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L60).
    - Экстракторы: [`ExtractorBuilding.cpp#L41-L187`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L41-L187), [`MetalMap.cpp#L76-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MetalMap.cpp#L76-L124), [`LuaMetalMap.cpp#L35-L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMetalMap.cpp#L35-L80).
    - Ветер/приливы: [`Wind.cpp#L95-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.cpp#L95-L124), [`Wind.h#L24-L55`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.h#L24-L55), [`LuaSyncedCtrl.cpp#L1170-L1188`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1170-L1188), [`LuaSyncedRead.cpp#L952-L985`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L952-L985).
    - `SetUnitResourcing`: [`LuaSyncedCtrl.cpp#L2144-L2267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2144-L2267).
    - `VERIFIED_SOURCE`: формулы, поля, возвраты и ограничения подтверждены по pinned-исходникам; `PARTIAL`: примеры UnitDef и Lua не запускались в движке.

## Связанные материалы

- [index.md](index.md) — учебный пример добытчика и генератора, проверка через `Spring.GetTeamResources`.
- [storage-and-income.md](storage-and-income.md) — склады, переполнение, шаринг, статистика и полное описание `GetTeamResources`.
- [construction-costs.md](construction-costs.md) — стоимость/время постройки и `AddBuildPower`.
- [custom-resources.md](custom-resources.md) — топливо, мощности и дополнительные ресурсы в Lua.
- [../maps/mapinfo.md](../maps/mapinfo.md) — `tidalStrength`, `maxMetal`, `extractorRadius`, `atmosphere.minWind/maxWind`.
- [../units/unit-types-resource-extractors.md](../units/unit-types-resource-extractors.md) — обзор юнитов-экстракторов.
- [../projects/12-resource-extractor.md](../projects/12-resource-extractor.md) — готовый учебный проект.

## Следующий шаг

[Склады, лимиты, переполнение и шаринг →](storage-and-income.md)
