# Анимации и Unit Scripts

**Статус:** `VERIFIED_SOURCE` (`rts/Sim/Units/Scripts/*`, `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`). Описание относится к Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

Здесь объясняется, как заставить части модели двигаться и реагировать на события: как подключить Lua Unit Script, как работает `Create`/`AimWeapon`, как проверить анимацию в игре. Для внутреннего устройства COB/Lua VM и полного списка call-in'ов — ссылки на остальные страницы раздела.

## Что это такое

**Unit Script** (скрипт юнита) — программа, управляющая анимацией частей модели (`piece`) и реакцией юнита на события симуляции: движение, повороты, выстрелы, постройку, транспорт, смерть.

В Recoil Engine одновременно поддерживаются два вида скриптов:

1. **COB (TA-совместимый бинарный байткод)** — интерпретируется `CCobEngine`/`CCobThread`; загружается только для `UnitDef.scriptName`, расширение которого `.cob`. Исходники BOS в движке не компилируются: нужен готовый `.cob`.
2. **Lua Unit Scripts (LUS)** — Lua-функции, зарегистрированные через `Spring.UnitScript.CreateScript(unitID, callIns)` в synced-контексте (`LuaRules`/`LuaGaia`). Штатный путь — гаджет `unit_script.lua`, который загружает `scripts/*.lua`, создаёт окружение юнита, оборачивает call-in'ы в корутины и предоставляет `piece()`, `WaitForTurn`, `Sleep`, `StartThread` и т. д.

Оба вида реализуют общий интерфейс `CUnitScript` (`rts/Sim/Units/Scripts/UnitScript.h`).

## Зачем это нужно

Без скрипта юнит статичен: даже если у модели есть башня и ствол, они не будут наводиться на цель и откатываться при выстреле. Unit Script нужен, чтобы:

- вращать башню и наклонять ствол по направлению к цели (`AimWeapon`, `Turn`);
- прятать/показывать части (`Hide`/`Show`) — например, стойки шасси или рампу;
- запускать отдачу при выстреле (`FireWeapon`) и возвращать орудие в исходное положение;
- реагировать на движение, активацию, строительство, транспорт и гибель (`StartMoving`, `Activate`, `Killed` и т. д.);
- проигрывать зацикленные анимации (вращение ротора, шаг пехоты, открытие дверей).

Учебные примеры: [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md) (башня и `AimWeapon`), [07-animated-unit](../projects/07-animated-unit.md) (ротор, `Spin`, `StartThread`, `Move`/`Turn`).

## Как это работает

```mermaid
flowchart TD
  UD["UnitDef.script = tank.lua"] --> F["CUnitScriptFactory::CreateScript"]
  F -->|".cob найден"| COB["CCobInstance"]
  F -->|"расширение .lua / иное"| N["CNullUnitScript"]
  G["Гаджет LuaRules/Gadgets/unit_script.lua"] -->|"UnitCreated → scripts/tank.lua"| LUS["CLuaUnitScript"]
  G -->|"Spring.UnitScript.CreateScript"| LUS
  LUS --> E["CUnitScriptEngine"]
  COB --> E
  E --> T["TickAllAnims: обновление pos/rot/scale частей"]
```

1. В `UnitDef` задаётся имя скрипта: `script = "tank.lua"` (движок формирует `scripts/tank.lua`).
2. Для `.lua` движковый `CUnitScriptFactory` сразу возвращает `CNullUnitScript`; Lua-скрипт подключает **гаджет-фреймворк** `unit_script.lua` из basecontent.
3. При `UnitCreated` фреймворк выполняет файл скрипта, находит таблицу `script`, регистрирует её call-in'ы через `Spring.UnitScript.CreateScript` и запускает `script.Create()` в отдельном потоке (корутине).
4. Движок вызывает call-in'ы по событиям (`AimWeapon`, `FireWeapon`, `StartMoving`, `Killed` и др.). Скрипт меняет локальные трансформации частей (`Turn`, `Move`, `Spin`, `Scale`, `Hide`), а движок каждый тик пересчитывает матрицы частей.
5. Анимациями обоих видов тикает `CUnitScriptEngine` (`UnitScriptEngine.cpp#L130-L170`): многопоточная фаза `TickAllAnims` двигает `anims`, затем в одном потоке `TickAnimFinished` снимает завершённые анимации и вызывает `AnimFinished` (для Lua — `MoveFinished`/`TurnFinished`/`ScaleFinished`).

## Практическая реализация

### 1. Подготовьте модель с именованными частями

Модель должна содержать части, к которым будет обращаться скрипт. Для танка нужны как минимум `base`, `turret`, `barrel` (имена задаются в S3O/glTF). Pivot части — её локальный origin; вращение башни идёт вокруг origin части `turret`.

Пример S3O из проекта 06: `base → turret (offset 0,10,-2) → barrel (offset 0,4,6)`.

### 2. Подключите фреймворк

Скопируйте обёртку из проекта 07/06 в `LuaRules/Gadgets/unit_script.lua`:

```lua
-- Загрузчик штатного Lua Unit Script framework из basecontent.
-- UNITSCRIPT_DIR — каталог, в котором framework ищет scripts/*.lua.
UNITSCRIPT_DIR = "scripts/"
return VFS.Include("luagadgets/gadgets/unit_script.lua", gadget, VFS.BASE)
```

Без этой обёртки файл `scripts/tank.lua` сам по себе не загрузится: `unit_script.lua` есть в basecontent, но подключается гаджетом игры.

### 3. Опишите `UnitDef` и скрипт

Файл `units/tank.lua`:

```lua
return {
    tank = {
        name = "Tutorial Tank",
        description = "Танк с вращающейся башней",
        objectname = "tank.s3o",
        script = "tank.lua", -- ищется в scripts/

        health = 900,
        metalcost = 180,
        energycost = 120,
        buildtime = 18,
        canmove = true,
        speed = 85,
        turnrate = 900,
        movementclass = "tank_small",
        canattack = true,
        weapons = { { name = "tank_cannon" } },
        sightdistance = 420,
        explodeas = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

Файл `scripts/tank.lua` (полный пример — ниже).

### 4. Проверка в игре

1. Запустите проект (например, [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md)) на карте с двумя командами.
2. Спавните танк (`/give tank`) и прикажите атаковать цель. Ожидаемый результат: башня поворачивается к цели, ствол наклоняется по углу места; после выстрела срабатывает `FireWeapon`.
3. Проверьте `infolog.txt`: не должно быть `piece not found: ...`, синтаксических ошибок Lua или `attempt to yield across metamethod/C-call boundary`.
4. Список частей можно вывести из гаджета:

```lua
local pieces = Spring.GetUnitPieceList(unitID)
Spring.Echo("pieces:", pieces and table.concat(pieces, ", ") or "none")
```

5. В консоли LuaUI можно отладить имена/индексы частей через `Spring.GetUnitPieceMap(unitID)`.

## Пример кода

Полный скрипт танка с `Create` и `AimWeapon` (аналогичен `scripts/tank.lua` проекта 06). Файл лежит в `scripts/tank.lua`; окружение с `piece`, `Turn`, `WaitForTurn`, `Sleep`, `StartThread`, `Signal`, `x_axis`, `y_axis`, `z_axis` создаёт фреймворк.

### Часть 1. Кэширование частей

```lua
-- piece() вызывается один раз при загрузке файла, индексы кэшируются
local turret = piece("turret")
local barrel = piece("barrel")

local SIG_AIM = 2
local AIM_SPEED = 4.0 -- рад/с
```

`piece("turret")` возвращает **1-based** номер части из `Spring.GetUnitPieceMap(unitID)`. Если части нет в модели, при загрузке скрипта возникнет ошибка `piece not found: turret`.

### Часть 2. `Create`

```lua
function script.Create()
    -- Начальная ориентация задана моделью; можно запустить Spin/скрыть части
end
```

Фреймворк вызывает `Create` после регистрации call-in'ов и запускает его в потоке — поэтому внутри `Create` можно использовать `WaitForTurn`/`Sleep`/`StartThread`. Сам движок `Create` для Lua-скрипта не вызывает.

### Часть 3. `AimWeapon` и возврат в исходное положение

```lua
local function RestoreAfterDelay()
    Sleep(1500)
    Turn(turret, y_axis, 0, AIM_SPEED)
    Turn(barrel, x_axis, 0, AIM_SPEED)
    WaitForTurn(turret, y_axis)
    WaitForTurn(barrel, x_axis)
end

function script.AimWeapon(weaponNum, heading, pitch)
    Signal(SIG_AIM)
    SetSignalMask(SIG_AIM)

    -- heading — вокруг Y, pitch — вокруг X (радианы, система координат юнита)
    Turn(turret, y_axis, heading, AIM_SPEED)
    Turn(barrel, x_axis, -pitch, AIM_SPEED)
    WaitForTurn(turret, y_axis)
    WaitForTurn(barrel, x_axis)

    StartThread(RestoreAfterDelay)
    return true -- framework выставит aimReady = 1
end
```

Фреймворк оборачивает `AimWeapon` в поток и после возврата вызывает `Spring.SetUnitWeaponState(unitID, weaponNum, "aimReady", result and 1 or 0)`. Возврат `true` означает, что орудие наведено.

### Часть 4. Точки выстрела и `FireWeapon`

```lua
function script.QueryWeapon(weaponNum)
    return barrel -- откуда вылетает снаряд
end

function script.AimFromWeapon(weaponNum)
    return turret -- откуда строится линия наведения
end

function script.FireWeapon(weaponNum)
    -- Вызывается в потоке framework: можно ждать анимацию отдачи
end
```

`QueryWeapon`/`AimFromWeapon` должны возвращать валидные 1-based номера частей (или `-1`, если точки нет). Для многопушечных юнитов можно определять обобщённые `QueryWeapon(weaponNum)` или по-оружейные `QueryWeapon1`, `AimWeapon1` и т. д.

### Часть 5. `Killed`

```lua
function script.Killed(recentDamage, maxHealth)
    return 1 -- wreckLevel: 1 — первый обломок; -1/nil — без обломка
end
```

Фреймворк сам вызовет `SetDeathScriptFinished(wreckLevel)` после возврата. Не смешивайте возврат числа и ручной вызов `SetDeathScriptFinished` в одном `Killed`.

## Описание параметров

### Ключевые call-in'ы Lua Unit Scripts

| Call-in | Аргументы | Возврат | Когда вызывается |
| --- | --- | --- | --- |
| `Create` | — | — | Фреймворк после регистрации скрипта (не движок); выполняется в потоке |
| `AimWeapon` | `weaponNum, heading, pitch` | `true/false` | Наведение орудия; `heading`/`pitch` в радианах |
| `AimShield` | `weaponNum` | `true/false` | Управление щитом |
| `FireWeapon` | `weaponNum` | — | Выстрел (в потоке framework) |
| `Shot` | `weaponNum` | — | Перед каждым снарядом очереди |
| `EndBurst` | `weaponNum` | — | Конец очереди |
| `BlockShot` | `weaponNum, targetUnitID, userTarget` | `true` — блокировать | Перед выстрелом |
| `QueryWeapon` | `weaponNum` | `piece` (1-based) | Точка дула |
| `AimFromWeapon` | `weaponNum` | `piece` (1-based) | Точка наведения |
| `Killed` | `recentDamage, maxHealth` | `wreckLevel` или `nil` | Гибель юнита (в потоке framework) |
| `StartMoving` / `StopMoving` | `reversing` / — | — | Синхронные, **не** в потоке |
| `Activate` / `Deactivate` | — | — | Включение/выключение (не в потоке) |
| `StartBuilding` / `StopBuilding` | `heading, pitch` / — | — | Строительство (в потоке) |
| `TransportDrop` и др. | см. [events-callins.md](events-callins.md) | — | Транспорт (в потоке) |

Полный список 40 call-in'ов и точные условия вызова — [events-callins.md](events-callins.md).

### Параметры анимаций (`Turn`/`Move`/`Spin`/`Scale`)

| Параметр | Тип | По умолчанию | Назначение | Пример |
| --- | --- | --- | --- | --- |
| `piece` | number | — | 1-based индекс части из `piece()` | `piece("turret")` |
| `axis` | number | — | `x_axis=1`, `y_axis=2`, `z_axis=3` | `Turn(turret, y_axis, heading, 4.0)` |
| `dest` | number | — | Цель: радианы для `Turn`, elmo для `Move`, масштаб для `Scale` | `Move(arm, y_axis, 5.0, 1.0)` |
| `speed` | number | `0` (мгновенно) | Скорость изменения; при `0`/отсутствии — `*Now` без анимации и без ожидания | `Spin(rotor, y_axis, math.rad(90))` |
| `accel`/`decel` | number | — | Ускорение/замедление для `Spin`/`StopSpin` | `StopSpin(rotor, y_axis, 5.0)` |

### Файлы и каталоги

| Путь | Назначение |
| --- | --- |
| `units/<unit>.lua` | `UnitDef.script = "<name>.lua"` |
| `scripts/<name>.lua` | Lua Unit Script (ищется в `UNITSCRIPT_DIR`) |
| `LuaRules/Gadgets/unit_script.lua` | Обёртка-загрузчик фреймворка из basecontent |
| `objects3d/*.s3o` | Модель с именованными pieces |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `piece not found: turret` | В модели нет части с таким именем | Сверить `Spring.GetUnitPieceList(unitID)` и имена в S3O/glTF |
| Скрипт не выполняется | Нет обёртки `LuaRules/Gadgets/unit_script.lua` или неверный `UNITSCRIPT_DIR` | Скопировать обёртку; проверить `script = "tank.lua"` в `UnitDef` |
| `attempt to yield` / ошибка корутины | `WaitFor*`/`Sleep` вызваны вне потока (например, в `StartMoving`) | Запускать такие вызовы через `StartThread` или из `Create`/`AimWeapon`/`thread_wrap`-call-in'ов |
| Башня вращается вокруг неправильной точки | Геометрия части смещена от её origin/pivot | Сделать pivot отдельной частью с offset; вершины относительно origin |
| `AimWeapon` не наводит | Не возвращён `true` или неверный знак/оси | Проверить возврат и `Turn(turret, y_axis, heading)`, `Turn(barrel, x_axis, -pitch)` |
| Орудие «застревает» после выстрела | `RestoreAfterDelay` не прерывается новым `AimWeapon` | Использовать `Signal(SIG_AIM)` + `SetSignalMask(SIG_AIM)` |
| `Destroy` не вызывается | Фреймворк перезаписывает `Destroy` своей очисткой | Не определяйте `script.Destroy` |
| `Killed` возвращает число и вызывает `SetDeathScriptFinished` | Двойное завершение | Использовать что-то одно |
| `Spin`/`Turn` в цикле без `Sleep` вешает симуляцию | Бесконечный цикл без yield | Добавить `Sleep(ms)` или `WaitFor*` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Архитектура скриптов**

    - `CUnitScriptFactory::CreateScript` создаёт `CCobInstance` только при расширении `.cob` и наличии файла; иначе возвращает `CNullUnitScript`. Для Lua-скриптов используется `CUnitScriptFactory::CreateLuaScript` через `Spring.UnitScript.CreateScript`.
    - `CUnitScript` (`UnitScript.h`) — общий интерфейс: `rootPiece`, `pieces`, `SafeGetPiece`, `anims`, `GetUnitVal`/`SetUnitVal`, `EmitSfx`/`Explode`, транспортные хуки.
    - `CUnitScriptEngine` (`UnitScriptEngine.cpp`): `TickAllAnims` (MT-фаза, обновляет анимации и «грязные» матрицы) и `TickAnimFinished` (ST-фаза, вызывает `AnimFinished` и удаляет скрипт из списка анимируемых при отсутствии анимаций).
    - `CLuaUnitScript` (`LuaUnitScript.cpp`) вызывает Lua-функции, зарегистрированные в `CreateScript`; движковый `Create` для Lua — no-op (его вызывает только фреймворк `unit_script.lua`).

    **COB и Lua**

    - COB: `CCobThread` — стековая VM с опкодами из `CobOpCodes.h`, состояниями `Run`/`Sleep`/`WaitTurn`/`WaitMove`/`WaitScale`/`Dead`, единицы `COBSCALE = 65536`; потоки исполняются в симуляционном потоке через `CCobEngine::Tick`.
    - Lua: `unit_script.lua` на `Initialize` сканирует `UNITSCRIPT_DIR` (`VFS.DirList(..., true)`), для каждого `UnitDef` ищет файл по `scriptName` (точное имя, basename, замена `.cob`→`.lua`), при `UnitCreated` выполняет скрипт в окружении юнита (`unitID`, `unitDefID`, `UnitDef`, `script`, `_G`, `piece`, `include`, `System`/`GG`), регистрирует call-in'ы и запускает `Create` в корутине.
    - `thread_wrap` во фреймворке: `RockUnit`, `Falling`, `Landed`, `BeginTransport`, `TransportPickup`, `StartUnload`, `EndTransport`, `TransportDrop`, `StartBuilding`, `StopBuilding`, `FireWeapon`. Отдельно оборачиваются `Create`, `Killed`, `AimWeapon`, `AimShield`. `StartMoving`, `StopMoving`, `Activate`, `Deactivate`, `Shot`, `EndBurst`, `QueryWeapon`, `AimFromWeapon`, `BlockShot`, `TargetWeight` синхронные.
    - `Wrap_Killed` вызывает `SetOnError(Spring.UnitScript.SetDeathScriptFinished)` до вызова и `SetDeathScriptFinished(wreckLevel)` после возврата; `Wrap_AimWeapon`/`Wrap_AimShield` вызывают `SetUnitWeaponState(..., "aimReady", ...)`/`SetUnitShieldState`.
    - Потоки Lua кооперативные: `Sleep` кладёт поток в `sleepers[frame + floor(ms/33)]`, `WaitFor*` — в `waitingForMove/Turn/Scale` по ключу `piece*3+axis`; `StartThread` запускает корутину немедленно; `Signal` удаляет ожидающие потоки по `signal_mask` (числовому — побитово, иному — по равенству).

    **Ключевые исходники**

    - [`rts/Sim/Units/Scripts/UnitScript.h#L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.h#L15) — интерфейс и типы анимаций.
    - [`rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28) — выбор COB/Lua/Null.
    - [`rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L130-L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L130) — тик анимаций.
    - [`rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1033-L1090`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1033) — таблица `Spring.UnitScript`.
    - [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L25) — Lua unit-script framework.

??? info "Источники и проверка достоверности"
    - Статус `VERIFIED_SOURCE`: исходники `rts/Sim/Units/Scripts/*`, `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`.
    - Примеры: [06-tank-rotating-turret](../projects/06-tank-rotating-turret.md) и [07-animated-unit](../projects/07-animated-unit.md) — статически проверены и прогнаны в headless-режиме (`VERIFIED_RUNTIME` для загрузки); визуальная анимация в графическом матче не проверялась (`PARTIAL`).

## Карта раздела

| Страница | Содержание |
| --- | --- |
| [cob-bos.md](cob-bos.md) | Формат COB, BOS, opcodes, Recoil-расширения, отличия от Lua |
| [lua-unit-scripts.md](lua-unit-scripts.md) | `Spring.UnitScript`, низкоуровневый API и штатный framework `unit_script.lua` |
| [model-pieces.md](model-pieces.md) | `LocalModelPiece`, иерархия частей, индексация, трансформации, API |
| [signals-threads.md](signals-threads.md) | Потоки COB (`START`, `SLEEP`, `WAIT_*`, `SIGNAL`) и корутины Lua |
| [events-callins.md](events-callins.md) | Все 40 call-in'ов Lua Unit Scripts: аргументы, возвраты, моменты вызова |
| [examples.md](examples.md) | Примеры Lua-скриптов: турель, шасси, пехота, двери, транспорт, смерть |
| [performance.md](performance.md) | Архитектурные факторы производительности и рекомендации |

## Связанные материалы

- [Сгенерированный справочник `Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md) · [Таблица call-in'ов](../lua-api/call-ins/unit-script-callins.md)
- [Оружие: скриптовая логика](../weapons/custom-logic.md) · [Юниты: движение](../units/movement-basics.md) · [Транспорт](../units/transports.md) · [Смерть и обломки](../units/wrecks-and-death.md)
- [Определения `UnitDef`: `script`, `scriptName`](../definitions/unitdefs/index.md)
- [Модели и pieces](../models/model-pieces.md) · [Проект 06](../projects/06-tank-rotating-turret.md) · [Проект 07](../projects/07-animated-unit.md)

## Следующий шаг

Чтобы анимации корректно сталкивались и выделялись, изучите объёмы столкновения частей и юнита — переходите к разделу [Коллизии](../collision/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Материалы](../materials/index.md){ .md-button }

[Далее: Коллизии →](../collision/index.md){ .md-button .md-button--primary .lesson-next }

</div>
