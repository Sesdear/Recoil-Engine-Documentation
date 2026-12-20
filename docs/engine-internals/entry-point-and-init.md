# Точка входа и инициализация

Страница разбирает запуск Recoil Engine: `main()` и `SpringApp::Init()`, CLI-флаги, загрузку конфигурации, `Startup()` (меню/скрипт/демо/сохранение), `CrashHandler`/`Watchdog` и отдельный `spring-dedicated`. Она нужна C++-разработчику, который меняет запуск/конфиг/инициализацию подсистем или диагностирует падение/зависание на старте.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Следующий этап — [application-lifecycle.md](application-lifecycle.md).

## 1. Две точки входа

| Бинарь | `main()` | Особенности | Статус |
|---|---|---|---|
| `spring`, `spring-headless` | `rts/System/Main.cpp:83` (`main` → `Run` → `SpringApp`) | Общий клиентский/хост-путь; опционально меняет видео-профиль Nvidia Optimus на Windows (`SetNvOptimusProfile`) | `VERIFIED_SOURCE` ([Main.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L28), [Main.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L83)) |
| `spring-dedicated` | `rts/builds/dedicated/main.cpp:111` | Прямо создаёт `CGameServer`, без `SpringApp`/SDL/OpenGL; отдельный набор gflags | `VERIFIED_SOURCE` ([dedicated/main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111)) |

### 1.1 Клиентский `main()`

```cpp
int main(int argc, char* argv[]) {
    nowide::args a(argc, argv); // UTF-8 аргументы
    return Run(argc, argv);
}
```

`Run()` в `Main.cpp`:
1. `setlocale(LC_ALL, "C")` — детерминированное поведение locale-зависимых функций (`atof`, `strtof`…).
2. `Threading::DetectCores()`, `Threading::SetMainThread()`, лог affinity.
3. Создаёт `SpringApp app(argc, argv);` — конструктор парсит CLI и конфиг.
4. `return app.Run();` — инициализация, главный цикл, завершение.

([Main.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L28) — `VERIFIED_SOURCE`.)

### 1.2 Конструктор `SpringApp` и разбор CLI

`SpringApp::SpringApp(argc, argv)`:

- `std::atexit(FlushExit)`;
- `gflags::SetUsageMessage("Usage: <bin> [options] [path_to_script.txt or demo.sdfz]")`;
- `gflags::ParseCommandLineFlags(&argc, &argv, true)`;
- `Recoil::InitConsole()`;
- `ParseCmdLine(argc, argv)` — обрабатывает ранние флаги и вызывает `FileSystemInitializer::PreInitializeConfigHandler(...)`;
- `spring_clock::PushTickRate(configHandler->GetBool("UseHighResTimer"))`;
- `spring_time::setstarttime(spring_time::gettime(true))` — задаёт epoch;
- `guRNG.Seed(argc)`, `spring_lua_unsynced_srand(nullptr)`;
- логирует секции/конфиг/систему.
([SpringApp.cpp:197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L197) — `VERIFIED_SOURCE`.)

Ключевые CLI-флаги `spring` (`DEFINE_*` в `SpringApp.cpp`):

| Флаг | Назначение | Источник |
|---|---|---|
| `--sync-version` | Печать `SpringVersion::GetSync()` и выход | [SpringApp.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128) |
| `--list-config-vars` | Вывод метаданных `CONFIG(...)` | [SpringApp.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L140) |
| `--list-def-tags` | Вывод метаданных `DEFTAG(...)` | [SpringApp.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L141) |
| `--list-unsynced-commands`, `--list-synced-commands` | JSON со списком чат-команд | [SpringApp.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L142) |
| `--list-ai-interfaces`, `--list-skirmish-ais` | Информация об AI | [SpringApp.cpp:138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L138) |
| `--config <file>` | Эксклюзивный файл конфигурации | [SpringApp.cpp:149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L149) |
| `--write-dir`, `--isolation`, `--isolation-dir` | Управление data-dir | [SpringApp.cpp:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L150) |
| `--server <ip>` | Хост-режим (`isHost=true`) и IP прослушивания | [SpringApp.cpp:135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L135) |
| `--only-local` | `CGameSetup::forceOnlyLocal = true`, без сетевых сокетов | [SpringApp.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L164) |
| `--game`, `--map`, `--menu`, `--name`, `--oldmenu` | Автозапуск/меню/имя игрока | [SpringApp.cpp:153](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L153) |
| `--safemode`, `--fullscreen`, `--window`, `--hidden`, `--background-window` | Окно/безопасный режим | [SpringApp.cpp:130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L130) |
| `--test-creg` | Проверка полноты CREG-классов | [SpringApp.cpp:145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L145) |
| `--calc-checksum <archive>` | Посчитать SHA-512 архив и выйти | [SpringApp.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L158) |

`ParseCmdLine()` также обрабатывает `--gen-fontconfig`, `--list-ceg-classes` и ранние output-only режимы, затем
вызывает `FileSystemInitializer::PreInitializeConfigHandler(FLAGS_config, FLAGS_name, FLAGS_safemode)` и
`InitializeLogOutput()` ([SpringApp.cpp:475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L475) — `VERIFIED_SOURCE`).
До `PreInitializeConfigHandler()` `inputFile = argv[1]` (если есть) используется как путь к startscript/demo/save
или `spring://` URI.

## 2. Конфигурация: как загружается

- `ConfigLocater::GetDefaultLocations()` добавляет первым **writable** `springsettings.cfg` в `writeDir`, затем
  версионный `springsettings-<version>.cfg`, затем read-only конфиги из остальных data-dir; на Unix также
  `springrc`/`.springrc` с меньшим приоритетом ([ConfigLocater.cpp:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigLocater.cpp#L35) — `VERIFIED_SOURCE`).
- `ConfigHandlerImpl` строит цепочку источников: `OverlayConfigSource` → (safemode) → writable file → остальные
  файлы → (DEDICATED) → (HEADLESS) → `DefaultConfigSource`. При чтении применяется `Clamp` по метаданным
  `CONFIG(type, Name)` ([ConfigHandler.cpp:78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L78) — `VERIFIED_SOURCE`).
- `SpringApp::Init()` вызывает `globalConfig.Init()` и `globalConfig.InitConfigNotify()`, подписывая подсистемы
  на изменения (observer-паттерн через `configHandler->NotifyOnChange`).
- `configHandler->Update()` вызывается каждый итерацией `SpringApp::Update()`, вызывая callbacks для
  `changedValues` ([ConfigHandler.cpp:355](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L355) — `VERIFIED_SOURCE`).
- Подробности добавления переменных — [../engine-development/adding-config-variable.md](../engine-development/adding-config-variable.md).

## 3. Порядок инициализации `SpringApp::Init()`

```mermaid
sequenceDiagram
  participant R as SpringApp::Run
  participant I as SpringApp::Init
  participant FS as FileSystemInitializer
  participant GR as CGlobalRendering
  participant G as gs/gu
  participant S as Startup

  R->>R: CrashHandler::Install()
  R->>I: Init()
  I->>I: SpringMath::Init()
  I->>I: LuaMemPool::InitStatic(UseLuaMemPools)
  I->>GR: InitStatic(), PostInit(), UpdateGLConfigs/Geometry/GLState
  I->>I: InitPlatformLibs() (XInitThreads на Linux/X11)
  I->>I: globalConfig.Init()/InitConfigNotify(), Watchdog::Install()
  I->>I: InitWindow(), SetThreadName("recoil-main")
  I->>I: InitFonts(), ClearScreen()
  I->>FS: InitFileSystem() (поток fsInitThread, splash)
  I->>I: Threading::SetThreadScheduler()
  I->>G: gs->Init() (ENTER_SYNCED_CODE), gu->Init()
  I->>I: CNamedTextures::Init(), LuaOpenGL::Init(), ISound::Initialize(false)
  I->>I: CLuaSocketRestrictions::InitStatic(), LuaVFSDownload::Init()
  I->>S: Startup()
```

Существенные шаги `Init()` ([SpringApp.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L243) — `VERIFIED_SOURCE`):

1. `SpringMath::Init()`, `LuaMemPool::InitStatic(configHandler->GetBool("UseLuaMemPools"))` — критично для Lua,
   должно быть до любых Lua-состояний.
2. `CGlobalRendering::InitStatic()`, `globalRendering->backgroundWindow`, `SetFullScreen(window, fullscreen)`;
   `InitPlatformLibs()` (на Linux вызывает `XInitThreads()` до любых X11-вызовов SDL).
3. `good_fpu_control_registers(__func__)`; `globalConfig.Init()`; `globalConfig.InitConfigNotify()`.
4. `Watchdog::Install()`, `Watchdog::RegisterThread(WDT_MAIN, true)` — сторожевой поток для зависаний (см.
   `HangTimeout`, default 60 с, [Watchdog.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L24)).
5. `InitWindow` (SDL + OpenGL context), `Threading::SetThreadName("recoil-main")`; GL:
   `PostInit`, `UpdateGLConfigs`, `UpdateGLGeometry`, `InitGLState`.
6. `CCameraHandler::InitStatic()`, `CBitmap::InitPool(TextureMemPoolSize)` — пул памяти для битмапов
   (default 512 MB; `0` отключает).
7. `InitFileSystem()` — создаёт `fsInitThread` (`FileSystemInitializer::InitializeThr`), показывает splash при
   не-headless, дожидается потока; внутри создаются `archiveScanner` и `CVFSHandler`.
8. `Threading::SetThreadScheduler()`; `CInfoConsole::InitStatic()`, `CMouseHandler::InitStatic()`.
9. `ENTER_SYNCED_CODE(); gs->Init(); LEAVE_SYNCED_CODE(); gu->Init();` — глобальные synced/unsynced структуры.
10. GUI (кроме HEADLESS), `CNamedTextures::Init()`, `LuaOpenGL::Init()`, `ISound::Initialize(false)`,
    ограничения LuaSocket (`CLuaSocketRestrictions::InitStatic`), `LuaVFSDownload::Init()`.
11. `Startup()` — выбор сценария запуска (меню, скрипт, demo, save, `spring://`, `--game/--map`).

## 4. `Startup()`: выбор сценария

`SpringApp::Startup()` ([SpringApp.cpp:704](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L704) — `VERIFIED_SOURCE`):

- Создаёт `ClientSetup`; если задан `--server`, выставляет `hostIP` и `isHost=true`; `myPlayerName` из
  `configHandler->GetString("name")`; `SanityCheck()`.
- `luaMenuController = new CLuaMenuController(FLAGS_menu)`.
- Если `inputFile.empty()`:
  - `clientSetup->isHost = true`;
  - если заданы `--game` и `--map` — `RunScript(StartScriptGen::CreateMinimalSetup(game, map))`;
  - иначе `LoadSpringMenu()` (LuaMenu, старый `SelectMenu` или `DefaultStartScript`).
- Если `inputFile` начинается с `spring://` — `ParseSpringUri` → `clientSetup` (`isHost=false`) → `new CPreGame`.
- Если `IsReplay(inputFile)` (расширение из `DemoFileExtension` или содержимое с magic `"spring demofile"`) —
  `LoadDemoFile(inputFile)`.
- Если расширение `ssf` или `slsf` — `LoadSaveFile(inputFile)`.
- Иначе `StartScript(inputFile)` — читает файл и вызывает `RunScript(buf)`; при `IsHost=1` асинхронно запускает
  `CPreGame::LoadSetupScript(buf)` (который вызывает `StartServer`), при `IsHost=0` создаёт `CPreGame` и ждёт
  данные от сервера.
- `LoadSpringMenu()`: если `CLuaMenuController::ActivateInstance("")` успешен — используется LuaMenu; иначе при
  `--oldmenu` или пустом `DefaultStartScript` — `SelectMenu` (в HEADLESS вызывает ошибку), иначе `StartScript`.

## 5. CrashHandler и Watchdog

- `CrashHandler::Install()` вызывается в `SpringApp::Run()` до `Init()` (и в dedicated `main()` после
  `FileSystemInitializer::Initialize()`); платформенные реализации лежат в
  `rts/System/Platform/{Linux,Win,Mac}/CrashHandler.cpp` (`CrashHandler::Install`, `Remove`, `Stacktrace`,
  `SuspendedStacktrace`, `PrepareStacktrace`, `CleanupStacktrace`). При падении собирается stacktrace и
  вызывается `ErrorMessageBox`/лог.
- `Watchdog` — отдельный поток, мониторит зарегистрированные потоки (`WDT_MAIN`, `WDT_LOAD`, `WDT_AUDIO`,
  `WDT_VFSI`), периодически сбрасываемый `Watchdog::ClearTimer(...)`; при превышении `HangTimeout` (default 60 с)
  пишет предупреждение и stacktrace ([Watchdog.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.h#L11), [Watchdog.cpp:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L150) — `VERIFIED_SOURCE`).
- `SpringApp::Run()` после `Init()` проверяет `threadError`, а в конце вызывает `Kill(true)` и
  `CrashHandler::Remove()` ([SpringApp.cpp:918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L918) — `VERIFIED_SOURCE`).

## 6. Инициализация `spring-dedicated`

`rts/builds/dedicated/main.cpp` (`main`) повторяет часть шагов без SDL/OpenGL:

1. `nowide::args`, `Threading::SetMainThread()`, `spring_clock::PushTickRate()`, `spring_time::setstarttime(...)`.
2. `gflags::ParseCommandLineFlags` → `Recoil::InitConsole()` → `ParseCmdLine(argc, argv, scriptName)`.
3. `globalConfig.Init()`, `FileSystemInitializer::InitializeLogOutput()/Initialize()`, `CrashHandler::Install()`.
4. Загрузка `scriptName` (`CFileHandler`), `ClientSetup::LoadFromStartScript`, `CGameSetup::Init`.
5. `CGlobalUnsyncedRNG` seed для `GameData` (или `FixedRNGSeed`); вычисление/чтение `MapHash`/`ModHash`.
6. Создание `CGameServer` и ожидание `HasGameID()` / `HasFinished()` в цикле со сном `FLAGS_sleeptime` (`1` с по
   умолчанию). `FileSystemInitializer::Cleanup()` в конце.
([dedicated/main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111) — `VERIFIED_SOURCE`.)

## 7. Типичные ошибки инициализации

| Ошибка | Причина | Где видно |
|---|---|---|
| `setup-script error` | Нет секции `[GAME]` в start script | `ClientSetup::LoadFromStartScript` бросает `content_error` ([ClientSetup.cpp:41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L41)) |
| `dedicated server needs "IsHost=1"` | Запуск dedicated со скриптом клиента | `handleerror` в `ClientSetup.cpp` под `#ifdef DEDICATED` ([ClientSetup.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L59)) |
| `The headless version ... can not be run in interactive mode` | `spring-headless` без скрипта/demo/save | `LoadSpringMenu` ([SpringApp.cpp:681](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L681)) |
| `ConfigSource: Error: Key does not exist` | Обращение к незарегистрированному `CONFIG(...)` ключу | `ConfigHandlerImpl::GetString` ([ConfigHandler.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L279)) |
| Низкая производительность/зависание загрузки | `LoadingMT` (экспериментальный) или `Watchdog` | [LoadScreen.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46), [SpringApp.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L243) |

## 8. Связанные материалы

- [application-lifecycle.md](application-lifecycle.md) — контроллеры, загрузка игры, завершение и reload.
- [game-loop.md](game-loop.md) — что происходит после `Startup()` в `SpringApp::Run/Update`.
- [../configuration/engine-config.md](../configuration/engine-config.md) — справочник config variables.
- [../configuration/commands.md](../configuration/commands.md) — справочник команд `/...`.
- [../engine-development/adding-config-variable.md](../engine-development/adding-config-variable.md) — добавление `CONFIG(...)`.
- [../engine-development/build-and-test.md](../engine-development/build-and-test.md) — сборка и опции CMake.

## Следующий шаг

[Разобрать жизненный цикл приложения →](application-lifecycle.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/System/Main.cpp`, `rts/System/SpringApp.{h,cpp}`, `rts/builds/dedicated/main.cpp`, `rts/System/FileSystem/FileSystemInitializer.{h,cpp}`, `rts/System/Config/*`, `rts/System/Platform/CrashHandler.h`, `rts/System/Platform/Watchdog.*`, `rts/Game/ClientSetup.cpp`, `rts/System/Config/ConfigLocater.cpp`, `rts/System/Config/ConfigHandler.cpp`.

    Ключевые ссылки: [Main.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L28), [Main.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Main.cpp#L83), [dedicated/main.cpp:111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/builds/dedicated/main.cpp#L111), [SpringApp.cpp:197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L197), [SpringApp.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L243), [SpringApp.cpp:475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L475), [SpringApp.cpp:523](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L523), [SpringApp.cpp:527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L527), [SpringApp.cpp:681](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L681), [SpringApp.cpp:704](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L704), [SpringApp.cpp:918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L918), [SpringApp.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128), [SpringApp.cpp:130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L130), [SpringApp.cpp:135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L135), [SpringApp.cpp:138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L138), [SpringApp.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L140), [SpringApp.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L141), [SpringApp.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L142), [SpringApp.cpp:145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L145), [SpringApp.cpp:149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L149), [SpringApp.cpp:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L150), [SpringApp.cpp:153](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L153), [SpringApp.cpp:158](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L158), [SpringApp.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L164), [ConfigLocater.cpp:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigLocater.cpp#L35), [ConfigHandler.cpp:78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L78), [ConfigHandler.cpp:279](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L279), [ConfigHandler.cpp:355](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L355), [Watchdog.h:11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.h#L11), [Watchdog.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L24), [Watchdog.cpp:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L150), [ClientSetup.cpp:41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L41), [ClientSetup.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L59).

    Статус: точки входа, CLI-флаги, конфигурация, инициализация, Startup, dedicated и ошибки — `VERIFIED_SOURCE`; сборка/запуск не выполнялись.
