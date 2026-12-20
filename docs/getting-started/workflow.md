# Рабочий цикл разработки

Страница описывает практическую организацию работы над игрой Recoil: от правки файлов в `.sdd` до проверки в матче, горячей перезагрузки Lua, отладки и упаковки. Используйте её как чек-лист повседневной разработки.

??? info "Источники и проверка достоверности"

    **Статус:** `DOCUMENTED` / `VERIFIED_SOURCE` / `VERIFIED_TEST` для указанных ниже источников и упаковки.

## 1. Рабочая копия как `.sdd`

Для итераций используйте каталог `.sdd` в `games/` выбранного data-dir (портативная установка или изолированный каталог). `.sdd` — обычная папка; движок читает её файлы напрямую при следующем запуске/загрузке карты, пересборка архива не нужна.

```text
my-sandbox/
├── games/
│   └── rts-starter.sdd/
│       ├── modinfo.lua
│       ├── gamedata/
│       ├── LuaRules/
│       └── LuaUI/
├── maps/
│   └── test-map.sd7
└── wd/                   # --write-dir (лог, кеш, конфиг)
```

Запуск с изоляцией на песочницу:

```bash
./spring --isolation --isolation-dir "$PWD/my-sandbox" \
         --write-dir "$PWD/my-sandbox/wd" \
         --game "RTS Starter 0.1.0" --map "Test Map 1.0"
```

## 2. Цикл правка → запуск → лог

```mermaid
flowchart LR
    A["Правка Lua/defs/ассетов в .sdd"] --> B["Запуск spring (--game/--map)"]
    B --> C["infolog.txt + консоль"]
    C --> D{"Ошибка?"}
    D -- "да" --> A
    D -- "нет" --> E["Проверка поведения в матче"]
    E --> A
```

Типичные точки контроля:

- **`infolog.txt`** в write-dir: ошибки загрузки Lua, `Failed to load`, предупреждения defs/моделей, ошибки VFS и сканера архивов.
- **Консоль/лог Lua**: `Spring.Echo`, `Spring.Log`.
- **Ошибки гаджетов/виджетов**: обработчик `LuaGadgets/gadgets.lua` оборачивает вызовы в `SafeWrap` и при ошибке удаляет гаджет с записью в лог (кроме `Shutdown`); `LuaHandler/handler.lua` логирует `Failed to load: ...` при ошибке загрузки виджета.
- **Изменения defs**: после правки `gamedata/*.lua` требуется перезапуск матча/загрузка defs (они читаются на этапе `Game::Load`/`LoadDefs`).

## 3. Горячая перезагрузка Lua в матче

Для ускорения итераций используйте консольные команды (проверены по коду обработчиков команд):

- `/luaui reload` — перезагрузить LuaUI (виджеты); `/luaui disable`, `/luaui enable`, `/luaui <message>` — выключить/включить/отправить сообщение в LuaUI.
- `/luarules reload` — перезагрузить LuaRules (требует cheat и запуска после первого gameframe); `/luarules disable|enable`; также `reloadunsynced`, `scallins`/`ucallins` (переключение call-in-клиентов). Подробности — в `SyncedGameCommands.cpp` L321–L400.
- Для правок C++ или структуры/gamedata перезагрузка Lua не поможет — нужен перезапуск матча/движка.

## 4. Devmode (`LuaDevMode`)

В start-script (`[MODOPTIONS]`) можно задать `LuaDevMode=1`; тогда `CGame::LoadLua` вызывает `CLuaHandle::SetDevMode(true)`. В этом режиме:

- LuaUI загружается с режимом `VFS.RAW_FIRST` (можно подхватывать распакованные файлы UI), а не только `VFS.GAME`;
- `loadstring` снова принимает байткод (см. changelog `2025.04`);
- `LuaGadgets/gadgets.lua` переключает `VFSMODE` на `VFS.RAW_ONLY`, если `Spring.IsDevLuaEnabled()` (строки 31–34);
- Lua-код может проверить режим через `Spring.IsDevLuaEnabled()`.

!!! warning "Не используйте devmode в релизных и соревновательных матчах"
    Он меняет доступ к файлам и может влиять на синхронизацию.

## 5. Автоматизация и headless

- `spring-headless` запускает симуляцию без рендера/звука; виджеты работают, но draw-функции ничего не рисуют. Подходит для AI-прогонов, анализа реплеев и тестов.
- `spring-dedicated` — сетевой релей без симуляции.
- `--only-local` отключает listening-сокеты (удобно для параллельного разбора реплеев).
- `--list-*` даёт JSON/таблицы метаданных для генерации проверок и документации.
- `--background-window` — окно без фокуса/позади других для unattended задач, которым нужен рендер.

## 6. Чек-лист перед упаковкой

1. `luac -p` (или языковой сервер) для всех `.lua`.
2. Проверка `modinfo.lua`: `name`, `version`, `modtype`, `depend`.
3. Проверка наличия моделей/текстур (`objects3d/`, `unittextures/`), если defs на них ссылаются.
4. Прогон матча с картой; проверка `infolog.txt` на ошибки/варнинги.
5. Проверка `VFS`-путей (нижний регистр, `/`).
6. Упаковка `pack.sh sdz`/`sdz` или `sd7`; проверка листинга архива.
7. Опционально: `--calc-checksum <archive>` (последовательно) для записи контрольной суммы в кеш.

## 7. Типичные ошибки рабочего процесса

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Изменения не видны в игре | правка установленного архива `.sdz`/`.sd7` без переупаковки | движок читает архив целиком; используйте `.sdd` или пересобирайте архив |
| Рассинхрон или отказ загрузки | смешение synced/unsynced кода | synced-гаджет не может читать `VFS.RAW`/локальные файлы; переносите локальную логику в unsynced |
| `gamedata/*.lua` не применяются сразу | defs читаются при загрузке игры | перезапустите матч после правки defs |
| Движок не находит записываемый каталог | запуск без `--write-dir` из read-only каталога | укажите `--write-dir` или запускайте из записываемого каталога |
| `/luarules reload` отклоняется | не включён cheat или reload до первого кадра | включите `/cheat` и выполните команду после старта симуляции |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Привязка утверждений к исходникам:

    - **`.sdd` и изоляция** — `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L133–L166; `rts/System/FileSystem/DataDirLocater.cpp` L391–L444; `rts/System/FileSystem/Archives/DirArchive.cpp` L15–L50; `rts/System/FileSystem/ArchiveScanner.cpp` L441–L510.
    - **Цикл правка → лог** — `cont/base/springcontent/LuaGadgets/gadgets.lua` L380–L450; `cont/base/springcontent/LuaHandler/handler.lua` L715–L740; `rts/Game/Game.cpp` L573–L660; `rts/System/LogOutput.cpp` L122–L127.
    - **Горячая перезагрузка** — `rts/Game/UnsyncedGameCommands.cpp` L2945–L2975; `rts/Game/SyncedGameCommands.cpp` L321–L405; `inventory/runtime/unsynced-commands.json` (`luaui`, `luarules`).
    - **Devmode** — `rts/Game/GameSetup.cpp` L630–L640; `rts/Game/Game.cpp` L864–L875; `rts/Lua/LuaUI.cpp` L90–L95; `cont/base/springcontent/LuaGadgets/gadgets.lua` L26–L35; `rts/Lua/LuaSyncedRead.cpp` L807–L817; `doc/site/content/changelogs/changelog-2025-04.markdown` L28–L31.
    - **Headless/dedicated** — `doc/site/content/docs/guides/getting-started/headless-and-dedicated.md` L7–L36; `rts/System/SpringApp.cpp` L133, L138–L145, L164; `rts/builds/headless/CMakeLists.txt`; runtime `inventory/runtime/help.txt`.
    - **Упаковка** — `cont/base/springcontent/gamedata/unitdefs.lua` L130–L170; `rts/System/FileSystem/ArchiveScanner.cpp` L74–L87, L987–L1110; `rts/System/SpringApp.cpp` L158–L164; `examples/templates/*/pack.sh` (`VERIFIED_TEST`).
    - **Типичные ошибки** — `rts/Lua/LuaVFS.cpp` L255–L260; `rts/Game/Game.cpp` L356–L480; `rts/System/FileSystem/DataDirLocater.cpp` L449–L490.

??? info "Источники и проверка достоверности"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
    - [`rts/System/FileSystem/Archives/DirArchive.cpp L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/DirArchive.cpp#L15)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L441`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L441)
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua L380`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L380)
    - [`cont/base/springcontent/LuaHandler/handler.lua L715`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L715)
    - [`rts/Game/Game.cpp L573`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L573)
    - [`rts/System/LogOutput.cpp L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L122)
    - [`rts/Game/UnsyncedGameCommands.cpp L2945`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945)
    - [`rts/Game/SyncedGameCommands.cpp L321`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L321)
    - [`rts/Game/GameSetup.cpp L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L630)
    - [`rts/Lua/LuaUI.cpp L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)
    - [`rts/Lua/LuaSyncedRead.cpp L807`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L807)
    - [`doc/site/content/changelogs/changelog-2025-04.markdown L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L28)
    - [`rts/System/SpringApp.cpp L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L133)
    - [`rts/builds/headless/CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/headless/CMakeLists.txt)
    - [`cont/base/springcontent/gamedata/unitdefs.lua L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L130)
    - [`rts/Lua/LuaVFS.cpp L255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L255)

## Связанные материалы

- [Первые шаги: установка движка](first-steps.md)
- [Hello World: первый минимальный проект](hello-world.md)
- [Настройка редактора и отладка](editor-setup.md)
- [Упаковка и распространение](../project-structure/packaging-and-distribution.md)
- [Горячая перезагрузка и запуск в headless](launch-reference.md)

## Следующий шаг

Переходите к пошаговым урокам: начните с [урока 01 «Первая игра»](../tutorials/01-first-game.md) или откройте [список руководств](../tutorials/index.md).

<div class="lesson-nav" markdown>

[← Справочник первого запуска](launch-reference.md){ .md-button }

[Далее: Руководства →](../tutorials/index.md){ .md-button .md-button--primary .lesson-next }

</div>
