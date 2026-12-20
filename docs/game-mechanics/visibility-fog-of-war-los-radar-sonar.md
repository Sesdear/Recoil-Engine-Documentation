# Видимость: туман войны, LOS, радар, сонар, джаммеры

Страница описывает систему видимости Recoil Engine `2026.11.11`: прямую видимость (LOS), воздушную видимость (airLOS), радар, сонар, джаммеры, сейсмику, биты `losStatus`, настройки `modrules.lua` секций `sensors` и `featureLOS`, а также Lua API и call-in'ы для чтения и синхронного изменения видимости. Практические таблицы и примеры идут первыми, C++-устройство `CLosHandler` и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описаны `CLosHandler`, `ILosType`, `CLosMap`, `CUnit::losStatus`, `CUnit::SetLosStatus`/`CalcLosStatus`, `modrules.lua` секции `sensors`/`featureLOS`, связанные Lua API и Callins. Маскировка (`cloak`) и её взаимодействие с LOS разобраны отдельно в [cloaking-detection.md](cloaking-detection.md).

## Что это такое

В Recoil Engine нет одной общей «fog of war»-сущности. Видимость — это набор независимых карт `CLosMap` по каждому `AllyTeam` и типу сенсора ([`LosHandler.h#L85-L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L85-L135), `VERIFIED_SOURCE`):

| `ILosType::LosType` | Карта | Источник радиуса | Назначение |
|---|---|---|---|
| `LOS_TYPE_LOS` | `los` | `losRadius` (`sightDistance`) | Прямая видимость с учётом рельефа/высоты |
| `LOS_TYPE_AIRLOS` | `airLos` | `airLosRadius` (`airSightDistance`) | «Воздушная» видимость (для самолётов/`useAirLos`) |
| `LOS_TYPE_RADAR` | `radar` | `radarRadius` (`radarDistance`) | Радар по поверхности |
| `LOS_TYPE_SONAR` | `sonar` | `sonarRadius` (`sonarDistance`) | Сонар под водой |
| `LOS_TYPE_JAMMER` | `jammer` | `jammerRadius` (`radarDistanceJam`) | Подавление радара |
| `LOS_TYPE_SEISMIC` | `seismic` | `seismicRadius` (`seismicDistance`) | Сейсмические пинги |
| `LOS_TYPE_SONAR_JAMMER` | `sonarJammer` | `sonarJamRadius` (`sonarDistanceJam`) | Подавление сонара |

```mermaid
flowchart LR
    U["CUnit (UnitDef radii)"] -->|"losRadius / airLosRadius"| LOS["los / airLos maps"]
    U -->|"radarRadius"| RAD["radar map"]
    U -->|"sonarRadius"| SON["sonar map"]
    U -->|"jammerRadius"| JAM["jammer map"]
    U -->|"sonarJamRadius"| SJ["sonarJammer map"]
    U -->|"seismicRadius"| SEI["seismic map"]
    LOS --> LC["CLosMap[allyTeam]<br/>refcount квадратов"]
    RAD --> LC
    SON --> LC
    JAM --> LC
    SJ --> LC
    SEI --> LC
    LC --> Q["CLosHandler::InLos / InAirLos / InRadar"]
    Q --> LS["CUnit::CalcLosStatus → losStatus[allyTeam]"]
    LS --> EV["Callins: UnitEnteredLos/LeftLos,<br/>UnitEnteredRadar/LeftRadar"]
```

> **Важно:** `Game.mapDamage` — это **включённость деформации рельефа**, а не туман войны/LOS ([`LuaConstGame.cpp#L84-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L84-L85), `VERIFIED_SOURCE`). Не путайте.

## Правила видимости юнитов

### `CLosHandler::InLos(unit, allyTeam)`

Порядок проверок ([`LosHandler.cpp#L870-L905`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L870-L905), `VERIFIED_SOURCE`):

1. **Маскировка проверяется до всего остального.** Если `unit->isCloaked && unit->allyteam != allyTeam` → `false`; исключение — `modInfo.alwaysVisibleOverridesCloaked == true && unit->alwaysVisible`, тогда `true`. Даже `globalLOS` не раскрывает замаскированного врага ([`LosHandler.cpp#L879-L893`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L879-L893), `VERIFIED_SOURCE`).
2. `unit->alwaysVisible` (если не перекрыт маскировкой) → `true`.
3. `globalLOS[allyTeam]` → `true`.
4. `unit->useAirLos` → проверка `InAirLos` в текущей позиции и в позиции со скоростью (`pos + speed`), чтобы быстро летящие объекты не исчезали.
5. Если `modInfo.requireSonarUnderWater` и `unit->IsUnderWater()` → нужен `InRadar(unit, allyTeam)` (сонар), иначе `false`: подводную цель нельзя увидеть одной лишь прямой видимостью без активного сонара/радара ([`LosHandler.cpp#L898-L902`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L898-L902), `VERIFIED_SOURCE`).
6. Иначе `los.InSight` в текущей позиции или `pos + speed`.

`InAirLos(unit, allyTeam)` устроен аналогично, но проверяет `airLos.InSight` и не учитывает `useAirLos` (он сам и есть airLOS) ([`LosHandler.cpp#L908-L939`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L908-L939), `VERIFIED_SOURCE`).

### `CLosHandler::InRadar(unit, allyTeam)`

1. Если юнит **в воде (`IsInWater()`)** — проверяется сонар: `(!sonarStealth || beingBuilt) && sonar.InSight(pos, allyTeam) && !InSonarJammer(unit, allyTeam)` ([`LosHandler.cpp#L959-L964`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L959-L964), `VERIFIED_SOURCE`).
2. Если юнит **под водой (`IsUnderWater()`)** и не найден сонаром — `false` (радар по поверхности его не видит) ([`LosHandler.cpp#L966-L968`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L966-L968), `VERIFIED_SOURCE`).
3. `unit->stealth && !unit->beingBuilt` → `false` (радар-невидимость; недостраиваемое здание/юнит ещё видно радару до завершения).
4. Иначе `radar.InSight(pos, allyTeam) && !InJammer(unit, allyTeam)` ([`LosHandler.cpp#L970-L975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L970-L975), `VERIFIED_SOURCE`).

> **Нюанс `beingBuilt`:** `stealth` и `sonarStealth` **не скрывают** юнит, пока он строится (`beingBuilt == true`). Это позволяет врагу видеть нанофрейм стелс-здания/юнита.
>
> **Нюанс джаммеров:** `InJammer(unit, allyTeam)` возвращает `false`, если `allyTeam == unit->allyteam`; иначе при `separateJammers == true` смотрит карту `jammer` по `unit->allyteam`, а при `false` — по индексу `0` (общая карта). В коде оставлен комментарий о необходимости обработать внутриигровые альянсы ([`LosHandler.cpp#L987-L997`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L987-L997), `VERIFIED_SOURCE`). Аналогично `InSonarJammer` использует `unit->allyteam` при `separateJammers == true`.

### `InRadar(pos, allyTeam)` для точки

- Для точки с `pos.y < 0` — только `sonar` (и при `!separateJammers` дополнительно проверяется общий `sonarJammer` на индексе `0`).
- Для поверхности — `radar` (и при `!separateJammers` — общий `jammer` на индексе `0`) ([`LosHandler.cpp#L942-L951`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L942-L951), `VERIFIED_SOURCE`). Для мировых объектов и позиций отдельные джаммеры применяются иначе, чем для юнитов (см. `InLos(const CWorldObject*)` в [`LosHandler.h#L214-L235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L214-L235), `VERIFIED_SOURCE`).

### `CUnit::losStatus` и события

Каждый `CUnit` хранит `losStatus[allyTeam]` (битовая маска, `unsigned short`):

| Бит | Константа | Смысл |
|---|---|---|
| 1 | `LOS_INLOS` | Сейчас в прямой видимости |
| 2 | `LOS_INRADAR` | Сейчас в радаре/сонаре |
| 4 | `LOS_PREVLOS` | Был в LOS ранее |
| 8 | `LOS_CONTRADAR` | Непрерывно в радаре с последнего LOS |
| старшие биты | `LOS_MASK_SHIFT` | Маска запрета обновлений движком (`SetUnitLosMask`) |

`CUnit::CalcLosStatus` ([`Unit.cpp#L1005-L1026`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1005-L1026), `VERIFIED_SOURCE`):

- если `InLos(this, at)` → выставляет `INLOS | INRADAR | PREVLOS | CONTRADAR`;
- иначе если `InRadar(this, at)` → выставляет `INRADAR`, сбрасывает `INLOS`;
- иначе сбрасывает `INLOS | INRADAR | CONTRADAR` (но `PREVLOS` остаётся — «память» о типе здания/юнита).

`CUnit::SetLosStatus` вызывает `Callins:UnitEnteredLos(unitID, unitDefID, unitTeam, allyTeam)`, `UnitLeftLos`, `UnitEnteredRadar`, `UnitLeftRadar`, а также уведомляет внешние AI (`eoh->UnitEnteredLos` и т. д.). Для `Left*` бит очищается **до** вызова, для `Entered*` — состояние уже содержит новый бит ([`Unit.cpp#L958-L1002`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L958-L1002), `VERIFIED_SOURCE`).

### Сейсмика

- `seismicRadius` (`seismicDistance`) — радиус сейсмического сенсора; `seismicSignature` (`seismicSignature`) — сила пинга. Если `seismicSignature` не задан (`-1`), `UnitDef` вычисляет его как `sqrt(mass / 100)` для наземных **Tank** и **KBot** (по категориям), иначе `0` ([`UnitDef.cpp#L490-L491`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L490-L491), [`UnitDef.cpp#L627-L636`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L627-L636), `VERIFIED_SOURCE`).
- `CUnit::SlowUpdate` вызывает `DoSeismicPing(seismicSignature)` (при движении/активности); если пинг `> 0`, для каждого альянса, в чьём `seismic`-покрытии находится юнит, генерируется пинг с **радарной ошибкой позиции** (`pos + rndVec * radarErrorSize`) и вызывается `Callins:UnitSeismicPing(x, y, z, strength [, allyTeam, unitID, unitDefID])` ([`Unit.cpp#L1189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1189), [`Unit.cpp#L1560-L1595`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1560-L1595), [`LuaHandle.cpp#L1588-L1625`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1588-L1625), `VERIFIED_SOURCE`). Дополнительные 3 аргумента (`allyTeam, unitID, unitDefID`) передаются только при `FullRead`; и пинг не вызывается для альянса, у которого юнит уже в `LOS_INLOS`.
- Сейсмика не даёт постоянного радарного контакта: это событие/визуальный маркер (`CSeismicGroundFlash`), а не бит `INRADAR` в `CalcLosStatus`.
- `Spring.AddUnitSeismicPing(unitID, strength?)` позволяет вручную инициировать пинг ([`LuaSyncedCtrl.cpp#L4540-L4565`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4540-L4565), `VERIFIED_SOURCE`); `SetUnitSeismicSignature`/`GetUnitSeismicSignature` меняют/читают подпись.

## Настройки `modrules.lua`

Секция `sensors` и `featureLOS` ([`ModInfo.cpp#L112-L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L112-L130), [`ModInfo.cpp#L369-L386`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L369-L386), [`ModInfo.cpp#L411-L413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L411-L413), `VERIFIED_SOURCE`):

| Ключ | Поле `ModInfo` | Default | Влияние |
|---|---|---|---|
| `sensors.requireSonarUnderWater` | `requireSonarUnderWater` | `true` | Подводные юниты не видны без активного сонара/радара |
| `sensors.alwaysVisibleOverridesCloaked` | `alwaysVisibleOverridesCloaked` | `false` | `alwaysVisible` перекрывает `cloak` |
| `sensors.decloakRequiresLineOfSight` | `decloakRequiresLineOfSight` | `false` | Учитывать ли линию видимости при поиске врага в `decloakDistance` (`GetClosestEnemyUnitNoLosTest`) |
| `sensors.separateJammers` | `separateJammers` | `true` | Раздельные карты джаммеров по альянсам; иначе общая карта `0` |
| `sensors.los.losMipLevel` | `losMipLevel` | `1` | Разрешение карты LOS (mip) |
| `sensors.los.airMipLevel` | `airMipLevel` | `1` | Разрешение airLOS |
| `sensors.los.radarMipLevel` | `radarMipLevel` | `2` | Разрешение карт радара/сонара/джаммера/сейсмики |
| `featureLOS.featureVisibility` | `featureVisibility` | `FEATURELOS_ALL` (3) | Видимость фич: `NONE=0`, `GAIAONLY=1`, `GAIAALLIED=2`, `ALL=3`; clamp `[0,3]` |

`featureVisibility` влияет на `CFeature::IsVisibleTo` ([`Feature.cpp#L135-L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L135-L158), `VERIFIED_SOURCE`):

- `FEATURELOS_NONE`: фича видна только в `losHandler->InLos(pos, allyTeam)`;
- `FEATURELOS_GAIAONLY`: фичи Gaia (`allyteam == GaiaAllyTeamID`) видны всегда, остальные — по LOS;
- `FEATURELOS_GAIAALLIED`: Gaia-фичи и свои (`allyteam == argAllyTeam`) видны всегда, остальные — по LOS;
- `FEATURELOS_ALL`: все фичи видны всегда (default).

## Lua API видимости

### Чтение

| Функция | Возврат / поведение | Источник | Статус |
|---|---|---|---|
| `Spring.GetUnitLosState(unitID [, allyTeamID, raw])` | Если `raw` истинно — битовая маска; иначе таблица `{los=..., radar=..., typed=...}`. Для `FullRead` без `allyTeamID` — все биты; для не-FullRead маска урезается до `INLOS|INRADAR` и `prev`-битов | [`LuaSyncedRead.cpp#L8546-L8600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8546-L8600) | `VERIFIED_SOURCE` |
| `Spring.GetPositionLosState(x, y, z [, allyTeamID])` | 4 boolean: `inLosOrRadar, inLos, inRadar, inJammer` | [`LuaSyncedRead.cpp#L8429-L8464`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8429-L8464) | `VERIFIED_SOURCE` |
| `Spring.IsPosInLos(x,y,z [, allyTeamID])` / `IsPosInRadar` / `IsPosInAirLos` | boolean | [`LuaSyncedRead.cpp#L8467-L8540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8467-L8540) | `VERIFIED_SOURCE` |
| `Spring.IsUnitInLos` / `IsUnitInAirLos` / `IsUnitInRadar` / `IsUnitInJammer` | boolean; последний требует корректный `allyTeamID` | [`LuaSyncedRead.cpp#L8605-L8695`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8605-L8695) | `VERIFIED_SOURCE` |
| `Spring.GetGlobalLos(allyTeamID)` | `globalLOS[allyTeamID]` | [`LuaSyncedRead.cpp#L848-L860`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L848-L860) | `VERIFIED_SOURCE` |
| `Spring.GetUnitSensorRadius(unitID, type)` | `"los"`, `"airLos"`, `"radar"`, `"sonar"`, `"seismic"`, `"radarJammer"`, `"sonarJammer"` | [`LuaSyncedRead.cpp#L3935-L3975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3935-L3975) | `VERIFIED_SOURCE` |
| `Spring.GetRadarErrorParams(allyTeamID)` / `GetUnitPosErrorParams(unitID)` | Параметры ошибки радара/позиции | [`LuaSyncedRead.cpp#L9530-L9557`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9530-L9557), [`LuaSyncedRead.cpp#L3978-L4015`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L3978-L4015) | `VERIFIED_SOURCE` |
| `Game.ghostedBuildings` | Флаг из `ModOptions.GhostedBuildings` (default `1`/`true`); включён ли ghost-режим зданий | [`LuaConstGame.cpp#L63-L64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L63-L64), [`GameSetup.cpp#L639`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L639) | `VERIFIED_SOURCE` |

### Запись (synced)

| Функция | Поведение | Источник | Статус |
|---|---|---|---|
| `Spring.SetUnitLosMask(unitID, allyTeam, mask \| table)` | Задаёт маску «не обновлять движком» (старшие биты); таблица с ключами `los`, `radar`, `prevLos`, `contRadar`; сразу пересчитывает состояние | [`LuaSyncedCtrl.cpp#L2910-L2960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2910-L2960) | `VERIFIED_SOURCE` |
| `Spring.SetUnitLosState(unitID, allyTeam, state \| table)` | Принудительно задаёт младшие биты состояния (без маски движок их перезапишет в следующем обновлении) | [`LuaSyncedCtrl.cpp#L2962-L3003`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2962-L3003) | `VERIFIED_SOURCE` |
| `Spring.SetGlobalLos(allyTeamID, bool)` | Включает/выключает глобальную LOS для альянса (не раскрывает `cloaked`!) | [`LuaSyncedCtrl.cpp#L1030-L1046`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1030-L1046) | `VERIFIED_SOURCE` |
| `Spring.SetUnitSensorRadius(unitID, type, radius)` | Меняет радиус сенсора (clamp `0..MAX_UNIT_SENSOR_RADIUS`), возвращает новый радиус | [`LuaSyncedCtrl.cpp#L3964-L4009`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3964-L4009) | `VERIFIED_SOURCE` |
| `Spring.SetUnitStealth(unitID, bool)` / `SetUnitSonarStealth(unitID, bool)` | Радарная/сонарная скрытность | [`LuaSyncedCtrl.cpp#L3054-L3087`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3054-L3087) | `VERIFIED_SOURCE` |
| `Spring.SetUnitAlwaysVisible(unitID, bool)` / `SetUnitUseAirLos(unitID, bool)` | Глобальная видимость/использование airLOS | [`LuaSyncedCtrl.cpp#L3169-L3191`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3169-L3191) | `VERIFIED_SOURCE` |
| `Spring.SetUnitLeavesGhost(unitID, bool [, leaveDeadGhost])` | Разрешает/запрещает ghost-метку здания; работает только при `gameSetup->ghostedBuildings` | [`LuaSyncedCtrl.cpp#L3105-L3125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3105-L3125) | `VERIFIED_SOURCE` |
| `Spring.SetUnitSeismicSignature(unitID, sig)` | Меняет сейсмическую подпись | [`LuaSyncedCtrl.cpp#L3089-L3103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3089-L3103) | `VERIFIED_SOURCE` |
| `Spring.SetRadarErrorParams(allyTeamID, errorSize [, baseErrorSize, baseErrorMult])` | Ошибка радарных отметок | [`LuaSyncedCtrl.cpp#L7891-L7925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7891-L7925) | `VERIFIED_SOURCE` |
| `Spring.SetUnitPosErrorParams(unitID, errorSize [, ...])` | Ошибка позиции юнита для радара | [`LuaSyncedCtrl.cpp#L4019-L4055`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4019-L4055) | `VERIFIED_SOURCE` |
| `Spring.SetFeatureAlwaysVisible` / `SetFeatureUseAirLos` / `SetProjectileUseAirLos` | Аналогично для фич/снарядов | `LuaSyncedCtrl.cpp` (см. `inventory/lua-api.json`) | `VERIFIED_SOURCE` |
| `Spring.AddUnitSeismicPing(unitID [, strength])` | Ручной сейсмический пинг | [`LuaSyncedCtrl.cpp#L4540-L4565`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4540-L4565) | `VERIFIED_SOURCE` |

### Callins

| Call-in | Аргументы | Когда вызывается |
|---|---|---|
| `UnitEnteredLos` / `UnitLeftLos` | `unitID, unitDefID, unitTeam, allyTeam` | Смена бита `LOS_INLOS` у юнита для альянса ([`LuaHandle.cpp#L1677-L1695`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1677-L1695), [`LuaHandle.cpp#L1716-L1735`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1716-L1735), `VERIFIED_SOURCE`) |
| `UnitEnteredRadar` / `UnitLeftRadar` | `unitID, unitDefID, unitTeam, allyTeam` | Смена бита `LOS_INRADAR` ([`LuaHandle.cpp#L1658-L1676`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1658-L1676), [`LuaHandle.cpp#L1697-L1714`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1697-L1714), `VERIFIED_SOURCE`) |
| `UnitSeismicPing` | `x, y, z, strength [, allyTeam, unitID, unitDefID]` | Сейсмический пинг; дополнительные 3 аргумента — только при `FullRead`; пинг не приходит, если юнит уже в `LOS_INLOS` ([`LuaHandle.cpp#L1588-L1625`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1588-L1625), `VERIFIED_SOURCE`) |

> **Семантика `UnitLeft*`:** в `SetLosStatus` бит очищается до вызова call-in, поэтому `GetUnitLosState` внутри `UnitLeftLos` уже не показывает `LOS_INLOS` ([`Unit.cpp#L975-L998`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L975-L998), `VERIFIED_SOURCE`).

## Туман войны, «призраки» зданий и ошибка радара

- **Туман войны как отдельная сущность** не настроен булевым флагом: его роль выполняют карты LOS/радар/сонар. Клиентский `LuaUI` видит только то, что ему разрешено (через `GetUnitLosState`/`IsUnitVisible` и рендер).
- **`ghostedBuildings`** (`ModOptions.GhostedBuildings`, default `1` → `gameSetup->ghostedBuildings = true`) включает отображение «призраков» зданий, которые были замечены, но сейчас вне LOS/радара ([`GameSetup.cpp#L639`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L639), [`LuaConstGame.cpp#L63-L64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L63-L64), `VERIFIED_SOURCE`). Поле `UnitDef.leavesGhost` по умолчанию равно `IsBuildingUnit()` (т. е. здания оставляют ghost, а мобильные юниты — нет) ([`UnitDef.cpp#L690`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L690), `VERIFIED_SOURCE`). Визуальное затемнение ghost-иконок вне радара регулируется клиентской настройкой `UnitGhostIconsDimming` (default `0.8`, `0` отключает иконки) ([`rts/Rendering/Units/UnitDrawer.cpp#L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawer.cpp#L72), `VERIFIED_RUNTIME`/`VERIFIED_SOURCE`).
- **Ошибка радарной позиции:** для целей вне LOS позиция искажается случайным вектором; размер ошибки зависит от альянса (`radarErrorSize`) и юнита (`SetUnitPosErrorParams`), а `isTargetingUpgrade` (`targfac`) уменьшает ошибку для своего альянса ([`Unit.cpp#L1570-L1580`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1570-L1580), [`LuaSyncedCtrl.cpp#L7891-L7925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7891-L7925), `VERIFIED_SOURCE`; см. также `CUnit::GetErrorVector` в `Unit.cpp`). Из Lua ошибку можно менять через `SetRadarErrorParams`/`SetUnitPosErrorParams`, но не отключать полностью без побочных эффектов.
- **`HighResLos`** — клиентская конфигурация рендера (`IInfoTextureHandler.cpp#L13`), не влияет на симуляцию видимости; статус — `VERIFIED_SOURCE` (см. `inventory/runtime/configs.json`).

## Примеры

### Разрешить «разведку» всем альянсам на время

```lua
-- Иллюстративно; не запускалось в движке. LuaRules (synced).
local original = {}

local function setSpectateAll(enable)
    for _, allyTeamID in ipairs(Spring.GetAllyTeamList()) do
        if enable then
            original[allyTeamID] = Spring.GetGlobalLos(allyTeamID)
            Spring.SetGlobalLos(allyTeamID, true)
        else
            Spring.SetGlobalLos(allyTeamID, original[allyTeamID] or false)
            original[allyTeamID] = nil
        end
    end
end

-- Вызвать из своей команды/миссии; не забывайте, что cloaked-враги
-- всё равно не раскрываются, если alwaysVisibleOverridesCloaked=false.
```

### Скрыть юнит от радара/сонара на время способности

```lua
-- Иллюстративно; не запускалось.
local function setGhostMode(unitID, enabled)
    Spring.SetUnitStealth(unitID, enabled)
    Spring.SetUnitSonarStealth(unitID, enabled)
end

-- ВАЖНО: пока юнит beingBuilt, stealth/sonarStealth не действуют
-- (см. LosHandler.cpp#L959-L973); для завершённого юнита работает.
```

### Ручное управление видимостью через маску

```lua
-- Иллюстративно; не запускалось.
-- Заморозить обновление LOS-битов для врага (allyTeam 1) и выставить видимость
-- (например, для катсцены или особой механики).
Spring.SetUnitLosMask(unitID, enemyAllyTeam, { los = true, radar = true })
Spring.SetUnitLosState(unitID, enemyAllyTeam, { los = true, radar = true, prevLos = true })
-- Снять маску (false во всех полях) и вернуть движку управление:
Spring.SetUnitLosMask(unitID, enemyAllyTeam, { los = false, radar = false })
```

Помните: `SetUnitLosMask` с `true` запрещает движку обновлять соответствующие биты; без снятия маски юнит может остаться видимым/невидимым навсегда.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `sightDistance` (`losRadius`) | number | `0` | Радиус прямой видимости | `sightDistance = 380` |
| `airSightDistance` (`airLosRadius`) | number | `1.5 * losRadius` по парсеру | Радиус airLOS | `airSightDistance = 500` |
| `radarDistance` (`radarRadius`) | int | `0` | Радиус радара | `radarDistance = 450` |
| `sonarDistance` (`sonarRadius`) | int | `0` | Радиус сонара | `sonarDistance = 300` |
| `radarDistanceJam` (`jammerRadius`) | int | `0` | Радиус подавления радара | `radarDistanceJam = 200` |
| `sensors.requireSonarUnderWater` | bool | `true` | Скрывает подводные цели без сонара | `requireSonarUnderWater = true` |
| `sensors.alwaysVisibleOverridesCloaked` | bool | `false` | Разрешает `alwaysVisible` перекрывать `cloak` | `alwaysVisibleOverridesCloaked = false` |
| `sensors.decloakRequiresLineOfSight` | bool | `false` | LOS-проверка при поиске врага для деклоака | `decloakRequiresLineOfSight = false` |
| `sensors.separateJammers` | bool | `true` | Раздельные карты джаммеров по альянсам | `separateJammers = true` |
| `sensors.los.losMipLevel` | int | `1` | Mip-уровень карты LOS | `losMipLevel = 1` |
| `sensors.los.airMipLevel` | int | `1` | Mip-уровень airLOS | `airMipLevel = 1` |
| `sensors.los.radarMipLevel` | int | `2` | Mip-уровень радара/сонара/джаммера/сейсмики | `radarMipLevel = 2` |
| `featureLOS.featureVisibility` | int | `3` (`FEATURELOS_ALL`) | Видимость фич (`NONE=0`, `GAIAONLY=1`, `GAIAALLIED=2`, `ALL=3`) | `featureVisibility = 2` |
| `ModOptions.GhostedBuildings` | bool/int | `1` (`true`) | Показывать ли призраков зданий | `GhostedBuildings = 0` |
| `SetUnitLosMask`/`SetUnitLosState` маска | table/int | — | Ключи `los`, `radar`, `prevLos`, `contRadar`; биты `1,2,4,8` | `{ los = true, radar = true }` |
| `GetUnitLosState` `raw` | bool | `false` | Вернуть числовую маску вместо таблицы | `GetUnitLosState(unitID, allyTeamID, true)` |

## Проверка в игре

1. Создайте локальный матч с двумя командами и юнитом-наблюдателем с радаром (`radarDistance > 0`) и юнитом-целью.
2. В synced-гаджете выведите `Spring.GetUnitLosState(targetID, enemyAllyTeam, true)` до и после подхода наблюдателя; убедитесь, что появляются биты `LOS_INLOS`/`LOS_INRADAR` и срабатывают call-in'ы `UnitEnteredLos`/`UnitEnteredRadar`.
3. Проверьте `setGhostMode(targetID, true)`: после завершения постройки цели радар перестаёт её видеть, если рядом нет LOS; `beingBuilt`-цель остаётся видимой.
4. Проверьте `SetGlobalLos(allyTeamID, true)` — открывает карту, но не раскрывает замаскированного врага (`AllowUnitCloak` возвращает `true`).
5. Проверьте `SetUnitLosMask`/`SetUnitLosState`: после включения маски и состояния враг видим; после снятия маски состояние возвращается к естественному.
6. Для сейсмики вызовите `AddUnitSeismicPing(unitID, strength)` и проверьте вызов `UnitSeismicPing` в логе; бит `LOS_INRADAR` при этом не появляется.
7. Проверьте `featureLOS.featureVisibility` в `modrules.lua`: при `0` фичи видны только в LOS; при `3` — всегда.

## Типичные ошибки и ограничения

| Ошибка / ограничение | Детали | Статус |
|---|---|---|
| Считать, что `globalLOS` раскрывает маскировку | `isCloaked` проверяется **до** `globalLOS`; исключение — `alwaysVisibleOverridesCloaked` + `alwaysVisible` | `VERIFIED_SOURCE` [`LosHandler.cpp#L879-L893`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L879-L893) |
| Ожидать, что подводный юнит виден в LOS без сонара | При `requireSonarUnderWater=true` (default) `InLos` для `IsUnderWater()` требует `InRadar` (сонар) | `VERIFIED_SOURCE` [`LosHandler.cpp#L898-L902`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L898-L902) |
| Забыть, что `stealth` не работает у недостроенных | `stealth && !beingBuilt`; нанофрейм виден радару | `VERIFIED_SOURCE` [`LosHandler.cpp#L972`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L972) |
| Считать `Game.mapDamage` туманом войны | Это флаг деформации рельефа | `VERIFIED_SOURCE` [`LuaConstGame.cpp#L84-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L84-L85) |
| Менять `losStatus` без маски | `SetUnitLosState` без `SetUnitLosMask` будет перезаписан `CalcLosStatus` на следующем обновлении | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L2962-L3003`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2962-L3003) |
| `GetUnitLosState` из LuaUI без `allyTeamID` | В не-FullRead маска урезается; `typed` зависит от `PREVLOS & CONTRADAR` | `VERIFIED_SOURCE` [`LuaSyncedRead.cpp#L8561-L8600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8561-L8600) |
| Сейсмика как постоянный радар | `UnitSeismicPing` — событие с ошибкой позиции, `INRADAR` он не выставляет | `VERIFIED_SOURCE` [`Unit.cpp#L1560-L1595`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1560-L1595) |
| Вызов `SetUnitLosMask`/`SetUnitLosState`/`SetGlobalLos` из LuaUI | Это synced-функции (`rules.synced`/`gaia.synced`) | `VERIFIED_SOURCE` (регистрация в `LuaSyncedCtrl`) |
| Считать динамические альянсы полностью рабочими для джаммеров | В коде `InJammer`/`InSonarJammer` есть комментарий о необходимости обработать внутриигровые альянсы | `VERIFIED_SOURCE` [`LosHandler.cpp#L987-L997`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L987-L997) |
| `HighResLos` меняет симуляцию | Это клиентская настройка рендера, не влияет на видимость симуляции | `VERIFIED_SOURCE` (см. `inventory/runtime/configs.json`) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **`CLosHandler`.** Карты строятся по 7 типам (`ILosType`), каждый со своим mip-level (`losMipLevel`, `airMipLevel`, `radarMipLevel`), и индексируются по `allyTeam` ([`LosHandler.cpp#L704-L742`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L704-L742), `VERIFIED_SOURCE`). `SLosInstance` хранит область видимости конкретного юнита как RLE-прямоугольники; экземпляры могут разделяться между юнитами с одинаковыми `allyteam`, позицией (квадрат), радиусом и высотой, с подсчётом ссылок ([`LosHandler.h#L35-L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L35-L80), `VERIFIED_SOURCE`). При удалении/смерти юнита его вклад в LOS удаляется с задержкой до 1.5 игровых секунд (`DelayedFreeInstance`) — чтобы не было мерцания при быстрой смерти/движении ([`LosHandler.h#L107-L115`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L107-L115), `VERIFIED_SOURCE`).

    **Сенсоры и `globalLOS`.** Сенсоры радар/джаммер/сонар не работают у деактивированного (`!activated`) или оглушённого (`IsStunned()`) юнита; LOS/airLOS при этом продолжают работать ([`LosHandler.cpp#L170-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L170-L200), `VERIFIED_SOURCE`). При `globalLOS` для LOS/airLOS-карт обновления пропускаются; `SetGlobalLos` дополнительно вызывает `readMap->BecomeSpectator()` для клиента ([`LosHandler.cpp#L775-L782`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L775-L782), `VERIFIED_SOURCE`).

    **Логика `InLos`/`InAirLos`/`InRadar`.** Порядок проверок и нюансы `isCloaked`, `alwaysVisible`, `globalLOS`, `useAirLos`, `requireSonarUnderWater`, `stealth && !beingBuilt`, джаммеров и сонара описаны в основных разделах выше по [`LosHandler.cpp#L870-L997`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L870-L997) (`VERIFIED_SOURCE`).

    **`CalcLosStatus`/`SetLosStatus`.** `CalcLosStatus` выставляет `INLOS|INRADAR|PREVLOS|CONTRADAR` при видимости, иначе `INRADAR` (сбрасывая `INLOS`), иначе сбрасывает `INLOS|INRADAR|CONTRADAR`, сохраняя `PREVLOS`. `SetLosStatus` уведомляет Lua call-in'ы и внешние AI; для `Left*` бит очищается до вызова, для `Entered*` уже установлен ([`Unit.cpp#L958-L1026`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L958-L1026), `VERIFIED_SOURCE`).

    **Сейсмика.** При `seismicSignature == -1` `UnitDef` вычисляет `sqrt(mass / 100)` для наземных `Tank`/`KBot`, иначе `0`; `SlowUpdate` вызывает `DoSeismicPing`, который для альянсов с сейсмическим покрытием шлёт пинг с радарной ошибкой позиции, кроме альянсов, где юнит уже в `LOS_INLOS`; дополнительные 3 аргумента Lua-call-in'а доступны только в `FullRead` ([`UnitDef.cpp#L490-L491`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L490-L491), [`UnitDef.cpp#L627-L636`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L627-L636), [`Unit.cpp#L1560-L1595`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1560-L1595), [`LuaHandle.cpp#L1588-L1625`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1588-L1625), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Сенсоры и карты: [`LosHandler.h#L35-L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L35-L135), [`LosHandler.cpp#L170-L997`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L170-L997), [`LosHandler.h#L214-L235`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.h#L214-L235).
    - Статус юнитов и события: [`Unit.cpp#L958-L1026`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L958-L1026), [`Unit.cpp#L1560-L1595`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1560-L1595), [`LuaHandle.cpp#L1588-L1735`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1588-L1735).
    - Настройки: [`ModInfo.cpp#L112-L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L112-L130), [`ModInfo.cpp#L369-L413`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L369-L413), [`Feature.cpp#L135-L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Features/Feature.cpp#L135-L158).
    - Lua API: [`LuaSyncedRead.cpp#L848-L8695`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L848-L8695), [`LuaSyncedCtrl.cpp#L1030-L1046`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1030-L1046), [`LuaSyncedCtrl.cpp#L2910-L3191`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2910-L3191), [`LuaSyncedCtrl.cpp#L4540-L4565`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L4540-L4565), [`LuaSyncedCtrl.cpp#L7891-L7925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7891-L7925).
    - Прочее: [`GameSetup.cpp#L639`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L639), [`LuaConstGame.cpp#L63-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L63-L85), [`UnitDef.cpp#L490-L690`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L490-L690).
    - `VERIFIED_SOURCE`: механика видимости, API и настройки подтверждены по pinned-исходникам; `VERIFIED_RUNTIME`/`VERIFIED_SOURCE` для `UnitGhostIconsDimming`; `PARTIAL`: примеры Lua иллюстративные и в движке не запускались.

## Связанные материалы

- [cloaking-detection.md](cloaking-detection.md) — маскировка и `AllowUnitCloak`/`AllowUnitDecloak`.
- [index.md](index.md), [support-matrix.md](support-matrix.md), [teams-allies-diplomacy.md](teams-allies-diplomacy.md).
- [../units/cloaking-detection.md](../units/cloaking-detection.md) — обзорная страница по маскировке/сенсорам (в части `minCloakDistance` см. уточнение в [cloaking-detection.md](cloaking-detection.md)).
- [../configuration/modrules.md](../configuration/modrules.md) — `sensors`, `featureLOS`.
- [../maps/terrain-deformation.md](../maps/terrain-deformation.md) — деформация рельефа (не туман войны).

## Следующий шаг

[Маскировка (cloak) и обнаружение →](cloaking-detection.md)
