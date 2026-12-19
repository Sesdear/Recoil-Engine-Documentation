# FeatureDefs — определения фич

**Статус:** `VERIFIED_SOURCE` (`cont/base/springcontent/gamedata/featuredefs.lua`, `featuredefs_post.lua`, `rts/Sim/Features/FeatureDefHandler.cpp`, `FeatureDef.cpp/.h`, `rts/Lua/LuaFeatureDefs.cpp`). Полный справочник Lua-полей — [`reference.md`](reference.md) (`43` поля, `23` изменяемых, `10` getter'ов, `10` устаревших ключей); машинный индекс — `inventory/featuredefs.json`.

## Загрузка

`gamedata/defs.lua` → `LoadDefs('featureDefs')` → `gamedata/featuredefs.lua`:

1. `gamedata/featuredefs_pre.lua` (если есть).
2. `features/*.tdf` — TDF-секции `[featureName] { ... }`.
3. `features/*.lua` — возвращают `{ [featureName] = { ... } }`; **перекрывают** TDF.
4. `gamedata/featuredefs_post.lua`:
   - для каждого `UnitDef.featuredefs` (таблица `{ [fdName] = fdTable }`) создаёт определения с полным именем `<unitName>_<fdName>`;
   - если `fd.featuredead` — строка и соответствующее полное имя `<unitName>_<lower(featuredead)>` существует в `FeatureDefs`, подменяет `fd.featuredead` на это имя;
   - если `ud.corpse` — строка и `FeatureDefs[<unitName>_<lower(corpse)>]` существует, подменяет `ud.corpse` на полное имя.
5. `CFeatureDefHandler::Init(LuaParser*)`: ключи корневой таблицы `FeatureDefs` → `CreateFeatureDef` (имя lower-case, ID с 1; **ID 0 — dummy**); второй проход читает `featureDead` и выставляет `deathFeatureDefID` по найденному имени (если не найден — остаётся `-1`).
6. `CFeatureDefHandler::LoadFeatureDefsFromMap()`: для типов фич карты, отсутствующих в `FeatureDefs`, создаёт дефолтные определения:
   - имя содержит `treetype` → `CreateDefaultTreeFeatureDef`: `collidable=true`, `burnable=true`, `destructable=true`, `reclaimable=true`, `drawType = DRAWTYPE_TREE + номер`, `cost={0,250}`, `reclaimTime=1500`, `health=5`, `xsize=zsize=2`, `mass=20`, сфера;
   - имя содержит `geovent` → `CreateDefaultGeoFeatureDef`: `collidable=false`, `burnable=false`, `destructable=false`, `reclaimable=false`, `geoThermal=true`, `drawType=DRAWTYPE_NONE`, `reclaimTime=0`, `health=0`, `xsize=zsize=0`;
   - если `geovent` отсутствует, создаётся в конце как default; неизвестные типы без FeatureDef → ошибка `unknown map default feature-type ...`.

`AddFeatureDef` дополнительно:
- `fd.collisionVolume.SetDefaultToPieceTree(fd.collisionVolume.DefaultToPieceTree() && !isDefaultFeature)` — для дефолтных фич;
- `fd.collisionVolume.SetIgnoreHits(fd.geoThermal)` — геотермальные фичи игнорируют попадания.

## Входные ключи `CreateFeatureDef` (`FeatureDefHandler.cpp#L88-L160`)

| Входной ключ | Поле C++ / Lua-поле | По умолчанию | Смысл |
|---|---|---|---|
| (имя секции) | `name` / `name` | — | Имя в нижнем регистре |
| `description` | `description` / `tooltip` | `""` | Описание/тултип |
| `blocking` | `collidable` / `blocking` | `true` | Движок проверяет `collidable`; в Lua поле называется `blocking` |
| `noselect` | `selectable = !noselect` / `noSelect` (**см. предупреждение ниже**) | `false` | Запрет выделения (`noselect=true` → `selectable=false`) |
| `flammable` | `burnable` / `burnable` | `false` | Может гореть |
| `indestructible` | `destructable = !indestructible` / `destructable` | `false` | Можно ли уничтожить уроном |
| `reclaimable` | `reclaimable` / `reclaimable` | = `destructable` | Можно ли реклеймить |
| `autoreclaimable` | `autoreclaim` / `autoreclaim` | = `reclaimable` | Авто-реклейм (AI/движок) |
| `resurrectable` | `resurrectable` / `resurrectable` | `-1` | `-1` — только первый обломок (`wreckLevels=0`), `0` — никогда, `>0` — всегда (см. [features/wrecks.md](../../features/wrecks.md)) |
| `geoThermal` | `geoThermal` / `geoThermal` | `false` | Геотермальный источник (дым, `IgnoreHits`, скрытие дыма юнитом с `needGeo`) |
| `floating` | `floating` / `floating` | `false` | В `CFeature::UpdateVelocity` в воде множит гравитационное ускорение на `(1 - floating)` (0 — не тонет); поле экспортируется в Lua |
| `metal`, `energy` | `cost.metal`, `cost.energy` / `metal`, `energy` | `0` | Ресурсы фичи для реклейма |
| `health` (legacy `damage`) | `health` / `maxHealth` | `0` (clamp min `0.1`) | Здоровье; при смерти и `destructable=true` создаётся `deathFeature` и фича удаляется |
| `reclaimTime` | `reclaimTime` / `reclaimTime` | `max(1, (metal + energy) * 6)` | Время полного реклейма при build power 1; на него делятся шаги реклейма/ремонта |
| `smokeTime` | `smokeTime` / `smokeTime` | `300` | Время дыма (кадры); при создании обломка умножается на `FeatureLoadParams::smokeTime` |
| `object` | `modelName` / getter'ы `model`, `modelname`, `modelpath`, `modeltype`, `height`, `radius` | `""` | Файл модели (ищется в `objects3d/`); если непуст — `drawType` принудительно `DRAWTYPE_MODEL` (0) |
| `drawType` | `drawType` / `drawType` (`drawTypeString` getter) | `DRAWTYPE_NONE` (`-1`) | `-1` — none, `0` — model, `>=1` (`DRAWTYPE_TREE+n`) — процедурное дерево (модель не грузится) |
| `upright` | `upright` / `upright` | `false` | Вертикальная ориентация |
| `footprintX`, `footprintZ` | `xsize`, `zsize` / `xsize`, `zsize` | `1` (× `SPRING_FOOTPRINT_SCALE=2`) | `xsize = max(2, footprintX * 2)`, `zsize = max(2, footprintZ * 2)` (вход в полуклетках, результат в клетках) |
| `mass` | `mass` / `mass` | `metal * 0.4 + health * 0.1` (clamp `MINIMUM_MASS..MAXIMUM_MASS`) | Масса |
| `crushResistance` | `crushResistance` / — (не экспортируется в Lua-прокси) | = `mass` | Сопротивление раздавливанию |
| `featureDead` | `deathFeatureDefID` / `deathFeatureID` | `-1` | Имя следующего `FeatureDef` в цепочке уничтожения (имя ищется `GetFeatureDef(featureDead)`); в Lua — числовой ID `deathFeatureID` |
| `customParams` | `customParams` / getter `customParams` | `{}` | Строковые пары для гаджетов |
| `collisionVolume*`, `selectionVolume*` | `collisionVolume`, `selectionVolume` / getter'ы `collisionVolume`, `selectionVolume` | default | Ключи парсинга `SolidObjectDef`: `collisionVolumeType`, `collisionVolumeTest`, `collisionVolumeScale*`, `collisionVolumeOffset*`, `collisionVolumeBoundingBox*`, аналогично `selectionVolume*` |
| `decal*` (DecalParams) | `decalDef` / — | default | Поля грунтовых декалей (`useGroundDecal`, ...), парсятся `DecalDef::Parse` |

### Предупреждение о `noSelect` в Lua-прокси

В `LuaFeatureDefs.cpp` строка `ADD_BOOL("noSelect", fd.selectable)` привязывает Lua-ключ `noSelect` **напрямую** к `fd.selectable`, без инверсии (`LuaFeatureDefs.cpp#L372`). При этом в `CFeatureDefHandler` `fd.selectable = !noselect`, а `CFeature::Initialize` выставляет `noSelect = !def->selectable` (`Feature.cpp#L190`). Следствие в `2026.11.11`: чтение `FeatureDefs[id].noSelect` возвращает `selectable` («можно ли выбирать»), а не «запрещено ли выбирать», как ожидается по имени; при `noselect=true` в файле `.noSelect` будет `false`. Считайте это особенностью/дефектом API; для проверки запрета выделения используйте `not FeatureDefs[id].noSelect` или `Spring.GetFeatureNoSelect(featureID)` (для экземпляра). (`VERIFIED_SOURCE`.)

### Прочие несоответствия входных и Lua-имён

| Вход | Lua `FeatureDefs[id]` | Примечание |
|---|---|---|
| `description` | `tooltip` | |
| `health` / `damage` | `maxHealth` | C++ поле `health` |
| `metal`/`energy` | `metal`/`energy` | C++ `cost.metal/energy` |
| `blocking` | `blocking` | C++ `collidable` (та же полярность) |
| `indestructible` | `destructable` | Инверсия при загрузке |
| `flammable` | `burnable` | |
| `autoreclaimable` | `autoreclaim` | |
| `noselect` | `noSelect` | **см. предупреждение выше** |
| `object` | getter `model`/`modelname`/... | В файле `object`, в Lua нет поля `object` |
| `featureDead` | `deathFeatureID` | В файле имя, в Lua числовой ID; `deathFeature` — deprecated-key |
| `footprintX/Z` | `xsize/zsize` | Уже ×2 |

**Устаревшие Lua-ключи (10):** `minx`, `miny`, `minz`, `midx`, `midy`, `midz`, `maxx`, `maxy`, `maxz`, `deathFeature` — при чтении возвращают `nil`/0 и предупреждение; используйте `xsize`/`zsize`, `radius`/`height`, `deathFeatureID`.

## Пример

```lua
-- features/ruin.lua (иллюстративно; не запускалось)
return {
    ruin_rock = {
        description  = "Ruin rock",
        object       = "ruin_rock.s3o",
        blocking     = true,
        flammable    = false,
        indestructible = false,
        reclaimable  = true,
        autoreclaimable = true,
        resurrectable = 0,
        metal        = 12,
        energy       = 0,
        health       = 180,
        reclaimTime  = 15,
        footprintX   = 2,
        footprintZ   = 2,
        mass         = 120,
        upright      = true,
        customParams = { kind = "rock" },
    },
}
```

## Ссылки

- [Сгенерированный справочник полей `FeatureDefs`](reference.md) · [Примеры фич](../../features/examples.md)
- [`cont/base/springcontent/gamedata/featuredefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/featuredefs.lua#L18)
- [`cont/base/springcontent/gamedata/featuredefs_post.lua#L27-L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/featuredefs_post.lua#L27)
- [`rts/Sim/Features/FeatureDefHandler.cpp#L19-L160`, `#L227-L259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L19)
- [`rts/Lua/LuaFeatureDefs.cpp#L326-L390`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFeatureDefs.cpp#L326)
- [Features](../../features/index.md) · [Обломки](../../features/wrecks.md) · [FeatureDefs guide в разделе Features](../../features/featuredefs.md)
