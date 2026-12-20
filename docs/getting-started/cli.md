# Командная строка движка (`spring`)

Страница описывает флаги исполняемого файла `spring`, диагностические команды `--list-*`, форматы позиционного аргумента и разбор командной строки в Recoil `2026.11.11`. Используйте её, когда нужно запустить матч без меню, изолировать данные, посмотреть реплей или автоматизировать проверку.

Справка построена по выводу `./spring --help` официального бинарника `2026.11.11` (`inventory/runtime/help.txt`) и исходнику `rts/System/SpringApp.cpp` (строки 128–164, 180–208, 474–592, 619–750).

Флаги объявлены через gflags: принимаются формы `-flag` и `--flag`, для boolean-флагов можно использовать `--flag=true/false` или `--noflag` (стандартное поведение gflags). Использование:

```text
./spring [options] [path_to_script.txt or demo.sdfz]
```

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_RUNTIME` / `VERIFIED_SOURCE`; исключение — `--list-ceg-classes`, для которого зафиксирован сбой (`UNVERIFIED`/дефект).

## Быстрые примеры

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

`--game` и `--map` нужно указывать вместе: при пустом позиционном аргументе и наличии обоих флагов движок создаёт минимальный start-script и запускает матч без меню.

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

### Как связаны `--isolation`, `--write-dir`, `--config`

- `--isolation` / `--isolation-dir` вызывают `dataDirLocater.SetIsolationMode(true)` и меняют набор читаемых data-dir; поиск игр/карт ограничивается одним каталогом.
- `--write-dir` вызывает `dataDirLocater.SetWriteDir(...)`; записываемый каталог также становится текущим рабочим (`chdir`), куда пишется `infolog.txt`.
- `--config` передаётся в `FileSystemInitializer::PreInitializeConfigHandler` как source конфигурации; описание `--help` называет его exclusive configuration file.
- Комбинация: `--isolation --isolation-dir /media/game --write-dir /tmp/saves` читает контент из `/media/game`, но пишет в `/tmp/saves`.

Эти три параметра решают разные задачи и часто используются вместе. `--isolation` ограничивает **чтение** игр и карт, `--write-dir` задаёт **запись** логов, кеша и настроек, `--config` подменяет файл конфигурации.

## Диагностические `--list-*`

Эти флаги печатают JSON/метаданные в stdout и завершают работу с кодом успеха. Они не требуют карты или открытия окна (часть инициализирует конфиг/лог и файловую систему).

| Флаг | Что выводит | Runtime-подтверждение |
|---|---|---|
| `--list-config-vars` | Метаданные config-переменных (имя, тип, default, описание, источник) | `inventory/engine-config.json`: 347 runtime-переменных; вывод в `inventory/runtime/configs.json` |
| `--list-def-tags` | Все теги определений (unitdef/weapondef/...) и метаданные | `inventory/runtime/weapondef-tags.json`; 182 тега WeaponDefs (см. `inventory/weapondefs.json`) |
| `--list-synced-commands` | Список synced-команд (`/give`, `/cheat`, ...) | `inventory/runtime/synced-commands.json`; 20 команд |
| `--list-unsynced-commands` | Список unsynced-команд (`/luaui`, `/luarules`, `/debug`, ...) | `inventory/runtime/unsynced-commands.json`; 195 команд |
| `--list-ai-interfaces` | Доступные AI Interfaces | `inventory/runtime/ai-interfaces.json` |
| `--list-skirmish-ais` | Доступные Skirmish AI | `inventory/runtime/skirmish-ais.json` (встроены `BARb`, `CampaignAI`, `CircuitAI`, `NullAI`) |
| `--list-ceg-classes` | Классы CEG-снарядов | В проверочном бинарнике **падает с segfault**; не используйте в автоматизации без проверки (`UNVERIFIED`/дефект) |

## Позиционный аргумент и форматы запуска

| Аргумент | Обработка |
|---|---|
| `<script.txt>` | Start-script (TDF-подобный текст, см. `start-script-format.md`); читается из VFS с `SPRING_VFS_PWD_ALL` (`StartScript`). |
| `demo.sdfz` / файл с demo-расширением | `LoadDemoFile`: просмотр реплея (с `clientSetup->myPlayerName += " (spec)"`). |
| `.ssf` / `.slsf` | `LoadSaveFile`: загрузка сохранения. |
| `spring://user:pass@host:port` | Подключение к серверу по URL (`ParseSpringUri`). |
| отсутствует | Меню или `--game` + `--map`. |

## Как движок разбирает командную строку

1. `gflags::ParseCommandLineFlags(&argc, &argv, true)` разбирает флаги. `--help`/`--version` обрабатываются gflags и завершают процесс.
2. `ParseCmdLine`:
    - позиционный `argv[1]` сохраняется в `inputFile`;
    - при `--gen-fontconfig` генерируется fontconfig и выход;
    - при `--sync-version` печатается `SpringVersion::GetSync()` и выход;
    - `--list-*` / `--test-creg` / `--calc-checksum` выполняются и завершают процесс;
    - `--isolation`, `--isolation-dir`, `--write-dir` применяются к `DataDirLocater`;
    - `CGameSetup::forceOnlyLocal = FLAGS_onlyLocal`;
    - инициализируются конфиг и лог.
3. `Startup`:
    - создаётся `ClientSetup` (имя игрока, hostIP для `--server`);
    - если позиционного аргумента нет: при наличии `--game` и `--map` создаётся минимальный start-script; иначе загружается меню;
    - если аргумент — `spring://...` URL, demo/реплей, save (`.ssf`/`.slsf`) или start-script, выбирается соответствующая ветка.

??? note "Внутреннее устройство движка (C++)"
    Детали разбора и привязка к строкам `SpringApp.cpp`:

    - Флаги объявлены через gflags; описание help соответствует `rts/System/SpringApp.cpp` L128–L164.
    - `ParseCmdLine`: проверка позиционного аргумента и ранние выходы `--gen-fontconfig`/`--sync-version`/`--list-*`/`--calc-checksum` — L203–L224, L474–L592.
    - Применение изоляции и `--write-dir`: `ParseCmdLine` L488–L497; `dataDirLocater.SetIsolationMode(true)` меняет набор читаемых data-dir.
    - `--write-dir`: `dataDirLocater.SetWriteDir(...)` и последующий `chdir` в write-dir; `infolog.txt` создаётся в текущем каталоге.
    - `--config`: передаётся в `FileSystemInitializer::PreInitializeConfigHandler` как source конфигурации; описание `--help` называет его exclusive configuration file.
    - `Startup`: `ClientSetup`, ветка меню/`--game`+`--map`, позиционные форматы — L619–L787.
    - `--server`: `clientSetup->hostIP` и `isHost = true`.
    - Runtime-подтверждение `--list-*` и `--help`: `inventory/runtime/help.txt` и JSON-снимки `inventory/runtime/*.json`.
    - `--list-ceg-classes`: сбой зафиксирован в `ENGINE_VERSION.md` (раздел о `--list-ceg-classes`), статус `UNVERIFIED`/дефект.

## Проверка окружения

Команды, не требующие карты или окна:

```bash
./spring --version
./spring --help
./spring --list-config-vars | head
./spring --list-def-tags | head
./spring --list-synced-commands | head
./spring --list-unsynced-commands | head
./spring --sync-version
```

Ожидаемо `spring --version` выводит строку с версией `2026.11.11`, а `--list-*` печатают метаданные и завершаются с кодом успеха (кроме известного дефекта `--list-ceg-classes`). Для проверки синхронизации версий между клиентом и dedicated используйте `--sync-version`.

## Типичные ошибки

| Ошибка | Причина | Что сделать |
|---|---|---|
| `--game` без `--map` открывает меню/не стартует матч | Ветка немедленного запуска требует **оба** флага | Укажите `--map` или start-script |
| `--isolation` не находит игру | Каталог изоляции не содержит `games/`/`maps/` или не передан `--isolation-dir` | Проверьте путь и раскладку; без `--isolation-dir` используется каталог бинарника |
| `--calc-checksum` запущен параллельно | Флаг не рассчитан на параллельный запуск (описание help) | Запускайте последовательно/в отдельном кеше |
| `--background-window` не нужен, а окно без фокуса | Флаг специально создаёт фоновое окно для unattended-рендера | Уберите флаг или используйте `spring-headless` |
| `--only-local` ломает сетевое подключение | Режим запрещает listening-сокеты | Используйте только для реплеев/локальной симуляции |

## Технические подробности

??? info "Источники и проверка достоверности"
    - `VERIFIED_RUNTIME` / `VERIFIED_SOURCE` для флагов, таблиц и разбора CLI; `UNVERIFIED`/дефект для `--list-ceg-classes`.
    - Источники: `rts/System/SpringApp.cpp` L128–L164, L180–L208, L474–L592, L619–L787; `rts/System/FileSystem/DataDirLocater.cpp` L391–L444, L491–L496; `rts/System/FileSystem/FileSystemInitializer.cpp` L37–L57; `rts/System/StartScriptGen.cpp` L23–L60; `rts/System/LoadSave/DemoFileExtension.cpp`; `doc/site/content/articles/start-script-format.md` L1–L40; runtime `inventory/runtime/help.txt` и `*.json`; `ENGINE_VERSION.md`.
    - Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/System/SpringApp.cpp L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128)
    - [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
    - [`rts/System/FileSystem/FileSystemInitializer.cpp L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileSystemInitializer.cpp#L37)
    - [`rts/System/LoadSave/DemoFileExtension.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp)
    - [`doc/site/content/articles/start-script-format.md L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md#L1)
    - [`rts/System/StartScriptGen.cpp L23`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/StartScriptGen.cpp#L23)

## Связанные материалы

- [Первые шаги: установка движка](first-steps.md)
- [Рабочий цикл и отладка](workflow.md)
- [Готовые сборки (GitHub Releases)](../installation/prebuilt.md)
- [Справочник первого запуска и каталогов данных](launch-reference.md)
- [Настройка редактора и отладка](editor-setup.md)
- [Start script (TDF)](../configuration/start-scripts.md)

## Следующий шаг

Настройте редактор и отладку, чтобы проверять Lua и C++ код: переходите к [настройке редактора](editor-setup.md).

<div class="lesson-nav" markdown>

[← К началу раздела](index.md){ .md-button }

[Далее: Настройка редактора →](editor-setup.md){ .md-button .md-button--primary .lesson-next }

</div>
