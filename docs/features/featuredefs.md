# `FeatureDef`: входные ключи и Lua-прокси

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`FeatureDef.h`, `FeatureDefHandler.cpp`, `LuaFeatureDefs.cpp`, `cont/base/springcontent/gamedata/featuredefs.lua`, `featuredefs_post.lua`). Сгенерированный справочник 43 Lua-полей — [`../definitions/featuredefs/reference.md`](../definitions/featuredefs/reference.md); машинный индекс — `inventory/featuredefs.json`.

Страница перечисляет входные ключи `FeatureDef`, их значения по умолчанию и отличия от Lua-полей `FeatureDefs[id]`. Практический пример создания камня — в [Features: как создать объект окружения](index.md), обломки — в [wrecks.md](wrecks.md).

## Загрузка

`gamedata/defs.lua` → `LoadDefs('featureDefs')` → `gamedata/featuredefs.lua`:

1. `featuredefs_pre.lua` (если есть);
2. `features/*.tdf` — TDF-секции `[featureName] { ... }`;
3. `features/*.lua` — возвращают `{ [featureName] = { ... } }` и перекрывают TDF;
4. `featuredefs_post.lua` — обрабатывает `UnitDef.featuredefs` (вложенные определения получают имена `<unitName>_<fdName>`), подменяет `featureDead` на полное имя `<unitName>_<featureDead>` при наличии и конвертирует `UnitDef.corpse` в `<unitName>_<corpse>` при наличии такого `FeatureDef`;
5. `CFeatureDefHandler::Init(LuaParser*)` создаёт `FeatureDef` для каждого ключа (имя lower-case, ID с 1, ID 0 — dummy) и вторым проходом заполняет `deathFeatureDefID` по имени `featureDead` (если не найдено — `-1`);
6. `LoadFeatureDefsFromMap` создаёт дефолтные `treetype*`/`geovent` для типов фич карты, отсутствующих в `FeatureDefs` (см. [map-features.md](map-features.md)).

Если игра переопределяет `gamedata/featuredefs.lua` (как `examples/templates/rts-starter`), она перечисляет определения в этой таблице, и `features/*.lua` автоматически не сканируются.

## Входные ключи

| Входной ключ | C++ поле | Lua-поле | По умолчанию | Примечание |
|---|---|---|---|---|
| (имя секции) | `name` | `name` | — | Lower-case имя |
| `description` | `description` | `tooltip` | `""` | Описание |
| `blocking` | `collidable` | `blocking` | `true` | Участие в блокировке/коллизиях; полярность совпадает |
| `noselect` | `selectable = !noselect` | `noSelect` (**см. ниже**) | `false` | Запрет выделения |
| `flammable` | `burnable` | `burnable` | `false` | Может гореть (`StartFire` проверяет `burnable`) |
| `indestructible` | `destructable = !indestructible` | `destructable` | `false` | Можно ли уничтожить уроном |
| `reclaimable` | `reclaimable` | `reclaimable` | `= destructable` | Реклейм |
| `autoreclaimable` | `autoreclaim` | `autoreclaim` | `= reclaimable` | Авто-реклейм |
| `resurrectable` | `resurrectable` | `resurrectable` | `-1` | `-1` — только первый обломок (`wreckLevels=0`), `0` — никогда, `>0` — всегда; см. [wrecks.md](wrecks.md) |
| `geoThermal` | `geoThermal` | `geoThermal` | `false` | Геотермальный источник; `collisionVolume.SetIgnoreHits(true)` |
| `floating` | `floating` | `floating` | `false` | В `CFeature::UpdateVelocity` в воде умножает гравитацию на `(1 - floating)` |
| `metal`, `energy` | `cost.metal`, `cost.energy` | `metal`, `energy` | `0` | Ресурсы фичи |
| `health` (legacy `damage`) | `health` | `maxHealth` | `0`, clamp ≥ `0.1` | Здоровье; при смерти и `destructable` создаётся `deathFeature` и фича удаляется |
| `reclaimTime` | `reclaimTime` | `reclaimTime` | `max(1, (metal+energy)*6)` | Время полного реклейма при build power 1 |
| `smokeTime` | `smokeTime` | `smokeTime` | `300` | Время дыма в кадрах; при создании обломка умножается на `FeatureLoadParams::smokeTime` (множитель) |
| `object` | `modelName` | getter'ы `model`, `modelname`, `modelpath`, `modeltype`, `height`, `radius` | `""` | Имя файла в `objects3d/`; при непустом значении `drawType = DRAWTYPE_MODEL (0)` |
| `drawType` | `drawType` | `drawType` (+ getter `drawTypeString`) | `DRAWTYPE_NONE (-1)` | `-1` none, `0` model, `>=1` tree (процедурный рендер, модель не грузится) |
| `upright` | `upright` | `upright` | `false` | Вертикальная ориентация |
| `footprintX`, `footprintZ` | `xsize`, `zsize` | `xsize`, `zsize` | `1` | `xsize = max(2, footprintX*2)`, `zsize = max(2, footprintZ*2)` |
| `mass` | `mass` | `mass` | `metal*0.4 + health*0.1` | Clamp `MINIMUM_MASS..MAXIMUM_MASS` |
| `crushResistance` | `crushResistance` | — (нет в Lua-прокси) | `= mass` | Сопротивление раздавливанию |
| `featureDead` | `deathFeatureDefID` (2-й проход по имени) | `deathFeatureID` | `-1` | Имя следующего `FeatureDef` в цепочке; в Lua — числовой ID (`-1`, если не найден) |
| `customParams` | `customParams` | getter `customParams` | `{}` | Строковые пары ключ-значение |
| `collisionVolume*`, `selectionVolume*` | `collisionVolume`, `selectionVolume` | getter'ы `collisionVolume`, `selectionVolume` | default | Ключи `SolidObjectDef`: `collisionVolumeType`, `collisionVolumeTest`, `collisionVolumeScale*`, `collisionVolumeOffset*`, `collisionVolumeBoundingBox*` и аналогичные `selectionVolume*` |
| `decal*` | `decalDef` | — | default | Поля грунтовой декали (`useGroundDecal`, ...), парсятся `DecalParams::Parse` |

## Важно: `noSelect` в Lua-прокси

`LuaFeatureDefs.cpp` регистрирует `ADD_BOOL("noSelect", fd.selectable)` — **напрямую на `fd.selectable` без инверсии**. В `CFeatureDefHandler` `fd.selectable = !noselect`, а `CFeature::Initialize` делает `noSelect = !def->selectable`.

Следствие в `2026.11.11`: `FeatureDefs[id].noSelect` возвращает `fd.selectable` (то есть `true`, если фичу **можно** выделять), а не «noSelect»-флаг; при `noselect = true` в файле `.noSelect == false`. Для проверки запрета выделения используйте `not FeatureDefs[id].noSelect` либо для экземпляра — `Spring.GetFeatureNoSelect(featureID)` (этот возвращает реальный `CFeature::noSelect`).

## Прочие отличия входных и Lua-имён

- `description` → `tooltip`; `health`/`damage` → `maxHealth`; `metal`/`energy` → `metal`/`energy` (`cost.*`); `indestructible` → `destructable` (инверсия при парсинге); `flammable` → `burnable`; `autoreclaimable` → `autoreclaim`; `featureDead` → `deathFeatureID`.
- В Lua нет `object`, `crushResistance`, `decal*`; для модели используйте `modelname`/`model`/`modelpath`/`modeltype`.
- **Устаревшие ключи Lua (10):** `minx`, `miny`, `minz`, `midx`, `midy`, `midz`, `maxx`, `maxy`, `maxz`, `deathFeature` — при чтении возвращают `nil`/0 и пишут предупреждение; используйте `xsize`/`zsize`, `radius`/`height`, `deathFeatureID`.

## Изменение в рантайме

Запись в `FeatureDefs[id].<field>` разрешена только при `gs->editDefsEnabled` (synced-команда `EditDefs`); getter'ы (`model`, `collisionVolume`, `customParams`, `drawTypeString`, ...) только для чтения; запись при выключенном режиме вызывает Lua-ошибку (`LuaFeatureDefs.cpp`).

## Пример

```lua
-- features/rock.lua (иллюстративно; не запускалось)
return {
    rock_big = {
        description  = "Big rock",
        object       = "rock_big.s3o",
        blocking     = true,
        flammable    = false,
        indestructible = false,
        reclaimable  = true,
        autoreclaimable = true,
        metal        = 15,
        energy       = 0,
        health       = 250,
        reclaimTime  = 20,
        footprintX   = 2,
        footprintZ   = 2,
        mass         = 200,
        upright      = true,
        customParams = { kind = "rock" },
    },
}
```

Готовый пример с моделью `starter_rock.s3o` из `rts-starter` — в [Features: как создать объект окружения](index.md). Помните, что `health` и `damage` — синонимы входного ключа (в Lua виден только `maxHealth`), а не два разных параметра.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `FeatureDefs[id].noSelect` ведёт себя наоборот | Инверсия в `LuaFeatureDefs` (`fd.selectable`) | Использовать `not FeatureDefs[id].noSelect` или `Spring.GetFeatureNoSelect(fid)` |
| `health = 0` не отображается как ноль | Clamp до `0.1` | Учитывать минимум `0.1` |
| `featureDead` не работает | `deathFeatureDefID` не нашёл имя (остался `-1`) или `destructable = false` | Проверить точное имя `FeatureDef`, `indestructible`/`destructable` |
| `reclaimTime` странный | Не задан — берётся `max(1, (metal+energy)*6)` | Задать явно, если нужна другая скорость |
| В Lua нет `object`/`crushResistance` | Этих полей нет в прокси | Использовать `modelname`/`model*`; `crushResistance` доступен только в C++ |
| Предупреждения о `minx`/`deathFeature` | Устаревшие Lua-ключи | Использовать `xsize`/`zsize`, `radius`/`height`, `deathFeatureID` |
| Запись `FeatureDefs[id].maxHealth = ...` падает с ошибкой | `editDefs` выключен или поле getter/readonly | Включить `EditDefs` в synced-контексте; getter'ы не изменяются |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `FeatureDefHandler*.cpp`: `CFeatureDefHandler::CreateFeatureDef` (`#L88-L160`) читает ключи `description`, `blocking`, `noselect`, `flammable`, `indestructible`, `reclaimable`, `autoreclaimable`, `resurrectable`, `geoThermal`, `floating`, `metal`, `energy`, `health` (fallback `damage`), `reclaimTime`, `smokeTime`, `object`, `drawType`, `upright`, `footprintX/Z`, `mass`, `crushResistance`, `collisionVolume*`/`selectionVolume*`, `decal*`, `customParams`.
    - `fd.health = std::max(0.1f, ...)`, `fd.reclaimTime = std::max(1.0f, ...)`, `fd.smokeTime = GetInt("smokeTime", 300)`, `fd.modelName = GetString("object", "")`, `fd.drawType = GetInt("drawType", DRAWTYPE_NONE)`, при непустом `modelName` — `DRAWTYPE_MODEL`; `fd.xsize = std::max(1 * SPRING_FOOTPRINT_SCALE, footprintX * SPRING_FOOTPRINT_SCALE)` (то же для `zsize`); `fd.mass = clamp(GetFloat("mass", metal*0.4 + health*0.1), MINIMUM_MASS, MAXIMUM_MASS)`; `fd.crushResistance = GetFloat("crushResistance", fd.mass)`.
    - `FeatureDefHandler.cpp` второй проход по `featureDead`: `deathFeatureDefID` ищется по имени среди уже созданных `FeatureDefs`; `featuredefs_post.lua` обрабатывает `UnitDef.featuredefs` и `UnitDef.corpse`.
    - `LuaFeatureDefs.cpp#L326-L390`: `PushEntries`, `GET`-функции (`model`, `collisionVolume`, `selectionVolume`, `modelname`, `modeltype`, `modelpath`, `height`, `radius`, `customParams`, `drawTypeString`), скалярные поля (`deathFeatureID`, `reclaimTime`, `drawType`, `reclaimable`, `autoreclaim`, `geoThermal`, `resurrectable`, ...), `ADD_BOOL("noSelect", fd.selectable)` (`#L372`); запись при выключенном `editDefs` — `luaL_error` (`#L196`).
    - `AddFeatureDef` вызывает `collisionVolume.SetIgnoreHits(true)` для `geoThermal`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Features/FeatureDefHandler.cpp#L88-L160`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L88)
    - [`rts/Lua/LuaFeatureDefs.cpp#L326-L390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L326)
    - [`cont/base/springcontent/gamedata/featuredefs.lua#L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/featuredefs.lua#L18)
    - [`cont/base/springcontent/gamedata/featuredefs_post.lua#L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/featuredefs_post.lua#L27)
    - Статус: `VERIFIED_SOURCE`; `inventory/featuredefs.json`.

## Связанные материалы

- [Features: как создать объект окружения](index.md) · [Жизненный цикл фичи](feature-lifecycle.md) · [Обломки](wrecks.md)
- [Фичи на карте](map-features.md) · [Реклейм и ресёррект](reclaim-resurrect.md) · [Примеры фич](examples.md)
- [Определения FeatureDef](../definitions/featuredefs/index.md) · [Сгенерированный справочник](../definitions/featuredefs/reference.md)

## Следующий шаг

Разберитесь с деревьями, геовентами и дефолтными фичами карты — переходите к [Фичам на карте](map-features.md).
