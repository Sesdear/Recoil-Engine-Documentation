# Lua Unit Scripts

## Назначение и место в архитектуре

Lua Unit Script — скрипт анимации/оружия конкретного юнита. В отличие от гаджета/виджета, он выполняется **внутри synced-состояния `LuaRules` или `LuaGaia`** и использует таблицу `Spring.UnitScript` (C++ API) плюс обвязку базового гаджета `unit_script.lua`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1033-1094](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1033), [unit_script.lua:26-41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L26))

```mermaid
flowchart TB
    UD["UnitDef.scriptName = 'scripts/' + script"] --> USF["CUnitScriptFactory::CreateScript"]
    USF -->|".cob"| COB["CCobInstance (COB-скрипт)"]
    USF -->|"не .cob (например, .lua)"| NULL["CNullUnitScript (пока не создан Lua-скрипт)"]
    NULL --> GADGET["unit_script.lua (base gadget, synced)"]
    GADGET -->|"UnitCreated -> load chunk -> callins table"| LUS["Spring.UnitScript.CreateScript(unitID, callins)\n-> CLuaUnitScript в synced handle"]
    LUS --> ENGINE["CUnitScript call-ins / анимации / оружие"]
```

### `script` в `UnitDef` и `.lua` vs `.cob`

- `UnitDef` читает ключ `script` и формирует `scriptName = "scripts/" + <script>`, по умолчанию `<unitName>.cob`. [VERIFIED_SOURCE] ([UnitDef.cpp:649-650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L649))
- `CUnitScriptFactory::CreateScript` создаёт **только COB-скрипт**, если расширение `scriptName` равно `"cob"`; для любого другого расширения (включая `.lua`) возвращается `CNullUnitScript`, а комментарий говорит, что Lua-скрипты загружаются позже через `LuaUnitScript::CreateScript`. [VERIFIED_SOURCE] ([UnitScriptFactory.cpp:28-45](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28))
- Фактическая загрузка `.lua`-скриптов по `script = "foo.lua"` — это **базовый гаджет** `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`, а не C++-движок. Он сканирует `UnitDefs` и ищет файл в `scripts/` (или подкаталогах) по правилам: точное совпадение `scripts/<scriptName>`, затем basename, затем замена `.cob` → `.lua` (точная и basename). [VERIFIED_SOURCE] ([unit_script.lua:532-570](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L532))
- Если игра не подключает `unit_script.lua` (или свой аналог), `.lua`-скрипт не будет загружен, и юнит останется с `CNullUnitScript`. [VERIFIED_SOURCE] ([UnitScriptFactory.cpp:33-37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L33))

## Как устроен `unit_script.lua`

1. Гаджет работает только в synced: `if (not gadgetHandler:IsSyncedCode()) then return false end`. [VERIFIED_SOURCE] ([unit_script.lua:39-41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L39))
2. `VFSMODE = VFS.ZIP_ONLY`, в dev Lua — `VFS.RAW_ONLY`; `UNITSCRIPT_DIR = (UNITSCRIPT_DIR or "scripts/"):lower()`. [VERIFIED_SOURCE] ([unit_script.lua:130-140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L130))
3. `gadget:Initialize()` рекурсивно собирает `*.lua` из `UNITSCRIPT_DIR`, загружает только используемые `UnitDefs[].scriptName` (с ранним обнаружением синтаксических ошибок) и вызывает фейковые `UnitCreated` для уже существующих юнитов (для reload). [VERIFIED_SOURCE] ([unit_script.lua:532-578](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L532))
4. Для каждого чанка скрипта подставляется `scriptHeader = gamedata/unit_script_header.lua` (без комментариев/переводов строк, чтобы не сбивать номера строк в traceback); заголовок локализует `unitID`, `unitDefID`, `UnitDef`, `UnitScript`, `EmitSfx`, `Move`, `Turn`, `Spin`, `Hide`, `Show`, `WaitFor*`, `Sleep`, `StartThread`, `Signal`, `SetSignalMask` и оси `x_axis=1, y_axis=2, z_axis=3`. [VERIFIED_SOURCE] ([unit_script.lua:473-476](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L473), [unit_script_header.lua:1-57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua#L1))
5. На `UnitCreated(unitID, unitDefID)` создаётся отдельное окружение `env` с `unitID`, `unitDefID`, `script = {}`, `_G = env`, `include`, `piece(name...)` (переводит имена в 1-based индексы через `Spring.GetUnitPieceMap`), метатаблица с `__index = prototypeEnv` (копия `System` + `GG`). [VERIFIED_SOURCE] ([unit_script.lua:690-726](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L690))
6. Чанк выполняется через `CallAsUnitNoReturn(unitID, chunk)` (с `PushActiveUnitID`); ожидается, что скрипт заполнит `env.script` (обычно `function script.Create()`, `function script.AimWeapon(...)` и т.д.). [VERIFIED_SOURCE] ([unit_script.lua:728-730](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L728))
7. Фреймворк добавляет в `callins` свои `MoveFinished`, `TurnFinished`, `ScaleFinished`, `Destroy`, обрабатывает оружейные `...1/...2/...3` dispatch (если нет общего `AimWeapon`, но есть `AimWeapon1` и т.д.), оборачивает выбранные call-in'ы в `StartThread`, а `AimWeapon`/`AimShield`/`Killed` — в специальные обёртки, затем регистрирует всё через `Spring.UnitScript.CreateScript(unitID, callins)`. [VERIFIED_SOURCE] ([unit_script.lua:732-793](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L732))
8. После регистрации запускается поток `Create()` (если функция задана): `CallAsUnitNoReturn(unitID, StartThread, callins.Create)`. [VERIFIED_SOURCE] ([unit_script.lua:805-809](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L805))

> `CLuaUnitScript::Create()` в C++ пуст: «There is no use for Create (Lua code can just call it after Spring.UnitScript.CreateScript)». Запуск `script.Create()` — обязанность фреймворка. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:621-626](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L621))

## Среда unit-скрипта

- `unitID`, `unitDefID` — ID юнита/дефиниции (доступны как локальные из header); [VERIFIED_SOURCE] ([unit_script.lua:703-708](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L703))
- `piece("turret", "barrel")` — получить 1-based номера кусков модели; `include("file.lua")` — подключить файл относительно `scripts/` с кэшированием и текущим окружением юнита; [VERIFIED_SOURCE] ([unit_script.lua:713-723](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L713))
- `GG` — общая таблица synced-гаджетов (та же, что у `gadget.GG`); `UnitDef` — `UnitDefs[unitDefID]`; [VERIFIED_SOURCE] ([unit_script.lua:495-501](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L495), [unit_script_header.lua:7-9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua#L7))
- `_G` указывает на окружение юнита (не на глобальную таблицу synced-состояния), поэтому глобальные переменные скрипта изолированы по юниту. [VERIFIED_SOURCE] ([unit_script.lua:710-711](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L710))
- Доступны таблицы движка из `System` (включая `Spring`, `UnitScript`), стандартные библиотеки; `gl` в synced отсутствует, но `UnitScript` и API симуляции есть. [VERIFIED_SOURCE] ([unit_script.lua:495-501](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L495), [LuaHandleSynced.cpp:498-521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L498))

## `Spring.UnitScript` API

C++-часть `CLuaUnitScript::PushEntries` регистрирует в `Spring.UnitScript`:

| Функция | Назначение |
|---|---|
| `CreateScript(unitID, callIns)` | заменить скрипт юнита Lua-скриптом из таблицы `callIns` (имя → функция); возвращает `nil`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1154-1186](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1154)) |
| `UpdateCallIn(unitID, callin, func?)` | добавить/заменить/удалить call-in; возвращает functionID/`boolean`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1189-1218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1189)) |
| `CallAsUnit(unitID, func, ...)` | выполнить функцию в контексте юнита (устанавливает active unit/script), вернуть результаты. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1221-1257](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1221)) |
| `GetUnitValue(val, ...)` / `SetUnitValue(val, param)` | чтение/запись COB-значения активного юнита (только внутри call-in'а unit script). [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1317-1388](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1317)) |
| `SetPieceVisibility(piece, visible)`, `EmitSfx`, `AttachUnit`, `DropUnit`, `Explode`, `ShowFlare` | операции с кусками/эффектами/транспортом. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1391-1517](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1391)) |
| `Spin`, `StopSpin`, `Turn`, `Move`, `Scale` | анимации; при отсутствии скорости или `speed == 0` выполняются мгновенно. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1525-1668](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1525)) |
| `MultiSetPieceVisibility`, `MultiSpin`, `MultiStopSpin`, `MultiTurn`, `MultiMove`, `MultiExplode`, `MultiScale` | мультиоперации над несколькими кусками. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1669-1723](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1669)) |
| `IsInTurn`, `IsInMove`, `IsInSpin`, `IsInScale` | проверка активной анимации куска. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1738-1795](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1738)) |
| `WaitForTurn`, `WaitForMove`, `WaitForScale` | C++-вариант возвращает `boolean` (`NeedsWait`), не yield; фреймворк переопределяет их на yield-версии (см. ниже). [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1798-1866](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1798), [unit_script.lua:338-360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L338)) |
| `SetDeathScriptFinished(wreckLevel?)` | вызывается из `Killed`; без аргумента wreckLevel = `-1` (без обломка). [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1869-1889](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1869)) |
| `GetPieceTranslation`, `GetPieceRotation`, `GetPieceScale`, `GetPiecePosDir` | чтение трансформаций/позиции куска. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1892-1975](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1892)) |
| `GetActiveUnitID()` | ID текущего активного юнита (или ничего). [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1980-1995](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1980)) |

**Backward compatibility:** `GetUnitCOBValue`/`SetUnitCOBValue` фактически регистрируются в таблице **`Spring`** (`Spring.GetUnitCOBValue`, `Spring.SetUnitCOBValue`), а не в `Spring.UnitScript` — проверено runtime: `Spring.UnitScript.GetUnitCOBValue == nil`, `Spring.GetUnitCOBValue == function`. Doc-комментарии при этом называют их `UnitScriptTable.*`; причиной является текущая таблица на стеке при `REGISTER_LUA_CFUNC` после `lua_rawset`. [VERIFIED_RUNTIME] [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1087-1091](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1087), [LuaUnitScript.cpp:1297-1314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1297))

### Что добавляет `unit_script.lua` сверх C++

- `Spring.UnitScript.Hide(piece)` / `Show(piece)` — обёртки над `SetPieceVisibility(piece, false/true)`. [VERIFIED_SOURCE] ([unit_script.lua:443-449](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L443))
- `StartThread(fun, ...)`, `Sleep(milliseconds)`, `SetSignalMask(mask)`, `Signal(mask)` — кооперативные потоки/сон/сигналы. [VERIFIED_SOURCE] ([unit_script.lua:363-441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L363))
- `CallAsUnit`/`WaitForTurn`/`WaitForMove`/`WaitForScale` переопределяются функциями фреймворка: `CallAsUnit` добавляет `PushActiveUnitID`; `WaitFor*` вызывают C++ `sp_WaitFor*` и при `true` делают `co_yield` вместо простого возврата boolean. [VERIFIED_SOURCE] ([unit_script.lua:306-360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L306))
- `GetScriptEnv(unitID)` — доступ к окружению юнита; `GetLongestReloadTime(unitID)` — максимальное `reloadTime` оружия в мс. [VERIFIED_SOURCE] ([unit_script.lua:451-468](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L451))
- `MoveFinished`, `TurnFinished`, `ScaleFinished`, `Destroy` добавляются в `callins` каждого юнита. [VERIFIED_SOURCE] ([unit_script.lua:732-736](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L732))

## Call-in'ы unit script

C++ `CLuaUnitScriptNames` знает 40 именованных call-in'ов (enum `LUAFN_*`); полный список с комментариями сигнатур — в `LuaScriptNames.h`/`LuaScriptNames.cpp`. [VERIFIED_SOURCE] ([LuaScriptNames.h:12-60](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.h#L12), [LuaScriptNames.cpp:17-63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp#L17))

### Движение, жизнь и общие события

| Call-in | Аргументы / возврат (по `LuaScriptNames.h`) |
|---|---|
| `Destroy` | `()` |
| `StartMoving(reversing)` | `(boolean/number)` |
| `StopMoving()` | `()` |
| `StartSkidding(vx, vy, vz)` | `(speed)` |
| `StopSkidding()` | `()` |
| `ChangeHeading(deltaHeading)` | `(number)` |
| `Activate()` / `Deactivate()` | `()` |
| `Killed(recentDamage, maxHealth)` | возврат `delayedWreckLevel` или `nil`; в фреймворке `script.Killed` возвращает wreckLevel, обёртка сама вызывает `SetDeathScriptFinished`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:629-668](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L629), [unit_script.lua:631-646](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L631)) |
| `WindChanged(heading, strength)` | `(number, number)` |
| `ExtractionRateChanged(newRate)` | `(number)` |
| `RockUnit(dirX, dirZ)` | `(number, number)` |
| `MoveRate(curMoveRate)` | `(number)` |
| `setSFXOccupy(curTerrainType)` | `(number)` — имя с маленькой буквы `s` в исходнике |
| `HitByWeapon(dirX, dirZ, weaponDefID, damage)` | возврат нового урона или `nil` |
| `Falling()` / `Landed()` | `()` |
| `QueryLandingPads()` | возвращает таблицу номеров кусков |
| `MoveFinished(piece, axis)` / `TurnFinished(piece, axis)` / `ScaleFinished(piece)` | `()`; служебные call-in'ы фреймворка, возобновляют `WaitFor*` потоки |
| `Create()` | не входит в enum движка; вызывается фреймворком как поток после `CreateScript`. [VERIFIED_SOURCE] ([unit_script.lua:805-809](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L805)) |

### Транспорт и строительство

| Call-in | Аргументы / возврат |
|---|---|
| `BeginTransport(passengerID)` | `(UnitID)` |
| `QueryTransport(passengerID)` | возврат номера куска |
| `TransportPickup(passengerID)` | `(UnitID)` |
| `StartUnload()` / `EndTransport()` | `()` |
| `TransportDrop(passengerID, x, y, z)` | `(UnitID, number, number, number)` |
| `StartBuilding(heading?, pitch?)` | для строителя `(h, p)`, для фабрики `()` |
| `StopBuilding()` | `()` |
| `QueryNanoPiece()` | возврат номера куска |
| `QueryBuildInfo()` | возврат номера куска |

[VERIFIED_SOURCE] ([LuaScriptNames.h:31-43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.h#L31), [LuaScriptNames.cpp:36-48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp#L36))

### Оружие

| Call-in | Аргументы / возврат |
|---|---|
| `QueryWeapon(weaponNum)` | `(weaponNum)` → номер куска; C++ передаёт `weaponNum + LUA_WEAPON_BASE_INDEX` (1-based). [VERIFIED_SOURCE] ([LuaUnitScript.cpp:850-854](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L850)) |
| `AimWeapon(weaponNum, heading, pitch)` | `(number, number, number)`; в фреймворке возвращает boolean `aimReady`, который конвертируется в `Spring.SetUnitWeaponState(..., "aimReady", 1.0/0.0)`. [VERIFIED_SOURCE] ([unit_script.lua:586-610](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586), [LuaUnitScript.cpp:857-861](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L857)) |
| `AimShield(weaponNum)` | C++ вызывает с `(weaponNum)`; в фреймворке возвращает boolean, конвертируемый в `Spring.SetUnitShieldState(unitID, weaponNum, enabled)`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:864-868](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L864), [unit_script.lua:613-628](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L613)) |
| `AimFromWeapon(weaponNum)` | возврат номера куска; C++ передаёт `weaponNum + 1`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:871-875](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L871)) |
| `FireWeapon(weaponNum)` / `EndBurst(weaponNum)` | `(number)`; передаётся 1-based `weaponNum + LUA_WEAPON_BASE_INDEX`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:1018-1019](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1018)) |
| `Shot(weaponNum)` | `(number)` (C++ передаёт `weaponNum + 1`; в текущей версии комментарий о старом COB `Shot()` без аргументов не соответствует вызову). [VERIFIED_SOURCE] ([LuaUnitScript.cpp:878-883](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L878)) |
| `BlockShot(weaponNum, targetUnitID, userTarget)` | C++ вызывает с тремя аргументами: `(weaponNum+1, targetUnitID или nil, userTarget)`; возврат `boolean`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:886-906](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L886)) |
| `TargetWeight(weaponNum, targetUnitID)` | C++ вызывает с двумя аргументами: `(weaponNum+1, targetUnitID или nil)`; возврат `number` (по умолчанию 1.0). [VERIFIED_SOURCE] ([LuaUnitScript.cpp:909-928](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L909)) |

> В `LuaScriptNames.h` комментарии сигнатур короче фактических вызовов C++; выше указаны сигнатуры по коду `LuaUnitScript.cpp`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:850-928](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L850))

### Отличия от COB (из комментария `LuaUnitScript.cpp`)

- Все номера кусков и оси — **1-based** (ось 1=x, 2=y, 3=z); [VERIFIED_SOURCE] ([LuaUnitScript.cpp:107-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L107))
- `Move`: destination/speed в мировых координатах, не в COB-координатах (ось X зеркалится); [VERIFIED_SOURCE] ([LuaUnitScript.cpp:108-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L108))
- `Turn`/`Spin`/`StopSpin`: углы/скорости в радианах; [VERIFIED_SOURCE] ([LuaUnitScript.cpp:112-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L112))
- `GetUnitCOBValue(PLAY_SOUND, ...)` не работает для Lua unit scripts; используйте `Spring.PlaySound` (по комментарию источника); [VERIFIED_SOURCE] ([LuaUnitScript.cpp:113-115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L113))
- `Killed` принимает `(recentDamage, maxHealth)` вместо `severity`; `severity = recentDamage / maxHealth`; [VERIFIED_SOURCE] ([LuaUnitScript.cpp:128-130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L128))
- `SetMaxReloadTime` отсутствует; `QueryLandingPadCount` отсутствует; `QueryLandingPads` возвращает таблицу кусков; `BeginTransport`/`QueryTransport` принимают `unitID`; `TransportDrop` принимает `(unitID, x, y, z)`; в комментарии `AimShield`/`Shot` названы вызываемыми без аргументов (в отличие от COB), но фактические вызовы C++ в этой версии передают 1-based `weaponNum` (см. таблицу выше); добавлены `MoveFinished`/`TurnFinished` (и `ScaleFinished` в enum). [VERIFIED_SOURCE] ([LuaUnitScript.cpp:131-144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L131), [LuaUnitScript.cpp:864-883](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L864))
- В C++-движке `AimWeapon`/`AimShield` не могут вернуть `aimReady` как COB: для raw `Spring.UnitScript` нужно вызывать `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 0|1)` / `Spring.SetUnitShieldState(unitID, enabled)` (или с явным `weaponNum`); для `Killed` — `Spring.UnitScript.SetDeathScriptFinished(wreckLevel)`; иначе возможны «zombie units». [VERIFIED_SOURCE] ([LuaUnitScript.cpp:115-125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L115), [LuaSyncedCtrl.cpp:3441-3448](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3441))

## Минимальный unit script

```lua
-- scripts/testunit.lua
-- Заголовок unit_script_header.lua уже локализует unitID, UnitDef, Move, Turn и т.д.

local states = { idle = "stand" }

function script.Create()
  -- пример: включить видимость куска, если он скрыт
  if piece then
    local body = piece("body")
    Hide(body)
    Show(body)
  end
end

function script.StartMoving(reversing)
  -- анимация ходьбы: можно запустить поток и ждать окончания Turn
end

function script.StopMoving()
end

function script.AimWeapon(weaponNum, heading, pitch)
  -- вернуть true, когда оружие наведено; false — ещё наводится/не готово
  return true
end

function script.AimShield(weaponNum)
  return true
end

function script.Killed(recentDamage, maxHealth)
  -- вернуть wreckLevel (например, 1) или nil
  return 1
end
```

- В базовом фреймворке `AimShield` вызывается с `weaponNum`, а `AimWeapon` — с `(weaponNum, heading, pitch)`; возвращаемый boolean конвертируется в `aimReady`/`shieldEnabled`. [VERIFIED_SOURCE] ([unit_script.lua:586-628](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586))
- `Hide`/`Show` доступны в скрипте благодаря `unit_script_header.lua`, который берёт их из `Spring.UnitScript.Hide/Show`, добавленных `unit_script.lua`. [VERIFIED_SOURCE] ([unit_script_header.lua:18-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua#L18), [unit_script.lua:443-449](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L443))
- Пример проверен статически; для реального запуска нужен юнит с моделью и `script = "testunit.lua"` в `UnitDef`, а также подключённый synced-гаджет `unit_script.lua`. [VERIFIED_SOURCE] ([UnitDef.cpp:649-650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L649), [CMakeLists.txt:110-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/CMakeLists.txt#L110))

## Диагностика и вспомогательные функции

- `Spring.GetUnitScriptNames(unitID)` и `Spring.GetUnitScriptPiece(unitID, scriptPiece?)` — чтение карты кусков/имён из Lua (LuaSyncedRead; доступны в synced/unsynced read-контекстах). [VERIFIED_SOURCE] ([LuaSyncedRead.cpp:9235-9307](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9235))
- При ошибке в call-in'е unit script движок логирует `[LuaUnitScript::RawRunCallIn][<handle>::<callin>] error=... trace=...` и удаляет этот call-in (`RemoveCallIn`), чтобы не спамить/не ломать юнит постоянно. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:975-1000](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L975))
- Если LuaRules/LuaGaia handle освобождается, `CLuaUnitScript::HandleFreed` сбрасывает скрипты, принадлежавшие этому handle, на `CNullUnitScript`. [VERIFIED_SOURCE] ([LuaUnitScript.cpp:298-319](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L298))

## Подробные примеры

Подробные примеры анимаций, piece-иерархии, WaitForTurn и оружейных call-in'ов вынесены в раздел [docs/animations/](../animations/index.md); здесь приведены только минимальные шаблоны.

## См. также

- [coroutines.md](coroutines.md) — как `WaitForTurn`/`Sleep` используют корутины.
- [luarules.md](luarules.md) — как synced-гаджеты подключаются к `LuaRules`.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — вызовы `Spring.UnitScript` из C++.
- [../animations/](../animations/index.md) — примеры анимаций.
