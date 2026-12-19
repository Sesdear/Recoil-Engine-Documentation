# Реплеи (демо-файлы) и сохранения

Страница описывает, как Recoil Engine `2026.11.11` записывает и воспроизводит демо-файлы (`.sdfz`): что хранится в файле, как включается запись на клиенте и сервере, чем реплей отличается от сохранения и какие у формата ограничения. Она нужна, если вы пишете инструмент разбора демо, настраиваете запись матчей или разбираетесь с `DemoFromDemo`/`DemoTool`. Источники — pinned-коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Что такое реплей в Recoil

Реплей — это **записанный поток сетевых пакетов** (результат работы сервера/клиента) плюс start script.
При воспроизведении движок поднимает локальный `CGameServer` с `CDemoReader` в роли «источника времени» и
клиент проигрывает те же сообщения, что и в живой игре (`DOCUMENTED`: [netcode-overview.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown);
`VERIFIED_SOURCE`: [PreGame.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L485), [GameServer.cpp:480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L480)).

Следствия:
- запись содержит start script и последовательность `RawPacket` с `modGameTime`-метками, а не снапшоты состояния;
- воспроизведение симулирует игру с кадра 0, поэтому нельзя прыгнуть в произвольный кадр без пересимуляции;
- реплей привязан к версии движка/моду/карте (проверка заголовка и контента);
- любой desync в реплее проявляется как предупреждения при сверке checksum (`NETMSG_SYNCRESPONSE`).

## 2. Формат файла

`.sdfz` — gzip-сжатый бинарный файл (`CDemoRecorder::CDemoRecorder` открывает `gzopen(path, "wb9")`).
Источник: [Demo.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/Demo.h),
[demofile.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h),
[DemoRecorder.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L37).

### 2.1 `DemoFileHeader` (`#pragma pack(1)`)

| Поле | Тип | Описание |
|---|---|---|
| `magic[16]` | `char` | `"spring demofile"` (`DEMOFILE_MAGIC`) |
| `version` | `int` | `DEMOFILE_VERSION = 5` |
| `headerSize` | `int` | `sizeof(DemoFileHeader)` (минорная версия) |
| `versionString[256]` | `char` | `SpringVersion::GetSync()` на момент записи |
| `gameID[16]` | `uint8_t` | Идентификатор игры (`NETMSG_GAMEID`), одинаков у всех участников |
| `unixTime` | `uint64_t` | Время старта |
| `scriptSize` | `int` | Размер start script |
| `demoStreamSize` | `int` | Размер потока пакетов; `0` означает, что запись оборвана (crash) и читать до EOF/файла |
| `gameTime`, `wallclockTime` | `int` | Длительности в секундах |
| `numPlayers`, `playerStatSize`, `playerStatElemSize` | `int` | Статистика игроков |
| `numTeams`, `teamStatSize`, `teamStatElemSize`, `teamStatPeriod` | `int` | Статистика команд (`statsPeriod=15` с) |
| `winningAllyTeamsSize` | `int` | Размер списка победителей |

Поля `swab()`-ятся при записи/чтении (перевод в little-endian; `unixTime` в `swab()` не свапается — в коде
оставлен комментарий о проблеме с endian). Заголовок спроектирован расширяемым (версия + `headerSize`), но формат помечен как
нестабильный между версиями ([demofile.h:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h#L8), [demofile.h:75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h#L75) — `VERIFIED_SOURCE`).

### 2.2 Раскладка

```text
[DemoFileHeader]
[Start script: scriptSize байт]
[DemoStreamChunkHeader]* :
    float modGameTime;
    uint32 length;
    uint8  data[length];   // последовательность RawPacket (NETMSG_*), как в сети
[Winning ally teams: uint8 * winningAllyTeamsSize]
[PlayerStatistics * numPlayers]
[uint32 numStatsPerTeam[numTeams]]
[TeamStatistics ... по командам]
```

- `DemoStreamChunkHeader` пишется `CDemoRecorder::SaveToDemo()` перед каждым пакетом; `modGameTime` берётся из
  `CNetProtocol::GetPacketTime(frameNum)`/`CGameServer::GetDemoTime()` и используется при воспроизведении для
  темпа ([DemoRecorder.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L129), [NetProtocol.cpp:119](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L119) — `VERIFIED_SOURCE`).
- Статистика пишется в деструкторе `CDemoRecorder` (`WriteWinnerList`, `WritePlayerStats`, `WriteTeamStats`,
  `WriteFileHeader(true)`, `WriteDemoFile`), затем файл дописывается асинхронно (`ThreadPool::AddExtJob` на
  не-Windows, `std::async` на Windows) ([DemoRecorder.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L44), [DemoRecorder.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L83) — `VERIFIED_SOURCE`).
- Если движок упал, `demoStreamSize` в заголовке остаётся `0` (заголовок не обновлялся); `CDemoReader` в этом
  случае читает до EOF/конца файла, но ограничивает размер файлом, чтобы не читать бесконечно растущую запись
  ([DemoReader.cpp:97](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L97), [demofile.h:21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h#L21) — `VERIFIED_SOURCE`).

## 3. Запись

### 3.1 Клиентская запись

- При получении `NETMSG_GAMEDATA` в `CPreGame::GameDataReceived()` (если `wantDemo` и `clientNet != nullptr`)
  создаётся `CDemoRecorder(mapName, modName, serverDemo=false)`, пишется setupText и сам `GAMEDATA`-пакет;
  рекордер устанавливается в `CNetProtocol` через `SetDemoRecorder(std::move(recorder))`
  ([PreGame.cpp:660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L660) — `VERIFIED_SOURCE`).
- `CNetProtocol::GetData(frameNum)` записывает в демо каждый полученный пакет (кроме `NETMSG_GAMEDATA`), используя
  `GetPacketTime(frameNum)` ([NetProtocol.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L129) — `VERIFIED_SOURCE`).
- В хосте `recordDemo` из start script (`GAME\RecordDemo`, default `1`) `CPreGame::GameDataReceived` при
  `clientSetup->isHost && !gameSetup->recordDemo` отключает `wantDemo`; для не-хоста проверка не применяется
  ([GameSetup.cpp:633](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L633), [PreGame.cpp:660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L660) — `VERIFIED_SOURCE`).
- При `CGame::GameEnd()` в демо дописываются `PlayerStatistics`, `TeamStatistics`, победители, время игры и
  wallclock; `ResetDemoRecorder()` в `SpringApp::Kill`/`Reload` завершает запись
  ([Game.cpp:1890](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1890), [SpringApp.cpp:1010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L1010) — `VERIFIED_SOURCE`).

### 3.2 Серверная запись

- Конфиг `ServerRecordDemos` (default `false`, `dedicatedValue(true)`) включает `CDemoRecorder(..., serverDemo=true)`
  в `CGameServer::Initialize()`, если `GameData` упакован; setupText и первый пакет пишутся сразу
  ([GameServer.cpp:75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L75), [GameServer.cpp:268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L268) — `VERIFIED_SOURCE`).
- Каждый `CGameServer::Broadcast(packet)` пишет пакет в `demoRecorder->SaveToDemo(..., GetDemoTime())`
  ([GameServer.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L579) — `VERIFIED_SOURCE`).
- `WriteDemoData()` в деструкторе заполняет статистику/победителей (`players`, команды; статистика AI в этом коде
  закомментирована как идея на будущее) ([GameServer.cpp:336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L336) — `VERIFIED_SOURCE`).

### 3.3 Имя и расширение

- `CDemoRecorder::SetName`: `demos/` для клиента, `demos-server/` для сервера; имя
  `<UTC JJJJMMDD_HHmmSS>_<mapName>_<syncVersion>.<ext>`, при коллизии добавляется `_0.._98`; расширение берётся
  из первого элемента `DemoFileExtension` ([DemoRecorder.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L141) — `VERIFIED_SOURCE`).
- `DemoFileExtension` (string, default `"sdfz"`): список расширений через запятую; первое используется при записи,
  все — при загрузке (например `barreplay,sdfz`); значения с `/`, `\`, `.` отбрасываются, пустой список → `sdfz`.
  ([DemoFileExtension.cpp:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp#L19) — `VERIFIED_SOURCE`).
- `Spring.GetReplayRecordingFilePath()` возвращает предполагаемый путь записи (файл появится только при выходе
  из игры; при просмотре реплея с `DemoFromDemo` может записываться мета-реплей)
  ([LuaUnsyncedRead.cpp:568](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L568) — `VERIFIED_SOURCE`).

## 4. Воспроизведение

```mermaid
sequenceDiagram
  participant CLI as spring/spring-headless
  participant PG as CPreGame
  participant DR as CDemoReader
  participant GS as CGameServer (hostDemo)
  participant CL as CGame (локальный клиент)

  CLI->>PG: LoadDemoFile(name) (DemoFile=... или аргумент .sdfz)
  PG->>DR: ReadDataFromDemo(): читает GameData/startscript
  PG->>PG: StartServerForDemo(): правит скрипт (isfromdemo=1, DemoFile=...)
  PG->>GS: new CGameServer(..., hostDemo=true)
  GS->>DR: CDemoReader(filename, modGameTime + 0.1f)
  loop каждый тик
    GS->>DR: GetData(modGameTime)
    DR-->>GS: RawPacket (кроме GAMEDATA/SETPLAYERNUM/USER_SPEED/INTERNAL_SPEED)
    GS->>CL: Broadcast(packet) → ClientReadNet → SimFrame()
  end
```

- Запуск: аргумент-файл с расширением из `DemoFileExtension` (или содержимое с magic `"spring demofile"` —
  `IsReplay()` в `SpringApp.cpp` проверяет расширение и/или `ContentsLookLikeAReplay`) либо `DemoFile=...` в start
  script ([SpringApp.cpp:697](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L697), [DemoFileExtension.cpp:54](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp#L54) — `VERIFIED_SOURCE`).
- `CPreGame::LoadDemoFile()` выставляет `wantDemo &= DemoFromDemo` и вызывает `ReadDataFromDemo()`;
  `StartServerForDemo()` модифицирует start script: проставляет `isfromdemo=1` всем игрокам, `MapName`, `Gametype`,
  `Demofile=demoName`, удаляет `OnlyLocal/HostIP/HostPort/AutohostPort/SourcePort`, удаляет `maxspeed/minspeed`
  из `MODOPTIONS`, и создаёт `CGameServer` с `demoReader` ([PreGame.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L485), [PreGame.cpp:539](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L539) — `VERIFIED_SOURCE`).
- `CGameServer` в `hostDemo`:
  - `CGameServer::Initialize()` создаёт `CDemoReader(myGameSetup->demoName, modGameTime + 0.1f)` и пишет
    `PlayingDemo`; `AddLocalClient` добавляет локального зрителя; при занятом порте для реплея выбирается
    временный порт ([GameServer.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L205) — `VERIFIED_SOURCE`);
  - `CreateNewFrame()` при `demoReader` вызывает `CheckSync(); SendDemoData(-1); return;` — новые кадры не
    генерируются по таймеру, а читаются из демо ([GameServer.cpp:2662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2662) — `VERIFIED_SOURCE`);
  - `SendDemoData()` читает `CDemoReader::GetData(modGameTime)`, для `NEWFRAME`/`KEYFRAME` инкрементирует
    `serverFrameNum` и рассылает, `CREATE_NEWPLAYER` добавляет участника, `GAMEDATA/SETPLAYERNUM/USER_SPEED/INTERNAL_SPEED`
    не пересылаются, `CCOMMAND` с `"cheat"` обновляет `cheating`, остальные пакеты ретранслируются; при
    `ReachedEnd()` сервер пишет `End of demo reached` ([GameServer.cpp:480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L480) — `VERIFIED_SOURCE`);
  - при `DemoFromDemo` + godmode `ClientReadNet` подменяет checksum'ы `SYNCRESPONSE` из исходного демо на
    локальные, чтобы не было ложных desync-предупреждений при перезаписи ([NetCommands.cpp:259](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L259) — `VERIFIED_SOURCE`).
- Проверка версии: `CheckDemoHeader()` сравнивает `magic`, `version==5`, `headerSize`, размеры элементов
  статистики; в не-debug сборке для `IsRelease()` сравнивает `versionString` с текущей sync-версией. При
  несовпадении бросается `runtime_error`, если `DisableDemoVersionCheck` не включён; с включённым — только warning
  и попытка продолжить ([DemoReader.cpp:12](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L12), [DemoReader.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L28) — `VERIFIED_SOURCE`).
- `Spring.GetReplayFilePath()` возвращает `demoReader->GetName()` при просмотре; `GetReplayLength()` — `gameTime`
  из заголовка; `GetReplayRecordingFilePath()` — имя будущего файла записи (клиентского или серверного)
  ([LuaUnsyncedRead.cpp:515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L515), [LuaUnsyncedRead.cpp:547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L547) — `VERIFIED_SOURCE`).
- `--only-local`/`OnlyLocal` полезны для параллельного просмотра нескольких реплеев без конфликта портов
  (в `StartServerForDemo` `OnlyLocal` удаляется из скрипта; `CGameSetup::onlyLocal` берётся из modinfo/CLI;
  `--only-local` описан как «Use for parallelized watching of multiplayer replays»)
  ([SpringApp.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L164), [PreGame.cpp:501](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L501) — `VERIFIED_SOURCE`/`DOCUMENTED`).

### 4.1 Пропуск/перемотка

`CGameServer::SkipTo()` умеет читать демо до `targetFrameNum` и рассылать пакеты (с `skip start`/`skip end`
серверными `CCOMMAND`), но на клиенте `CGame::StartSkip/EndSkip` **закомментированы `#if 0`** с пометкой о desync
— то есть быстрый skip в 2026.11.11 фактически отключён/экспериментален
([GameServer.cpp:430](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L430), [Game.cpp:2074](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2074) — `VERIFIED_SOURCE`; статус функциональности: `EXPERIMENTAL`). Пауза в реплее не ставит реальную паузу для остальных зрителей: сервер при `demoReader` пишет сообщение `paused/unpaused the demo` и меняет `isPaused` только локально
([GameServer.cpp:1100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1100) — `VERIFIED_SOURCE`).

## 5. DemoTool

`tools/DemoTool/DemoTool.cpp` — отдельная консольная утилита (`add_executable(demotool EXCLUDE_FROM_ALL ...)`,
цель `demotool`, собирается вручную) для разбора демо:

- аргументы: `--demofile`, `--dump` (дамп трафика), `--stats`, `--header`, `--playerstats`, `--teamstats`,
  `--team`, `--teamsstatcsv` ([DemoTool.cpp:29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/DemoTool/DemoTool.cpp#L29));
- читает `CDemoReader`, `LoadStats()`, печатает заголовок/статистику, умеет писать CSV истории команды;
- использует `-DTOOLS`, поэтому `DisableDemoVersionCheck`/`DemoFileExtension` в tools-режиме не требуют config
  ([DemoReader.cpp:10](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L10), [DemoFileExtension.cpp:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp#L15) — `VERIFIED_SOURCE`).
- В проекте также есть `tools/sync-test/compare_results.py` и `tools/sync-test/streflop_float_test.cpp` для
  кросс-архитектурной проверки float, но это не про демо.

## 6. Сохранения (`.ssf`, `.slsf`) — не реплеи

- `ILoadSaveHandler::CreateHandler()` выбирает `CCregLoadSaveHandler` для `.ssf` и `CLuaLoadSaveHandler` для
  `.slsf`; неизвестное расширение → `DummyLoadSaveHandler` ([LoadSaveHandler.cpp:13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LoadSaveHandler.cpp#L13) — `VERIFIED_SOURCE`).
- Сохранение создаётся командой `/save` (`CGame::Save` → `ILoadSaveHandler::CreateSave` в `SpringApp::Run`),
  пишется в `Saves/`; при `StartServer` из сохранения сервер стартует с `serverFrameNum`, `PostLoad()` ставит
  `isPaused=true` и рассылает `NETMSG_PAUSE` ([LoadSaveHandler.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LoadSaveHandler.cpp#L28), [GameServer.cpp:303](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L303), [PreGame.cpp:124](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L124) — `VERIFIED_SOURCE`).
- Согласно netcode-overview, сохранение — «несовершенный снапшот»: продолжение с теми же входами может разойтись
  с оригинальным состоянием, поэтому mid-game join и пропуск назад в реплеях через сохранения сейчас не
  реализованы (`DOCUMENTED`).

## 7. Ограничения и совместимость

| Ограничение | Деталь | Статус |
|---|---|---|
| Зависимость от версии | `CheckDemoHeader()` требует совпадения sync-версии в release; `DisableDemoVersionCheck` позволяет обойти проверку, но возможны crash/UB | `VERIFIED_SOURCE` ([DemoReader.cpp:12](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L12)) |
| Нет произвольного seek | Формат — поток пакетов; `StartSkip` на клиенте отключён `#if 0` | `VERIFIED_SOURCE` ([Game.cpp:2074](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L2074)) |
| Не хранится состояние | Для просмотра нужны те же карта/мод/бинарник (или совместимый); расхождения ловятся `SYNCRESPONSE`-сверкой | `VERIFIED_SOURCE` ([NetCommands.cpp:643](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L643)) |
| Запись клиента/сервера | Серверное демо включается `ServerRecordDemos`; клиентское — `RecordDemo` (хостовое) и всегда для не-хоста, если не `DemoFromDemo`/ошибка | `VERIFIED_SOURCE` ([GameServer.cpp:75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L75), [PreGame.cpp:660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L660)) |
| Запись после crash | `demoStreamSize==0`, `CDemoReader` читает до EOF, но заголовок может быть неконсистентным | `VERIFIED_SOURCE` ([DemoReader.cpp:97](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L97)) |
| Демо-сервер и `Other` | В демо-поток попадают не все пакеты: `GAMEDATA`, `SETPLAYERNUM`, `USER_SPEED`, `INTERNAL_SPEED` отфильтровываются `SendDemoData`, а `StartServerForDemo` выставляет `isfromdemo=1` | `VERIFIED_SOURCE` ([GameServer.cpp:480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L480), [PreGame.cpp:485](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L485)) |
| Тип `CDemo` | `CDemo` содержит `DemoFileHeader` и `demoName`; `CDemoRecorder` и `CDemoReader` — наследники | `VERIFIED_SOURCE` ([Demo.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/Demo.h#L15)) |

## 8. Типичные ошибки

| Симптом | Причина | Что проверить |
|---|---|---|
| Демо не открывается после обновления движка | `CheckDemoHeader()` требует совпадения sync-версии в release | Тот же билд движка/мода/карты или `DisableDemoVersionCheck` (осторожно, возможны crash/UB) |
| Нет файла клиентского демо | `RecordDemo=0` у хоста; либо не хватает прав/каталога `demos/` | `RecordDemo` в start script, `--write-dir`, путь из `GetReplayRecordingFilePath()` |
| Нет серверного демо | `ServerRecordDemos=false` (default для обычной сборки) | Включите `ServerRecordDemos=true` или используйте `spring-dedicated` (там `dedicatedValue(true)`) |
| Не получается перемотать реплей | `StartSkip/EndSkip` на клиенте отключены (`#if 0`) | Формат не хранит снапшотов; нужна пересимуляция |
| Просмотр реплея конфликтует по порту | Просмотр поднимает локальный `CGameServer` | Используйте `--only-local` для параллельного просмотра |
| Демо после crash повреждено | `demoStreamSize==0`, заголовок не обновлён | `CDemoReader` читает до EOF; проверьте `--header`/`--stats` в `demotool` |

## Связанные материалы

- [Multiplayer: обзор и проверка матча](index.md)
- [Архитектура multiplayer-матча](architecture.md)
- [Протокол и сообщения](protocol.md)
- [Сеть и синхронизация](../networking/index.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Внутреннее устройство replay-системы](../engine-internals/replay-system.md)

## Следующий шаг

Узнайте, как защищены (и не защищены) сеть и клиент: [Безопасность и античит](security.md).

??? info "Источники и проверка достоверности"

    Утверждения проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`),
    если рядом не указан `DOCUMENTED`. Прикладная запись/воспроизведение демо в рамках подготовки не выполнялись
    (`PARTIAL` для практических сценариев).

    Исходники: `rts/System/LoadSave/demofile.h`, `Demo.{h,cpp}`, `DemoRecorder.{h,cpp}`, `DemoReader.{h,cpp}`,
    `DemoFileExtension.{h,cpp}`, `rts/Game/PreGame.cpp`, `rts/Game/Game.cpp`, `rts/Net/GameServer.cpp`,
    `rts/Net/NetCommands.cpp`, `rts/Net/Protocol/NetProtocol.cpp`, `rts/Lua/LuaUnsyncedRead.cpp`,
    `tools/DemoTool/DemoTool.cpp`, `rts/System/LoadSave/LoadSaveHandler.*`.
