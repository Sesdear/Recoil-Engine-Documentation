# Оружие (WeaponDef и CWeapon)

**Статус:** `VERIFIED_SOURCE` (`WeaponDef.h/.cpp`, `WeaponDefHandler.cpp`, `WeaponLoader.cpp`, `Weapon.h/.cpp`). Сгенерированный перечень 182 тегов — в [`../definitions/weapondefs/reference.md`](../definitions/weapondefs/reference.md) и `inventory/weapondefs.json` (данные `--list-def-tags` рантайма `2026.11.11` помечены `VERIFIED_RUNTIME`).

Оружие в Recoil Engine состоит из трёх слоёв:

1. **`WeaponDef`** (`rts/Sim/Weapons/WeaponDef.h`) — описание, загруженное из `gamedata/weapondefs.lua`/`weapondefs_post.lua`; формируется из `WeaponDefs[name]` в `WeaponDef::WeaponDef(const LuaTable&, name, id)` ([`WeaponDef.cpp#L317`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L317)). Содержит 130 полей Lua-прокси и 182 входных тега (`inventory/weapondefs.json`).
2. **`CWeapon`** или подкласс (`CCannon`, `CLaserCannon`, `CBeamLaser`, `CMissileLauncher`, `CTorpedoLauncher`, `CStarburstLauncher`, `CBombDropper`, `CFlameThrower`, `CLightningCannon`, `CMeleeWeapon`, `CDGunWeapon`, `CEmgCannon`, `CRifle`, `CPlasmaRepulser`, `CNoWeapon`) — экземпляр на юните, создаётся `CWeaponLoader::LoadWeapons`/`InitWeapon` ([`WeaponLoader.cpp#L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponLoader.cpp#L52)). Владелец может иметь до `MAX_WEAPONS_PER_UNIT = 32` оружий; в Lua индексация **1-based** (`LUA_WEAPON_BASE_INDEX = 1`, `LuaConfig.h`).
3. **Снаряд** (`CWeaponProjectile`-подкласс) — создаётся `WeaponProjectileFactory::LoadProjectile` по `WeaponDef::projectileType`; см. [projectiles/index.md](../projectiles/index.md).

## Карта раздела

| Тема | Страница |
|---|---|
| Реальные типы оружия, классы, снаряды | [weapon-types.md](weapon-types.md) |
| Выбор цели, наведение, `AimWeapon`, упреждение | [targeting-and-aiming.md](targeting-and-aiming.md) |
| Урон, броня, AoE, динамический урон, паралич | [damage-and-armor.md](damage-and-armor.md) |
| Перезарядка, очереди/бурст, точность, stockpile | [reload-burst-accuracy.md](reload-burst-accuracy.md) |
| Перехватчики и щиты | [interceptors-and-shields.md](interceptors-and-shields.md) |
| Скриптовая и Lua-логика оружия | [custom-logic.md](custom-logic.md) |
| Как составить `WeaponDef` | [weapon-definition-guide.md](weapon-definition-guide.md) |
| Примеры конфигураций | [examples.md](examples.md) |

## Загрузка определений

`gamedata/defs.lua` → `weaponDefs` ([`defs.lua#L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs.lua#L41)). `gamedata/weapondefs.lua`:

1. `gamedata/weapondefs_pre.lua` (если есть);
2. `weapons/*.tdf` — TDF-файлы, имя оружия задаётся секцией;
3. `weapons/*.lua` — возвращают `{ [name] = weaponDef }` и перекрывают TDF;
4. `gamedata/weapondefs_post.lua` — обрабатывает встроенные `ud.weapondefs` (получают имена `<unitName>_<wdName>`), legacy-теги и `BackwardCompability` (например, определяет `weaponType` по старым `rendertype`/`dropped`/`vlaunch`/`beamlaser`; переименовывает `LightingCannon` → `LightningCannon`; преобразует reload/burst для старых бомб; удаляет legacy-ключи).

`CWeaponDefHandler::Init` ([`WeaponDefHandler.cpp#L21`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDefHandler.cpp#L21)) создаёт `WeaponDef` для каждого ключа и заполняет `weaponDefIDs`. `NOWEAPON` (имя `noweapon`, регистронезависимо) помечается `isNulled=true` и даёт `CNoWeapon` ([`WeaponDef.cpp#L569`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L569)). После загрузки неизвестные теги репортятся `WeaponDefs.ReportUnknownTags` (см. `DefinitionTag.cpp`).

## Жизненный цикл `CWeapon`

`CWeapon::Init` ([`Weapon.cpp#L1248`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1248)): находит piece'ы `QueryWeapon`/`AimFromWeapon`, вызывает `UpdateWeaponVectors`, регистрирует перехватчик в `interceptHandler`, при `stockpile` — `AddStockpileWeapon`, при `isShield` — назначает `owner->shieldWeapon` (выбирается самый большой радиус).

Каждый кадр `CUnitHandler::UpdateUnitWeapons` → `CUnit::UpdateWeapons` → `CWeapon::Update`:

1. Если нет цели и нет `salvoLeft`/`stockpile` — выход.
2. `fastAutoRetargeting` — немедленный ретаргет при смерти цели; `UpdateInterceptTarget` для перехватчиков; обновление `currentTargetPos` (с упреждением); `UpdateStockpile`; `UpdateAim` (скрипт `AimWeapon`, если пора); `UpdateFire` (проверка `CanFire`, `TryTarget`, ресурсов, `BlockShot`, списание ресурсов, установка `reloadStatus`, `salvoLeft`, `salvoWindup`, `FireWeapon`); `UpdateSalvo` (выстрелы внутри очереди, `Shot`, `Fire`, `EndBurst`).
3. Раз в `UNIT_SLOWUPDATE_RATE` (15 кадров) `CWeapon::SlowUpdate` обновляет ошибку наведения, векторы, вызывает `HoldIfTargetInvalid`, копирует цель `slavedTo` или владельца, ищет новую цель (`AutoTarget`) или обновляет перехват; `predictSpeedMod` зависит от опыта (`Weapon.cpp#L793-L827`).

## Ключевые соглашения

- `range` — максимальная дистанция наведения (элмо); `GetRange2D(boost, ydiff)`/`GetShapedWeaponRange` учитывают `heightmod`, `cylinderTargeting`, `targetBorder`.
- `reloadTime` (сек), `burst` (выстрелов), `burstRate` (сек между выстрелами), `windup` (сек задержки перед первым выстрелом), `projectiles` (снарядов за выстрел).
- `accuracy`/`sprayAngle`/`movingAccuracy`/`targetMoveError` — **неточность**, не точность; углы задаются в 16-битных единицах (65536 = 2π); `accuracy`/`sprayAngle` преобразуются `sin(x * π / 0xafff)` ([`WeaponDef.cpp#L129-L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L129)). См. [reload-burst-accuracy.md](reload-burst-accuracy.md).
- `turret` (`WeaponDef`) и `onlyForward`: если `turret=false` и тип не `StarburstLauncher`, оружие стреляет только вперёд/в конус `tolerance` (`maxAngle`); если `turret=true`, наводится в пределах `maxAngleDif`/`mainDir` из таблицы оружия юнита (`UnitDefWeapon`).
- Скриптовые callin'ы (`AimWeapon`, `FireWeapon`, `EndBurst`, `Shot`, `QueryWeapon`, `AimFromWeapon`, `BlockShot`, `TargetWeight`, `AimShield`) — см. [custom-logic.md](custom-logic.md) и [animations/events-callins.md](../animations/events-callins.md).

## Связанные разделы

- [Снаряды](../projectiles/index.md) · [Анимации оружия](../animations/events-callins.md) · [Юниты](../units/index.md)
- [Определения WeaponDef](../definitions/weapondefs/index.md) · [Сгенерированный reference](../definitions/weapondefs/reference.md)
