# Multiplayer: как устроен и как проверить сетевой матч

Для первого сетевого теста достаточно двух клиентов. Возьмите одинаковую версию движка, карты и игры, затем убедитесь, что оба клиента вошли в матч. Только после этого разбирайте рассинхронизацию симуляции.

Этот раздел объясняет, как Recoil Engine `2026.11.11` проводит сетевую партию: кто в ней за что отвечает, почему по сети передаются только вводы и как убедиться, что два клиента считают один и тот же мир. Сначала вы поймёте модель сети и роли участников, затем пройдёте практическую проверку матча (хост, выделенный сервер, клиенты, логи и синхронизация) и найдёте карту остальных страниц раздела. Все ссылки на исходники ведут на pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`).

## Что это такое

Recoil Engine (форк Spring RTS) использует **детерминированную lockstep-симуляцию с relay-сервером для обмена вводами**, а не репликацию состояния (state replication) и не классическую схему «сервер считает, клиенты рисуют».

- Каждый клиент **сам симулирует игру** из одной и той же последовательности вводов.
- Сервер **не хранит и не рассылает состояние мира**: он проверяет отправителя, ведёт кадровый такт, рассылает сервисные события и ретранслирует команды.
- Если вычисления клиентов расходятся, это обнаруживается сверкой контрольных сумм (`SYNCCHECK`), а не серверным пересчётом.

## Зачем это нужно

Представьте матч 2×2: каждый игрок строит базу, ведёт бой и отдаёт приказы. Если сервер начнёт присылать клиентам позиции и здоровье всех юнитов, это потребует огромного трафика и отдельной серверной симуляции. Вместо этого движок отправляет всем одинаковые приказы (`MOVE`, `ATTACK`, постройка), а каждый клиент применяет их в одном и том же кадре.

Такая схема экономична, но предъявляет жёсткое требование: **любое** различие в вычислениях (Lua, C++, случайные числа, порядок обхода таблиц) ломает партию. Поэтому разработчику мода важно:

1. понимать, что уходит в сеть, а что считается локально;
2. уметь запустить тестовый сетевой матч и сравнить логи клиентов;
3. знать, где искать причину рассинхронизации (desync).

## Как это работает

```mermaid
flowchart LR
  subgraph HostOrDedicated["Хост / Dedicated процесс"]
    GS["CGameServer::UpdateLoop()<br/>поток netcode"]
    UL["UDPListener<br/>UDP :8452"]
    LC["CLocalConnection<br/>(если есть локальный клиент)"]
    GS --> UL
    GS --> LC
  end

  subgraph ClientA["Клиент A"]
    NC["CNetProtocol<br/>CGame::ClientReadNet()"]
    UDP["UDPConnection"]
    SIM["CGame::SimFrame()<br/>детерминированная симуляция"]
    LUA["LuaRules / LuaGaia (synced)<br/>LuaUI (unsynced)"]
    NC --> UDP
    NC --> SIM --> LUA
  end

  subgraph ClientB["Клиент B"]
    NC2["CNetProtocol + CGame"]
  end

  UL <-->|"UDP пакеты<br/>chunks + ACK/NAK"| UDP
  UL <-->|"UDP пакеты"| NC2
  LC -->|"очередь пакетов в процессе"| NC
  GS -.->|"broadcast NEWFRAME/KEYFRAME,<br/>ретрансляция команд и чата"| UL
```

Кратко последовательность такая:

1. Хост (или `spring-dedicated`) поднимает `CGameServer` и слушает UDP-порт (`HostPort`, по умолчанию 8452).
2. Клиент подключается пакетом `NETMSG_ATTEMPTCONNECT`, проходит проверку версии/пароля/имени и получает start script (`NETMSG_GAMEDATA`) и свой номер игрока (`NETMSG_SETPLAYERNUM`).
3. Сервер генерирует кадровый такт: на каждый кадр рассылает `NETMSG_NEWFRAME` или раз в 16 кадров `NETMSG_KEYFRAME`.
4. Клиент на каждое такое сообщение вызывает `CGame::SimFrame()`; приказы игроков (`NETMSG_COMMAND`, `NETMSG_SELECT`, `NETMSG_AICOMMAND*`) сервер проверяет по отправителю и ретранслирует всем.
5. Клиенты сверяют контрольные суммы (`NETMSG_SYNCRESPONSE` → `CGameServer::CheckSync()`), и при расхождении сервер фиксирует desync и может запросить дамп состояния.

Итог: сервер является **авторитетным координатором** (состав игроков, пароли/версии, кадровый такт, скорость, синхропроверки, ретрансляция), но **не является авторитетным симулятором**: состояние игры вычисляется независимо каждым клиентом из одинаковой последовательности входов. Поэтому это не «наивный client-server» с серверным состоянием и не строгий lockstep с ожиданием подтверждений на каждый кадр — кадры распространяются сервером как поток `NETMSG_NEWFRAME` с очередью/буфером, а расхождения ловятся `SYNCCHECK` (подробнее — [architecture.md](architecture.md), [../networking/desync.md](../networking/desync.md)).

## Роли участников

| Роль | Что запущено | Симуляция | Приём ввода | Где смотреть в коде |
|---|---|---|---|---|
| Хост-игрок (`IsHost=1` или `--server`) | `spring`/`spring-headless`: `CGame` + локальный клиент `CLocalConnection` + `CGameServer` в отдельном потоке | да | да | [PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798) |
| Dedicated server (`spring-dedicated`) | только `CGameServer`; локального клиента нет | нет | нет (только команды/чат autohost) | [main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111) |
| Клиент-игрок | `spring`/`spring-headless`, `IsHost=0`, connection к серверу | да | да | [NetProtocol.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L52) |
| Spectator | клиент с `Spectator=1` или присоединившийся как зритель; симулирует ту же партию | да | обычно только чат/рисование (настройки `AllowSpectatorJoin`, `/specfullview`) | [GameServer.h:282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L282), [UnsyncedGameCommands.cpp:1114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1114) |
| Autohost (внешний бот) | внешний процесс лобби/бота, связывается с движком по UDP через `AutohostInterface` (`AutohostIP`, `AutohostPort`) | — | — | [AutohostInterface.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/AutohostInterface.h#L15), [GameServer.cpp:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L397) |
| Просмотр реплея | `CPreGame` запускает `CGameServer` с `CDemoReader` как источником кадров и пакетов | да (у локального клиента) | нет (ввод в демо-режиме блокируется/игнорируется) | [PreGame.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L485) |

## Практическая проверка сетевого матча

Ниже — короткий сценарий проверки, согласованный с [уроком 09](../tutorials/09-multiplayer-test.md) и готовым [проектом 24](../projects/24-multiplayer-match.md). В проекте 24 уже лежат start scripts и synced-гаджет, который печатает `lua_hash` и `engine_sync`, поэтому его удобно использовать как эталон.

### 1. Сверьте билд и контент

На всех машинах и у всех бинарников (`spring`, `spring-headless`, `spring-dedicated`) версия должна совпадать:

```bash
./spring --sync-version
./spring-headless --sync-version
./spring-dedicated --sync-version
```

Убедитесь, что у всех участников одинаковые архивы игры и карты в data-dir. Сервер отклоняет клиента при несовпадении `NETWORK_VERSION` или строки sync-версии первого подключившегося; SHA-512 карты/мода при подключении только сравниваются и логируются при расхождении, поэтому одинаковый контент — обязанность организатора.

### 2. Подготовьте start script

Минимальный скрипт для dedicated-сервера (адаптация примера из [урока 09](../tutorials/09-multiplayer-test.md) и [dedicated-server.md](dedicated-server.md)):

```ini
[GAME]
{
    MapName=map.smf;
    GameType=MyGame;
    IsHost=1;
    MyPlayerName=alice;
    HostIP=0.0.0.0;
    HostPort=8452;
    GameStartDelay=4;
    StartPosType=2;
    OnlyLocal=0;
    FixedRNGSeed=12345;

    [PLAYER0]
    {
        Name=alice;
        Password=secret1;
        Spectator=0;
        Team=0;
    }
    [PLAYER1]
    {
        Name=bob;
        Password=secret2;
        Spectator=0;
        Team=1;
    }
    [TEAM0] { TeamLeader=0; AllyTeam=0; Side=Armada; }
    [TEAM1] { TeamLeader=1; AllyTeam=1; Side=Armada; }
    [ALLYTEAM0] { NumAllies=0; }
    [ALLYTEAM1] { NumAllies=0; }
}
```

Клиентский скрипт может быть совсем коротким — после подключения недостающие данные придут в `NETMSG_GAMEDATA`:

```ini
[GAME]
{
    IsHost=0;
    HostIP=127.0.0.1;
    HostPort=8452;
    SourcePort=0;
    MyPlayerName=bob;
    MyPasswd=secret2;
}
```

Вместо клиентского файла можно передать URI: `./spring "spring://bob:secret2@127.0.0.1:8452"`.

### 3. Запустите участников

Вариант А — выделенный сервер и два клиента (три процесса):

```bash
# Терминал 1: сервер без графики и симуляции
./spring-dedicated --isolation --isolation-dir "$DATA_DIR" \
    start-scripts/dedicated-server.txt

# Терминал 2: клиент alice
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/mp-alice \
    start-scripts/client-alice.txt

# Терминал 3: клиент bob
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/mp-bob \
    start-scripts/client-bob.txt
```

Вариант Б — хост-игрок (`spring` или `spring-headless` с `IsHost=1` и `MyPlayerName`) плюс один клиент. Вариант В — локальная проверка без сети: `spring-headless --only-local script.txt` (сокет не создаётся, `OnlyLocal=1`). Полные команды, флаги и готовые файлы — в [проекте 24](../projects/24-multiplayer-match.md).

### 4. Проверьте синхронизацию

1. В логах клиентов найдите строки `[mp-test] syncframe=... engine_sync=... lua_hash=...` (LuaUI) и `[mp-test] frame=... units=... lua_hash=...` (synced-гаджет). Для одинаковых кадров значения `engine_sync` и `lua_hash` у alice и bob должны совпадать.
2. `Platform.hasSyncChecksums` показывает, собрана ли игра с `SYNCCHECK`. Если `false`, `Spring.GetPrevFrameSyncChecksum()` вернёт фиктивное значение (в проекте 24 это видно в UI) — ориентируйтесь на `lua_hash` и логи сервера.
3. Сервер (`spring-dedicated`) при расхождении контрольных сумм пишет `SyncError`/`NoSyncResponse` и при `DumpGameStateOnDesync=true` (по умолчанию) рассылает запрос дампа состояния. На клиентах ищите `[DESYNC WARNING]` и `Sync warning`.
4. Контролируемый тест расхождения: команда `/desync` (требует cheat) намеренно портит состояние локального игрока — запускайте её только на изолированном стенде.
5. Ошибки загрузки Lua (`LuaRules::RunCallIn`) и рассинхронизации попадают в `infolog.txt` клиентов; `spring-dedicated` не использует `--write-dir`, поэтому его лог — это stdout/файл, куда вы перенаправили вывод.

Подробная диагностика и инструменты — в [../networking/desync.md](../networking/desync.md), чек-лист готового проекта — в [проекте 24](../projects/24-multiplayer-match.md).

## Что НЕ входит в движок

| Компонент | Где находится | Статус |
|---|---|---|
| Lobby-сервер, matchmaking, аккаунты, master server | В репозитории движка отсутствует; статья прямо описывает lobbyserver как внешний компонент, передающий метаданные от хоста игрокам | `DOCUMENTED` ([technicalities-of-starting-a-match.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/technicalities-of-starting-a-match.markdown)) |
| Lobby-клиент | Может быть внешним (например SpringLobby) или встроенным LuaMenu (`LuaMenu/main.lua`), запускаемым движком | `VERIFIED_SOURCE` ([LuaMenu.cpp:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L55)) |
| Загрузка контента (карты/игры) | `pr-downloader` (отдельная цель/инструмент), движок сам использует архивы из VFS | `VERIFIED_SOURCE` ([rts/builds/legacy/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt)) |
| Метаданные карт/модов для лобби | `unitsync` (отдельная библиотека/цель) | `VERIFIED_SOURCE` ([tools/unitsync/unitsync_api.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync_api.h)) |

Движок запускает матч по **start script** (TDF-подобный текст) либо по `spring://user:pass@host:port`, а для клиента без полного скрипта — по данным, присланным сервером. Формат start script и распределение ответственности между движком, лобби-клиентом, autohost и lobbyserver описаны в [doc/site/content/articles/start-script-format.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md) и [technicalities-of-starting-a-match.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/technicalities-of-starting-a-match.markdown) (`DOCUMENTED`).

## Типичные ошибки

| Симптом | Вероятная причина | Как проверить и исправить |
|---|---|---|
| `Connection rejected: client version '...' mismatch` | У клиентов разные билды или версии движка | Сравните `--sync-version` у всех; используйте одинаковый билд |
| `Connection rejected: Incorrect password` | `MyPasswd` не совпадает с `Password=` в `[PLAYERn]` | Сверьте имена и пароли в start script; имя должно совпадать точно |
| `Connection rejected: User name not authorized to connect` | Имени нет в скрипте, а `AllowSpectatorJoin=0` (значение по умолчанию у `spring-dedicated`) | Добавьте `[PLAYERn]` или явно включите `AllowSpectatorJoin` |
| Клиенты не видят друг друга / сервер не принимает пакеты | UDP-порт `HostPort` закрыт файрволом или не проброшен; движок не делает NAT traversal | Проверьте доступность UDP 8452 (или вашего порта) и `HostIP`/`HostPort` |
| `GameDataTooLarge` | Start script с хэшами после сжатия больше 65535 байт | Сократите число игроков/опций или сам скрипт |
| Dedicated «не работает» Lua или не рисует | `spring-dedicated` не содержит симуляции и клиента | Смотрите логи клиентов; для локального теста симуляции используйте `spring-headless --only-local` |
| Виджет/гаджет ведёт себя по-разному у клиентов | В synced-коде используется unsynced-состояние, время, `pairs` без сортировки, `math.random` вне движка | См. [../networking/desync.md](../networking/desync.md) и [../multithreading/index.md](../multithreading/index.md) |

## Разделы документации

| Страница | Содержание |
|---|---|
| [architecture.md](architecture.md) | Топология, handshake, PREGAME/INGAME, кадровый такт, sync checks, команды, diff состояния |
| [protocol.md](protocol.md) | Формат UDP-пакетов/chunks, `NETMSG_*`, версия, лимиты, сериализация |
| [../networking/index.md](../networking/index.md) | `UDPConnection`: надёжность, таймауты, loss, NAT/порты, bandwidth |
| [../networking/desync.md](../networking/desync.md) | Детерминизм, `CSyncChecker`, `synctest`, диагностика desync |
| [dedicated-server.md](dedicated-server.md) | `spring-dedicated`, `spring-headless`, `--server`, start scripts |
| [joining-reconnecting.md](joining-reconnecting.md) | Join flow, команды и роли, ready, reconnect, spectator |
| [replays.md](replays.md) | `.sdfz`, `CDemoRecorder/Reader`, DemoTool, ограничения |
| [security.md](security.md) | Модель доверия, античит, скрытая информация, риски |
| [guide-infrastructure.md](guide-infrastructure.md) | Практическое построение инфраструктуры и тестирование |
| [../engine-internals/network-subsystem.md](../engine-internals/network-subsystem.md) | Классы сети в общей архитектуре C++ |
| [../engine-internals/replay-system.md](../engine-internals/replay-system.md) | Внутреннее устройство replay-системы |

??? note "Внутреннее устройство движка (C++)"

    Ключевые классы и потоки:

    - `CNetProtocol` — клиентский фасад над `CConnection` (`UDPConnection` или `CLocalConnection`); `Update()`, `Send()`,
      `GetData()`, запись клиентского демо. `CNetProtocol` живёт в клиентском процессе ([NetProtocol.h:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L28)).
    - `CGameServer` — серверный relay: `UpdateLoop()` в отдельном потоке `netcode`, `ServerReadNet()`, `ProcessPacket()`,
      `CheckSync()`, `CreateNewFrame()`, `BindConnection()`, `Broadcast()`. В `CGameServer` нет симуляции юнитов
      ([GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798)).
    - `CGame::ClientReadNet()` — разбор входящих сообщений и запуск `SimFrame()` в клиенте
      ([NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259)).
    - `CBaseNetProtocol` — фабрика пакетов `NETMSG_*`; `ProtocolDef` — таблица длин сообщений
      ([BaseNetProtocol.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.h#L31),
      [ProtocolDef.cpp:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/ProtocolDef.cpp#L13)).
    - `CSyncChecker` и `NETMSG_SYNCRESPONSE` — проверка совпадения симуляции; см. [architecture.md](architecture.md) и
      [desync.md](../networking/desync.md).

??? info "Источники и проверка достоверности"

    Все утверждения сверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`).
    Статусы: `VERIFIED_SOURCE` — проверено по исходникам, `DOCUMENTED` — по документации/комментариям в репозитории,
    `PARTIAL` — подтверждено частично, `EXPERIMENTAL` — экспериментальный/непроверенный путь.

    | Утверждение | Источник | Статус |
    |---|---|---|
    | По сети передаются только вводы игроков и сервисные события, а не позиции/здоровье юнитов | [netcode-overview.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown) | `DOCUMENTED` |
    | `NETMSG_COMMAND`, `NETMSG_SELECT`, `NETMSG_AICOMMAND*` и т.п. пересылаются сервером клиентам после проверки отправителя | [GameServer.cpp:1239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1239), [GameServer.cpp:1260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1260) | `VERIFIED_SOURCE` |
    | Сервер генерирует кадровый такт (`NETMSG_NEWFRAME`/`NETMSG_KEYFRAME`) и рассылает его клиентам | [GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662) | `VERIFIED_SOURCE` |
    | Клиент симулирует игру локально, получая `SimFrame()` по каждому `NETMSG_NEWFRAME`/`NETMSG_KEYFRAME` | [NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607), [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741) | `VERIFIED_SOURCE` |
    | Встроенный в игру хост (singleplayer или `IsHost=1`) также подключается к своему `CGameServer` как локальный клиент через `CLocalConnection` | [PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71), [PreGame.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L277) | `VERIFIED_SOURCE` |
    | `spring-dedicated` создаёт только `CGameServer` и не содержит игровой симуляции; его задача — принимать, проверять и ретранслировать пакеты | [main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111), [GameServer.h:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L55) | `VERIFIED_SOURCE` |

## Связанные материалы

- [Урок 09. Проверка мультиплеера и синхронизации](../tutorials/09-multiplayer-test.md)
- [Проект 24. Multiplayer Determinism Test](../projects/24-multiplayer-match.md)
- [Сеть и синхронизация](../networking/index.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Многопоточность](../multithreading/index.md)

## Следующий шаг

Перейдите к разделу о сетевом транспорте и диагностике desync: [Сеть и синхронизация](../networking/index.md).

<div class="lesson-nav" markdown>

[← Звук](../audio/index.md){ .md-button }

[Далее: Сеть и синхронизация →](../networking/index.md){ .md-button .md-button--primary .lesson-next }

</div>
