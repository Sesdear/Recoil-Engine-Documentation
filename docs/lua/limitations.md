# Ограничения Lua-окружения Recoil

Справочная сводка ограничений и отличий от стандартного Lua 5.1/5.4 и типичных ожиданий разработчика. Все пункты подтверждены исходниками pinned commit; отдельные пометки — runtime. Если вы переносите пример из современного Lua или старого Spring, начните с этой страницы.

## Что это такое

Этот документ ничего не настраивает и не является уроком: это чек-лист ограничений, о которые чаще всего спотыкаются при написании гаджетов, виджетов и unit-скриптов. Для каждой группы указано, что именно недоступно и чем это заменить.

## Зачем это нужно

Большинство ошибок в Recoil Lua связаны не с логикой, а с ожиданиями из обычного Lua:

- `table.unpack`, `goto`, `//` и битовые операторы не работают;
- числа — `float`, а не `double`;
- `require`/`package` отсутствуют;
- `io`/`os`/`debug` доступны не везде;
- `LuaSyncedCtrl` есть только в synced-контексте.

## Язык и рантайм

| Ограничение | Детали и источник |
|---|---|
| Версия Lua | Lua 5.1.4 + патч, `LUA_VERSION_NUM=501`; нет синтаксиса Lua 5.2+ (`goto`, `//`, побитовых операций `&`/`~`/`<<`/`>>` и др., `table.unpack`, `\z`, `\u{}`). [VERIFIED_SOURCE] |
| Числа — `float` | 32-битный float, `LUA_INTEGER=int`; точные целые до `2^24`; большие ID/суммы могут терять точность. [VERIFIED_SOURCE] |
| Нет `require`/`package` | `package` library не открывается; `require` удаляется в split-контекстах и отсутствует в LuaUI/LuaMenu/LuaIntro; вместо этого `VFS.Include` (и Lua-хелпер `require` в `LuaHandler/Utilities/utils.lua` для LuaIntro-обработчика). [VERIFIED_SOURCE] |
| Нет `table.unpack` | Используйте глобальный `unpack` (Lua 5.1). [VERIFIED_SOURCE] |
| Отключены compat-функции | Нет `arg`-таблицы для varargs, `math.mod`, `LUA_COMPAT_OPENLIB`, старого `getn`; `string.gfind` — заглушка с ошибкой (используйте `gmatch`). [VERIFIED_SOURCE] |
| Байткод | `string.dump` есть, но `loadstring`/`load`/`VFS.Include` отвергают bytecode `bytecode unsupported` вне dev mode. [VERIFIED_SOURCE] |
| `tostring` без адресов | Для не-чисел возвращает `"<table>"`, `"<function>"`, `"<userdata>"`, `"<thread>"`; отладка по адресу невозможна. [VERIFIED_SOURCE] |
| `__len` для таблиц | В Lua 5.1 `#t` не вызывает метаметод `__len` для таблиц; `#` работает только с массивной частью (с неопределённостью при дырах). [VERIFIED_SOURCE] |
| Лимиты компилятора | 200 локальных переменных, 60 upvalue на функцию (`LUAI_MAXVARS`, `LUAI_MAXUPVALUES`). [VERIFIED_SOURCE] |
| Лимиты стека/вызовов | `LUAI_MAXCSTACK = 8000` слотов, `LUAI_MAXCCALLS = 200`, `LUAI_MAXCALLS = 20000`, `MAXSTACK = 250`; превышение даёт `stack overflow`/`C stack overflow`. [VERIFIED_SOURCE] |
| NaN/Inf | Движок может ассертить NaN/Inf при чтении Lua-числа в C++ API (`REPORT_LUANAN`); избегайте `0/0`, `inf` в параметрах API. [VERIFIED_SOURCE] |
| Корутины | Yield через C-call boundary запрещён (`attempt to yield across metamethod/C-call boundary`); движок не имеет встроенного планировщика корутин вне unit_script. [VERIFIED_SOURCE] |
| `__gc` | В Lua 5.1 финализатор `__gc` работает только для userdata, не для таблиц. [VERIFIED_SOURCE] |

## Библиотеки и функции

- **Synced**: `base` (включая `coroutine`), `math`, `table`, `string`; **нет** `io`, `os`, `debug` (кроме пустой таблицы/debug в dev), `package`; добавлены только движковые модули (`Encoding`, `math`-расширения, `table.new`). [VERIFIED_SOURCE]
- **Unsynced**: полный `io`/`os`/`debug` (с ограничениями, описанными ниже), но удалены `io.popen`, `os.execute`, `os.exit`, `os.tmpname`, `os.getenv`; в `LuaUI` и unsynced `LuaRules`/`LuaGaia` добавляется `debug.emulate*` (`LuaDebugExtra`), а в `LuaMenu`/`LuaIntro` — нет (там только стандартная `debug`; `LuaMenu.cpp` не подключает `LuaDebugExtra`). [VERIFIED_SOURCE]
- **LuaIntro/LuaMenu**: `Lua`-функции `loadstring` — стандартная Lua 5.1 (без 3-го аргумента-окружения), `dofile`/`loadfile` не удалены (в отличие от LuaRules/LuaGaia). [VERIFIED_SOURCE]
- **`math`**: стандартные функции Lua 5.1 + `hypot, diag, clamp, sgn, mix, round, erf, smoothstep, normalize, bit_or, bit_and, bit_xor, bit_inv, bit_bits`, `math.pi`, `math.tau`, `math.huge`; нет `math.mod` (используйте `%`), нет битовых операторов языка. [VERIFIED_SOURCE]
- **`math.random`**: в synced использует `gsRNG`; в unsynced — `lguRNG`; `math.randomseed` в synced задаёт seed `gsRNG` (должен быть одинаков на всех клиентах). [VERIFIED_SOURCE]

## Доступ к API по контекстам (типичные ошибки)

| Ожидание | Реальность |
|---|---|
| `Spring.CreateUnit` в LuaUI | `nil`: `LuaSyncedCtrl` не подключается в LuaUI; создание юнитов только в synced LuaRules/LuaGaia. [VERIFIED_SOURCE] |
| `Spring.SetUnitHealth` в LuaUI | `nil`: `LuaSyncedCtrl` не подключается в LuaUI. [VERIFIED_SOURCE] |
| `Script.LuaRules`/`Script.LuaGaia` в LuaUI | `nil`; доступен только `Script.LuaUI` (userdata). [VERIFIED_SOURCE] |
| `Script.LuaUI` в LuaIntro/LuaMenu | `nil`: `LuaInterCall` не подключается (в LuaIntro закомментирован). [VERIFIED_SOURCE] |
| `Spring.SendToUnsynced` | `nil` (подтверждено runtime для LuaRules synced/unsynced; в LuaUI — по исходникам); `SendToUnsynced` — глобальная функция только synced LuaRules/LuaGaia (подтверждено runtime для synced/unsynced LuaRules). [VERIFIED_RUNTIME] [VERIFIED_SOURCE] |
| `Spring.CallAsTeam` | `nil`; `CallAsTeam` — глобальная функция split-контекстов. [VERIFIED_RUNTIME] |
| `Spring.UnitScript.GetUnitCOBValue` | `nil`; фактически `Spring.GetUnitCOBValue`/`Spring.SetUnitCOBValue` (backward compatibility). [VERIFIED_RUNTIME] |
| `UnitDefs` в LuaMenu/LuaIntro | `nil`; таблица определений подключается только в LuaRules/LuaGaia/LuaUI. [VERIFIED_SOURCE] |
| `RmlUi` в LuaIntro/LuaMenu | `nil`; только LuaUI. [VERIFIED_SOURCE] |
| `Spring.Log(section, msg)` | ошибка: требуется минимум 3 аргумента `section, level, msg`. [VERIFIED_SOURCE] |
| `print` как лог | `print` пишет в `stdout`; используйте `Spring.Echo`/`Spring.Log`. [VERIFIED_SOURCE] |

## Практическая проверка ограничений

Не полагайтесь на наличие функции — проверяйте его в своём контексте:

```lua
-- Переносимый код: проверка API перед вызовом
if Spring.GetProfilerRecordNames then
  -- доступно только в unsynced LuaRules/LuaGaia и LuaUI
end

if debug and debug.traceback then
  Spring.Log("mymod", LOG.ERROR, debug.traceback("message"))
else
  Spring.Log("mymod", LOG.ERROR, "message")
end

-- Проверка синтаксиса загружаемого модуля без выполнения
local fn, err = loadstring("return 1 + 1", "test")
if not fn then
  Spring.Log("mymod", LOG.ERROR, "syntax error:", err)
else
  Spring.Log("mymod", LOG.INFO, "result:", fn())
end
```

## Производительность и практические ограничения

- **Число — float**: операции с большими целыми и точными координатами/ID могут округляться; храните ID как есть, но не используйте большие целые как точные ключи/биты. [VERIFIED_SOURCE]
- **Копирование таблиц**: `SYNCED` и `CopyData` рекурсивны, ограничены глубиной 16, не копируют метатаблицы; частая передача больших таблиц дорога. [VERIFIED_SOURCE]
- **GC не работает автоматически в произвольный момент**: движок останавливает GC после каждого call-in и запускает его в `CollectGarbage` (см. [memory-gc.md](memory-gc.md)); долгие аллокации между шагами GC могут временно увеличивать память. [VERIFIED_SOURCE]
- **Лимит памяти**: общий `MAX_ALLOC_BYTES` (1536 MiB по умолчанию, `system.LuaAllocLimit` в MiB в `modrules.lua`); при превышении — OOM, для synced возможен принудительный выход. [VERIFIED_SOURCE]
- **Синхронизируемость**: в synced нельзя использовать `io`/`os` и недетерминированные источники; `pairs` по таблицам требует осторожности; `math.random` синхронизирован через `gsRNG`, но seed должен быть согласован. [VERIFIED_SOURCE]
- **Не все API единообразны между контекстами**: `LuaMenu`/`LuaIntro` имеют вручную урезанные списки; проверяйте наличие функции (`if Spring.Foo then ... end`) для переносимого кода. [VERIFIED_SOURCE]

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Конфигурация Lua (`luaconf.h`).** `LUA_NUMBER = float`, `LUA_NUMBER_SCAN = "%f"`, `LUA_INTEGER = int`; `LUAI_MAXVARS = 200`, `LUAI_MAXUPVALUES = 60`, `LUAI_MAXCSTACK = 8000`, `LUAI_MAXCCALLS = 200`, `LUAI_MAXCALLS = 20000`; отключены compat-макросы (`LUA_COMPAT_VARARG`, `LUA_COMPAT_MOD`, `LUA_COMPAT_LSTR`, `LUA_COMPAT_GFIND`, `LUA_COMPAT_OPENLIB`).

    **Байткод.** `ldo.cpp` отклоняет бинарный чанк (`LUA_SIGNATURE`), если парсер не privileged; `luaL_loadbuffer` из `VFS.Include`/`loadstring` не privileged вне dev mode (`lua_privileges.cpp`, `LuaHandle.cpp`).

    **Удаление функций.** `LuaHandleSynced.cpp` удаляет из split-контекстов `dofile`/`loadfile`/`loadlib`/`require`, а из synced дополнительно `rawequal`/`rawget`/`rawset`/`newproxy`/`gcinfo`/`collectgarbage`. `LuaLibs.cpp` не открывает `package`; `OpenUnsynced` дополнительно открывает `io`/`os`/`debug` и настраивает `LuaIO`.

    **Библиотеки и API.** `LuaHandleSynced.cpp` не подключает `LuaSyncedCtrl` в unsynced и не подключает `LuaInterCall` в `LuaMenu`/`LuaIntro`; `LuaMenu.cpp` не включает `LuaDebugExtra`. `LuaUI.cpp` подключает `RmlUi` только для LuaUI.

    **Корутины.** `ldo.cpp` проверяет `L->nCcalls > L->baseCcalls` при `lua_yield`; планировщик корутин есть только в `unit_script.lua` (synced unit-скрипты).

    **Сборка мусора.** `RunCallInTraceback` вызывает `lua_gc(L, LUA_GCSTOP, 0)` после каждого `lua_pcall`; `CLuaHandle::CollectGarbage` выполняет шаги GC в отдельном потоке `L_GC`. Общий лимит `MAX_ALLOC_BYTES_DEFAULT = 1536 MiB` проверяется в `spring_lua_alloc`.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Язык и рантайм: [lua.h:19-21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19), [luaconf.h:323-373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L323), [luaconf.h:318-373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L318), [luaconf.h:511-531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [luaconf.h:511-514](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [luaconf.h:143-144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L143), [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaHandleSynced.cpp:96-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [lbaselib.cpp:354-367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L354), [lstrlib.cpp:584-587](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstrlib.cpp#L584), [ldo.cpp:492-503](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L492), [lbaselib.cpp:408-441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L408), [lvm.cpp:543-560](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lvm.cpp#L543), [luaconf.h:479-489](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L479), [luaconf.h:437-475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L437), [llimits.h:55-55](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/llimits.h#L55), [LuaInclude.h:83-92](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L83), [ldo.cpp:444-452](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L444), [lgc.cpp:128-160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lgc.cpp#L128).
    - Библиотеки: [LuaLibs.cpp:23-36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaHandleSynced.cpp:439-464](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L439), [LuaLibs.cpp:38-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38), [LuaDebugExtra.cpp:41-52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L41), [LuaUI.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L132), [LuaMenu.cpp:70-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaMenu.cpp:70-77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaIntro.cpp:69-73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L69), [LuaMathExtra.cpp:33-50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L33), [lmathlib.cpp:270-295](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lmathlib.cpp#L270), [LuaHandleSynced.cpp:1905-1960](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1905), [LuaUser.cpp:30-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L30).
    - Доступ к API: [LuaUI.cpp:128-131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128), [LuaHandleSynced.cpp:509-511](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L509), [LuaInterCall.cpp:147-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L147), [LuaIntro.cpp:86-87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L86), [LuaMenu.cpp:70-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaHandleSynced.cpp:494-494](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494), [LuaHandleSynced.cpp:113-113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L113), [LuaUnitScript.cpp:1087-1091](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1087), [LuaMenu.cpp:80-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L80), [LuaIntro.cpp:76-95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L76), [LuaUI.cpp:152-152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152), [LuaUtils.cpp:1482-1494](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1482), [lbaselib.cpp:31-50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L31).
    - Производительность и память: [luaconf.h:511-514](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [LuaUtils.cpp:97-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L97), [LuaSyncedTable.cpp:73-90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L73), [LuaHandle.cpp:398-405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L398), [LuaHandle.cpp:4442-4509](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4442), [LuaAllocState.h:8-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [ModInfo.cpp:211-212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L211), [Game.cpp:1214-1229](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1214), [LuaHandleSynced.cpp:439-474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L439), [LuaHandleSynced.cpp:1963-2008](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1963), [LuaMenu.cpp:169-278](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L169), [LuaIntro.cpp:157-285](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L157).
    - Runtime-факты: `reports/runtime/probe-lua-facts.log`.

## Связанные материалы

- [implementation.md](implementation.md) — реализация Lua 5.1 в Recoil.
- [sandboxing-security.md](sandboxing-security.md) — ограничения `io`/`os`/VFS/сети.
- [memory-gc.md](memory-gc.md) — память, GC и лимиты.
- [synced-vs-unsynced.md](synced-vs-unsynced.md) — права и синхронизация.

## Следующий шаг

Перейдите к [отладке и профилированию Lua](debugging-performance.md).
