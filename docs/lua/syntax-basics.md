# Синтаксис Lua и особенности диалекта Recoil

Страница знакомит с основами языка Lua в том виде, в котором его исполняет Recoil: переменные, операторы, циклы, функции и таблицы. После неё вы сможете читать и писать простые гаджеты и виджеты, а также понимать, какие конструкции Lua 5.4 в Recoil не работают.

## Что это такое

Recoil использует **Lua 5.1.4** с патчем `patch-lua-5.1.4-2.diff` и набором собственных изменений. В бинарнике `LUA_VERSION` = `"Lua 5.1 with Recoil-specific changes"`, `LUA_RELEASE` = `"Lua 5.1.5"`, `LUA_VERSION_NUM` = `501`. [VERIFIED_SOURCE]

Это значит, что примеры из современных учебников по Lua 5.2–5.4 нужно проверять: синтаксис вроде `goto`, `//` и `table.unpack` здесь отсутствует или работает иначе.

### Ключевые отличия от ванильного Lua 5.1

- числа — **32-битный `float`**, а не `double` (`LUA_NUMBER float`, `LUA_NUMBER_SCAN "%f"`); [VERIFIED_SOURCE]
- `lua_Integer` — 32-битный `int`; [VERIFIED_SOURCE]
- отключены compat-режимы `LUA_COMPAT_VARARG`, `LUA_COMPAT_MOD`, `LUA_COMPAT_LSTR`, `LUA_COMPAT_GFIND`, `LUA_COMPAT_OPENLIB`; [VERIFIED_SOURCE]
- байткод по умолчанию запрещён (`f_parser` отклоняет `LUA_SIGNATURE`, если парсер не privileged); [VERIFIED_SOURCE]
- `tostring` для таблиц/функций/userdata/потоков возвращает стабильные строки (`"<table>"`, `"<function>"` и т.п.) без адресов памяти; [VERIFIED_SOURCE]
- числа форматируются собственной функцией `spring_lua_ftoa`/`spring_lua_format` для синхронизируемого результата; [VERIFIED_SOURCE]
- математика синхронизируема через `streflop`; `math.random`/`math.randomseed` в synced заменены на `gsRNG`. [VERIFIED_SOURCE]

Важно: `loadstring`/`load` — это Lua 5.1 API, поэтому в коде используются функции из Lua 5.1, а не Lua 5.4 (`unpack` — глобальная функция, `table.unpack` отсутствует; нет `goto`, `//`, целочисленного деления, битовых операторов и т.д.). [VERIFIED_SOURCE]

## Переменные и области видимости

```lua
local x = 10          -- локальная переменная текущего блока
y = 20                -- запись в глобальную таблицу окружения (_G)
local a, b = 1, 2     -- множественное присваивание
a, b = b, a           -- обмен значений
```

Разбор:

- `local` создаёт переменную в текущем лексическом блоке; время жизни — до конца блока (включая функцию/цикл/`do ... end`).
- Глобальная переменная — это поле таблицы окружения (обычно `_G`); обращение к неинициализированной глобальной даёт `nil`. [VERIFIED_SOURCE]
- `_G` в каждом Lua-контексте свой: synced и unsynced `LuaRules` имеют разные `_G`, не разделяя таблицы. [VERIFIED_SOURCE]
- В Recoil включены `getfenv`/`setfenv` (строки с их удалением в synced закомментированы), а функции `Script.GetGlobal`/`Script.GetRegistry` доступны только в dev mode. [VERIFIED_SOURCE]
- Базовые аддоны используют `setfenv(chunk, env)` для запуска кода гаджета/виджета/unit-скрипта в отдельной таблице окружения; это штатный механизм изоляции глобальных переменных аддонов. [VERIFIED_SOURCE]
- `local` в теле цикла создаёт переменную, область действия которой ограничена блоком; если замыкание должно сохранить значение конкретной итерации, явно сохраните его в локальной копии (`local v = x`) внутри тела и не полагайтесь на неявный захват переменной цикла. [PARTIAL] См. [functions-closures-metatables.md](functions-closures-metatables.md).

## Операторы

| Категория | Операторы | Примечания |
|---|---|---|
| Арифметика | `+ - * / % ^`, унарный `-` | `/` всегда вещественное; `%` есть в Lua 5.1; `^` — степень (float). [VERIFIED_SOURCE] |
| Конкатенация | `..` | Только строки/числа; числа преобразуются в строку. |
| Сравнение | `== ~= < > <= >=` | `==` не приводит типы (кроме одинаковых чисел); метаметоды `__eq`, `__lt`, `__le` работают для таблиц. |
| Логика | `and or not` | Возвращают не обязательно boolean: `a or b` возвращает `a` или `b`; часто используется `x = x or default`. |
| Длина | `#` | Для строк — байты; для таблиц — граница массива, поведение при «дырах» не определено. |
| Доступ | `.`, `[]`, вызов `()` | `t.key` = `t["key"]`; `a:b()` — вызов метода с `self`. |

Нет побитовых операторов (`&`, `|`, `~`, `<<`, `>>`) и `//`. В Recoil для 24-битных операций добавлены `math.bit_or`, `math.bit_and`, `math.bit_xor`, `math.bit_inv`, `math.bit_bits`; [VERIFIED_SOURCE] Точные целые в float — до `2^24 = 16 777 216`. [VERIFIED_SOURCE]

### Приоритет операторов (кратко)

От высокого к низкому: `^` (правоассоциативный), унарные `not # -`, `* / %`, `+ -`, `..` (правоассоциативный), сравнения, `and`, `or`. Используйте скобки, чтобы избежать ошибок с `..` и `and/or`.

## Управляющие конструкции

```lua
if cond then
  -- ...
elseif other then
  -- ...
else
  -- ...
end

while cond do
  -- ...
end

repeat
  -- ...
until cond

for i = 1, 10, 2 do       -- включительно; шаг может быть отрицательным
  print(i)
end

for k, v in pairs(t) do   -- порядок не гарантирован
  print(k, v)
end

for i, v in ipairs(t) do  -- 1..n до первого nil
  print(i, v)
end

for i = 1, 10 do
  if i == 5 then
    break                   -- прерывает ближайший цикл
  end
end
```

- `break` прерывает ближайший цикл; `continue`/`goto` в Lua 5.1 нет.
- `return` должен быть последним оператором блока (можно `return expr` или `return`); в конце блока допускается `;`.
- В synced-контекстах `pairs`/`next` заменены обёртками, которые логируют предупреждение при итерации таблицы с ключами неразрешённых типов; допустимы ключи `string`, `number`, `boolean`, `nil`, `thread` (последний — вынужденно для unit scripts). [VERIFIED_SOURCE]
- Не полагайтесь на порядок `pairs`/`next` для игровой логики в synced: порядок обхода хэш-части не является частью контракта и может различаться. [PARTIAL]

## Функции и таблицы: краткий синтаксис

```lua
function add(a, b) return a + b end
local function square(x) return x * x end
local mul = function(a, b) return a * b end

local obj = { value = 10 }
function obj:get() return self.value end   -- сахар: function obj.get(self) ... end

local function sum(...)
  local total = 0
  for i = 1, select("#", ...) do
    total = total + select(i, ...)
  end
  return total
end
```

Подробно о функциях — в [functions-closures-metatables.md](functions-closures-metatables.md).

```lua
local arr = { 10, 20, 30 }            -- индексы 1,2,3
local map = { a = 1, ["b"] = 2 }      -- строковые ключи
local mixed = { [1] = "one", x = true }
local nested = { {1, 2}, {3, 4} }
```

Подробно о таблицах — в [types-tables.md](types-tables.md).

## Числа, строки и байткод

### Числа и преобразование

- `tonumber("0x10")` в Lua 5.1 поддерживает hex; `tonumber("10", 2)` — основание 2..36. [VERIFIED_SOURCE]
- При чтении числа из Lua в C++ (`lua_tofloat`, `luaL_checknumber`) движок может ассертить NaN/Inf (`REPORT_LUANAN`); избегайте деления на ноль и `math.huge`-арифметики в данных, передаваемых в API. [VERIFIED_SOURCE]
- `tostring`/конкатенация чисел использует синхронизируемый форматтер; например, `tostring(math.huge)` даст `"+inf"`, `tostring(0/0)` — `"nan"`. [VERIFIED_SOURCE]
- В `string.format` для `%f/%e/%g` используется `spring_lua_format`, а не системный `sprintf`, чтобы форматирование чисел было одинаковым между платформами. [VERIFIED_SOURCE]

### Байткод и `loadstring`

- Обычный `loadstring`/`load` получает `luaL_loadbuffer` без privileged-флага; бинарный чанк (`string.dump`) отклоняется сообщением `bytecode unsupported`. [VERIFIED_SOURCE]
- В `LuaRules`/`LuaGaia`/`LuaUI` глобальный `loadstring` заменён на `CLuaHandle::LoadStringData`; в dev mode он разрешает bytecode и поддерживает необязательный третий аргумент — таблицу окружения. [VERIFIED_SOURCE]
- В `LuaMenu`/`LuaIntro` `loadstring` — стандартная функция базовой библиотеки (третьего аргумента окружения нет). [VERIFIED_SOURCE]

### Файловые и системные глобалы

- В synced (`LuaRules`/`LuaGaia` synced) и unsynced (split) удалены `dofile`, `loadfile`, `loadlib`, `require`; в synced дополнительно удалены `rawequal`, `rawget`, `rawset`, `newproxy`, `gcinfo`, `collectgarbage`. [VERIFIED_SOURCE]
- В `LuaUI`, `LuaMenu`, `LuaIntro` `dofile`/`loadfile` не удаляются; `require` и `package` недоступны, так как библиотека `package` не открывается. [VERIFIED_SOURCE]

### Глобальные таблицы движка

В каждом контексте движок создаёт таблицы `Script`, `Spring`, `VFS`, `Engine`, `Platform`, `Game`, `CMD`, `CMDTYPE`, `LOG`, `Encoding`, `math`, `gl`, `GL` и др.; их состав зависит от контекста (см. [contexts-overview.md](contexts-overview.md)). Не путайте `script` (переменную ad-hoc окружения) с глобальной таблицей `Script` (call-out'ы движка). [VERIFIED_SOURCE]

## Практический пример

```lua
local function clamp(v, lo, hi)
  if v < lo then return lo end
  if v > hi then return hi end
  return v
end

local data = {}
for i = 1, 10 do
  data[i] = clamp(i * i, 0, 50)  -- индексы 1..10, таблица-массив
end

local sum = 0
for _, v in ipairs(data) do
  sum = sum + v
end

Spring.Echo("sum =", sum)        -- в лог; не print()
```

Разбор:

- `clamp` возвращает одно из трёх значений; ранние `return` — обычная практика в Lua.
- Таблица `data` индексируется с `1`; `ipairs` идёт до первого `nil`, поэтому порядок предсказуем.
- `Spring.Echo` пишет в лог/консоль движка; `print` пишет в `stdout` и не является заменой логу движка. [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как исправить |
|---|---|---|
| `attempt to call field 'unpack' (a nil value)` | В Lua 5.1 `unpack` — глобальная функция, `table.unpack` отсутствует. | Используйте `unpack(t)`. |
| Синтаксическая ошибка на `//`, `goto` или `a & b` | Это синтаксис Lua 5.2+/5.3, которого нет в Lua 5.1. | Используйте `math.floor(a / b)` и `math.bit_*` для 24-битных операций. |
| «Уехала» точность больших чисел | Числа — 32-битный `float`, точные целые только до `2^24`. | Не используйте большие целые как точные ключи/биты; храните ID как есть. |
| `loadstring` возвращает `nil` и `bytecode unsupported` | Байткод запрещён вне dev mode. | Передавайте исходный Lua-текст, а не результат `string.dump`. |
| `print` не виден в `infolog.txt` | `print` пишет в `stdout`. | Используйте `Spring.Echo`/`Spring.Log`. |
| `Syntax error: unexpected symbol near '['` в старом коде | Отключён compat-режим или используется синтаксис из другой версии Lua. | Сверьтесь с таблицами выше и осторожно переносите старые примеры Spring. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Реализация.** Исходники Lua лежат в `rts/lib/lua/`; `lua.h` задаёт `LUA_VERSION_NUM = 501`, `LUA_RELEASE = "5.1.5"`. В `luaconf.h` `LUA_NUMBER` = `float`, `LUA_NUMBER_SCAN` = `"%f"`, `lua_Integer` = `int`; отключены `LUA_COMPAT_VARARG`, `LUA_COMPAT_MOD`, `LUA_COMPAT_LSTR`, `LUA_COMPAT_GFIND`, `LUA_COMPAT_OPENLIB`.

    **Байткод.** `ldo.cpp` проверяет сигнатуру бинарного чанка и отклоняет её, если парсер не privileged. `CLuaHandle::LoadStringData` использует привилегированный загрузчик только при `GetDevMode()` и поддерживает третий аргумент-окружение через `setfenv`/`PushCurrentFuncEnv`.

    **Синхронизируемый вывод.** `tostring`/`luaV_tostring` и `string.format` используют `spring_lua_ftoa`/`spring_lua_format`; `math.random` в synced подменяется на `gsRNG`, математика — на `streflop`. `lua_tofloat`/`luaL_checknumber` при `REPORT_LUANAN` могут ассертить NaN/Inf.

    **`pairs`/`next` в synced.** `LuaHandleSynced` устанавливает обёртки, проверяющие типы ключей и предупреждающие о неразрешённых типах.

    **Глобальные таблицы.** `LuaHandle::AddBasicCalls` создаёт `Script`, `AddCommonModules` — `Encoding` и расширения `math`; конкретные наборы `Spring`/`VFS`/`gl`/`GL` собираются в `CSyncedLuaHandle::Init`, `CUnsyncedLuaHandle::Init`, `CLuaUI`, `CLuaMenu`, `CLuaIntro`.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Версия и происхождение: [lua.h:19-21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19), [README_SPRING:1-3](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/README_SPRING#L1).
    - Числа и `int`: [luaconf.h:511-514](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [luaconf.h:511-531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [luaconf.h:530-531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L530), [luaconf.h:143-144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L143), [LuaMathExtra.cpp:270-272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L270).
    - Compat-режимы, операторы и строки: [luaconf.h:323-373](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L323), [luaconf.h:359-364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L364), [luaconf.h:543-552](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L543), [lstrlib.cpp:786-793](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstrlib.cpp#L786).
    - Байткод и форматирование: [ldo.cpp:492-503](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L492), [ldo.cpp:499-500](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L499), [lauxlib.cpp:631-637](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lauxlib.cpp#L631), [lbaselib.cpp:408-441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L408), [luaconf.h:533-535](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L533), [LuaUser.cpp:488-574](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L488), [lvm.cpp:51-79](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lvm.cpp#L51).
    - Математика и RNG: [LuaHandleSynced.cpp:470-474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L470), [lmathlib.cpp:7-12](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lmathlib.cpp#L7), [LuaMathExtra.cpp:33-50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L33), [LuaMathExtra.cpp:280-330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L280).
    - Lua 5.1 API и глобалы: [lbaselib.cpp:470-497](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L470), [lbaselib.cpp:354-367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L354), [lbaselib.cpp:645-675](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L645), [lbaselib.cpp:53-78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L53), [lbaselib.cpp:31-50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L31).
    - `_G`, окружения и `setfenv`: [LuaREADME.txt:17-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L17), [LuaHandleSynced.cpp:454-455](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L454), [LuaHandle.cpp:4651-4672](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4651), [gadgets.lua:210-213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L210), [widgets.lua:404-406](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L404), [unit_script.lua:725-729](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L725).
    - `pairs`/`next` в synced и порядок: [LuaHandleSynced.cpp:1963-2008](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1963), [lbaselib.cpp:226-235](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L226), [ltable.cpp:400-430](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ltable.cpp#L400).
    - NaN/Inf и `LoadStringData`: [LuaInclude.h:83-92](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L83), [README_SPRING:58-61](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/README_SPRING#L58), [LuaHandle.cpp:579-605](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L579), [LuaMenu.cpp:70-77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaIntro.cpp:69-73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L69).
    - Файловые глобалы: [LuaHandleSynced.cpp:96-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaHandleSynced.cpp:447-458](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L447), [LuaLibs.cpp:38-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38), [LuaUI.cpp:104-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104).
    - Глобальные таблицы: [LuaHandle.cpp:4514-4547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514).
    - `Spring.Echo`/`Spring.Log` и `print`: [LuaUtils.cpp:1394-1409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1394), [lbaselib.cpp:31-50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L31).
    - EmmyLua-библиотека типов (не runtime): [working-with-lua.md:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/working-with-lua.md#L8). `[DOCUMENTED]`

## Связанные материалы

- [types-tables.md](types-tables.md) — таблицы, числа, строки и идиомы.
- [functions-closures-metatables.md](functions-closures-metatables.md) — функции, замыкания, метатаблицы.
- [implementation.md](implementation.md) — реализация Lua 5.1 в Recoil.
- [limitations.md](limitations.md) — сводка ограничений.

## Следующий шаг

Перейдите к [типам данных, таблицам и идиомам](types-tables.md).

<div class="lesson-nav" markdown>

[← Назад к курсу Lua](index.md){ .md-button }

[Далее: типы и таблицы →](types-tables.md){ .md-button .md-button--primary .lesson-next }

</div>
