# Руководство: инфраструктура multiplayer RTS

Это практическое руководство по запуску и интеграции Recoil Engine `2026.11.11` в multiplayer-инфраструктуру: от лобби и загрузки контента до autohost-бота и масштабирования. Вы найдёте схему компонентов, быстрый старт локального тестового матча, обязательные поля start script и типовые проблемы. Все технические детали проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Из чего состоит инфраструктура

```mermaid
flowchart LR
  L["Внешний лобби-клиент<br/>(SpringLobby, Chobby, свой UI)"] -->|"start script / spring://"| E["spring / spring-headless / spring-dedicated"]
  L -->|"метаданные карт/модов"| U["unitsync (библиотека)"]
  L -->|"скачивание контента"| P["pr-downloader"]
  A["Autohost / бот"] -->|"UDP AutohostInterface"| E
  E -->|"UDP :8452 (HostPort)"| C1["Клиенты spring / spring-headless"]
  E -->|"демо"| D["demos/ или demos-server/"]
  P -->|"архивы .sdp/.sd7/.sdz/.sdd"| V["VFS/data dir"]
  V --> E
```

- **Ядро матча** — движок (`spring`, `spring-headless`, `spring-dedicated`). Он не содержит lobbyserver,
  matchmaking и списка серверов; его задача — принять start script (или URI), загрузить контент через VFS,
  поднять/подключиться к `CGameServer` и провести детерминированную партию
  (`DOCUMENTED`: [technicalities-of-starting-a-match.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/technicalities-of-starting-a-match.markdown);
  `VERIFIED_SOURCE`: [SpringApp.cpp:704](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L704)).
- **Лобби-клиент** (внешний процесс или встроенный `LuaMenu`, загружаемый из архива меню) собирает состав
  игроков/команд, опции модов и генерирует `script.txt`. Он также может передать движку `spring://` URI для
  подключения к уже созданному хосту.
- **Autohost** — программа-бот, которая держит комнату на lobbyserver, генерирует start script и запускает
  `spring-dedicated`; общается с движком через UDP `AutohostInterface` (если задан `AutohostPort`) либо через
  stdin/stdout лог (внешними средствами). `AutohostInterface` не является частью протокола игры — это
  отдельный сервисный канал событий/команд ([AutohostInterface.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/AutohostInterface.cpp#L24) — `VERIFIED_SOURCE`).
- **`unitsync`** — библиотека для чтения метаданных архивов (карты, моды, опции) внешними лобби; исходники в
  `tools/unitsync/` ([unitsync_api.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync_api.h) — `VERIFIED_SOURCE`).
- **`pr-downloader`** — загрузчик контента (Rapid/HTTP/CDN), цель `pr-downloader` в CMake; движок использует его
  библиотеку для загрузки архивов ([legacy/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt) — `VERIFIED_SOURCE`).

## 2. Быстрый старт: локальный тестовый матч

1. Соберите движок (см. [../engine-development/build-and-test.md](../engine-development/build-and-test.md)); для
   сервера без графики достаточно целей `spring-dedicated` и `spring-headless`, для клиента — `spring`.
2. Подготовьте data-dir с игрой и картой. Для теста можно использовать `pr-downloader` (если контент доступен)
   или положить архивы в `games/`/`maps/` data-dir вручную; движок ищет их через `ArchiveScanner`/VFS
   ([FileSystemInitializer.cpp:65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L65) — `VERIFIED_SOURCE`).
3. Создайте `script.txt` (пример в [dedicated-server.md](dedicated-server.md)): хост — `IsHost=1` и
   `MyPlayerName`, совпадающий с записью `[PLAYER0]`; клиент — `IsHost=0`, `HostIP` хоста, `HostPort` (default
   8452), `MyPlayerName`, `MyPasswd`.
4. Запустите хост:
   - `spring-dedicated script.txt` — без локального клиента (нужен отдельный клиентский процесс);
   - `spring --server 0.0.0.0 script.txt` или `spring-headless script.txt` с `IsHost=1` — с локальным клиентом;
   - `spring-headless --only-local script.txt` — локальный одиночный запуск без UDP-сокета.
5. Запустите клиент(ы): `spring script_client.txt` или `spring "spring://user:pass@host:8452"`.
6. Готовность: клиент после загрузки пришлёт `PLAYERNAME`; при `StartPosType=ChooseInGame` (2) нужно выбрать
   стартовую позицию и нажать Ready; при `StartPosType=3` (`ChooseBeforeGame`) позиции заданы в `TEAM`
   (`StartPosX/Z`) и клиент считается готовым сразу. Через `GameStartDelay` (default 4 с) начнётся партия.

## 3. Start script: обязательные и полезные поля

| Поле `GAME` | Назначение | Источник |
|---|---|---|
| `MapName` | Имя карты (`.smf` или версионное имя) | [GameSetup.cpp:627](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L627) |
| `GameType` | Имя/версия мода (Rapid tag/archive) | [GameSetup.cpp:626](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L626) |
| `IsHost` | 1 — запустить `CGameServer` локально; 0 — клиент к `HostIP:HostPort` | [ClientSetup.cpp:56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L56) |
| `HostIP`, `HostPort` | Адрес bind/подключения и UDP-порт (default 8452; `HostIP` default `localhost` в обычной сборке, пусто в dedicated) | [ClientSetup.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L18) |
| `MyPlayerName`, `MyPasswd` | Имя и пароль для `ATTEMPTCONNECT`; имя должно совпадать с `Name=` в `[PLAYERn]` (иначе только spectator-путь) | [ClientSetup.cpp:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L53), [GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959) |
| `GameStartDelay` | Задержка старта после готовности, секунды (default 4) | [GameSetup.cpp:631](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L631) |
| `StartPosType` | 0 fixed, 1 random, 2 choose in game, 3 choose before game | [GameSetup.cpp:651](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L651) |
| `RecordDemo` | 0 отключает запись демо у хоста (default 1) | [GameSetup.cpp:633](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L633) |
| `OnlyLocal` | 1 — без UDP-сокета (только локальный клиент; полезно для параллельных реплеев) | [GameSetup.cpp:676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L676) |
| `FixedRNGSeed` | Ненулевой seed для воспроизводимости (0 = случайный из `GameID`/RNG) | [GameSetup.cpp:624](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L624), [GameServer.cpp:201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L201) |
| `GameID` | Фиксированный 16-байтовый hex ID (иначе генерируется) | [GameSetup.cpp:625](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L625), [GameServer.cpp:2169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2169) |
| `MapHash`, `ModHash` | Готовые SHA-512 hex-хэши для dedicated-запуска без локального сканирования архивов | [GameSetup.cpp:577](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L577), [dedicated/main.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L164) |
| `AutohostIP`, `AutohostPort` | Адрес/порт внешнего autohost (передаются в config overlay) | [ClientSetup.cpp:72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L72) |
| `ModOptions` | `LuaGaia`, `LuaDevMode`, `NoHelperAIs`, `MaxUnits`, `DisableMapDamage`, `GhostedBuildings`, `MaxSpeed`, `MinSpeed`, `FixedAllies` и др. — передаются в `CGameSetup` и симуляцию; `MapOptions` аналогично | [GameSetup.cpp:633](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L633) |
| `[RESTRICT]` | Ограничения юнитов по `UnitN`/`LimitN` | [GameSetup.h:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.h#L141) |

## 4. Интеграция лобби и контента

1. **Метаданные.** Лобби вызывает `unitsync` (`tools/unitsync/unitsync_api.h`) для списка карт/модов/опций и
   генерации `CGameSetup`-совместимого скрипта. Движок и `unitsync` используют общий `ArchiveScanner`/VFS-код,
   поэтому версии форматов должны совпадать.
2. **Доставка контента.** Лобби/лаунчер скачивает `.sdp`/`.sd7`/`.sdz`/`.sdd` через `pr-downloader` или свой
   менеджер; движок ожидает архивы в data-dir (`games/`, `maps/`, `packages/` и т.п. — см. `DataDirLocater`).
   Для локальной разработки удобно использовать `--isolation-dir <dir>` и `--write-dir <dir>`, чтобы не
   смешивать данные с основной установкой ([SpringApp.cpp:475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L475) — `VERIFIED_SOURCE`).
3. **Запуск матча.** Лобби:
   - генерирует `script.txt` и запускает `spring-dedicated script.txt` (или `spring --server` для хост-игрока,
     либо `spring-headless` для серверного клиента);
   - либо передаёт клиентам метаданные `HostIP/HostPort/MyPlayerName/MyPasswd` (через lobbyserver), и клиент
     запускает `spring "spring://..."` или генерирует minimal `IsHost=0` скрипт;
   - может использовать `Spring.Restart`/`Spring.Reload` из LuaMenu для перезапуска движка с новым скриптом
     (LuaUnsyncedCtrl, доступно LuaMenu/UI).
4. **Autohost.** Если нужен автоматический контроль, запустите отдельный сервис, который:
   - слушает UDP-порт `AutohostPort` для событий движка (`SERVER_STARTED`, `SERVER_STARTPLAYING`,
     `PLAYER_JOINED`, `PLAYER_READY`, `SERVER_GAMEOVER`, `PLAYER_LEFT`, `PLAYER_CHAT`, `GAME_LUAMSG`,
     `GAME_TEAMSTAT`);
   - отправляет движку текстовые команды/чат (`GetChatMessage()` в `CGameServer::Update()`); строки без `/` идут
     в чат, с `/` — в `PushAction` (серверные команды: `kick`, `mute`, `forcestart`, `setmaxspeed`, `cheat`,
     `pause` и т.д.);
   - проверяет `GameID`/демо-путь из `SERVER_STARTPLAYING`.
5. **Порты/сеть.** Наружу публикуйте один UDP-порт на матч (`HostPort`); `AutohostPort` держите на
   loopback/защищённой сети. Клиентский `SourcePort=0` предпочтителен. Подробности транспорта —
   [../networking/index.md](../networking/index.md).

## 5. Масштабирование и лимиты

| Параметр | Значение/рекомендация | Источник/статус |
|---|---|---|
| Максимум игроков | `MAX_PLAYERS = 251`, `MAX_TEAMS = 255`, `MAX_AIS = 255` в движке; `playerNum` в протоколе — `uint8`, `SERVER_PLAYER = 255` | `VERIFIED_SOURCE` ([GlobalConstants.h:77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L77), [GameServer.h:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L32)) |
| Практическое число игроков | Ограничено не только `MAX_PLAYERS`, но и CPU клиентов (каждый симулирует всё), bandwidth relay и задержкой очереди; dedicated-сервер не симулирует, но хранит кэш пакетов | `VERIFIED_SOURCE`/`DOCUMENTED` (см. [architecture.md](architecture.md)) |
| Один матч на процесс | `UDPListener` занимает один `HostPort`; при занятом порте запуск падает (кроме демо) | `VERIFIED_SOURCE` ([GameServer.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L171)) |
| Кэш пакетов | При `allowSpecJoin` или `canReconnect` `packetCache` не очищается на старте и хранит все broadcast-пакеты игры; это цена mid-game join/reconnect | `VERIFIED_SOURCE` ([GameServer.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L579), [GameServer.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2264)) |
| Bandwidth | `LinkOutgoingBandwidth` (клиент, default 64 KiB/s), `LinkIncoming*` на сервере (sustained/peak/maxPacketRate/maxWaitingPackets) | `VERIFIED_SOURCE` ([GlobalConfig.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L38)) |
| Потери | `NetworkLossFactor` 0..2; для нестабильных сетей можно повысить, но это увеличивает частоту повторов и трафик | `VERIFIED_SOURCE` ([GlobalConfig.cpp:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L11)) |
| Таймауты | `InitialNetworkTimeout=30`, `NetworkTimeout=120`, `ReconnectTimeout=15`; увеличивайте при медленном контенте/медленной загрузке, но помните о зависании слотов | `VERIFIED_SOURCE` ([GlobalConfig.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L16)) |
| CPU | `LagProtection` снижает `internalSpeed` при высокой загрузке клиентов (цель 60% median или 75% max CPU); сервер сам не считает игру | `VERIFIED_SOURCE` ([GameServer.cpp:910](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L910)) |
| Изоляция процессов | Запускайте отдельный процесс/контейнер на матч; ограничивайте память с учётом кэша пакетов и демо-записи | Рекомендация на основе кода (`VERIFIED_SOURCE` для механизмов) |

## 6. Автоматизированное тестирование

- **`spring-headless --only-local`** с start script — быстрый smoke test симуляции без сети/GPU. В
  `test/synctest/README.md` приведена команда с `--isolation --write-dir ./bar-data`, `pr-downloader` для
  pinned BAR и проверкой `synctest_synchash.json`.
- **`synctest`** в CI: `.github/workflows/synctest.yml` запускает сценарий на `amd64-linux`, `arm64-linux`,
  `amd64-windows` и сравнивает `digest` (см. [../networking/desync.md](../networking/desync.md)).
- **`streflop-float-test`**: `tools/sync-test` (`cmake -B build -S tools/sync-test -DSTREFLOP_MODE=SSE`;
  сборка `streflop-float-test`) — проверка идентичности float-операций SSE/NEON/Soft (`DOCUMENTED` по workflow
  и `tools/sync-test/CMakeLists.txt`).
- **`UDPConnection`/`UDPListener` тест**: `test/engine/System/Net/TestUDPListener.cpp` (цель `test_UDPListener`,
  отключается при `CI` env); проверяет базовое соединение/listener (см. `test/CMakeLists.txt:94`).
- **`test/validation/*.sh`** — shell-скрипты интеграционной валидации; требуют собранных бинарников и контента
  (не запускались при подготовке этой страницы).
- **`demotool`** — офлайн-разбор записанных демо (см. [replays.md](replays.md)).

## 7. Типовые проблемы инфраструктуры

| Симптом | Вероятная причина | Что проверить |
|---|---|---|
| `Connection rejected: client version '...' mismatch` | Версия движка клиента не совпадает с первым подключившимся | `--sync-version`, одинаковый билд/тег у всех |
| `Connection rejected: Incorrect password` | `MyPasswd` не совпадает с `Password=` в `[PLAYERn]` | start script, регистр/пробелы в имени |
| `Connection rejected: User name not authorized to connect` | Имя не найдено в скрипте, а `AllowSpectatorJoin=0` (`spring-dedicated` default) | Добавить `[PLAYERn]` или включить `AllowSpectatorJoin` (осознанно) |
| `GameDataTooLarge` / не подключается | Start script + хэши после сжатия > 65535 байт | Сократить скрипт/число игроков/опций |
| Сервер не принимает пакеты | Порт занят/закрыт файрволом, неверный `HostIP`/NAT | UDP `HostPort`, логи `UDPListener`, `ServerSleepTime` |
| Роли/готовность не совпадают | `StartPosType`, `TeamLeader`, `Spectator`, `FixedAllies` | `script.txt` секции `PLAYER/TEAM/ALLYTEAM`, логи `GameServer` |
| Reconnect не работает | `ReconnectTimeout=0` или сервер не получал пакетов дольше таймаута | Конфиг `ReconnectTimeout`, `NetworkTimeout`; см. [joining-reconnecting.md](joining-reconnecting.md) |
| Desync | Разные версии/контент, FPU, Lua unsynced в synced, разный билд | [../networking/desync.md](../networking/desync.md), `DumpGameStateOnDesync`, `--sync-version` |

## Связанные материалы

- [Multiplayer: обзор и проверка матча](index.md)
- [Dedicated server, headless и хостинг](dedicated-server.md)
- [Архитектура multiplayer-матча](architecture.md)
- [Сеть и синхронизация](../networking/index.md)
- [Проект 24. Multiplayer Determinism Test](../projects/24-multiplayer-match.md)
- [Урок 09. Проверка мультиплеера](../tutorials/09-multiplayer-test.md)

## Следующий шаг

Закрепите инфраструктуру практической проверкой по шагам [проекта 24](../projects/24-multiplayer-match.md) и [урока 09](../tutorials/09-multiplayer-test.md).

??? info "Источники и проверка достоверности"

    Технические детали сверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`
    (`VERIFIED_SOURCE`); ссылки на источники приведены в таблицах и по тексту. Документированные положения
    (`DOCUMENTED`) отмечены отдельно. Интеграционные запуски лобби/autohost при подготовке не выполнялись
    (`PARTIAL` для прикладных сценариев).
