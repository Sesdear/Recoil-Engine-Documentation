# Отладка и профилирование Lua

Практическое руководство по диагностике ошибок, логированию, dev mode и измерению производительности Lua-кода в Recoil Engine 2026.11.11 (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Страница помогает выбрать подходящий инструмент для конкретного контекста (`LuaRules`, `LuaUI`, `LuaMenu`, `LuaIntro`) и не путать возможности synced- и unsynced-состояний.

Все имена API и условия доступности сверены с исходниками pinned commit; отдельные пометки `VERIFIED_RUNTIME` относятся к фактам, зафиксированным в `reports/runtime/probe-lua-facts.log` (`LuaRules` synced/unsynced и `LuaUI`; `LuaIntro`/`LuaMenu` в probe не входили; см. [index.md](index.md)).

## Что это такое

**Отладка** — поиск причины ошибки или странного поведения: логи, traceback, `pcall`/`xpcall`, dev mode. **Профилирование** — измерение времени и памяти: встроенный `CTimeProfiler`, ручной замер через `os.clock`, диагностика памяти и GC.

## Зачем это нужно

В RTS-игре Lua-код выполняется каждый кадр на сотнях юнитов. Ошибка в `DrawScreen` может удалить виджет, `Spring.Log` с неверным числом аргументов — упасть в call-in'е, а тяжёлая таблица в `SendToUnsynced` — вызвать лаг или OOM. Правильный инструмент экономит часы поиска.

## Диагностика по шагам

```mermaid
flowchart TD
    A["Симптом: ошибка, странное поведение или лаг"] --> B{"Где выполняется код?"}
    B -->|"synced"| C["Spring.Echo / Spring.Log<br/>и проверить контекст через Script.GetSynced()"]
    B -->|"unsynced"| D["Spring.Echo / Spring.Log<br/>полный debug.traceback"]
    C --> E{"Ошибка в call-in?"}
    D --> E
    E -->|"да"| F["Найти traceback в логе движка<br/>или обернуть участок в xpcall"]
    E -->|"нет"| G{"Проблема с производительностью или памятью?"}
    G -->|"да"| H["GetProfilerRecordNames / TimeRecord<br/>GetLuaMemUsage / GetSyncedGCInfo"]
    G -->|"нет"| I["Проверить VFS и LuaDevMode<br/>только локально для отладки"]
```

## Логирование

### `Spring.Echo` и `Spring.Log`

- `Spring.Echo(...)` выводит значения в консоль/лог движка, преобразуя каждый аргумент через `tostring` и разделяя аргументы запятой с пробелом; это основной способ быстрой отладки. [VERIFIED_SOURCE]
- `Spring.Log(section, level, ...)` требует **минимум три аргумента**: имя секции, уровень и хотя бы одно сообщение. Уровень можно передать числом или строкой (`debug`, `info`, `notice`, `deprecated`, `warning`, `error`, `fatal`) или константой `LOG.*` (`LOG.DEBUG = 20`, `LOG.INFO = 30`, `LOG.NOTICE = 35`, `LOG.WARNING = 40`, `LOG.ERROR = 50`, `LOG.FATAL = 60`). [VERIFIED_SOURCE]
- В doc-комментарии `Spring.Log` уровень помечен как необязательный со значением по умолчанию `notice`, однако реализация читает уровень как обязательный второй аргумент и при `args < 3` выбрасывает ошибку. В коде всегда передавайте уровень явно. [VERIFIED_SOURCE]
- `Spring.SetLogSectionFilterLevel(section, level)` включает и настраивает фильтр уровня для указанной секции; это позволяет включить `LOG.DEBUG` только для своего аддона, не меняя глобальный порог. [VERIFIED_SOURCE]
- `print(...)` — стандартная функция Lua, которая пишет в `stdout` через `fputs`, а не в лог-секции движка; для отладки в игре используйте `Spring.Echo`/`Spring.Log`. [VERIFIED_SOURCE]

```lua
-- В LuaUI-виджете или unsynced-гаджете: отдельная секция и её debug-уровень
if Spring.SetLogSectionFilterLevel then
  Spring.SetLogSectionFilterLevel("myaddon", LOG.DEBUG)
end

local function debugLog(...)
  Spring.Log("myaddon", LOG.DEBUG, ...)
end

debugLog("started; value =", 42)

-- Обычное информационное сообщение без изменения фильтров
Spring.Log("myaddon", LOG.INFO, "initialized")
```

Секция задаётся произвольной строкой; используйте уникальное имя аддона, чтобы отфильтровать его сообщения в общем логе. [VERIFIED_SOURCE]

## Ошибки и трассировка

### Что доступно для `pcall`/`xpcall`

- `pcall(f, ...)` возвращает `true` и результаты `f` либо `false` и объект ошибки; `xpcall(f, errHandler)` в Lua 5.1 принимает только функцию и обработчик и вызывает обработчик до разворачивания стека. [VERIFIED_SOURCE]
- В unsynced-контекстах (`LuaRules`/`LuaGaia` draw и `LuaUI` — подтверждено runtime; `LuaMenu`, `LuaIntro` — по исходникам) открыта стандартная библиотека `debug`, включая `debug.traceback`. В synced `LuaRules`/`LuaGaia` таблица `debug` по умолчанию пуста: `debug.traceback == nil` (проверено в рантайме). [VERIFIED_SOURCE] [VERIFIED_RUNTIME]
- Движок сохраняет функцию `debug.traceback` в registry при создании handle и использует её для трассировки ошибок call-in'ов даже тогда, когда глобальная `debug` в synced пуста. [VERIFIED_SOURCE]
- Необработанная ошибка в call-in'е перехватывается движком и записывается в лог вместе с traceback. Базовый обработчик виджетов (`SAFEWRAP = 1`) дополнительно удаляет виджет после ошибки, а обработчик гаджетов (`SAFEWRAP = 0`) пробрасывает ошибку в диспетчер без автоматического удаления гаджета. [VERIFIED_SOURCE]

### Безопасный обработчик ошибок

Пример работает в обоих типах контекстов: в unsynced используется `debug.traceback`, в synced он отсутствует и остаётся только текст ошибки.

```lua
local function formatError(err)
  if debug and debug.traceback then
    return debug.traceback(tostring(err), 2)
  end
  return tostring(err)
end

local ok, result = xpcall(function()
  error("expected failure")
end, formatError)

if not ok then
  Spring.Log("myaddon", LOG.ERROR, result)
end
```

Для синтаксических ошибок загрузки файлов и для `loadstring` проверяйте возвращаемые значения (`loadstring` возвращает `nil, errorMessage`); подробнее — в [modules-errors.md](modules-errors.md). [VERIFIED_SOURCE]

## Dev mode (`LuaDevMode`)

- Флаг читается из modoption `GAME\ModOptions\LuaDevMode` (по умолчанию `0`) и передаётся в `CLuaHandle::SetDevMode` при загрузке Lua. [VERIFIED_SOURCE]
- В dev mode:
  - в начало режимов загрузки entry-файлов split-handle добавляется `VFS.RAW`, а `VFS::GetModes` перестаёт запрещать `RAW`/`MENU` для synced; [VERIFIED_SOURCE]
  - в synced включается полная библиотека `debug` через `luaopen_debug`; [VERIFIED_SOURCE]
  - `loadstring` разрешает bytecode (`luaL_loadbuffer_privileged` с флагом dev mode); [VERIFIED_SOURCE]
  - `Script.GetGlobal()` и `Script.GetRegistry()` возвращают соответствующие таблицы; вне dev mode они ничего не возвращают. [VERIFIED_SOURCE]
- `Spring.IsDevLuaEnabled()` возвращает значение флага dev mode (в контекстах, где зарегистрирован `LuaSyncedRead`; для переносимого кода проверяйте наличие функции). [VERIFIED_SOURCE]

```lua
if Spring.IsDevLuaEnabled and Spring.IsDevLuaEnabled() then
  Spring.Echo("dev mode: RAW VFS and full debug are enabled")
end
```

> Dev mode предназначен только для локальной разработки. В исходнике прямо отмечено, что функции `debug`, кроме `traceback`, небезопасны для синхронизации; кроме того, `VFS.RAW` позволяет разным клиентам читать разные файлы. Не включайте dev mode в релизных тестах и на серверах. [VERIFIED_SOURCE]

## Профилирование производительности

### Встроенный профилировщик `CTimeProfiler`

В unsynced-контекстах с `LuaUnsyncedRead` (`LuaRules`/`LuaGaia` draw и `LuaUI`) доступны функции профилировщика движка:

| Функция | Возвращает | Источник |
|---|---|---|
| `Spring.GetProfilerRecordNames()` | массив строк с именами записей профилировщика | [LuaUnsyncedRead.cpp:654-671](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L654) |
| `Spring.GetProfilerTimeRecord(name, frameData?)` | 5 значений: `total` (мс), `current` (мс), `max_dt`, `time_pct`, `peak_pct`; при `frameData = true` шестым значением — таблица длительностей по кадрам | [LuaUnsyncedRead.cpp:612-650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L612) |

Функции регистрируются в `LuaUnsyncedRead::PushEntries`, а сама таблица добавляется в `Spring` для unsynced `LuaRules`/`LuaGaia` и `LuaUI`. В synced `LuaRules`/`LuaGaia` `LuaUnsyncedRead` не подключается, а в `LuaMenu`/`LuaIntro` используются вручную ограниченные scoped-списки, в которых нет функций профилировщика. [VERIFIED_SOURCE]

```lua
-- Вызывать периодически из LuaUI или unsynced-гаджета, а не каждый кадр
local function logSlowProfiles(minTotalMs)
  local names = Spring.GetProfilerRecordNames()
  for i = 1, #names do
    local name = names[i]
    local totalMs = Spring.GetProfilerTimeRecord(name)
    if totalMs >= (minTotalMs or 1.0) then
      Spring.Log("profile", LOG.INFO, name, totalMs, "ms")
    end
  end
end

logSlowProfiles(5.0)
```

Записи `CTimeProfiler` относятся к зонам и call-in'ам самого движка, а не к каждой пользовательской Lua-функции; для собственного кода добавляйте ручные замеры и агрегируйте статистику. [PARTIAL]

### Ручной замер времени

- В unsynced (`LuaUI`, `LuaRules`/`LuaGaia` draw) доступна `os.clock()`. В Recoil она возвращает **секунды**, прошедшие с начала работы процесса (`spring_time::getelapsedtime().toSecsf()`), а не процессорное время. [VERIFIED_SOURCE]
- В synced `os` отсутствует, поэтому `os.clock()` там недоступен. Для игрового времени используйте детерминированный `Spring.GetGameSeconds()` (симуляционные секунды), но не применяйте его для оценки стоимости CPU-кода. [VERIFIED_SOURCE]
- Помните, что числа в Recoil — 32-битный `float`: при вычитании двух больших значений времени точность может снижаться, поэтому замеряйте повторяющиеся операции пачкой и держите измеряемый интервал разумным. [PARTIAL]

```lua
-- Только unsynced (LuaUI или draw.lua): оценка времени пачки операций
local start = os.clock()
local acc = 0
for i = 1, 1000000 do
  acc = acc + (i % 97)
end
local elapsed = os.clock() - start
Spring.Echo(string.format("elapsed: %.4f s, acc=%d", elapsed, acc))
```

### Память и сборка мусора

| Инструмент | Назначение | Где доступен | Источник |
|---|---|---|---|
| `Spring.GetLuaMemUsage()` | 8 значений: память и число аллокаций текущего handle, всех состояний, unsynced и synced (KB и тысячи аллокаций) | unsynced `LuaRules`/`LuaGaia`, `LuaUI`; также `LuaMenu` | [LuaUnsyncedRead.cpp:674-722](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L674), [LuaMenu.cpp:225-227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L225) |
| `Spring.GetSyncedGCInfo(collect?)` | footprint GC synced-потока в KB; при `true` запускает полную сборку | unsynced `LuaRules`/`LuaGaia`, `LuaUI` | [LuaUnsyncedRead.cpp:5502-5527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5502) |
| `Spring.GarbageCollectCtrl(...)` | настройка параметров GC для текущего `luaContextData` | контексты с `LuaUnsyncedCtrl` | [LuaUnsyncedCtrl.cpp:4473-4502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4473) |
| `/LuaGCControl [0 или 1]` | переключает частоту GC: `0` — раз в кадр (`1/f`), `1` — `30/s` | команда игры (unsynced) | [UnsyncedGameCommands.cpp:1822-1843](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1822) |

Подробное устройство GC, лимитов памяти и типичных утечек — в [memory-gc.md](memory-gc.md).

## Типичные ошибки

| Ошибка | Причина и решение |
|---|---|
| `Spring.Log("tag", "message")` падает с ошибкой | Не хватает уровня логирования; передавайте три аргумента: `Spring.Log("tag", LOG.INFO, "message")`. [VERIFIED_SOURCE] |
| `debug.traceback` равен `nil` в synced | В synced `debug` по умолчанию пуста; используйте `pcall`/`xpcall` без `debug.traceback` или включайте dev mode локально. [VERIFIED_SOURCE] [VERIFIED_RUNTIME] |
| `os.clock()` равен `nil` в synced | Библиотека `os` не открывается в synced; используйте профилировщик из unsynced или `Spring.GetGameSeconds()` для игрового времени. [VERIFIED_SOURCE] |
| `print()` ничего не показывает в игровой консоли | `print` пишет в `stdout`, а не в консоль/лог движка; используйте `Spring.Echo`/`Spring.Log`. [VERIFIED_SOURCE] |
| Изменения raw-файлов не видны в игре | Без dev mode split-handle загружает версии из архивов VFS, а `VFS.RAW` в synced запрещён; включите `LuaDevMode` локально или пересоберите архив. [VERIFIED_SOURCE] |
| Профилировщик недоступен | `GetProfiler*` есть в unsynced-контекстах с `LuaUnsyncedRead` (`LuaRules`/`LuaGaia` draw, `LuaUI`), но не в synced и не в ограниченных списках `LuaMenu`/`LuaIntro`. `GetLuaMemUsage` дополнительно доступна в `LuaMenu`. Проверяйте наличие через `if Spring.GetProfilerRecordNames then`. [VERIFIED_SOURCE] |

## Ограничения и совместимость

- Набор функций зависит от контекста: проверяйте наличие конкретного поля через `if Spring.Foo then ... end`, особенно в `LuaMenu`/`LuaIntro` с их scoped-списками. [VERIFIED_SOURCE]
- Все примеры на странице проверены статически как Lua 5.1 (LuaJIT `loadfile`), но не запускались как отдельные аддоны в игре; поведение конкретных вызовов проверяйте в своём контексте. [PARTIAL]
- Полный список ограничений языка и API — в [limitations.md](limitations.md); различия synced/unsynced — в [synced-vs-unsynced.md](synced-vs-unsynced.md).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Логирование (`LuaUtils.cpp`).** `Spring.Echo` проходит по аргументам, преобразует каждый через `tostring` и склеивает через `", "`; `Spring.Log` проверяет `args < 3` и выбрасывает `Incorrect arguments to Spring.Log(...)`, уровень принимает числом/строкой/константой `LOG`, а `Spring.SetLogSectionFilterLevel` меняет фильтр секции (`LuaUnsyncedCtrl.cpp`).

    **`debug` и call-in'ы.** `CLuaHandle::PushTracebackFuncToRegistry` временно открывает `luaopen_debug`, сохраняет `traceback` в registry и выгружает библиотеку; `CSyncedLuaHandle::EnactDevMode` подменяет `debug` пустой таблицей или открывает заново. `LuaUtils::PushDebugTraceback` берёт `debug.traceback` из `_G` или registry. `RunCallInTraceback` оборачивает call-in в `lua_pcall` с traceback-функцией, останавливает GC (`LUA_GCSTOP`) и логирует ошибки; `SAFEWRAP` в `gadgets.lua` равен `0`, в `widgets.lua` — `1`.

    **Dev mode.** `GameSetup` читает modoption `GAME\ModOptions\LuaDevMode`; `CGame::LoadLua` вызывает `SetDevMode`. `CSyncedLuaHandle::EnactDevMode` открывает полный `debug`; `CLuaHandle::LoadStringData` использует `luaL_loadbuffer_privileged(..., GetDevMode())`; `Script.GetGlobal`/`GetRegistry` проверяют `GetDevMode()`; `LuaVFS::GetModes` и `LoadFile` учитывают dev mode для `RAW`/`MENU`; `LuaUI.cpp` выбирает `RAW_FIRST`; `Spring.IsDevLuaEnabled` читает флаг в `LuaSyncedRead`.

    **Профилировщик.** `LuaUnsyncedRead::GetProfilerRecordNames`/`GetProfilerTimeRecord` обращаются к `CTimeProfiler`; записи относятся к зонам движка. `LuaUnsyncedCtrl::GarbageCollectCtrl` меняет `luaContextData::gcCtrl`; `LuaUnsyncedRead::GetLuaMemUsage`/`GetSyncedGCInfo` читают статистику пулов/GC; `/LuaGCControl` обрабатывается в `UnsyncedGameCommands`.

    **`os.clock`.** `loslib.cpp` возвращает `spring_time::getelapsedtime().toSecsf()` (секунды с запуска процесса), а не `clock()`.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Логирование: [LuaUtils.cpp:1337-1409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1337), [LuaUtils.cpp:1411-1433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1411), [LuaUtils.cpp:1448-1496](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1448), [LuaUtils.cpp:1474-1496](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1474), [LuaUtils.cpp:1482-1492](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1482), [LuaUnsyncedCtrl.cpp:4458-4471](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4458), [lbaselib.cpp:31-50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L31).
    - Ошибки и debug: [lbaselib.cpp:386-405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L386), [LuaLibs.cpp:38-43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38), [LuaHandle.cpp:120-130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L120), [LuaUtils.cpp:1516-1542](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1516), [LuaHandle.cpp:354-505](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L354), [widgets.lua:35-40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L35), [gadgets.lua:20-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L20), [LuaHandle.cpp:579-605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L579), [LuaHandleSynced.cpp:543-546](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L543).
    - Dev mode: [GameSetup.cpp:633-636](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L633), [Game.cpp:864-872](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L864), [LuaHandleSynced.cpp:2521-2526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2521), [LuaVFS.cpp:253-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253), [LuaHandleSynced.cpp:543-546](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L543), [LuaHandle.cpp:586-591](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L586), [LuaHandle.cpp:4647-4672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4647), [LuaSyncedRead.cpp:807-817](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L807), [gadgets.lua:31-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L31), [LuaIntro.cpp:76-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76), [LuaMenu.cpp:80-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L80).
    - Профилировщик: [LuaUnsyncedRead.cpp:654-671](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L654), [LuaUnsyncedRead.cpp:612-650](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L612), [LuaUnsyncedRead.cpp:107-121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L107), [LuaUI.cpp:128-131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128), [LuaHandleSynced.cpp:132-135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L132), [LuaMenu.cpp:225-278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L225), [LuaMenu.cpp:225-227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L225), [LuaIntro.cpp:201-247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L201), [LuaUnsyncedRead.cpp:612-671](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L612).
    - Время и память: [loslib.cpp:95-103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/loslib.cpp#L95), [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaSyncedRead.cpp:931-940](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L931), [luaconf.h:511-531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [LuaUnsyncedRead.cpp:674-722](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L674), [LuaUnsyncedRead.cpp:5502-5527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L5502), [LuaUnsyncedCtrl.cpp:4473-4502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4473), [UnsyncedGameCommands.cpp:1822-1843](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1822).
    - Runtime-факты: `reports/runtime/probe-lua-facts.log`.

## Связанные материалы

- [modules-errors.md](modules-errors.md) — `VFS.Include`, `loadstring`, ошибки call-in'ов и логирование.
- [memory-gc.md](memory-gc.md) — GC, `LuaMemPool`, лимиты памяти и утечки.
- [implementation.md](implementation.md) — dev mode и устройство `lua_State`.
- [synced-vs-unsynced.md](synced-vs-unsynced.md) — права, `SYNCED`, `SendToUnsynced` и desync-риски.
- [examples/README.md](examples/README.md) — минимальные примеры гаджета и виджета.

## Следующий шаг

Перейдите к [примерам Lua для Recoil](examples/README.md), чтобы увидеть готовые файлы гаджета, виджета и обмена между контекстами.
