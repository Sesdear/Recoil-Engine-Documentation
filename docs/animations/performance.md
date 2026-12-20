# Производительность Unit Scripts

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` в части архитектуры и выполняемых операций (`UnitScriptEngine.cpp`, `UnitScript.cpp`, `CobEngine.cpp`, `CobThread.cpp`, `CobInstance.cpp`, `LuaUnitScript.cpp`, `unit_script.lua`, `UnitScript.h`). **Бенчмарки не запускались**; численных сравнений COB и Lua в этой версии нет. Рекомендации ниже следуют из кода, а не из измерений.

Страница объясняет, что происходит с Unit Scripts каждый тик, какие факторы влияют на стоимость и как писать скрипты экономнее. Числа FPS/бенчмарков здесь намеренно не приводятся — их нет в проверенных материалах.

## Практические рекомендации

1. **Один скрипт на юнит** и один долгоживущий цикл в `Create`, если нужна периодическая логика; флаги состояния меняйте в быстрых call-in'ах (`StartMoving`, `StopMoving`, `Activate`, `Deactivate`).
2. **Кэшируйте части и функции**:

   ```lua
   local turret, barrel
   local Turn, WaitForTurn, y_axis, x_axis = Turn, WaitForTurn, y_axis, x_axis
   function script.Create()
       turret = piece("turret")
       barrel = piece("barrel")
   end
   ```

3. **Минимум анимаций:** одна ось — одна анимация; для поворота на месте используйте `Turn(..., speed)` и `WaitForTurn`, а не ручной цикл с `TurnNow` каждый кадр. `TurnNow`/`MoveNow`/`ScaleNow` не создают анимаций, но при вызове каждый кадр всё равно тратят Lua/VM-время.
4. **Остановленные анимации не бесплатны:** останавливайте `Spin` через `StopSpin` после завершения; не запускайте лишние анимации «на всякий случай».
5. **Не используйте `Sleep(1)`/`Sleep(33)` в горячих циклах:** предпочитайте событийные call-in'ы (`FireWeapon`, `EndTransport`, `*Finished`); для периодических эффектов — разумный интервал (`Sleep(100..250)`).
6. **Тяжёлую логику не вешайте на частые call-in'ы** (`Shot`, `RockUnit`, `FireWeapon`): `thread_wrap` создаёт корутину на каждый вызов. Используйте один долгоживущий поток с сигналом.
7. **Не блокируйте стрельбу без нужды:** `AimWeapon` должен быстро вернуть `true`, если наведение уже выполнено; `allowNonBlockingAim` в `WeaponDef` (по умолчанию `false`) позволяет оружию не ждать завершения aim-потока, но для предсказуемости лучше завершать `AimWeapon` сразу после `WaitForTurn`/`WaitForMove` целевых частей.
8. **COB vs Lua:** COB-байткод компактнее по памяти и не использует Lua-корутины/строки, но требует внешней сборки `.cob`; Lua удобнее в разработке. Без измерений нельзя утверждать, что один вариант быстрее на конкретном юните — выбирайте по сложности логики и профилируйте целевой сценарий.

## Что происходит каждый тик

1. **`CUnitScriptEngine::Tick(deltaTime)`**:
   - сначала `CCobEngine::Tick` — выполняет потоки COB (в одном потоке симуляции);
   - затем **MT-фаза** `for_mt` по списку `animating`: `TickAllAnims(deltaTime)` для каждого скрипта, у которого есть активные анимации;
   - затем **ST-фаза** `TickAnimFinished`: хэширует `checksum`, вызывает `AnimFinished` для завершённых анимаций (возобновляя ожидающие потоки) и удаляет скрипт из `animating`, если анимаций не осталось.
2. В `TickAllAnims` массив `anims` **сортируется каждый тик** по `(piece, animType, axis)`, затем для каждой анимации обновляется часть (`TickTurnAnim`/`TickSpinAnim`/`TickMoveAnim`/`TickScaleAnim`) и `checksum`; после BFS-прохода обновляются матрицы только «грязных» частей и их потомков.
3. `CUnitScriptEngine::AddInstance` вызывается при добавлении первой анимации, `RemoveInstance` — при исчерпании анимаций (или из деструктора/`RemoveAnim`). Скрипты без анимаций не попадают в цикл `animating`.
4. **COB:** `CCobEngine::Tick` выполняет `TickRunningThreads`, `WakeSleepingThreads`, обрабатывает отложенные потоки (`ProcessQueuedThreads`). `CCobThread::Tick` исполняет байткод в цикле до `RETURN`/`SLEEP`/`WAIT_*`/`DEAD`. `START` кладёт поток в отложенный список и добавляет его в реестр после текущего тика; каждый новый поток переиспользует пулы стеков (`freeDataStacks`/`freeCallStacks`).
5. **Lua:** движок вызывает `CLuaUnitScript::RawRunCallIn` → `CLuaHandle::RunCallInLUS` для зарегистрированных функций; в `unit_script.lua` каждый call-in обёрнут функцией, которая выставляет/снимает `activeUnitID` в стеке, а часть call-in'ов создаёт **новую корутину** (`StartThread`). `gadget:GameFrame` будит потоки из `sleepers[currentFrame]`; `*Finished` будят ожидающие потоки из контейнеров `waitingFor*`.

## Основные источники затрат

| Фактор | Почему важно | Что делать |
| --- | --- | --- |
| Количество активных анимаций | Каждая анимация — запись в `anims`, сортировка и вычисление каждый тик; одна и та же часть/ось может иметь Turn **или** Spin (они вытесняют друг друга), Move/Scale независимы | Не запускайте лишние анимации «на всякий случай»; останавливайте (`StopSpin`) после завершения; используйте `speed=0` в `Turn/Move` для мгновенной установки без анимации |
| `WaitFor*` и `Sleep` в циклах | Ожидающие потоки хранятся в контейнерах и возобновляются при каждом событии; цикл `Sleep(33)` будит корутину каждый кадр | Предпочитайте событийные call-in'ы (`FireWeapon`, `EndTransport`, `*Finished`); для периодических эффектов используйте разумный интервал (`Sleep(100..250)`), а не `Sleep(1)` |
| Создание потоков на частые call-in'ы | `thread_wrap` (`RockUnit`, `FireWeapon`, `TransportPickup` и т. д.) создаёт корутину на каждый вызов; `StartThread` внутри `Shot`/`Activate` также создаёт потоки | Тяжёлую логику не вешайте на `Shot`/`AwakeWeapon` без необходимости; используйте один долгоживущий поток с сигналом (`Signal`) вместо потока на каждый кадр |
| Поиск частей по имени в рантайме | `piece(name)` читает таблицу `Spring.GetUnitPieceMap`, созданную при `UnitCreated`; вызов в горячем цикле добавляет накладные расходы | Кэшируйте `local turret = piece("turret")` на уровне скрипта (в `Create` или top-level) |
| Глобальные обращения в Lua-скрипте | Окружение каждого юнита — таблица с `__index` на prototype; обращения к генерикам дороже локальных | Локализуйте `Move`, `Turn`, `WaitForTurn`, `Spring.*` в `local` в начале файла или в `Create` |
| Частые `GetUnitPieceMap`/`GetUnitPiecePosDir`/поиск юнитов | Возвращают таблицы/вызывают Lua C-функции и создают мусор | Вызывайте по необходимости, не каждый кадр; для позиции дула используйте `GetPiecePosDir` только в момент выстрела/эффекта |
| Частые `EmitSfx` без CEG | `CUnitScript::EmitAbsSFX` пропускает частицы с `sfxType < SFX_CEG`, если `projectileHandler.GetParticleSaturation() > 1.0f` — при перегрузке эффект не создаётся | Учитывайте, что эффект может быть подавлен; CEG (`SFX_CEG`/`SFX_GLOBAL`) этим ограничением не отсекается |
| `CCobEngine::Signal` | Перебирает `threadIDs` экземпляра и помечает совпавшие потоки мёртвыми; удаление откладывается до `ProcessQueuedThreads` | Используйте сигналы для остановки долгих циклов; не вызывайте `Signal` каждый кадр без необходимости |
| `Signal` Lua framework | Удаляет поток из контейнера ожидания, но не прерывает уже выполняющийся поток | Убедитесь, что поток действительно спит/ждёт; для прерывания циклов проверяйте флаг или маску |
| `unit_script.lua` загрузка | При `Initialize` сканирует `scripts/**/*.lua` рекурсивно и сопоставляет с каждым `UnitDef.scriptName`; лишние файлы увеличивают время загрузки | Держите в `scripts/` только реально используемые скрипты; избегайте дублирующих basename, если не нужен приоритет exact-пути |

## Отладка и ошибки

- Ошибки в Lua-скриптах и потоках логируются (`RawRunCallIn`/`WakeUp`) и могут приводить к удалению call-in'а (`PopBoolean`/`PopNumber`/`RemoveCallIn`); не используйте исключения как штатный поток управления.
- Для измерения используйте игровые средства профилирования (см. [rendering/performance.md](../rendering/performance.md) и сгенерированный Lua API) — статических «магических чисел» производительности в документации нет.

## Типичные ошибки

| Симптом | Причина | Как исправить |
| --- | --- | --- |
| Просадка FPS на большом числе юнитов | Много одновременных анимаций/потоков/`Sleep(1)` | Останавливать анимации, увеличить интервал, событийная логика |
| Потоки создаются каждый выстрел | `StartThread` в `Shot`/`FireWeapon` | Один долгоживущий поток с `Signal`/флагом |
| `piece()` в каждом тике | Поиск по таблице каждый вызов | Кэшировать в `Create`/top-level |
| Эффекты пропадают при массовых боях | `EmitSfx` отсекается при `particleSaturation > 1.0f` для SFX < `SFX_CEG` | Использовать CEG или учитывать отсечение |
| «COB быстрее Lua» без проверки | Нет измерений для конкретного юнита | Профилировать свой сценарий; выбирать по сложности |

## Связанные разделы

- [Анимации: обзор](index.md)
- [Lua Unit Scripts](lua-unit-scripts.md)
- [COB и BOS](cob-bos.md)
- [Потоки и сигналы](signals-threads.md)
- [Примеры](examples.md)
- [Производительность рендеринга](../rendering/performance.md)

## Следующий шаг

Закрепите знания на примерах: [Примеры Lua Unit Scripts](examples.md).

??? note "Внутреннее устройство движка (C++)"
    - `CUnitScriptEngine::Tick` (`UnitScriptEngine.cpp#L130-L170`), `AddInstance`/`RemoveInstance`.
    - `CUnitScript::TickAllAnims`, `TickAnimFinished`, сортировка `anims`, BFS-обновление «грязных» матриц (`UnitScript.cpp#L318-L420`, `#L597-L795`).
    - `CCobEngine::Tick` (`CobEngine.cpp#L40-L210`), `CCobThread::Tick` (`CobThread.cpp#L55-L120`, `#L230-L690`), пулы стеков.
    - `CUnitScript::EmitAbsSFX` — отсечение частиц при `GetParticleSaturation() > 1.0f`.
    - `unit_script.lua` — `Initialize` сканирует `UNITSCRIPT_DIR` рекурсивно (`unit_script.lua#L90`, `#L540-L583`).

??? info "Источники и проверка достоверности"
    - [`rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L130-L175`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L130)
    - [`rts/Sim/Units/Scripts/UnitScript.cpp#L318-L365`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L318), [`UnitScript.cpp#L597-L795`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L597)
    - [`rts/Sim/Units/Scripts/CobEngine.cpp#L40-L210`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobEngine.cpp#L40)
    - [`rts/Sim/Units/Scripts/CobThread.cpp#L55-L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L55), [`CobThread.cpp#L230-L690`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobThread.cpp#L230)
    - [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L90)
    - Статус `VERIFIED_SOURCE` для механик; замеров производительности нет.
