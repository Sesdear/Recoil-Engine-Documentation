# Функции, замыкания, varargs и метатаблицы

## Объявление и вызов функций

```lua
local function add(a, b)
  return a + b
end

function globalAdd(a, b)       -- создаёт/перезаписывает глобальную функцию
  return a + b
end

local sub = function(a, b) return a - b end
local obj = { value = 5 }
function obj:scaled(k)         -- self === obj
  return self.value * k
end

local n = obj:scaled(3)        -- 15
local m = obj.scaled(obj, 3)   -- эквивалентно
```

- В Lua функция — значение первого класса: её можно присваивать в таблицы, передавать аргументом и возвращать.
- `function t.name(...) ... end` — синтаксический сахар для `t.name = function(...) ... end`; `function t:name(...) ... end` добавляет неявный первый параметр `self`.
- В Recoil базовые обработчики аддонов запускают чанк гаджета/виджета/скрипта в отдельном окружении (`setfenv`), поэтому объявления `function widget:Foo()`/`function gadget:Foo()` пишут в таблицу аддона, а не в глобальный `_G`. [VERIFIED_SOURCE] ([gadgets.lua:210-213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L210), [widgets.lua:404-406](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L404), [unit_script.lua:725-729](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L725))

## Возвраты и несколько значений

Lua-функция может вернуть несколько значений; они подставляются в конце списка аргументов/присваиваний:

```lua
local function minmax(a, b)
  if a < b then return a, b end
  return b, a
end

local lo, hi = minmax(10, 3)      -- lo=3, hi=10
local onlyFirst = minmax(10, 3)   -- onlyFirst=3, остальное отброшено
local t = { minmax(4, 2) }        -- {2, 4}
```

- Функция без явного `return` возвращает `nil`/пустой список значений.
- `return f()` — tail call (оптимизируется Lua); используйте для возврата без лишнего стека.
- При передаче таблицы как последнего аргумента без скобок/длины возвращаются все её элементы (см. `unpack`).

## Varargs (`...`)

```lua
local function count(...)
  return select("#", ...), select(1, ...)
end

local function forward(...)
  return f(...)           -- проброс всех аргументов
end

local function join(sep, ...)
  return table.concat({ ... }, sep)
end
```

- В Lua 5.1 старый совместимый режим `arg` отключён (`LUA_COMPAT_VARARG` undefined), поэтому используйте `...` и `select`/`table.pack`-подобные локальные таблицы. [VERIFIED_SOURCE] ([luaconf.h:332-338](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L332))
- `select("#", ...)` возвращает количество аргументов, включая `nil`; `select(i, ...)` — i-й и последующие. [VERIFIED_SOURCE] ([lbaselib.cpp:369-380](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L369))
- При помещении varargs в таблицу `{ ... }` помните, что `nil` создаёт «дыры», а `#` для таблицы с дырами не определён; для точного числа аргументов сохраняйте `local n = select("#", ...)`. [VERIFIED_SOURCE] ([lvm.cpp:543-560](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lvm.cpp#L543))
- Ограничения компилятора Lua 5.1: до 200 локальных переменных (`LUAI_MAXVARS`) и до 60 upvalue на функцию (`LUAI_MAXUPVALUES`). [VERIFIED_SOURCE] ([luaconf.h:479-489](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L479))
- Стек Lua: `LUAI_MAXCSTACK = 8000` слотов, `LUAI_MAXCCALLS = 200` вложенных C-вызовов, `LUAI_MAXCALLS = 20000`. [VERIFIED_SOURCE] ([luaconf.h:437-475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/luaconf.h#L437))

## Замыкания и upvalues

Замыкание захватывает локальные переменные внешней функции по ссылке:

```lua
local function makeCounter()
  local n = 0
  return function()
    n = n + 1
    return n
  end
end

local c = makeCounter()
c() -- 1
c() -- 2
```

Особенности:

- Захваченная переменная живёт, пока существует хотя бы одно замыкание на неё; это частая причина удержания больших таблиц (см. [memory-gc.md](memory-gc.md)).
- В цикле создавайте отдельную локальную переменную на итерацию, если замыкание должно помнить конкретное значение:

```lua
local callbacks = {}
for i = 1, 3 do
  local captured = i
  callbacks[i] = function() return captured end
end
```

- В обработчиках гаджетов/виджетов `function gadget:Initialize()` использует таблицу `gadget` как окружение; локальные переменные файла-чанка остаются upvalues функций и живут, пока существует чанк/замыкания. [VERIFIED_SOURCE] ([gadgets.lua:197-213](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197))

## Функции как значения в Recoil API

- Call-in'ы — это глобальные функции, которые движок/обработчик ищет по имени (`HasCallIn` проверяет `_G[name]` и `type == function`). [VERIFIED_SOURCE] ([LuaHandle.cpp:686-707](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L686))
- `Script.UpdateCallIn(name)` перерегистрирует call-in после создания/удаления глобальной функции; базовые `gadgets.lua`/`widgets.lua` вызывают его при изменении списков. [VERIFIED_SOURCE] ([LuaHandle.cpp:4736-4742](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4736), [gadgets.lua:521-540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L521))
- `Script.DelayByFrames(n, fn, ...)` принимает функцию и аргументы, сохраняя ссылки в registry до кадра `GetLuaSimFrame() + n`; функция вызывается в контексте соответствующего handle. [VERIFIED_SOURCE] ([LuaHandle.cpp:4681-4707](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4681))
- `CallAsTeam(team, fn, ...)` вызывает функцию с временными правами команды и возвращает её результаты (после восстановления прав). [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:2563-2653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2563))

## Метатаблицы

Метатаблица задаёт поведение таблицы/объекта через специальные поля-метаметоды. В Lua 5.1 поддерживаются:

| Метаметод | Событие |
|---|---|
| `__index` | чтение отсутствующего ключа (`t[k]`); таблица или функция |
| `__newindex` | запись в отсутствующий ключ |
| `__call` | вызов объекта как функции (`obj(...)`) |
| `__add`, `__sub`, `__mul`, `__div`, `__mod`, `__pow`, `__unm` | арифметика |
| `__concat` | конкатенация `..` |
| `__len` | оператор `#` (в Lua 5.1 **не** вызывается для таблиц; работает для userdata) |
| `__eq`, `__lt`, `__le` | сравнения |
| `__tostring` | `tostring(obj)` |
| `__metatable` | защита метатаблицы (`getmetatable`/`setmetatable`) |
| `__mode` | слабые таблицы (`"k"`, `"v"`, `"kv"`) |
| `__gc` | финализатор userdata (не таблиц в 5.1) |

Примечание про `__len`: в Lua 5.1 метаметод `__len` для таблиц не вызывается; `#t` использует длину массива (`luaH_getn`). [VERIFIED_SOURCE] ([lvm.cpp:543-560](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lvm.cpp#L543)) Для userdata (включая объекты движка) метаметоды задаются C++-сторонами.

### Пример: значения по умолчанию

```lua
local defaults = { hp = 100, speed = 1 }
local unit = setmetatable({}, {
  __index = function(_, key)
    return defaults[key]
  end,
})

print(unit.hp) -- 100 (из __index)
unit.hp = 50
print(unit.hp) -- 50
```

### Пример: read-only proxy (как `SYNCED`)

```lua
local backing = { value = 42 }
local proxy = setmetatable({}, {
  __index = function(_, k) return backing[k] end,
  __newindex = function() error("read-only") end,
  __metatable = "protected",
})
```

Именно такой приём использует движок для `SYNCED`: запись в результат (`__newindex`) и доступ к метатаблице (`__metatable`) выбрасывают ошибки `Attempt to write to SYNCED table`/`Attempt to access SYNCED metatable`. [VERIFIED_SOURCE] ([LuaSyncedTable.cpp:37-67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L37))

### ООП-паттерны

#### Класс через метатаблицу

```lua
local Unit = {}
Unit.__index = Unit

function Unit.new(name, hp)
  return setmetatable({ name = name, hp = hp }, Unit)
end

function Unit:damage(n)
  self.hp = math.max(0, self.hp - n)
end

local u = Unit.new("tank", 100)
u:damage(30)
```

#### Наследование

```lua
local Base = {}
Base.__index = Base
function Base:describe() return self.name end

local Derived = setmetatable({}, { __index = Base })
Derived.__index = Derived
function Derived.new(name) return setmetatable({ name = name }, Derived) end

local d = Derived.new("builder")
d:describe() -- "builder"
```

#### «Объект» через замыкания

```lua
local function newCounter(start)
  local n = start or 0
  return {
    inc = function() n = n + 1; return n end,
    get = function() return n end,
  }
end
```

Такой вариант инкапсулирует состояние, но каждая функция создаёт отдельное замыкание; для тысяч объектов таблица с метатаблицей обычно экономнее.

## Особенности метатаблиц в Recoil

- **Метатаблицы не копируются** при межконтекстной передаче (`SYNCED`, `SendToUnsynced`, `Script.LuaXYZ`): копируется только содержимое таблиц. [VERIFIED_SOURCE] ([LuaUtils.cpp:97-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L97), [LuaHandleSynced.cpp:2027](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2027))
- `newproxy` (создание userdata с метатаблицей) в synced удалён как sync-небезопасный; в unsynced доступен из базовой библиотеки. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L456), [lbaselib.cpp:645-669](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lbaselib.cpp#L645))
- Для userdata движка (например, zip-файлов, FBO, шрифтов) используются метатаблицы `__index`, `__newindex`, `__gc`; это внутренние C++-объекты, не создавайте их вручную. [VERIFIED_SOURCE] ([LuaScream.cpp:45-61](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaScream.cpp#L45), [LuaFBOs.cpp:64-78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFBOs.cpp#L64))
- `getmetatable`/`setmetatable` работают и в synced, и в unsynced; но злоупотребление `__index`/`__newindex` в hot-path (каждый кадр, каждый юнит) заметно по производительности.
- **Desync-риск**: не используйте в synced метаметоды, результат которых зависит от случайности/времени/порядка обхода таблиц. Для детерминизма в synced используйте `gsRNG` через `math.random` (движковая обёртка) и не полагайтесь на `pairs` в игровой логике. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:1905-1952](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1905))
