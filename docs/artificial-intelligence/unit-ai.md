# Unit AI: встроенное поведение юнитов

Страница описывает встроенный **Unit AI** Recoil Engine `2026.11.11` — иерархию `CCommandAI` и её наследников (`CMobileCAI`, `CAirCAI`, `CBuilderCAI`, `CFactoryCAI`), выбор класса по `UnitDef`, обработку очередей, `fireState`/`moveState` и автонаведение. Это не Skirmish AI: Unit AI выполняется движком для каждого юнита независимо от того, управляет командой игрок, Lua AI или внешний AI. Практические способы влияния из Lua идут первыми, C++-детали и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описана иерархия `CCommandAI` и её наследников в `rts/Sim/Units/CommandAI/`, выбор класса в `CUnitLoader::NewCommandAI`, обработка очередей, fire/move state и автонаведение. Этот уровень не является «Skirmish AI»: он выполняется движком для каждого юнита независимо от того, управляет командой игрок, Lua AI или внешний AI.

## Какой Unit AI получит юнит

| Класс | Заголовок / реализация | Когда выбирается (`CUnitLoader::NewCommandAI`) |
|---|---|---|
| `CCommandAI` | [`CommandAI.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.h), [`CommandAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp) | Базовый класс: `Stop`, `Wait`, состояния (`fire/move/on/off/cloak/repeat/trajectory/stockpile`), очередь команд, `CommandFallback` для неизвестных команд; выбирается для юнитов, не попавших в другие категории |
| `CMobileCAI` | [`MobileCAI.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.h), [`MobileCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp) | Все не-strafing самолёты (`IsAirUnit()`), наземные юниты (`IsGroundUnit()`), транспорты (`IsTransportUnit()`) |
| `CAirCAI` | [`AirCAI.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.h), [`AirCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp) | Strafing-air (истребители/бомбардировщики, `IsStrafingAirUnit()`, `CStrafeAirMoveType`) |
| `CBuilderCAI` | [`BuilderCAI.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.h), [`BuilderCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp) | Мобильный (`IsMobileBuilderUnit()`) или статический (`IsStaticBuilderUnit()`) строитель |
| `CFactoryCAI` | [`FactoryCAI.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.h), [`FactoryCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp) | Фабрика (`IsFactoryUnit()` — по умолчанию `IsBuilderUnit() && IsBuildingUnit()`) |

Выбор класса: [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70) (`VERIFIED_SOURCE`). Все объекты размещаются в `u->caiMemBuffer` (`static_assert` на размер) — т. е. без отдельной кучи на каждый юнит.

> **Устаревшие имена:** классов `CGroundCAI`, `CUnitAI`, `CGlobalAI` в этой версии нет; проверено по `CommandAI/*.h`. Если они упомянуты в старых материалах/инвентаризациях, это не относится к `2026.11.11`.

```mermaid
classDiagram
    CObject <|-- CCommandAI
    CCommandAI <|-- CMobileCAI
    CCommandAI <|-- CFactoryCAI
    CMobileCAI <|-- CBuilderCAI
    CMobileCAI <|-- CAirCAI
```

## Управление поведением из Lua и внешних AI

| Что хотите изменить | Нативный путь | Статус |
|---|---|---|
| Остановить/перенаправить юнит | `CMD_STOP`, `CMD_MOVE`, `CMD_ATTACK`, `CMD_GUARD`, ... через `GiveOrderToUnit` / `AISCommands` | `VERIFIED_SOURCE` |
| Запретить/изменить команду | `AllowCommand` (synced, 10 аргументов), `AllowUnitCreation` | `VERIFIED_SOURCE` |
| Запретить/изменить цель оружия | `AllowWeaponTarget(attackerID, targetID, attackerWeaponNum, attackerWeaponDefID, defPriority?)` → `allowed, newPriority`; вызывается только для оружий, зарегистрированных через `Script.SetWatchAllowTarget` или `Script.SetWatchWeapon`; в `{Air,Mobile}CAI::AutoGenerateTarget` `targetID` может быть `-1`, а `defPriority` — `nil`; второй возврат заменяет `defPriority` (меньше — приоритетнее). Отдельный `AllowWeaponTargetCheck` управляет запуском проверки | `VERIFIED_SOURCE` [`LuaHandleSynced.cpp#L1737-L1849`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1737-L1849) |
| Изменить fireState/moveState | `CMD_FIRE_STATE`/`CMD_MOVE_STATE` (параметр 0..2; `3` для `FIREATNEUTRAL` — см. ниже); или `UnitDef.fireState`/`moveState` при старте | `VERIFIED_SOURCE` |
| Переопределить выбор класса Unit AI | Нет Lua API; выбирается в `CUnitLoader::NewCommandAI` по `UnitDef`. Для своего поведения — только патч C++ или внешние команды/`Allow*`/скрипты юнита | `UNSUPPORTED` (Lua) |
| Свои команды/состояния | `InsertUnitCmdDesc` + `CommandFallback`/`ExecuteStateCommand`-путь (`queueing=false` → `CommandFallback` сразу) | `VERIFIED_SOURCE`/`EXPERIMENTAL` |

> `AllowWeaponTarget` относится к синхронизированному Lua и не вызывается, пока оружие не добавлено в watch-список (`Script.SetWatchAllowTarget`/`Script.SetWatchWeapon`); без watch возвращается `true` ([`LuaHandleSynced.cpp#L1800-L1814`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1800-L1814), `VERIFIED_SOURCE`). В примерах ИИ учитывайте, что вызовы происходят часто (при каждом переборе целей).

### Состояния `fireState` и `moveState`

- `CMD_FIRE_STATE`: значения `FIRESTATE_HOLDFIRE=0`, `RETURNFIRE=1`, `FIREATWILL=2`, `FIREATNEUTRAL=3`. В UI-описании кнопки три режима (`Hold fire`, `Return fire`, `Fire at will` — параметры 0/1/2); значение `3` (`FIREATNEUTRAL`, стрелять и по нейтралам) существует в enum и экспортируется как `CMD.FIRESTATE_FIREATNEUTRAL`, но не входит в стандартную трёхкнопочную панель ([`CommandAI.cpp#L248-L267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L248-L267), [`Command.h#L110-L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L110-L116), `VERIFIED_SOURCE`).
- `CMD_MOVE_STATE`: `HOLDPOS=0`, `MANEUVER=1`, `ROAM=2`; влияет на радиус поиска/преследования цели (`1000 * moveState` у авиации, `200 * moveState^2` у наземных) и на поведение при `HOLDPOS` ([`AirCAI.cpp#L224-L228`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp#L224-L228), [`MobileCAI.cpp#L1217-L1221`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L1217-L1221), `VERIFIED_SOURCE`).
- Значения по умолчанию для нового `CUnit`: `fireState = FIRESTATE_FIREATWILL`, `moveState = MOVESTATE_MANEUVER` ([`Unit.cpp#L97-L98`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L97-L98), `VERIFIED_SOURCE`); при инициализации юнита значения могут наследоваться от фабрики-строителя или браться из `UnitDef.fireState`/`moveState` ([`Unit.cpp#L360-L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L360-L397), `VERIFIED_SOURCE`).

## Кратко о классах

### База `CCommandAI`

Основные обязанности ([`CommandAI.h#L13-L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.h#L13-L170), [`CommandAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp), `VERIFIED_SOURCE`):

- `commandQue` — очередь команд; `possibleCommands` — описания доступных кнопок; `nonQueingCommands` — команды, выполняемые сразу через `CommandFallback` ([`CommandAI.cpp#L422-L474`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L422-L474)).
- Конструктор `CCommandAI(CUnit*)` формирует базовый набор описаний: `Stop`, `Attack` (если `IsAttackCapable`), `ManualFire` (если `canManualFire`), `Wait`, скрытые `TimeWait`/`DeathWait`/`SquadWait`/`GatherWait`, `SelfD`, `FireState` (если `CanChangeFireState()`), `MoveState` (если `canmove || builder`, иначе `moveState = MOVESTATE_HOLDPOS`), `Repeat`, `Trajectory`, `OnOff`, `Cloak` и др. ([`CommandAI.cpp#L100-L373`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L100-L373), `VERIFIED_SOURCE`).
- `ExecuteStateCommand` немедленно обрабатывает `CMD_FIRE_STATE`, `CMD_MOVE_STATE`, `CMD_REPEAT`, `CMD_TRAJECTORY`, `CMD_ONOFF`, `CMD_CLOAK`, `CMD_STOCKPILE`; `CMD_FIRE_STATE`/`CMD_MOVE_STATE` просто записывают `param(0)` в `owner->fireState`/`owner->moveState` и обновляют описание кнопки ([`CommandAI.cpp#L857-L949`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L857-L949), `VERIFIED_SOURCE`).
- `ExecuteStop` сбрасывает текущую цель атаки и цели всех оружий, затем `FinishCommand` ([`CommandAI.cpp#L1531-L1541`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1531-L1541), `VERIFIED_SOURCE`).
- `SlowUpdate` обрабатывает `WAIT` (ничего не делает, пока команда в голове), `SELFD`, `STOP`, `ATTACK`, `MANUALFIRE`, затем `ExecuteStateCommand`, а для неизвестных команд вызывает `CommandFallback`; при `false` команда остаётся в голове, при `true` — `FinishCommand` ([`CommandAI.cpp#L1544-L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1544-L1591), `VERIFIED_SOURCE`).
- `WeaponFired` решает, завершена ли атака (manualfire без `META`, `noAutoTarget` по наземной цели с последующими move-командами, area-attack — выбор следующей точки/завершение) ([`CommandAI.cpp#L1751-L1800`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1751-L1800), `VERIFIED_SOURCE`).

### `CMobileCAI`: наземные юниты, транспорты, обычные самолёты

[`MobileCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp) (`VERIFIED_SOURCE`):

- `SlowUpdate` ([`#L337-L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L337-L358)): проверяет `timeOut` головы очереди (если `GetTimeOut() < gs->frameNum` — `StopMoveAndFinishCommand()`); если очередь пуста — вызывает `MobileAutoGenerateTarget()`; если та создала атакующий приказ (или очередь не опустела и голова — `CMD_ATTACK`), выходит; иначе вызывает `Execute()`.
- `MobileAutoGenerateTarget` ([`#L1175-L1205`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L1175-L1205)): при `AUTO_GENERATE_ATTACK_ORDERS == 1` (определён в файле как `1`) вызывает `GenerateAttackCmd()`; если юнит использует script move type — выходит; если у владельца уже есть цель или он рядом с `lastUserGoal` (или это hovering air) — `NonMoving()` и `false`.
- `GenerateAttackCmd` ([`#L1208-L1281`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L1208-L1281)): проверяет `canAttack`, наличие оружия, `fireState != HOLDFIRE`; ищет цель в радиусе `maxRange + 200 * moveState^2`, передаёт радиус в `AllowWeaponTarget(unitID, -1, ...)` (Lua может изменить радиус/запретить), и при `fireState >= FIREATWILL` и таймауте `lastIdleCheck + 10` опрашивает оружия; при наличии цели ставит `tempOrder = true` и атакует.
- `IsValidTarget` ([`#L575-L605`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L575-L605)): исключает себя, `noChaseCategory`, нейтралов (в автонаведении), проверяет `weapon->TestTarget(...)` и при `moveState != HOLDPOS` разрешает преследование (иначе требуется `TryTargetRotate`).
- `Execute` ([`#L363-L385`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L363-L385)) диспетчеризует `CMD_MOVE`, `PATROL`, `FIGHT`, `GUARD`, `LOAD_ONTO`; для транспорта — `LOAD_UNITS`, `UNLOAD_UNITS`, `UNLOAD_UNIT`; иначе вызывает `CCommandAI::SlowUpdate()`.
- `ExecuteFight` ([`#L489-L573`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L489-L573)): при одной цели без параметров атакует её; при движении по линии fight ведёт бой, ограничивая отклонение от линии (`commandPos1`/`commandPos2`), при `fireState >= FIREATWILL` ищет цели в радиусе `leashRadius = 100 * moveState^2`.
- `ExecuteGuard` ([`#L610-L694`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L610-L694)): если охраняемый юнит недавно (в пределах `retaliationTimeout = 40` кадров) подвергся атаке и атакующий валиден — вставляет внутренний `CMD_ATTACK` в начало очереди; иначе следует за guardee с настройками `modInfo.guard*`.
- `CanWeaponAutoTarget` ([`#L1283-L1287`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L1283-L1287)): при `tempOrder` запрещает оружию автонаведение на цель, отличную от `owner->curTarget`, если не включено быстрое перенацеливание.

### `CAirCAI`: strafing-авиация

[`AirCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp) (`VERIFIED_SOURCE`):

- `CAirCAI` наследует `CMobileCAI` ([`AirCAI.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.h#L14)).
- `SlowUpdate` ([`#L168-L211`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp#L168-L211)): проверяет `timeOut`; при `UsingScriptMoveType()` выходит; при пустой очереди и `AUTO_GENERATE_ATTACK_ORDERS == 1` вызывает `AirAutoGenerateTarget`; для `CMD_WAIT` при `autoLand` и `!DontLand()` останавливает самолёт; `CMD_AREA_ATTACK` обрабатывает `ExecuteAreaAttack`; иначе `CMobileCAI::Execute()`.
- `AirAutoGenerateTarget` ([`#L213-L257`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp#L213-L257)): требует `canAttack`, `fireState >= FIREATWILL`, `moveState != HOLDPOS`, `maxRange > 0`; радиус поиска `1000 * moveState`; передаёт его в `AllowWeaponTarget(unitID, -1, ...)`; если `isFlying && autoLand` — `StopMove()`; для `IsFighterAirUnit()` ищет ближайшую вражескую авиацию (`GetClosestEnemyAircraft`, смещение `owner->pos + speed * 10`), иначе — `GetClosestValidTarget` со смещением `speed * 20`; проверяет `IsValidTarget` и `AllowWeaponTarget(unitID, targetID, weaponNum, weaponDefID)`, затем вставляет `CMD_ATTACK` с `INTERNAL_ORDER` в начало очереди (`inCommand = CMD_STOP`).
- `CAirCAI::ExecuteFight` ([`#L279-L382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp#L279-L382)) при `fireState >= FIREATWILL && moveState != HOLDPOS` ищет цель в радиусе `1000 * moveState` (для истребителей, со смещением `speed * 10`) или `500 * moveState` (для остальных, смещение `speed * 20`); при нахождении цели вставляет внутренний `CMD_ATTACK` и вызывает `SlowUpdate` с защитой от бесконечного цикла (`lastPC1`/`lastPC2`) ([`#L326-L378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp#L326-L378), `VERIFIED_SOURCE`).

### `CBuilderCAI`: строитель

[`BuilderCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp) (`VERIFIED_SOURCE`):

- `SlowUpdate` ([`#L529-L570`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L529-L570)): если очередь пуста — `CMobileCAI::SlowUpdate()`; если строитель `beingBuilt` или оглушён — выходит; `OutOfImmobileRange(c)` → `FinishCommand()`; диспетчеризация: `STOP`, `REPAIR`, `CAPTURE`, `GUARD`, `RECLAIM`, `RESURRECT`, `PATROL`, `FIGHT`, `RESTORE`; `cmdID < 0` → `ExecuteBuildCmd`; остальные → `CMobileCAI::SlowUpdate()`.
- Конструктор создаёт кнопку `CMD_REPAIR` с `action = "repair"` при `canRepair`, иначе `action = "assist"` при `canAssist`; `CMD_REPAIR` также обслуживает assist (см. [../construction/buildpower-assist.md](../construction/buildpower-assist.md), [`BuilderCAI.cpp#L105-L140`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L105-L140)).
- `ExecuteBuildCmd` ([`#L606-L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L606-L720)): проверяет `buildOptions`, парсит `BuildInfo` (минимум 3 параметра позиции), привязывает позицию к сетке, подходит на `buildDistance`, проверяет `AllowUnitCreation`, при блокировке reclaimable-фичей может добавить реклейм (`ReclaimFeature`, [`#L573-L586`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L573-L586)), затем `CBuilder::StartBuild`.
- `ExecuteRepair` ([`#L769-L840`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L769-L840)): **первая проверка — `if (!owner->unitDef->canRepair) return;`** (даже для `canAssist`-строителя без `canRepair`; см. предупреждение в [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md)); ищет цель ремонта/ассиста, проверяет `repairable`, `beingBuilt`, `canSelfRepair`, `soloBuilder`, `UpdateTargetLostTimer`.
- `ExecuteGuard` ([`#L897-L1007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L897-L1007)): охрана строителя/фабрики → помощь его `curBuild`, терраформингу, реклейму, ресёрректу; иначе ремонт/следование.
- `ExecuteReclaim` ([`#L1009-L1155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1009-L1155)), `ExecuteResurrect` ([`#L1162-L1240`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1162-L1240)), `ExecuteRestore` ([`#L1358-L1382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1358-L1382)), `ExecuteCapture` ([`#L841-L895`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L841-L895)) — детали в [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md), [../construction/capture.md](../construction/capture.md), [../construction/terraforming.md](../construction/terraforming.md).

### `CFactoryCAI`: фабрика

[`FactoryCAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp) (`VERIFIED_SOURCE`):

- В конструкторе `commandQue.SetQueueType(BuildQueueType)`, `newUnitCommands.SetQueueType(NewUnitQueueType)`; создаются кнопки `MOVE`/`PATROL`/`FIGHT`/`GUARD` для новых юнитов (если `canmove`/`canPatrol`/`canFight`/`canGuard`), а также build-опции из `UnitDef.buildOptions` ([`FactoryCAI.cpp#L57-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L57-L125)).
- `SlowUpdate` ([`#L374-L428`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L374-L428)): пока очередь не пуста и фабрика не строится, обрабатывает голову: build-заказ → `CFactory::QueueBuild` (при `FACTORY_SKIP_BUILD_ORDER` уменьшает счётчик), `CMD_STOP` → `ExecuteStop` (с оптимизацией подряд идущих STOP), остальные → `CCommandAI::SlowUpdate()`. Если голова не потреблена — выходит.
- `ExecuteStop` вызывает `CFactory::StopBuild()` и `pop_front` ([`#L431-L438`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L431-L438)).
- Очереди, отмена/возврат, `GetFactoryCommands`, динамические кнопки — [../construction/factories-and-queues.md](../construction/factories-and-queues.md).

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `fireState` (`UnitDef.fireState`) | int | `2` (`FIREATWILL`) у нового `CUnit` | Режим огня: `0` HoldFire, `1` ReturnFire, `2` FireAtWill, `3` FireAtNeutral | `Spring.GiveOrderToUnit(id, CMD.FIRE_STATE, {0}, 0)` |
| `moveState` (`UnitDef.moveState`) | int | `1` (`MANEUVER`) у нового `CUnit` | Режим движения: `0` HoldPos, `1` Maneuver, `2` Roam | `Spring.GiveOrderToUnit(id, CMD.MOVE_STATE, {0}, 0)` |
| `canAttack` / `canMove` / `canGuard` / `canPatrol` | bool | из UnitDef | Определяют наличие кнопок/команд и поведение CAI | задаются в `units/*.lua` |
| `AUTO_GENERATE_ATTACK_ORDERS` | константа | `1` в коде | Включает автонаведение/автоприказы у `CMobileCAI`/`CAirCAI` | определяется в `MobileCAI.cpp`/`AirCAI.cpp` |
| `retaliationTimeout` | int | `40` кадров | Окно реакции `ExecuteGuard` на атаку guardee | внутренняя константа |
| `leashRadius` | number | `100 * moveState^2` | Радиус поиска цели при `CMD_FIGHT` у наземных | внутренняя формула |
| `AllowWeaponTarget` | call-in | `true` | Разрешение/приоритет цели; только при watch-регистрации оружия | `function AllowWeaponTarget(attackerID, targetID, ...) return true end` |
| `Script.SetWatchWeapon` / `SetWatchAllowTarget` | API | — | Регистрирует оружие для вызова `AllowWeaponTarget` | `Script.SetWatchWeapon(weaponDefID, true)` |
| `modInfo.guard*` | параметры | из `modrules.lua` | Настройки поведения guard | см. `modrules.lua` |

## Проверка в игре

1. Создайте юнит с `canmove = true`, `canattack = true`, `weapons = {...}` (из [урока 03](../tutorials/03-first-weapon.md)) и юнит-цель; запустите локальный матч с читами.
2. Выдайте `CMD_FIRE_STATE` со значениями `0`, `1`, `2` (и `3`, если хотите проверить `FIREATNEUTRAL`) через `Spring.GiveOrderToUnit` и убедитесь, что юнит перестаёт/начинает автоатаковать соответственно.
3. Выдайте `CMD_MOVE_STATE` `0` (`HOLDPOS`) и проверьте, что юнит не преследует цель; затем `1`/`2` — радиус поиска меняется.
4. Проверьте `CMD.FIGHT` к точке: юнит идёт и атакует по пути; `CMD.GUARD` на союзника — реагирует на атаку в пределах `retaliationTimeout`.
5. Для `AllowWeaponTarget` зарегистрируйте оружие через `Script.SetWatchWeapon`/`SetWatchAllowTarget` в synced-гаджете и проверьте вызов колбэка с `targetID` (иногда `-1` в `AutoGenerateTarget`); без watch колбэк не вызывается.
6. Проверьте `InsertUnitCmdDesc` + `CommandFallback` для собственной команды: `queueing=false` вызывает `CommandFallback` немедленно; `queueing=true` — в `SlowUpdate` раз в 15 кадров.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Юнит не атакует автоматически | `fireState = HOLDFIRE`, нет оружия/`canAttack`, цель вне радиуса или `moveState = HOLDPOS` | Проверьте `CMD.FIRE_STATE`/`CMD.MOVE_STATE` и `UnitDef.weapons` |
| `AllowWeaponTarget` не вызывается | Оружие не зарегистрировано через `Script.SetWatchWeapon`/`SetTarget`-watch | Вызовите `Script.SetWatchWeapon(weaponDefID, true)`/`Script.SetWatchAllowTarget(weaponDefID, true)` в synced-коде |
| `AllowWeaponTarget` получает `targetID = -1` | `AutoGenerateTarget` может запрашивать фильтр до выбора конкретной цели; `defPriority` может быть `nil` | Учитывайте это в колбэке и возвращайте `allowed, newPriority` |
| Не удаётся сменить класс Unit AI из Lua | Класс выбирается в `CUnitLoader::NewCommandAI` по `UnitDef`; Lua API нет | Используйте патч C++/команды/`Allow*`/скрипты юнита (`UNSUPPORTED` для Lua) |
| `CMD.ASSIST` не найден | Assist — `CMD.REPAIR` для `canAssist`-строителей | См. [../construction/buildpower-assist.md](../construction/buildpower-assist.md) |
| Строитель не помогает ассистом при `canAssist=true` | `ExecuteRepair` проверяет `canRepair` первым | Не отключайте `canRepair` (см. [../construction/repair-reclaim-assist.md](../construction/repair-reclaim-assist.md)) |
| `AllowCommand` получает не 9 аргументов | Фактически 10 (`playerID` — 8-й) | Объявляйте все 10 параметров |
| Guard не реагирует на атаку guardee | Атакующий невалиден/вне LOS или прошло больше `retaliationTimeout = 40` кадров | Проверьте условия `ExecuteGuard`/`IsValidTarget` |
| `SetUnitWeaponState` не влияет на автонаведение | Некоторые параметры проверяются только при переборе целей / watch | Проверяйте состояние оружия через `GetUnitWeaponState` и `AllowWeaponTarget` |
| `Script.SetWatch*` вызван из LuaUI | Watch-регистрация синхронизированная/требует synced-контекста | Вызывайте из `LuaRules`/`LuaGaia` |
| `timeOut` не срабатывает | `timeout` учитывается только у мобильных юнитов | Проверяйте `SlowUpdate` `CMobileCAI`; для статичных не полагаться на timeout |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Выбор класса и память.** `CUnitLoader::NewCommandAI` создаёт `CFactoryCAI` для `IsFactoryUnit()`, `CBuilderCAI` для `IsBuilderUnit()`, `CAirCAI` для `IsStrafingAirUnit()`, `CMobileCAI` для остальных летающих/наземных/транспортов, иначе `CCommandAI`; объект размещается в `u->caiMemBuffer` ([`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), `VERIFIED_SOURCE`).

    **`CCommandAI`.** Поля/логика: `commandQue`, `possibleCommands`, `nonQueingCommands`; конструктор заполняет базовые описания (Stop, Attack, ManualFire, Wait, скрытые wait-команды, SelfD, FireState, MoveState, Repeat, Trajectory, OnOff, Cloak и др.). `ExecuteStateCommand` применяет state-команды немедленно; `SlowUpdate` разбирает голову очереди (`WAIT`, `SELFD`, `STOP`, `ATTACK`, `MANUALFIRE`, state, иначе `CommandFallback`; `false` оставляет, `true` удаляет). `WeaponFired` определяет завершение атаки ([`CommandAI.cpp#L100-L373`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L100-L373), [`CommandAI.cpp#L857-L949`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L857-L949), [`CommandAI.cpp#L1544-L1591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1544-L1591), [`CommandAI.cpp#L1751-L1800`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L1751-L1800), `VERIFIED_SOURCE`).

    **`CMobileCAI` и `CAirCAI`.** Формулы радиусов (`200 * moveState^2`/`maxRange + ...`, `1000 * moveState`, `500 * moveState`), `leashRadius = 100 * moveState^2`, `retaliationTimeout = 40`, `AUTO_GENERATE_ATTACK_ORDERS == 1`, вызовы `AllowWeaponTarget(unitID, -1, ...)`/`(unitID, targetID, ...)` и вставку внутреннего `CMD_ATTACK`/`tempOrder` см. в [`MobileCAI.cpp#L337-L1287`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L337-L1287), [`AirCAI.cpp#L168-L382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp#L168-L382) (`VERIFIED_SOURCE`).

    **`CBuilderCAI` и `CFactoryCAI`.** `ExecuteRepair` первой строкой проверяет `if (!owner->unitDef->canRepair) return;`; `SlowUpdate` диспетчеризует команды строителя, `ExecuteBuildCmd` парсит `BuildInfo` и вызывает `StartBuild`; `CFactoryCAI::SlowUpdate` разбирает `commandQue`, `CFactory::QueueBuild` и `ExecuteStop`/`StopBuild` работают как описано в [../construction/factories-and-queues.md](../construction/factories-and-queues.md) ([`BuilderCAI.cpp#L529-L1382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L529-L1382), [`FactoryCAI.cpp#L57-L438`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L57-L438), `VERIFIED_SOURCE`).

    **`AllowWeaponTarget`/`AllowWeaponTargetCheck`.** Вызываются только для оружий, зарегистрированных через `Script.SetWatchAllowTarget`/`Script.SetWatchWeapon`; `AllowWeaponTarget(attackerID, targetID, attackerWeaponNum, attackerWeaponDefID, defPriority?)` возвращает `allowed, newPriority` (меньше — приоритетнее). `AllowWeaponTargetCheck(attackerID, attackerWeaponNum, attackerWeaponDefID)` возвращает `allowCheck, ignoreCheck` ([`LuaHandleSynced.cpp#L1737-L1849`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1737-L1849), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Иерархия и выбор класса: [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), [`Unit.cpp#L97-L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L97-L397).
    - `CCommandAI`: [`CommandAI.h#L13-L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.h#L13-L170), [`CommandAI.cpp#L100-L1800`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.cpp#L100-L1800).
    - `CMobileCAI`/`CAirCAI`: [`MobileCAI.cpp#L337-L1287`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/MobileCAI.cpp#L337-L1287), [`AirCAI.cpp#L168-L382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/AirCAI.cpp#L168-L382).
    - `CBuilderCAI`/`CFactoryCAI`: [`BuilderCAI.cpp#L529-L1382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L529-L1382), [`FactoryCAI.cpp#L57-L438`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/FactoryCAI.cpp#L57-L438), [`Command.h#L110-L116`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L110-L116).
    - `AllowWeaponTarget`: [`LuaHandleSynced.cpp#L1737-L1849`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1737-L1849).
    - `VERIFIED_SOURCE`: классы, формулы и поведение CAI подтверждены по pinned-исходникам; `UNSUPPORTED`: переопределение класса Unit AI и `CMD.ASSIST` через Lua отсутствуют.

## Связанные материалы

- [index.md](index.md), [skirmish-ai.md](skirmish-ai.md), [lua-ai.md](lua-ai.md), [performance.md](performance.md), [bot-examples.md](bot-examples.md).
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — команды, `AllowCommand`, `CommandFallback`.
- [../construction/index.md](../construction/index.md), [../construction/buildpower-assist.md](../construction/buildpower-assist.md), [../construction/factories-and-queues.md](../construction/factories-and-queues.md).
- [../units/commands.md](../units/commands.md) — обзор команд юнитов.

## Следующий шаг

[Внешние Skirmish AI (C/C++ интерфейс) →](skirmish-ai.md)
