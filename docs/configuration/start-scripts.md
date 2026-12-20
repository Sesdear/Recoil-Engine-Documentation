# Start script (TDF)

Start script — текстовый файл в формате TDF, который описывает матч: карту,
игру, игроков, команды, альянсы, AI, ограничения и опции. Эта страница
описывает формат и поля для Recoil Engine `2026.11.11`; материал основан на
`doc/site/content/articles/start-script-format.md`, `CGameSetup::Init`,
`CClientSetup::LoadFromStartScript` и `TdfParser`.

## Что это такое

Start script (обычно `script.txt`) — обычный текстовый файл с секциями в
фигурных скобках:

```ini
[GAME]
{
    MapName=MyTestMap;
    GameType=MyTestGame v1.0;
    IsHost=1;
    MyPlayerName=Host;
}
```

В нём нет исполняемого кода: это данные, которые движок читает через
`TdfParser` (под капотом — `gamedata/parse_tdf.lua`). Имена ключей и секций
регистронезависимы (`keyFilter = string.lower`), значения отделяются точкой с
запятой, допускаются комментарии `//` и `/* ... */`.

## Зачем это нужно

Start script нужен, чтобы запустить конкретный матч или подключиться к нему:

- хост запускает матч с картой, игрой, игроками/командами и опциями;
- клиент получает/указывает тот же скрипт с `IsHost=0` и `HostIP`;
- `spring-headless` и `spring-dedicated` не имеют интерактивного меню и
  запускаются по start script;
- реплей и сохранение содержат/используют start script для восстановления
  матча.

Для быстрого локального запуска можно не писать файл вручную, а указать
`--game` и `--map` — движок сгенерирует минимальный скрипт
(`StartScriptGen::CreateMinimalSetup`).

## Как передаётся скрипт

- `spring <path_to_script.txt>` — читается `SpringApp::StartScript` через
  `CFileHandler(script, SPRING_VFS_PWD_ALL)`; при ошибке — `content_error`
  (`Setup-script does not exist...` / `Invalid script file`).
- `spring --game <game> --map <map>` — движок генерирует минимальный скрипт
  (`StartScriptGen::CreateMinimalSetup`): `[GAME]` с `Mapname`, `Gametype`,
  `IsHost=1`, `MyPlayerName`, `[PLAYER0]`/`[TEAM0]`/`[ALLYTEAM0]`,
  `[MODOPTIONS] MinimalSetup=1`.
- Хост, получивший скрипт по сети (`LoadReceivedScript(script, isHost=true)`),
  сохраняет его в `_script.txt` (в writable data-dir, для отладки).
  Реплеи/сохранения также содержат/запускают скрипт.
- Для `spring-headless` интерактивное меню недоступно — нужен start script,
  save или demo (`LoadSpringMenu` выдаёт ошибку). Для `spring-dedicated`
  требуется `IsHost=1`, иначе `ClientSetup` завершает работу с ошибкой.

Источники:
[`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L603-L760),
[`StartScriptGen.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/StartScriptGen.cpp#L24-L60),
[`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L79-L100),
[`ClientSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L39-L80).

## Формат TDF

- Секции: `[GAME]`, вложенные `[PLAYER0]`, `[AI0]`, `[TEAM0]`, `[ALLYTEAM0]`,
  а также `[RESTRICT]`, `[MODOPTIONS]`, `[MAPOPTIONS]` **внутри** `[GAME]`.
  Пути в коде выглядят как `GAME\PLAYER0`, `GAME\MODOPTIONS`,
  `GAME\RESTRICT`, поэтому если вынести `[MODOPTIONS]` за пределы фигурных
  скобок `[GAME]`, движок её не увидит.
- Параметры: `Key=Value;`. Ключи регистронезависимы; значения можно брать в
  кавычки (`"..."`). Комментарии: `//` до конца строки и `/* ... */`.
- Секции можно опускать, если они не нужны; `[GAME]` обязательна
  (`SectionExist("GAME")`), иначе `ClientSetup` бросает
  `content_error("setup-script error")`.
- Числовые/булевы значения читаются `TdfParser`/`GetDef`/`GetTDef`.

## Поля `[GAME]`

### Сетевые/клиентские (`CClientSetup::LoadFromStartScript`)

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `HostIP` | string | `HostIPDefault` (`localhost` по умолчанию в конфиге) | IP сервера (IPv4/IPv6; hostname не поддерживается по документации формата) | `127.0.0.1` |
| `HostPort` | int | `HostPortDefault = 8452` | Порт сервера | `8452` |
| `SourcePort` | int | `0` (авто; записывается в config overlay) | Локальный порт | `0` |
| `MyPlayerName` | string | — | Имя локального игрока (пробелы заменяются на `_`) | `Host` |
| `MyPasswd` | string | `""` | Пароль локального клиента | `secret` |
| `IsHost` | bool/int | нет (warning «assuming this is a client») | `1` — хост, `0` — клиент | `1` |
| `AutohostIP` / `AutohostPort` | string | — (config overlay) | Адрес/порт autohost | `127.0.0.1` |
| `OnlyLocal` | bool | из `onlyLocal` метаданных архива; CLI `--only-local` также включает | Запрет сетевых сокетов | `1` |
| `ShowServerName` | string | `""` | Отображаемое имя сервера | `My Server` |
| `DemoFile` | string | `""` | Запуск реплея вместо матча | `demo.sdfz` |
| `SaveFile` | string | `""` | Запуск сохранения (`.ssf`/`.slsf`) | `save.ssf` |

### Игровые (`CGameSetup::Init`)

| Параметр | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|
| `MapName` | string | — | Имя/версия карты (в т.ч. с `.smf`); пусто → `content_error("No map selected in startscript")` | `MyTestMap` |
| `Gametype` | string | — | Имя/версия игры, rapid tag или имя архива | `MyTestGame v1.0` |
| `GameID` | string | `""` | ID игры | — |
| `MapSeed` / `InitBlank` | int / bool | `MapSeed=0` / `InitBlank=false` | Blank map generator: `InitBlank=true` или ненулевой legacy `MapSeed` | `InitBlank=1` |
| `FixedRNGSeed` | unsigned | `0` | Seed synced RNG (`0` = случайный) | `12345` |
| `GameStartDelay` | unsigned | `4` | Задержка старта после готовности всех, сек | `4` |
| `RecordDemo` | bool/int | `1` | Запись реплея (`0` отключает) | `1` |
| `StartPosType` | int | `0` | `0` fixed, `1` random, `2` choose in game, `3` choose before game (clamp 0..3) | `0` |
| `MapHash` / `ModHash` | string | — | Используются в `DEDICATED`-сборке для сверки хешей | — |
| `MUTATOR0..N` | string | — | Список mutator-архивов (до пустого значения) | — |
| `NumPlayers`/`NumTeams`/`NumAllyTeams` | int | — | Необязательные проверки количества (только warning при расхождении) | `2` |
| `GAME\ModOptions\...` | — | см. ниже | Часть опций читается движком напрямую | `MaxUnits=500` |

Источник:
[`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L580-L680).

## Секции игроков, AI, команд, альянсов и ограничений

### `[PLAYERn]`

| Поле | Назначение / примечание |
|---|---|
| `Name` | Обязателен, должен быть уникальным (иначе `content_error` про уже занятое имя) |
| `Team` | Номер команды в скрипте; для спектатора после remap ставится `0` |
| `Spectator` | `0`/`1` |
| `IsFromDemo` | `0`/`1` |
| `CountryCode` | Код страны (`nl`/`de`/`it` и т.п.) |
| `Rank` | Ранг игрока (например, `-1`) |
| `Password` | Поле из документации формата; в pinned commit `PlayerBase::SetValue` не разбирает его отдельно и не проверяет — значение попадает в `customValues` игрока. Для локального клиента используется `MyPasswd` в `[GAME]` |

Индексы `n` могут иметь пропуски — движок ремапит их в плотные индексы
(`playerRemap`), но `Team`/`TeamLeader`/`Host` должны ссылаться на
существующие номера.

### `[AIn]`

| Поле | Обязательность | Назначение |
|---|---|---|
| `ShortName` | обязателен | ShortName Skirmish AI или имя Lua AI (см. `spring --list-skirmish-ais`) |
| `Team` | обязателен | Номер команды |
| `Host` | обязателен | Номер игрока-хоста AI |
| `Version` | нет | Версия AI |
| `Name` | нет | Видимое имя (по умолчанию `ShortName`); при совпадении добавляется суффикс `_0`, `_1`... |
| `[OPTIONS]` | нет | Произвольные `key=value`, передаваемые Skirmish AI |

### `[TEAMn]`

| Поле | Назначение |
|---|---|
| `TeamLeader` | Игрок-лидер; для AI-команды — номер игрока/AI-хоста |
| `AllyTeam` | Номер allyteam (должен существовать) |
| `RgbColor` | Цвет команды `r g b` в диапазоне `[0-1]` |
| `Side` | Сторона (`Arm`, `Core` и т.п.) |
| `Handicap` | DEPRECATED; используйте `Advantage` |
| `Advantage` | Множитель преимущества |
| `IncomeMultiplier` | Множитель дохода ресурсов |
| `StartPosX` / `StartPosZ` | Стартовая позиция для `StartPosType=3` |
| `LuaAI` | Имя Lua AI, управляющего командой |

Каждая команда должна принадлежать одному `AllyTeam`.

### `[ALLYTEAMn]`

| Поле | Назначение |
|---|---|
| `NumAllies` | Количество следующих полей `Ally0..AllyK` |
| `Ally0..AllyK` | Номера allyteam-союзников; отношения не обязательно симметричны — движок читает только указанные |
| `StartRectTop` / `StartRectLeft` / `StartRectBottom` / `StartRectRight` | Прямоугольник стартовой зоны `0..1` для `StartPosType=2` |

Каждая команда должна быть ровно в одном allyteam; `allies` инициализируется
в `LoadAllyTeams`.

### `[RESTRICT]`

`[RESTRICT]` — подсекция `[GAME]`. В `[GAME]` задаётся `NumRestrictions=N;`,
затем в `[RESTRICT]` идут пары `Unit0=...; Limit0=...;` и т.д.:

- `Limit=0` запрещает юнит;
- `Limit>0` ограничивает его количество (`CGameSetup::LoadUnitRestrictions`).

### `[MODOPTIONS]` и `[MAPOPTIONS]`

- Читаются целиком в `spring::unordered_map<string,string>` и доступны Lua как
  `Spring.GetModOptions()`/`Spring.GetModOption(key)` и
  `Spring.GetMapOptions()`/`Spring.GetMapOption(key)`.
- Движок сам читает из `GAME\ModOptions`: `LuaGaia` (default `1`),
  `LuaDevMode` (`0`), `NoHelperAIs` (`0`), `MaxUnits` (`32000`),
  `DisableMapDamage` (`0`), `GhostedBuildings` (`1`), `MaxSpeed` (`20`),
  `MinSpeed` (`0.1`), `FixedAllies` (`1`)
  ([`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L630-L650)).
- Остальные ключи — игра/карта; значения передаются строками (см.
  [modoptions.md](modoptions.md)).
- `MaxUnits` ограничивает число юнитов на команду (делится на число команд с
  учётом Gaia и ограничивается `MAX_UNITS`) — см.
  [`TeamHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L40-L80).

## Практическая реализация: пример 2 игрока + наблюдатель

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
> хранит их как строки. Поля `Password` в `[PLAYERn]` сохранены для
> совместимости с документацией формата, но сам движок их не проверяет.

### Запуск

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

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `ClientSetup: GAME-section missing...`, `content_error("setup-script error")` | Нет секции `[GAME]` (или неверная структура TDF) | Добавьте `[GAME] { ... }`; проверьте закрывающие скобки и `;` после значений |
| `[MODOPTIONS]`/`[MAPOPTIONS]`/`[RESTRICT]` игнорируются | Секции вынесены за пределы `[GAME]`; движок ищет `GAME\MODOPTIONS` и т.п. | Вложите секции внутрь блока `[GAME]` |
| `DEDICATED` без `IsHost=1` → `dedicated server needs "IsHost=1"` | Для `spring-dedicated` обязателен `IsHost=1` | Установите `IsHost=1` в `[GAME]` |
| `GameSetup: Player N has name ... which is already taken` | Дубликат `Name` игрока/AI/наблюдателя | Сделайте имена уникальными |
| `content_error` на этапе `Remap*` | Игрок ссылается на несуществующую команду/лидера/allyteam, AI — на несуществующий Host/Team | Проверьте номера `Team`, `TeamLeader`, `AllyTeam`, `Host` и наличие соответствующих секций |
| `content_error("No map selected in startscript")` | Пустой или отсутствующий `MapName` | Укажите имя карты в `[GAME]` |
| `spring-headless` пишет о невозможности интерактивного режима | Нет start script/save/demo | Передайте файл аргументом |
| Не удаётся подключиться по hostname | Документация формата допускает IP-адреса, но не hostname | Используйте IPv4/IPv6-адрес |
| `if opts.Foo then` истинно при `Foo=0` | `[MODOPTIONS]` передаются в Lua строками | Используйте `tonumber(...) == 1` ([modoptions.md](modoptions.md)) |
| `Password` в `[PLAYERn]` не ограничивает подключение | Движок не проверяет это поле (`PlayerBase::SetValue` кладёт его в `customValues`) | Аутентификацию выполняйте в лобби/сетевом слое; локальный клиент задаёт `MyPasswd` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    `TdfParser` преобразует файл в таблицу секций через
    `gamedata/parse_tdf.lua`: ключи и имена секций приводятся к нижнему
    регистру, значения разбираются с точкой с запятой, поддерживаются
    комментарии `//` и `/* ... */`. Обращение к полям идёт по пути вида
    `GAME\TEAM0\TeamLeader`.

    `SpringApp::Startup` определяет тип входного файла (реплей, сохранение
    `.ssf`/`.slsf` или start script) и вызывает `StartScript`. `ClientSetup`
    читает сетевые поля `GAME\HostIP`, `GAME\HostPort`, `GAME\ShowServerName`,
    `GAME\MyPlayerName`, `GAME\MyPasswd`, `GAME\IsHost`,
    `GAME\SourcePort`/`AutohostIP`/`AutohostPort` (через config overlay),
    `GAME\SaveFile`, `GAME\DemoFile`. `CGameSetup::Init` читает игровые поля,
    ремапит индексы игроков/команд/альянсов и проверяет ссылки.

    `PlayerBase::SetValue` распознаёт `team`, `name`, `rank`, `countrycode`,
    `spectator`, `isfromdemo`; остальные ключи, включая `Password`,
    складываются в `customValues`. `TeamBase::SetValue` читает `handicap`,
    `advantage`, `incomemultiplier`, `teamleader`, `side`, `allyteam`,
    `rgbcolor`, `startposx`, `startposz`; `AllyTeam::SetValue` — `startrect*`.

??? info "Источники и проверка достоверности"
    - `doc/site/content/articles/start-script-format.md` — `DOCUMENTED`
    - `rts/Game/GameSetup.cpp`, `rts/Game/ClientSetup.cpp`,
      `rts/System/StartScriptGen.cpp`, `rts/Game/PreGame.cpp`,
      `rts/System/SpringApp.cpp`, `rts/Sim/Misc/TeamHandler.cpp`,
      `rts/Game/Players/PlayerBase.cpp`, `rts/Sim/Misc/TeamBase.cpp`,
      `rts/Sim/Misc/AllyTeam.cpp`, `rts/System/TdfParser.cpp`,
      `cont/base/springcontent/gamedata/parse_tdf.lua` — `VERIFIED_SOURCE`
    - Факт отсутствия проверки `Password` в `PlayerBase` и принудительное
      вложение `[MODOPTIONS]`/`[RESTRICT]` в `[GAME]` подтверждены по
      исходникам pinned commit.

## Связанные материалы

- [modoptions.md](modoptions.md), [modinfo.md](modinfo.md),
  [modrules.md](modrules.md)
- [../file-formats/configuration.md](../file-formats/configuration.md)
- [../multiplayer/index.md](../multiplayer/index.md),
  [../multiplayer/protocol.md](../multiplayer/protocol.md)
- [../debugging/lua-errors.md](../debugging/lua-errors.md)
