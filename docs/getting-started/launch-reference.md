# Справочник первого запуска и каталогов данных

Подробности для диагностики и нестандартных установок: что лежит в релизе, где движок ищет игры, карты, конфигурацию и `infolog.txt`, как работают изоляция и `--write-dir`. Если вы впервые открыли Recoil, начните с [пошагового курса](first-steps.md).

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` / `VERIFIED_RUNTIME` / `DOCUMENTED`; сбой `--list-ceg-classes` зафиксирован отдельно.

## Быстрый запуск

### Вариант А: игра и карта указаны явно

```bash
./spring --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
```

`--game` и `--map` используются вместе: `SpringApp::Startup` при пустом позиционном аргументе и наличии обоих флагов создаёт минимальный start-script через `StartScriptGen::CreateMinimalSetup` и запускает матч без меню. Имя игры — это `<name> <version>` из `modinfo.lua` (например, `"Minimal Recoil Game 0.1.0"`), имя карты — отображаемое имя карты из `mapinfo.lua`.

### Вариант Б: запуск без аргументов

`./spring` без `--game`/`--map` открывает меню (`LuaMenu`, если доступно меню, иначе старый `SelectMenu` или `defaultstartscript.txt`). В headless-бинарнике интерактивное меню недоступно — нужен start-script, save/demo или `--game` + `--map` (иначе будет ошибка).

### Вариант В: start-script или реплей

Позиционный аргумент `./spring <script.txt|demo.sdfz>` интерпретируется как start-script, демо/реплей (`.sdfz`/демо-расширение), save-файл (`.ssf`/`.slsf`) или `spring://` URL. Подробнее см. [cli.md](cli.md).

## Что лежит в установке

Официальный релиз `2026.11.11` для Linux (и аналогично Windows) после распаковки `.7z` содержит переносимую установку (`INSTALL_PORTABLE=ON` по умолчанию в CMake). В корне установки находятся:

```text
recoil-install/
├── spring                     # основной бинарник (окно, OpenGL, звук, UI)
├── spring-headless            # симуляция без рендера/звука
├── spring-dedicated           # ретрансляция сетевого трафика без симуляции
├── pr-downloader              # загрузчик контента Rapid
├── libunitsync.so             # библиотека для лобби/сканеров (на Windows — .dll)
├── springsettings.cfg         # конфиг в portable-режиме (создаётся CMake)
├── base/                      # basecontent: springcontent.sdz, maphelper.sdz, ...
├── games/                     # игры: .sd7/.sdz/.sdd
├── maps/                      # карты: .sd7/.sdz/.sdd
├── AI/                        # интерфейсы и Skirmish AI
├── LuaUI/                     # базовые LuaUI-файлы/шрифты/иконки
├── examples/Widgets/          # примеры виджетов
├── doc/                       # документация/лицензии
└── files.md5.gz               # контрольные суммы файлов (если есть в архиве)
```

`spring --version` в проверочном бинарнике вернул `spring version 2026.11.11`, а `spring-headless --version` — `spring-headless version 2026.11.11 (Headless)`. Список флагов обоих бинарников совпадает в основной части (`inventory/runtime/help.txt`).

## Где движок ищет данные (DataDirLocater)

Порядок построения списка каталогов данных (`DataDirLocater::LocateDataDirs`):

1. **Уровень 1 — явно заданный записываемый каталог**: `--write-dir <path>` (`FLAGS_write_dir`), затем переменная окружения `SPRING_WRITEDIR`.
2. **Уровень 2**:
    - в **режиме изоляции** (`--isolation`, `--isolation-dir`, `SPRING_ISOLATED`, либо файл `isolated.txt` рядом с бинарником) — только указанный каталог (или каталог бинарника);
    - иначе: portable-режим (если бинарник и `libunitsync` лежат рядом, рядом есть `springsettings.cfg`, и каталог доступен на запись), затем домашние каталоги и системные `datadir`.
3. **Уровень 3 — дополнительные источники**: `SPRING_DATADIR`, переменная `SpringData` из конфига.

Первый доступный для записи каталог становится **write dir**; движок делает `chdir` в него (`ChangeCwdToWriteDir`), поэтому `infolog.txt` и относительные пути создаются там.

### Домашние каталоги (без изоляции)

- **Linux**: `${XDG_CONFIG_HOME:-~/.config}/spring` и `~/.spring`; также читается `/etc/spring/datadir` и `SPRING_DATADIR`/`SpringData`.
- **Windows**: `%USERPROFILE%\Documents\My Games\Spring`, `%USERPROFILE%\Documents\Spring`, `%ProgramData%\Spring`.
- **Portable**: каталог рядом с бинарником, если выполнены условия выше (в проверочном runtime-каталоге `libunitsync.so` и `springsettings.cfg` лежат рядом, поэтому он квалифицируется как portable data dir).

## Изоляция, запись и конфигурация

```bash
# Изолированный запуск: читать контент только из /media/game, писать в /tmp/wd
./spring --isolation --isolation-dir /media/game --write-dir /tmp/wd
```

- `--isolation` / `--isolation-dir` ограничивают **поиск** игр и карт.
- `--write-dir` задаёт **куда писать** (логи, кеш, скриншоты, сохранения).
- Эти параметры решают разные задачи, поэтому их можно использовать вместе.
- Без `--write-dir` в обычном режиме используется первый доступный для записи домашний/системный каталог; если такого нет, движок выбрасывает `content_error` с подсказкой (`DataDirLocater::Check`).

### Файлы конфигурации

`ConfigLocater` ищет в write dir и дополнительных data dir:

- `springsettings.cfg` (основной файл; в portable-установке — рядом с бинарником);
- `springsettings-<version>.cfg` (версионный override);
- на Unix дополнительно `springrc` / `.springrc` (более низкий приоритет, чем `springsettings.cfg`).

Флаг `--config <file>` задаёт **exclusive configuration file** (см. `--help` и `SpringApp.cpp` L149). `--safemode` включает источник `SafemodeConfigSource` с «безопасными» значениями ряда настроек.

`infolog.txt` создаётся в текущем рабочем каталоге после `ChangeCwdToWriteDir` (`CLogOutput` устанавливает имя `infolog.txt`); ищите его в **write dir**. В проверочном runtime-каталоге уже присутствует `infolog.txt`, что подтверждает расположение.

## Карты и контент

- Карта обязательна для матча. Карты кладутся в `maps/` (или указываются лобби/start-script); игры — в `games/`.
- Для разработки используйте каталог-архив `.sdd` (обычная папка с суффиксом `.sdd`) — изменения подхватываются без упаковки. Базовая структура: `games/MyGame.sdd/{modinfo.lua, LuaRules/, LuaUI/, gamedata/, ...}`.
- Если нет карты, движок не сможет запустить матч; примеры в этом репозитории не включают карты.

## Проверка окружения без матча

Полезные команды, не требующие карты/окна:

```bash
./spring --version
./spring --help
./spring --list-config-vars | head
./spring --list-def-tags | head
./spring --list-synced-commands | head
./spring --list-unsynced-commands | head
./spring --sync-version
```

В проверочном бинарнике `--version` выводит `spring version 2026.11.11`; в `inventory/runtime/` сохранены снимки вывода `--list-*`. Команда `--list-ceg-classes` в этом бинарнике, согласно `ENGINE_VERSION.md`, завершается segfault — учитывайте это при автоматизации.

## Типичные ошибки первого запуска

| Симптом | Причина | Решение |
|---|---|---|
| «Not a single writable data directory found!» | Нет доступного для записи каталога данных | Запустите из записываемого каталога, укажите `--write-dir`, `SPRING_WRITEDIR`, `SpringData=` в конфиге или `isolated.txt` |
| Игра не находится | Неверный каталог/имя архива или нет `modinfo.lua` с `name`/`modtype` | Проверьте `games/`, `modinfo.lua`, режим `--isolation`; см. `ArchiveScanner.cpp` L74-L87, L221-L247 |
| Карта не находится | Нет карты в `maps/` или неверное имя | Добавьте карту, проверьте `--map`; см. `first-steps-with-the-engine.md` L272-L286 |
| Нет `infolog.txt` рядом с бинарником | Текущий каталог изменён на write dir | Ищите `infolog.txt` в write dir (`--write-dir` / portable / `~/.spring` и т. п.) |
| Headless не открывает меню | Интерактивный режим недоступен | Укажите `--game` + `--map`, start-script, demo или save |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Привязка источников к разделам:

    - **Что лежит в установке** — `CMakeLists.txt` L127–L145, L711–L716 (portable install dirs); `rts/builds/legacy/CMakeLists.txt`, `rts/builds/headless/CMakeLists.txt`, `rts/builds/dedicated/CMakeLists.txt`; `docker-build-v2/scripts/package.sh` L8–L26; runtime-каталог `/tmp/opencode/engine-bin`; `inventory/runtime/help.txt`, `version.txt`, `headless-version.txt`. `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`.
    - **Домашние каталоги (без изоляции)** — `rts/System/FileSystem/DataDirLocater.cpp` L107–L127 (env `SPRING_ISOLATED`/`isolated.txt`), L290–L356 (HomeDirs/ShareDirs), L391–L444 (приоритет уровней), L491–L545 (`ChangeCwdToWriteDir`, `IsPortableMode`), L581–L590 (`GetDataDirRoots`); `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L22–L124. `VERIFIED_SOURCE` / `DOCUMENTED`.
    - **Файлы конфигурации** — `rts/System/Config/ConfigLocater.cpp` L34–L92; `rts/System/Config/ConfigHandler.cpp` L90–L150; `rts/System/LogOutput.cpp` L122–L127; `rts/System/SpringApp.cpp` L488–L500, L591–L594; runtime `inventory/runtime/`; `help.txt` (`-config`). `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`.
    - **Вариант А: игра и карта указаны явно** — `rts/System/SpringApp.cpp` L719–L735; `rts/System/StartScriptGen.cpp` L23–L60; `rts/System/FileSystem/ArchiveScanner.cpp` L129–L200 (формирование `name + " " + version`). `VERIFIED_SOURCE`.
    - **Вариант Б: запуск без аргументов** — `rts/System/SpringApp.cpp` L667–L700 (`LoadSpringMenu`), L704–L750; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L272–L290. `VERIFIED_SOURCE` / `DOCUMENTED`.
    - **Вариант В: start-script или реплей** — `rts/System/SpringApp.cpp` L704–L787; `rts/System/LoadSave/DemoFileExtension.cpp`; `doc/site/content/articles/start-script-format.md`. `VERIFIED_SOURCE` / `DOCUMENTED`.
    - **Карты и контент** — `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L133–L218, L272–L290; `rts/System/FileSystem/Archives/DirArchive.cpp` L15–L50 (`.sdd` — каталог). `DOCUMENTED` / `VERIFIED_SOURCE`.
    - **Проверка окружения без матча** — `rts/System/SpringApp.cpp` L138–L164, L474–L575; runtime `inventory/runtime/help.txt`, `version.txt`, `configs.json`, `source-files.json`; `ENGINE_VERSION.md` (раздел «Известные ограничения»). `VERIFIED_RUNTIME`.
    - **Типичные проблемы первого запуска** — `rts/System/FileSystem/DataDirLocater.cpp` L449–L490; `rts/System/FileSystem/ArchiveScanner.cpp` L74–L87, L221–L247; `rts/System/SpringApp.cpp` L667–L700; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L319–L340. `VERIFIED_SOURCE` / `DOCUMENTED`.

??? info "Источники и проверка достоверности"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`CMakeLists.txt L127`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L127)
    - [`rts/builds/legacy/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/legacy/CMakeLists.txt)
    - [`rts/builds/headless/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt)
    - [`rts/builds/dedicated/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/CMakeLists.txt)
    - [`rts/System/FileSystem/DataDirLocater.cpp L107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L107)
    - [`rts/System/Config/ConfigLocater.cpp L34`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigLocater.cpp#L34)
    - [`rts/System/Config/ConfigHandler.cpp L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L90)
    - [`rts/System/LogOutput.cpp L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L122)
    - [`rts/System/SpringApp.cpp L488`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L488)
    - [`rts/System/StartScriptGen.cpp L23`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/StartScriptGen.cpp#L23)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L129`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L129)
    - [`rts/System/LoadSave/DemoFileExtension.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp)
    - [`doc/site/content/articles/start-script-format.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/start-script-format.md)
    - [`rts/System/FileSystem/Archives/DirArchive.cpp L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/DirArchive.cpp#L15)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L74)

## Связанные материалы

- [Командная строка движка](cli.md)
- [Hello World: первый минимальный проект](hello-world.md)
- [Первые шаги: установка движка](first-steps.md)
- [Готовые сборки (GitHub Releases)](../installation/prebuilt.md)
- [Раскладка каталогов и точек входа](../project-structure/directory-layout.md)

## Следующий шаг

Освойте повседневный цикл правки и проверки игры: переходите к [рабочему циклу разработки](workflow.md).

<div class="lesson-nav" markdown>

[← Настройка редактора](editor-setup.md){ .md-button }

[Далее: Рабочий цикл разработки →](workflow.md){ .md-button .md-button--primary .lesson-next }

</div>
