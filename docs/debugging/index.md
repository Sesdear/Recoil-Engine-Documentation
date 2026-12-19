# Отладка и диагностика

Набор руководств по диагностике Recoil Engine 2026.11.11 (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Все утверждения о поведении
движка подтверждены по pinned исходникам, если не указано иное; команды
внешних инструментов не запускались (`PARTIAL`).

```mermaid
flowchart TD
    A[Проблема] --> B[infolog.txt и stdout]
    B --> C{Тип проблемы}
    C -->|Lua ошибка| D[lua-errors.md]
    C -->|Падение/зависание| E[cpp-crash.md]
    C -->|Низкий FPS/лаг| F[profilers.md + ../performance/profiling.md]
    C -->|Desync| G[desync-debugging.md]
    C -->|Память| H[memory-leaks.md]
    C -->|Контент/модели/форматы| I[../troubleshooting/index.md]
```

## Первые шаги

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

## Разделы

| Страница | О чём |
|---|---|
| [logging.md](logging.md) | `infolog.txt`, уровни и секции логов, `LogSections`, `LogFlushLevel`, `RotateLogFiles`, `Spring.Log`/`Echo` |
| [lua-errors.md](lua-errors.md) | Ошибки загрузки/выполнения Lua, traceback, sandbox, отладка виджетов/гаджетов |
| [cpp-crash.md](cpp-crash.md) | Исключения, assertions, CrashHandler, Watchdog, debug/ASan/Valgrind сборки, GDB/LLDB |
| [profilers.md](profilers.md) | Встроенный `CTimeProfiler`, `/debug`, Tracy, GDB/perf |
| [desync-debugging.md](desync-debugging.md) | Sync checksums, `DumpState`, `/fakedesync`, причины desync |
| [memory-leaks.md](memory-leaks.md) | Память Lua/нативная, mimalloc, ASan/Valgrind, ограничения инструментов |

## Известный дефект pinned runtime

`./spring --list-ceg-classes` в официальном бинарнике 2026.11.11 завершается
**segfault** (код 139 / SIGSEGV), stdout пуст; снимок
`inventory/runtime/ceg-classes.json` имеет размер 0 байт. Это подтверждено
запуском (`VERIFIED_RUNTIME`), не используйте вывод этой команды и не
считайте её рабочим инструментом.

## Связанные разделы

- [../troubleshooting/index.md](../troubleshooting/index.md) — каталог типовых
  проблем.
- [../performance/index.md](../performance/index.md) — производительность.
- [../configuration/springsettings.md](../configuration/springsettings.md) —
  где искать конфиг и data-dir.
- [../configuration/commands.md](../configuration/commands.md) — команды
  движка (генерируемый справочник).
