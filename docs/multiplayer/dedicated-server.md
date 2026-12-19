# Dedicated server, headless и хостинг

Эта страница объясняет, чем отличаются три исполняемых варианта Recoil Engine `2026.11.11` — `spring`, `spring-headless` и `spring-dedicated`, и как поднять хост или выделенный сервер. Вы получите готовые шаблоны start script, описание конфигурации сервера, autohost-интерфейса и типичных проблем хостинга. Факты сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Три исполняемых варианта

| Бинарь (CMake target) | Исходники/сборка | Что делает | Ограничения | Статус |
|---|---|---|---|---|
| `spring` (`engine-legacy`) | `rts/builds/legacy`, `rts/System/SpringApp` + `CGame` | Полноценный клиент; при `IsHost=1`/`--server` дополнительно поднимает `CGameServer` в том же процессе | Требует GPU/окна (SDL/OpenGL) | `VERIFIED_SOURCE` ([legacy/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt)) |
| `spring-headless` (`engine-headless`) | `rts/builds/headless`, `-DHEADLESS -DNO_SOUND`, `headlessStubs` | Клиентский движок без окна/звука/OpenGL; может симулировать, принимать/передавать пакеты, записывать/смотреть демо, хостить с `IsHost=1`; используется в `synctest` | Нет интерактивного меню; нужен start script / demo / save в аргументах; `LoadScreen` всегда однопоточный (`mtLoading=false`) | `VERIFIED_SOURCE` ([headless/CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt), [LoadScreen.cpp:99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L99)) |
| `spring-dedicated` (`engine-dedicated`) | `rts/builds/dedicated/main.cpp`, `-DDEDICATED -DNOT_USING_CREG -DHEADLESS -DNO_SOUND`, без `-DTHREADPOOL` | Только `CGameServer`: relay/учёт игроков/тайминги/sync checks; **не симулирует игру** и не создаёт локального клиента | Нужен `IsHost=1` в start script; нет локального клиента => `CheckSync` использует «демократию»; нет встроенного лобби | `VERIFIED_SOURCE` ([dedicated/main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111), [dedicated/CMakeLists.txt:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt#L1)) |

> Внимание: `spring-dedicated` не запускает `CGame::Load`/`SimFrame` и не рассылает состояние мира; клиенты
> симулируют игру сами. Это важно отличать от «выделенного игрового сервера» в классических RTS.

## 2. Как работает `spring-dedicated`

Порядок из `rts/builds/dedicated/main.cpp`:

1. `nowide::args`, `Threading::SetMainThread()`, `spring_clock::PushTickRate()`, инициализация `spring_time`.
2. `gflags::ParseCommandLineFlags`; `ParseCmdLine` обрабатывает `--sync-version`, `--list-config-vars`,
   `--config`, `--isolation`, `--isolation-dir`, `--nocolor`; `--sleeptime` (default `1` с) — период опроса
   `server.HasFinished()`.
3. `globalConfig.Init()`, `FileSystemInitializer::Initialize*()`, `CrashHandler::Install()`.
4. Чтение `scriptName = argv[1]` через `CFileHandler`, `ClientSetup::LoadFromStartScript(scriptText)`,
   `CGameSetup::Init(scriptText)`. В `DEDICATED` отсутствие `IsHost=1` приводит к фатальному `handleerror`
   ([ClientSetup.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L59)).
5. Если в скрипте нет `MapHash`/`ModHash`, движок загружает архивы через VFS/`ArchiveScanner`, считает SHA-512
   контрольные суммы и `LoadStartPositions()`; при наличии hex-хэшей в скрипте использует их (DS-совместимый путь).
6. Создаёт `CGameServer server(...)`, ждёт появления `GameID` (`while (!server.HasGameID())`), затем крутится в
   `while (!server.HasFinished()) sleep(sleeptime)`. Всю сетевую работу делает поток `CGameServer::UpdateLoop`
   ([dedicated/main.cpp:220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L220), [GameServer.cpp:2798](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2798)).

Опции `spring-dedicated` (gflags):

| Флаг | Назначение | Источник |
|---|---|---|
| `--sync-version` | Напечатать sync-версию | [dedicated/main.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L46) |
| `--list-config-vars` | Вывести метаданные config vars и выйти | [dedicated/main.cpp:48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L48) |
| `--config <file>` | Эксклюзивный файл конфигурации | [dedicated/main.cpp:47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L47) |
| `--isolation`, `--isolation-dir` | Изолировать сканирование data-dir | [dedicated/main.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L49) |
| `--nocolor` | Отключить цвет | [dedicated/main.cpp:51](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L51) |
| `--sleeptime <sec>` | Период проверки завершения сервера (default 1) | [dedicated/main.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L52) |

## 3. `spring-headless` и `spring`

`spring-headless` — это тот же клиентский движок с `HEADLESS`/`NO_SOUND`: `headlessStubs` подменяют SDL/OpenGL,
`no-sound` подставляет `NullSound` (`rts/builds/headless/CMakeLists.txt`). README прямо рекомендует запускать
`spring-headless` с абсолютным путём к `script.txt` на серверах без X/GPU
([rts/builds/headless/README.markdown](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/README.markdown) — `DOCUMENTED`).
В `HEADLESS` `SpringApp::LoadSpringMenu()` при попытке интерактивного режима без startscript вызывает
`handleerror("The headless version ...")` ([SpringApp.cpp:681](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L681) — `VERIFIED_SOURCE`).

Хостинг в `spring`/`spring-headless`:
- `--server <ip>` (флаг `DEFINE_string(server, "", "Set listening IP for server")`) включает `clientSetup->isHost=true` и
  задаёт `hostIP`; в `RunScript()` значение `--server` перекрывает `HostIP` из скрипта
  ([SpringApp.cpp:135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L135),
  [SpringApp.cpp:632](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L632) — `VERIFIED_SOURCE`).
- При `IsHost=1` `CPreGame` вызывает `StartServer(script)`, который создаёт `CGameServer` в том же процессе и
  добавляет локального клиента через `AddLocalClient()` (`CLocalConnection`) ([PreGame.cpp:277](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L277) — `VERIFIED_SOURCE`).
- Один и тот же процесс хоста одновременно является игроком (если `MyPlayerName` совпадает с записью в `[PLAYERn]`)
  и сервером; для dedicated-поведения без локального клиента используйте `spring-dedicated`.

CLI `spring` (основные флаги из `SpringApp.cpp`): `--sync-version`, `--gen-fontconfig`, `--fullscreen`,
`--window`, `--hidden`, `--background-window`, `--nocolor`, `--server`, `--textureatlas`, `--list-ai-interfaces`,
`--list-skirmish-ais`, `--list-config-vars`, `--list-def-tags`, `--list-unsynced-commands`, `--list-synced-commands`,
`--list-ceg-classes`, `--test-creg`, `--safemode`, `--config`, `--isolation`, `--isolation-dir`, `--write-dir`,
`--game`, `--map`, `--menu`, `--name`, `--oldmenu`, `--calc-checksum`, `--only-local`
([SpringApp.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128) — `VERIFIED_SOURCE`).

## 4. Start scripts: практические шаблоны

Полный формат и все ключи — в статье [start-script-format.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md)
(`DOCUMENTED`). Ключи `GAME` читаются `ClientSetup::LoadFromStartScript` и `CGameSetup::Init`
([ClientSetup.cpp:41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L41),
[GameSetup.cpp:557](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L557) — `VERIFIED_SOURCE`).

### 4.1 Dedicated server (минимальный)

```ini
[GAME]
{
    MapName=map.smf;
    GameType=MyGame;
    IsHost=1;
    MyPlayerName=Host;
    HostIP=0.0.0.0;
    HostPort=8452;
    GameStartDelay=4;
    StartPosType=3;
    RecordDemo=1;
    OnlyLocal=0;
    FixedRNGSeed=0;

    [PLAYER0]
    {
        Name=alice;
        Password=secret;
        Spectator=0;
        Team=0;
    }
    [PLAYER1]
    {
        Name=bob;
        Password=secret2;
        Spectator=1;
        Team=0;
    }
    [TEAM0]
    {
        TeamLeader=0;
        AllyTeam=0;
        Side=Armada;
        RgbColor=1 0.5 0;
        StartPosX=100;
        StartPosZ=100;
    }
    [ALLYTEAM0]
    {
        NumAllies=0;
    }
}
```

Запуск: `spring-dedicated path/to/script.txt`. Сервер не примет соединение, если клиент не совпадает по
`NETWORK_VERSION` и строке sync-версии первого клиента; пароль сверяется с `Password` соответствующего игрока,
а неизвестные имена допускаются только при `AllowSpectatorJoin` (`1` для обычного `spring`/`spring-headless`,
но `dedicatedValue(false)` у `spring-dedicated`) или `OnlyLocal`
([GameServer.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L73),
[GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959) — `VERIFIED_SOURCE`).

### 4.2 Хост-игрок (`spring --server 0.0.0.0 script.txt`)

Отличается `IsHost=1` и тем, что `MyPlayerName` должен совпадать с одной из записей `[PLAYERn]`; локальный клиент
добавляется автоматически и использует `CLocalConnection`. Порт слушается только если `OnlyLocal=0`. Остальные
игроки подключаются, указав в своём скрипте `IsHost=0`, `HostIP`, `HostPort`, `MyPlayerName`, `MyPasswd`.

### 4.3 Клиент (минимальный)

```ini
[GAME]
{
    IsHost=0;
    HostIP=203.0.113.10;
    HostPort=8452;
    MyPlayerName=alice;
    MyPasswd=secret;
    SourcePort=0;
}
```

Либо URI: `spring "spring://alice:secret@203.0.113.10:8452"` — `ParseSpringUri` разбирает
`user:password@host:port` и создаёт клиентский `CPreGame` без полного скрипта
([UriParser.cpp:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/UriParser.cpp#L17),
[SpringApp.cpp:730](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L730) — `VERIFIED_SOURCE`).

## 5. Конфигурация сервера

| Ключ `springsettings.cfg` | Default | Влияние на сервер | Источник |
|---|---:|---|---|
| `HostPortDefault` | `8452` | Порт по умолчанию, если `HostPort` не указан | [ClientSetup.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L18) |
| `HostIPDefault` | `"localhost"` (`dedicatedValue("")`) | IP по умолчанию для хоста | [ClientSetup.cpp:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L18) |
| `ServerSleepTime` | `5` мс | Сон `UDPListener` в цикле сервера | [GameServer.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L70) |
| `ServerRecordDemos` | `false` (`dedicatedValue(true)`) | Запись серверного демо в `demos-server/` | [GameServer.cpp:75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L75) |
| `AllowSpectatorJoin` | `true` (`dedicatedValue(false)`) | Разрешить неизвестным клиентам входить зрителями (с префиксом `~`) | [GameServer.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L73) |
| `WhiteListAdditionalPlayers` | `true` | Читается в `Initialize()` в поле `whiteListAdditionalPlayers`, но в этом дереве нигде не используется для отказа/разрешения (проверено `rg`) | [GameServer.cpp:74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L74) — `VERIFIED_SOURCE` (факт отсутствия использования) |
| `SpeedControl` | `1` (1=median/avg, 2=max/highest) | Алгоритм `LagProtection` | [GameServer.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L71), [GameServer.cpp:910](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L910) |
| `ServerLogInfoMessages` / `ServerLogDebugMessages` | `false` | Доп. логи сервера | [GameServer.cpp:76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L76) |
| `AutohostIP` / `AutohostPort` | `"127.0.0.1"` / `0` | UDP-интерфейс связи с внешним autohost; если порт > 0, `CGameServer` подключается к нему | [GameServer.cpp:69](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L69), [GameServer.cpp:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L397) |
| `NetworkLossFactor`, `NetworkTimeout`, `ReconnectTimeout`, `InitialNetworkTimeout`, `MaximumTransmissionUnit`, `LinkIncoming*` | см. [../networking/index.md](../networking/index.md) | Транспорт и лимиты | `VERIFIED_SOURCE` ([GlobalConfig.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp)) |

### 5.1 AutohostInterface

Если `AutohostPort > 0`, `AddAutohostInterface()` создаёт UDP-сокет к `AutohostIP:AutohostPort`. Формат — простые
бинарные сообщения, первым байтом тип события (`SERVER_STARTED=0`, `SERVER_QUIT=1`, `SERVER_STARTPLAYING=2`,
`SERVER_GAMEOVER=3`, `SERVER_MESSAGE=4`, `SERVER_WARNING=5`, `PLAYER_JOINED=10`, `PLAYER_LEFT=11`,
`PLAYER_READY=12`, `PLAYER_CHAT=13`, `PLAYER_DEFEATED=14`, `GAME_LUAMSG=20`, `GAME_TEAMSTAT=60`); входящий текст от
autohost читается `GetChatMessage()` и в `Update()` трактуется как чат или (если начинается с `/`) команда
`PushAction(action, true)` ([AutohostInterface.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/AutohostInterface.cpp#L24),
[GameServer.cpp:850](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L850) — `VERIFIED_SOURCE`).
Если подключение к заданному autohost не удалось, сервер завершает работу (`quitServer = true`), чтобы autohost не
потерял контроль над игрой ([GameServer.cpp:397](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L397) — `VERIFIED_SOURCE`).

## 6. Хостинг и масштабирование

- **Один процесс на матч**: `CGameServer` рассчитан на один матч и один `hostPort`; несколько матчей — несколько
  процессов на разных портах/адресах. `UDPListener` биндит `HostIP:HostPort`; при занятом порте запуск падает
  (`port_in_use_error`), кроме демо-режима, где подбирается временный порт
  ([GameServer.cpp:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L171) — `VERIFIED_SOURCE`).
- **Ресурсы**: dedicated не симулирует игру, поэтому CPU/память в основном тратятся на relay, буферизацию
  `packetCache`, демо-запись и проверку sync. Память `packetCache` растёт, если включены `allowSpecJoin` или
  `canReconnect` (кэш пакетов с начала партии не очищается) ([GameServer.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L579) — `VERIFIED_SOURCE`).
- **Порты**: наружу должен быть доступен UDP `HostPort` (по умолчанию 8452). Клиенты могут использовать
  `SourcePort=0` (ОС выбирает порт). Проброс порта/файрвол — на стороне хостинга; NAT traversal в движке нет
  (см. [../networking/index.md](../networking/index.md)).
- **Надёжность**: `spring-dedicated` крутит поток сервера с `ServerSleepTime=5` мс. Увеличивать `ServerSleepTime` для компенсации потерь не стоит — это добавит латентность; правильнее настроить `NetworkLossFactor`, `LinkIncoming*` и bandwidth. `LagProtection` динамически снижает скорость симуляции клиентов, если их CPU не справляется; сервер не знает о реальном игровом состоянии, кроме CPU/ping/sync.
- **Spectators/Reconnect**: `AllowSpectatorJoin` и `ReconnectTimeout > 0` включают хранение `packetCache` и приём
  новых/переподключающихся клиентов; иначе на старте игры кэш очищается, а новые соединения запрещаются
  ([GameServer.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2264) — `VERIFIED_SOURCE`).
- **Лобби и контент**: `spring-dedicated` не содержит lobbyserver; он принимает готовый start script. Для
  автоматизации используйте autohost (UDP `AutohostInterface`) или внешний лобби-клиент, который сгенерирует
  `script.txt` и запустит процесс; метаданные карт/модов получайте через `unitsync`, контент — через
  `pr-downloader` (см. [guide-infrastructure.md](guide-infrastructure.md)).
- **Логи и мониторинг**: stdout/infolog, `GameID`, `ServerRecordDemos` (`demos-server/`), события autohost
  (`SERVER_STARTED`, `SERVER_STARTPLAYING`, `PLAYER_JOINED`, `PLAYER_READY`, `SERVER_GAMEOVER`, `PLAYER_LEFT`).
  `GameID` можно фиксировать в скрипте (`GameID=<32 hex>`) или получить из лога
  ([GameServer.cpp:2169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2169) — `VERIFIED_SOURCE`).

## 7. Ограничения и подводные камни

- `spring-dedicated` не может «пропускать» или пересчитывать игру: он только ретранслирует поток; если клиенты
  разошлись, сервер лишь зафиксирует desync/завершит игру (`EXIT_CODE_DESYNC` только для не-dedicated; dedicated
  не использует этот exit code, но фиксирует ошибку в логах) ([GameServer.cpp:617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617) — `VERIFIED_SOURCE`).
- В `DEDICATED` сборке `-DNOT_USING_CREG` и без `THREADPOOL`, поэтому недоступны сохранения/creg и часть
  многопоточных оптимизаций; для просмотра демо/тестов используйте `spring-headless`.
- `spring-dedicated` не имеет локального клиента: `HasLocalClient()==false`, поэтому sync-проверка идёт по
  большинству, а не по хосту ([GameServer.cpp:617](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617) — `VERIFIED_SOURCE`).
- `ServerRecordDemos=true` по умолчанию для dedicated; серверное демо пишется в `demos-server/` и завершается в
  деструкторе `CGameServer` через `WriteDemoData()` ([GameServer.cpp:336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L336) — `VERIFIED_SOURCE`).

## 8. Типичные ошибки

| Симптом | Причина | Как исправить |
|---|---|---|
| `spring-dedicated` падает при старте | В start script нет `IsHost=1` (в `DEDICATED` это фатально) | Добавьте `IsHost=1` и `[PLAYERn]` |
| Dedicated запустился, но никто не может подключиться | `OnlyLocal=1`, неверный `HostIP`/`HostPort`, порт занят или закрыт файрволом | Проверьте `OnlyLocal=0`, UDP-порт, логи `UDPListener` |
| Клиент не подключается к dedicated | Неизвестное имя отклоняется (`AllowSpectatorJoin` по умолчанию `false` у dedicated) или `ReconnectTimeout=0` | Добавьте игрока в `[PLAYERn]` или включите `AllowSpectatorJoin`; проверьте `ReconnectTimeout` |
| В логах dedicated нет Lua-ошибок/симуляции | Dedicated не содержит `CGame` и Lua-хендлов | Смотрите `infolog.txt` клиентов |
| Нет серверного демо | `ServerRecordDemos=false` | Включите `ServerRecordDemos=true` |
| После `--config` настройки не применились | Указан другой файл/каталог; config overlay имеет приоритет | Сверьте путь и `--list-config-vars` |
| `--write-dir` не работает у dedicated | Такого флага у `spring-dedicated` нет | Запускайте из нужного каталога или перенаправляйте stdout |

## Связанные материалы

- [Multiplayer: обзор и проверка матча](index.md)
- [Руководство по инфраструктуре](guide-infrastructure.md)
- [Подключение и переподключение](joining-reconnecting.md)
- [Сеть и синхронизация](../networking/index.md)
- [Урок 09. Проверка мультиплеера](../tutorials/09-multiplayer-test.md)
- [Проект 24. Multiplayer Determinism Test](../projects/24-multiplayer-match.md)

## Следующий шаг

Узнайте, как собрать вокруг движка лобби, autohost и контент-пайплайн: [Руководство по инфраструктуре](guide-infrastructure.md).

??? info "Источники и проверка достоверности"

    Утверждения проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`),
    если рядом не указан `DOCUMENTED`.

    Исходники: `rts/builds/dedicated/main.cpp`, `rts/builds/headless/README.markdown`,
    `rts/builds/{legacy,dedicated,headless}/CMakeLists.txt`, `rts/Net/GameServer.{h,cpp}`,
    `rts/Net/AutohostInterface.{h,cpp}`, `rts/Game/ClientSetup.cpp`, `rts/Game/PreGame.cpp`,
    `rts/System/SpringApp.cpp`. Запуск серверов в рамках подготовки раздела не выполнялся (`PARTIAL` для прикладных
    сценариев).
