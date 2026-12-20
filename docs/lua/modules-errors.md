# Модульность, ошибки, логирование, отложенные вызовы

Страница показывает, как в Recoil подключать несколько Lua-файлов без `require`, как обрабатывать и трассировать ошибки, куда писать диагностические сообщения и как откладывать вызов функции на несколько кадров. Это базовый набор инструментов для любого гаджета или виджета.

## Что это такое

В Recoil нет `require`/`package`, как в обычном Lua: код подключается через виртуальную файловую систему (`VFS.Include`, `VFS.LoadFile`) или через локальные обёртки базовых обработчиков. Ошибки обрабатываются стандартными `pcall`/`xpcall` и перехватываются движком на границе call-in'ов. Для вывода сообщений используется `Spring.Echo`/`Spring.Log`, а для отложенного выполнения — `Script.DelayByFrames`.

## Модульность: `require` и `VFS.Include`

### `require` нет на уровне движка

Движок **не открывает** библиотеку `package` (`LuaLibs::OpenSynced`/`OpenUnsynced` открывают только `base`, `math`, `table`, `string`, а unsynced — ещё `io`, `os`, `debug`). Глобальная функция `require` в C++-инициализации split-контекстов явно удаляется: [VERIFIED_SOURCE] [VERIFIED_RUNTIME]

В рантайме (probe `reports/runtime/probe-lua-facts.log`: `LuaRules` synced/unsynced и `LuaUI`) `require == nil`; `package == nil` в synced `LuaRules`; для `LuaIntro`/`LuaMenu` это следует из исходников (`LuaIntro` в переопределённом `LuaIntro/main.lua` без `LuaHandler/Utilities/utils.lua`). [VERIFIED_RUNTIME] [VERIFIED_SOURCE]

Исключение — **Lua-хелпер поверх VFS**, не часть движка: `cont/base/springcontent/LuaHandler/Utilities/utils.lua` определяет глобальную `require(filename, _level)`, которая ищет файл в `LUA_DIRNAME/Utilities/` или `LuaHandler/Utilities/`, кэширует окружение и копирует экспортированные значения в окружение вызывающего. Этот файл подключается, например, штатным `LuaIntro/main.lua` перед `LuaHandler/handler.lua`. [VERIFIED_SOURCE]

В штатном `LuaUI` подключается другой `cont/LuaUI/utils.lua`: он определяет `include(filename, envTable)`, но не `require`; поэтому в `LuaUI` `require` остаётся `nil`. [VERIFIED_SOURCE] [VERIFIED_RUNTIME]

### `VFS.Include(filename, env?, mode?)`

Основной способ подключения кода в Recoil — `VFS.Include`:

- читает файл через VFS с учётом режима (`mode`), компилирует `luaL_loadbuffer` и запускает;
- если передан `env` (таблица), чанк получает это окружение через `setfenv`; если `env` не передан — используется окружение вызывающей функции (текущий `getfenv`);
- возвращает значения, возвращённые чанком (`lua_pcall` с `LUA_MULTRET`);
- при ошибке чтения/компиляции/выполнения выбрасывает Lua-ошибку с префиксом `[LuaVFS::Include(synced=...)]`. [VERIFIED_SOURCE]

```lua
-- Подключить модуль в своё окружение (глобалы модуля попадут в текущее окружение)
VFS.Include("LuaRules/Config.lua")

-- Подключить в отдельное окружение и получить результат
local env = setmetatable({}, { __index = _G })
local mod = VFS.Include("LuaRules/MyModule.lua", env)
Spring.Echo(mod and mod.version or "no return")
```

Важные детали:

- В synced-контекстах без dev mode запрещены режимы `VFS.RAW` и `VFS.MENU`; по умолчанию используется `VFS.ZIP` (`M m e b`). В unsynced по умолчанию `SPRING_VFS_RAW_FIRST` (`r` + ZIP). [VERIFIED_SOURCE]
- `VFS.Include` использует `luaL_loadbuffer` (не privileged), поэтому байткод в файле не принимается по умолчанию. [VERIFIED_SOURCE]
- `VFS.LoadFile(filename, mode?)` возвращает содержимое как строку (или `nil`, если файла нет); его удобно комбинировать с `loadstring`. [VERIFIED_SOURCE]
- В базовых обработчиках `gadget.include(f)`/`widget.include(f)` — обёртки над `VFS.Include` с окружением аддона; в unit-скриптах `include(f)` читает файл относительно `scripts/` и кэширует чанк, меняя ему окружение через `setfenv`. [VERIFIED_SOURCE]

### Другие файловые функции

- `VFS.FileExists(filename, mode?)`, `VFS.DirList(dir, pattern?, mode?, recursive?)`, `VFS.SubDirs(dir, pattern?, mode?, recursive?)` — чтение VFS. [VERIFIED_SOURCE]
- `VFS.UseArchive(archiveName, fn)` — временно подключает архив, выполняет функцию, отключает архив; только unsynced. [VERIFIED_SOURCE]
- `VFS.MapArchive`/`VFS.UnmapArchive` в этой версии **не экспортируются** (закомментированы из-за sync-небезопасности, см. комментарий в `LuaVFS.cpp`); `VFS.CompressFolder` — только unsynced. [VERIFIED_SOURCE]

### `dofile`, `loadfile`, `loadstring`

| Контекст | `dofile` | `loadfile` | `loadstring` | Примечание |
|---|---|---|---|---|
| `LuaRules`/`LuaGaia` synced | удалён | удалён | обёртка `CLuaHandle::LoadStringData` | `require`, `loadlib` удалены. [VERIFIED_SOURCE] |
| `LuaRules`/`LuaGaia` unsynced | удалён | удалён | обёртка `CLuaHandle::LoadStringData` | `Script.Kill` также удалён. [VERIFIED_SOURCE] |
| `LuaUI` | есть (stdlib) | есть (stdlib) | обёртка `LoadStringData` | `require` нет (подтверждено runtime); `package` не открывается (по исходникам). [VERIFIED_SOURCE] [VERIFIED_RUNTIME] |
| `LuaMenu` | есть (stdlib) | есть (stdlib) | стандартная Lua 5.1 | `OpenUnsynced` без замены `loadstring`. [VERIFIED_SOURCE] |
| `LuaIntro` | есть (stdlib) | есть (stdlib) | стандартная Lua 5.1 | аналогично; штатный `main.lua` дополнительно подключает Lua-хелперы. [VERIFIED_SOURCE] |

`CLuaHandle::LoadStringData`:

```lua
local fn, err = loadstring(source, chunkName, envTable) -- envTable опционально
if not fn then
  Spring.Log("mod", LOG.ERROR, err)
  return
end
fn() -- LoadStringData уже выставил окружение: envTable или окружение вызова
```

- при синтаксической ошибке возвращает `nil, errorMessage`;
- при успехе возвращает функцию с `fenv`, равным третьему аргументу-таблице, либо окружению вызывающего кода (`PushCurrentFuncEnv`);
- принимает bytecode только если `CLuaHandle::GetDevMode()` истинно (privileged parser). [VERIFIED_SOURCE]

## Обработка ошибок в Lua

### Базовые механизмы

```lua
error("boom")                 -- ошибка со строкой
error({ code = 42 }, 0)      -- таблица-объект ошибки (level=0 не добавляет позицию)
assert(cond, "message")      -- если cond ложно, бросает ошибку

local ok, result = pcall(function()
  return 1 + "2"              -- ошибка приведения типов
end)
-- ok == false, result == строка ошибки

local ok2, a, b = pcall(function() return 1, 2 end)
-- ok2 == true, a == 1, b == 2
```

- `pcall(f, ...)` возвращает `true` + результаты функции либо `false` + объект ошибки. [VERIFIED_SOURCE]
- `xpcall(f, errHandler)` в Lua 5.1 принимает только функцию и обработчик (без дополнительных аргументов); обработчик вызывается на стеке до разворачивания, поэтому может построить traceback. [VERIFIED_SOURCE]
- `error(msg, level)` с `level > 0` добавляет к строке позицию (`file:line:`); `level=0` — без позиции. [VERIFIED_SOURCE]
- `assert(v, msg)` возвращает все аргументы при истинности `v`. [VERIFIED_SOURCE]

### `debug` и traceback

- В unsynced (`LuaRules`/`LuaGaia` draw, `LuaUI`, `LuaMenu`, `LuaIntro`) открывается полная стандартная библиотека `debug` (`luaopen_debug`). [VERIFIED_SOURCE]
- В `LuaRules`/`LuaGaia` unsynced и `LuaUI` к `debug` добавляются функции эмуляции ввода `emulateKeyPress`, `emulateKeyRelease`, `emulateMousePress`, `emulateMouseRelease`, `emulateMouseMove`, `emulateMouseWheel`, `clearEmulatedInput` (`LuaDebugExtra::PushEntries`). [VERIFIED_SOURCE]
- В `LuaIntro`/`LuaMenu` стандартный `debug` открыт, но `LuaDebugExtra` не подключается (по исходникам). [VERIFIED_SOURCE]
- В synced глобальная `debug` по умолчанию не содержит функций (`debug.traceback == nil` проверено runtime): движок при создании handle открывает `luaopen_debug`, копирует `traceback` в registry и выгружает библиотеку (`PushTracebackFuncToRegistry`), а `EnactDevMode` создаёт пустую таблицу `debug` при выключенном dev mode; в dev mode библиотека включается. [VERIFIED_SOURCE] [VERIFIED_RUNTIME]
- Движок использует `debug.traceback`, если он есть в глобальной таблице, иначе — функцию из registry (`LuaUtils::PushDebugTraceback`). [VERIFIED_SOURCE]

### Ошибки в call-in'ах

- Вызовы call-in'ов оборачиваются в `lua_pcall` с error-функцией traceback (`RunCallInTraceback`), после вызова GC останавливается (`LUA_GCSTOP`). [VERIFIED_SOURCE]
- При ошибке логируется `[<handle>::RunCallInTraceback] error=... trace=...`; для synced-ошибок (`LUA_ERRRUN`) добавляется запись в сетевой лог клиента. [VERIFIED_SOURCE]
- При `LUA_ERRMEM` движок вызывает `CollectGarbage(true)` и помечает handle на удаление (`KillActiveHandle`); ошибка выполнения одного call-in'а обычного handle не роняет процесс, но может привести к удалению аддона/виджета (см. ниже). [VERIFIED_SOURCE]
- Базовый `gadgets.lua` не оборачивает call-in'ы гаджетов в `pcall` (`SAFEWRAP = 0`, `SafeWrapGadget` не вызывается при загрузке), поэтому ошибка гаджета поднимается в глобальный `gadgetHandler:*` и логируется движком. [VERIFIED_SOURCE]
- Базовый `widgets.lua` оборачивает call-in'ы виджетов в `SafeWrapWidget` (`SAFEWRAP = 1`): при ошибке виджет удаляется (`RemoveWidget`), а ошибка логируется (кроме `Shutdown`, где логируется без удаления). [VERIFIED_SOURCE]

## Логирование

### `Spring.Echo` и `Spring.Log`

- `Spring.Echo(...)` пишет сообщение в лог/консоль движка (не в `stdout` напрямую), преобразуя каждый аргумент через `tostring` и разделяя `", "`. [VERIFIED_SOURCE]
- `Spring.Log(section, level, ...)` требует **как минимум 3 аргумента** (секция, уровень, хотя бы одно сообщение) и иначе бросает ошибку `Incorrect arguments to Spring.Log(...)`. Уровень можно задать числом или строкой (`debug`, `info`, `notice`, `deprecated`, `warning`, `error`, `fatal`) или константой из `LOG` (`LOG.DEBUG = 20`, `LOG.INFO = 30`, `LOG.NOTICE = 35`, `LOG.DEPRECATED = 37`, `LOG.WARNING = 40`, `LOG.ERROR = 50`, `LOG.FATAL = 60`). [VERIFIED_SOURCE]
- `Spring.SetLogSectionFilterLevel(section, level)` настраивает фильтр секции во время выполнения (доступен в контекстах, где подключён `LuaUnsyncedCtrl`: Rules/Gaia/UI/Menu/Intro). [VERIFIED_SOURCE]
- `print(...)` — стандартная функция Lua, пишет в `stdout` через `fputs`, не в лог-секции движка; для отладки в Recoil используйте `Spring.Echo`/`Spring.Log`. [VERIFIED_SOURCE]

```lua
Spring.Echo("speed =", 12.5, "active =", true)
Spring.Log("mywidget", LOG.WARNING, "timeout after", 3, "seconds")
```

Таблица `LOG` доступна во всех контекстах (в `LuaUI`, `LuaRules`, `LuaGaia`, `LuaIntro`, `LuaMenu` она добавляется через `LuaUtils::PushLogEntries`). [VERIFIED_SOURCE]

## `Script.DelayByFrames`

```lua
Script.DelayByFrames(30, function(a, b)
  Spring.Echo("later:", a, b)
end, "hello", 42)
```

- Первый аргумент — положительное целое число кадров (`<= 0` → ошибка), второй — функция; остальные аргументы сохраняются в registry через `luaL_ref` и передаются функции при вызове. [VERIFIED_SOURCE]
- Вызов планируется на `gs->GetLuaSimFrame() + frameDelay` (`frameNum * (frameNum > 0)`); выполняется в `CLuaHandle::GameFrame` **до** вызова Lua-callin'а `GameFrame` этого handle. [VERIFIED_SOURCE]
- Доступно во всех контекстах, где есть таблица `Script` (все `CLuaHandle` контексты). [VERIFIED_SOURCE]
- Ошибка, брошенная отложенной функцией, проходит через `RunCallInTraceback` и логируется; сама функция вызывается один раз (refs освобождаются). [VERIFIED_SOURCE]
- Для периодических задач используйте `GameFrame`/таймеры, а не рекурсивный `DelayByFrames` без необходимости; помните, что в synced счётчик кадров детерминирован, а в unsynced привязан к `GetLuaSimFrame` (симуляционному кадру). [PARTIAL]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `attempt to call global 'require' (a nil value)` | `package` не открывается, `require` нет. | Используйте `VFS.Include`; в штатном `LuaIntro`/`LuaMenu` — Lua-хелпер `utils.lua`. |
| `VFS.Include` не находит файл в synced | Без dev mode `VFS.RAW`/`VFS.MENU` запрещены. | Кладите файл в архив игры (`VFS.ZIP`) или включайте dev mode локально. |
| `attempt to call global 'dofile' (a nil value)` | В split-контекстах `dofile`/`loadfile` удалены. | Используйте `VFS.Include` или `loadstring(VFS.LoadFile(...))`. |
| `Spring.Log("tag", "сообщение")` падает | Нужны минимум 3 аргумента: секция, уровень, сообщение. | Пишите `Spring.Log("tag", LOG.INFO, "сообщение")`. |
| В synced `debug.traceback == nil` | Библиотека `debug` в synced по умолчанию пуста. | Проверяйте `debug and debug.traceback`; для логов используйте `Spring.Log`. |
| Виджет исчезает после ошибки | `widgets.lua` (`SAFEWRAP = 1`) удаляет виджет при ошибке в call-in. | Смотрите лог `Error in ...` и `Removed widget: ...`; исправьте ошибку. |
| Ошибка в гаджете повторяется каждый кадр | `gadgets.lua` (`SAFEWRAP = 0`) не удаляет гаджет. | Исправьте ошибку или оберните свой код в `pcall`, чтобы не спамить лог. |
| `print` не виден в `infolog.txt` | `print` пишет в `stdout`. | Используйте `Spring.Echo`/`Spring.Log`. |
| `DelayByFrames` с нулём/отрицательным числом падает | Требуется положительное целое число кадров. | Передавайте `>= 1`. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`VFS.Include` (`LuaVFS.cpp`).** В synced режим фильтруется `ForbidModes` (остаётся `SPRING_VFS_ZIP`), в unsynced по умолчанию `SPRING_VFS_RAW_FIRST`. Функция вызывает `luaL_loadbuffer` без privileged-флага, применяет `setfenv`/`getfenv` и `lua_pcall(..., LUA_MULTRET)`, при ошибке формирует сообщение с префиксом `[LuaVFS::Include(synced=...)]`.

    **`LoadStringData` (`LuaHandle.cpp`).** Возвращает `nil, err` при ошибке компиляции; при успехе выставляет окружение из третьего аргумента или `PushCurrentFuncEnv`. `luaL_loadbuffer_privileged(..., handle->GetDevMode())` разрешает байткод только в dev mode.

    **`RunCallInTraceback` (`LuaHandle.cpp`).** Отключает FPU-исключения на время вызова, сохраняет `running`/GL-состояние, после `lua_pcall` вызывает `lua_gc(L, LUA_GCSTOP, 0)`, логирует ошибки и добавляет synced `LUA_ERRRUN` в клиентский netlog; `LUA_ERRMEM` приводит к `CollectGarbage(true)` и `KillActiveHandle`.

    **Ошибки в обработчиках.** `gadgets.lua` имеет `SAFEWRAP = 0` (ошибка пробрасывается в `gadgetHandler:*`), `widgets.lua` — `SAFEWRAP = 1` (`SafeWrapWidget`/`SafeWrapFunc` вызывают `pcall`, при ошибке `RemoveWidget`).

    **`Script.DelayByFrames` (`LuaHandle.cpp`).** Функция и аргументы сохраняются через `luaL_ref` в registry; кадр выполнения — `gs->GetLuaSimFrame() + frameDelay`; вызов происходит в `CLuaHandle::GameFrame` до Lua-callin'а `GameFrame`; после вызова refs освобождаются.

    **Логирование.** `Spring.Echo`/`Spring.Log` реализованы в `LuaUtils.cpp`: `Spring.Log` при `args < 3` вызывает `luaL_error("Incorrect arguments to Spring.Log(...)")`, уровень разбирается из числа/строки/константы.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - `require`/`package` и VFS: [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaHandleSynced.cpp:96-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaHandleSynced.cpp:447-450](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L447), [utils.lua:22-30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/utils.lua#L22), [utils.lua:58-96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/utils.lua#L58), [LuaIntro/main.lua:52-55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaIntro/main.lua#L52), [utils.lua:49-55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/utils.lua#L49), [LuaUI/main.lua:16-25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L16).
    - `VFS.Include` и файловые функции: [LuaVFS.cpp:281-375](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L281), [LuaVFS.cpp:253-261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253), [VFSModes.h:6-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6), [LuaVFS.cpp:343-348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L343), [LuaVFS.cpp:392-430](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L392), [gadgets.lua:290-292](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L290), [widgets.lua:508-508](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L508), [unit_script.lua:667-685](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L667), [LuaVFS.cpp:455-575](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L455), [LuaVFS.cpp:643-689](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L643), [LuaVFS.cpp:239-244](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L239).
    - `dofile`/`loadfile`/`loadstring`: [LuaHandleSynced.cpp:447-462](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L447), [LuaHandleSynced.cpp:96-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaUI.cpp:104-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104), [LuaMenu.cpp:70-77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaIntro.cpp:69-73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L69), [LuaHandle.cpp:579-605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L579), [lua_privileges.cpp:7-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lua_privileges.cpp#L7).
    - Ошибки: [lbaselib.cpp:386-394](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L386), [lbaselib.cpp:396-405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L396), [lbaselib.cpp:81-91](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L81), [lbaselib.cpp:346-351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L346).
    - `debug`: [LuaLibs.cpp:38-43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38), [LuaDebugExtra.cpp:41-52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L41), [LuaHandleSynced.cpp:136](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L136), [LuaUI.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L132), [LuaIntro.cpp:76-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76), [LuaMenu.cpp:80-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L80), [LuaHandle.cpp:120-130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L120), [LuaHandle.cpp:2480-2513](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2480), [LuaHandleSynced.cpp:541-545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L541), [LuaUtils.cpp:1516-1542](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1516).
    - Call-in'ы и ошибки обработчиков: [LuaHandle.cpp:354-469](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354), [LuaHandle.cpp:461-466](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L461), [LuaHandle.cpp:495-515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L495), [LuaHandle.cpp:504-515](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L504), [gadgets.lua:20-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L20), [gadgets.lua:416-433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L416), [gadgets.lua:470-488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L470), [widgets.lua:35-40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L35), [widgets.lua:620-705](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L620).
    - Логирование: [LuaUtils.cpp:1337-1409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1337), [LuaUtils.cpp:1411-1496](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1411), [LuaUnsyncedCtrl.cpp:4458-4470](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4458), [lbaselib.cpp:31-50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L31), [LuaHandle.cpp:4514-4547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514), [LuaUI.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L140), [LuaMenu.cpp:94](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L94), [LuaIntro.cpp:95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L95).
    - `DelayByFrames`: [LuaHandle.cpp:4681-4707](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681), [LuaHandle.cpp:834-872](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L834), [GlobalSynced.h:42-42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalSynced.h#L42), [LuaHandle.cpp:4514-4532](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514), [LuaHandle.cpp:855-870](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L855).
    - Runtime-факты о `require`/`dofile`/`debug`: `reports/runtime/probe-lua-facts.log`.

## Связанные материалы

- [lua-cpp-interaction.md](lua-cpp-interaction.md) — почему ошибки и стек устроены именно так.
- [sandboxing-security.md](sandboxing-security.md) — ограничения `dofile`/`loadfile`/`io`/`os`.
- [limitations.md](limitations.md) — что отсутствует по сравнению со стандартным Lua.
- [debugging-performance.md](debugging-performance.md) — практическая отладка и профилирование.

## Следующий шаг

Перейдите к [памяти, сборке мусора и лимитам](memory-gc.md).

<div class="lesson-nav" markdown>

[← Назад: корутины](coroutines.md){ .md-button }

[Далее: память и сборка мусора →](memory-gc.md){ .md-button .md-button--primary .lesson-next }

</div>
