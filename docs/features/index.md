# Features: как создать объект окружения

Добавьте один объект карты, например дерево, и проверьте две вещи отдельно: виден ли он и мешает ли юниту пройти. Видимая модель сама по себе не задаёт правила движения.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`FeatureDef.h/.cpp`, `Feature.h/.cpp`, `FeatureDefHandler.cpp`, `FeatureHandler.cpp`, `LuaFeatureDefs.cpp`). Пример ниже согласован с `starter_rock` из шаблона `examples/templates/rts-starter`.

На этой странице вы узнаете, что такое **фича** (Feature), как описать её в `FeatureDef`, создать в мире через карту или `Spring.CreateFeature` и проверить в игре. В конце — таблица параметров, типичные ошибки и карта раздела.

## Что это такое

**Фича** — статический объект мира: дерево, камень, геотермальный источник, обломок юнита или декорация. В Recoil она делится на два понятия:

| Понятие | Что описывает | Где задаётся |
|---|---|---|
| **`FeatureDef`** | Тип фичи: здоровье, масса, модель, `reclaimTime`, `resurrectable`, цепочка `featureDead`, `destructable`, `reclaimable`, `burnable`, `floating`, `geoThermal`, `drawType`, габариты, `customParams` | `features/<name>.lua` (или `features/*.tdf`, либо `gamedata/featuredefs.lua`) |
| **`CFeature`** | Конкретный экземпляр на карте: позиция, здоровье, `reclaimLeft`, `resurrectProgress`, `team`, `heading`, `localModel`, `moveCtrl` | Создаётся движком: из карты, как обломок или через Lua `Spring.CreateFeature` |

Движок хранит фичи в пуле `featureMemPool` с ID из `CFeatureHandler::idPool` (`MAX_FEATURES = 32000`).

## Зачем это нужно

Без фич карта пустая, а экономика и смерти юнитов теряют часть смысла. Типичные задачи в RTS-игре:

- **Ресурсный объект.** `starter_rock` из `rts-starter` (`metal = 25`, `reclaimable = true`) — строитель может реклеймить камень и получить металл.
- **Препятствие.** `blocking = true` и габариты `footprintX`/`footprintZ` не дают юнитам проходить сквозь камень; снаряды могут разбиваться о него.
- **Деревья и декор.** `drawType >= 1` рисует процедурное дерево без модели, а `flammable = true` позволяет поджечь фичу.
- **Геотермальный источник.** `geoThermal = true` используется зданиями с требованием геотермальной площадки (`needGeo`).
- **Обломки.** После смерти юнита создаётся фича из `UnitDef.corpse`; её можно реклеймить или ресёрректить (см. [wrecks.md](wrecks.md)).
- **Динамическое создание.** `Spring.CreateFeature` позволяет гаджету спавнить камень, дерево или декорацию в нужной точке миссии.

## Как это работает

```mermaid
flowchart LR
    A["features/rock.lua"] --> B["gamedata/featuredefs.lua"]
    B --> C["FeatureDefs['starter_rock']"]
    C --> D["Spring.CreateFeature / карта / обломок"]
    D --> E["CFeature::Initialize: модель, объём, команда"]
    E --> F["FeatureCreated; обновление: дым, огонь, геотерма"]
    F --> G["урон / реклейм → deathFeature или удаление"]
```

1. **Загрузка определений.** `gamedata/defs.lua` → `LoadDefs('featureDefs')` читает `gamedata/featuredefs.lua`, который загружает `featuredefs_pre.lua`, `features/*.tdf`, `features/*.lua` (Lua перекрывает TDF) и `featuredefs_post.lua`. Если игра переопределяет `gamedata/featuredefs.lua` (как `rts-starter`), она перечисляет определения прямо в этой таблице, и `features/*.lua` автоматически не сканируются.
2. **Создание `FeatureDef`.** `CFeatureDefHandler::Init` создаёт `FeatureDef` для каждого ключа (имя приводится к нижнему регистру, IDs с 1; ID 0 — dummy) и вторым проходом связывает `deathFeatureDefID` по имени `featureDead`. `LoadFeatureDefsFromMap` добавляет дефолтные `treetype*`/`geovent` для типов фич карты, которых нет в `FeatureDefs`.
3. **Появление экземпляра.** Фича попадает в мир одним из путей: из карты (`LoadFeaturesFromMap`), как обломок юнита/фичи (`CreateWreckage`), через Lua `Spring.CreateFeature(defNameOrID, x, y, z, heading?, teamID?, featureID?)`.
4. **Инициализация.** `CFeature::Initialize` читает модель (`object`), габариты (`footprintX`/`footprintZ`), ресурсы и здоровье, настраивает `collisionVolume`/`selectionVolume`, блокировку и команду, после чего вызывает Lua-событие `FeatureCreated(featureID, allyTeamID)`.
5. **Обновление и удаление.** `CFeatureHandler::Update` обновляет только «активные» фичи (те, что движутся, дымят, горят или геотермальны). При уроне до нуля и `destructable = true` создаётся `deathFeature` (если задан `featureDead`), затем фича помечается на удаление; при реклейме до `reclaimLeft <= 0` она удаляется; `Spring.DestroyFeature` делает то же самое по команде.

### Отличия Lua-полей от входных ключей

В Lua-прокси `FeatureDefs[id]` имена часто отличаются от входных ключей: `description` → `tooltip`, `health`/`damage` → `maxHealth`, `indestructible` → `destructable` (с инверсией), `flammable` → `burnable`, `autoreclaimable` → `autoreclaim`, `featureDead` → `deathFeatureID`. Подробности и ловушка с `noSelect` — в [featuredefs.md](featuredefs.md).

## Практическая реализация

### 1. Создайте `features/rock.lua`

В корне игры создайте каталог `features/` и файл `rock.lua` с таблицей `{ [имя] = featureDef }`. Чтобы использовать готовую модель `starter_rock.s3o` из `rts-starter`, назовите определение `starter_rock`:

```lua
-- features/rock.lua (согласовано с starter_rock из examples/templates/rts-starter)
return {
    starter_rock = {
        description = "Стартовый камень (можно переработать).",
        object      = "starter_rock.s3o", -- файл в objects3d/

        health      = 250,
        metal       = 25,
        energy      = 0,
        reclaimable = true,
        reclaimTime = 30,
        smokeTime   = 200,

        blocking    = true,
        footprintX  = 2,
        footprintZ  = 2,
        collisionVolumeType   = "box",
        collisionVolumeScales = "26 18 26",

        customParams = { kind = "rock" },
    },
}
```

Что здесь важно:

- `object = "starter_rock.s3o"` ищет модель в `objects3d/` и автоматически выставляет `drawType = 0` (модель). Если файла нет, при загрузке будет ошибка модели.
- `health` (или legacy-ключ `damage`) задаёт здоровье; значение меньше `0.1` всё равно поднимется до `0.1`.
- `metal = 25`, `reclaimable = true`: камень можно реклеймить и получить металл; `reclaimTime = 30` — время полного реклейма при мощности строителя 1.
- `blocking = true` делает камень препятствием; `footprintX/Z = 2` — занимаемая площадь 2×2.

### 2. Разместите фичу на карте или создайте из Lua

- **Фича карты** уже присутствует в файле карты (SMF/SMD). Движок читает тип фичи через `readMap->GetFeatureTypeName(featureType)` и ищет `FeatureDefs` с этим именем; если определения нет и имя содержит `treetype` или `geovent`, создаётся дефолтное определение дерева/геотермали.
- **Из Lua** (synced-гаджет) вызовите `Spring.CreateFeature("starter_rock", x, y, z, heading?, teamID?)`. Функция возвращает `featureID` или `nil` при неудаче (например, неизвестное имя `FeatureDef`).

```lua
local fid = Spring.CreateFeature("starter_rock", x, Spring.GetGroundHeight(x, z), z, 0, teamID)
if fid then
    Spring.Echo("Создан камень featureID=" .. fid)
end
```

### 3. Проверьте в игре

1. Запустите игру с вашим модом и картой, где есть земля.
2. Если фича создаётся гаджетом, проверьте лог на строку `Создан камень ...`; если фича на карте — найдите камень глазами.
3. Убедитесь, что юнит не проходит сквозь камень (при `blocking = true`), а строитель с `canReclaim = true` может получить приказ `CMD.RECLAIM` на камень и добыть металл.
4. Проверьте данные из Lua: `Spring.GetFeatureDefID(fid)`, `Spring.GetFeatureHealth(fid)`, `Spring.GetFeatureResources(fid)` (6 значений: `metal, defMetal, energy, defEnergy, reclaimLeft, reclaimTime`), `Spring.GetFeaturePosition(fid)`, `Spring.GetFeatureBlocking(fid)`.
5. В `infolog.txt` не должно быть ошибок загрузки модели (`couldn't load model`) и ошибок Lua.

## Пример кода

Пример разделён на определение фичи и гаджет, который создаёт её в игре и проверяет состояние.

### Часть 1. `FeatureDef` — `features/rock.lua`

```lua
-- features/rock.lua (согласовано с starter_rock из rts-starter; иллюстративно)
return {
    starter_rock = {
        description = "Стартовый камень (можно переработать).",
        object      = "starter_rock.s3o",

        health      = 250,
        metal       = 25,
        energy      = 0,
        reclaimable = true,
        autoreclaimable = true,
        reclaimTime = 30,
        smokeTime   = 200,
        mass        = 120,

        blocking    = true,
        footprintX  = 2,
        footprintZ  = 2,
        upright     = true,
        collisionVolumeType   = "box",
        collisionVolumeScales = "26 18 26",

        customParams = { kind = "rock" },
    },
}
```

Определение возвращает таблицу с ключом `starter_rock`; именно это имя передаётся в `Spring.CreateFeature` и должно совпадать с типом фичи на карте. Поля `mass`, `upright`, `customParams` необязательны, но полезны: масса влияет на физику/импульс, `customParams.kind` удобно использовать в гаджетах.

### Часть 2. Гаджет — `LuaRules/Gadgets/feature_spawner.lua`

```lua
-- LuaRules/Gadgets/feature_spawner.lua (synced; иллюстративно)
local LOG = "[feature_spawner]"

local function pickTeam()
    local gaia = Spring.GetGaiaTeamID()
    for _, teamID in ipairs(Spring.GetTeamList()) do
        if teamID ~= gaia then return teamID end
    end
    return gaia
end

local function spawnRock(teamID)
    local x, _, z = Spring.GetTeamStartPosition(teamID)
    x = (x or Game.mapSizeX * 0.5) + 128
    z = (z or Game.mapSizeZ * 0.5)
    local y = Spring.GetGroundHeight(x, z)
    local fid = Spring.CreateFeature("starter_rock", x, y, z, 0, teamID)
    if not fid then
        Spring.Echo(LOG, "не удалось создать starter_rock (проверьте FeatureDef и objects3d/starter_rock.s3o)")
        return nil
    end

    local defID = Spring.GetFeatureDefID(fid)
    local metal, defMetal, energy, defEnergy, reclaimLeft, reclaimTime = Spring.GetFeatureResources(fid)
    Spring.Echo(string.format(
        "%s created featureID=%d defID=%d def=%s metal=%.0f/%.0f reclaimLeft=%.2f reclaimTime=%.1f",
        LOG, fid, defID or -1, tostring(FeatureDefs[defID] and FeatureDefs[defID].name),
        metal or 0, defMetal or 0, reclaimLeft or 0, reclaimTime or 0))
    return fid
end

local function onSpawnRock(cmd, line, words, playerID)
    local teamID = pickTeam()
    if teamID then spawnRock(teamID) end
    return true
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("spawnrock", onSpawnRock, " — создать камень starter_rock")
end

function gadget:GameStart()
    local teamID = pickTeam()
    if teamID then spawnRock(teamID) end
end

function gadget:Shutdown()
    gadgetHandler:RemoveChatAction("spawnrock")
end
```

Гаджет создаёт камень рядом со стартовой позицией команды при старте игры и по чат-команде `/spawnrock`. В логе появится строка `created featureID=... defID=... def=starter_rock metal=25/25 ...`; это подтверждает, что `FeatureDef` загрузился, модель найдена и ресурсы заданы.

### Часть 3. Необязательно: изменение состояния из Lua

```lua
-- пример операций с уже созданной фичей (fid)
Spring.SetFeatureHealth(fid, 100)            -- установить здоровье (не выше maxHealth)
Spring.SetFeatureFireTime(fid, 2.0)          -- через 2 секунды фича будет удалена (таймер огня)
Spring.SetFeatureSmokeTime(fid, 5.0)         -- дым в течение 5 секунд
Spring.SetFeatureReclaimable(fid, false)     -- запретить реклейм
```

`SetFeatureFireTime`/`SetFeatureSmokeTime` принимают секунды и при включении добавляют фичу в очередь обновления; `SetFeatureHealth(fid, health, true)` третьим аргументом может сразу инициировать уничтожение при здоровье `<= 0`.

## Описание параметров

Ключевые входные ключи `FeatureDef` (полный список — в [featuredefs.md](featuredefs.md) и [справочнике](../definitions/featuredefs/reference.md)):

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `description` | string | `""` | Описание/тултип (в Lua — `tooltip`) | `description = "Стартовый камень"` |
| `object` | string | `""` | Файл модели в `objects3d/`; при непустом значении `drawType = 0` | `object = "starter_rock.s3o"` |
| `drawType` | int | `-1` | `-1` none, `0` model, `>=1` процедурное дерево | `drawType = 1` |
| `blocking` | bool | `true` | Участие в блокировке/коллизиях (C++ `collidable`, в Lua — `blocking`) | `blocking = true` |
| `noselect` | bool | `false` | Запрет выделения; **в Lua `noSelect` инвертирован** (см. ниже) | `noselect = true` |
| `health` (legacy `damage`) | number | `0` (clamp ≥ `0.1`) | Здоровье фичи | `health = 250` |
| `metal`, `energy` | number | `0` | Ресурсы, которые можно получить реклеймом | `metal = 25` |
| `reclaimable` | bool | `= destructable` | Можно ли реклеймить | `reclaimable = true` |
| `autoreclaimable` | bool | `= reclaimable` | Авто-реклейм | `autoreclaimable = true` |
| `reclaimTime` | number | `max(1, (metal+energy)*6)` | Время полного реклейма при мощности 1 | `reclaimTime = 30` |
| `smokeTime` | int | `300` | Время дыма в кадрах (для обломков умножается на множитель) | `smokeTime = 200` |
| `flammable` | bool | `false` | Можно ли поджечь (`burnable` в Lua) | `flammable = true` |
| `indestructible` | bool | `false` | Если `true`, фича не разрушается уроном (`destructable = !indestructible`) | `indestructible = true` |
| `resurrectable` | int | `-1` | `-1` — только первый обломок, `0` — никогда, `>0` — всегда (см. [wrecks.md](wrecks.md)) | `resurrectable = 1` |
| `featureDead` | string | — | Имя следующего `FeatureDef` в цепочке обломков (в Lua — `deathFeatureID`) | `featureDead = "rock_dead"` |
| `footprintX`, `footprintZ` | int | `1` | Габариты в клетках (внутри `xsize = max(2, footprintX*2)`) | `footprintX = 2` |
| `mass` | number | `metal*0.4 + health*0.1` | Масса фичи (clamp в допустимых границах) | `mass = 120` |
| `upright` | bool | `false` | Вертикальная ориентация модели | `upright = true` |
| `geoThermal` | bool | `false` | Геотермальный источник (ignорит попадания) | `geoThermal = true` |
| `floating` | bool | `false` | Не тонет в воде (гравитация в воде умножается на `1 - floating`) | `floating = true` |
| `collisionVolumeType`, `collisionVolumeScales`, `collisionVolumeOffsets` | string/string/string | default | Объём столкновений (`SolidObjectDef`) | `collisionVolumeType = "box"` |
| `customParams` | table | `{}` | Строковые пары ключ-значение для гаджетов | `customParams = { kind = "rock" }` |

> **Ловушка `noSelect`:** в `LuaFeatureDefs.cpp` поле `noSelect` зарегистрировано как `ADD_BOOL("noSelect", fd.selectable)` **без инверсии**. Поэтому `FeatureDefs[id].noSelect == true` означает, что фичу **можно** выделять, а при `noselect = true` в файле `.noSelect` будет `false`. Для проверки реального запрета используйте `not FeatureDefs[id].noSelect` или `Spring.GetFeatureNoSelect(featureID)`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.CreateFeature` вернул `nil` / фича не появилась | Неизвестное имя `FeatureDef` (регистр ключа?) или неправильная команда/нет прав | Проверить ключ в `features/*.lua`/`gamedata/featuredefs.lua`; `FeatureDefs` в Lua; лог на `bad team permission`/`recursion` |
| В логе `couldn't load model` | Неверное имя файла в `object` или файла нет в `objects3d/` | Проверить путь и расширение (`.s3o`/`.3do`/`.gltf`/`.glb`); модель должна существовать |
| Юнит проходит сквозь камень | `blocking = false` или неверные габариты/объём | Задать `blocking = true`, проверить `footprintX/Z` и `collisionVolume*` |
| Камень нельзя выделить/не выделяется | Ловушка `noSelect` или `noselect = true` | Помнить об инверсии `LuaFeatureDefs`; использовать `Spring.GetFeatureNoSelect(fid)` |
| `FeatureDefs[id].noSelect` возвращает `true`, хотя `noselect = true` | Инверсия в Lua-прокси | Это известное поведение `2026.11.11`; для реального флага — `Spring.GetFeatureNoSelect` |
| `health = 0` не делает фичу исчезающей | Значение clamp до `0.1`; фича удаляется только при уроне/`destructable` | Использовать `Spring.DestroyFeature(fid)` или `SetFeatureHealth(fid, 0, true)` |
| `featureDead` не создаёт следующий обломок | Имя не найдено (`deathFeatureDefID = -1`) или `destructable = false` | Проверить точное имя `FeatureDef`; при необходимости задать `destructable`/`indestructible` |
| Дерево не рисуется/не растёт | `object` пуст, но `drawType` не задан (`-1`) | Задать `object = "tree.s3o"` или `drawType = 1..N` для процедурного дерева |
| Геотермальная фича исчезает от выстрелов | `geoThermal = true` должен выставлять `collisionVolume.SetIgnoreHits(true)` | Проверить, что тег задан именно как `geoThermal`; тогда попадания игнорируются |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `FeatureDef` (`rts/Sim/Features/FeatureDef.h#L19`) — определение типа фичи; `CFeatureDefHandler` (`FeatureDef.cpp`, парсинг в `FeatureDefHandler.cpp#L88-L160`) заполняет поля, ID с 1, ID 0 — dummy.
    - `CFeature` (`rts/Sim/Features/Feature.h#L25`) — экземпляр: пул `featureMemPool`, ID из `CFeatureHandler::idPool` (`MAX_FEATURES = 32000`), `def`, `udef` (тип юнита для ресёрректа), `health`/`maxHealth`, `reclaimLeft` (1 → 0), `resources`/`defResources`, `resurrectProgress`, `reclaimTime`, `smokeTime`, `fireTime`, `team`, `heading`, `buildFacing`, `xsize`/`zsize`, `collisionVolume`/`selectionVolume`, `localModel`, `moveCtrl`, `solidOnTop`.
    - `CFeatureHandler` (`FeatureHandler.h#L33`) — реестр, пул ID, очередь `updateFeatures`, `deletedFeatureIDs`, `activeFeatureIDs`, загрузка фич карты, создание обломков, `LoadFeature`/`CreateWreckage`/`DeleteFeature` (`FeatureHandler.cpp#L64-L224`).
    - `LoadFeature` (`FeatureHandler.cpp#L107-L119`): `CanAddFeature(params.featureID)` → `featureMemPool.alloc<CFeature>` → `CFeature::Initialize(params)`.
    - `CFeature::Initialize` (`Feature.cpp#L158-L265`): `mass = def->mass`, `health = maxHealth = def->health`, `reclaimTime = def->reclaimTime`, `isReclaimable = def->reclaimable`, `defResources = resources = def->cost`, `crushResistance = def->crushResistance`; `noSelect = !def->selectable`; `xsize`/`zsize` меняются местами при нечётном `buildFacing`; `moveCtrl.movementMask`/`velocityMask` (для деревьев `drawType >= DRAWTYPE_TREE` `velocityMask` включает XZ; для обломков юнитов с `udef != nullptr` движение по всем осям); `drawType` `-1`/`0`/`>= TREE`; `collisionVolume`/`selectionVolume`; `ChangeTeam`; `UpdateCollidableStateBit(...SOLIDOBJECTS, def->collidable)`; `Block()`; `MoveTypes::RegisterFeatureForUnitTrapCheck`.
    - `CFeatureHandler::Update` (`FeatureHandler.cpp#L195-L224`): раз в 32 кадра пытается вернуть ID из `deletedFeatureIDs` (ждёт `CBuilderCaches::IsFeatureBeingReclaimed`); обрабатывает `deleteMe` (события `FeatureDestroyed`, удаление из `activeFeatureIDs`/`features`), иначе `CFeature::Update()`.
    - `CFeature::Update` (`Feature.cpp#L650-L679`): `UpdatePosition`, `smokeTime`/`fireTime`, `EmitGeoSmoke`; `StartFire` (`#L684-L695`) выставляет `fireTime = 200 + rng.NextInt(GAME_SPEED)`, но `CFireProjectile` в `2026.11.11` не создаётся (см. [feature-lifecycle.md](feature-lifecycle.md)).
    - `CFeature::DoDamage`: при `health <= 0 && def->destructable` вызывает `CreateWreck(0, 0)` (фича по `deathFeatureDefID`), затем `DeleteFeature(this)`.
    - `Spring.CreateFeature` (`LuaSyncedCtrl.cpp#L4754`): `GetFeatureDef`/`GetFeatureDefByID`, `luaL_checkfloat` x/y/z, опциональные `heading` (5), `teamID` (6), `featureID` (7); `featureID` pool проверяется в `CanAddFeature`; при `GetFeatureDef` == `nullptr` возвращает 0 значений (`nil`); рекурсия ограничена `MAX_CMD_RECURSION_DEPTH`.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Features/FeatureDef.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDef.h#L19)
    - [`rts/Sim/Features/FeatureDefHandler.cpp#L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureDefHandler.cpp#L19)
    - [`rts/Sim/Features/Feature.cpp#L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L158)
    - [`rts/Sim/Features/FeatureHandler.cpp#L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/FeatureHandler.cpp#L157)
    - Статус: `VERIFIED_SOURCE`; пример `starter_rock` согласован с `examples/templates/rts-starter/gamedata/featuredefs.lua`, гаджет-пример иллюстративен и не запускался в движке.

## Карта раздела

| Тема | Страница |
|---|---|
| Жизненный цикл: создание, обновление, удаление | [feature-lifecycle.md](feature-lifecycle.md) |
| `FeatureDef`: поля, парсинг, Lua-прокси | [featuredefs.md](featuredefs.md) |
| Обломки (wrecks), цепочка `featureDead`, `resurrectable` | [wrecks.md](wrecks.md) |
| Реклейм, ресёррект, огонь/дым | [reclaim-resurrect.md](reclaim-resurrect.md) |
| Фичи на карте: деревья, геовенты, `LoadFeaturesFromMap` | [map-features.md](map-features.md) |
| Примеры `FeatureDef`/Lua | [examples.md](examples.md) |

## Связанные материалы

- [Определения FeatureDef](../definitions/featuredefs/index.md) и [сгенерированный справочник](../definitions/featuredefs/reference.md).
- [Юниты: смерть и обломки](../units/wrecks-and-death.md) · [Юниты: реклейм/ресёррект](../units/repair-reclaim-capture.md).
- [Огонь и эффекты](../projectiles/damage-explosions.md) · [Карты: фичи и стартовые позиции](../maps/features-start-positions.md).
- [Снаряды](../projectiles/index.md) — что происходит при попадании в фичу.

## Следующий шаг

Изучите, как движок загружает и хранит фичи ([Жизненный цикл фичи](feature-lifecycle.md)), а затем переходите к разделу [Определения](../definitions/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Снаряды](../projectiles/index.md){ .md-button }

[Далее: Определения →](../definitions/index.md){ .md-button .md-button--primary .lesson-next }

</div>
