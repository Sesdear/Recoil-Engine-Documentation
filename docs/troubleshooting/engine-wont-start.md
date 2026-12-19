# Движок не запускается

Симптомы: процесс завершается сразу при старте, показывает ошибку/попап,
падает с SIGSEGV или зависает до появления окна/меню. Страница помогает
локализовать причину в Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Сообщения и проверки сверены с
pinned-исходниками (`VERIFIED_SOURCE`), флаги/версии — с запуском бинарника
(`VERIFIED_RUNTIME`); проблемные конфигурации в этом окружении не
воспроизводились (`PARTIAL`).

## Быстрая диагностика по шагам

```bash
./spring --version                 # gflags version
./spring --sync-version            # sync-версия (2026.11.11)
./spring --list-config-vars >/dev/null && echo config-ok
SPRING_LOG_SECTIONS="VFS:30,ArchiveScanner:30" ./spring --window --write-dir /tmp/opencode/out
```

Проверьте `infolog.txt`, `<User System>` (GPU/драйвер/ОС), `<User Config>`
(не-дефолтные настройки), `<Log Sections>`. Если окно не появляется —
попробуйте `--window --safemode`, затем `spring-headless` с start script:
если headless работает, проблема в рендере/драйвере/оконной подсистеме.

## Проверенные причины

### 1. Нет writable data-dir

Сообщение: `Not a single writable data directory found!` или
`not enough free space on drive containing writeable data-directory`
(`DataDirLocater::Check`). Причины: запуск из неудаляемого/незаписываемого
каталога, нет домашнего каталога, неверный `--write-dir`/`SPRING_WRITEDIR`.

**Диагностика/решение:** задайте `--write-dir /path` (или
`SPRING_WRITEDIR`), проверьте права; для изолированного стенда —
`--isolation --isolation-dir <каталог>`. См.
[../configuration/springsettings.md](../configuration/springsettings.md).

### 2. Неподдерживаемый OpenGL/драйвер

`CGlobalRendering::SetGLSupportFlags`/проверка расширений бросают
`unsupported_error`:

- `OpenGL shaders not supported, aborting` — нет GLSL/OpenGL 2.0 core
  (`GLAD_GL_ARB_vertex_shader`, `GLAD_GL_ARB_fragment_shader`,
  `GLAD_GL_VERSION_2_0`);
- `OpenGL extension(s) GL_ARB_{ multitexture texture_env_combine
  texture_compression texture_float texture_non_power_of_two framebuffer_object }
  not found; update your GPU drivers!`;
- `OpenGL drivers not installed, aborting`.

С 2025.01 NPOT-текстуры, float-текстуры и FBO обязательны.

**Диагностика:** запустите `spring --window --safemode` и посмотрите
`infolog.txt` (блок GL version/renderer); обновите драйвер/проверьте
программный рендер (Mesa). `spring-headless` не требует OpenGL-рендера.

### 3. Конфигурация и каталоги

- `--config <file>` указывает на нечитаемый/некорректный файл: парсер
  `FileConfigSource::Read` логирует `ConfigSource: Error: Can not parse line: ...`;
  при ошибке открытия на запись — `FileConfigSource: Error: Could not write to
  config file "..."`. В Windows нечитаемый/незаписываемый
  `springsettings.cfg` приводит к `content_error`.
- `--isolation-dir` указывает не на тот каталог → движок не видит `games/`/
  `maps/`/`base/`, но обычно стартует; если нужен start script — получите
  ошибку «Setup-script does not exist...».
- Дубликат basecontent (`bitmaps.sdz`/`springcontent.sdz`/`maphelper.sdz`/
  `cursors.sdz`) → `user_error("duplicate base content detected...")`.

### 4. Headless без start script

`spring-headless` без аргументов пытается открыть меню и завершается с
сообщением `The headless version of the engine can not be run in interactive
mode. Please supply a start-script, save- or demo-file.`

Передайте start script, `.sdfz` или save-файл.

### 5. Падение при старте / известные дефекты

- **`--list-ceg-classes`** в 2026.11.11 **падает с segfault**
  (`VERIFIED_RUNTIME`: exit 139, пустой stdout). Не используйте эту команду.
- **`LoadingMT=1`** (экспериментальная загрузка в отдельном потоке) может
  вызывать deadlock/crash — установите `LoadingMT=0`.
- Битый `modinfo.lua`/`mapinfo.lua`/`modrules.lua` в сканируемых архивах или
  неподдерживаемый формат — смотрите `LogSections=ArchiveScanner,VFS`.
- Отсутствие/несовместимость системных библиотек (SDL2, OpenAL, libcurl и
  т.п.) — проверяйте `ldd`/ошибки загрузчика ОС; это внешняя проблема
  (`PARTIAL`).

## Типичные ошибки

| Симптом/сообщение | Причина | Решение |
|---|---|---|
| `Not a single writable data directory found!` | Нет прав на запись/неверный `--write-dir` | Укажите записываемый `--write-dir` или запустите из каталога с правами |
| `not enough free space on drive containing writeable data-directory` | Нет места на диске data-dir | Освободите место |
| `OpenGL drivers not installed, aborting` | Нет/не установлен GL-драйвер | Установите драйвер; проверьте `--safemode`/Mesa |
| `OpenGL extension(s) ... not found` | Старый драйвер/GPU без обязательных расширений | Обновите драйвер; `spring-headless` не требует GL |
| `OpenGL shaders not supported, aborting` | Нет GLSL/OpenGL 2.0 | Обновите драйвер/используйте поддерживаемую GPU |
| `Can not parse line: ...` | Ошибка синтаксиса в `--config`/`springsettings.cfg` | Исправьте строку или запустите с `--isolation`/временным конфигом |
| `duplicate base content detected...` | Дубликаты `bitmaps.sdz`/`springcontent.sdz`/`maphelper.sdz`/`cursors.sdz` | Удалите лишний дубликат |
| `spring-headless` сразу завершается | Не передан start script/save/demo | Передайте start script, `.sdfz` или save |
| `Setup-script does not exist...` | Неверный путь к start script/`--isolation-dir` | Проверьте путь и содержимое каталога |
| Зависание/падение при загрузке | Включён `LoadingMT=1` | Установите `LoadingMT=0` |
| Exit 139 при `--list-ceg-classes` | Известный дефект бинарника 2026.11.11 | Не используйте команду |

??? note "Внутреннее устройство движка (C++)"
    - Проверка OpenGL/расширений:
      [`GlobalRendering.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L880-L925),
      [`GlobalRendering.cpp:1070-1125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L1070-L1125).
    - Headless без интерактива:
      [`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L670-L700).
    - Экспериментальная загрузка `LoadingMT`:
      [`LoadScreen.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46).
    - Дефект `--list-ceg-classes`: `inventory/runtime/ceg-classes.json` (0 байт)
      и запуск официального бинарника (`VERIFIED_RUNTIME`).

## Ограничения

- Точные причины падений драйверов/ОС нельзя установить без вашего
  оборудования; для сбора stacktrace — см.
  [../debugging/cpp-crash.md](../debugging/cpp-crash.md).
- Все утверждения о сообщениях — по исходникам; реальные запуски проблемных
  конфигураций не выполнялись (`PARTIAL`).

## Связанные разделы

- [../configuration/springsettings.md](../configuration/springsettings.md)
- [../debugging/cpp-crash.md](../debugging/cpp-crash.md),
  [../debugging/logging.md](../debugging/logging.md)
- [game-wont-load.md](game-wont-load.md), [freezes-and-crashes.md](freezes-and-crashes.md)
- [../tools/index.md](../tools/index.md)

??? info "Источники и проверка достоверности"
    - `rts/System/DataDirLocater.cpp`, `rts/Rendering/GlobalRendering.cpp`,
      `rts/System/SpringApp.cpp`, `rts/Game/LoadScreen.cpp`,
      `rts/System/Config/ConfigSource.cpp`,
      `rts/System/Platform/errorhandler.cpp`, `inventory/runtime/help.txt`,
      `inventory/runtime/ceg-classes.json`.
    - Сообщения/условия подтверждены по pinned-исходникам (`VERIFIED_SOURCE`);
      `--version`/`--sync-version` и дефект `--list-ceg-classes` —
      `VERIFIED_RUNTIME`; воспроизведение проблемных конфигураций — `PARTIAL`.

## Следующий шаг

Если движок запускается, но игра/карта не грузится, смотрите
[game-wont-load.md](game-wont-load.md).
