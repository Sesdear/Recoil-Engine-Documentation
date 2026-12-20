# Call-in'ы Lua Unit Scripts

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Sim/Units/Scripts/LuaScriptNames.h/.cpp`, `LuaUnitScript.cpp`, `UnitScript.h/.cpp`, `CobInstance.cpp`, `UnitLoader.cpp`, `Weapon.cpp`, `PlasmaRepulser.cpp`, `MobileCAI.cpp`, `Unit.cpp`, `GroundMoveType.cpp`, `HoverAirMoveType.cpp`, `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`).

Справочник по всем 40 call-in'ам Lua Unit Scripts: аргументы, возвращаемые значения и момент вызова. Полезен при написании `scripts/<unit>.lua` и отладке реакций юнита на события.

## Общие правила

- Движок вызывает Lua call-in'ы по имени из таблицы, переданной в `Spring.UnitScript.CreateScript`/`UpdateCallIn`. Ниже — все 40 имён из `CLuaUnitScriptNames`.
- Для Lua-скриптов **не существует** движкового `Create`: `Create()` вызывает только framework `unit_script.lua` после регистрации скрипта. `Destroy` — движковый call-in, но framework перезаписывает его собственной функцией очистки.
- Индексация `piece`, `pieceNum`, `weaponNum` в Lua-скриптах — **1-based**; оси `axis`: `1=x`, `2=y`, `3=z`.
- В общем случае call-in'ы, не помеченные как «в потоке framework», вызываются синхронно в контексте симуляции; framework оборачивает в корутину только перечисленные ниже.
- Если функция отсутствует, движок использует значения по умолчанию (`QueryWeapon=-1`, `AimFromWeapon=-1`, `AimWeapon=false`, `AimShield=false`, `BlockShot=false`, `TargetWeight=1`).

## Общие события юнита

| Call-in | Аргументы | Возврат | Когда вызывается / примечания |
| --- | --- | --- | --- |
| `Destroy` | — | — | При уничтожении Lua-скрипта (деструктор `CLuaUnitScript::~CLuaUnitScript`; вызывается только если `L != nullptr`). **Framework перезаписывает** `Destroy` своей очисткой `units[unitID]`; пользовательский `script.Destroy` через framework не вызывается. |
| `StartMoving` | `reversing` (число 0/1) | — | Начало движения. `CGroundMoveType::StartEngine`/`UpdateOwnerSpeed` (с `reversing`), `CHoverAirMoveType` и `CStrafeAirMoveType` (всегда `0`). |
| `StopMoving` | — | — | Остановка движения (ground/air move types). |
| `StartSkidding` | `vx, vy, vz` | — | Начало заноса/скольжения `CGroundMoveType`; передаётся вектор новой скорости (`newSpeed`). |
| `StopSkidding` | — | — | Выход из заноса `CGroundMoveType`. |
| `ChangeHeading` | `deltaHeading` (16-битные единицы курса) | — | `CGroundMoveType::ChangeHeading`: при повороте, когда `abs(rawDeltaHeading) >= minScriptChangeHeading`; передаётся `rawDeltaHeading`. |
| `Activate` | — | — | `CUnit::Activate()` (окончание стройки при `activateWhenBuilt`, команды `CMD_ONOFF`, станция/взлёт/посадка air move types). |
| `Deactivate` | — | — | `CUnit::Deactivate()`. |
| `Killed` | `recentDamage, maxHealth` | `wreckLevel: number` или `nil` | Запускается из `CUnit::ForcedKillUnit` после `deathExpWeaponDef`/взрыва и `recentDamage += maxHealth * 2 * selfDestruct`. В отличие от COB, аргументы — не проценты и не `severity`: `recentDamage`, `maxHealth`. **Framework:** оборачивает в поток, после возврата вызывает `SetDeathScriptFinished(returnValue)`; при ошибке — `SetDeathScriptFinished` через `SetOnError`. Числовой возврат: `>=1` — уровень обломка, `-1`/`nil` — без обломка. Если функция не определена, движок сразу вызывает `KilledScriptFinished(delayedWreckLevel)` (`-1`). |
| `WindChanged` | `heading, speed` | — | `CUnit::UpdateWind`: `heading` — направление ветра относительно курса юнита в радианах (`ClampRadPi`), `speed = min(strength, UnitDef.windGenerator)`. Только для юнитов с `windGenerator` (ветрогенераторов). |
| `ExtractionRateChanged` | `newRate` | — | `CExtractorBuilding` при изменении добычи (`metalExtract`). |
| `RockUnit` | `x, z` | — | Покачивание корпуса. Вызывается из `CWeapon::UpdateSalvo` после выстрела, если у скрипта есть call-in (`HasRockUnit`): передаётся направление отдачи в системе координат юнита (`WorldRockUnit` → `GetObjectSpaceVec(-wantedDir)`), в Lua — компоненты `x,z`. **Framework:** в потоке. |
| `MoveRate` | `curRate` (0..2) | — | `CHoverAirMoveType::UpdateMoveRate`: только для гоншипов/вертолётов, при смене ступени скорости (`CalcScriptMoveRate(speed, maxSpeed, 3)`). |
| `setSFXoccupy` | `curTerrainType` | — | `CUnit::UpdateTerrainType`: `0` none, `1` water A, `2` water B, `4` land. Имя чувствительно к регистру: `setSFXoccupy`. Тип вычисляется только если call-in присутствует (`HasSetSFXOccupy`). |
| `HitByWeapon` | `hitDirX, hitDirZ, weaponDefID, damage` | `newDamage: number` или `nil` | `CUnit::DoDamage` перед `ApplyImpulse`/`ApplyDamage`: `hitDir` — направление попадания в системе координат юнита (без масштаба 500, в отличие от COB), `weaponDefID` — ID `WeaponDef` (или `-1`/0), `damage` — `baseDamage`. Возврат числа заменяет урон; `nil` оставляет урон без изменений; иной не-number/nil тип логирует ошибку и удаляет call-in. |

## Движение, падение, транспорт и стройка

| Call-in | Аргументы | Возврат | Когда вызывается / примечания |
| --- | --- | --- | --- |
| `Falling` | — | — | `CUnit::DetachUnitFromAir`: юнит начал падать (сброс с транспорта/авиации). **Framework:** в потоке. |
| `Landed` | — | — | `CGroundMoveType::UpdateControlledDrop`/`UpdateFalling`: приземление падающего юнита. **Framework:** в потоке. |
| `BeginTransport` | `passengerID` | — | `CMobileCAI::ExecuteLoadUnits` для воздушного транспорта (`CHoverAirMoveType`) перед `QueryTransport`/`AttachUnit` — начало стыковки/погрузки. **Framework:** в потоке. |
| `QueryTransport` | `passengerID` | `piece` (1-based число) | Воздушный транспорт: piece, к которому крепится пассажир; вызывается сразу после `BeginTransport`. |
| `TransportPickup` | `passengerID` | — | Наземный транспорт: `ExecuteLoadUnits` вместо `BeginTransport`/`QueryTransport`; запускает анимацию погрузки (затем `AttachUnit` происходит в источнике). **Framework:** в потоке. |
| `TransportDrop` | `passengerID, x, y, z` | — | `CMobileCAI` при выгрузке (наземная/воздушная, drop/landflood); координаты — целевая точка в мире. **Framework:** в потоке. |
| `EndTransport` | — | — | `CMobileCAI` когда транспорт опустел / закончил выгрузку. **Framework:** в потоке. |
| `StartUnload` | — | — | Объявлен в `CLuaUnitScript`/`LuaScriptNames`, но в исходниках `2026.11.11` **нет вызовов** из sim (поиск по `rts/` вне `Scripts/` пуст). Статус: `PARTIAL` — не рассчитывайте на вызов. |
| `QueryLandingPads` | — | `table` (массив 1-based номеров частей) | Объявлен в `CLuaUnitScript::QueryLandingPads`, но в исходниках `2026.11.11` **нет вызовов** из sim. `PARTIAL`. В COB существуют `QueryLandingPadCount` и `QueryLandingPad`, но также без вызовов в sim. |
| `StartBuilding` | builder: `heading, pitch`; factory: без аргументов | — | `CBuilder::ScriptStartBuilding` передаёт углы в радианах относительно юнита (`ClampRadPi(h - heading*TAANG2RAD)`, `p - pitch`); `CFactory` вызывает `script->StartBuilding()` без аргументов при старте постройки. **Framework:** в потоке. |
| `StopBuilding` | — | — | `CBuilder::StopBuild`/`CFactory::StopBuild`. **Framework:** в потоке. |
| `QueryBuildInfo` | — | `piece` (1-based) | `CFactory::CalcBuildPos`/`StartBuild`/`Update` (точка/матрица выхода и нанофрейма фабрики). При отсутствии функции или возврате не-числа `RunQueryCallIn` возвращает `-1` (bad return value логируется и call-in удаляется). |
| `QueryNanoPiece` | — | `piece` (1-based) | `CNanoPieceCache::Update` (выбор точки наночастиц; до `MAX_QUERYNANOPIECE_CALLS` опросов, затем кэш). |

## Анимационные события

| Call-in | Аргументы | Возврат | Когда вызывается / примечания |
| --- | --- | --- | --- |
| `MoveFinished` | `piece, axis` | — | `CUnitScript::AnimFinished(AMove, ...)` завершил Move-анимацию части по оси. Аргументы уже 1-based (`piece+1`, `axis+1`). **Framework перезаписывает** этот call-in и использует для возобновления `WaitForMove`; пользовательский `MoveFinished` не вызывается. |
| `TurnFinished` | `piece, axis` | — | Аналогично для Turn; **framework перезаписывает** и возобновляет `WaitForTurn`. |
| `ScaleFinished` | `piece` | — | Аналогично для Scale; **framework перезаписывает** и возобновляет `WaitForScale`. |

## Оружие и щиты

Вызываются из `CWeapon`/`CPlasmaRepulser`. В Lua-скриптах с framework generic-имена получают `weaponNum` первым аргументом; framework также поддерживает по-оружейные `QueryWeapon1`, `AimWeapon1`, `AimFromWeapon1`, `FireWeapon1`, `Shot1`, `EndBurst1`, `BlockShot1`, `TargetWeight1`, `AimShield1` (и `...2`, `...3`, ...) через диспетчер. При смешанном наборе отсутствующие функции получают значения по умолчанию (`QueryWeapon=-1`, `AimFromWeapon=-1`, `AimWeapon=false`, `AimShield=false`, `BlockShot=false`, `TargetWeight=1`).

| Call-in | Аргументы | Возврат | Когда вызывается / примечания |
| --- | --- | --- | --- |
| `QueryWeapon` | `weaponNum` | `piece` (1-based; `-1` нет) | `CWeapon::UpdateWeaponPieces`: piece дула/точки выстрела (`muzzlePiece`); вызывается в `SlowUpdate`/перед выстрелами и в `UpdateSalvo` после `Shot`; также `CBeamLaser`. |
| `AimFromWeapon` | `weaponNum` | `piece` (1-based; `-1` нет) | `CWeapon::UpdateWeaponPieces(true)`: piece, от которого строится линия наведения (`aimFromPiece`). Если `QueryWeapon`/`AimFromWeapon` возвращают невалидный piece, движок использует второй из них; если оба невалидны — предупреждение в лог и `aimFromPiece=-1`. |
| `AimWeapon` | `weaponNum, heading, pitch` | `true/false` (в framework) или через `SetUnitWeaponState` | `CWeapon::CallAimingScript`: `heading` — угол цели относительно юнита (`ClampRadPi(-heading)`) в радианах, `pitch` — угол места в радианах; вызов происходит, если истёк `reaimTime` или цель отклонилась от последнего запроса. Успех означает `angleGood=true`. **Framework:** `AimWeapon`-обёртка запускает поток и при возврате вызывает `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", result and 1 or 0)`. Если функция не определена/не вернула bool в сыром режиме, `PopBoolean` логирует ошибку и удаляет call-in. |
| `AimShield` | `weaponNum` | `true/false` (enabled) | `CPlasmaRepulser::SlowUpdate` (каждые 15 кадров) → `AimShieldWeapon`; в Lua получает `weaponNum`. **Framework:** запускает поток и вызывает `Spring.SetUnitShieldState(unitID, weaponNum, enabled)`. |
| `FireWeapon` | `weaponNum` | — | `CWeapon::UpdateFire`: после проверки цели/ресурсов (`BlockShot`), списания ресурсов/stockpile и установки перезарядки, до первого снаряда очереди. **Framework:** в потоке. |
| `Shot` | `weaponNum` | — | `CWeapon::UpdateSalvo`: перед каждым отдельным снарядом `projectilesPerShot` (после уменьшения `salvoLeft`). |
| `EndBurst` | `weaponNum` | — | `CWeapon::UpdateSalvo` когда `salvoLeft == 0` после очереди (в том числе при отмене последнего выстрела `burstControlWhenOutOfArc=HOLD`). |
| `BlockShot` | `weaponNum, targetUnitID or nil, userTarget` | `true` — заблокировать выстрел | `CWeapon::CobBlockShot` перед `UpdateFire` после проверки ресурсов/цели; вызывается только если call-in определён (`HasBlockShot`). |
| `TargetWeight` | `weaponNum, targetUnitID or nil` | число (по умолчанию `1.0`) | `CWeapon::TargetWeight` при выборе/оценке целей, если определён. В COB возвращается `retCode / COBSCALE`, в Lua — обычное число. |

> Примечание: в `LuaScriptNames.h` комментарии к `AimWeapon`/`QueryWeapon`/`BlockShot` устарели (описывают COB-подобные аргументы без `weaponNum`). Фактические аргументы Lua-вызовов задаются `LuaUnitScript.cpp#L850-L925`: generic `AimWeapon` получает `(weaponNum, heading, pitch)`, `BlockShot` — `(weaponNum, targetUnitID, userTarget)`, `TargetWeight` — `(weaponNum, targetUnitID)`, `FireWeapon`/`Shot`/`EndBurst`/`AimShield`/`QueryWeapon`/`AimFromWeapon` — `weaponNum`. Framework `unit_script.lua` ожидает именно эти сигнатуры generic-функций и сам диспетчеризует их на `*1`/`*2` при необходимости.

## Гаджеты, влияющие на call-in'ы

- `unit_script.lua` сам является gadget'ом, который обрабатывает `UnitCreated`/`GameFrame` и предоставляет call-in'ы Lua-скриптам; для каждого юнита при `UnitCreated` вызывается `script.Create()`.
- `AllowWeaponTargetCheck`, `AllowWeaponTarget`, `AllowWeaponInterceptTarget`, `AllowUnitCloak` и др. — synced gadget call-in'ы, не относящиеся к Unit Script call-in'ам; см. [weapons/custom-logic.md](../weapons/custom-logic.md) и [lua-api/index.md](../lua-api/index.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `script.Destroy` не вызывается | Framework перезаписывает `Destroy` | Не определять `Destroy`; очистка выполняется framework |
| `MoveFinished`/`TurnFinished` пользовательский не срабатывает | Framework перезаписывает их для `WaitFor*` | Использовать `WaitForMove`/`WaitForTurn` вместо своих обработчиков |
| `setSFXoccupy` не вызывается | Неверный регистр имени | Имя строго `setSFXoccupy` |
| `StartUnload`/`QueryLandingPads` не вызываются | В `2026.11.11` нет вызовов из sim (`PARTIAL`) | Не полагаться на них |
| `AimWeapon` получает не те аргументы | Ориентируются на устаревшие комментарии `LuaScriptNames.h` | Использовать `(weaponNum, heading, pitch)`; для `*1`-вариантов — без `weaponNum` |
| `HitByWeapon` возвращает не число | Тип возврата не number/nil | Вернуть число или `nil`; иначе call-in будет удалён |
| `QueryWeapon`/`AimFromWeapon` возвращают неверный piece | Нумерация 0-based вместо 1-based | Возвращать значение из `piece("...")` |

## Связанные разделы

- [Lua Unit Scripts](lua-unit-scripts.md)
- [Анимации: обзор](index.md)
- [Сигналы и потоки](signals-threads.md)
- [Примеры](examples.md)
- [Сгенерированная таблица call-in'ов](../lua-api/call-ins/unit-script-callins.md)
- [Оружие: скриптовая логика](../weapons/custom-logic.md)

## Следующий шаг

Перейдите к готовым рецептам: [Примеры Lua Unit Scripts](examples.md).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Scripts/LuaScriptNames.cpp#L15-L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp#L15)
    - [`rts/Sim/Units/Scripts/LuaUnitScript.cpp#L629-L1031`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L629), [`LuaUnitScript.cpp#L850-L925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L850)
    - [`rts/Sim/Units/Scripts/UnitScript.cpp#L984-L1540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L984)
    - [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L459-L820`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L459)
    - `Unit.cpp`, `GroundMoveType.cpp`, `HoverAirMoveType.cpp`, `Weapon.cpp`, `PlasmaRepulser.cpp`, `MobileCAI.cpp`, `UnitLoader.cpp` — точки вызова (см. нумерацию в тексте).
    - Статус `VERIFIED_SOURCE`; `StartUnload`, `QueryLandingPads` помечены `PARTIAL` (нет вызовов в sim `2026.11.11`).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Sim/MoveTypes/GroundMoveType.cpp#L1431](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1431)
      - [rts/Sim/MoveTypes/GroundMoveType.cpp#L1492](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/GroundMoveType.cpp#L1492)
      - [rts/Sim/Units/CommandAI/MobileCAI.cpp#L1463](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L1463)
      - [rts/Sim/Units/Scripts/LuaUnitScript.cpp#L282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L282)
      - [rts/Sim/Units/Scripts/UnitScript.cpp#L1004](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1004)
      - [rts/Sim/Weapons/Weapon.cpp#L235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L235)
      - [rts/Sim/Weapons/Weapon.cpp#L605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L605)
