# Start script (TDF)

Формат и поля файла, запускающего матч в Recoil Engine 2026.11.11. Основано
на `doc/site/content/articles/start-script-format.md`, `CGameSetup::Init`,
`CClientSetup::LoadFromStartScript` и `TdfParser`.

## Как передаётся скрипт

- `spring <path_to_script.txt>` — читается `SpringApp::StartScript` через
  `CFileHandler(script, SPRING_VFS_PWD_ALL)`; при ошибке — `content_error`
  (`Setup-script does not exist...` / `Invalid script file`).
- `spring --game <game> --map <map>` — движок генерирует минимальный скрипт
  (`StartScriptGen::CreateMinimalSetup`): `[GAME]` с `Mapname`, `Gametype`,
  `IsHost=1`, `MyPlayerName`, `[PLAYER0]`/`[TEAM0]`/`[ALLYTEAM0]`,
  `[MODOPTIONS] MinimalSetup=1`.
- Хост, получивший скрипт по сети (`LoadReceivedScript(script, isHost=true)`),
  сохраняет его в `_script.txt` (для отладки). Реплеи/сохранения также
  содержат/запускают скрипт.
- Для `spring-headless` интерактивное меню недоступно — нужен start script,
  save или demo (`LoadSpringMenu` выдаёт ошибку). Для `spring-dedicated`
  требуется `IsHost=1`, иначе `ClientSetup` завершает работу с ошибкой.

Источники: [`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L603-L760),
[`StartScriptGen.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/StartScriptGen.cpp#L24-L60),
[`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L79-L100),
[`ClientSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L39-L80).

## Формат TDF

- Секции: `[GAME]`, вложенные `[PLAYER0]`, `[AI0]`, `[TEAM0]`, `[ALLYTEAM0]`,
  `[RESTRICT]`, `[MODOPTIONS]`, `[MAPOPTIONS]`.
- Параметры: `Key=Value;` (ключи регистронезависимы по документации; TDF
  поддерживает комментарии `//`, `/* ... */`). Секции можно опускать, если они
  не нужны; `[GAME]` обязательна (`SectionExist("GAME")`), иначе
  `ClientSetup` бросает `content_error("setup-script error")`.
- Числовые/булевы значения читаются `TdfParser`/`GetDef`/`GetTDef`.

## Поля `[GAME]`

### Сетевые/клиентские (`CClientSetup::LoadFromStartScript`)

| Поле | Смысл |
|---|---|
| `HostIP` | IP сервера (IPv4/IPv6; hostname не поддерживается по документации) |
| `HostPort` | Порт (default `HostPortDefault = 8452`) |
| `SourcePort` | Локальный порт (0 = авто; записывается в config overlay) |
| `MyPlayerName` | Имя локального игрока (пробелы заменяются на `_`) |
| `MyPasswd` | Пароль |
| `IsHost` | 1 — хост, 0 — клиент; отсутствие даёт warning «assuming client» |
| `AutohostIP` / `AutohostPort` | Адрес/порт autohost (config overlay) |
| `OnlyLocal` | Запрет сетевых сокетов (см. также CLI `--only-local`) |
| `ShowServerName` | Отображаемое имя сервера |
| `DemoFile` | Запуск реплея вместо матча |
| `SaveFile` | Запуск сохранения (`.ssf`/`.slsf`) |

### Игровые (`CGameSetup::Init`)

| Поле | Default | Смысл |
|---|---|---|
| `MapName` | — | Имя/версия карты (в т.ч. с `.smf`); пусто → `content_error("No map selected in startscript")` |
| `Gametype` | — | Имя/версия игры, rapid tag или имя архива |
| `GameID` | `""` | ID игры |
| `MapSeed` / `InitBlank` | `MapSeed=0` / `false` | Blank map generator: `InitBlank=true` или ненулевой legacy `MapSeed` |
| `FixedRNGSeed` | `0` | Seed synced RNG (0 = случайный) |
| `GameStartDelay` | `4` | Задержка старта после готовности всех, сек |
| `RecordDemo` | `1` | Запись реплея |
| `StartPosType` | `0` | 0 fixed, 1 random, 2 choose in game, 3 choose before game (clamp 0..3) |
| `MapHash` / `ModHash` | — | Используются в `DEDICATED`-сборке для сверки хешей |
| `MUTATOR0..N` | — | Список mutator-архивов (до пустого значения) |
| `NumPlayers`/`NumTeams`/`NumAllyTeams` | — | Необязательные проверки количества (только warning при расхождении) |
| `GAME\ModOptions\...` | см. ниже | Часть опций читается движком напрямую |

Источник: [`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L580-L680).

## Секции игроков, AI, команд, альянсов, ограничений

### `[PLAYERn]`

`Name` (обязателен, уникален), `Password`, `Spectator` (0/1), `Team` (номер
команды в скрипте; для спектатора после remap ставится 0), `IsFromDemo`,
`CountryCode`, `Rank`. Индексы `n` могут иметь пропуски — движок ремапит их в
плотные индексы (`playerRemap`), но `Team`/`TeamLeader`/`Host` должны
ссылаться на существующие номера.

### `[AIn]`

`ShortName` (обязателен; см. `--list-skirmish-ais`), `Team` (обязателен),
`Host` (обязателен, номер игрока), `Version`, `Name` (видимое имя; при
совпадении добавляется суффикс `_0`, `_1`...), `[OPTIONS]` —
произвольные key=value, передаваемые Skirmish AI.

### `[TEAMn]`

`TeamLeader` (игрок-лидер; для AI-команды — номер игрока/AI-хоста),
`AllyTeam` (номер allyteam), `RgbColor`, `Side`, `Handicap` (DEPRECATED,
используйте `Advantage`), `Advantage`, `IncomeMultiplier`, `StartPosX`/
`StartPosZ` (для `StartPosType=3`), `LuaAI`. Каждая команда должна принадлежать
одному `AllyTeam`.

### `[ALLYTEAMn]`

`NumAllies` и `Ally0..AllyK` (номера allyteam; отношения не обязательно
симметричны — движок читает только указанные), `StartRectTop/Left/Bottom/Right`
(0..1, для `StartPosType=2`). Каждая команда должна быть в ровно одном
allyteam; `allies` инициализируется в `LoadAllyTeams`.

### `[RESTRICT]`

В `[GAME]`: `NumRestrictions=N;`, затем в секции `[RESTRICT]` пары
`Unit0=...; Limit0=...;` и т.д.; `Limit=0` запрещает юнит, `>0` ограничивает
количество (`CGameSetup::LoadUnitRestrictions`).

### `[MODOPTIONS]` и `[MAPOPTIONS]`

- Читаются целиком в `spring::unordered_map<string,string>` и доступны Lua как
  `Spring.GetModOptions()`/`Spring.GetModOption(key)` и
  `Spring.GetMapOptions()`/`Spring.GetMapOption(key)`.
- Движок сам читает из `GAME\ModOptions`: `LuaGaia` (default 1),
  `LuaDevMode` (0), `NoHelperAIs` (0), `MaxUnits` (32000), `DisableMapDamage`
  (0), `GhostedBuildings` (1), `MaxSpeed` (20), `MinSpeed` (0.1),
  `FixedAllies` (1) ([`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L630-L650)).
- Остальные ключи — игра/карта; значения передаются строками (см.
  [modoptions.md](modoptions.md)).
- `MaxUnits` ограничивает сумму юнитов на команду (делится на число команд,
  clamped к `MAX_UNITS`) — см. [`TeamHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L40-L80).

## Пример: 2 игрока + наблюдатель

```ini
[GAME]
{
    MapName=MyTestMap;
    GameType=MyTestGame v1.0;
    IsHost=1;
    MyPlayerName=Host;
    HostPort=8452;
    SourcePort=0;
    StartPosType=0;
    GameStartDelay=4;
    RecordDemo=1;
    FixedRNGSeed=12345;

    [PLAYER0]
    {
        Name=Host;
        Password=secret;
        Spectator=0;
        Team=0;
        IsFromDemo=0;
        Rank=-1;
    }
    [PLAYER1]
    {
        Name=PlayerTwo;
        Password=secret2;
        Spectator=0;
        Team=1;
        IsFromDemo=0;
        Rank=-1;
    }
    [PLAYER2]
    {
        Name=Observer;
        Spectator=1;
        Team=0;
        IsFromDemo=0;
        Rank=-1;
    }

    [TEAM0]
    {
        TeamLeader=0;
        AllyTeam=0;
        RgbColor=0.9 0.2 0.2;
        Side=Arm;
        Advantage=0;
        IncomeMultiplier=1;
    }
    [TEAM1]
    {
        TeamLeader=1;
        AllyTeam=1;
        RgbColor=0.2 0.4 0.9;
        Side=Core;
        Advantage=0;
        IncomeMultiplier=1;
    }

    [ALLYTEAM0]
    {
        NumAllies=0;
        StartRectTop=0;
        StartRectLeft=0;
        StartRectBottom=0.5;
        StartRectRight=0.5;
    }
    [ALLYTEAM1]
    {
        NumAllies=0;
        StartRectTop=0;
        StartRectLeft=0.5;
        StartRectBottom=1;
        StartRectRight=1;
    }

    [MODOPTIONS]
    {
        MaxUnits=500;
        DisableMapDamage=0;
        GhostedBuildings=1;
        NoHelperAIs=0;
        LuaGaia=1;
        FixedAllies=1;
        MaxSpeed=3;
        MinSpeed=0.3;
        StartMetal=1000;
        StartEnergy=1000;
    }
}
```

Для второго клиента используйте тот же скрипт с `IsHost=0`, `HostIP=<ip
хоста>`, `MyPlayerName=PlayerTwo`, `MyPasswd=secret2` (клиенту не нужны
блоки `[PLAYERn]`/`[TEAMn]`, но их наличие обычно не мешает). Наблюдатель
может подключаться как `[PLAYER2]` с `Spectator=1`.

> Значения `StartMetal`/`StartEnergy` и прочие игровые опции интерпретируются
> игрой (если она их читает через `GetModOptions`), а не движком; движок
> хранит их как строки.

## Запуск

```bash
# Хост с окном
./spring /path/to/startscript.txt
# или коротко из --game/--map (минимальный скрипт)
./spring --game "MyTestGame v1.0" --map "MyTestMap"

# Headless-хост/симуляция
./spring-headless --isolation --isolation-dir /path/to/data startscript.txt

# Dedicated (только сеть, без симуляции)
./spring-dedicated /path/to/startscript.txt

# Клиент
./spring client-script.txt
```

Просмотр реплея: `spring demo.sdfz` (расширение из `DemoFileExtension`), для
локального/параллельного просмотра без сокетов — `--only-local`.

## Типичные ошибки

- Нет секции `[GAME]` → `ClientSetup: GAME-section missing...`,
  `content_error("setup-script error")`.
- `DEDICATED` без `IsHost=1` → ошибка `dedicated server needs "IsHost=1"`.
- Игрок ссылается на несуществующую команду/лидера/allyteam → `content_error`
  на этапе `Remap*`.
- Дубликат `Name` игрока → `content_error("Player ... already taken")`.
- Пустой `MapName` → `content_error("No map selected in startscript")`.
- Для `spring-headless` без start script/save/demo — сообщение о невозможности
  интерактивного режима.
- `HostIP` с hostname не поддерживается (используйте IP по документации).
- Значения `[MODOPTIONS]` приходят в Lua строками: `if opts.Foo then` может
  быть истинным даже для `"0"`; используйте `tonumber(...)` (см.
  [modoptions.md](modoptions.md)).

## Связанные разделы

- [modoptions.md](modoptions.md), [modinfo.md](modinfo.md),
  [modrules.md](modrules.md)
- [../file-formats/configuration.md](../file-formats/configuration.md)
- [../multiplayer/index.md](../multiplayer/index.md),
  [../multiplayer/protocol.md](../multiplayer/protocol.md)
- [../debugging/lua-errors.md](../debugging/lua-errors.md)

## Источники

`doc/site/content/articles/start-script-format.md` (`DOCUMENTED`),
`rts/Game/GameSetup.cpp`, `rts/Game/ClientSetup.cpp`, `rts/System/StartScriptGen.cpp`,
`rts/Game/PreGame.cpp`, `rts/System/SpringApp.cpp`, `rts/Sim/Misc/TeamHandler.cpp`.
