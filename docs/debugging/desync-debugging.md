# Отладка desync

Практическая инструкция по поиску причин desync в Recoil Engine **2026.11.11**
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): как движок обнаруживает
расхождение, какие команды и дампы использовать и в каком порядке проверять
версии, контент, Lua и C++. Подробная теория синхронизации — в
[../networking/desync.md](../networking/desync.md); модель сети — в
[`netcode-overview.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown).
Многоклиентские запуски в этом окружении не выполнялись (`PARTIAL`).

## Как движок обнаруживает desync

- Включён **`SYNCCHECK`** (default `TRUE`, `Required for online play!`):
  каждое присваивание synced-переменных обновляет 32-битный rolling checksum
  (`CSyncChecker::Sync`, `NewFrame`, `SetPrevChecksum`).
- Клиенты отвечают на sync-запросы сервера checksum'ом кадра; сервер
  группирует игроков с одинаковыми checksum и рассылает предупреждение о
  desync, если группы разошлись (`GameServer.cpp`: `desyncGroups`, `SyncError`).
- **`DumpGameStateOnDesync`** (bool, default `true`) включает дамп состояния при
  обнаружении desync.
- После обработки кадра checksum сохраняется в `prevChecksum`; из Lua его
  можно прочитать как строку через `Spring.GetPrevFrameSyncChecksum()`
  (возвращает dummy/нечисловое значение, если `Platform.hasSyncChecksums` =
  false или кадров ещё не было).

## Инструменты и команды

### 1. Проверка окружения

```bash
# У всех участников должна совпадать sync-версия
./spring --sync-version

# Проверить checksum архива (записывает в ArchiveCache)
./spring --calc-checksum "MyGame v1.0"
./spring --calc-checksum "MyMap"
```

- `--sync-version` печатает sync-версию (`SpringVersion::GetSync()`) без
  префикса `Spring ` (совместимо с `spring-dedicated --sync-version`).
- Игра, зависимости, карта, `modrules`, `modoptions` и start script должны
  быть одинаковыми. `ArchiveScanner::CheckArchive` сравнивает SHA-512
  checksum архива с сервером при подключении.
- `DisableDemoVersionCheck` не меняет синхронизацию, только разрешает смотреть
  реплеи другой версии (может привести к desync/крашу) — не используйте для
  мультиплеера.

### 2. Дамп состояния `/DumpState`

- Unsynced-команда `/DumpState [minFrame] [maxFrame] [period] [floats]`
  работает только при включённых cheats (или по запросу сервера).
- Файлы создаются в writable data-dir с именами вида
  `ClientGameState-<random>-[<min>-<max>].txt`, `ServerGameState-...`,
  `ReplayGameState-...` (и `*SyncedRNG-...` для RNG); в заголовке — syncVer,
  mapName, modName, диапазон кадров. Дамп содержит хеши/поля unit/feature/
  projectile/team/weapon/moveType/скриптов и контрольные суммы.
- Для синтеза desync есть synced-команда `/fakedesync` (искажает состояние
  локального клиента) — см. `SyncedGameCommands.cpp`; используйте только для
  тестирования механизма.

### 3. История и SyncDebugger

- **`SYNC_HISTORY`** в `CMakeLists.txt` принудительно включена
  (`set(... ON ... FORCE)`); `CSyncChecker` хранит кольцевую историю checksum'ов
  последних кадров (`MAX_SYNC_HISTORY = 2500000`,
  `MAX_SYNC_HISTORY_FRAMES = 1000`, ~10 секунд типичного матча).
- **`CSyncDebugger`** (`SyncDebugger.h`, под `#ifdef SYNCDEBUG`) хранит историю
  присваиваний с backtrace (на хосте) и позволяет серверу запросить блоки у
  клиентов, чтобы указать первое расходящееся присваивание; для работы нужна
  сборка с `SYNCDEBUG` и backtrace. В обычной конфигурации CMake опции
  `SYNCDEBUG` не найдено (`PARTIAL` — проверяйте свою сборку).
- `DumpHistory.cpp` использует `SyncChecker::GetFrameHistory` для дампа истории
  по запросу.

### 4. Синхронные тесты

- `test/synctest/` — CI-тест на BAR + карте: запускает seeded-сценарий,
  сравнивает JSON digest между amd64-linux, arm64-linux, amd64-windows.
  Описание и локальный запуск — в
  [`test/synctest/README.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md).
  Важное замечание оттуда: unsynced LuaUI-виджеты, отдающие приказы в
  симуляцию, делают момент применения приказа зависимым от wall-clock
  (`luaui disable` в тесте обязателен для воспроизводимости).
- `tools/sync-test/` — тест streflop-вычислений для SSE/NEON/ARM64 с
  эталонными результатами; проверяет побитовую воспроизводимость плавающей
  точки.

## Типичные причины desync

| Причина | Как проверить | Что делать |
|---|---|---|
| Разные архивы/версия/`modrules`/`modoptions` | `--sync-version`, `--calc-checksum`, сравнить start script | Выровнять версию движка и контент у всех участников |
| Несинхронизированные источники в synced-коде (`io/os/time`, `os.clock`, `math.random` вне synced-реализации, позиция мыши/камера, unsynced-данные) | Поиск по synced-коду и гаджетам | Убрать wall-clock/локальные данные из симуляции; использовать synced RNG/детерминированные значения |
| Неупорядоченный обход таблиц в synced-коде (`pairs` по таблице со строковыми ключами) | Проверка мест, где порядок влияет на результат | Сортируйте ключи или используйте массивы; помните, что synced `pairs` заменён на `SyncedPairs` |
| Гонки/недетерминированный порядок многопоточных операций в C++ | Воспроизводимость на разных машинах/сборках | Обновляйте версию с исправлениями (в 2026.09 исправлена гонка QTPFS: внешние запросы staging-ятся до внутреннего реестра) |
| Плавающая точка: x86-64 vs arm64, SIMD/streflop | Сравнение битовых результатов, `tools/sync-test` | Не отключайте/не подменяйте streflop; избегайте нестандартных флагов компилятора (CMake предупреждает) |
| Несинхронные действия Lua: изменение synced-состояния из unsynced, `Spring.SendLuaRulesMsg`/приказы из виджетов | Проверка `AllowCommand`, `SendToUnsynced`/`Spring.SendLuaRulesMsg`, виджетов | Приказы должны формироваться детерминированно; `SYNCED` proxy только для чтения копии |
| Отсутствующие модели/контент | Лог загрузки | С 2025.01 отсутствие модели даёт ошибку загрузки (а не тихую замену), чтобы избежать desync |
| Реплеи/сохранения | Версия движка/контента, формат `.sdfz` | Реплей привязан к версии движка и контенту; сохранения не гарантируют точного продолжения |

## Порядок расследования

1. Соберите `--sync-version`, checksums, `infolog.txt` всех участников.
2. Воспроизведите с минимальным набором гаджетов/виджетов (отключите
   подозрительные, особенно виджеты, отдающие приказы).
3. Включите `LogSections` для Lua/VFS/Network (`UDPConnectionLogDebugMessages`,
   `LogClientData`, `ServerLogInfoMessages` — config-ключи).
4. Запросите дамп состояния на кадрах до/после расхождения (`/DumpState`,
   `DumpGameStateOnDesync`), сравните файлы между клиентами.
5. Проверьте synced-Lua на детерминизм (порядок, random, время, таблицы,
   доступ к unsynced), затем C++/SIMD/потоки.
6. Проверьте исправление на воспроизводимом сценарии (`test/synctest`,
   повторные прогоны).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Desync только у части игроков | Другой архив/`modrules`/`modoptions`/start script | Сравните checksums и настройки; `ArchiveScanner::CheckArchive` сверяет SHA-512 |
| `/DumpState` ничего не делает | Не включены cheats или команда вызвана из synced-кода | Включите cheats (или запрос сервера); команда unsynced |
| `GetPrevFrameSyncChecksum()` вернул dummy/строку, которую нельзя превратить в число | `Platform.hasSyncChecksums == false` или кадров ещё не было; checksum — строка | Проверьте `Platform.hasSyncChecksums`; сравнивайте строки, не используйте `tonumber` (потеря точности) |
| Desync не воспроизводится в одиночной игре | Причина в сети/рассинхроне виджетов или разных сборках | Используйте `test/synctest`, `luaui disable` и одинаковые сборки/флаги |
| Симптомы плавающей точки на arm64/x86-64 | Различия FP/SIMD или кастомные флаги компилятора | Проверьте `tools/sync-test`; не меняйте флаги, ломающие streflop |
| `DisableDemoVersionCheck` «лечит» реплей, но начинается desync | Настройка только для реплеев другой версии | Не используйте для мультиплеера; держите одинаковую версию/контент |

## Ограничения

- В этом окружении многоклиентская игра и команды дампов/synctest не
  проверялись (`PARTIAL`).
- `Spring.GetPrevFrameSyncChecksum()` возвращает строку; не пытайтесь
  преобразовать её в число в Lua (потеря точности 24-битной мантиссой).
- `/DumpState` требует cheat-режима; в продакшене используйте
  `DumpGameStateOnDesync` и серверные механизмы.
- Опция сборки `SYNCDEBUG` не найдена в CMake pinned commit (`PARTIAL`).

??? note "Внутреннее устройство движка (C++)"
    - Rolling checksum и `SYNCCHECK`: [`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250-L253),
      [`SyncChecker.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.cpp#L17-L58).
    - `DumpGameStateOnDesync` и `Spring.GetPrevFrameSyncChecksum()`:
      [`GlobalConfig.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L70),
      [`LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1325-L1350).
    - `/DumpState`: [`UnsyncedGameCommands.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L3717-L3735),
      [`DumpState.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/DumpState.cpp#L200-L235).
    - История checksum: [`SyncChecker.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sync/SyncChecker.h#L10-L60);
      `SYNC_HISTORY` принудительно `ON` в CMake.
    - Проверка архива: [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L1721-L1740).

## Связанные разделы

- [../networking/desync.md](../networking/desync.md)
- [../multiplayer/index.md](../multiplayer/index.md),
  [../multiplayer/replays.md](../multiplayer/replays.md)
- [lua-errors.md](lua-errors.md), [logging.md](logging.md)
- [../performance/techniques-simd-ecs-dod.md](../performance/techniques-simd-ecs-dod.md)
- [../troubleshooting/desync.md](../troubleshooting/desync.md)

??? info "Источники и проверка достоверности"
    - `rts/System/Sync/SyncChecker.*`, `SyncDebugger.h`, `DumpState.cpp`,
      `DumpHistory.cpp`, `rts/Net/GameServer.cpp`, `rts/Net/NetCommands.cpp`,
      `rts/Lua/LuaUnsyncedRead.cpp`, `CMakeLists.txt`, `test/synctest/README.md`,
      `tools/sync-test/`, `doc/site/content/articles/netcode-overview.markdown`.
    - Факты о механизме/командах подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); многоклиентские проверки и `SYNCDEBUG` — `PARTIAL`.

## Следующий шаг

Если desync воспроизводится в вашей игре, начните с быстрого чек-листа в
[../troubleshooting/desync.md](../troubleshooting/desync.md).
