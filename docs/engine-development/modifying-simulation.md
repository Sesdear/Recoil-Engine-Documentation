# Изменение симуляции без desync

Эта страница объясняет, как менять детерминированную симуляцию Recoil Engine, не вызывая рассинхронизации (desync) между клиентами и не ломая воспроизведение реплеев. Она нужна разработчику движка или автору synced-мода, который меняет порядок обновления, поля юнитов/снарядов, RNG или Lua-логику в `SimFrame()`.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Устройство кадра — в [../engine-internals/simulation-loop.md](../engine-internals/simulation-loop.md).

## 1. Где находится симуляция

Единственная точка продвижения детерминированного мира — `CGame::SimFrame()`, вызываемый из
`CGame::ClientReadNet()` при получении `NETMSG_NEWFRAME`/`NETMSG_KEYFRAME` ([Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741), [NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607) — `VERIFIED_SOURCE`).
Порядок подсистем внутри `SimFrame()` описан в [../engine-internals/simulation-loop.md](../engine-internals/simulation-loop.md).
Всё, что выполняется внутри `ENTER_SYNCED_CODE()`/`LEAVE_SYNCED_CODE()` и вызываемые synced Lua-колбэки,
должно давать одинаковый результат на всех клиентах.

## 2. Правила детерминизма

### 2.1 Используйте synced-примитивы

- Для полей, влияющих на симуляцию, используйте обёртки из `rts/System/Sync/` (`SyncedPrimitive<T>`,
  `SyncedFloat`, `SyncedFloat3` и т.п.): их присваивания автоматически участвуют в контрольной сумме
  `CSyncChecker` (при `SYNCCHECK`) и проверяют `InSyncedCode()` в debug-сборке
  ([SyncedPrimitiveBase.h:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncedPrimitiveBase.h#L42) — `VERIFIED_SOURCE`).
- Для временных/локальных вычислений внутри одного кадра можно использовать обычные типы, но **сохраняемые**
  synced-поля, от которых зависит будущее состояние, должны быть сериализуемы/хешируемы (Synced-типы, `gs->frameNum`,
  `gsRNG`, структуры с `CR_*` при сохранении).
- Убедитесь, что новые поля инициализированы одинаково (в конструкторе/`ResetState`/`LoadFromSetup`) и не содержат
  неинициализированного мусора/указателей.

### 2.2 RNG, время, ввод, внешние данные

| Источник | В synced-коде | Правильно |
|---|---|---|
| Случайность | `rand()`, `std::mt19937` без фиксированного seed, `guRNG`, другие несинхронизированные ГПСЧ | `gsRNG.NextFloat()/NextInt()` (`CGlobalSyncedRNG`, `rts/System/GlobalRNG.h`) или `math.random` в synced Lua (заменён на `gsRNG`) |
| Время | `time()`, `std::chrono::system_clock`, `spring_gettime()` для логики симуляции | только `gs->frameNum`/`GAME_SPEED`/фиксированные константы; таймеры — только для профилировки/unsynced |
| Ввод/UI | `mouse`, `camera`, `gu->*`, локальные виджеты | данные должны приходить как сетевые команды/события или synced-состояние |
| Внешние файлы | чтение файлов, Lua `io`, `VFS` содержимое, меняющееся между клиентами | только заранее согласованные данные/мод; для Lua — `VFS` в synced ограничен, не используйте `os.time`/`io` |
| Потоки | запись synced-полей из `for_mt` без детерминированной сборки | параллельно только независимые вычисления; результаты применяйте последовательно (пример — `CUnitHandler::UpdateUnits`: `UpdateState`/`UpdateWeaponVectors` параллельно, затем `SendPhysicalStateEvents` последовательно) |
| Контейнеры | итерация `unordered_map`/`unordered_set`, указатели, `typeid` | отсортированные векторы/детерминированный порядок; не выводите поведение из адресов/хэшей в synced-логике |
| Floating point | `double`/`long double`, `std::sin/pow/exp`, FMA-слияние, разный порядок суммирования | streflop-типы/функции (`streflop::Simple`/`math::*`), один порядок операций; проверяйте `good_fpu_control_registers` |

([GlobalSynced.h:67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L67), [GlobalSynced.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L137), [UnitHandler.cpp:416](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L416), [FPUCheck.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/FPUCheck.cpp#L16) — `VERIFIED_SOURCE`.)

### 2.3 Не меняйте порядок без нужды

- Перестановка вызовов в `SimFrame()` (например, `unitHandler.Update()` относительно `pathManager->Update()` или
  `eventHandler.GameFrame()`/`GameFramePost()`) меняет последовательность обновлений и синхронизацию/совместимость
  реплеев. Если изменение порядка неизбежно — это изменение версии симуляции: все клиенты и реплеи должны быть
  одной версии, а `synctest`/CI должны подтвердить детерминизм.
- Удаление/добавление юнитов в `activeUnits` влияет на порядок `SlowUpdate` и событий; не добавляйте
  неупорядоченные вставки/удаления в synced-циклы без анализа `activeSlowUpdateUnit`/`activeUpdateUnit`.
- `CUnitHandler::SlowUpdateUnits()` сбрасывает курсор при `gs->frameNum % 15 == 0` (stagger), а `UpdateUnits()`
  фиксирует `activeUnitCount` на начало кадра (новые юниты обновляются со следующего кадра). При изменении логики
  учитывайте эти инварианты ([UnitHandler.cpp:339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L339), [UnitHandler.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L384) — `VERIFIED_SOURCE`).

### 2.4 FPU и сборка

- Онлайн-игра требует одинаковой FP-арифметики: `ENABLE_STREFLOP=ON` (default `TRUE`), `SYNCCHECK=ON` (default
  `TRUE`), одинаковые флаги компилятора/архитектура/версия ([CMakeLists.txt:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250), [CMakeLists.txt:440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L440) — `VERIFIED_SOURCE`).
- `good_fpu_control_registers()` вызывается в `CGame::Update`/`SimFrame` и других местах; при неверном MXCSR/FPUCW
  восстанавливает `streflop::Simple` и пишет warning; `NOT_USING_STREFLOP` отключает проверку (только для тестов/
  утилит, не для multiplayer) ([FPUCheck.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/FPUCheck.cpp#L16) — `VERIFIED_SOURCE`).
- `tools/sync-test` и workflow `streflop-float-test` проверяют SSE/NEON/Soft-идентичность; `synctest` сравнивает
  digest между amd64-linux, arm64-linux, amd64-windows (см. [../networking/desync.md](../networking/desync.md)).

## 3. Изменение существующей механики: чек-лист

1. **Найдите все места** чтения/записи поля/логики (включая Lua API, `creg`, сетевые сообщения, рендер).
2. **Сохраните инварианты**: порядок обновления, единицы измерения (кадры vs секунды — в движке часто используются
   кадры/`INV_GAME_SPEED`/`GAME_SPEED`), знак/диапазоны, лимиты пулов.
3. **Обновите сериализацию сохранений**: если поле в объекте, который сохраняется через `creg` (`CR_MEMBER`/`CR_IGNORED`),
   добавьте/уберите его из `CR_REG_METADATA`; для сохраняемых объектов `CUnitHandler`/`CFeatureHandler`/
   `CProjectileHandler`/`CGameSetup` проверьте `CregLoadSaveHandler` и `--test-creg`.
4. **Обновите Lua-представление** (если поле/поведение видно модам): `Lua*Defs/Read/Ctrl`, doc-комментарии; при
   необходимости — `Engine.FeatureSupport` (см. [backward-compatibility.md](backward-compatibility.md)).
5. **Добавьте тесты**: unit-тест на изолированную функцию/структуру (`test/engine/Sim/Misc/...`, `test/engine/System/...`),
   для визуальной/интеграционной механики — ручной сценарий/`synctest`.
6. **Проверьте desync-риски**: новые поля — Synced-типы или детерминированные; отсутствие unsynced-данных/времени/
   случайности; одинаковый порядок; нет гонок в `for_mt`.
7. **Проверьте производительность**: избегайте лишних аллокаций в `SimFrame`/`SlowUpdate`; используйте пулы/
   `reserve`; не добавляйте тяжёлые операции в каждый кадр без необходимости.

## 4. Изменение `CUnit::Update`/`SlowUpdate`/`UpdateWeapons` и т.п.

- `CUnit::SlowUpdate()` вызывается раз в 15 кадров (`UNIT_SLOWUPDATE_RATE=15`), вперемешку с `CUnit::Update()`
  каждый кадр; `CCommandAI::SlowUpdate()` вызывается из `CUnit::SlowUpdate()` (`Unit.cpp:1142`). Если вы меняете
  частоту/условия, это меняет симуляцию — требуется синхронизация версии и проверка реплеев.
- `CUnit::UpdateState()` и `UpdateWeaponVectors()` вызываются в `for_mt_chunk` и должны быть потокобезопасны для
  независимых юнитов; события физического состояния (`SendPhysicalStateEvents`) отправляются после параллельной
  части в порядке `activeUnits`.
- `CUnit::UpdateWeapons()`/`UpdateUnitWeapons()` вызываются последовательно после `UpdateUnits()`.
- При добавлении полей в `CUnit`/`CWeapon` помните про `UnitMemPool`/`WeaponMemPool` размеры страниц и
  `static_assert` в `MoveTypeFactory`/`CUnitLoader`; при добавлении Synced-полей — про checksum/`creg`.

## 5. Как проверить

- **Сборка**: `engine-headless`/`engine-legacy`/`tests` (см. [build-and-test.md](build-and-test.md)).
- **Unit-тесты**: `ctest -R ...`; `test_SyncedPrimitive`/`test_Sync` (если применимо); `test/engine/**`.
- **Synctest**: локально/в CI (`test/synctest/README.md`): два запуска/архитектуры должны дать одинаковый
  `synctest_synchash.json` (`digest`), иначе desync.
- **Desync-диагностика**: `SYNCCHECK`/`SYNCDEBUG`, `/desync`, `/dumpstate`, `DumpGameStateOnDesync`, `Spring.GetPrevFrameSyncChecksum`,
  `DumpHistory` (см. [../networking/desync.md](../networking/desync.md)).
- **Реплеи**: записать/воспроизвести демо с изменением; при несовместимости формата/поведения — обновить версию
  движка/демо (проверка версии в `CDemoReader`).

## 6. Типичные ошибки и антипаттерны

| Антипаттерн | Почему плохо | Альтернатива |
|---|---|---|
| Использовать `std::unordered_map` в synced-итерации | Порядок зависит от хэшей/реаллокаций/платформ | `std::vector` + сортировка по стабильному ключу |
| Писать в synced-поле из `for_mt` без синхронизации | Гонка и недетерминированный порядок; `DEBUG_SYNC_MT_CHECK` поймает в debug | Собирать результаты по индексам, применять последовательно |
| Использовать `spring_gettime()`/`std::chrono` для игровых решений | Разное время на клиентах → desync | `gs->frameNum`, `gs->speedFactor`, счётчики кадров |
| Использовать `double`/не streflop-математику | Различия FP между архитектурами/компиляторами | streflop-типы/функции, `-ffp-contract=off` (см. sync-test) |
| Менять порядок `SimFrame` без причины | Ломает реплеи и синхронизацию с другими клиентами | Минимизировать; при необходимости — новая версия + тесты |
| Добавлять `new` в горячий цикл симуляции | Аллокации/фрагментация/падение производительности | Пулы, `std::vector::reserve`, переиспользование буферов |

> **Статус:** все ссылки/факты о текущем коде — `VERIFIED_SOURCE`; рекомендации по проверке — `DOCUMENTED`
> (workflow/README); сборка/тесты не запускались.

## 7. Связанные материалы

- [../engine-internals/simulation-loop.md](../engine-internals/simulation-loop.md) — точный порядок `SimFrame()` и инварианты `CUnitHandler::Update()`.
- [../networking/desync.md](../networking/desync.md) — диагностика desync, `SYNCCHECK`, `DumpState`.
- [../multithreading/synchronization.md](../multithreading/synchronization.md) — `for_mt` и синхронизация.
- [adding-lua-api.md](adding-lua-api.md) — добавление synced-функций Lua API.
- [adding-tests.md](adding-tests.md), [build-and-test.md](build-and-test.md) — unit-тесты и `synctest`/`streflop`.
- [backward-compatibility.md](backward-compatibility.md) — совместимость реплеев и версии симуляции.

## Следующий шаг

[Изменить pathfinding без desync →](modifying-pathfinding.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Game/Game.cpp` (`SimFrame`), `rts/System/Sync/SyncChecker.{h,cpp}`, `rts/System/Sync/SyncedPrimitive.h`, `SyncedPrimitiveBase.h`, `SyncedFloat3.h`, `rts/System/Sync/FPUCheck.cpp`, `rts/Sim/Misc/GlobalSynced.{h,cpp}`, `rts/Sim/Misc/GlobalConstants.h`, `rts/System/Threading/ThreadPool.h`, `rts/Sim/Units/UnitHandler.cpp`, `rts/Sim/Units/Scripts/UnitScriptEngine.cpp`, `rts/Net/NetCommands.cpp`, `rts/Net/GameServer.cpp`, `CMakeLists.txt`, `test/synctest/README.md`, `.github/workflows/{synctest,streflop-float-test}.yml`, `tools/sync-test/CMakeLists.txt`.

    Ключевые ссылки: [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741), [NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607), [SyncedPrimitiveBase.h:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncedPrimitiveBase.h#L42), [GlobalSynced.h:67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L67), [GlobalSynced.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L137), [UnitHandler.cpp:416](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L416), [UnitHandler.cpp:339](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L339), [UnitHandler.cpp:384](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L384), [FPUCheck.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/FPUCheck.cpp#L16), [CMakeLists.txt:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250), [CMakeLists.txt:440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L440).

    Статус: `VERIFIED_SOURCE` для кода/ссылок; рекомендации по проверке — `DOCUMENTED`; сборка/тесты не запускались. Убрана неуверенная запись `Math::random`: для synced-случайности используются `gsRNG` и заменённый в synced Lua `math.random`.
