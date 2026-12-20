# Replay-система (внутреннее устройство)

Страница описывает внутреннее устройство записи и воспроизведения демо-реплеев Recoil Engine: классы `CDemoRecorder`/`CDemoReader`, формат `.sdfz`, клиентскую и серверную запись, поток `SendDemoData` и ограничения. Она нужна разработчику движка, который меняет формат демо, сетевой протокол или функцию воспроизведения.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Пользовательское руководство — [../multiplayer/replays.md](../multiplayer/replays.md).

## 1. Компоненты

| Компонент | Файл | Роль |
|---|---|---|
| `CDemo` | `Demo.{h,cpp}` | База: `DemoFileHeader fileHeader`, `demoName`; `GetFileHeader()`, `GetName()` |
| `CDemoRecorder` | `DemoRecorder.{h,cpp}` | Запись демо: `WriteSetupText`, `SaveToDemo`, `SetStream`, `SetName`, `SetFileHeader`, `SetGameID`, `SetTime`, `InitializeStats`, `SetPlayerStats`, `SetTeamStats`, `SetWinningAllyTeams`, фоновая запись файла в деструкторе |
| `CDemoReader` | `DemoReader.{h,cpp}` | Чтение демо: проверка заголовка/расширения, `GetData(curTime)` по `modGameTime`, `ReachedEnd`, `LoadStats`, `GetSetupScript`, `GetPlayerStats/TeamStats/WinningAllyTeams` |
| `DemoFileExtension` | `DemoFileExtension.{h,cpp}` | Список расширений (`DemoFileExtension` config, default `sdfz`), `IsDemoExtension`, `ContentsLookLikeAReplay` |
| `CNetProtocol` | `NetProtocol.cpp` | Встраивает `CDemoRecorder` в клиентский поток: `SetDemoRecorder`/`ResetDemoRecorder`; `GetData(frameNum)` пишет пакеты в демо, кроме `NETMSG_GAMEDATA` |
| `CGameServer` | `GameServer.cpp` | Серверное демо: `demoRecorder` (при `ServerRecordDemos`), `Broadcast` пишет пакеты; при `hostDemo` — `demoReader` и `SendDemoData`, `SkipTo`, `WriteDemoData` |
| `CPreGame` | `PreGame.cpp` | `ReadDataFromDemo`, `StartServerForDemo`, создание клиентского рекордера в `GameDataReceived` |
| `CLoadScreen` | `LoadScreen.cpp` | После загрузки шлёт `PLAYERNAME`/`PATH_CHECKSUM`; при просмотре демо heartbeat сети остаётся до конца загрузки |
| `CDemo`-инструмент | `tools/DemoTool/DemoTool.cpp` | Внешний разбор демо (заголовок, статистика, дамп трафика) |

## 2. Формат и поток данных

```mermaid
flowchart LR
  subgraph Rec["Запись"]
    P["CDemoRecorder"] -->|"WriteSetupText + SaveToDemo"| Mem["demoStreams[isServerDemo] (std::string, 8MB reserve)"]
    Mem -->|"~CDemoRecorder / WriteDemoFile"| GZ["gzopen(..., 'wb9') → файл демо"]
  end
  subgraph Play["Воспроизведение"]
    F["CDemoReader(filename, curTime)"] -->|"GetData(curTime)"| Raw["RawPacket"]
    Raw --> GS["CGameServer (hostDemo): SendDemoData"]
    GS -->|"Broadcast(packet)"| CL["CGame::ClientReadNet → SimFrame"]
  end
```

- Демо — gzip-сжатый бинарный файл (`.sdfz`), формат описан в `demofile.h`: `DemoFileHeader` (magic/version 5/
  `headerSize`/`versionString`/`gameID`/`unixTime`/`scriptSize`/`demoStreamSize`/статистика), start script,
  chunks `DemoStreamChunkHeader{float modGameTime; uint32 length}` + `RawPacket` bytes, затем статистика игроков/
  команд и победители ([demofile.h:36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h#L36) — `VERIFIED_SOURCE`).
- `CDemoRecorder` держит два статических строковых буфера `demoStreams[2]` (client/server) под `spring::mutex
  demoMutex`; запись в файл выполняется в `WriteDemoFile()` через `gzwrite`/`gzflush`/`gzclose` в отдельном потоке
  (`ThreadPool::AddExtJob` / `std::async` на Windows), чтобы не блокировать выход ([DemoRecorder.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L34), [DemoRecorder.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L83) — `VERIFIED_SOURCE`).
- Заголовок и хвост статистики пишутся/свапаются в little-endian; при аварийном завершении `demoStreamSize=0`,
  `CDemoReader` читает поток до EOF, ограничивая файлом (`playbackDemoSize`), чтобы не читать растущую запись
  ([DemoReader.cpp:97](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L97) — `VERIFIED_SOURCE`).

## 3. Запись на клиенте и сервере

### Клиент
- В `CPreGame::GameDataReceived()` после разбора `GameData` (и проверки `recordDemo` для хоста) создаётся
  `CDemoRecorder(mapName, modName, false)`, пишутся `setupText` и первый `GAMEDATA`-пакет, рекордер перемещается
  в `clientNet->SetDemoRecorder(std::move(recorder))` ([PreGame.cpp:660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L660) — `VERIFIED_SOURCE`).
- `CNetProtocol::GetData(frameNum)`:
  ```cpp
  if (ret == nullptr) return ret;
  if (ret->data[0] == NETMSG_GAMEDATA) return ret;
  if (demoRecordPtr->IsValid())
      demoRecordPtr->SaveToDemo(ret->data, ret->length, GetPacketTime(frameNum));
  ```
  `GetPacketTime` — `gu->startTime + frameNum * INV_GAME_SPEED` до первого кадра — `gu->gameTime` ([NetProtocol.cpp:119](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L119) — `VERIFIED_SOURCE`).
- `GameEnd` дописывает статистику и победителей в клиентский рекордер; `SpringApp::Kill`/`Reload` вызывает
  `ResetDemoRecorder()` до разрушения `CGame`, чтобы демо записалось даже при последующем падении в `Kill*`
  ([SpringApp.cpp:1010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L1010) — `VERIFIED_SOURCE`).

### Сервер
- При `ServerRecordDemos=true` `CGameServer::Initialize()` создаёт `CDemoRecorder(..., true)`, пишет setup и
  `GameData`-пакет сразу; `Broadcast()` пишет каждый пакет с `GetDemoTime()`; `~CGameServer`/`WriteDemoData()`
  заполняет статистику и победителей ([GameServer.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L268), [GameServer.cpp:336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L336) — `VERIFIED_SOURCE`).
- Имена файлов: `demos/` (клиент) и `demos-server/` (сервер), `<UTC>_<map>_<syncVersion>.<ext>` с суффиксом
  `_N` при коллизии; расширение — первый элемент `DemoFileExtension` ([DemoRecorder.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L141) — `VERIFIED_SOURCE`).

## 4. Воспроизведение

```mermaid
sequenceDiagram
  participant SA as SpringApp
  participant PG as CPreGame
  participant DR as CDemoReader
  participant GS as CGameServer
  participant CL as CGame/ локальный клиент

  SA->>PG: LoadDemoFile(demoName)
  PG->>DR: ReadDataFromDemo: CDemoReader(name, 0), GetData(0) → GameData
  PG->>PG: StartServerForDemo: модифицирует script (isfromdemo=1, Demofile=...)
  PG->>GS: new CGameServer(clientSetup, gameData, demoGameSetup)
  GS->>DR: Initialize: CDemoReader(demoName, modGameTime+0.1)
  loop SendDemoData
    DR-->>GS: RawPacket (по modGameTime)
    GS->>CL: Broadcast(packet) (NEWFRAME/KEYFRAME → SimFrame)
  end
  DR->>GS: ReachedEnd() → "End of demo reached"
```

- `ReadDataFromDemo` сканирует демо `CDemoReader scanner(demoName, 0.0f)`, получает первый пакет (`GameData`),
  сверяет `GetSetupText()` и вызывает `StartServerForDemo`; `StartServerForDemo` правит start script (добавляет
  `Demofile`, `isfromdemo=1` для всех игроков, удаляет сетевые ключи и `maxspeed`/`minspeed` из `MODOPTIONS`)
  ([PreGame.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L485), [PreGame.cpp:539](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L539) — `VERIFIED_SOURCE`).
- `CGameServer::Update()` при `gameHasStarted && demoReader` вызывает `CreateNewFrame(true, false)`, который при
  `demoReader` делегирует в `SendDemoData(-1)` (а `SkipTo` — в `SendDemoData(targetFrameNum)` с `skip start/end`).
- `SendDemoData`:
  - `NEWFRAME`/`KEYFRAME`: инкремент `serverFrameNum`, `CheckSync`, `Broadcast`;
  - `CREATE_NEWPLAYER`: `AddAdditionalUser(..., fromDemo=true, ...)`, `Broadcast`;
  - `GAMEDATA`, `SETPLAYERNUM`, `USER_SPEED`, `INTERNAL_SPEED`: **не пересылаются**;
  - `CCOMMAND`: отслеживает `cheat` для серверного флага `cheating`, затем `Broadcast`;
  - остальные — `Broadcast`;
  - по концу `demoReader->ReachedEnd()` — `demoReader.reset(); Message("End of demo reached")`.
  ([GameServer.cpp:480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L480) — `VERIFIED_SOURCE`)
- `CDemoReader::GetData(curTime)`: читает текущий chunk, если `curTime >= nextDemoReadTime`; `nextDemoReadTime =
  chunkHeader.modGameTime + demoTimeOffset`; `demoTimeOffset = curTime - chunkHeader.modGameTime - 0.1f`
  (задержка 0.1 с). При паузе `modGameTime` не растёт, поэтому `GetData` не продвигается. Возвращает новый
  `RawPacket` (владелец — вызывающий; `SendDemoData` оборачивает в `shared_ptr`).
  ([DemoReader.cpp:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L55), [DemoReader.cpp:117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L117) — `VERIFIED_SOURCE`).
- Проверка заголовка: `CheckDemoHeader` проверяет magic/version/headerSize/размеры статистики; версия
  (`versionString`) сравнивается с `SpringVersion::GetSync()` только в non-debug сборке release; при ошибке
  бросается `runtime_error`, если `DisableDemoVersionCheck` false, иначе warning. Расширение проверяется
  `IsDemoExtension` (в `TOOLS`-сборке — всегда true).
- `Spring.GetReplayFilePath()`/`GetReplayLength()` читают `gameServer->GetDemoReader()`; `GetReplayRecordingFilePath`
  — `clientNet->GetDemoRecorder()` или `gameServer->GetDemoRecorder()` ([LuaUnsyncedRead.cpp:515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L515) — `VERIFIED_SOURCE`).

## 5. Ограничения и отличия от сохранений

- Демо не хранит состояние мира и не поддерживает seek; `StartSkip`/`EndSkip` в `CGame` отключены `#if 0`
  (в комментарии указано, что skip вызывает desync), серверный `SkipTo` есть, но клиентский путь не завершён
  (`EXPERIMENTAL`) ([Game.cpp:2074](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2074) — `VERIFIED_SOURCE`).
- Демо-версия должна совпадать с движком (release) или включать `DisableDemoVersionCheck` (возможны crash/UB).
- `CDemoRecorder` пишет поток только при вызове `GetData`/`Broadcast`; пакеты, отправленные в обход `Broadcast`
  (например, `SendGameData`/`SendSetPlayerNum`/`SendCurrentFrameProgress` в `BindConnection`), могут отсутствовать
  в демо — `SendDemoData` это учитывает для части сообщений; при анализе учитывайте фильтрацию.
- В `DemoFromDemo` (config, default false) при просмотре демо с godmode разрешена запись мета-реплея; checksum'ы
  `SYNCRESPONSE` подменяются локальными в `ClientReadNet` ([NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259) — `VERIFIED_SOURCE`).
- Сохранения (`ssf`/`slsf`) — отдельная система (`LoadSaveHandler.*`, `CregLoadSaveHandler.*`,
  `LuaLoadSaveHandler.*`), не являющаяся «демо» и не используемая для mid-game join; см.
  [../multiplayer/replays.md](../multiplayer/replays.md) и [application-lifecycle.md](application-lifecycle.md).

## 6. DemoTool

`tools/DemoTool/DemoTool.cpp` — цель `demotool` (`EXCLUDE_FROM_ALL`), собирается с `-DTOOLS` и линкует
`DemoReader`/`Demo`/`DemoFileExtension`/сетевые `RawPacket`/gflags/fmt/zlib. Умеет `--dump`, `--stats`, `--header`,
`--playerstats`, `--teamstats`, `--team`, `--teamsstatcsv`; не является частью бинарника движка.

## 7. Типичные ошибки

| Симптом | Причина | Как проверить/исправить |
|---|---|---|
| Демо не воспроизводится/ошибка версии | `versionString` не совпадает с `SpringVersion::GetSync()` (release) | Проверьте `DisableDemoVersionCheck` (возможны crash/UB), версию движка и контента; см. [backward-compatibility.md](../engine-development/backward-compatibility.md) |
| «End of demo reached» раньше времени/не доходит до конца | Поток пакетов обрывается, `demoStreamSize=0` (аварийное завершение) или фильтрация сообщений | Проверьте лог/файл `CDemoReader`, наличие статистики; при анализе учитывайте `GetData`/`Broadcast`-фильтрацию |
| `SendDemoData` не отправляет нужное сообщение | Сообщения `GAMEDATA`/`SETPLAYERNUM`/`USER_SPEED`/`INTERNAL_SPEED` намеренно не пересылаются | Сверьте `SendDemoData`/`BindConnection`; не ожидайте их в потоке демо |
| Desync/странное поведение при просмотре | Несовпадение версии/архивов или `DemoFromDemo` с godmode | Сверьте checksum'ы (`SYNCRESPONSE`), `DemoFromDemo`/`DisableDemoVersionCheck`; смотрите [../networking/desync.md](../networking/desync.md) |
| Падение при reload/выходе | `CGame`/`clientNet` уничтожены до записи демо | `ResetDemoRecorder()` вызывается в `SpringApp::Kill`/`Reload` до разрушения `CGame` |
| `demotool` не находится | Цель `demotool` исключена из all (`EXCLUDE_FROM_ALL`) | Соберите `cmake --build build --target demotool` |

## 8. Связанные материалы

- [../multiplayer/replays.md](../multiplayer/replays.md) — пользовательская работа с реплеями.
- [../multiplayer/protocol.md](../multiplayer/protocol.md), [network-subsystem.md](network-subsystem.md) — сеть и поток пакетов.
- [application-lifecycle.md](application-lifecycle.md) — загрузка демо/сохранений в `CPreGame`.
- [game-loop.md](game-loop.md) — кадры и `ClientReadNet`.
- [../engine-development/backward-compatibility.md](../engine-development/backward-compatibility.md) — версии сети/демо.
- [../configuration/engine-config.md](../configuration/engine-config.md) — `DemoFileExtension`, `ServerRecordDemos`, `DisableDemoVersionCheck`, `DemoFromDemo`.

## Следующий шаг

[Изучить взаимодействие подсистем →](subsystem-interactions.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/System/LoadSave/Demo.h`, `demofile.h`, `DemoRecorder.{h,cpp}`, `DemoReader.{h,cpp}`, `DemoFileExtension.{h,cpp}`, `rts/Net/Protocol/NetProtocol.cpp`, `rts/Net/GameServer.cpp`, `rts/Game/PreGame.cpp`, `rts/Game/Game.cpp`, `rts/Game/LoadScreen.cpp`, `rts/Lua/LuaUnsyncedRead.cpp`, `tools/DemoTool/DemoTool.cpp`.

    Ключевые ссылки: [demofile.h:36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h#L36), [DemoRecorder.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L34), [DemoRecorder.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L83), [DemoRecorder.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L141), [DemoReader.cpp:55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L55), [DemoReader.cpp:97](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L97), [DemoReader.cpp:117](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L117), [NetProtocol.cpp:119](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L119), [PreGame.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L485), [PreGame.cpp:539](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L539), [PreGame.cpp:660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L660), [GameServer.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L268), [GameServer.cpp:336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L336), [GameServer.cpp:480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L480), [SpringApp.cpp:1010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L1010), [Game.cpp:2074](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2074), [LuaUnsyncedRead.cpp:515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L515), [NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259).

    Статус: формат/классы/поток данных — `VERIFIED_SOURCE` по pinned commit; `StartSkip`/`EndSkip` отключены (`#if 0`), серверный `SkipTo` не даёт полноценного seek (`EXPERIMENTAL`); сборка/запуск не выполнялись.
