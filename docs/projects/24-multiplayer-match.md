<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 24-multiplayer-match — многопользовательский матч и проверка детерминизма

**Каталог проекта:** [`examples/projects/24-multiplayer-match/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/24-multiplayer-match/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): минимальная игра-пакет для
проверки multiplayer-матча и синхронизации — корректный `modinfo.lua`,
детерминированный synced-гаджет (приказы Probe, Lua-хэш состояния,
публичные `GameRulesParams`), виджет с `Spring.GetPrevFrameSyncChecksum` и
набор start script'ов для `spring-dedicated`, `spring-headless` и двух
локальных клиентов.

## Назначение

- Дать готовый воспроизводимый пакет для проверки запуска 2 игроков через
  `spring-dedicated` + два клиента, через хост-игрока (`spring`/
  `spring-headless`) + клиент и одиночного headless smoke-теста
  (`--only-local`).
- Показать детерминированный synced-гаджет: без `os.time`/`io`/`math.random`
  и без зависимостей от unsynced-состояния; приказы и вычисление Lua-хэша
  зависят только от номера кадра и синхронизированного мира.
- Показать сверку двух контрольных сумм:
  - `Spring.GetPrevFrameSyncChecksum()` — движковый sync checksum (доступен в
    unsynced LuaRules/LuaUI; в сборке с `SYNCCHECK`; при
    `Platform.hasSyncChecksums == false` возвращает фиктивное значение);
  - `mp_lua_hash` — собственный Lua-хэш позиций/типов/команд юнитов и
    счётчиков `created`/`destroyed`, публикуемый гаджетом в
    `GameRulesParams`.
- Дать чек-лист диагностики desync и ограничений локального запуска.
- **Важно:** headless runtime smoke проекта пройден через сгенерированный
  скриптом smoke start script (`InitBlank=1`); start scripts с placeholder
  `<MAP_NAME>` не проверялись реальным парсером `CGameSetup`/`CGameServer`
  (см. «Статус тестирования»).

## Требования

- Recoil Engine `2026.11.11`: `spring` (графический клиент),
  `spring-headless`, `spring-dedicated`; у всех участников одинаковый билд
  (сверяйте `--sync-version`).
- Карта в data-dir; в start scripts нужно заменить placeholder
  `<MAP_NAME>` на реальное имя карты (`.smf`/полное имя архива).
- `bash`, `zip`/`7z`, Python 3, `luac`.
- Для сетевого теста — свободный UDP-порт (по умолчанию `8452`) и
  возможность запускать несколько процессов (разные `--write-dir`).

## Структура

```text
24-multiplayer-match/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua                # ground_small
│   ├── sidedata.lua                # Test, startUnit mp_probe
│   ├── unitdefs.lua                # mp_probe
│   └── weapondefs.lua              # noweapon
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── determinism_gadget.lua  # synced: приказы, Lua-хэш, RulesParams
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── mp_status_widget.lua    # UI + лог engine_sync/lua_hash
├── start-scripts/
│   ├── single-headless.txt         # одиночный --only-local
│   ├── dedicated-server.txt        # IsHost=1 для spring-dedicated
│   ├── host-player.txt             # хост-игрок alice (spring/headless)
│   ├── client-alice.txt            # клиент IsHost=0 (для dedicated)
│   └── client-bob.txt              # клиент IsHost=0 (для dedicated/host)
├── objects3d/mp_probe.s3o
├── unittextures/mp_probe.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

`mp_probe.s3o` (куб 26×18×32) и `mp_probe.tga` генерируются из
`assets.json` скриптом `tools/generate_assets.py` (S3O по
`s3o.h`/`S3OParser.cpp`, TGA 32-bit BGRA). Сторонние ассеты не используются.

## Запуск: сборка и подготовка data-dir

```bash
./pack.sh sdz        # dist/24-multiplayer-match.sdz
./pack.sh sd7        # dist/24-multiplayer-match.sd7

export DATA_DIR=/tmp/mp-data
mkdir -p "$DATA_DIR/games" "$DATA_DIR/maps"
cp dist/24-multiplayer-match.sdz "$DATA_DIR/games/"
cp /path/to/map.sd7 "$DATA_DIR/maps/"

# замените <MAP_NAME> на имя карты во всех start scripts
sed -i 's/<MAP_NAME>/Some Map 1.0/g' start-scripts/*.txt
```

Полное имя игры — `MP Determinism Test 0.1.0`; `GameType` в start scripts
задан как `MP Determinism Test 0.1.0`. Если движок в вашем лобби/скрипте
требует имя архива, используйте `GameType=24-multiplayer-match.sdz`
(поведение резолвера имён зависит от `ArchiveNameResolver`).

## Инструкции по запуску

### 1. Одиночный headless smoke-test (без сети)

```bash
./spring-headless --only-local --isolation --isolation-dir "$DATA_DIR" \
    --write-dir /tmp/mp-single "$PWD/start-scripts/single-headless.txt"
```

`single-headless.txt` содержит `IsHost=1`, `OnlyLocal=1`, одного игрока
`Tester` (team 0). `--only-local`/`OnlyLocal=1` отключают сетевые сокеты;
матч идёт локально, виджет пишет `[mp-test] syncframe=... engine_sync=...
lua_hash=...` в `/tmp/mp-single/infolog.txt`. Процесс не завершается сам —
остановите его после нескольких строк лога (`Ctrl+C`/`timeout`).

### 2. `spring-dedicated` + два клиента (локально)

Сервер только ретранслирует вводы и не симулирует игру (в нём нет
`CLuaRules`/`CUnitHandler`), поэтому нужны два клиентских процесса
(`spring` или `spring-headless`):

```bash
# Терминал 1: dedicated-сервер
./spring-dedicated --isolation --isolation-dir "$DATA_DIR" \
    "$PWD/start-scripts/dedicated-server.txt"

# Терминал 2: alice
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/mp-alice \
    "$PWD/start-scripts/client-alice.txt"

# Терминал 3: bob
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/mp-bob \
    "$PWD/start-scripts/client-bob.txt"
```

`dedicated-server.txt`: `IsHost=1`, `HostIP=0.0.0.0`, `HostPort=8452`,
`StartPosType=1`, `FixedRNGSeed=12345`, игроки `alice` (`secret1`, team 0) и
`bob` (`secret2`, team 1), команды/альянсы 0 и 1. Клиенты
`client-alice.txt`/`client-bob.txt` содержат только `IsHost=0`, `HostIP`,
`HostPort`, `SourcePort=0`, `MyPlayerName`, `MyPasswd` — данные игры/карты
клиент получает от сервера (`NETMSG_GAMEDATA`). Для LAN замените
`HostIP=127.0.0.1` на адрес хоста; пароли и имена должны совпадать с
`[PLAYERn]` серверного скрипта.

> Флаги `spring-dedicated` (`--help` проверочного бинарника): `--config`,
> `--isolation`, `--isolation-dir`, `--list-config-vars`, `--nocolor`,
> `--sleeptime`, `--sync-version`; `--write-dir` у dedicated отсутствует,
> поэтому пишите его лог/рабочий каталог через перенаправление stdout или
> запускайте из отдельного каталога.

Альтернатива для клиентов — URI:
`./spring --isolation --isolation-dir "$DATA_DIR" "spring://alice:secret1@127.0.0.1:8452"`
(`ParseSpringUri`, см. `rts/System/UriParser.cpp`).

### 3. Хост-игрок (`spring`/`spring-headless`) + клиент `bob`

```bash
# Хост alice (локальный клиент + CGameServer в одном процессе)
# Для графического хоста: ./spring ...
./spring-headless --isolation --isolation-dir "$DATA_DIR" \
    --write-dir /tmp/mp-host "$PWD/start-scripts/host-player.txt"

# Клиент bob
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/mp-bob \
    "$PWD/start-scripts/client-bob.txt"
```

`host-player.txt` отличается от `dedicated-server.txt` полями
`MyPlayerName=alice` и `MyPasswd=secret1` (хост также является игроком
`[PLAYER0]`); `IsHost=1` создаёт локальный `CLocalConnection` и слушает UDP
`HostPort`, если `OnlyLocal=0`. `spring-headless` без интерактивного меню
требует start script; по README движка рекомендуется передавать абсолютный
путь к script.txt. При необходимости можно указать `--server 0.0.0.0`
(флаг `--server` включает `isHost=true` и перекрывает `HostIP` из скрипта).

### Реальные флаги CLI (справка движка)

Из `inventory/runtime/help.txt` и `docs/getting-started/cli.md`:

| Флаг | Где применим | Назначение |
|---|---|---|
| `--game <name>`, `--map <name>` | `spring`, `spring-headless` | Немедленный запуск по имени игры/карты (требует оба флага; для `spring-headless` нужен script.txt или demo/save). |
| `--isolation`, `--isolation-dir <dir>` | `spring`, `spring-headless`, `spring-dedicated` | Ограничить сканер data-dir (`games/`, `maps/`) одним каталогом. |
| `--write-dir <dir>` | `spring`, `spring-headless` | Каталог записи (`infolog.txt`, кеш, демо и т. д.); также становится рабочим каталогом. |
| `--only-local` | `spring`, `spring-headless` | Запретить слушающие сетевые сокеты (реплеи/локальный smoke-test). |
| `--server <ip>` | `spring`, `spring-headless` | Задать listen IP и включить режим хоста. |
| `--name <player>` | `spring`, `spring-headless` | Имя игрока (переопределяет конфиг). |
| `--sleeptime <sec>` | `spring-dedicated` | Период опроса завершения сервера (default 1). |
| `--sync-version` | все три бинаря | Вывести sync-версию для сверки билдов. |

## Объяснение реализации

### Synced-гаджет `determinism_gadget.lua`

Гаджет активен только в synced LuaRules (`gadgetHandler:IsSyncedCode()`).
В нём нет обращений к `Spring.GetTimer`/`DiffTimers` (недоступны synced),
`io`, `os`, `math.random`; все вычисления детерминированы:

- `GameStart`: если `#Spring.GetAllUnits() == 0`, на стартовой позиции
  каждой не-Gaia команды создаётся `mp_probe` (`Spring.CreateUnit`) и
  устанавливаются 500/500 metal/energy; `PublishHash(0)`.
- `IssueDeterministicOrders(frame)` вызывается при
  `frame % ORDER_INTERVAL == 2` (`ORDER_INTERVAL = 300` кадров = 10 с):
  вычисляет номер волны `floor(frame / 300) % 4 + 1` и смещение из
  фиксированного массива `{(+300,0), (0,+300), (-300,0), (0,-300)}`; для
  каждой команды (`Spring.GetTeamList()`, `table.sort`) от
  `Spring.GetTeamStartPosition` отсчитывает целевую точку (с ограничением
  границ карты `Game.mapSizeX/Z`), берёт `Spring.GetGroundHeight`, сортирует
  `Spring.GetTeamUnits(teamID)` и каждому `mp_probe` выдаёт
  `Spring.GiveOrderToUnit(unitID, CMD.MOVE, {tx, ty, tz}, {})`.
- `ComputeLuaHash(frame)`: сортирует `Spring.GetAllUnits()` по ID; для
  каждого юнита берёт `Spring.GetUnitDefID`, `Spring.GetUnitTeam`,
  `Spring.GetUnitPosition`, квантует координаты (`floor(coord * 8 + 0.5)`) и
  сворачивает в `hash = (hash * 131 + unitID*17 + defID*31 + teamID*19 +
  qx*7 + qy*11 + qz*13) % 1000003`; добавляет `createdCount * 53 +
  destroyedCount * 61`. Никаких `pairs` по хеш-таблицам в формировании
  состояния нет.
- `UnitCreated`/`UnitDestroyed` увеличивают счётчики и немедленно публикуют
  хэш; `GameFrame` публикует хэш каждые `CHECKSUM_INTERVAL = 30` кадров и
  пишет детерминированную сводку в лог каждые 300 кадров:
  `[mp-test] frame=... units=... created=... destroyed=... lua_hash=...`.
- `PublishHash` пишет в публичные `GameRulesParams`
  (`Spring.SetGameRulesParam`) `mp_lua_hash`, `mp_units`, `mp_frame`,
  `mp_created`, `mp_destroyed`, `mp_team_count`.

### Виджет `mp_status_widget.lua` (unsynced LuaUI)

- `Initialize` логирует `hasSyncChecksums = Platform.hasSyncChecksums`.
- `GameFrame(frame)` раз в 150 кадров (если кадр изменился) читает
  `Spring.GetGameRulesParam("mp_*")` и
  `Spring.GetPrevFrameSyncChecksum()` и пишет в лог строку
  `[mp-test] syncframe=... engine_sync=... lua_hash=... units=...`.
  Лог попадает в `<write-dir>/infolog.txt` и stdout.
- `DrawScreen` рисует панель с кадром, числом юнитов, `lua_hash`,
  `engine_sync` и флагом `Platform.hasSyncChecksums`.

```mermaid
flowchart LR
  subgraph ClientA["Клиент A (synced LuaRules)"]
    GA["determinism_gadget.lua"] -->|"CreateUnit / CMD.MOVE"| SA["Симуляция A"]
    SA --> HA["Lua-хэш состояния"]
    HA --> RA["GameRulesParams mp_*"]
  end
  subgraph ClientB["Клиент B (synced LuaRules)"]
    GB["тот же гаджет"] --> SB["Симуляция B"]
    SB --> HB["Lua-хэш состояния"]
    HB --> RB["GameRulesParams mp_*"]
  end
  S["spring-dedicated / хост<br/>ретрансляция вводов и кадров"] --> GA
  S --> GB
  SA -.->|"SYNCCHECK: GetChecksum()"| S
  SB -.->|"SYNCCHECK: GetChecksum()"| S
  RA --> WA["mp_status_widget (LuaUI):<br/>engine_sync + lua_hash -> infolog"]
  RB --> WB["mp_status_widget (LuaUI):<br/>engine_sync + lua_hash -> infolog"]
```

## Ожидаемый результат

- На каждом клиенте в `infolog.txt`/stdout:
  - `[mp-test] determinism gadget initialized`;
  - `[mp-test] GameStart units: 2` (для 2 команд; либо `created`/`spawned`
    строки, если юниты созданы движком/`basecontent`);
  - периодические `[mp-test] frame=... units=... created=... destroyed=...
    lua_hash=...` (synced, каждые 300 кадров) и
    `[mp-test] syncframe=... engine_sync=<hex> lua_hash=<число> units=...`
    (LuaUI, каждые 150 кадров).
- В окне клиента — панель `Multiplayer Determinism Test` с `Frame`, `Units`,
  `Lua hash`, `Engine sync checksum`, `Platform.hasSyncChecksums` и
  подсказкой сверять значения.
- На двух клиентах в одинаковых кадрах `lua_hash` и `engine_sync` должны
  совпадать; сервер (`spring-dedicated`) при расхождении `SYNCCHECK`
  сообщает о desync, при необходимости рассылает pause/state dump (см.
  `docs/multiplayer/architecture.md`). Матч не завершается автоматически —
  остановите процессы после сбора логов.

## Чек-лист проверки синхронизации и диагностики desync

1. **Одинаковый билд**: выполните `--sync-version` на всех машинах/бинарниках;
   сверьте `Engine.version`/`Platform.hasSyncChecksums`; не смешивайте
   `spring`/`spring-headless` разных версий.
2. **Одинаковый контент**: одинаковые архивы игры и карты в `$DATA_DIR`;
   SHA-512/контрольные суммы архива (движок проверяет при подключении;
   `--calc-checksum <archive>` считает checksum архива).
3. **Одинаковый start script/настройки**: один и тот же `GameType`, `MapName`,
   `FixedRNGSeed=12345`, `StartPosType`, состав команд/альянсов и пароли;
   клиенты подключаются к тому же `HostIP:HostPort`.
4. **Логи**: сравните строки `[mp-test] syncframe=...` (LuaUI) и
   `[mp-test] frame=...` (synced) на клиентах — `engine_sync` и `lua_hash`
   должны совпадать для одинаковых кадров. Расхождения ищите в
   `infolog.txt` всех участников и в stdout `spring-dedicated`.
5. **Код**: в synced LuaRules не должно быть `os.time`, `io`, `math.random`
   без синхронизации, обращений к unsynced-данным, недетерминированного
   обхода `pairs` хеш-таблиц, влияющего на симуляцию/порядок приказов;
   используйте `table.sort` и фиксированные массивы.
6. **`Platform.hasSyncChecksums`**: если `false` (сборка без `SYNCCHECK`,
   например некоторые минимальные конфигурации), `GetPrevFrameSyncChecksum`
   возвращает фиктивное значение (`00000000`); ориентируйтесь на
   `lua_hash` и логи сервера.
7. **Desync-диагностика**: проверьте, не включены ли `DumpGameStateOnDesync`/
   `SYNCDEBUG`/`/desync` (команда `/desync` намеренно создаёт расхождение —
   только для теста на изолированном стенде); сравните CPU/FPU/архитектуру
   (разные платформы/оптимизации могут влиять на FP); см.
   `docs/multiplayer/architecture.md` и `docs/multiplayer/guide-infrastructure.md`.
8. **Повторяемость**: запустите сценарий дважды с тем же `FixedRNGSeed` и
   сравните последовательности `lua_hash`/`engine_sync` (в пределах
   одинаковых кадров и состава мира).

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/24-multiplayer-match.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для сетевого матча). Многоклиентский матч (включая `spring-dedicated` и двух клиентов) не проверялся.**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1);
- `assets.json` и генератор: созданы `mp_probe.s3o`, `mp_probe.tga`;
- `./pack.sh sdz` создал `dist/24-multiplayer-match.sdz` (20 файлов,
  включая `start-scripts/` и `determinism_gadget.lua`);
- API сверен с исходниками: `Spring.GetGameFrame`,
  `Spring.GetGameRulesParam`/`SetGameRulesParam`, `Spring.CreateUnit`,
  `Spring.GiveOrderToUnit`, `Spring.GetAllUnits`, `Spring.GetUnitDefID`,
  `Spring.GetUnitTeam`, `Spring.GetUnitPosition`, `Spring.GetTeamList`,
  `Spring.GetTeamStartPosition`, `Spring.GetUnitIsDead` — по
  `LuaSyncedRead.cpp`/`LuaSyncedCtrl.cpp`; `Spring.GetPrevFrameSyncChecksum`
  и `Platform.hasSyncChecksums` — по `LuaUnsyncedRead.cpp` и
  `LuaConstPlatform.cpp`; `GameFrame` для LuaUI — по `LuaUI/callins.lua` и
  `widgets.lua`;
- формат start scripts сверен с `doc/site/content/articles/start-script-format.md`
  и `docs/multiplayer/dedicated-server.md` (секции `[GAME]`, `[PLAYERn]`,
  `[TEAMn]`, `[ALLYTEAMn]`, `IsHost`, `HostIP/HostPort`, `MyPlayerName/MyPasswd`,
  `StartPosType`, `FixedRNGSeed`, `OnlyLocal`);
- флаги CLI сверены с `inventory/runtime/help.txt` (и для
  `spring-dedicated` — с его `--help`), `docs/getting-started/cli.md`.

Не проверялось: запуск `spring-headless --only-local` с реальной картой, реальная
работа `dedicated-server.txt`/`host-player.txt`/клиентских скриптов
(парсер `CGameSetup`, резолв `<MAP_NAME>`/`GameType`, сетевой handshake,
пароли), фактическая доставка `NETMSG_SYNC*`, совпадение `lua_hash` и
`engine_sync`, работа виджета в headless, запись логов в `--write-dir`.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/24-multiplayer-match.sdz | head -50
# Проверка placeholder'ов (должны быть заменены перед запуском):
grep -R '<MAP_NAME>' start-scripts/ || true
```

## Ограничения и риски

- `start-scripts/*.txt` содержат placeholder `<MAP_NAME>` и не запускались
  движком; `GameType` может потребовать имя архива вместо человекочитаемого
  названия с версией в зависимости от резолвера.
- `spring-headless` без `--only-local`/start script не откроет меню (в
  headless интерактивное меню недоступно — см. `SpringApp.cpp`); для него
  нужен абсолютный путь к start script или demo/save.
- `spring-dedicated` не поддерживает `--write-dir` и не симулирует игру;
  без `IsHost=1` в скрипте завершится ошибкой (`ClientSetup.cpp`).
- Два графических клиента на одной машине могут конфликтовать по
  `SourcePort=0` только теоретически (ОС выбирает эфемерный порт), но
  требуют отдельных `--write-dir`/`--config`; при нехватке ресурсов
  используйте `spring-headless` для клиентов/хоста.
- `engine_sync` имеет смысл только в сборке с `SYNCCHECK`; виджет выводит
  предупреждение через `Platform.hasSyncChecksums`.
- `lua_hash` чувствителен к точным позициям (квантование 1/8 элмо) и
  составу юнитов; он предназначен для сверки между клиентами, а не как
  криптографическая контрольная сумма.
- Проект не заменяет полноценный CI `synctest` и не проверяет desync на
  разных архитектурах/сборках.

## Источники

- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetGameFrame`, `GetAllUnits`, `GetUnitPosition`, `GetTeamStartPosition` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `CreateUnit`, `GiveOrderToUnit`, `SetGameRulesParam` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaUnsyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp) — `GetPrevFrameSyncChecksum`, `GetTimer`, `GetFPS` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaConstPlatform.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstPlatform.cpp) — `Platform.hasSyncChecksums`, `isHeadless` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp) и [`cont/LuaUI/callins.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/callins.lua) — регистрация call-in'ов LuaUI (`VERIFIED_SOURCE`).
- [`rts/Game/GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp) и [`rts/Game/ClientSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp) — разбор start script, `IsHost`, поля игроков/команд (`VERIFIED_SOURCE`).
- [`doc/site/content/articles/start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md) — формат start script (`DOCUMENTED`).
- [`rts/System/SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp) и `inventory/runtime/help.txt` — CLI-флаги (`VERIFIED_SOURCE`/`VERIFIED_RUNTIME`).
- Локальная документация: [`docs/multiplayer/dedicated-server.md`](../multiplayer/dedicated-server.md), [`docs/multiplayer/guide-infrastructure.md`](../multiplayer/guide-infrastructure.md), [`docs/multiplayer/architecture.md`](../multiplayer/architecture.md), [`docs/getting-started/cli.md`](../getting-started/cli.md).

См. также [minimal-game](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md).

## Файлы примера на этой странице

Все пути отсчитываются от папки с `modinfo.lua`. Для новой копии проекта сохраните пути как показано: одноимённые файлы в разных каталогах выполняют разные задачи. Для запуска нужны также модели, текстуры и прочие ресурсы из каталога проекта; их список и инструкции приведены на этой странице.

??? example "`LuaRules/Gadgets/determinism_gadget.lua`"

    ```lua
    -- Synced-гаджет для проверки детерминизма в multiplayer.
    -- Пишет только публичные GameRulesParams (mp_*) и детерминированный лог.
    -- Запрещены любые unsynced-данные (время, io/os, math.random): логика
    -- зависит только от номера кадра и синхронизированного состояния мира.

    function gadget:GetInfo()
        return {
            name = "MP Determinism Tracker",
            desc = "Детерминированные приказы Probe и публикация Lua-хэша состояния.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    if not gadgetHandler:IsSyncedCode() then
        return false
    end

    local LOG_TAG = "[mp-test]"
    local ORDER_INTERVAL = 300
    local CHECKSUM_INTERVAL = 30
    local SUMMARY_INTERVAL = 300

    local DEF_PROBE = UnitDefNames["mp_probe"] and UnitDefNames["mp_probe"].id
    local createdCount = 0
    local destroyedCount = 0
    local waypointOffsets = {
        { 300, 0 },
        { 0, 300 },
        { -300, 0 },
        { 0, -300 },
    }

    local function Snap(x, z)
        return 16 * math.floor((x + 8) / 16), 16 * math.floor((z + 8) / 16)
    end

    local function SetStartingResources(teamID, metal, energy)
        Spring.SetTeamResource(teamID, "ms", metal)
        Spring.SetTeamResource(teamID, "m", 0)
        Spring.AddTeamResource(teamID, "m", metal)
        Spring.SetTeamResource(teamID, "es", energy)
        Spring.SetTeamResource(teamID, "e", 0)
        Spring.AddTeamResource(teamID, "e", energy)
    end

    local function SortedUnitIDs()
        local units = Spring.GetAllUnits()
        local copy = {}
        for i = 1, #units do
            copy[i] = units[i]
        end
        table.sort(copy)
        return copy
    end

    local function ComputeLuaHash(frame)
        local hash = frame % 1000003
        local ids = SortedUnitIDs()
        for _, unitID in ipairs(ids) do
            local defID = Spring.GetUnitDefID(unitID) or 0
            local teamID = Spring.GetUnitTeam(unitID) or 0
            local x, y, z = Spring.GetUnitPosition(unitID)
            local qx = math.floor((x or 0) * 8 + 0.5)
            local qy = math.floor((y or 0) * 8 + 0.5)
            local qz = math.floor((z or 0) * 8 + 0.5)
            hash = (hash * 131 + unitID * 17 + defID * 31 + teamID * 19
                + qx * 7 + qy * 11 + qz * 13) % 1000003
        end
        hash = (hash * 37 + createdCount * 53 + destroyedCount * 61) % 1000003
        return hash, #ids
    end

    local function PublishHash(frame)
        local hash, count = ComputeLuaHash(frame)
        Spring.SetGameRulesParam("mp_lua_hash", hash)
        Spring.SetGameRulesParam("mp_units", count)
        Spring.SetGameRulesParam("mp_frame", frame)
        Spring.SetGameRulesParam("mp_created", createdCount)
        Spring.SetGameRulesParam("mp_destroyed", destroyedCount)
        Spring.SetGameRulesParam("mp_team_count", #Spring.GetTeamList())
    end

    local function IssueDeterministicOrders(frame)
        local wave = math.floor(frame / ORDER_INTERVAL) % #waypointOffsets + 1
        local offX, offZ = waypointOffsets[wave][1], waypointOffsets[wave][2]
        local mapW, mapZ = Game.mapSizeX, Game.mapSizeZ

        local teams = Spring.GetTeamList()
        table.sort(teams)
        for _, teamID in ipairs(teams) do
            if teamID ~= Spring.GetGaiaTeamID() then
                local sx, _, sz = Spring.GetTeamStartPosition(teamID)
                if sx and sz then
                    local tx = math.max(64, math.min(mapW - 64, sx + offX))
                    local tz = math.max(64, math.min(mapZ - 64, sz + offZ))
                    local ty = Spring.GetGroundHeight(tx, tz) or 0
                    local units = Spring.GetTeamUnits(teamID)
                    if units then
                        table.sort(units)
                        for _, unitID in ipairs(units) do
                            if DEF_PROBE and Spring.GetUnitDefID(unitID) == DEF_PROBE then
                                Spring.GiveOrderToUnit(unitID, CMD.MOVE, { tx, ty, tz }, {})
                            end
                        end
                    end
                end
            end
        end
    end

    function gadget:Initialize()
        Spring.Echo(LOG_TAG, "determinism gadget initialized")
        Spring.SetGameRulesParam("mp_lua_hash", 0)
        Spring.SetGameRulesParam("mp_units", 0)
        Spring.SetGameRulesParam("mp_frame", 0)
    end

    function gadget:GameStart()
        if #Spring.GetAllUnits() == 0 then
            local gaiaTeam = Spring.GetGaiaTeamID()
            for _, teamID in ipairs(Spring.GetTeamList()) do
                if teamID ~= gaiaTeam then
                    local x, _, z = Spring.GetTeamStartPosition(teamID)
                    if x and z then
                        x, z = Snap(x, z)
                        local y = Spring.GetGroundHeight(x, z)
                        local uid = Spring.CreateUnit("mp_probe", x, y, z, "east", teamID)
                        Spring.Echo(LOG_TAG, "spawned mp_probe", uid, "team", teamID)
                    end
                    SetStartingResources(teamID, 500, 500)
                end
            end
        end
        PublishHash(0)
        Spring.Echo(LOG_TAG, "GameStart units:", #Spring.GetAllUnits())
    end

    function gadget:GameFrame(frame)
        if frame % ORDER_INTERVAL == 2 then
            IssueDeterministicOrders(frame)
        end
        if frame % CHECKSUM_INTERVAL == 0 then
            PublishHash(frame)
        end
        if frame % SUMMARY_INTERVAL == 0 then
            local hash, count = ComputeLuaHash(frame)
            Spring.Echo(string.format("%s frame=%d units=%d created=%d destroyed=%d lua_hash=%d",
                LOG_TAG, frame, count, createdCount, destroyedCount, hash))
        end
    end

    function gadget:UnitCreated(unitID, unitDefID, unitTeam)
        createdCount = createdCount + 1
        PublishHash(Spring.GetGameFrame() or 0)
    end

    function gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
        destroyedCount = destroyedCount + 1
        PublishHash(Spring.GetGameFrame() or 0)
    end

    function gadget:Shutdown()
        Spring.Echo(LOG_TAG, "determinism gadget shutdown")
    end
    ```

??? example "`LuaRules/draw.lua`"

    ```lua
    -- Unsynced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/draw.lua).
    -- Обязательна для инициализации split-обработчика LuaRules.
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaRules/main.lua`"

    ```lua
    -- Synced-точка входа LuaRules (rts/Lua/LuaRules.cpp: LuaRules/main.lua).
    -- Обработчик гаджетов берём из basecontent (VFS.BASE -> springcontent.sdz).
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

??? example "`LuaUI/Widgets/mp_status_widget.lua`"

    ```lua
    -- Unsynced-виджет: показывает публичный Lua-хэш synced-гаджета и движковый
    -- sync checksum (Spring.GetPrevFrameSyncChecksum) и пишет их в infolog.
    -- При сравнении логов клиентов значения frame/engine_sync/lua_hash должны
    -- совпадать; расхождение свидетельствует о desync.

    function widget:GetInfo()
        return {
            name = "MP Sync Status",
            desc = "Мониторинг sync checksum и Lua-хэша для multiplayer-теста.",
            author = "Recoil Engine Documentation",
            date = "2026-12-19",
            license = "GPL-3.0-or-later",
            layer = 0,
            enabled = true,
        }
    end

    local LOG_TAG = "[mp-test]"
    local LOG_INTERVAL_FRAMES = 150

    local lastLoggedFrame = -1
    local cached = {
        frame = 0,
        luaHash = 0,
        units = 0,
        syncChecksum = "n/a",
        hasSyncChecksums = (Platform and Platform.hasSyncChecksums) and true or false,
    }

    local function ReadState()
        local frame = Spring.GetGameFrame() or 0
        cached.frame = frame
        cached.luaHash = Spring.GetGameRulesParam("mp_lua_hash") or 0
        cached.units = Spring.GetGameRulesParam("mp_units") or 0
        if Spring.GetPrevFrameSyncChecksum then
            cached.syncChecksum = Spring.GetPrevFrameSyncChecksum()
        end
    end

    function widget:Initialize()
        Spring.Echo("[mp-test] sync status widget initialized; hasSyncChecksums=" ..
            tostring(cached.hasSyncChecksums))
    end

    function widget:GameFrame(frame)
        if frame % LOG_INTERVAL_FRAMES ~= 0 or frame == lastLoggedFrame then
            return
        end
        lastLoggedFrame = frame
        ReadState()
        -- Лог в infolog.txt/stdout: сравните строки между клиентами.
        Spring.Echo(string.format("%s syncframe=%d engine_sync=%s lua_hash=%d units=%d",
            LOG_TAG, frame, tostring(cached.syncChecksum), cached.luaHash, cached.units))
    end

    function widget:DrawScreen(viewSizeX, viewSizeY)
        ReadState()
        local lines = {
            "Multiplayer Determinism Test",
            string.format("Frame: %d   Units: %d", cached.frame, math.floor(cached.units)),
            string.format("Lua hash (synced gadget): %d", math.floor(cached.luaHash)),
            string.format("Engine sync checksum: %s", tostring(cached.syncChecksum)),
            string.format("Platform.hasSyncChecksums: %s", tostring(cached.hasSyncChecksums)),
            "Сравните engine_sync и lua_hash на всех клиентах — они должны совпадать.",
        }
        local panelW, panelH = 560, 18 + #lines * 21
        local x, y = 16, viewSizeY - panelH - 16
        gl.Color(0.02, 0.06, 0.08, 0.78)
        gl.Rect(x, y, x + panelW, y + panelH)
        gl.Color(0.25, 0.8, 0.8, 0.9)
        gl.Rect(x, y + panelH - 2, x + panelW, y + panelH)
        for i, line in ipairs(lines) do
            gl.Color(i == 1 and 0.7 or 0.92, i == 1 and 0.95 or 0.96, i == 1 and 1.0 or 0.96, 0.95)
            gl.Text(line, x + 12, y + panelH - 18 - (i - 1) * 21, i == 1 and 15 or 13, "so")
        end
    end

    function widget:Shutdown()
        Spring.Echo("[mp-test] sync status widget shutdown")
    end
    ```

??? example "`LuaUI/main.lua`"

    ```lua
    --------------------------------------------------------------------------------
    -- Точка входа LuaUI шаблона RTS Starter.
    -- Адаптировано из RecoilExampleMod и basecontent:
    --   rts/Lua/LuaUI.cpp
    --   cont/base/springcontent/LuaHandler/handler.lua
    -- Виджеты находятся в LuaUI/Widgets/*.lua.
    --------------------------------------------------------------------------------

    LUA_NAME    = Script.GetName()
    LUA_DIRNAME = Script.GetName() .. "/"
    LUA_VERSION = Script.GetName() .. " v1.0"

    _G[("%s_DIRNAME"):format(LUA_NAME:upper())] = LUA_DIRNAME
    _G[("%s_VERSION"):format(LUA_NAME:upper())] = LUA_VERSION

    VFS.DEF_MODE = VFS.RAW_FIRST

    if Spring.SetLogSectionFilterLevel then
        Spring.SetLogSectionFilterLevel(LUA_NAME, "info")
    else
        local origSpringLog = Spring.Log
        Spring.Log = function(name, level, ...)
            if type(level) == "string" and level == "info" then
                Spring.Echo(("[%s]"):format(name), ...)
            else
                origSpringLog(name, level, ...)
            end
        end
    end

    VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
    include "LuaHandler/handler.lua"

    Spring.Log(LUA_NAME, "info", LUA_VERSION .. " (" .. _VERSION .. ")")
    ```

??? example "`gamedata/modrules.lua`"

    ```lua
    return {
        construction = {
            constructionDecay = false,
        },
    }
    ```

??? example "`gamedata/movedefs.lua`"

    ```lua
    return {
        {
            name = "ground_small",
            footprintx = 2,
            footprintz = 2,
            maxslope = 30,
            maxwaterdepth = 12,
            speedmodclass = 0,
            crushstrength = 0,
        },
    }
    ```

??? example "`gamedata/sidedata.lua`"

    ```lua
    return {
        {
            name = "Test",
            startUnit = "mp_probe",
        },
    }
    ```

??? example "`gamedata/unitdefs.lua`"

    ```lua
    local unitDefs = {
        mp_probe = {
            name = "MP Probe",
            description = "Мобильный тестовый юнит для проверки синхронизации; двигается по детерминированным приказам.",
            objectname = "mp_probe.s3o",
            script = "none.lua",
            health = 300,
            metalcost = 50,
            energycost = 50,
            buildtime = 60,
            canmove = true,
            speed = 90,
            turnrate = 850,
            footprintx = 2,
            footprintz = 2,
            movementclass = "ground_small",
            canattack = false,
            canguard = true,
            canpatrol = true,
            sightdistance = 380,
            collisionvolumescales = "26 18 32",
            collisionvolumetype = "box",
            explodeas = "noweapon",
            selfdestructas = "noweapon",
        },
    }

    return unitDefs
    ```

??? example "`gamedata/weapondefs.lua`"

    ```lua
    return {
        noweapon = {
            weapontype = "Cannon",
            name = "No Weapon",
            range = 1,
            reloadtime = 1.0,
            damage = { default = 0 },
            weaponvelocity = 100,
            size = 1,
            rgbcolor = [[0.2 0.2 0.2]],
        },
    }
    ```

??? example "`modinfo.lua`"

    ```lua
    local modinfo = {
        name        = "MP Determinism Test",
        shortname   = "MPDT",
        game        = "MP Determinism Test",
        shortgame   = "MPDT",
        description = "Пакет для проверки multiplayer-детерминизма: synced-гаджет, UI-лог sync checksum, start scripts.",
        version     = "0.1.0",
        modtype     = 1,

        depend = {
            "Spring Cursors",
        },
    }

    return modinfo
    ```

??? info "Все файлы проекта и ресурсы"

    - [`LuaRules/Gadgets/determinism_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/LuaRules/Gadgets/determinism_gadget.lua)
    - [`LuaRules/draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/LuaRules/draw.lua)
    - [`LuaRules/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/LuaRules/main.lua)
    - [`LuaUI/Widgets/mp_status_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/LuaUI/Widgets/mp_status_widget.lua)
    - [`LuaUI/main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/LuaUI/main.lua)
    - [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/README.md)
    - [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/assets.json)
    - [`gamedata/modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/gamedata/modrules.lua)
    - [`gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/gamedata/movedefs.lua)
    - [`gamedata/sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/gamedata/sidedata.lua)
    - [`gamedata/unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/gamedata/unitdefs.lua)
    - [`gamedata/weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/gamedata/weapondefs.lua)
    - [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/modinfo.lua)
    - [`objects3d/mp_probe.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/objects3d/mp_probe.s3o)
    - [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/pack.sh)
    - [`start-scripts/client-alice.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/start-scripts/client-alice.txt)
    - [`start-scripts/client-bob.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/start-scripts/client-bob.txt)
    - [`start-scripts/dedicated-server.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/start-scripts/dedicated-server.txt)
    - [`start-scripts/host-player.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/start-scripts/host-player.txt)
    - [`start-scripts/single-headless.txt`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/start-scripts/single-headless.txt)
    - [`tools/generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/tools/generate_assets.py)
    - [`unittextures/mp_probe.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/24-multiplayer-match/unittextures/mp_probe.tga)

<div class="lesson-nav" markdown>

[← 23-simple-game-ai — простой игровой AI (Lua AI)](23-simple-game-ai.md){ .md-button }

[Далее: 25-benchmark-project — воспроизводимый нагрузочный тест →](25-benchmark-project.md){ .md-button .md-button--primary .lesson-next }

</div>
