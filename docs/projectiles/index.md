# Снаряды (projectiles)

**Статус:** `VERIFIED_SOURCE` (`rts/Sim/Projectiles/*`, `WeaponProjectileFactory.cpp`, `ProjectileHandler.cpp`). Здесь описаны снаряды оружия и прочие симулируемые/визуальные `CProjectile`-объекты Recoil Engine `2026.11.11`.

## Иерархия

```mermaid
classDiagram
    CWorldObject <|-- CExpGenSpawnable
    CExpGenSpawnable <|-- CProjectile
    CExpGenSpawnable <|-- CGroundFlash
    CProjectile <|-- CWeaponProjectile
    CProjectile <|-- CPieceProjectile
    CProjectile <|-- CFireProjectile
    CProjectile <|-- CExpGenSpawner
    CProjectile <|-- CSimpleParticleSystem
    CWeaponProjectile <|-- CExplosiveProjectile
    CWeaponProjectile <|-- CLaserProjectile
    CWeaponProjectile <|-- CBeamLaserProjectile
    CWeaponProjectile <|-- CMissileProjectile
    CWeaponProjectile <|-- CTorpedoProjectile
    CWeaponProjectile <|-- CStarburstProjectile
    CWeaponProjectile <|-- CEmgProjectile
    CWeaponProjectile <|-- CFlameProjectile
    CWeaponProjectile <|-- CFireBallProjectile
    CWeaponProjectile <|-- CLightningProjectile
    CWeaponProjectile <|-- CLargeBeamLaserProjectile
```

- `CExpGenSpawnable` (`rts/Sim/Projectiles/ExpGenSpawnable.h`) — общий предок для `CProjectile` и `CGroundFlash`: хранит `pos`, `speed` (float4: xyz + w), `rotParams`, `animParams1..4`, `useAirLos`, `alwaysVisible`; выделяется из `projMemPool`. Для CEG-спавна зарегистрировано 13 классов-спавнаблов (`InitSpawnables`).
- `CProjectile` (`Projectile.h#L26`) — базовый снаряд: `pos`, `speed`, `dir`, `mygravity`, `myrange`, `synced`, `weapon`, `piece`, `hitscan`, `checkCol`, `ignoreWater`, `deleteMe`, `luaMoveCtrl`, `luaDraw`, `cegID`, `ownerID`/`teamID`/`allyteamID`, `projectileType`, `collisionFlags`, `castShadow`, `drawRadius`, `validTextures[0..4]`. Флаги `weapon`/`piece` различают боевые снаряды и отстреливаемые детали; для них `ProjectileHandler` не делает авто-коллизии земли/юнитов, если `hitscan`/`checkCol=false`.
- `CWeaponProjectile` (`WeaponProjectiles/WeaponProjectile.h`) — снаряд оружия: `weaponDef`, `damages` (`DynDamageArray`, ref-counted), `target`, `targetPos`, `startPos`, `ttl`, `weaponNum`, `targeted`, `bounced`, `bounceParams`. Всегда `synced=true` (`CF_Synced`).
- `CGroundFlash` — наземные вспышки (CEG/сейсмика), не `CProjectile`, но `CExpGenSpawnable` в `projMemPool`.

## Две категории: synced и unsynced

- **Synced projectiles** (`synced=true`): получают ID в `projectiles[true]`, регистрируются в `QuadField` (обычно в конструкторе наследника), обновляются в одном потоке, участвуют в чексумме. Это все `CWeaponProjectile` (даже hitscan-визуалы `CBeamLaserProjectile`/`CLightningProjectile` помечены `CF_Synced`, но их `Update` только декоративный, а урон наносит оружие), `CPieceProjectile`, `CFireProjectile`, `CExpGenSpawner`.
- **Unsynced projectiles** (`synced=false`): получают ID в `projectiles[false]`, обновляются в `UpdateProjectilesImpl<false>` через `for_mt_chunk`, не входят в чексумму; это визуальные эффекты (дым, искры, вспышки, CEG-спавнаблы). Lua `ProjectileCreated`/`ProjectileDestroyed` для unsynced-снарядов отправляются только при `PH_UNSYNCED_PROJECTILE_EVENTS == 1` (по умолчанию `0`).

## Карта раздела

| Тема | Страница |
|---|---|
| Классы снарядов и их поведение | [projectile-classes.md](projectile-classes.md) |
| Создание, обновление, коллизии, удаление | [lifecycle.md](lifecycle.md) |
| Урон взрыва, `CExplosionParams`, CEG | [damage-explosions.md](damage-explosions.md) |
| Перехват и щиты со стороны снаряда | [interceptors.md](interceptors.md) |
| Lua: `SpawnProjectile`, `SpawnExplosion`, `SpawnCEG`, гаджеты | [custom-projectiles.md](custom-projectiles.md) |
| Визуал: `cegTag`, текстуры, шлейфы, анимация | [visuals.md](visuals.md) |

## Ключевые исходники

- `rts/Sim/Projectiles/Projectile.h/.cpp` — база `CProjectile`.
- `rts/Sim/Projectiles/ProjectileHandler.h/.cpp` — реестр, обновление, коллизии (`CheckCollisions` → `CheckUnitFeatureCollisions` → `CheckShieldCollisions`/`CheckUnitCollisions`/`CheckFeatureCollisions`, `CheckGroundCollisions`).
- `rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp` — создание по `WeaponDef::projectileType` ([`#L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/WeaponProjectiles/WeaponProjectileFactory.cpp#L19)).
- `rts/Sim/Projectiles/ExplosionGenerator.cpp` — CEG и стандартные взрывы.
- `rts/Sim/Projectiles/ProjectileParams.h` — параметры создания.
- `rts/Game/GameHelper.cpp` — `CGameHelper::Explosion` (`#L251`).
- `rts/Lua/LuaSyncedCtrl.cpp` — `Spring.SpawnProjectile` (`#L7521`), `Spring.SpawnExplosion` (`#L7698`), `Spring.SpawnCEG` (`#L7773`).

## Связанные разделы

- [Оружие](../weapons/index.md) · [Урон и броня оружия](../weapons/damage-and-armor.md) · [Руководство по WeaponDef](../weapons/weapon-definition-guide.md)
- [Lua API: ProjectileParams](../lua-api/api-index/index.md) · [Synced API](../lua-api/synced-control/index.md)
