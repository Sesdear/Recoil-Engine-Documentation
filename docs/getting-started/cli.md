# Командная строка движка (`spring`)

Справка построена по выводу `./spring --help` официального бинарника
`2026.11.11` (`inventory/runtime/help.txt`) и исходнику
`rts/System/SpringApp.cpp` (строки 128–164, 180–208, 474–592, 619–750).
Флаги объявлены через gflags: принимаются формы `-flag` и `--flag`,
для boolean-флагов можно использовать `--flag=true/false` или `--noflag`
(стандартное поведение gflags). Использование:
`./spring [options] [path_to_script.txt or demo.sdfz]`.

> Источники: `rts/System/SpringApp.cpp` L128-L164, L200-L208;
> runtime `inventory/runtime/help.txt` (вывод `./spring --help`).
> `VERIFIED_RUNTIME` / `VERIFIED_SOURCE`.

## Основные флаги приложения

| Флаг | Тип (default) | Поведение |
|---|---|---|
| `--game <name>` | string (`""`) | Игра, которая будет немедленно загружена (вместе с `--map` запускает матч без меню). |
| `--map <name>` | string (`""`) | Карта, которая будет немедленно загружена. |
| `--menu <archive>` | string (`""`) | Lua-меню (архив), используемое движком. |
| `--isolation` | bool (`false`) | Ограничить сканер data-dir (games & maps) одним каталогом. |
| `--isolation-dir <path>` | string (`""`) | Каталог данных для режима изоляции (включает isolation). |
| `--write-dir <path>` | string (`""`) | Каталог, в который движок пишет (`infolog.txt`, кеш, скриншоты и т. д.). |
| `--config <file>` | string (`""`) | Эксклюзивный файл конфигурации. |
| `--safemode` | bool (`false`) | Отключает ряд вещей, известных проблемами на слабом/проблемном железе (включает `SafemodeConfigSource`). |
| `--background-window` | bool (`false`) | Аналог headless, но с рендерингом: окно открывается без фокуса и позади других окон, не сворачивается/не разворачивается/не уходит в fullscreen. |
| `--window` / `--fullscreen` | bool (`false`) | Запуск в оконном / полноэкранном режиме. |
| `--hidden` | bool (`false`) | Старт в фоне (свёрнуто, без кнопки в панели задач/без taskbar entry). |
| `--server <ip>` | string (`""`) | Задать listen IP сервера (также выставляется `hostIP` и `isHost = true`). |
| `--only-local` | bool (`false`) | Принудительный OnlyLocal: без слушающих сетевых сокетов; полезно для параллельного просмотра реплеев. |
| `--name <player>` | string (`""`) | Имя игрока (переопределяет конфиг `name`). |
| `--oldmenu` | bool (`false`) | Запустить старое меню. |
| `--nocolor` | bool (`false`) | Отключить цветной stdout (на Unix также влияет `SPRING_NOCOLOR`). |
| `--sync-version` | bool (`false`) | Вывести sync-версию и выйти (совместимо с `spring-dedicated --sync-version`). |
| `--calc-checksum <archive>` | string (`""`) | Посчитать checksum указанного архива и записать в кеш; **нельзя запускать параллельно**. |
| `--gen-fontconfig` | bool (`false`) | Сгенерировать базу fontconfig и выйти. |
| `--textureatlas` | bool (`false`) | Сбрасывать каждый финализированный texture atlas в `textureatlasN.tga`. |
| `--test-creg` | bool (`false`) | Тест полноты CREG-классов. |

> Источники: `rts/System/SpringApp.cpp` L128-L164, L474-L590;
> runtime `inventory/runtime/help.txt`. `VERIFIED_RUNTIME` / `VERIFIED_SOURCE`.

### Как связаны `--isolation`, `--write-dir`, `--config`

- `--isolation` / `--isolation-dir` вызывают `dataDirLocater.SetIsolationMode(true)`
  и меняют набор читаемых data-dir; поиск игр/карт ограничивается одним
  каталогом (`ParseCmdLine`, строки 488–494).
- `--write-dir` вызывает `dataDirLocater.SetWriteDir(...)` (строка 496–497);
  записываемый каталог также становится текущим рабочим (`chdir`), куда
  пишется `infolog.txt`.
- `--config` передаётся в `FileSystemInitializer::PreInitializeConfigHandler`
  как source конфигурации; описание `--help` называет его exclusive
  configuration file.
- Комбинация: `--isolation --isolation-dir /media/game --write-dir /tmp/saves`
  читает контент из `/media/game`, но пишет в `/tmp/saves`.

> Источники: `rts/System/SpringApp.cpp` L488-L500, L591;
> `rts/System/FileSystem/DataDirLocater.cpp` L391-L444, L491-L496;
> `rts/System/FileSystem/FileSystemInitializer.cpp` L37-L57.
> `VERIFIED_SOURCE`.

## Диагностические `--list-*`

Эти флаги печатают JSON/метаданные в stdout и завершают работу с кодом
успеха. Они не требуют карты или открытия окна (часть инициализирует
конфиг/лог и файловую систему).

| Флаг | Что выводит | Runtime-подтверждение |
|---|---|---|
| `--list-config-vars` | Метаданные config-переменных (имя, тип, default, описание, источник) | `inventory/engine-config.json`: 347 runtime-переменных; вывод в `inventory/runtime/configs.json` |
| `--list-def-tags` | Все теги определений (unitdef/weapondef/...) и метаданные | `inventory/runtime/weapondef-tags.json`; 182 тега WeaponDefs (см. `inventory/weapondefs.json`) |
| `--list-synced-commands` | Список synced-команд (`/give`, `/cheat`, ...) | `inventory/runtime/synced-commands.json`; 20 команд |
| `--list-unsynced-commands` | Список unsynced-команд (`/luaui`, `/luarules`, `/debug`, ...) | `inventory/runtime/unsynced-commands.json`; 195 команд |
| `--list-ai-interfaces` | Доступные AI Interfaces | `inventory/runtime/ai-interfaces.json` |
| `--list-skirmish-ais` | Доступные Skirmish AI | `inventory/runtime/skirmish-ais.json` (встроены `BARb`, `CampaignAI`, `CircuitAI`, `NullAI`) |
| `--list-ceg-classes` | Классы CEG-снарядов | В проверочном бинарнике **падает с segfault**; не используйте в автоматизации без проверки (`UNVERIFIED`/дефект) |

> Источники: `rts/System/SpringApp.cpp` L138-L145, L522-L575;
> runtime `inventory/runtime/help.txt`, `*.json`;
> `ENGINE_VERSION.md` (раздел о `--list-ceg-classes`).
> `VERIFIED_RUNTIME` (кроме `--list-ceg-classes` — зафиксирован сбой).

## Что происходит при разборе командной строки

1. `gflags::ParseCommandLineFlags(&argc, &argv, true)` разбирает флаги.
   `--help`/`--version` обрабатываются gflags и завершают процесс.
2. `ParseCmdLine`:
   - позиционный `argv[1]` сохраняется в `inputFile`;
   - при `--gen-fontconfig` генерируется fontconfig и выход;
   - при `--sync-version` печатается `SpringVersion::GetSync()` и выход;
   - `--list-*` / `--test-creg` / `--calc-checksum` выполняются и завершают
     процесс;
   - `--isolation`, `--isolation-dir`, `--write-dir` применяются к
     `DataDirLocater`;
   - `CGameSetup::forceOnlyLocal = FLAGS_onlyLocal`;
   - инициализируются конфиг и лог.
3. `Startup`:
   - создаётся `ClientSetup` (имя игрока, hostIP для `--server`);
   - если позиционного аргумента нет: при наличии `--game` и `--map`
     создаётся минимальный start-script; иначе загружается меню;
   - если аргумент — `spring://...` URL, demo/реплей, save (`.ssf`/`.slsf`)
     или start-script, выбирается соответствующая ветка.

> Источники: `rts/System/SpringApp.cpp` L203-L224, L474-L592, L619-L787.
> `VERIFIED_SOURCE`.

## Позиционный аргумент и форматы запуска

| Аргумент | Обработка |
|---|---|
| `<script.txt>` | Start-script (TDF-подобный текст, см. `start-script-format.md`); читается из VFS с `SPRING_VFS_PWD_ALL` (`StartScript`). |
| `demo.sdfz` / файл с demo-расширением | `LoadDemoFile`: просмотр реплея (с `clientSetup->myPlayerName += " (spec)"`). |
| `.ssf` / `.slsf` | `LoadSaveFile`: загрузка сохранения. |
| `spring://user:pass@host:port` | Подключение к серверу по URL (`ParseSpringUri`). |
| отсутствует | Меню или `--game`+`--map`. |

> Источники: `rts/System/SpringApp.cpp` L619-L787;
> `rts/System/LoadSave/DemoFileExtension.cpp`;
> `doc/site/content/articles/start-script-format.md` L1-L40.
> `VERIFIED_SOURCE` / `DOCUMENTED`.

## Примеры

```bash
# Локальный матч по имени игры и карты, изоляция и отдельный write-dir
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "RTS Starter 0.1.0" --map "Some Map 1.0"

# Просмотр реплея без сетевых сокетов
./spring --only-local --write-dir /tmp/replays /path/to/game.sdfz

# Headless-прогон (без окна)
./spring-headless --isolation --isolation-dir "$PWD" --write-dir /tmp/wd \
                  --game "RTS Starter 0.1.0" --map "Some Map 1.0"

# Неинтерактивная диагностика
./spring --list-config-vars > configs.json
./spring --list-synced-commands > synced-commands.json
./spring --sync-version
```

> Источники: `rts/System/SpringApp.cpp` L474-L787;
> `rts/System/StartScriptGen.cpp` L23-L60; runtime `--help`.
> `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`.

## Типичные ошибки

| Ошибка | Причина | Что сделать |
|---|---|---|
| `--game` без `--map` открывает меню/не стартует матч | Ветка немедленного запуска требует **оба** флага | Укажите `--map` или start-script |
| `--isolation` не находит игру | Каталог изоляции не содержит `games/`/`maps/` или не передан `--isolation-dir` | Проверьте путь и раскладку; без `--isolation-dir` используется каталог бинарника |
| `--calc-checksum` запущен параллельно | Флаг не рассчитан на параллельный запуск (описание help) | Запускайте последовательно/в отдельном кеше |
| `--background-window` не нужен, а окно без фокуса | Флаг специально создаёт фоновое окно для unattended-рендера | Уберите флаг или используйте `spring-headless` |
| `--only-local` ломает сетевое подключение | Режим запрещает listening-сокеты | Используйте только для реплеев/локальной симуляции |

> Источники: `rts/System/SpringApp.cpp` L133-L164, L488-L497, L704-L735;
> runtime `inventory/runtime/help.txt`. `VERIFIED_RUNTIME` / `VERIFIED_SOURCE`.

См. также: [first-steps.md](first-steps.md), [workflow.md](workflow.md),
[../installation/prebuilt.md](../installation/prebuilt.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/System/SpringApp.cpp L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128)
- [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
- [`rts/System/FileSystem/FileSystemInitializer.cpp L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L37)
- [`rts/System/LoadSave/DemoFileExtension.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp)
- [`doc/site/content/articles/start-script-format.md L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md#L1)
- [`rts/System/StartScriptGen.cpp L23`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/StartScriptGen.cpp#L23)
