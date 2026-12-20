# Визуал снарядов

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`WeaponDef.cpp`, `ProjectileDrawer.cpp`, `WeaponProjectile.cpp`, `ExpGenSpawnable.cpp`, `LaserProjectile.cpp`, `BeamLaserProjectile.cpp`, `LargeBeamLaserProjectile.cpp`, `ExplosiveProjectile.cpp`, `FlameProjectile.cpp`, `MissileProjectile.cpp`, `StarburstProjectile.cpp`, `TorpedoProjectile.cpp`, `LightningProjectile.cpp`, `ExplosionGenerator.cpp`, `LuaObjectRendering.cpp`, `LuaHandleSynced.cpp`).

Визуальные теги `WeaponDef` (`WeaponDef.h` `Visuals`) не влияют на урон и коллизии (кроме размеров, используемых при отрисовке и предсказании видимости). Страница объясняет, какие теги за что отвечают, какие текстуры используются по умолчанию для каждого типа и как управлять видимостью и отрисовкой снарядов.

## Слои визуала

1. **3D-модель снаряда:** тег `model` (`WeaponDef::visuals.modelName`, загрузка `WeaponDef::LoadModel()`); если модель загружена, `CProjectileDrawer::DrawProjectileModel` рисует её в opaque/shadow-проходах, а собственный `Draw()` большинства классов сразу выходит при `model != nullptr`. `ProjectileParams.model` (`Spring.SpawnProjectile`) переопределяет модель экземпляра.
2. **2D-спрайты:** теги `texture1..4` / `textures.1..4` (последние — внешние имена; `ProjectileDrawer::LoadWeaponTextures` подставляет дефолтные атласные текстуры по `weaponType`, затем перекрывает их заданными именами), `rgbColor`/`rgbColor2`, `intensity` (альфа), `colormap` (градиент цвета по времени), `size` (радиус отрисовки), `animParams1..4` (флипбук: `x`, `y` — число кадров по осям, `z` — период анимации в кадрах; отрицательный `z` даёт пилообразное движение; см. `CExpGenSpawnable::UpdateAnimParamsImpl`), `thickness`/`coreThickness`/`duration` и т. п.
3. **Шлейфы и дым:** `smokeTrail`, `smokePeriod`, `smokeTime`, `smokeSize`, `smokeColor`, `smokeTrailCastShadow`; текстура шлейфа — `texture2`/`textures.2`. При `smokeTrail=true` классы `CMissileProjectile`, `CStarburstProjectile` (и `CPieceProjectile` при `PF_Smoke`+`PF_NoCEGTrail`) создают `CSmokeTrailProjectile` (`ProjectileDrawer.cpp`).
4. **CEG (Custom Explosion Generator):**
   - `cegTag` — имя **без префикса** (`WeaponDef.cpp`, «name, without prefixes, of a CEG to be emitted by the projectile each frame»). `ProjectileDrawer::LoadWeaponTextures` при непустом теге вызывает `explGenHandler.LoadCustomGeneratorID(cegTag)`, то есть сам добавляет `custom:` и сохраняет ID в `ptrailExplosionGeneratorID`. Пустой `cegTag` оставляет `ptrailExplosionGeneratorID = EXPGEN_ID_INVALID`. ID передаётся в `CWeaponProjectile::cegID` и используется для покадровых CEG-вызовов (`GenExplosion(cegID, ...)`) в `Update()` снарядов (EMG, Laser, Missile, Starburst, Torpedo, Flame и др.).
   - `explosionGenerator` — «имя **с префиксом**» (`WeaponDef.cpp`), сохраняется в `impactExplosionGeneratorID`; по умолчанию `EXPGEN_ID_STANDARD` (0). `ProjectileDrawer::LoadWeaponTextures` вызывает для непустой строки `LoadGeneratorID(tag)` без добавления префикса: чтобы получить custom-генератор, строка должна начинаться с `custom:`, иначе создаётся стандартный генератор (`CStdExplosionGenerator`).
   - `bounceExplosionGenerator` — аналогично имя с префиксом, `bounceExplosionGeneratorID` (по умолчанию `EXPGEN_ID_INVALID`); используется при отскоке в `CWeaponProjectile::UpdateGroundBounce()`.
   - Полное описание CEG и формата таблиц — [damage-explosions.md](damage-explosions.md).
5. **Скары/декали:** `explosionScar`, `scarDiameter`, `scarAlpha`, `scarGlow`, `scarTtl`, `scarGlowTtl`, `scarGlowColorMap`, `scarDotElimination`, `scarProjVector`, `scarColorTint`, `scarIndices` (`WeaponDef.cpp`); отрисовка декалей — вне темы страницы, см. разделы рендера.
6. **Камера:** в `CGameHelper::Explosion` при `luaUI != nullptr && weaponDef != nullptr` вызывается `luaUI->ShockFront(params.pos, weaponDef->cameraShake, damageAOE)` (третий аргумент — радиус `damageAOE`, вычисленный как `max(1, params.damageAreaOfEffect)`). `cameraShake` — тег `WeaponDef`, наследует fallback от `damage.default`, если не задан (`WeaponDef.cpp`).

## Текстуры и анимация по типам

Дефолты, устанавливаемые `ProjectileDrawer::LoadWeaponTextures`:

| Тип | Текстуры и визуал |
|---|---|
| `CExplosiveProjectile` (`Cannon`/`AircraftBomb`) | `texture1` по умолчанию `plasmatex` (атлас `plasma`); `CExplosiveProjectile::Draw` рисует `stages` (по умолчанию 5) квадов-стадий с `sizeDecay`, `alphaDecay`, `separation`, `noGap`; цвет берётся из `colormap` (`GetColor(col, curTime)`) либо `rgbColor` + `intensity`. Для `Cannon` значение `intensity` по умолчанию `0.2`, `size` — `2 + min(defDamage * 0.0025, damageAreaOfEffect * 0.1)` (`WeaponDef.cpp`, где `damageAreaOfEffect` уже радиус после `scaleValue(0.5f)`) |
| `CLaserProjectile` (`LaserCannon`) | `texture1` по умолчанию `laserfallofftex`, `texture2` — `laserendtex`; `textures.1` — основная текстура болта, `textures.2` — текстура концов (половина на каждый конец), `thickness`, `coreThickness`, `rgbColor`/`rgbColor2`; визуальная длина `maxLength = duration * speedf * GAME_SPEED`; при `camDist < lodDistance` рисуются скруглённые концы, иначе простая форма; `falloffRate`/`hardstop`/`intensity` управляют затуханием |
| `CBeamLaserProjectile` (обычный `BeamLaser`, `largeBeamLaser=false`) | `textures.1` — основная текстура луча (`laserfallofftex`), `textures.2` — текстуры концов (`laserendtex`), `textures.3` — вспышка/факел у начала (`beamlaserflaretex`); `thickness`, `coreThickness`, `laserFlareSize`, `beamDecay`. `textures.4` не используется |
| `CLargeBeamLaserProjectile` (`largeBeamLaser=true`) | `textures.1` — тайловая текстура луча (`largebeam`, параметры `tileLength`, `scrollSpeed`), `textures.2` — концы (`laserendtex`), `textures.3` — направленный выхлоп у дула (`muzzleside`, анимация `pulseSpeed`), `textures.4` — вспышка/факел (`beamlaserflaretex`); `thickness`, `coreThickness`, `laserFlareSize` |
| `CFlameProjectile` (`Flame`) | `texture1` по умолчанию `flametex`; если `colormap` не задан, `ProjectileDrawer` задаёт стандартный градиент; `Draw` рисует один квад с текущим цветом колормапа (`GetColor(col, curTime)`), размер растёт с `sizeGrowth` (`radius`), `duration` читается из `flameGfxTime` (по умолчанию 1.2) и задаёт `physLife` |
| `CMissileProjectile` (`MissileLauncher`) | `texture1` по умолчанию `missileflaretex` — спрайт-вспышка/факел ракеты (`CMissileProjectile::Draw` рисует его на `drawPos`), `texture2` — текстура дымного шлейфа (`missiletrailtex`), используемая `CSmokeTrailProjectile` при `smokeTrail=true` (`smokePeriod`, `smokeTime`, `smokeSize`, `smokeColor`, `smokeTrailCastShadow`); `castShadow`; `cegID` испускается в `Update()` |
| `CStarburstProjectile` (`StarburstLauncher`) | `texture1` — вспышка/факел (`sbflaretex`, engine flare в `Draw`), `texture2` — дымный шлейф (`sbtrailtex`), `texture3` — пламя выхлопа (`explotex`, используется в `Draw` по `wt3`); `smokeTrail` и `cegID` работают аналогично ракете; `castShadow` |
| `CTorpedoProjectile` (`TorpedoLauncher`) | если `model != nullptr`, `Draw()` сразу выходит (модель рисует `DrawProjectileModel`); иначе рисует жёстко заданные квады из `projectileDrawer->torpedotex` (атласная `torpedotexture`), теги `textures.1/2` для корпуса не используются; под водой (`pos.y < -2`) периодически создаёт `CBubbleProjectile`; `cegID` испускается в подводном режиме |
| `CEmgProjectile` (`EmgCannon`) | `texture1` по умолчанию `plasmatex`; `Draw` — один квад с `drawRadius = weaponDef->size`, цвет `rgbColor` умножается на `intensity` (затухает на `0.1`/кадр после `ttl <= 0`) |
| `CLightningProjectile` (`LightningCannon`) | `texture1` по умолчанию `laserfallofftex`; `Draw` строит ломаную из сегментов-квадов с `texture1`, цвет `rgbColor`, ширина `thickness`, случайные смещения; длительность `beamTTL` |
| `CFireBallProjectile` (`DGun`) | дефолтная текстура `plasmatex`, но `Draw` жёстко использует `projectileDrawer->explotex` и `dguntex`, а также искры; теги `textures.*` для DGun не используются |
| `CPieceProjectile` | рисуется `DrawProjectileModel` по модели части (`omp`), с учётом `PF_Recursive` (рекурсивная отрисовка части) либо `bposeTransform` без трансляции; `spinAngle`/`spinSpeed`/`spinVec` вращают обломок; `PF_Smoke` (только при установленном `PF_NoCEGTrail` в `Collision`) создаёт `CSmokeTrailProjectile`; `PF_Fire` обновляет огненный след; `PF_NoCEGTrail` отключает CEG-шлейф и ранний выход в `Update` |

## Общие поля `CExpGenSpawnable` для CEG

`CExpGenSpawnable::GetMemberInfo` (`ExpGenSpawnable.cpp`) и `CProjectile::GetMemberInfo` (`Projectile.cpp`) регистрируют поля, которые можно задавать в `properties` CEG-спавнов:

- `CExpGenSpawnable`: `pos` (float3), `speed` (float4), `useAirLos`, `alwaysVisible`, `rotParams` (float3), `animParams1..4` (float3);
- `CProjectile`: `castShadow` (bool), `dir` (float3), `drawOrder` (int).

`rotParams` (`speed, accel, startRot`) пересчитывается в `UpdateRotation()`; `animParams*` — в `UpdateAnimParamsImpl()`. `dir` в `ParseExplosionCode` имеет специальное значение `"dir"`: оно копирует вектор направления взрыва (`OP_DIR`) и допустимо только для float3-полей (например, `emitVector = dir`). Подробности выражений и формата — [damage-explosions.md](damage-explosions.md).

## Видимость и управление отрисовкой

- `Spring.SetProjectileAlwaysVisible(projectileID, bool)` выставляет `CProjectile::alwaysVisible` (`worldObject->alwaysVisible`), `Spring.SetProjectileUseAirLos(projectileID, bool)` — `useAirLos`. В `CLosHandler::InLos(const CWorldObject*, allyTeam)` (`LosHandler.h`) `alwaysVisible` (или `globalLOS[allyTeam]`) сразу даёт `true`; при `useAirLos=true` видимость проверяется через воздушный LOS в `pos` и `pos + speed`, иначе — обычный LOS. `CProjectileDrawer::CanDrawProjectile` разрешает отрисовку при `spectatingFullView`, союзном альянсе или `losHandler->InLos(pro, myAllyTeam)`.
- `Spring.SetProjectileCEG(projectileID, nameOrID)` (только `weapon`/`piece`): строка — имя custom CEG **без префикса** (`LoadCustomGeneratorID` → `custom:<name>`), число — готовый ID; функция возвращает вычисленный `cegID` и применяет его, только если `explGenHandler.GetGenerator(cegID) != nullptr`. Присваивается `CProjectile::cegID` (используется далее в `GenExplosion`).
- **`UnsyncedCallins:DrawProjectile(projectileID, drawMode) -> suppressEngineDraw`** помечен `@deprecated`. Он вызывается движком только из `CProjectileDrawer::DrawProjectileModel` — то есть только для `weapon`/`piece`-снарядов с загруженной 3D-моделью (`p->model != nullptr`) и только когда включён флаг `luaDraw`; для 2D-спрайтов (без модели) `Draw()` классов рисует геометрию без вызова `DrawProjectile`.
- Включить/выключить `luaDraw` можно через `Spring.UnitRendering.SetProjectileLuaDraw(projectileID, bool)` (та же функция зарегистрирована в `Spring.FeatureRendering`, см. `LuaRules.cpp`, `LuaObjectRendering.cpp`).
- Для `weapon`-снаряда при `!p->luaDraw || !eventHandler.DrawProjectile(p)` рисуется модель движком; при `luaDraw=true` и `DrawProjectile`, вернувшем `true`, движковый `DrawStatic()` пропускается. Для `piece`-снаряда при `luaDraw && DrawProjectile(...)` возврат `true` также пропускает движковую отрисовку части.
- Глобального `gl.Projectile` API нет; для собственной геометрии используйте `gl.*` примитивы/`gl.DrawListAtUnit` и т. п.
- Видимость CEG-взрывов: `CExplosionGeneratorHandler::PredictExplosionVisible(weaponDef, params, allyTeamID)` (`ExplosionGenerator.cpp`) возвращает `true` при `spectatingFullView`, `AllAccessTeam` (внутренний `CEventClient::AllAccessTeam`), `weaponDef->visuals.alwaysVisible`, для custom-генератора — при наличии в его спавнах флага `alwaysvisible` (через `CommonVisibleFlags`) или при выполнении LOS-условия по флагам высоты/типа цели (`air`, `ground`, `water`, `underwater`); иначе требуется `InLos`/`InAirLos` для указанного `allyTeamID`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Снаряд невидим без модели | `intensity = 0` делает спрайт полностью невидимым; или `texture1` не найден | Задать `intensity > 0`, проверить имя текстуры в атласе |
| Цвет снаряда не меняется | Для луча используется `rgbColor`/`rgbColor2`, а для `DGun`/`TorpedoLauncher` текстуры жёстко заданы | Учитывать таблицу по типам; для DGun цвета/текстуры не настраиваются |
| `cegTag` не создаёт шлейф | Указан префикс `custom:` (движок добавляет его сам) или CEG не загружен | Писать имя без префикса; проверить лог CEG |
| `explosionGenerator` не даёт custom-эффекта | Указано имя без `custom:` | Писать `"custom:my_effect"` |
| Камера не трясётся | `cameraShake` не задан и fallback `damage.default` равен 0 | Задать `cameraShake` явно |
| `DrawProjectile` не вызывается | Снаряд без 3D-модели, `luaDraw` выключен или снаряд не `weapon`/`piece` | Задать `model`, включить `Spring.UnitRendering.SetProjectileLuaDraw(projID, true)` |
| Снаряд виден сквозь туман | `useAirLos`/`alwaysVisible` настроены неверно, либо у `WeaponDef` `alwaysVisible` | Проверить `Spring.SetProjectileAlwaysVisible`/`SetProjectileUseAirLos` и теги `alwaysVisible`/`useAirLos` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `ProjectileDrawer::LoadWeaponTextures` подставляет дефолтные атласные текстуры по `weaponType`, затем применяет `texture1..4`/`textures.1..4`; при непустом `cegTag` вызывает `LoadCustomGeneratorID`, для `explosionGenerator` — `LoadGeneratorID(tag)` без префикса; `bounceExplosionGenerator` — `LoadGeneratorID(tag)`.
    - `CWeaponProjectile::Draw` и наследники (`LaserProjectile`, `BeamLaserProjectile`, `LargeBeamLaserProjectile`, `ExplosiveProjectile`, `FlameProjectile`, `MissileProjectile`, `StarburstProjectile`, `TorpedoProjectile`, `LightningProjectile`, `EmgProjectile`, `FireBallProjectile`) используют `visuals.*` и жёстко заданные текстуры (`explotex`/`dguntex` у DGun, `torpedotex` у Torpedo).
    - `CProjectileDrawer::DrawProjectileModel` (`ProjectileDrawer.cpp#L1125`, `#L1143`) — вызов `eventHandler.DrawProjectile(p)` при `luaDraw`; `CUnsyncedLuaHandle::DrawProjectile` (`LuaHandleSynced.cpp#L324`) возвращает boolean `suppressEngineDraw`.
    - `LuaObjectRendering.cpp#L693-L705`, `LuaRules.cpp#L95-L102` — регистрация `SetProjectileLuaDraw`.
    - `CExplosionGeneratorHandler::PredictExplosionVisible` (`ExplosionGenerator.cpp#L393-L430`), `CLosHandler::InLos` (`LosHandler.h#L220`), `CProjectileDrawer::CanDrawProjectile`.
    - `WeaponDef.cpp#L235-L270` — скары/декали и `cameraShake`; `WeaponDef.cpp#L282-L283` — `cegTag`/`explosionGenerator`; `WeaponDef.cpp#L437-L443` — `size`/`intensity` для `Cannon`; `ExpGenSpawnable.cpp#L116-L138` / `Projectile.cpp#L218-L232` — `GetMemberInfo`.

??? info "Источники и проверка достоверности"
    - [`WeaponDef.cpp:235-270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L235-L270) — скары/декали и `cameraShake`; [`WeaponDef.cpp:282-283`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L282-L283) — `cegTag`/`explosionGenerator`; [`WeaponDef.cpp:437-443`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L437-L443) — `size`/`intensity` для `Cannon`.
    - [`ProjectileDrawer.cpp:1125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.cpp#L1125) — `DrawProjectile`; [`Projectile.cpp:218-232`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/Projectile.cpp#L218-L232) — `GetMemberInfo`; [`ExpGenSpawnable.cpp:116-138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExpGenSpawnable.cpp#L116-L138) — поля CEG-спавнов; [`ExplosionGenerator.cpp:393-430`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.cpp#L393-L430) — `PredictExplosionVisible`.
    - [`LosHandler.h:220`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L220) — `InLos`; [`LuaHandleSynced.cpp:324`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L324) — call-in `DrawProjectile`; [`LuaObjectRendering.cpp:693-705`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaObjectRendering.cpp#L693-L705) и [`LuaRules.cpp:95-102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L95-L102) — регистрация `SetProjectileLuaDraw`.
    - Статус: `VERIFIED_SOURCE`.

## Связанные материалы

- [Снаряды: как WeaponDef определяет снаряд](index.md) · [Классы снарядов](projectile-classes.md) · [Взрывы и CEG](damage-explosions.md)
- [Пользовательские снаряды](custom-projectiles.md) · [Жизненный цикл снаряда](lifecycle.md) · [Перехват и щиты](interceptors.md)
- [Как составить WeaponDef](../weapons/weapon-definition-guide.md) · [Справочник WeaponDefs](../definitions/weapondefs/reference.md)

## Следующий шаг

Переходите к [Features](../features/index.md) — статическим объектам мира: камням, деревьям, геотермальным источникам и обломкам.
