# Multiplayer: обзор архитектуры

> Примечание: все ссылки на исходники указывают на pinned-коммит
> `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`).
> Статусы: `VERIFIED_SOURCE` — проверено по исходникам, `DOCUMENTED` — по документации/комментариям в репозитории,
> `PARTIAL` — подтверждено частично, `EXPERIMENTAL` — экспериментальный/непроверенный путь.

## Что это за модель сети

Recoil Engine (форк Spring RTS) использует **детерминированную lockstep-симуляцию с relay-сервером для обмена вводами**, а не
репликацию состояния (state replication) и не классическую схему «сервер считает, клиенты рисуют».

| Утверждение | Источник | Статус |
|---|---|---|
| По сети передаются только вводы игроков и сервисные события, а не позиции/здоровье юнитов | [netcode-overview.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown) | `DOCUMENTED` |
| `NETMSG_COMMAND`, `NETMSG_SELECT`, `NETMSG_AICOMMAND*` и т.п. пересылаются сервером клиентам после проверки отправителя | [GameServer.cpp:1239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1239), [GameServer.cpp:1260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1260) | `VERIFIED_SOURCE` |
| Сервер генерирует кадровый такт (`NETMSG_NEWFRAME`/`NETMSG_KEYFRAME`) и рассылает его клиентам | [GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662) | `VERIFIED_SOURCE` |
| Клиент симулирует игру локально, получая `SimFrame()` по каждому `NETMSG_NEWFRAME`/`NETMSG_KEYFRAME` | [NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607), [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741) | `VERIFIED_SOURCE` |
| Встроенный в игру хост (singleplayer или `IsHost=1`) также подключается к своему `CGameServer` как локальный клиент через `CLocalConnection` | [PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71), [PreGame.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L277) | `VERIFIED_SOURCE` |
| `spring-dedicated` создаёт только `CGameServer` и не содержит игровой симуляции; его задача — принимать, проверять и ретранслировать пакеты | [main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111), [GameServer.h:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L55) | `VERIFIED_SOURCE` |

Итог: сервер является **авторитетным координатором** (состав игроков, пароли/версии, кадровый такт, скорость,
синхропроверки, ретрансляция), но **не является авторитетным симулятором**: состояние игры вычисляется независимо
каждым клиентом из одинаковой последовательности входов. Поэтому это не «наивный client-server» с серверным состоянием
и не строгий lockstep с ожиданием подтверждений на каждый кадр — кадры распространяются сервером как поток
`NETMSG_NEWFRAME` с очередью/буфером, а расхождения ловятся `SYNCCHECK` (см. [architecture.md](architecture.md),
[../networking/desync.md](../networking/desync.md)).

## Роли участников

| Роль | Что запущено | Симуляция | Приём ввода | Источник |
|---|---|---|---|---|
| Хост-игрок (`IsHost=1` или `--server`) | `spring`/`spring-headless`: `CGame` + локальный клиент `CLocalConnection` + `CGameServer` в отдельном потоке | да | да | [PreGame.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L71), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798) |
| Dedicated server (`spring-dedicated`) | только `CGameServer`; локального клиента нет | нет | нет (только команды/чат autohost) | [main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111) |
| Клиент-игрок | `spring`/`spring-headless`, `IsHost=0`, connection к серверу | да | да | [NetProtocol.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L52) |
| Spectator | клиент с `Spectator=1` или присоединившийся как зритель; симулирует ту же партию | да | обычно только чат/рисование (настройки `AllowSpectatorJoin`, `/specfullview`) | [GameServer.h:282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L282), [UnsyncedGameCommands.cpp:1114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1114) |
| Autohost (внешний бот) | внешний процесс лобби/бота, связывается с движком по UDP через `AutohostInterface` (`AutohostIP`, `AutohostPort`) | — | — | [AutohostInterface.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/AutohostInterface.h#L15), [GameServer.cpp:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L397) |
| Просмотр реплея | `CPreGame` запускает `CGameServer` с `CDemoReader` как источником кадров и пакетов | да (у локального клиента) | нет (ввод в демо-режиме блокируется/игнорируется) | [PreGame.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L485) |

## Компоненты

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

Ключевые классы и потоки:

- `CNetProtocol` — клиентский фасад над `CConnection` (`UDPConnection` или `CLocalConnection`); `Update()`, `Send()`,
  `GetData()`, запись клиентского демо. `CNetProtocol` живёт в клиентском процессе ([NetProtocol.h:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L28)).
- `CGameServer` — серверный relay: `UpdateLoop()` в отдельном потоке `netcode`, `ServerReadNet()`, `ProcessPacket()`,
  `CheckSync()`, `CreateNewFrame()`, `BindConnection()`, `Broadcast()`. В `CGameServer` нет симуляции юнитов.
  ([GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798))
- `CGame::ClientReadNet()` — разбор входящих сообщений и запуск `SimFrame()` в клиенте.
  ([NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259))
- `CBaseNetProtocol` — фабрика пакетов `NETMSG_*`; `ProtocolDef` — таблица длин сообщений.
  ([BaseNetProtocol.h:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.h#L31),
  [ProtocolDef.cpp:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/ProtocolDef.cpp#L13))
- `CSyncChecker` и `NETMSG_SYNCRESPONSE` — проверка совпадения симуляции; см. [architecture.md](architecture.md) и
  [desync.md](../networking/desync.md).

## Что НЕ входит в движок

| Компонент | Где находится | Статус |
|---|---|---|
| Lobby-сервер, matchmaking, аккаунты, master server | В репозитории движка отсутствует; статья прямо описывает lobbyserver как внешний компонент, передающий метаданные от хоста игрокам | `DOCUMENTED` ([technicalities-of-starting-a-match.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/technicalities-of-starting-a-match.markdown)) |
| Lobby-клиент | Может быть внешним (например SpringLobby) или встроенным LuaMenu (`LuaMenu/main.lua`), запускаемым движком | `VERIFIED_SOURCE` ([LuaMenu.cpp:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L55)) |
| Загрузка контента (карты/игры) | `pr-downloader` (отдельная цель/инструмент), движок сам использует архивы из VFS | `VERIFIED_SOURCE` ([rts/builds/legacy/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt)) |
| Метаданные карт/модов для лобби | `unitsync` (отдельная библиотека/цель) | `VERIFIED_SOURCE` ([tools/unitsync/unitsync_api.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync_api.h)) |

Движок запускает матч по **start script** (TDF-подобный текст) либо по `spring://user:pass@host:port`, а для
клиента без полного скрипта — по данным, присланным сервером. Формат start script и распределение
ответственности между движком, лобби-клиентом, autohost и lobbyserver описаны в
[doc/site/content/articles/start-script-format.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md)
и [technicalities-of-starting-a-match.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/technicalities-of-starting-a-match.markdown)
(`DOCUMENTED`).

## Разделы документации

| Страница | Содержание |
|---|---|
| [architecture.md](architecture.md) | Топология, handshake, PREGAME/INGAME, кадровый такт, sync checks, команды, diff состояния |
| [protocol.md](protocol.md) | Формат UDP-пакетов/chunks, `NETMSG_*`, версия, лимиты, сериализация |
| [../networking/index.md](../networking/index.md) | `UDPConnection`: надёжность, таймауты, loss, NAT/порты, bandwidth |
| [../networking/desync.md](../networking/desync.md) | Детерминизм, `CSyncChecker`, `synctest`, диагностика desync |
| [dedicated-server.md](dedicated-server.md) | `spring-dedicated`, `spring-headless`, `--server`, start scripts |
| [joining-reconnecting.md](joining-reconnecting.md) | Join flow, команды/команды, ready, reconnect, spectator |
| [replays.md](replays.md) | `.sdfz`, `CDemoRecorder/Reader`, DemoTool, ограничения |
| [security.md](security.md) | Модель доверия, античит, скрытая информация, риски |
| [guide-infrastructure.md](guide-infrastructure.md) | Практическое построение инфраструктуры и тестирование |
| [../engine-internals/network-subsystem.md](../engine-internals/network-subsystem.md) | Классы сети в общей архитектуре C++ |
| [../engine-internals/replay-system.md](../engine-internals/replay-system.md) | Внутреннее устройство replay-системы |
