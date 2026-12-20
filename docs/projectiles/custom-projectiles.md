# Пользовательские снаряды и взрывы через Lua

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Lua/LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`, `rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp`, `ProjectileHandler.cpp`, `LuaHandle.cpp`). Все функции ниже — синхронизированные (`LuaRules`/`LuaGaia`).

Страница описывает Lua API для создания снарядов, взрывов, CEG-эффектов и управления ими. Если вы только знакомитесь с системой снарядов, начните с [Снаряды: как WeaponDef определяет снаряд](index.md); примеры конфигурации `WeaponDef` — в [weapons/examples.md](../weapons/examples.md).

## `Spring.SpawnProjectile(weaponDefID, projectileParams)`

- Первый аргумент — **числовой `WeaponDefID`**; при невалидном ID `GetWeaponDefByID` возвращает `nullptr`, и `SpawnProjectile` не возвращает значений (`nil`). Имя строкой не принимается.
- Класс снаряда выбирается по `WeaponDef::projectileType`; для типов без `projectileType` (например, `Shield`, `Rifle`, `Melee`, `NoWeapon`) фабрика возвращает `-1u`, что в Lua приходит числом `4294967295`.
- `ParseProjectileParams` читает таблицу; проверка ключей идёт через `hashString(key)` (**регистр важен** — используйте имена точно как в таблице).

| Ключ | Тип Lua | Поле `ProjectileParams` | Смысл |
|---|---|---|---|
| `pos` | `{x,y,z}` | `params.pos` | Стартовая позиция (элмо) |
| `end` | `{x,y,z}` | `params.end` → `targetPos` | Конечная точка/цель (hitscan и наведение); также начальный `targetPos` |
| `speed` | `{x,y,z}` | `params.speed` (float4, `w`=длина) | Вектор скорости в **элмо/кадр** (не делится на `GAME_SPEED`) |
| `spread` | `{x,y,z}` | `params.spread` | Доп. разброс/ускорение (используется, например, `CFlameProjectile`) |
| `error` | `{x,y,z}` | `params.error` | Начальная ошибка наведения (для Starburst/Missile) |
| `owner` | `UnitID` | `params.ownerID` | Владелец (по умолчанию `-1u`; не путать с указателем `params.owner`, он здесь не задаётся) |
| `weapon` | `weaponNum` (1-based) | `params.weaponNum = value - 1` | Номер оружия владельца (0-based внутри); если владелец и оружие валидны, наследуются `damages`/`range`/`collisionFlags` оружия |
| `team` | `TeamID` | `params.teamID` | Команда (по умолчанию `GaiaTeamID`) |
| `ttl` | `number` | `params.ttl` | Время жизни в кадрах (`int`, по умолчанию `0`) |
| `gravity` | `number` | `params.gravity` | `mygravity` (элмо/кадр²; вектор скорости меняется на `speed + UpVector * gravity`) |
| `tracking` | `number` | `params.tracking` | Скорость доворота (используется `CTorpedoProjectile` и др.) |
| `maxRange` | `number` | `params.maxRange` | `distanceToTravel` (Starburst) |
| `upTime` | `number` | `params.upTime` | Кадры вертикального подъёма Starburst; по умолчанию `-1` — из `WeaponDef` |
| `startAlpha`, `endAlpha` | `number` | `params.startAlpha`, `params.endAlpha` | Для визуала `CBeamLaserProjectile` |
| `model` | `string` | `params.model` (`S3DModel*`) | Модель снаряда (`modelLoader.LoadModel`); иначе `WeaponDef.model` |
| `cegtag` | `string` | `params.cegID = explGenHandler.LoadGeneratorID(str)` | **Имя с префиксом** `custom:<tag>` (строка без `:` создаст новый стандартный генератор, а не custom) |

- Другие ключи игнорируются.
- `ProjectileParams.owner` остаётся `nullptr`; владелец/команда задаются ID и разрешаются в `CWeaponProjectile` через `ownerID`/`teamID`.
- Возврат: валидный `ProjectileID` (число) либо `4294967295` для неподдерживаемого `projectileType`; при невалидном `weaponDefID` возврата нет (`nil`).
- Созданный `CWeaponProjectile` получает `synced=true`, регистрируется в `ProjectileHandler` и `QuadField` и обрабатывается как обычный снаряд (коллизии, перехват при `weaponDef->targetable != 0`, взрыв). Класс и базовое поведение ограничены `WeaponDef::projectileType` и `ProjectileParams`; для управления используйте `Spring.SetProjectile*`. Помните, что `targetable` по умолчанию `0` — без явного тега снаряд не будет целью перехвата.

Пример:

```lua
-- synced gadget (иллюстративно; не запускалось)
local function spawnBolt(unitID, weaponDefID)
    local x, y, z = Spring.GetUnitPosition(unitID)
    if not x then return nil end
    local pid = Spring.SpawnProjectile(weaponDefID, {
        owner   = unitID,
        weapon  = 1,                 -- 1-based номер оружия владельца
        team    = Spring.GetUnitTeam(unitID),
        pos     = { x, y + 20, z },
        speed   = { 0, 0, 12 },      -- 12 элмо/кадр = 360 элмо/с
        ttl     = 60,
        gravity = 0,
        cegtag  = "custom:my_trail",
    })
    if not pid or pid == 4294967295 then return nil end
    return pid
end
```

Здесь `cegtag` передан с префиксом `custom:`, потому что `SpawnProjectile` вызывает `LoadGeneratorID(str)` без автоматического добавления `custom:`.

## `Spring.SpawnExplosion(...)`

Два варианта вызова; предпочтительна табличная форма.

### 1. Табличная форма

```lua
Spring.SpawnExplosion(posX?, posY?, posZ?, dirX?, dirY?, dirZ?, explosionParams)
```

По умолчанию: `pos = {0,0,0}`, `dir = {0,0,0}`, `damages = 1.0`, `craterAreaOfEffect = 0`, `damageAreaOfEffect = 0`, `edgeEffectiveness = 0`, `explosionSpeed = 0`, `gfxMod = 0`, `impactOnly = false`, `ignoreOwner = false`, `damageGround = false`, `projectileID = -1u`, `weaponDef = nil`, `owner`/`hitObject = nil`.

`SetExplosionParam` принимает ключи (регистр важен, неизвестный ключ — `luaL_error("illegal explosion param")`):

| Ключ | Значение |
|---|---|
| `damages` | Число → `SetDefaultDamage(value)`; таблица → `SetSingleDamagesKey`: числовые ключи-индексы бронеклассов (`< GetNumTypes()`) и только строковые ключи `paralyzeDamageTime`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost`; остальные ключи (включая `default`, `dynDamage*`) **игнорируются** |
| `weaponDef` | Числовой `WeaponDefID`; используется для визуала (`impactExplosionGeneratorID`), `weaponDefID` в call-in'ах и, например, `ShakeFront`; урон берётся из `damages`, а не из `WeaponDef.damage`. `nil` → стандартный визуал и `weaponDefID = -DAMAGE_EXPLOSION_DEBRIS` |
| `owner` | `UnitID` (`ParseUnit`) |
| `hitUnit` / `hitFeature` | `UnitID` / `FeatureID` (объект-цель; `hitUnit`/`hitFeature` перезаписывают друг друга — задавайте одно поле) |
| `hitWeapon` | Не реализовано: пишет ошибку в лог, объект не устанавливается |
| `craterAreaOfEffect`, `damageAreaOfEffect` | Числа; в `CExplosionParams` это **радиусы** в элмо (см. примечание ниже) |
| `edgeEffectiveness` | Число, ограничивается сверху `1.0` |
| `explosionSpeed`, `gfxMod`, `projectileID` | Числа |
| `impactOnly`, `ignoreOwner`, `damageGround` | boolean (Lua truthiness) |

> **Единицы:** в `CExplosionParams` (и, следовательно, в `SpawnExplosion`) `damageAreaOfEffect` и `craterAreaOfEffect` используются `CGameHelper::Explosion` как радиусы (`DamageObjectsInExplosionRadius(params, damageAOE, ...)` и `craterRadius = craterAOE - altitude`). В `WeaponDef` теги `areaOfEffect`/`craterAreaOfEffect` — это диаметры, которые при загрузке умножаются на `0.5` (`WeaponDef.cpp`).

Пример:

```lua
Spring.SpawnExplosion(x, y, z, 0, 1, 0, {
    weaponDef = weaponDefID,
    owner = unitID,
    damageAreaOfEffect = 64,       -- радиус урона в элмо
    craterAreaOfEffect = 48,       -- радиус кратера (не диаметр!)
    edgeEffectiveness = 0.3,
    explosionSpeed = 0.3,
    gfxMod = 1.0,
    damageGround = true,
    damages = 120,                 -- число = default-урон; таблица: { [1] = ..., paralyzeDamageTime = 0 }
})
```

### 2. Позиционная форма

`Spring.SpawnExplosion(x, y, z, dirX, dirY, dirZ, damage, craterAreaOfEffect, damageAreaOfEffect, edgeEffectiveness, explosionSpeed, gfxMod, impactOnly, ignoreOwner, damageGround, weaponDefID, projectileID, ownerID, hitUnitID, hitFeatureID)`.

Аргументы читаются как `luaL_checkfloat`/`luaL_optfloat`/`luaL_optboolean`; `damage` (7-й) — базовое значение урона (по умолчанию `1.0`), `weaponDefID` (16-й) по умолчанию `-1`, `projectileID` (17-й) по умолчанию `-1`, `ownerID` (18-й), `hitUnitID` (19-й), `hitFeatureID` (20-й). Практичнее использовать табличную форму.

### Важные свойства

- `CGameHelper::Explosion` вызывает Lua call-in `Explosion(weaponDefID, px, py, pz, ownerID, projectileID?) -> noGfx` до нанесения урона; `true` подавляет CEG-визуал.
- `impactOnly=true` наносит урон только `hitObject` (юнит/фича) с нулевым радиусом; при `impactOnly=false` вызывается `DamageObjectsInExplosionRadius` по юнитам и фичам в радиусе `damageAreaOfEffect` (минимум 1 элмо), затем кратеринг при `damageGround` и подходящих условиях.
- `owner`/`hitUnit`/`hitFeature` парсятся функциями `ParseUnit`/`ParseFeature`; возврат функции — `nil`.

## `Spring.SpawnCEG(...)`

`Spring.SpawnCEG(cegName, x?, y?, z?, dirX?, dirY?, dirZ?, radius?, damage?, dmgMod?)`:

- 1-й аргумент: строка → `LoadCustomGeneratorID(name)` (движок сам добавляет префикс `custom:`, передавайте `"my_explosion"`); число → непосредственно `cegID`.
- `pos` — аргументы 2..4 (по умолчанию 0), `dir` — 5..7 (по умолчанию 0), `radius` — 8 (по умолчанию 0), `damage` — 9 (по умолчанию 0), `dmgMod` — 10 (по умолчанию `1.0`; передаётся как `gfxMod`).
- Вызывает `explGenHandler.GenExplosion(cegID, pos, dir, damage, radius, dmgMod, nullptr, ExplosionHitObject())` и возвращает **два значения**: `success` (boolean — результат `GenExplosion`) и `cegID` (число). Если `cegID` невалиден (`EXPGEN_ID_INVALID = 4294967295`), `success=false`; успешный вызов не проверяет, что CEG-таблица существует или содержит эффекты (загрузка могла записать предупреждение в лог).
- `SpawnCEG` работает с custom-генератором для строковых имён; для стандартного процедурного взрыва используйте `Spring.SpawnExplosion`.

```lua
local ok, cegID = Spring.SpawnCEG("my_explosion", x, y, z, 0, 1, 0, 32, 50, 1.0)
```

## `Spring.GetCEGID(cegName)`

`LuaSyncedRead.cpp`: `lua_pushnumber(L, explGenHandler.LoadCustomGeneratorID(luaL_checkstring(L, 1)))`. Возвращает числовой ID **custom** CEG по имени без префикса (`"my_explosion"`), при необходимости загружая его; не является «последним использованным ID» и не принимает стандартные имена без `custom:`.

## `Spring.SpawnSFX(...)`

`Spring.SpawnSFX(unitID, sfxID, posX, posY, posZ, dirX, dirY, dirZ, absolute?)`:

- `unitID` — обязательный валидный `UnitID` (иначе функция не возвращает значений); `sfxID` — целое число (`luaL_checkint`), `posX..Z` и `dirX..Z` — обязательные числа в локальных координатах юнита/части.
- 9-й аргумент `absolute` (по умолчанию `true`): `true` → `unit->script->EmitAbsSFX(sfxID, pos, dir)`, `false` → `EmitRelSFX(sfxID, pos, dir)`. Возвращает boolean результата.

## `SetProjectile*`, `GetProjectile*`, `DeleteProjectile`

Полный список и ограничения — в [lifecycle.md](lifecycle.md). Ключевое:

- `Spring.SetProjectileDamages(projID, key, value)` (только `weapon`-снаряд; и прямая форма, и табличная принимают только **строковые** ключи — проверка `lua_israwstring`; числовые индексы брони через `SetProjectileDamages` не передать). Поддерживаемые строковые ключи (`SetSingleDynDamagesKey`): `paralyzeDamageTime`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost`, `dynDamageExp`, `dynDamageMin`, `dynDamageRange`, `dynDamageInverted`, `craterAreaOfEffect`, `damageAreaOfEffect`, `edgeEffectiveness`, `explosionSpeed`; неизвестный ключ игнорируется. `edgeEffectiveness` ограничивается `1.0`, `paralyzeDamageTime` — снизу `0`. Для юнита `Spring.SetUnitWeaponDamages` дополнительно принимает числовые индексы брони (`lua_isnumber || lua_israwstring`).
- `Spring.GetProjectileDamages(projID, keyOrArmorIndex)` (только `weapon`-снаряд): числовой аргумент/строка-индекс даёт урон по слоту брони; строковые ключи — те же свойства `DynDamageArray` (`dynDamageInverted` возвращается boolean); неизвестный ключ не возвращает значения (`nil`).
- `Spring.SetProjectileCEG(projID, nameOrID)` (только `weapon`/`piece`): строка трактуется как имя custom CEG **без** префикса (`LoadCustomGeneratorID` добавляет `custom:`); число используется как готовый ID; возвращает вычисленный `cegID`; применяет ID только если генератор существует (`GetGenerator(cegID) != nullptr`).
- `Spring.SetProjectileTarget(projID, targetID, targetType)` (только weapon): `targetType` — числовой ASCII-код `'u'` (117) — `UnitID`, `'f'` (102) — `FeatureID`, `'p'` (112) — `ProjectileID`; возвращает boolean, было ли установлено/снято цель. Четырёхаргументная форма `Spring.SetProjectileTarget(projID, x, y, z)` снимает объект-цель и задаёт `targetPos`.
- `Spring.SetPieceProjectileParams(projID, explosionFlags?, spinAngle?, spinSpeed?, spinVecX?, spinVecY?, spinVecZ?)` — только `piece`; `nil`/пропущенные аргументы оставляют соответствующее поле. `GetPieceProjectileParams` возвращает 6 значений: `explosionFlags, spinAngle, spinSpeed, spinVecX, spinVecY, spinVecZ`.
- `Spring.SetProjectileAlwaysVisible`/`SetProjectileUseAirLos`/`SetProjectilePosition`/`SetProjectileVelocity`/`SetProjectileGravity`/`SetProjectileCollision`/`DeleteProjectile`/`SetProjectileTimeToLive`/`SetProjectileIsIntercepted`/`SetProjectileIgnoreTrackingError` — см. таблицу в [lifecycle.md](lifecycle.md).

## Гаджеты, события и просмотр

- `ProjectileCreated(proID, proOwnerID, weaponDefID)` и `ProjectileDestroyed(proID, ownerID, weaponDefID)` — synced call-in'ы; вызываются только для synced `weapon`/`piece`-снарядов и только при активном watch (`Script.SetWatchProjectile(weaponDefID, true)` или `Script.SetWatchWeapon(weaponDefID, true)`; для piece — отдельный слот watch). `ProjectileCreated` для synced-снарядов приходит синхронно внутри `CreateProjectile`; `ProjectileDestroyed` — при удалении (`DestroyProjectile`).
- Кастомная отрисовка: `Spring.UnitRendering.SetProjectileLuaDraw(projectileID, true)` включает `luaDraw`; unsynced call-in `DrawProjectile(projectileID, drawMode) -> suppressEngineDraw` (помечен `@deprecated`) вызывается только в ветке отрисовки модельных `weapon`/`piece`-снарядов (`CProjectileDrawer::DrawProjectileModel`) и только при `luaDraw=true`. Для 2D-спрайтов `DrawProjectile` не вызывается. Подробнее — [visuals.md](visuals.md).
- Создание произвольного C++-класса снаряда из Lua не поддерживается: доступны `WeaponDef::projectileType` через `Spring.SpawnProjectile` и 13 CEG-спавнаблов через `SpawnCEG`/`effects/*.lua` (см. [damage-explosions.md](damage-explosions.md)). Расширение поведения — через `SetProjectile*` и call-in'ы.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `SpawnProjectile` возвращает `nil` | Невалидный `weaponDefID` (передана строка или неизвестный ID) | Передавать числовой ID: `WeaponDefs[id].id`; получить ID перебором `pairs(WeaponDefs)` по `wd.name` |
| `SpawnProjectile` возвращает `4294967295` | У `WeaponDef` нет поддерживаемого `projectileType` (`Shield`, `Rifle`, `Melee`, `NoWeapon`) | Использовать тип с projectile-классом |
| Ключи `projectileParams` игнорируются | Неверный регистр ключа (`posX` вместо `pos`, `cegTag` вместо `cegtag`) | Имена чувствительны к регистру; сверять таблицу выше |
| `cegtag` в `SpawnProjectile` не даёт custom-эффект | Передано имя без `custom:` | Указать `"custom:my_trail"`; в `WeaponDef.cegTag`, `SpawnCEG`, `GetCEGID`, `SetProjectileCEG` — наоборот, без префикса |
| `SpawnExplosion` падает с `illegal explosion param` | Неизвестный ключ в таблице параметров | Использовать только перечисленные ключи; помнить, что `default`/`dynDamage*` в `damages` игнорируются |
| Взрыв бьёт в 2 раза слабее/сильнее | В `SpawnExplosion` переданы диаметры вместо радиусов | В `SpawnExplosion` `damageAreaOfEffect`/`craterAreaOfEffect` — радиусы; в `WeaponDef.areaOfEffect` — диаметр |
| `SpawnExplosion` без визуала | `weaponDef` не задан или `gfxMod = 0`, либо `Explosion` call-in вернул `true` | Задать `weaponDef`/`gfxMod`, проверить хук `Explosion` |
| `ProjectileCreated` не вызывается | Нет watch или снаряд unsynced | Включить `Script.SetWatchProjectile(id, true)`/`SetWatchWeapon(id, true)` |
| `SetProjectileDamages` таблицей не меняет бронеклассы | В табличной форме учитываются только строковые ключи | Использовать прямое `(projID, key, value)` или строковые ключи |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `ParseProjectileParams` (`LuaSyncedCtrl.cpp#L458-L525`): таблица обязательна (`lua_istable`), ключи проверяются `hashString(key)`; векторы читаются `LuaUtils::ParseFloatArray(..., 3)`; числовые поля (`owner`, `weapon`, `team`, `ttl`, `gravity`, `tracking`, `maxRange`, `upTime`, `startAlpha`, `endAlpha`); строковые (`model`, `cegtag`). `params.teamID` по умолчанию `GaiaTeamID()`, `params.ownerID = -1u`, `params.weaponNum = -1u`, `params.cegID = -1u`.
    - `LuaSyncedCtrl::SpawnProjectile` (`LuaSyncedCtrl.cpp#L7521-L7535`): `GetWeaponDefByID(luaL_checkint(L, 1))`; при `nullptr` — `return 0`; иначе `WeaponProjectileFactory::LoadProjectile(params)` и `lua_pushnumber`.
    - `SetExplosionParam` (`#L7592-L7690`) и `LuaSyncedCtrl::SpawnExplosion` (`#L7698-L7758`): табличная ветка создаёт `DamageArray damages(1.0f)` и `CExplosionParams` со значениями по умолчанию; позиционная ветка читает аргументы 7..20; `helper->Explosion(params)`.
    - `SetSingleDamagesKey` vs `SetSingleDynDamagesKey`: у `SpawnExplosion` поддержаны только `paralyzeDamageTime`, `impulseFactor`, `impulseBoost`, `craterMult`, `craterBoost` и числовые индексы; `SetSingleDynDamagesKey` дополнительно поддерживает `dynDamage*`, `craterAreaOfEffect`, `damageAreaOfEffect`, `edgeEffectiveness`, `explosionSpeed`. При этом `SetProjectileDamages` проверяет `lua_israwstring` для ключа (числительные индексы брони не принимает), а `SetUnitWeaponDamages` — `lua_isnumber || lua_israwstring`.
    - `LuaSyncedCtrl::SpawnCEG` (`LuaSyncedCtrl.cpp#L7773-L7795`) возвращает `success, cegID`; `LuaSyncedRead::GetCEGID` (`LuaSyncedRead.cpp#L6116-L6120`); `LuaSyncedCtrl::SpawnSFX` (`#L7816-L7833`).
    - `SetProjectileDamages` (`#L5847-L5878`) в табличной форме проверяет `lua_israwstring(L, LUA_TABLE_KEY_INDEX)`; `SetProjectileCEG` (`#L5966+`) использует `LoadCustomGeneratorID` для строк и `luaL_checknumber` для числа; применяет только при `GetGenerator(cegID) != nullptr`.
    - `ProjectileCreated`/`ProjectileDestroyed` (`rts/Lua/LuaHandle.cpp#L2214-L2295`): `watchProjectileDefs` индексируется `wd->id`; последний слот (`size-1`) отвечает за `piece`.

??? info "Источники и проверка достоверности"
    - [`rts/Lua/LuaSyncedCtrl.cpp#L458-L525` — ParseProjectileParams](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L458)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L7521` — SpawnProjectile](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7521)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L7554-L7832` — SetSingleDamagesKey/SetExplosionParam/SpawnExplosion/SpawnCEG/SpawnSFX](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7554)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L7773` — SpawnCEG](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7773)
    - [`rts/Lua/LuaSyncedRead.cpp#L6116-L6120` — GetCEGID](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6116)
    - [`rts/Lua/LuaSyncedCtrl.cpp#L5847-L5997` — SetProjectileDamages/SetProjectileCEG](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L5847)
    - [`rts/Sim/Projectiles/ProjectileParams.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileParams.h#L11)
    - Статус: `VERIFIED_SOURCE`; примеры не запускались в движке.

## Связанные материалы

- [Снаряды: как WeaponDef определяет снаряд](index.md) · [Жизненный цикл снаряда](lifecycle.md) · [Взрывы и CEG](damage-explosions.md)
- [Классы снарядов](projectile-classes.md) · [Визуал снарядов](visuals.md) · [Перехват и щиты](interceptors.md)
- [Lua API: synced control](../lua-api/synced-control/index.md) · [Synced Read](../lua-api/synced-read/index.md)

## Следующий шаг

Разберитесь, как устроены взрывы и CEG-эффекты, — переходите к [Взрывам и CEG](damage-explosions.md).
