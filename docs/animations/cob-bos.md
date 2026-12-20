# COB и BOS

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Sim/Units/Scripts/CobFile.cpp`, `CobFile.h`, `CobInstance.h/.cpp`, `CobThread.cpp`, `CobOpCodes.h`, `CobScriptNames.cpp`, `UnitScriptFactory.cpp`). **Частично `PARTIAL`:** движок не содержит компилятора BOS → COB, поэтому синтаксис исходного BOS здесь не проверялся; описан только загружаемый бинарный формат COB и его интерпретация.

Страница описывает поддержку TA-совместимых скриптов COB: когда они загружаются, какие опкоды/единицы используются, как имена call-in'ов и частей сопоставляются с моделью и чем COB отличается от Lua Unit Scripts.

## Что поддерживается

- `CUnitScriptFactory::CreateScript` создаёт `CCobInstance`, только если `UnitDef.scriptName` (по умолчанию `scripts/<unitName>.cob`, либо `scripts/<значение поля script>`) имеет расширение `.cob` и файл найден в VFS через `CCobFileHandler`.
- Если файл `.cob` не найден — логируется предупреждение и возвращается `CNullUnitScript`.
- Если расширение не `.cob` (например, `.lua`), движок на этом этапе возвращает `CNullUnitScript`; Lua-скрипт может быть позже подключён гаджетом `unit_script.lua` через `Spring.UnitScript.CreateScript`.
- **Компилятора BOS в движке нет** (`tools/` не содержит `bos2cob`); исходный `.bos` напрямую не загружается. Нужен `.cob`, собранный внешним компилятором (например, `scriptc`/`bosc`), либо игра может использовать Lua Unit Script.
- `CCobFile` разбирает бинарный заголовок TA COB (`VersionSignature` 4 для TA, 6 для TA:K; для version 6 дополнительно читаются имена звуков), списки скриптов, частей модели, статических переменных и байткод.

## Байткод и интерпретация

`CCobThread` — стековая виртуальная машина с отдельными стеком данных и стеком вызовов; опкоды определены в `rts/Sim/Units/Scripts/CobOpCodes.h`. Основные группы:

| Группа | Опкоды (примеры) | Назначение |
| --- | --- | --- |
| Части модели | `MOVE`, `TURN`, `SPIN`, `STOP_SPIN`, `MOVE_NOW`, `TURN_NOW`, `SCALE`, `SCALE_NOW`, `SHOW`, `HIDE`, `CACHE`, `DONT_CACHE`, `SHADE`, `DONT_SHADE` | Запуск/остановка анимаций и видимость частей |
| Ожидание | `WAIT_TURN`, `WAIT_MOVE`, `WAIT_SCALE`, `SLEEP` | Приостановка потока до завершения анимации/времени |
| Стек/переменные | `PUSH_CONSTANT`, `PUSH_LOCAL_VAR`, `POP_LOCAL_VAR`, `PUSH_STATIC`, `POP_STATIC`, `CREATE_LOCAL_VAR`, `POP_STACK` | Локальные/статические переменные, аргументы |
| Арифметика/логика | `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `BITWISE_AND/OR/XOR/NOT`, сравнения, `LOGICAL_AND/OR/XOR/NOT`, `RAND` | Вычисления; `MOD` и побитовые операции — расширения Recoil |
| Вызовы/потоки | `CALL`, `REAL_CALL`, `LUA_CALL`, `BATCH_LUA`, `RETURN`, `JUMP`, `JUMP_NOT_EQUAL`, `START`, `SIGNAL`, `SET_SIGNAL_MASK` | Вызовы функций, ветвления, новые потоки и сигналы |
| Значения юнита | `GET_UNIT_VALUE`, `GET`, `SET` | Чтение/запись констант через `GetUnitVal`/`SetUnitVal` |
| Эффекты/привязка | `EMIT_SFX`, `EXPLODE`, `PLAY_SOUND`, `ATTACH`, `DROP` | SFX, уничтожение части, звук, транспорт |
| Lua-интеграция | `SIGNATURE_LUA`, `LUA_CALL`, `BATCH_LUA`, `LUA0..LUA9` | Вызовы Lua из COB и возвраты в COB |

**Единицы измерения COB:** `COBSCALE = 65536` (1.0 в COB = 65536; полный оборот = 65536 угловых единиц), `RAD2TAANG = 32768/π`, `TAANG2RAD = π/32768`. При преобразовании в анимации движка `CCobInstance` учитывает нестандартную ориентацию осей TA: например, для `Turn`/`TurnNow` по оси Y (`axis == 1` в C++/COB 0-based) знак угла инвертируется, для `Move` по X (`axis == 0`) знак смещения инвертируется.

## Соответствие call-in'ов

Имена функций COB сопоставляются с числовыми индексами `COBFN_*` в `CobFile` при загрузке; таблица имён — `rts/Sim/Units/Scripts/CobScriptNames.cpp`. Базовые call-in'ы:

- `Create`, `Destroy`, `StartMoving(reversing)`, `StopMoving`, `Activate`, `Deactivate`, `Killed`, `SetDirection(heading)`, `SetSpeed(speed)`, `RockUnit(z,x)`, `HitByWeapon(z,x)`, `HitByWeaponId(z,x,weaponDefID,damage) -> newDamage` (проценты), `MoveRate0..MoveRate3`, `setSFXoccupy(type)`, `Falling`, `Landed`, `Go`.
- Транспорт/строительство: `QueryLandingPadCount`, `QueryLandingPad`, `BeginTransport(height*65536)`, `QueryTransport(height*65536) -> piece`, `TransportPickup(unitID)`, `TransportDrop(unitID, PACKXZ(x,z))`, `StartUnload`, `EndTransport`, `SetMaxReloadTime(ms)`, `StartBuilding(heading,pitch)` (у фабрики без аргументов), `StopBuilding`, `QueryNanoPiece`, `QueryBuildInfo`.
- Оружие: для `i = 0..MAX_WEAPONS_PER_UNIT-1` имена с суффиксом `1..N`: `QueryWeaponN`, `AimWeaponN(heading,pitch)`, `AimFromWeaponN`, `FireWeaponN`, `EndBurstN`, `ShotN(0)`, `BlockShotN(targetUnitID, userTarget)`, `TargetWeightN(targetUnitID)`. `AimShieldN` использует ту же функцию, что и `AimWeaponN` (вызывается с `heading=0, pitch=0`, результат 0/1 включает/выключает щит). Поддерживаются legacy-имена `QueryPrimary`/`AimPrimary`/`AimFromPrimary`/`FirePrimary` и `*Secondary`/`*Tertiary`.

При создании `CCobInstance::Create()` вызывает `Create`, затем `SetMaxReloadTime(maxReloadMs)`, где `maxReloadMs` вычисляется по максимальному `reloadTime` оружия юнита. Результаты `AimWeaponN`/`AimShieldN` в COB возвращаются через `ThreadCallback` (`CBAimWeapon`/`CBAimShield`), а `Killed` — через `CBKilled` с кодом возврата `wreckLevel`.

## Части модели в COB

`CCobInstance::MapScriptToModelPieces` сопоставляет имена частей из COB со списком `LocalModelPiece` модели: сначала точное совпадение с именем (имена COB уже в нижнем регистре), затем без учёта регистра; ненайденные части получают `nullptr` и логируют предупреждение `could not find piece named ...`. Индексация частей в скрипте 0-based в C++/COB, а в Lua-обёртках `Spring.UnitScript` — 1-based. Порядок частей в `LocalModelPiece` см. [model-pieces.md](model-pieces.md).

## Recoil-расширения и взаимодействие с Lua

- `SCALE`/`SCALE_NOW`/`WAIT_SCALE` — анимация масштаба (`Scale`/`ScaleNow`).
- `MOD` и побитовые операции.
- `SIGNATURE_LUA`, `LUA_CALL`, `BATCH_LUA` и `LUA0..LUA9` — вызов Lua-функций из COB. `LUA_CALL` синхронно вызывает `CLuaHandle::Cob2Lua`, передавая имя Lua-функции, `unitID`, `unitDefID`, `team` и до `MAX_LUA_COB_ARGS` числовых аргументов; `BATCH_LUA` откладывает вызовы и вызывает `Cob2LuaBatch`. Для функций с префиксом `lua_` в имени COB `CALL` также преобразуется в `LUA_CALL`.
- COB-скрипты доступны Lua через `Spring.CallCOBScript(unitID, funcNameOrID, retArgs, ...)`, `Spring.GetCOBScriptID(unitID, funcName)` и `GetUnitVal`/`SetUnitVal` (`Spring.GetUnitCOBValue`/`Spring.SetUnitCOBValue` и `Spring.UnitScript.GetUnitValue`/`SetUnitValue` для COB-значений (путь `Spring.UnitScript.GetUnitCOBValue` в рантайме равен `nil`)). Для Lua-скриптов `GetUnitCOBValue`/`SetUnitCOBValue` работают через `CUnitScript::GetUnitVal`/`SetUnitVal`; `PLAY_SOUND` для Lua-скриптов не работает — используйте `Spring.PlaySoundFile`.

## Отличия COB от Lua

| Аспект | COB | Lua Unit Scripts |
| --- | --- | --- |
| Формат | Только бинарный `.cob` | `.lua` через `unit_script.lua` / `Spring.UnitScript.CreateScript` |
| Единицы анимации | Целые 16-битные углы/позиции (`COBSCALE`/`TAANG2RAD`) | Радианы и элмо (числа с плавающей точкой) |
| Потоки | Собственная VM: `START`, `SLEEP`, `WAIT_*`, `SIGNAL` | Корутины Lua, обёртки framework `Sleep`, `WaitFor*`, `StartThread`, `Signal` |
| Возврат `AimWeapon`/`AimShield` | Возврат 1/0 из call-in | `Spring.SetUnitWeaponState(..., "aimReady", 1/0)` / `Spring.SetUnitShieldState(...)` (framework делает это за вас) |
| Возврат `Killed` | Код возврата `Killed` = `wreckLevel` | Возврат числа из `Killed` или `Spring.UnitScript.SetDeathScriptFinished(wreckLevel)` |
| Транспорт | `BeginTransport(height*65536)`, `QueryTransport(height*65536)`, `TransportDrop(id, PACKXZ(x,z))` | `BeginTransport(unitID)`, `QueryTransport(passengerID)`, `TransportDrop(passengerID, x,y,z)`, `QueryLandingPads()->table` |
| Доп. call-in'ы | Нет `StartSkidding`, `StopSkidding`, `ChangeHeading`, `MoveFinished`, `TurnFinished`, `ScaleFinished` | Есть (см. [events-callins.md](events-callins.md)) |
| Совместимость | TA-скрипты и старые моды | Новые моды; framework поставляется в `springcontent`/`basecontent`, но подключается гаджетом игры (см. [lua-unit-scripts.md](lua-unit-scripts.md)) |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| `could not find piece named ...` | Имя части в COB не совпадает с моделью | Сверить имена в модели и `pieceNames` COB; имена COB в нижнем регистре |
| `.bos` не загружается | Движок не компилирует BOS | Скомпилировать во внешнем компиляторе в `.cob` или перейти на Lua Unit Script |
| `.cob` не найден | Нет файла в `scripts/` или неверное `UnitDef.script` | Проверить путь/расширение и лог предупреждения |
| `AimWeapon` не наводит | COB возвращает не 1/0 или неверная ось | Проверить ориентацию осей TA (знак Y/X инвертируется движком) |
| `PLAY_SOUND` не работает в Lua | Не поддерживается Lua-скриптами | Использовать `Spring.PlaySoundFile` |
| Часть не анимируется в нужную сторону | Нестандартные оси TA | Помнить о `COBSCALE`/знаках осей при преобразовании из BOS |

## Связанные разделы

- [Анимации: обзор](index.md)
- [Lua Unit Scripts](lua-unit-scripts.md)
- [Сигналы и потоки](signals-threads.md)
- [Call-in'ы](events-callins.md)
- [Части модели](model-pieces.md)

## Следующий шаг

Переходите к Lua-скриптам: [Lua Unit Scripts](lua-unit-scripts.md).

??? note "Внутреннее устройство движка (C++)"
    - [`UnitScriptFactory.cpp#L28-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28) — выбор реализации по расширению `.cob`.
    - [`CobFile.cpp#L105-L206`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobFile.cpp#L105) — разбор заголовка и таблиц COB.
    - [`CobOpCodes.h#L10-L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobOpCodes.h#L10) — опкоды.
    - [`CobInstance.h#L106-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.h#L106) — преобразование единиц/осей.
    - [`CobInstance.cpp#L142-L256`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L142), [`CobInstance.cpp#L712-L742`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L712) — `MapScriptToModelPieces`, callbacks.
    - [`CobThread.cpp#L324-L357`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L324), [`CobScriptNames.cpp#L16-L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobScriptNames.cpp#L16) — имена call-in'ов и Lua-вызовы.

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Scripts/CobFile.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobFile.cpp#L105)
    - [`rts/Sim/Units/Scripts/CobThread.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L230)
    - [`rts/Sim/Units/Scripts/CobOpCodes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobOpCodes.h#L10)
    - [`rts/Sim/Units/Scripts/CobScriptNames.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobScriptNames.cpp#L16)
    - Статус: `VERIFIED_SOURCE`; BOS-синтаксис не проверялся (`PARTIAL`).

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Sim/Units/Scripts/CobInstance.cpp#L221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L221)
