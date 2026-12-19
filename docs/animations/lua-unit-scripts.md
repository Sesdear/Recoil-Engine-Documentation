# Lua Unit Scripts

**Статус:** `VERIFIED_SOURCE` (`rts/Sim/Units/Scripts/LuaUnitScript.cpp/.h`, `LuaScriptNames.cpp/.h`, `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`, `cont/base/springcontent/gamedata/unit_script_header.lua`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`).

Lua Unit Script (LUS) — синхронизированный Lua-скрипт, привязанный к юниту. Он может заменить COB-скрипт в рантайме. Есть два уровня использования:

1. **Низкоуровневый `Spring.UnitScript`** — прямой интерфейс к `CLuaUnitScript`: вы сами формируете таблицу `callIns`, сами управляете корутинами и побочными эффектами (`aimReady`, `SetDeathScriptFinished`).
2. **Штатный gadget framework `unit_script.lua`** — загружает `scripts/*.lua` для юнитов, создаёт окружение с `unitID`, `piece()`, `include()`, `script = {}`, оборачивает call-in'ы в потоки и предоставляет `WaitForTurn`/`Sleep`/`StartThread`/`Signal`.

Для обычных модов рекомендуется второй путь: он снимает большую часть низкоуровневой рутины и совместим с layout'ом, ожидаемым сообществом Spring/Recoil.

## Как подключается скрипт

1. В `UnitDef` задайте поле `script = "my_unit.lua"` (тогда `UnitDef::scriptName = "scripts/my_unit.lua"`) либо оставьте имя по умолчанию `<unitName>.cob` — framework умеет подставлять `.lua` вместо `.cob`.
2. Файл положите в `scripts/` (VFS-путь `scripts/my_unit.lua`).
3. Гаджет `unit_script.lua` при `Initialize` сканирует `scripts/` рекурсивно и для каждого `UnitDef` ищет файл по `scriptName`: точное имя, basename, затем заменяя `.cob` на `.lua` ([`unit_script.lua#L540-L583`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L540)).
4. При `UnitCreated(unitID, unitDefID)` framework создаёт окружение, выполняет чанк, находит таблицу `script` и регистрирует call-in'ы через `Spring.UnitScript.CreateScript(unitID, callins)`; затем запускает `script.Create()` в отдельном потоке. Движок со своей стороны **не вызывает** `Create` для Lua-скрипта: `CLuaUnitScript::Create()` — no-op ([`LuaUnitScript.cpp#L621-L624`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L621)).

## Штатный framework `unit_script.lua`

### Окружение скрипта

Перед текстом скрипта подключается `gamedata/unit_script_header.lua`: он создаёт локальные алиасы `unitID`, `unitDefID`, `UnitDef = UnitDefs[unitDefID]`, `UnitScript = Spring.UnitScript` и часто используемых функций (`EmitSfx`, `Explode`, `Move`, `Turn`, `Spin`, `StopSpin`, `Scale`, `Hide`, `Show`, `Multi*`, `StartThread`, `Signal`, `SetSignalMask`, `Sleep`, `WaitForMove`, `WaitForTurn`, `WaitForScale`, `x_axis=1`, `y_axis=2`, `z_axis=3`).

Окружение каждого юнита (prototype + instance) содержит:

- `unitID`, `unitDefID`, `UnitDef`;
- `script` — таблица, куда вы кладёте call-in'ы (`function script.Create() ... end`);
- `_G` — указывает на окружение юнита (а не на глобальный Lua state);
- `piece("turret", "barrel", ...)` — возвращает 1-based номера частей по именам из `Spring.GetUnitPieceMap(unitID)`; отсутствующая часть вызывает ошибку `piece not found: ...`;
- `include("file.lua")` — загружает и кэширует include-файл из `scripts/`, выполняя его в окружении текущего юнита (`MemoizedInclude`);
- таблица `System`/`GG` (shared-таблица гаджетов) доступна через prototype.

### Обёртки call-in'ов

- **`thread_wrap`** — список call-in'ов, которые framework запускает в новой корутине через `StartThread`: `RockUnit`, `Falling`, `Landed`, `BeginTransport`, `TransportPickup`, `StartUnload`, `EndTransport`, `TransportDrop`, `StartBuilding`, `StopBuilding`, `FireWeapon`. `Create`, `Killed`, `AimWeapon`, `AimShield` оборачиваются отдельно.
- **`Wrap_AimWeapon`**: `AimWeapon(weaponNum, heading, pitch)` запускается в потоке; возврат `true/false` преобразуется в `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0/0.0)`.
- **`Wrap_AimShield`**: `AimShield(weaponNum)` запускается в потоке; возврат `true/false` передаётся в `Spring.SetUnitShieldState(unitID, weaponNum, enabled)`.
- **`Wrap_Killed`**: `Killed(recentDamage, maxHealth)` запускается в потоке; перед вызовом `SetOnError(Spring.UnitScript.SetDeathScriptFinished)`, после возврата вызывается `SetDeathScriptFinished(wreckLevel)`. Если `Killed` вернёт число — это `wreckLevel` (`1` — первый обломок, `-1`/`nil` — без обломка). Не возвращайте число и одновременно не вызывайте `SetDeathScriptFinished` вручную в одном и том же `Killed`: используйте что-то одно (framework всё равно вызовет `SetDeathScriptFinished(returnValue)` после возврата, поэтому при ручном вызове возвращайте `nil`).
- **`QueryWeaponN`/`AimWeaponN`/...**: framework поддерживает как обобщённые `QueryWeapon(weaponNum, ...)`, так и по-оружейные `QueryWeapon1`, `AimWeapon2`, ...; если определены только по-оружейные, создаётся диспетчер с значениями по умолчанию (`QueryWeapon=-1`, `AimFromWeapon=-1`, `AimWeapon=false`, `AimShield=false`, `BlockShot=false`, `TargetWeight=1`).
- **`MoveFinished`, `TurnFinished`, `ScaleFinished`, `Destroy`**: framework перезаписывает эти call-in'ы в `callins` своими функциями, чтобы возобновлять ожидающие корутины и чистить таблицу `units[unitID]` при уничтожении.
- Вокруг каждого call-in'а ставится обёртка, которая выставляет `activeUnitID` на время вызова (для `CallAsUnit` и globals `Spring.UnitScript.GetUnitValue` и т. п.).

### Потоки и ожидания

- `Spring.UnitScript.Sleep(milliseconds)` — переводит текущую корутину в таблицу `sleepers[frame + floor(ms/33)]`; возобновление происходит в `gadget:GameFrame()` (порядок LIFO).
- `Spring.UnitScript.WaitForMove(piece, axis)`, `WaitForTurn(piece, axis)`, `WaitForScale(piece)` — проверяют `NeedsWait` у движка; если анимация активна, корутина регистрируется в `waitingForMove`/`waitingForTurn`/`waitingForScale` по ключу `piece*3+axis` (для scale — `piece`) и делает `coroutine.yield()`. Возобновляется из `MoveFinished`/`TurnFinished`/`ScaleFinished`.
- `Spring.UnitScript.StartThread(fun, ...)` — создаёт корутину, наследует `signal_mask` от текущего потока и **немедленно** запускает её (`WakeUp`), в отличие от COB `START`, который откладывает запуск до следующего тика.
- `Spring.UnitScript.Signal(mask)` — для числового `mask` удаляет из контейнеров ожидания все потоки, у которых `signal_mask & mask != 0`; для нечислового (например, строки/таблицы) — потоки с точно равным `signal_mask`. `SetSignalMask(mask)` задаёт маску текущему потоку. Ошибки в потоках логируются через `Spring.Log` и `debug.traceback`; `SetOnError` — локальная функция framework (не экспортируется в `Spring.UnitScript`), используется в `Wrap_Killed` для вызова `SetDeathScriptFinished` даже при ошибке в `Killed`.
- `Spring.UnitScript.Hide(piece)` / `Show(piece)` — обёртки `SetPieceVisibility(piece, false/true)`. `GetScriptEnv(unitID)`, `GetLongestReloadTime(unitID)` — вспомогательные функции framework.

## Низкоуровневый `Spring.UnitScript`

Таблица доступна только в synced-контекстах (`LuaRules`/`LuaGaia`). Полный список сигнатур и параметров — в [сгенерированном справочнике](../lua-api/namespaces/spring-unitscript.md). Ключевые функции:

| Функция | Назначение |
|---|---|
| `CreateScript(unitID, callIns)` | Заменить скрипт юнита (в том числе COB) на Lua-таблицу `callIns`; каждый ключ — строка-имя call-in'а, значение — функция. При ошибке разбора таблицы — `luaL_error`. |
| `UpdateCallIn(unitID, callInName[, fn])` | Добавить/заменить (`fn`) или удалить (`nil`) один call-in; возвращает ID функции (число) или boolean, если удаление. |
| `CallAsUnit(unitID, func, ...)` | Выполнить `func(...)` в окружении-контексте скрипта юнита (выставляет `activeUnit`/`activeScript`, возвращает результаты `func`). |
| `GetActiveUnitID()` | ID юнита, чей скрипт сейчас выполняется. |
| `SetDeathScriptFinished(wreckLevel?)` | Сообщить движку о завершении `Killed`; по умолчанию `-1` (без обломка). Обязательно, если не вернули число из `Killed`. |
| `GetUnitValue(val, ...)` / `SetUnitValue(val, ...)` | Читать/писать COB-значения (`ACTIVATION`, `HEALTH`, `PIECE_XZ`, `SHIELD_POWER`, ...); доступны также как `GetUnitCOBValue`/`SetUnitCOBValue` с первым аргументом `unitID` (вне активного скрипта). |
| `SetPieceVisibility(piece, visible)`, `EmitSfx(piece, type)`, `Explode(piece, flags)`, `AttachUnit(piece, unitID)`, `DropUnit(unitID)`, `ShowFlare(piece)` | Управление частью/эффектами/транспортом (индексация частей 1-based). |
| `Spin(piece, axis, speed, accel?)`, `StopSpin(piece, axis, decel?)`, `Turn(piece, axis, dest, speed?)`, `Move(piece, axis, dest, speed?)`, `Scale(piece, dest, speed?)` | Запуск анимаций; если `speed`/`accel`/`decel` равен 0 или опущен — мгновенное действие (`*Now`). Углы/позиции в радианах/элмо. |
| `MultiSetPieceVisibility`, `MultiSpin`, `MultiStopSpin`, `MultiTurn`, `MultiMove`, `MultiExplode`, `MultiScale` | Те же операции для нескольких частей: аргументы передаются повторяющимися группами (для `MultiTurn` — `piece, axis, dest, speed?`). |
| `IsInTurn`, `IsInMove`, `IsInSpin`, `IsInScale` | Проверка наличия активной анимации. |
| `WaitForTurn`, `WaitForMove`, `WaitForScale` | Низкоуровнево возвращают `true`, если нужно ждать завершения; **не приостанавливают** поток. Приостановку даёт только обёртка framework. |
| `GetPieceTranslation(piece)`, `GetPieceRotation(piece)`, `GetPieceScale(piece)`, `GetPiecePosDir(piece)` | Локальное смещение относительно rest-позиции, поворот в радианах, масштаб, мировые позиция и направление emit-точки. |

При использовании **сырого** `CreateScript` без framework вы обязаны сами:

- обеспечить вызов `Initialize`/`Create` после регистрации call-in'ов (движок `Create` не вызывает);
- управлять корутинами и возобновлением `WaitFor*`/`Sleep` (сам движок их не приостанавливает);
- выставлять `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1/0)` для `AimWeapon` и `Spring.SetUnitShieldState(unitID, weaponNum, enabled)` для `AimShield`;
- вызывать `SetDeathScriptFinished` в `Killed` (или возвращать число из него);
- помнить, что при `CreateScript` старый скрипт (включая COB) уничтожается через `SafeDestruct`, а для Lua-скрипта вызывается его `Destroy`/`~CLuaUnitScript`.

## Связанные Lua API

- Чтение/изменение состояния юнита и оружия: `Spring.GetUnitWeaponState`, `SetUnitWeaponState`, `GetUnitShieldState`, `SetUnitShieldState`, `GetUnitHealth`, `GetUnitVelocity`, `GetUnitPieceMap`, `GetUnitPieceInfo`, `GetUnitPiecePosDir`, `GetUnitScriptPiece`, `GetUnitScriptNames`.
- Работа с COB: `Spring.CallCOBScript`, `Spring.GetCOBScriptID`.
- Для гаджетов: `UnitCreated`, `UnitDestroyed`, `UnitTaken`, `UnitGiven`, `GameFrame`, `Update` — синхронизированные call-in'ы; см. [lua-api](../lua-api/call-ins/unit-script-callins.md) и [lua-api/index.md](../lua-api/index.md).

## Ссылки

- [`rts/Sim/Units/Scripts/LuaUnitScript.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1033)
- [`rts/Sim/Units/Scripts/LuaScriptNames.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp#L15)
- [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L25)
- [`cont/base/springcontent/gamedata/unit_script_header.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua#L1)
- [Spring.UnitScript (справочник)](../lua-api/namespaces/spring-unitscript.md) · [Потоки и сигналы](signals-threads.md) · [Call-in'ы](events-callins.md) · [Примеры](examples.md)
