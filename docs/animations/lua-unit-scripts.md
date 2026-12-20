# Lua Unit Scripts

Напишем обработчик, который оставит строку в логе при создании юнита. Это проверяет цепочку от поля `script` в определении до Lua-файла, не требуя модели с отдельными деталями.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Sim/Units/Scripts/LuaUnitScript.cpp/.h`, `LuaScriptNames.cpp/.h`, `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`, `cont/base/springcontent/gamedata/unit_script_header.lua`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`).

Lua Unit Script (LUS) — синхронизированный Lua-скрипт, привязанный к юниту; он может заменить COB-скрипт в рантайме. Страница объясняет, как подключить скрипт, что предоставляет штатный фреймворк и как устроен низкоуровневый `Spring.UnitScript`.

## Первый скрипт: проверка загрузки

Возьмите игру, которая уже запускается и в которой вы можете создать юнит. Существующую модель менять не нужно.

1. Убедитесь, что `LuaRules/main.lua` подключает обработчик гаджетов. Если в проекте его ещё нет, минимальный **`LuaRules/main.lua`** выглядит так:

    ```lua
    return VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

2. Если загрузчик скриптов ещё не подключён, создайте **`LuaRules/Gadgets/unit_script.lua`**:

    ```lua
    UNITSCRIPT_DIR = "scripts/"
    return VFS.Include("luagadgets/gadgets/unit_script.lua", gadget, VFS.BASE)
    ```

3. В существующем определении юнита в `units/` задайте поле `script = "probe.lua",` внутри его таблицы. В **`scripts/probe.lua`** запишите весь файл:

    ```lua
    function script.Create()
        Spring.Echo("[script-probe] unit", unitID)
    end
    ```

4. Запустите новый матч и создайте этот юнит. В `infolog.txt` сначала ищите `Loading unit script: scripts/probe.lua`, а затем `[script-probe] unit` с числовым ID. Первая строка означает, что загрузчик увидел файл; вторая, что обработчик запустился у конкретного юнита.

| Имя | Что это |
| --- | --- |
| `script.Create` | Обработчик, который вы определяете в файле юнита. Таблицу `script` подставляет загрузчик. |
| `Script.GetName()` | Функция для получения имени Lua-контекста. Не относится к обработчикам юнита. |
| `Spring.UnitScript` | Низкоуровневые операции, на которых работает загрузчик. Для первого скрипта напрямую их вызывать не надо. |
| `gadget:UnitCreated` | Событие гаджета о создании юнита в матче; не функция в `scripts/probe.lua`. |

> **Проверка запуска.** Пример сверен с исходниками. В отдельном headless-тесте Recoil 2026.11.11 подключил загрузчик, но при создании маяка завершился с `CallAsUnit(): Bad unitID` до строки из `script.Create`. Поэтому успешный запуск обработчика в этой проверке не подтверждён. Если видите эту ошибку, ищите её в игровом логе, а не в настройках EmmyLua.

Не добавляйте `local script = {}`: тогда вы заполните свою таблицу, а не таблицу, которую читает загрузчик. Если предупреждение `undefined-global` есть только в EmmyLua, добавьте описание для редактора; не подменяйте переменную в файле игры.

??? info "Источники и проверка достоверности"

    Загрузка файла и создание окружения проверены по [загрузчику версии 2026.11.11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L638-L675). Пример не требует знать внутреннее устройство движка.

## Два уровня использования

1. **Низкоуровневый `Spring.UnitScript`** — прямой интерфейс к `CLuaUnitScript`: вы сами формируете таблицу `callIns`, сами управляете корутинами и побочными эффектами (`aimReady`, `SetDeathScriptFinished`).
2. **Штатный gadget framework `unit_script.lua`** — загружает `scripts/*.lua` для юнитов, создаёт окружение с `unitID`, `piece()`, `include()`, `script = {}`, оборачивает call-in'ы в потоки и предоставляет `WaitForTurn`/`Sleep`/`StartThread`/`Signal`.

Для обычных модов рекомендуется второй путь: он снимает большую часть низкоуровневой рутины и совместим с layout'ом, ожидаемым сообществом Spring/Recoil.

## Как подключается скрипт

1. В `UnitDef` задайте поле `script = "my_unit.lua"` (тогда `UnitDef::scriptName = "scripts/my_unit.lua"`) либо оставьте имя по умолчанию `<unitName>.cob` — framework умеет подставлять `.lua` вместо `.cob`.
2. Файл положите в `scripts/` (VFS-путь `scripts/my_unit.lua`).
3. Подключите фреймворк гаджетом игры. Штатный `unit_script.lua` находится в basecontent (`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`) и сам по себе не загружается: создайте `LuaRules/Gadgets/unit_script.lua`:

   ```lua
   UNITSCRIPT_DIR = "scripts/"
   return VFS.Include("luagadgets/gadgets/unit_script.lua", gadget, VFS.BASE)
   ```

   Это совпадает с проектами [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md) и [07-animated-unit](../projects/07-animated-unit.md). Проверьте, что `LuaRules/main.lua` подключает `VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)` (стандартная точка входа).
4. Гаджет `unit_script.lua` при `Initialize` сканирует `UNITSCRIPT_DIR` рекурсивно и для каждого `UnitDef` ищет файл по `scriptName`: точное имя, basename, затем заменяя `.cob` на `.lua`.
5. При `UnitCreated(unitID, unitDefID)` framework создаёт окружение, выполняет чанк, находит таблицу `script` и регистрирует call-in'ы через `Spring.UnitScript.CreateScript(unitID, callins)`; затем запускает `script.Create()` в отдельном потоке. Движок со своей стороны **не вызывает** `Create` для Lua-скрипта: `CLuaUnitScript::Create()` — no-op.
6. Проверка: `infolog.txt` должен содержать строки загрузки framework и `Loading unit script: scripts/<name>.lua`; в игре юнит реагирует на события (`AimWeapon`, `StartMoving` и т. д.).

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
- **`Wrap_Killed`**: `Killed(recentDamage, maxHealth)` запускается в потоке; перед вызовом `SetOnError(Spring.UnitScript.SetDeathScriptFinished)`, после возврата вызывается `SetDeathScriptFinished(wreckLevel)`. Если `Killed` вернёт число — это `wreckLevel` (`1` — первый обломок, `-1`/`nil` — без обломка). Не возвращайте число и одновременно не вызывайте `SetDeathScriptFinished` вручную в одном и том же `Killed`: используйте что-то одно.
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
| --- | --- |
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

### Сырой режим `CreateScript` без framework

При использовании **сырого** `CreateScript` вы обязаны сами:

- обеспечить вызов `Initialize`/`Create` после регистрации call-in'ов (движок `Create` не вызывает);
- управлять корутинами и возобновлением `WaitFor*`/`Sleep` (сам движок их не приостанавливает);
- выставлять `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 1/0)` для `AimWeapon` и `Spring.SetUnitShieldState(unitID, weaponNum, enabled)` для `AimShield`;
- вызывать `SetDeathScriptFinished` в `Killed` (или возвращать число из него);
- помнить, что при `CreateScript` старый скрипт (включая COB) уничтожается через `SafeDestruct`, а для Lua-скрипта вызывается его `Destroy`/`~CLuaUnitScript`.

## Пример

Минимальный скрипт с `script.Create` и `AimWeapon` (полный — в [animations/index.md](index.md) и [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md)):

```lua
local turret = piece("turret")
local barrel = piece("barrel")

function script.Create()
    -- начальная установка (выполняется в потоке framework)
end

function script.QueryWeapon(weaponNum) return barrel end
function script.AimFromWeapon(weaponNum) return turret end

function script.AimWeapon(weaponNum, heading, pitch)
    Turn(turret, y_axis, heading, 4.0)
    Turn(barrel, x_axis, -pitch, 4.0)
    WaitForTurn(turret, y_axis)
    WaitForTurn(barrel, x_axis)
    return true
end

function script.Killed(recentDamage, maxHealth)
    return 1
end
```

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `piece not found: turret` | Нет части с таким именем | Проверить `Spring.GetUnitPieceList(unitID)`/имя в модели |
| Скрипт не загружается | Нет гаджета-обёртки `unit_script.lua` или неверный `UNITSCRIPT_DIR` | Добавить обёртку; проверить лог `Loading unit script: ...` |
| `attempt to yield`/ошибка корутины | `WaitFor*`/`Sleep` вне потока (например, в `StartMoving`) | Использовать `StartThread`/`Create`/`thread_wrap`-call-in |
| `script.Create` не вызывается | Движок не вызывает `Create` для Lua | Вызывать его из framework/своей регистрации (в сыром режиме) |
| Оружие не наводится | `AimWeapon` не вернул `true` или не выставлен `aimReady` | Вернуть `true` в framework; в сыром режиме вызвать `SetUnitWeaponState` |
| Поток не прерывается `Signal` | Поток уже выполняется или не в контейнере ожидания | Убедиться, что поток ждёт (`Sleep`/`WaitFor*`), или использовать флаг/маску |
| `Destroy` не вызывается | Framework перезаписывает `Destroy` | Не определять `script.Destroy` |
| Смешение `Killed` return и `SetDeathScriptFinished` | Двойное завершение | Использовать что-то одно |

## Связанные Lua API

- Чтение/изменение состояния юнита и оружия: `Spring.GetUnitWeaponState`, `SetUnitWeaponState`, `GetUnitShieldState`, `SetUnitShieldState`, `GetUnitHealth`, `GetUnitVelocity`, `GetUnitPieceMap`, `GetUnitPieceInfo`, `GetUnitPiecePosDir`, `GetUnitScriptPiece`, `GetUnitScriptNames`.
- Работа с COB: `Spring.CallCOBScript`, `Spring.GetCOBScriptID`.
- Для гаджетов: `UnitCreated`, `UnitDestroyed`, `UnitTaken`, `UnitGiven`, `GameFrame`, `Update` — синхронизированные call-in'ы; см. [lua-api](../lua-api/call-ins/unit-script-callins.md) и [lua-api/index.md](../lua-api/index.md).

## Связанные разделы

- [Анимации: обзор](index.md)
- [COB и BOS](cob-bos.md)
- [Потоки и сигналы](signals-threads.md)
- [Call-in'ы](events-callins.md)
- [Примеры](examples.md)
- [Spring.UnitScript (справочник)](../lua-api/namespaces/spring-unitscript.md)

## Следующий шаг

Изучите события и их аргументы: [Call-in'ы Lua Unit Scripts](events-callins.md).

??? note "Внутреннее устройство движка (C++)"
    - `CLuaUnitScript` (`rts/Sim/Units/Scripts/LuaUnitScript.cpp/.h`) хранит `callIns` и вызывает зарегистрированные функции через `RawRunCallIn`/`LuaSynced*`; `Create()` — no-op.
    - `unit_script.lua` (`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`) — гаджет с `thread_wrap`, `Wrap_*`, `units[unitID]` (`env`, `threads`, `waitingFor*`), `sleepers`, `MemoizedInclude`; `gadget:GameFrame` будит `sleepers[frame]`.
    - Сигнатуры generic call-in'ов с `weaponNum` задаются в `LuaUnitScript.cpp#L850-L925`; таблица call-in'ов — `LuaScriptNames.cpp#L15-L72`.
    - `Spring.UnitScript` регистрируется в `LuaUnitScript.cpp#L1033-L1090`.
    - `cont/base/springcontent/gamedata/unit_script_header.lua` — локальные алиасы, подключаемые framework'ом.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Scripts/LuaUnitScript.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1033), [`rts/Sim/Units/Scripts/LuaScriptNames.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp#L15).
    - [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L25), [`cont/base/springcontent/gamedata/unit_script_header.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua#L1).
    - Проверка подключения framework: `examples/projects/06-tank-rotating-turret/LuaRules/Gadgets/unit_script.lua`, `examples/projects/07-animated-unit/LuaRules/Gadgets/unit_script.lua`.
    - Статус `VERIFIED_SOURCE`; примеры не запускались в графическом матче (`PARTIAL` для визуальной анимации).

    - Дополнительные ссылки на исходники (pinned):
      - [cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L540)
      - [rts/Sim/Units/Scripts/LuaUnitScript.cpp#L621](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L621)
