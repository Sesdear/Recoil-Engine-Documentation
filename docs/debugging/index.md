# Отладка и диагностика

Откройте свежий `infolog.txt` и найдите первую ошибку, а не последнюю строку перед выходом. Запишите, после какого действия она появляется. При проблеме с загрузкой отключайте или возвращайте последнее изменение по одному.

В этом разделе собраны практические приёмы диагностики Recoil Engine
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): где искать
логи, как включить подробные секции, как поймать ошибку Lua, стек C++ или
desync. Цель — быстро сузить круг причин и собрать данные для отчёта об ошибке.
Поведение движка подтверждено по pinned-исходникам (`VERIFIED_SOURCE`), флаги и
версии — запуском бинарника (`VERIFIED_RUNTIME`), внешние инструменты в этом
окружении не запускались (`PARTIAL`).

## С чего начать отладку

1. **Найдите `infolog.txt`.** Он пишется в writable data-dir (движок делает
   `chdir` в него): это каталог из `--write-dir`/`SPRING_WRITEDIR`, иначе
   `~/.spring` или portable/install каталог. Там же `cache/`, `demos/`,
   `Saves/`.
2. **Зафиксируйте версию:** `spring --sync-version` (или `--version`) — в
   2026.11.11 `spring version 2026.11.11` / `spring-headless version
   2026.11.11 (Headless)` (`VERIFIED_RUNTIME`).
3. **Увеличьте детализацию логов:** `LogSections` в `springsettings.cfg`
   (например, `VFS:30,ArchiveScanner:30,Model:30,Texture:30,LuaVFS:...`);
   `infolog.txt` в начале уже печатает список доступных/включённых секций
   ([logging.md](logging.md)).
4. **Проверьте, воспроизводится ли проблема с `--safemode` / на чистом
   data-dir** (`--isolation --isolation-dir`). Это помогает отделить конфиг,
   игру/карту и сторонние файлы.
5. **Сохраняйте сырые данные:** `infolog.txt`, `startscript.txt`,
   `springsettings.cfg`, список архивов/checksum, шаги воспроизведения.

## Инструменты

| Инструмент | Что даёт | Когда использовать | Подробнее |
|---|---|---|---|
| `infolog.txt` + stdout | Версия, конфиг, загрузка, ошибки, traceback | Всегда — первый источник | [logging.md](logging.md) |
| `LogSections`, `SPRING_LOG_SECTIONS` | Подробности по подсистемам (VFS, Model, Piece, LuaVFS, ...) | Нужно увидеть скрытые детали загрузки/рендера | [logging.md](logging.md) |
| `Spring.Log`, `Spring.Echo` | Собственные сообщения из Lua в лог | Отладка гаджетов, виджетов, unit script | [logging.md](logging.md) |
| `--write-dir`, `--isolation`, `--isolation-dir`, `--safemode` | Чистый запуск и изоляция конфига/контента | Проверка «виноват ли конфиг/мод/драйвер» | [logging.md](logging.md), [../configuration/springsettings.md](../configuration/springsettings.md) |
| `/debug`, `CTimeProfiler` | Встроенный профайлер и overlay | Тормозит симуляция или рендер | [profilers.md](profilers.md) |
| Tracy | CPU/GPU/память, зоны, VRAM | Глубокая оптимизация (нужна сборка с `TRACY_ENABLE`) | [profilers.md](profilers.md), [../performance/profiling.md](../performance/profiling.md) |
| GDB / LLDB, `perf` | Стеки, точки останова, сэмплирование | Падения, зависания, C++-нагрузка | [cpp-crash.md](cpp-crash.md), [profilers.md](profilers.md) |
| CrashHandler, Watchdog | Автоматический stack trace при сигнале/зависании | Процесс упал или перестал отвечать | [cpp-crash.md](cpp-crash.md) |
| ASan, Valgrind | Поиск повреждений памяти и утечек | Воспроизводимое падение/рост памяти | [memory-leaks.md](memory-leaks.md) |
| `/DumpState`, `--calc-checksum`, `--sync-version` | Дампы состояния, checksum архивов, sync-версия | Desync и несовпадение версий/контента | [desync-debugging.md](desync-debugging.md) |

## Схема выбора инструмента

```mermaid
flowchart TD
    A["Проблема"] --> B["infolog.txt и stdout"]
    B --> C{"Тип проблемы"}
    C -->|"Lua ошибка"| D["lua-errors.md"]
    C -->|"Падение/зависание"| E["cpp-crash.md"]
    C -->|"Низкий FPS/лаг"| F["profilers.md + ../performance/profiling.md"]
    C -->|"Desync"| G["desync-debugging.md"]
    C -->|"Память"| H["memory-leaks.md"]
    C -->|"Контент/модели/форматы"| I["../troubleshooting/index.md"]
```

## Разделы

| Страница | О чём |
|---|---|
| [logging.md](logging.md) | `infolog.txt`, уровни и секции логов, `LogSections`, `LogFlushLevel`, `RotateLogFiles`, `Spring.Log`/`Echo` |
| [lua-errors.md](lua-errors.md) | Ошибки загрузки/выполнения Lua, traceback, sandbox, отладка виджетов/гаджетов |
| [cpp-crash.md](cpp-crash.md) | Исключения, assertions, CrashHandler, Watchdog, debug/ASan/Valgrind сборки, GDB/LLDB |
| [profilers.md](profilers.md) | Встроенный `CTimeProfiler`, `/debug`, Tracy, GDB/perf |
| [desync-debugging.md](desync-debugging.md) | Sync checksums, `DumpState`, `/fakedesync`, причины desync |
| [memory-leaks.md](memory-leaks.md) | Память Lua/нативная, mimalloc, ASan/Valgrind, ограничения инструментов |

## Практический пример: где упал Lua-гаджет

Допустим, гаджет перестал работать после правки, а в логе нет явной ошибки.

1. Запустите игру с изолированным каталогом записи и секциями Lua/VFS:

   ```bash
   SPRING_LOG_SECTIONS="LuaVFS:20,VFS:30" ./spring \
     --isolation --isolation-dir /path/to/data \
     --write-dir /tmp/opencode/out startscript.txt
   ```

2. Оберните подозрительный вызов в `pcall` и пишите ошибку с именем контекста
   (фрагмент для `LuaRules/Gadgets/my_debug.lua`):

   ```lua
   local function dbg(...)
       local parts = {}
       for i = 1, select("#", ...) do
           parts[#parts + 1] = tostring(select(i, ...))
       end
       Spring.Log("MyGadget", LOG.INFO, table.concat(parts, " "))
   end

   function gadget:GameFrame(frame)
       if frame % 300 ~= 0 then return end
       local ok, err = pcall(function()
           -- подозрительный код
       end)
       if not ok then
           dbg("GameFrame error:", Script.GetName(), err)
       end
   end
   ```

3. Откройте `/tmp/opencode/out/infolog.txt` и ищите строки `MyGadget`,
   `[Internal Lua error: Call failure]` и `stack traceback:`. Для точной
   настройки повторов и сброса лога на диск см. [logging.md](logging.md).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Не получается найти `infolog.txt` | Движок пишет лог в writable data-dir, а не в текущий каталог запуска | Задайте `--write-dir /path` или проверьте `~/.spring`/`SPRING_WRITEDIR` |
| Нужная секция не появилась в логе | Имя секции не совпало с зарегистрированным | Сверьтесь с блоком `<Log Sections>` в начале `infolog.txt`; имена регистронезависимы |
| Ошибка Lua «пропала» | `pcall`/`xpcall` перехватил её без логирования, либо код выполняется не в том контексте | Логируйте `err` и `Script.GetName()`; проверяйте synced/unsynced-контекст |
| Лог обрывается после падения | `LogFlushLevel` по умолчанию 50: warning'и не сбрасываются на диск сразу | Уменьшите `LogFlushLevel` (например, до 40) |
| Повторяющиеся сообщения пропадают | В старых конфигах/сборках действовал `LogRepeatLimit` (ранее по умолчанию 10) | В 2025.06+ значение по умолчанию `0` (без ограничения); проверьте конфиг |
| `Incorrect arguments to Spring.Log` | Не хватает аргументов или неверный уровень | Используйте `Spring.Log(section, level, ...)`, например `Spring.Log("MyGadget", LOG.INFO, msg)` |
| В synced-коде нельзя писать файл через `io` | Synced sandbox не содержит `io`/`os` | Логируйте через `Spring.Log` или отправляйте данные в unsynced через `SendToUnsynced` |
| Визуальная проблема не видна в `spring-headless` | Headless не рендерит кадр | Для визуальных проблем запускайте обычный `spring` (или `--background-window`) |
| `./spring --list-ceg-classes` завершается кодом 139 | Известный дефект официального бинарника 2026.11.11 (`VERIFIED_RUNTIME`) | Не используйте команду; берите список CEG-классов из контента/документации |

## Известный дефект pinned runtime

`./spring --list-ceg-classes` в официальном бинарнике 2026.11.11 завершается
**segfault** (код 139 / SIGSEGV), stdout пуст; снимок
`inventory/runtime/ceg-classes.json` имеет размер 0 байт. Это подтверждено
запуском (`VERIFIED_RUNTIME`), не используйте вывод этой команды и не
считайте её рабочим инструментом.

## Связанные материалы

- [../troubleshooting/index.md](../troubleshooting/index.md) — каталог типовых
  проблем.
- [../performance/index.md](../performance/index.md) — производительность.
- [../configuration/springsettings.md](../configuration/springsettings.md) —
  где искать конфиг и data-dir.
- [../configuration/commands.md](../configuration/commands.md) — команды
  движка (генерируемый справочник).
- [../migration/from-spring.md](../migration/from-spring.md) — удалённые и
  изменённые API, если ошибка появилась после обновления.

??? info "Источники и проверка достоверности"
    - Версия и флаги бинарника: `inventory/runtime/version.txt`,
      `inventory/runtime/headless-version.txt`, `inventory/runtime/help.txt`
      (`VERIFIED_RUNTIME`).
    - Дефект `--list-ceg-classes`: снимок `inventory/runtime/ceg-classes.json`
      (0 байт) и запуск официального бинарника 2026.11.11 (`VERIFIED_RUNTIME`).
    - Пути логов и поведение секций: `rts/System/LogOutput.cpp`,
      `rts/System/Log/Level.h`, `rts/Lua/LuaUtils.cpp` (`VERIFIED_SOURCE`).
    - Команды GDB/Tracy/ASan: `doc/site/content/development/*`,
      `rts/System/TimeProfiler.*`, `rts/lib/CMakeLists.txt`; в этом окружении не
      запускались (`PARTIAL`).

## Следующий шаг

Если проблема уже известна или нужен готовый рецепт по симптому, переходите к
каталогу типовых проблем: [../troubleshooting/index.md](../troubleshooting/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Инструменты](../tools/index.md){ .md-button }

[Далее: устранение проблем →](../troubleshooting/index.md){ .md-button .md-button--primary .lesson-next }

</div>
