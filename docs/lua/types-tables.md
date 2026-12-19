# Типы данных, таблицы и идиомы

Страница объясняет систему типов Lua 5.1 в Recoil: чем здешние числа отличаются от обычных, как работают строки, таблицы, массивы и словари, и какие приёмы стоит использовать в повседневном коде. После неё вы будете уверенно хранить данные юнитов, конфигурации и кэши в таблицах.

## Что это такое

Lua — язык с небольшим числом встроенных типов. `type(v)` возвращает одно из: `"nil"`, `"boolean"`, `"number"`, `"string"`, `"function"`, `"userdata"`, `"thread"`, `"table"`. [VERIFIED_SOURCE]

| Тип | Особенности в Recoil |
|---|---|
| `nil` | Отсутствие значения; присваивание `t[k] = nil` удаляет ключ. |
| `boolean` | `true`/`false`; в условиях только `false` и `nil` ложны, `0` и `""` истинны. |
| `number` | **float (32-bit)**; `lua_Integer` = `int` (32-bit). Точные целые до `2^24`. [VERIFIED_SOURCE] |
| `string` | Неизменяемая последовательность байтов; `#s`/`string.len` — длина в байтах; строки интернируются и сравниваются по значению. |
| `table` | Единственная встроенная составная структура: массив + хеш-таблица; ссылочная семантика. |
| `function` | Lua-замыкание или C-функция; может иметь окружение (`getfenv`/`setfenv`). |
| `userdata` / `lightuserdata` | Объекты C++ (например, `Script.Scream`, zip-reader, RmlUi-объекты через Sol2). [VERIFIED_SOURCE] |
| `thread` | Корутина (`coroutine.create`/`wrap`). [VERIFIED_SOURCE] |

### Полезные операции с типами

```lua
type(nil)        -- "nil"
type(0)          -- "number"
type("")         -- "string"
type({})         -- "table"
type(print)      -- "function"
tonumber("42")   -- 42
tonumber("0x10") -- 16 (Lua 5.1 понимает hex)
tostring(true)   -- "true"
```

`tonumber(s, base)` в Lua 5.1 принимает основание 2..36; [VERIFIED_SOURCE] `tostring` для нечисловых/нестроковых типов возвращает фиксированные строки без адресов, что важно для synced-кода. [VERIFIED_SOURCE]

## Зачем это нужно

В RTS-гаджете почти всё хранится в таблицах: список юнитов по командам, кэш характеристик из `UnitDefs`, очередь задач, настройки виджета. Понимание того, что таблицы передаются по ссылке, а между synced/unsynced — копируются, помогает избежать двух частых ошибок: случайного изменения общих данных и «пустых» данных после передачи в другой контекст.

## Числа: 32-битный float

- `LUA_NUMBER` определён как `float`; `LUA_NUMBER_SCAN` = `"%f"`. [VERIFIED_SOURCE]
- Точная целая арифметика — до 24 бит мантиссы (`16 777 216`); большие значения могут округляться. Для битовых операций используйте `math.bit_or`, `math.bit_and`, `math.bit_xor`, `math.bit_inv`, `math.bit_bits`, рассчитанные на 24-битные маски. [VERIFIED_SOURCE]
- Целые аргументы C-API (`lua_tointeger`, `luaL_checkint`) имеют тип `int` (32 бита). [VERIFIED_SOURCE]
- Деление на ноль даёт `nan`/`inf`; движок может ассертить при чтении таких значений в C++ API (`lua_tofloat`, `luaL_checknumber` с `REPORT_LUANAN`). [VERIFIED_SOURCE]
- Форматирование чисел в `tostring` и `string.format` использует синхронизируемый `spring_lua_ftoa`/`spring_lua_format`; `%d`/`%x` приводят через `LUA_INTFRM_T` к целому. [VERIFIED_SOURCE]

```lua
local x = 16777216          -- точно
local y = x + 1              -- в float может стать 16777216
math.floor(3.9)              -- 3
string.format("%.2f", 1/3)   -- "0.33" (через движковый форматтер)
```

### Расширения `math`

`AddCommonModules` добавляет в `math` функции: `hypot`, `diag`, `clamp`, `sgn`, `mix`, `round`, `erf`, `smoothstep`, `normalize`, `bit_or`, `bit_and`, `bit_xor`, `bit_inv`, `bit_bits`. [VERIFIED_SOURCE]

```lua
math.clamp(value, min, max)
math.smoothstep(edge0, edge1, v)
math.mix(x, y, a)
math.hypot(x, y)
math.normalize(x, y, z)   -- возвращает 3 числа
math.round(x, decimals)   -- decimals ограничены 0..7
```

## Строки

- Строка — неизменяемая последовательность байтов; `#s` и `string.len(s)` возвращают байты, а не Unicode-символы. Для UTF-8 используйте `Encoding`/сторонние библиотеки или байтовые операции.
- Стандартная `string` включает `byte`, `char`, `dump`, `find`, `format`, `gmatch`, `gsub`, `len`, `lower`, `match`, `rep`, `reverse`, `sub`, `upper`; `string.gfind` оставлен заглушкой, которая выбрасывает ошибку `"string.gfind was renamed to string.gmatch"` (совместимость `LUA_COMPAT_GFIND` отключена), используйте `gmatch`. [VERIFIED_SOURCE]
- `string.dump(function)` создаёт байткод, но `loadstring` по умолчанию его не принимает (`bytecode unsupported`), если не включён dev mode. [VERIFIED_SOURCE]
- `Encoding` содержит base64-функции: `EncodeBase64`, `DecodeBase64`, `IsValidBase64`, `EncodeBase64Url`, `DecodeBase64Url`, `IsValidBase64Url`. [VERIFIED_SOURCE]

```lua
local s = "hello"
local upper = s:upper()             -- "HELLO" (сахар для string.upper(s))
local a, b = string.match("x=10", "(%w+)=(%d+)")
local encoded = Encoding.EncodeBase64("data")
```

## Таблицы

Таблица — ассоциативный массив «ключ → значение»; ключом может быть любой тип, кроме `nil` и `NaN`; массивная часть индексируется с 1. Таблицы передаются по ссылке, сравниваются по идентичности (`==`), если нет метаметода `__eq`. [VERIFIED_SOURCE]

```lua
local arr = { "a", "b", "c" }        -- arr[1]=="a", #arr==3
local dict = { hp = 100, speed = 2.5 }
dict.hp = dict.hp - 10
dict["newKey"] = true

table.insert(arr, "d")               -- в конец
local last = table.remove(arr)       -- "d"
table.sort(arr)
local joined = table.concat(arr, ", ")
```

### `#`, `ipairs`, `pairs`

- `#t` возвращает длину последовательности, но для таблиц с «дырами» результат не определён; не используйте `#` для проверки наличия элементов в словаре. [VERIFIED_SOURCE]
- `ipairs(t)` идёт с 1 и останавливается на первом `nil`; `pairs(t)` обходит все ключи в неопределённом порядке.
- В synced `pairs`/`next` — движковые обёртки с проверкой типов ключей; ключи типа `table`/`function`/`userdata` вызывают предупреждение `Iterating a table with keys of type ... in synced context!`. [VERIFIED_SOURCE]

### Предзаполнение таблиц: `table.new`

`AddBasicCalls` добавляет в таблицу `table` функцию `table.new(nArray, nHash)` (из `LuaTableExtra.cpp`). Она возвращает пустую таблицу с подсказкой по количеству элементов массива и хеша; отрицательные значения приводятся к 0. [VERIFIED_SOURCE]

```lua
local byID = table.new(0, #UnitDefs)   -- ожидается много ключей-чисел
for id, ud in pairs(UnitDefs) do
  byID[id] = ud.name
end
```

Это микрооптимизация, а не изменение семантики таблицы; используйте, когда заранее известен масштаб.

### Идиомы таблиц

```lua
-- Array-стек
local stack = {}
function push(v) stack[#stack + 1] = v end
function pop()
  local n = #stack
  local v = stack[n]
  stack[n] = nil
  return v
end

-- Словарь-счётчик
local counts = {}
for _, word in ipairs(words) do
  counts[word] = (counts[word] or 0) + 1
end

-- Множество
local seen = {}
seen[id] = true
if seen[id] then
  -- элемент уже встречался
end
seen[id] = nil            -- удаление ключа

-- Проверка наличия ключа (value может быть false)
local exists = (t[key] ~= nil)

-- Копия таблицы (поверхностная)
local function shallowCopy(t)
  local r = {}
  for k, v in pairs(t) do r[k] = v end
  return r
end

-- Объединение с приоритетом
local function merge(base, over)
  local r = {}
  for k, v in pairs(base) do r[k] = v end
  for k, v in pairs(over) do r[k] = v end
  return r
end
```

## Практический пример

```lua
-- Счётчик юнитов по командам с безопасным значением по умолчанию
local teamCounts = {}

local function addUnit(teamID)
  teamCounts[teamID] = (teamCounts[teamID] or 0) + 1
end

-- Кэш имён юнитов по unitDefID
local names = table.new(0, #UnitDefs)
for id, def in pairs(UnitDefs) do
  names[id] = def.name
end

Spring.Echo("name:", names[1] or "unknown")
```

Разбор:

- `teamCounts[teamID] = (teamCounts[teamID] or 0) + 1` — стандартная идиома для счётчика без предварительной инициализации.
- `table.new` только резервирует место под элементы; `names` ведёт себя как обычная таблица.
- Обращение к отсутствующему ключу возвращает `nil`; `or "unknown"` защищает вывод.

### Таблицы и межконтекстная передача

При передаче через `SYNCED`, `SendToUnsynced`, `Script.LuaXYZ` или `CallAsTeam` таблицы **копируются**, а не передаются по ссылке:

- копируются только `boolean`, `number`, `string`, `table` (рекурсивно); функции, userdata, thread и метатаблицы не копируются (в `SYNCED`/`CopyData` неподдерживаемые значения становятся `nil`; в `SendToUnsynced` неподдерживаемый тип на верхнем уровне вызывает ошибку); [VERIFIED_SOURCE]
- максимальная глубина вложенности таблиц при копировании — 16 (`maxDepth`), при превышении логируется предупреждение и подставляется `nil`; циклические ссылки поддерживаются через кэш; [VERIFIED_SOURCE]
- после копирования изменение исходной таблицы не видно в копии; кэшируйте, если данные нужны многократно. [VERIFIED_SOURCE]

Подробнее — в [synced-vs-unsynced.md](synced-vs-unsynced.md).

## Методы стандартной библиотеки `table`

Доступны стандартные функции Lua 5.1: `table.concat`, `table.insert`, `table.maxn`, `table.remove`, `table.sort`. [VERIFIED_SOURCE]

- `table.sort(list, comp)` сортирует массив на месте; компаратор должен быть строгим (`a < b`) и без побочных эффектов.
- `table.insert(t, pos, value)`/`table.remove(t, pos)` сдвигают элементы; для больших массивов учитывайте O(n).
- `unpack(t, i, j)` — глобальная функция Lua 5.1 (не `table.unpack`), возвращает элементы как несколько значений; при большом размере возможен стек-лимит (`too many results to unpack`). [VERIFIED_SOURCE]

## Слабые таблицы

`__mode` поддерживает `"k"`, `"v"`, `"kv"`; сборщик мусора очищает слабые ссылки. В unit-скриптах используется `setmetatable({}, {__mode = "kv"})` для реестра потоков, чтобы завершённые потоки не удерживались. [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `#t == 0` у таблицы с данными | `#` не определяет размер словаря и не гарантирован при «дырах». | Используйте `next(t) ~= nil` или счётчик. |
| `table.unpack` отсутствует | Это Lua 5.1, `unpack` — глобальная функция. | Вызывайте `unpack(t)`. |
| Большой ID или сумма теряет точность | Числа — 32-битный `float`, точные целые до `2^24`. | Не используйте большие целые как битовые маски/точные ключи. |
| После передачи в другой контекст пропали функции/метатаблицы | `CopyData` копирует только данные-таблицы. | Передавайте значения, а не функции; не рассчитывайте на метатаблицы. |
| После `SendToUnsynced(arg)` ошибка `Incorrect data type` | Тип верхнего уровня не входит в `nil/boolean/number/string/table`. | Передавайте таблицу с данными или строку/число. |
| Ошибка `string.gfind was renamed...` | Compat-режим `LUA_COMPAT_GFIND` отключён. | Используйте `string.gmatch`. |
| `table.sort` падает с `invalid order function` | Компаратор не строгий или с побочными эффектами. | Пишите компаратор как `return a.key < b.key`. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **Числа и форматирование.** В `luaconf.h` заданы `LUA_NUMBER = float`, `LUA_NUMBER_SCAN = "%f"`, `LUA_INTEGER = int`; для `tostring`/`string.format` используются `spring_lua_ftoa` и `spring_lua_format` (`luaconf.h`, `LuaUser.cpp`, `lstrlib.cpp`). В `luaconf.h` включён `LUA_INTFRM_T`.

    **Таблицы.** `luaH_getn` (`lvm.cpp`) реализует `#` через бинарный поиск по массивной части; поведение при дырах не определено. `ltable.cpp` обеспечивает ссылочную семантику и сравнение по идентичности. `LuaTableExtra.cpp` реализует `table.new(nArray, nHash)`; `LuaHandle::AddBasicCalls` добавляет её в таблицу `table`.

    **Копирование между состояниями.** `LuaUtils::CopyData` (`LuaUtils.cpp`) рекурсивно копирует `boolean`/`number`/`string`/`table`, ведёт кэш для циклов и ограничивает глубину `maxDepth = 16`; функции, userdata, thread и метатаблицы пропускаются. `SendToUnsynced` дополнительно проверяет типы верхнего уровня (`LuaHandleSynced.cpp`) и вызывает `CUnsyncedLuaHandle::RecvFromSynced`.

    **`pairs`/`next`.** В synced-контексте `LuaHandleSynced.cpp` подменяет `pairs`/`next` обёртками с проверкой типа ключа; `next`/`pairs` для таблиц с ключами-таблицами/функциями/userdata логируют предупреждение. Порядок обхода хэш-части (`ltable.cpp`) не фиксирован.

    **Строки.** `lstring.cpp` интернирует строки и использует `lua_calchash`/`lua_pushhstring` для ускоренного создания строк движком; `Encoding` (`LuaEncoding.cpp`) предоставляет base64-функции.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Типы: [lbaselib.cpp:219-223](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L219), [lbaselib.cpp:629-676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L629), [LuaScream.cpp:45-84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaScream.cpp#L45), [LuaInterCall.cpp:105-127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L105), [ltable.cpp:470-492](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ltable.cpp#L470), [ltable.cpp:436-450](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ltable.cpp#L436).
    - Числа: [luaconf.h:511-514](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [luaconf.h:143-144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L143), [luaconf.h:511-531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L511), [luaconf.h:532-538](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L532), [LuaInclude.h:83-92](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaInclude.h#L83), [lstrlib.cpp:760-800](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstrlib.cpp#L760), [LuaMathExtra.cpp:14-30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L14), [LuaMathExtra.cpp:33](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L33), [LuaMathExtra.cpp:270-330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L270), [LuaHandle.cpp:4550-4556](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4550).
    - Строки: [lstrlib.cpp:584-587](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstrlib.cpp#L584), [lstrlib.cpp:829-836](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstrlib.cpp#L829), [luaconf.h:359-364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L364), [ldo.cpp:499-500](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ldo.cpp#L499), [LuaEncoding.cpp:22-38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaEncoding.cpp#L22), [lstring.cpp:75-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstring.cpp#L75), [lstring.cpp:20-84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lstring.cpp#L20).
    - Таблицы и `#`: [lvm.cpp:543-560](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lvm.cpp#L543), [LuaHandleSynced.cpp:1963-2008](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1963), [LuaTableExtra.cpp:10-40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTableExtra.cpp#L10), [LuaHandle.cpp:4543-4545](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4543), [ltablib.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/ltablib.cpp), [lbaselib.cpp:354-367](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L354).
    - Межконтекстная передача: [LuaUtils.cpp:39-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L39), [LuaUtils.cpp:51-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L51), [LuaUtils.cpp:109-123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L109), [LuaHandleSynced.cpp:2043-2056](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2043), [LuaSyncedTable.cpp:73-90](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L73).
    - Слабые таблицы и unit_script: [unit_script.lua:799-802](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L799).
    - `tonumber`/`tostring`: [lbaselib.cpp:53-78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L53), [lbaselib.cpp:408-441](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L408).

## Связанные материалы

- [functions-closures-metatables.md](functions-closures-metatables.md) — метатаблицы и ООП-паттерны.
- [memory-gc.md](memory-gc.md) — сборка мусора и слабые таблицы.
- [synced-vs-unsynced.md](synced-vs-unsynced.md) — копирование таблиц между состояниями.
- [syntax-basics.md](syntax-basics.md) — синтаксис языка.

## Следующий шаг

Изучите [функции, замыкания, varargs и метатаблицы](functions-closures-metatables.md).

<div class="lesson-nav" markdown>

[← Назад: синтаксис Lua](syntax-basics.md){ .md-button }

[Далее: функции и метатаблицы →](functions-closures-metatables.md){ .md-button .md-button--primary .lesson-next }

</div>
