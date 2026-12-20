# Lua Unit Scripts

Если редактор подчёркивает `script`, это ещё не ошибка игры: таблицу создаёт загрузчик для экземпляра юнита. Сначала проверьте подключение по [минимальному примеру](../animations/lua-unit-scripts.md#первый-скрипт-проверка-загрузки); ниже можно сверить полный контракт.

Lua Unit Script — скрипт анимации и оружия конкретного юнита. В отличие от гаджета/виджета, он выполняется **внутри synced-состояния `LuaRules` или `LuaGaia`** и использует таблицу `Spring.UnitScript` (C++ API) плюс обвязку базового гаджета `unit_script.lua`. [VERIFIED_SOURCE]

На этой странице объясняется, как подключить Lua-скрипт к юниту, какие call-in'ы и функции доступны, как написать поворот башни с ожиданием анимации и чем Lua-скрипты отличаются от COB.

## Что это такое

**Unit script** — набор функций (`script.Create`, `script.AimWeapon`, `script.Killed` и др.), которые движок вызывает для анимации модели и поведения оружия конкретного юнита. В Lua это таблица `script`, заполняемая в файле из `scripts/`.

**COB** — старый формат скриптов юнитов; Recoil по-прежнему поддерживает `.cob`-скрипты, но `.lua`-скрипты позволяют использовать таблицы, замыкания, корутины и полный синтаксис Lua.

## Зачем это нужно

Когда башня стреляет, нужно:

1. повернуть основание и ствол в сторону цели;
2. дождаться окончания поворота, прежде чем сообщить движку «оружие готово»;
3. воспроизвести отдачу или анимацию выстрела;
4. при уничтожении юнита сообщить движку, какой обломок создать.

Lua unit script делает это через call-in'ы и `Turn`/`WaitForTurn`, используя корутины фреймворка.

## Как это работает

### Назначение и место в архитектуре

Связь простая: описание юнита указывает Lua-файл, загрузчик подставляет таблицу `script`, а файл заполняет её обработчиками. Если загрузчик не подключён, само имя файла в описании ничего не запустит.

??? note "Подробности реализации"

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

- `UnitDef` читает ключ `script` и формирует `scriptName = "scripts/" + <script>`, по умолчанию `<unitName>.cob`. [VERIFIED_SOURCE]
- `CUnitScriptFactory::CreateScript` создаёт **только COB-скрипт**, если расширение `scriptName` равно `"cob"`; для любого другого расширения (включая `.lua`) возвращается `CNullUnitScript`, а комментарий говорит, что Lua-скрипты загружаются позже через `LuaUnitScript::CreateScript`. [VERIFIED_SOURCE]
- Фактическая загрузка `.lua`-скриптов по `script = "foo.lua"` — это **базовый гаджет** `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`, а не C++-движок. Он сканирует `UnitDefs` и ищет файл в `scripts/` (или подкаталогах) по правилам: точное совпадение `scripts/<scriptName>`, затем basename, затем замена `.cob` → `.lua` (точная и basename). [VERIFIED_SOURCE]
- Если игра не подключает `unit_script.lua` (или свой аналог), `.lua`-скрипт не будет загружен, и юнит останется с `CNullUnitScript`. [VERIFIED_SOURCE]

### Как устроен `unit_script.lua`

Для каждого экземпляра юнита создаётся отдельный набор переменных и обработчиков. Поэтому два одинаковых юнита не делят локальную переменную анимации. Если хотите детали загрузки, раскройте блок.

??? note "Подробности реализации"

    1. Гаджет работает только в synced: `if (not gadgetHandler:IsSyncedCode()) then return false end`. [VERIFIED_SOURCE]
    2. `VFSMODE = VFS.ZIP_ONLY`, в dev Lua — `VFS.RAW_ONLY`; `UNITSCRIPT_DIR = (UNITSCRIPT_DIR or "scripts/"):lower()`. [VERIFIED_SOURCE]
    3. `gadget:Initialize()` рекурсивно собирает `*.lua` из `UNITSCRIPT_DIR`, загружает только используемые `UnitDefs[].scriptName` (с ранним обнаружением синтаксических ошибок) и вызывает фейковые `UnitCreated` для уже существующих юнитов (для reload). [VERIFIED_SOURCE]
    4. Для каждого чанка скрипта подставляется `scriptHeader = gamedata/unit_script_header.lua` (без комментариев/переводов строк, чтобы не сбивать номера строк в traceback); заголовок локализует `unitID`, `unitDefID`, `UnitDef`, `UnitScript`, `EmitSfx`, `Move`, `Turn`, `Spin`, `Hide`, `Show`, `WaitFor*`, `Sleep`, `StartThread`, `Signal`, `SetSignalMask` и оси `x_axis=1, y_axis=2, z_axis=3`. [VERIFIED_SOURCE]
    5. На `UnitCreated(unitID, unitDefID)` создаётся отдельное окружение `env` с `unitID`, `unitDefID`, `script = {}`, `_G = env`, `include`, `piece(name...)` (переводит имена в 1-based индексы через `Spring.GetUnitPieceMap`), метатаблица с `__index = prototypeEnv` (копия `System` + `GG`). [VERIFIED_SOURCE]
    6. Чанк выполняется через `CallAsUnitNoReturn(unitID, chunk)` (с `PushActiveUnitID`); ожидается, что скрипт заполнит `env.script` (обычно `function script.Create()`, `function script.AimWeapon(...)` и т.д.). [VERIFIED_SOURCE]
    7. Фреймворк добавляет в `callins` свои `MoveFinished`, `TurnFinished`, `ScaleFinished`, `Destroy`, обрабатывает оружейные `...1/...2/...3` dispatch (если нет общего `AimWeapon`, но есть `AimWeapon1` и т.д.), оборачивает выбранные call-in'ы в `StartThread`, а `AimWeapon`/`AimShield`/`Killed` — в специальные обёртки, затем регистрирует всё через `Spring.UnitScript.CreateScript(unitID, callins)`. [VERIFIED_SOURCE]
    8. После регистрации запускается поток `Create()` (если функция задана): `CallAsUnitNoReturn(unitID, StartThread, callins.Create)`. [VERIFIED_SOURCE]

    > `CLuaUnitScript::Create()` в C++ пуст: «There is no use for Create (Lua code can just call it after Spring.UnitScript.CreateScript)». Запуск `script.Create()` — обязанность фреймворка. [VERIFIED_SOURCE]

### Среда unit-скрипта

- `unitID`, `unitDefID` — ID юнита/дефиниции (доступны как локальные из header); [VERIFIED_SOURCE]
- `piece("turret", "barrel")` — получить 1-based номера кусков модели; `include("file.lua")` — подключить файл относительно `scripts/` с кэшированием и текущим окружением юнита; [VERIFIED_SOURCE]
- `GG` — общая таблица synced-гаджетов (та же, что у `gadget.GG`); `UnitDef` — `UnitDefs[unitDefID]`; [VERIFIED_SOURCE]
- `_G` указывает на окружение юнита (не на глобальную таблицу synced-состояния), поэтому глобальные переменные скрипта изолированы по юниту. [VERIFIED_SOURCE]
- Доступны таблицы движка из `System` (включая `Spring`, `UnitScript`), стандартные библиотеки; `gl` в synced отсутствует, но `UnitScript` и API симуляции есть. [VERIFIED_SOURCE]

### `Spring.UnitScript` API

C++-часть `CLuaUnitScript::PushEntries` регистрирует в `Spring.UnitScript`:

| Функция | Назначение |
|---|---|
| `CreateScript(unitID, callIns)` | заменить скрипт юнита Lua-скриптом из таблицы `callIns` (имя → функция); возвращает `nil`. [VERIFIED_SOURCE] |
| `UpdateCallIn(unitID, callin, func?)` | добавить/заменить/удалить call-in; возвращает functionID/`boolean`. [VERIFIED_SOURCE] |
| `CallAsUnit(unitID, func, ...)` | выполнить функцию в контексте юнита (устанавливает active unit/script), вернуть результаты. [VERIFIED_SOURCE] |
| `GetUnitValue(val, ...)` / `SetUnitValue(val, param)` | чтение/запись COB-значения активного юнита (только внутри call-in'а unit script). [VERIFIED_SOURCE] |
| `SetPieceVisibility(piece, visible)`, `EmitSfx`, `AttachUnit`, `DropUnit`, `Explode`, `ShowFlare` | операции с кусками/эффектами/транспортом. [VERIFIED_SOURCE] |
| `Spin`, `StopSpin`, `Turn`, `Move`, `Scale` | анимации; при отсутствии скорости или `speed == 0` выполняются мгновенно. [VERIFIED_SOURCE] |
| `MultiSetPieceVisibility`, `MultiSpin`, `MultiStopSpin`, `MultiTurn`, `MultiMove`, `MultiExplode`, `MultiScale` | мультиоперации над несколькими кусками. [VERIFIED_SOURCE] |
| `IsInTurn`, `IsInMove`, `IsInSpin`, `IsInScale` | проверка активной анимации куска. [VERIFIED_SOURCE] |
| `WaitForTurn`, `WaitForMove`, `WaitForScale` | C++-вариант возвращает `boolean` (`NeedsWait`), не yield; фреймворк переопределяет их на yield-версии (см. ниже). [VERIFIED_SOURCE] |
| `SetDeathScriptFinished(wreckLevel?)` | вызывается из `Killed`; без аргумента wreckLevel = `-1` (без обломка). [VERIFIED_SOURCE] |
| `GetPieceTranslation`, `GetPieceRotation`, `GetPieceScale`, `GetPiecePosDir` | чтение трансформаций/позиции куска. [VERIFIED_SOURCE] |
| `GetActiveUnitID()` | ID текущего активного юнита (или ничего). [VERIFIED_SOURCE] |

**Backward compatibility:** `GetUnitCOBValue`/`SetUnitCOBValue` фактически регистрируются в таблице **`Spring`** (`Spring.GetUnitCOBValue`, `Spring.SetUnitCOBValue`), а не в `Spring.UnitScript` — проверено runtime: `Spring.UnitScript.GetUnitCOBValue == nil`, `Spring.GetUnitCOBValue == function`. Doc-комментарии при этом называют их `UnitScriptTable.*`; причиной является текущая таблица на стеке при `REGISTER_LUA_CFUNC` после `lua_rawset`. [VERIFIED_RUNTIME] [VERIFIED_SOURCE]

### Что добавляет `unit_script.lua` сверх C++

- `Spring.UnitScript.Hide(piece)` / `Show(piece)` — обёртки над `SetPieceVisibility(piece, false/true)`. [VERIFIED_SOURCE]
- `StartThread(fun, ...)`, `Sleep(milliseconds)`, `SetSignalMask(mask)`, `Signal(mask)` — кооперативные потоки/сон/сигналы. [VERIFIED_SOURCE]
- `CallAsUnit`/`WaitForTurn`/`WaitForMove`/`WaitForScale` переопределяются функциями фреймворка: `CallAsUnit` добавляет `PushActiveUnitID`; `WaitFor*` вызывают C++ `sp_WaitFor*` и при `true` делают `co_yield` вместо простого возврата boolean. [VERIFIED_SOURCE]
- `GetScriptEnv(unitID)` — доступ к окружению юнита; `GetLongestReloadTime(unitID)` — максимальное `reloadTime` оружия в мс. [VERIFIED_SOURCE]
- `MoveFinished`, `TurnFinished`, `ScaleFinished`, `Destroy` добавляются в `callins` каждого юнита. [VERIFIED_SOURCE]

## Практическая реализация: турель с анимацией

### Файлы и UnitDef

Скрипт лежит в `scripts/` внутри архива игры, а UnitDef ссылается на него через `script`:

```lua
-- units/light_turret.lua
return {
  light_turret = {
    name = "Light Turret",
    objectname = "starter_tank.s3o",
    script = "light_turret.lua",
    health = 450,
    canmove = false,
    canattack = true,
    weapons = { { def = "pulse_cannon" } },
  },
}
```

Файл скрипта:

```lua
-- scripts/light_turret.lua
-- Заголовок unit_script_header.lua уже локализует unitID, UnitDef, Turn, WaitForTurn и т.д.

local turret = piece("turret")
local barrel = piece("barrel")

function script.Create()
  -- при необходимости начальная инициализация; Create запускается фреймворком как поток
end

function script.AimWeapon(weaponNum, heading, pitch)
  -- Поворачиваем основание по heading и ствол по pitch.
  -- Turn( piece, axis, destination[, speed] ); углы/скорости — в радианах.
  Turn(turret, y_axis, heading, math.rad(180))
  WaitForTurn(turret, y_axis)

  Turn(barrel, x_axis, pitch, math.rad(120))
  WaitForTurn(barrel, x_axis)

  return true -- оружие наведено
end

function script.FireWeapon(weaponNum)
  -- короткая отдача ствола: откат и возврат
  Move(barrel, z_axis, -0.2, 2.0)
  WaitForMove(barrel, z_axis)
  Move(barrel, z_axis, 0, 2.0)
end

function script.Killed(recentDamage, maxHealth)
  -- Вернуть wreckLevel (например, 1) или nil, если обломок не нужен.
  return 1
end
```

Разбор:

- `piece("turret")` и `piece("barrel")` возвращают 1-based номера кусков модели; имена должны совпадать с именами в S3O.
- `Turn` и `WaitForTurn` — функции из `unit_script_header.lua`/`unit_script.lua`; `WaitForTurn` приостанавливает текущий поток через корутину до окончания анимации.
- `AimWeapon` в фреймворке оборачивается в поток и возвращаемый boolean конвертируется в `Spring.SetUnitWeaponState(..., "aimReady", 1.0/0.0)`. [VERIFIED_SOURCE]
- `FireWeapon` также вызывается в контексте потока; `Move` без скорости/со скоростью 0 выполняется мгновенно, поэтому здесь указана скорость.
- `Killed` возвращает `wreckLevel`; обёртка фреймворка вызывает `SetDeathScriptFinished(wreckLevel)` даже при ошибке. [VERIFIED_SOURCE]

Как проверить:

1. Убедитесь, что `LuaRules/main.lua` подключает `LuaGadgets/gadgets.lua`, который загружает `unit_script.lua` (в базовом контенте он есть).
2. Запустите локальный матч, создайте юнита через `/cheat` и `/give light_turret`, дайте ему цель.
3. Проверьте, что башня поворачивается к цели, а в `infolog.txt` нет ошибок `[LuaUnitScript::RawRunCallIn]`.

> Пример проверен статически; для реального запуска нужен юнит с моделью, кусками `turret`/`barrel`, оружием и `script = "light_turret.lua"` в `UnitDef`. [VERIFIED_SOURCE]

### Минимальный unit script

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

- В базовом фреймворке `AimShield` вызывается с `weaponNum`, а `AimWeapon` — с `(weaponNum, heading, pitch)`; возвращаемый boolean конвертируется в `aimReady`/`shieldEnabled`. [VERIFIED_SOURCE]
- `Hide`/`Show` доступны в скрипте благодаря `unit_script_header.lua`, который берёт их из `Spring.UnitScript.Hide/Show`, добавленных `unit_script.lua`. [VERIFIED_SOURCE]

## Call-in'ы unit script

C++ `CLuaUnitScriptNames` знает 40 именованных call-in'ов (enum `LUAFN_*`); полный список с комментариями сигнатур — в `LuaScriptNames.h`/`LuaScriptNames.cpp`. [VERIFIED_SOURCE]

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
| `Killed(recentDamage, maxHealth)` | возврат `delayedWreckLevel` или `nil`; в фреймворке `script.Killed` возвращает wreckLevel, обёртка сама вызывает `SetDeathScriptFinished`. [VERIFIED_SOURCE] |
| `WindChanged(heading, strength)` | `(number, number)` |
| `ExtractionRateChanged(newRate)` | `(number)` |
| `RockUnit(dirX, dirZ)` | `(number, number)` |
| `MoveRate(curMoveRate)` | `(number)` |
| `setSFXOccupy(curTerrainType)` | `(number)` — имя с маленькой буквы `s` в исходнике |
| `HitByWeapon(dirX, dirZ, weaponDefID, damage)` | возврат нового урона или `nil` |
| `Falling()` / `Landed()` | `()` |
| `QueryLandingPads()` | возвращает таблицу номеров кусков |
| `MoveFinished(piece, axis)` / `TurnFinished(piece, axis)` / `ScaleFinished(piece)` | `()`; служебные call-in'ы фреймворка, возобновляют `WaitFor*` потоки |
| `Create()` | не входит в enum движка; вызывается фреймворком как поток после `CreateScript`. [VERIFIED_SOURCE] |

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

[VERIFIED_SOURCE]

### Оружие

| Call-in | Аргументы / возврат |
|---|---|
| `QueryWeapon(weaponNum)` | `(weaponNum)` → номер куска; C++ передаёт `weaponNum + LUA_WEAPON_BASE_INDEX` (1-based). [VERIFIED_SOURCE] |
| `AimWeapon(weaponNum, heading, pitch)` | `(number, number, number)`; в фреймворке возвращает boolean `aimReady`, который конвертируется в `Spring.SetUnitWeaponState(..., "aimReady", 1.0/0.0)`. [VERIFIED_SOURCE] |
| `AimShield(weaponNum)` | C++ вызывает с `(weaponNum)`; в фреймворке возвращает boolean, конвертируемый в `Spring.SetUnitShieldState(unitID, weaponNum, enabled)`. [VERIFIED_SOURCE] |
| `AimFromWeapon(weaponNum)` | возврат номера куска; C++ передаёт `weaponNum + 1`. [VERIFIED_SOURCE] |
| `FireWeapon(weaponNum)` / `EndBurst(weaponNum)` | `(number)`; передаётся 1-based `weaponNum + LUA_WEAPON_BASE_INDEX`. [VERIFIED_SOURCE] |
| `Shot(weaponNum)` | `(number)` (C++ передаёт `weaponNum + 1`; в текущей версии комментарий о старом COB `Shot()` без аргументов не соответствует вызову). [VERIFIED_SOURCE] |
| `BlockShot(weaponNum, targetUnitID, userTarget)` | C++ вызывает с тремя аргументами: `(weaponNum+1, targetUnitID или nil, userTarget)`; возврат `boolean`. [VERIFIED_SOURCE] |
| `TargetWeight(weaponNum, targetUnitID)` | C++ вызывает с двумя аргументами: `(weaponNum+1, targetUnitID или nil)`; возврат `number` (по умолчанию 1.0). [VERIFIED_SOURCE] |

> В `LuaScriptNames.h` комментарии сигнатур короче фактических вызовов C++; выше указаны сигнатуры по коду `LuaUnitScript.cpp`. [VERIFIED_SOURCE]

### Отличия от COB (из комментария `LuaUnitScript.cpp`)

- Все номера кусков и оси — **1-based** (ось 1=x, 2=y, 3=z); [VERIFIED_SOURCE]
- `Move`: destination/speed в мировых координатах, не в COB-координатах (ось X зеркалится); [VERIFIED_SOURCE]
- `Turn`/`Spin`/`StopSpin`: углы/скорости в радианах; [VERIFIED_SOURCE]
- `GetUnitCOBValue(PLAY_SOUND, ...)` не работает для Lua unit scripts; для звука используйте `Spring.PlaySoundFile` (в unsynced-контексте или через `SendToUnsynced`); [VERIFIED_SOURCE]
- `Killed` принимает `(recentDamage, maxHealth)` вместо `severity`; `severity = recentDamage / maxHealth`; [VERIFIED_SOURCE]
- `SetMaxReloadTime` отсутствует; `QueryLandingPadCount` отсутствует; `QueryLandingPads` возвращает таблицу кусков; `BeginTransport`/`QueryTransport` принимают `unitID`; `TransportDrop` принимает `(unitID, x, y, z)`; в комментарии `AimShield`/`Shot` названы вызываемыми без аргументов (в отличие от COB), но фактические вызовы C++ в этой версии передают 1-based `weaponNum` (см. таблицу выше); добавлены `MoveFinished`/`TurnFinished` (и `ScaleFinished` в enum). [VERIFIED_SOURCE]
- В C++-движке `AimWeapon`/`AimShield` не могут вернуть `aimReady` как COB: для raw `Spring.UnitScript` нужно вызывать `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", 0|1)` / `Spring.SetUnitShieldState(unitID, enabled)` (или с явным `weaponNum`); для `Killed` — `Spring.UnitScript.SetDeathScriptFinished(wreckLevel)`; иначе возможны «zombie units». [VERIFIED_SOURCE]

## Диагностика и вспомогательные функции

- `Spring.GetUnitScriptNames(unitID)` и `Spring.GetUnitScriptPiece(unitID, scriptPiece?)` — чтение карты кусков/имён из Lua (LuaSyncedRead; доступны в synced/unsynced read-контекстах). [VERIFIED_SOURCE]
- При ошибке в call-in'е unit script движок логирует `[LuaUnitScript::RawRunCallIn][<handle>::<callin>] error=... trace=...` и удаляет этот call-in (`RemoveCallIn`), чтобы не спамить/не ломать юнит постоянно. [VERIFIED_SOURCE]
- Если LuaRules/LuaGaia handle освобождается, `CLuaUnitScript::HandleFreed` сбрасывает скрипты, принадлежавшие этому handle, на `CNullUnitScript`. [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `.lua`-скрипт не работает, юнит без анимации | `unit_script.lua` не подключён или файл не найден в `scripts/`. | Убедитесь, что synced-гаджет загружен, а `UnitDef.script` указывает на существующий файл. |
| `attempt to call global 'Turn' (a nil value)` | Скрипт запущен вне unit-скрипта (нет header/окружения) или имя файла не подхвачено фреймворком. | Запускайте код как unit script через `script = "file.lua"`. |
| `AimWeapon` возвращает `nil`/ошибку, оружие не стреляет | Нужно вернуть `true`, когда наведение готово; `WaitForTurn` вызывается вне потока. | Возвращайте boolean; `WaitFor*` — только внутри обёрнутого call-in'а/потока. |
| Ошибка `attempt to yield across metamethod/C-call boundary` | `WaitForTurn`/`Sleep` вызваны внутри C-вызова. | Не делайте yield через C-границу. |
| После ошибки в call-in'е он перестал вызываться | Движок удаляет call-in после ошибки (`RemoveCallIn`). | Проверьте лог `[LuaUnitScript::RawRunCallIn]` и исправьте причину. |
| Юнит остаётся «зомби» после смерти | В raw-скрипте не вызван `SetDeathScriptFinished`, либо `Killed` вернул неверное значение. | Фреймворк вызывает `SetDeathScriptFinished(wreckLevel)`; для raw API вызывайте вручную. |
| `Spring.UnitScript.GetUnitCOBValue == nil` | Функции лежат в `Spring.GetUnitCOBValue`/`SetUnitCOBValue`. | Обращайтесь к `Spring.GetUnitCOBValue`. |
| `Arm`/`Aim` ошибается на номере оружия | В Lua unit script номера оружия 1-based. | Проверьте индексацию `weaponNum` и `QueryWeapon`. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`CLuaUnitScript` (`rts/Sim/Units/Scripts/LuaUnitScript.cpp`).** Наследует `CUnitScript`; хранит `scriptIndex`, `scriptNames`, активный `unit`/`script`, `activeUnitID`; `RawRunCallIn` устанавливает контекст и вызывает `CLuaHandle::RunCallInLUS`; при ошибке логирует `[LuaUnitScript::RawRunCallIn][<handle>::<callin>] error=... trace=...` и удаляет call-in. `Create()` пуст; `CreateScript` регистрирует таблицу callins; `CallAsUnit` и `WaitFor*` — C++-реализации (`WaitFor*` возвращают boolean `NeedsWait`), которые фреймворк переопределяет на yield-версии. `PushEntries` регистрирует `Spring.UnitScript.*`, а `GetUnitCOBValue`/`SetUnitCOBValue` попадают в `Spring` из-за текущей таблицы на стеке при `REGISTER_LUA_CFUNC` после `lua_rawset`. `HandleFreed` сбрасывает скрипты handle на `CNullUnitScript`. Сохранение сейва сериализует только `scriptIndex`/`scriptNames` и признак `isLuaGaia`; активные потоки фреймворка не сохраняются.

    **`unit_script.lua`.** Synced-only гаджет; `UNITSCRIPT_DIR = "scripts/"`; `VFSMODE = VFS.ZIP_ONLY` (dev: `VFS.RAW_ONLY`); подставляет `gamedata/unit_script_header.lua` перед каждым чанком; создаёт окружение юнита с `piece`, `include`, `GG`, `UnitDef`, `_G = env`; `CallAsUnitNoReturn` выполняет чанк и `Create()`; оборачивает call-in'ы через `StartThread`/`Wrap`/`Wrap_AimWeapon`/`Wrap_AimShield`/`Wrap_Killed`. `Wrap_AimWeapon` конвертирует boolean в `SetUnitWeaponState(unitID, weaponNum, "aimReady", 1.0/0.0)`, `Wrap_AimShield` — в `SetUnitShieldState(unitID, weaponNum, enabled)`, `Wrap_Killed` вызывает `SetDeathScriptFinished(wreckLevel)` даже при ошибке через `SetOnError`.

    **`LuaScriptNames`.** `enum LUAFN_*` содержит 40 именованных call-in'ов; комментарии в `LuaScriptNames.h` короче фактических сигнатур C++ в `LuaUnitScript.cpp` (например, `Shot`, `BlockShot`, `TargetWeight`, `AimShield`).

    **Куски модели.** Номера кусков и оси 1-based; `Spring.GetUnitScriptNames`/`GetUnitScriptPiece` из `LuaSyncedRead` дают карту имён и индексов.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Архитектура и загрузка: [LuaUnitScript.cpp:1033-1094](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1033), [unit_script.lua:26-41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L26), [UnitDef.cpp:649-650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L649), [UnitScriptFactory.cpp:28-45](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28), [UnitScriptFactory.cpp:33-37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L33), [unit_script.lua:532-570](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L532), [unit_script.lua:39-41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L39), [unit_script.lua:130-140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L130), [unit_script.lua:532-578](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L532), [unit_script.lua:473-476](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L473), [unit_script_header.lua:1-57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua#L1), [unit_script.lua:690-726](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L690), [unit_script.lua:728-730](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L728), [unit_script.lua:732-793](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L732), [unit_script.lua:805-809](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L805), [LuaUnitScript.cpp:621-626](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L621).
    - Среда и API: [unit_script.lua:703-708](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L703), [unit_script.lua:713-723](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L713), [unit_script.lua:495-501](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L495), [unit_script_header.lua:7-9](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua#L7), [unit_script_header.lua:18-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unit_script_header.lua#L18), [unit_script.lua:710-711](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L710), [LuaHandleSynced.cpp:498-521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L498), [LuaUnitScript.cpp:1154-1186](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1154), [LuaUnitScript.cpp:1189-1218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1189), [LuaUnitScript.cpp:1221-1257](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1221), [LuaUnitScript.cpp:1317-1388](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1317), [LuaUnitScript.cpp:1391-1517](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1391), [LuaUnitScript.cpp:1525-1668](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1525), [LuaUnitScript.cpp:1575-1600](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1575), [LuaUnitScript.cpp:1669-1723](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1669), [LuaUnitScript.cpp:1738-1795](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1738), [LuaUnitScript.cpp:1798-1866](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1798), [unit_script.lua:338-360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L338), [LuaUnitScript.cpp:1869-1889](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1869), [LuaUnitScript.cpp:1892-1975](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1892), [LuaUnitScript.cpp:1980-1995](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1980), [LuaUnitScript.cpp:1087-1091](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1087), [LuaUnitScript.cpp:1297-1314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1297), [unit_script.lua:443-449](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L443), [unit_script.lua:363-441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L363), [unit_script.lua:306-360](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L306), [unit_script.lua:451-468](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L451), [unit_script.lua:732-736](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L732).
    - Call-in'ы: [LuaScriptNames.h:12-60](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.h#L12), [LuaScriptNames.cpp:17-63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp#L17), [LuaScriptNames.h:31-43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.h#L31), [LuaScriptNames.cpp:36-48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaScriptNames.cpp#L36), [LuaUnitScript.cpp:629-668](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L629), [unit_script.lua:631-646](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L631), [LuaUnitScript.cpp:850-854](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L850), [unit_script.lua:586-610](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586), [LuaUnitScript.cpp:857-861](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L857), [LuaUnitScript.cpp:864-868](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L864), [unit_script.lua:613-628](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L613), [LuaUnitScript.cpp:871-875](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L871), [LuaUnitScript.cpp:1018-1019](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1018), [LuaUnitScript.cpp:878-883](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L878), [LuaUnitScript.cpp:886-906](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L886), [LuaUnitScript.cpp:909-928](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L909), [LuaUnitScript.cpp:850-928](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L850), [unit_script.lua:586-628](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L586).
    - Отличия от COB: [LuaUnitScript.cpp:107-144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L107), [LuaUnitScript.cpp:108-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L108), [LuaUnitScript.cpp:112-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L112), [LuaUnitScript.cpp:113-115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L113), [LuaUnitScript.cpp:128-130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L128), [LuaUnitScript.cpp:131-144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L131), [LuaUnitScript.cpp:864-883](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L864), [LuaUnitScript.cpp:115-125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L115), [LuaSyncedCtrl.cpp:3441-3448](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3441).
    - Диагностика: [LuaSyncedRead.cpp:9235-9307](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9235), [LuaUnitScript.cpp:975-1000](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L975), [LuaUnitScript.cpp:298-319](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L298), [CMakeLists.txt:110-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/CMakeLists.txt#L110).

## Связанные материалы

- [coroutines.md](coroutines.md) — как `WaitForTurn`/`Sleep` используют корутины.
- [luarules.md](luarules.md) — как synced-гаджеты подключаются к `LuaRules`.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — вызовы `Spring.UnitScript` из C++.
- [../animations/](../animations/index.md) — примеры анимаций, piece-иерархии и оружейных call-in'ов.
- [../definitions/unitdefs/index.md](../definitions/unitdefs/index.md) — свойства UnitDef, включая `script`.

## Следующий шаг

Изучите [взаимодействие Lua и C++](lua-cpp-interaction.md), чтобы понимать, как устроены вызовы `Spring.UnitScript` и других API под капотом.
