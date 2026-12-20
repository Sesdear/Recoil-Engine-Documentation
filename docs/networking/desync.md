# Детерминизм и отладка desync

Эта страница объясняет, что такое desync (рассинхронизация) в Recoil Engine `2026.11.11`, как движок её обнаруживает и какими инструментами найти причину. Вы разберёте устройство `CSyncChecker`, источники недетерминизма в Lua и C++, пройдёте практический чек-лист поиска первого расходящегося кадра и узнаете, как устроен `synctest` в CI. Ссылки на исходники ведут на pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Почему desync — центральная проблема

Recoil не пересылает состояние игры; каждый клиент вычисляет его из одинаковой последовательности входов
(`DOCUMENTED`: [netcode-overview.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown)).
Любое расхождение в вычислениях (Lua, C++, порядок обхода, RNG, FPU) накапливается и через несколько кадров
приводит к расхождению контрольной суммы `CSyncChecker`. Поэтому движок:
- хеширует все присваивания synced-переменным через `CSyncChecker`;
- рассылает контрольные суммы каждый кадр (`NETMSG_SYNCRESPONSE`);
- сравнивает их на сервере (`CGameServer::CheckSync`);
- требует сборки со streflop для онлайн-игры (`ENABLE_STREFLOP` по умолчанию `ON`, [CMakeLists.txt:440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L440) — `VERIFIED_SOURCE`);
- в CI запускает `synctest` на трёх платформах и сравнивает хэши.

## 2. Как устроен `CSyncChecker`

- `SyncedPrimitive<T>`, `SyncedFloat`, `SyncedFloat3` и подобные типы в `rts/System/Sync/SyncedPrimitive*.h` при
  присваивании вызывают `CSyncChecker::Sync(...)`, если включён `SYNCCHECK`; в debug-режиме проверяют
  `CSyncChecker::InSyncedCode()`.
- `CSyncChecker` хранит `g_checksum`, `g_prevChecksum`, `inSyncedCode`; `Sync(uint32_t)` смешивает значение через
  `spring::hash_combine`, `Sync(const void*, size)` — через `spring::LiteHash`.
- `NewFrame()` сбрасывает checksum в `0xfade1eaf`; при `SYNC_HISTORY` сохраняет историю по кадрам
  (`MAX_SYNC_HISTORY = 2 500 000` записей, `MAX_SYNC_HISTORY_FRAMES = 1000`).
  ([SyncChecker.h:20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.h#L20),
  [SyncChecker.cpp:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.cpp#L17),
  [SyncedPrimitiveBase.h:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncedPrimitiveBase.h#L42) — `VERIFIED_SOURCE`.)
- `#ifdef DEBUG_SYNC_MT_CHECK` ассертит, что присваивание synced-значения происходит в потоке `ThreadPool::GetThreadNum() == 0`
  ([SyncChecker.cpp:25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.cpp#L25) — `VERIFIED_SOURCE`).
- В `CGame::SimFrame()` после `frameNum++` вызывается `CSyncChecker::NewGameFrame()` (при `SYNC_HISTORY`), а в
  `ClientReadNet` после `SimFrame()` — `ASSERT_SYNCED(CSyncChecker::GetChecksum())`,
  `SendSyncResponse(gu->myPlayerNum, gs->frameNum, checksum)`, `SetPrevChecksum` и сброс каждые 4096 кадров
  ([Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741),
  [NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607) — `VERIFIED_SOURCE`).

## 3. Сверка на сервере и реакция на расхождение

- Сервер помещает каждый сгенерированный `serverFrameNum` в `outstandingSyncFrames` и при получении
  `NETMSG_SYNCRESPONSE` сохраняет `p.syncResponse[frameNum]`.
- `CGameServer::CheckSync()`:
  - при наличии локального клиента (хост) эталон — checksum локального клиента («диктатура»);
  - на dedicated — эталон — checksum, совпавший у наибольшего числа игроков («демократия»);
  - игроки, чьи checksum'ы не совпали, помечаются `p.desynced = true`, группируются `desyncGroups`/`desyncSpecs`;
  - при первом расхождении за `SYNCCHECK_MSG_TIMEOUT` (400 кадров) сервер логирует `SyncError`, при
    `DumpGameStateOnDesync=true` (default `true`) рассылает `NETMSG_GAMESTATE_DUMP(frame)`, а при `SYNCDEBUG`
    запускает sync debugger; на не-dedicated выставляет `spring::exitCode = EXIT_CODE_DESYNC`;
  - отсутствие ответа дольше `SYNCCHECK_TIMEOUT = 300` кадров даёт предупреждение `NoSyncResponse`.
  ([GameServer.cpp:617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617),
  [GameServer.cpp:90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L90),
  [GlobalConfig.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L70) — `VERIFIED_SOURCE`.)
- На клиенте `NETMSG_GAMESTATE_DUMP` вызывает `DumpState(gs->frameNum, gs->frameNum, 1, ... desyncFrameNum, true)`
  ([NetCommands.cpp:1582](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1582) — `VERIFIED_SOURCE`).
- Сервер может запросить у клиента повторно checksum для демо (`NETMSG_SYNCRESPONSE` эхом каждые
  `syncResponseEchoInterval = GAME_SPEED * 2` кадров) ([GameServer.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L111), [GameServer.cpp:1383](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1383) — `VERIFIED_SOURCE`).

## 4. Детерминированные и недетерминированные источники

### 4.1 Что движок контролирует

| Область | Механизм | Источник | Статус |
|---|---|---|---|
| Floating point | streflop (`STREFLOP_SSE/NEON/X87`, `Simple` precision); `good_fpu_control_registers()` проверяет MXCSR/FPUCW и восстанавливает режим; `ScopedDisableFpuExceptions` вокруг Lua callin | [FPUCheck.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/FPUCheck.cpp#L16), [LuaHandle.cpp:354](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354) | `VERIFIED_SOURCE` |
| RNG | `CGlobalSyncedRNG gsRNG` для synced-кода; `CGlobalUnsyncedRNG guRNG`/`guRNG` для unsynced; в synced Lua `math.random`/`math.randomseed` заменены на `gsRNG` (`SyncedRandom`, `SyncedRandomSeed`) | [GlobalSynced.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L137), [LuaHandleSynced.cpp:1905](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1905) | `VERIFIED_SOURCE` |
| Итерация таблиц | В synced Lua `pairs`/`next` заменены на `SyncedPairs`/`SyncedNext`; при ключе не-whitelisted типа пишется warning с traceback (`Key type ... in synced context!`), сам ключ всё равно возвращается | [LuaHandleSynced.cpp:1963](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1963) | `VERIFIED_SOURCE` |
| Опасные глобалы Lua | В synced-state удалены `dofile`, `loadfile`, `loadlib`, `require`, `rawequal`, `rawget`, `rawset`, `newproxy`, `gcinfo`, `collectgarbage`; `loadstring` заменён на `CLuaHandle::LoadStringData`; debug-библиотека ограничена traceback | [LuaHandleSynced.cpp:444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L444), [LuaHandle.cpp:120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L120) | `VERIFIED_SOURCE` |
| Передача synced → unsynced | `SendToUnsynced(...)` копирует nil/bool/number/string/table в unsynced-handle (функции/потоки запрещены); unsynced callin `RecvFromSynced` | [LuaHandleSynced.cpp:2035](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035) | `VERIFIED_SOURCE` |
| Сборка мусора Lua | GC остановлен во время callin и запускается отдельным `CollectGarbage` (см. [../memory-management/lua-gc.md](../memory-management/lua-gc.md)) | [LuaHandle.cpp:400](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L400) | `VERIFIED_SOURCE` |
| Сборка | `SYNCCHECK` по умолчанию ON; `SYNC_HISTORY` форсируется ON в `CMakeLists.txt` (см. строки 250–259); `ENABLE_STREFLOP` по умолчанию ON; `NOT_USING_STREFLOP` только для тестов/инструментов | [CMakeLists.txt:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250), [CMakeLists.txt:440](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L440) | `VERIFIED_SOURCE` |

### 4.2 Типичные причины desync в модах/движке

1. **Несинхронизированные данные в synced Lua**: `os.time()`, `os.clock()`, `io.*`, `VFS`-чтение файлов, доступ к
   unsynced-состоянию (выделение мыши, камера, локальные глобалы), `Spring.*` функции, помеченные как unsynced-only.
   В synced-state глобалы `dofile`/`loadfile`/`require` удалены, но `loadstring`/`VFS` требуют дисциплины.
2. **`math.random`**: в synced Lua он заменён на `gsRNG`; использование своего PRNG или Lua-функций вне замены
   (например, `math.random` в загруженном через `loadstring` коде, который обращается к оригинальной функции, или
   random из C++ `guRNG`) даёт расхождение.
3. **Порядок обхода таблиц/пар**: `pairs()` в synced Lua выдаёт warning при ключах-таблицах/функциях, но Lua-таблицы
   с числовыми/строковыми ключами всё равно могут иметь разный порядок при разном хэшировании; **не полагайтесь на
   порядок `pairs` в synced-коде** — сортируйте ключи. Для C++ `unordered_map`/`unordered_set` и указателей
   аналогично: итерация недетерминирована между процессами/архитектурами.
4. **Floating point**: `double`/`float` операции, не прошедшие через streflop, FMA-слияние, `long double`, разный
   порядок суммирования в `for_mt` с плавающей точкой, `std::sin`/`pow` вместо streflop-аналогов. Сборка без
   `ENABLE_STREFLOP` или с несовпадающими флагами (`-ffast-math`, `-march=native`) несовместима с онлайном.
5. **Порядок обновления**: изменение порядка вызовов в `CGame::SimFrame()`, итерация `activeUnits` при удалении
   (вставка в `activeUnits` и `activeSlowUpdateUnit`), порядок обработки команд, вызовы Lua call-in из разных мест.
6. **Несинхронные команды/ввод**: заказы, выпущенные из unsynced-кода (LuaUI) в произвольный wall-clock момент,
   становятся сетевыми командами и попадают в разные кадры у разных клиентов. Именно поэтому `test/synctest`
   отключает LuaUI (`luaui disable`) ([test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md) — `DOCUMENTED`).
7. **C++**: неинициализированные поля, чтение `time()`, использование `std::unordered_*` для synced-итерации,
   разная разрядность/архитектура (x86-64 vs ARM64), `reinterpret_cast` указателей в ID, гонки в `for_mt`,
   недетерминированный порядок завершения задач, разные версии компилятора/библиотек. `DEBUG_SYNC_MT_CHECK`
   ассертит запись synced-значений из рабочего потока.
8. **Версии/контент**: разный мод/карта/архив даёт разные определения и разный `PATH_CHECKSUM`; сервер проверяет
   SHA-512 карты/мода в `GameDataReceived` и пишет предупреждения ([PreGame.cpp:562](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L562) — `VERIFIED_SOURCE`).
   Однако проверка `CheckArchive` только логирует несовпадение.

### 4.3 Почему синхронизация проверяется не полностью

- `NETMSG_PATH_CHECKSUM` лишь предупреждает и чистит кэш, не останавливая игру
  ([NetCommands.cpp:559](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L559) — `VERIFIED_SOURCE`).
- `CGameServer::CheckSync` не ловит расхождения на **каждом** кадре: ответы сопоставляются для кадров из
  `outstandingSyncFrames`, а сообщения ограничены по частоте; при отсутствии ответа используется таймаут.
- `SyncChecker` хеширует только операции над synced-типами (`SyncedPrimitive` и типы, наследующие его); сырые
  `float`/`int` поля и C++-контейнеры, не обёрнутые в synced-типы, в хеш не попадают напрямую, но проверяются через
  изменение поведения/других synced-полей. Это ограничение реализации, а не гарантия.

## 5. Диагностический инструментарий

| Инструмент | Как использовать | Источник / статус |
|---|---|---|
| Логи десинка | Сервер пишет `SyncError` с именами игроков, кадром, checksum; клиент пишет `[DESYNC WARNING]` для путей/демо и `Sync warning` при FPU | [GameServer.cpp:617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617) — `VERIFIED_SOURCE` |
| `/desync` | Synced-команда с `cheatRequired=true`, намеренно меняет `midPos.x` у одного юнита у локального игрока (и с тем же числом FLOP у остальных), чтобы вызвать контролируемый desync | [SyncedGameCommands.cpp:445](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L445) — `VERIFIED_SOURCE` |
| `/dumpstate` | `DumpStateActionExecutor` с аргументами frame/framePeriod/outputFloats; пишет хэши состояния в файл | [UnsyncedGameCommands.cpp:3717](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L3717), [DumpState.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/DumpState.cpp#L200) — `VERIFIED_SOURCE` |
| `DumpGameStateOnDesync` | Springsetting (default `true`): сервер при desync рассылает `NETMSG_GAMESTATE_DUMP`; клиенты сбрасывают дампы | [GlobalConfig.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L70), [GameServer.cpp:617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617) — `VERIFIED_SOURCE` |
| `SYNC_HISTORY` | `DumpHistory()` выводит историю checksum'ов; доступно при `cheatEnabled` или серверном запросе; хранит до 1000 последних кадров (в `CMakeLists.txt` `SYNC_HISTORY` принудительно включён) | [DumpHistory.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/DumpHistory.cpp#L16), [CMakeLists.txt:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L255) — `VERIFIED_SOURCE` |
| `SYNCDEBUG` | CMake-опция `SYNCDEBUG` (требует `SYNCCHECK=true`): `CSyncDebugger` хранит историю присваиваний с backtrace и по desync запрашивает блоки для поиска первого расхождения | [CSyncDebugger.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncDebugger.h), [rts/CMakeLists.txt:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/CMakeLists.txt#L18) — `VERIFIED_SOURCE` |
| `Spring.GetPrevFrameSyncChecksum()` | Lua API возвращает checksum предыдущего закрытого кадра (строка, не число из-за 24-битной точности Lua number); `Platform.hasSyncChecksums` показывает, собран ли движок с `SYNCCHECK` | [LuaUnsyncedRead.cpp:1338](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1338), [LuaConstPlatform.cpp:154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstPlatform.cpp#L154) — `VERIFIED_SOURCE` |
| `Spring.GetPlayerInfo` | Возвращает `isDesynced` (12-й результат, см. changelog 105-1775); может использоваться UI/диагностикой | [LuaSyncedRead.cpp:2205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2205) — `VERIFIED_SOURCE`; `DOCUMENTED` в changelog |
| `--sync-version` | Печатает `SpringVersion::GetSync()` и выходит; для dedicated и legacy | [SpringApp.cpp:520](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L520), [dedicated/main.cpp:91](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L91) — `VERIFIED_SOURCE` |
| `--test-creg` | Проверка полноты CREG-классов (не desync, но полезно для сохранений) | [SpringApp.cpp:545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L545) — `VERIFIED_SOURCE` |

### Практический чек-лист

1. Воспроизвести на `spring-headless` с `fixedrngseed` и одинаковым start script (как в `synctest`).
2. Включить `SYNCDEBUG`/`SYNC_HISTORY` (или брать дампы состояния через `DumpGameStateOnDesync`).
3. Сравнить `DumpState` между процессами/платформами; сузить интервал кадров аргументами `/dumpstate`.
4. Проверить последние изменения в synced Lua/C++ и FPU/порядок обхода.
5. Для Lua-модов: убедиться, что в synced-коде нет доступа к unsynced-состоянию/вводу, используется `math.random` движка, таблицы сортируются, `SendToUnsynced` используется только для передачи наверх.

## 6. `synctest` и CI

- `test/synctest/README.md` описывает тест: `spring-headless --isolation --write-dir ./bar-data startscript.txt`
  запускает сценарий `luarules synctest 2000 0.33 0.33 0.1 0.5 100` с `fixedrngseed=123123`, `debugcommands`
  `2:cheat|3:globallos|4:luaui disable|15:luarules synctest ...|20:setspeed 20|21:speedcontrol 0|2200:quitforce`,
  ожидает `bar-data/synctest_synchash.json` с `digest` на кадре ~2200.
  ([test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md),
  [test/synctest/synctest-startscript.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/synctest-startscript.txt) — `DOCUMENTED`.)
- `LuaUI` отключается намеренно: unsynced-виджеты могут выдавать приказы в симуляцию, и кадр их применения зависит от
  wall-clock (в README приведён пример `unit_bombers_default_hold_fire.lua`, где Hold Fire применяется на кадре 53 или
  54) (`DOCUMENTED`).
- Workflow `.github/workflows/synctest.yml` собирает артефакты движка под `amd64-linux`, `arm64-linux`,
  `amd64-windows`, качает pinned BAR game/map через `pr-downloader`, запускает `spring-headless` и сверяет `digest`
  через `cross-platform-check`; расхождение хэшей между архитектурами — ошибка (`DOCUMENTED` по
  [.github/workflows/synctest.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/synctest.yml)).
- Отдельный workflow `.github/workflows/streflop-float-test.yml` собирает `tools/sync-test` (`streflop-float-test`) в
  режиме SSE и сравнивает результаты с NEON-эталоном; тест использует `-ffp-contract=off`, `-fno-strict-aliasing`,
  baseline SSE2 и запрет AVX/FMA (`DOCUMENTED` по [.github/workflows/streflop-float-test.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/streflop-float-test.yml),
  [tools/sync-test/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/sync-test/CMakeLists.txt)).
- Локальная команда сборки/запуска synctest описана в [../engine-development/build-and-test.md](../engine-development/build-and-test.md).

## 7. Ограничения и честные оговорки

- `SYNCCHECK` ловит **факт** расхождения, но не его причину; для причины нужны дампы/sync debugger/логи.
- Sync-check не является античитом: клиент может изменить свой бинарник/состояние и слать любые checksum'ы
  (см. [../multiplayer/security.md](../multiplayer/security.md)).
- Сохранения (`ssf`/`slsf`) не являются идеальным снимком; загрузка сохранения и продолжение с теми же входами может
  разойтись с оригиналом (`DOCUMENTED` в netcode-overview; `CregLoadSaveHandler` сериализует состояние, но
  не гарантирует mid-game join/replay-seek).
- Межплатформенная детерминированность поддерживается для x86-64 и ARM64 (CMake отклоняет другие архитектуры,
  [CMakeLists.txt:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L111) — `VERIFIED_SOURCE`), но достигается дисциплиной кода и streflop, а не автоматически.

## 8. Типичные ошибки

| Ошибка | Почему это проблема | Как правильно |
|---|---|---|
| Считать, что `SYNCCHECK` проверяет всё состояние | В хеш попадают операции над synced-типами (`SyncedPrimitive` и наследники); сырые поля и контейнеры напрямую не хешируются | Проверяйте изменения поведения/симуляции и на других synced-полях; используйте `SYNCDEBUG`/дампы |
| Ожидать, что `SYNCCHECK` — античит | Клиент может подменить checksum/бинарник | См. [../multiplayer/security.md](../multiplayer/security.md) |
| Тестировать синхронизацию с включённым `LuaUI` | Unsynced-виджеты применяют приказы по wall-clock (кадр 53/54) | Отключайте `luaui` в synctest, как в README |
| Использовать `os.time`/`io`/`os.clock`/`pairs` без сортировки в synced Lua | Разные значения/порядок у клиентов | Только детерминированные источники, `math.random` движка, сортировка ключей |
| Менять `modrules`/частоты только у части клиентов | Разная симуляция и разные checksum | Одинаковые правила и конфиг у всех; проверяйте на x86-64/arm64 |
| Считать `NETMSG_PATH_CHECKSUM` остановкой игры | При расхождении лишь предупреждение и очистка кэша | Проверяйте логи и причину расхождения |
| Забыть `--sync-version` перед тестом | Разные сборки дают разные результаты/несовместимый протокол | Сверяйте версию и архивы у всех участников |

## Связанные материалы

- [Сеть и синхронизация](index.md)
- [Multiplayer: обзор и проверка матча](../multiplayer/index.md)
- [Архитектура multiplayer-матча](../multiplayer/architecture.md)
- [Безопасность и античит](../multiplayer/security.md)
- [Проект 24. Multiplayer Determinism Test](../projects/24-multiplayer-match.md)
- [Урок 09. Проверка мультиплеера](../tutorials/09-multiplayer-test.md)
- [Сборка и тестирование движка](../engine-development/build-and-test.md)

## Следующий шаг

Проверьте свой мод на тестовом сетевом матче по [уроку 09](../tutorials/09-multiplayer-test.md) и [проекту 24](../projects/24-multiplayer-match.md).

??? info "Источники и проверка достоверности"

    Утверждения о `CSyncChecker`, `CheckSync`, инструментах и `synctest` сверены с pinned-коммитом
    `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`), а сведения из README/workflow помечены
    `DOCUMENTED`. Сетевые запуски и `synctest` в рамках подготовки раздела не выполнялись (`PARTIAL` для прикладных
    рекомендаций).

    Основные исходники и документы: `rts/System/Sync/*`, `rts/Net/GameServer.cpp`, `rts/Net/NetCommands.cpp`,
    `rts/Game/Game.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `rts/Lua/LuaUnsyncedRead.cpp`, `rts/System/GlobalConfig.cpp`,
    `CMakeLists.txt`, `test/synctest/README.md`, `.github/workflows/synctest.yml`,
    `.github/workflows/streflop-float-test.yml`, `tools/sync-test/CMakeLists.txt`.
