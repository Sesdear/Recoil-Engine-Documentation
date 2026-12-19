<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# math (расширения) — bit_and — smoothstep

Страниц в группе: 1; функций на странице: 16.

---

### `math.bit_and` {#fn-math-bit-and}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the bitwise AND of all arguments. Only use up to 24 bit integers.

#### Сигнатура

```lua
math.bit_and(...: integer) -> integer result
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `...` | `integer` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result = math.bit_and(arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:289](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L289)
    - **Регистрация в C++:** `bit_and` — [rts/Lua/LuaMathExtra.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L46)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.bit_bits` {#fn-math-bit-bits}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Set each of the bits of a 24 bit integer. Returns result = result OR (1 << a1) OR (1 << a2) OR ...;)

#### Сигнатура

```lua
math.bit_bits(...: integer) -> integer result
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `...` | `integer` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result = math.bit_bits(arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:337](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L337)
    - **Регистрация в C++:** `bit_bits` — [rts/Lua/LuaMathExtra.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L49)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.bit_inv` {#fn-math-bit-inv}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the bitwise NOT of the 24 bit integer argument.

#### Сигнатура

```lua
math.bit_inv(value: integer) -> integer result
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `value` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result = math.bit_inv(value)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L323)
    - **Регистрация в C++:** `bit_inv` — [rts/Lua/LuaMathExtra.cpp:48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L48)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.bit_or` {#fn-math-bit-or}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the bitwise OR of all arguments. Only use up to 24 bit integers.

#### Сигнатура

```lua
math.bit_or(...: integer) -> integer result
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `...` | `integer` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result = math.bit_or(arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L272)
    - **Регистрация в C++:** `bit_or` — [rts/Lua/LuaMathExtra.cpp:45](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L45)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.bit_xor` {#fn-math-bit-xor}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the bitwise XOR of all arguments. Only use up to 24 bit integers.

#### Сигнатура

```lua
math.bit_xor(...: integer) -> integer result
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `...` | `integer` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result = math.bit_xor(arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L306)
    - **Регистрация в C++:** `bit_xor` — [rts/Lua/LuaMathExtra.cpp:47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L47)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.clamp` {#fn-math-clamp}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns x clamped to min and max boundaries.

#### Сигнатура

```lua
math.clamp(value: number, min: number, max: number) -> number clamped
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `value` | `number` | да | — |  |
| `min` | `number` | да | — |  |
| `max` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `clamped` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local clamped = math.clamp(value, min, max)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L99)
    - **Регистрация в C++:** `clamp` — [rts/Lua/LuaMathExtra.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L37)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.diag` {#fn-math-diag}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the length of the diagonal of an n-dimensional box (or the length of
an n-component vector). Rather quick method that does not handle intermediate
overflows/underflows nor is made for numerical stability.

#### Сигнатура

```lua
math.diag(x: number, ...: number) -> number diagonal
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `...` | `number` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `diagonal` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local diagonal = math.diag(x, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L76)
    - **Регистрация в C++:** `diag` — [rts/Lua/LuaMathExtra.cpp:36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L36)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.erf` {#fn-math-erf}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns erf(x), the Gauss error function, between -1 and 1.

#### Сигнатура

```lua
math.erf(x: number) -> number erf
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `erf` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local erf = math.erf(x)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L195)
    - **Регистрация в C++:** `erf` — [rts/Lua/LuaMathExtra.cpp:41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L41)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.hypot` {#fn-math-hypot}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the length of hypotenuse of right angle triangle with sides x and y,
equivalent to `sqrt(x*x + y*y)`, but has better numerical stability and
internally handles intermediate overflows/underflows, but is also slower.

#### Сигнатура

```lua
math.hypot(x: number, y: number) -> number hypotenuse
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `hypotenuse` | `sqrt(x*x+y*y)` |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local hypotenuse = math.hypot(x, y)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L59)
    - **Регистрация в C++:** `hypot` — [rts/Lua/LuaMathExtra.cpp:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L35)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.mix` {#fn-math-mix}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns linear interpolation between x and y with ratio a (x+(y-x)*a).

#### Сигнатура

```lua
math.mix(x: number, y: number, a: number) -> number mixed
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `y` | `number` | да | — |  |
| `a` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `mixed` | (x+(y-x)*a) |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local mixed = math.mix(x, y, a)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L143)
    - **Регистрация в C++:** `mix` — [rts/Lua/LuaMathExtra.cpp:39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L39)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.normalize` {#fn-math-normalize}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns the normalize vector of an given vector.

#### Сигнатура

```lua
math.normalize(x: number, ...: number) -> number ...
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `...` | `number` | нет | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `...` | normalized |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local result1 = math.normalize(x, arg1)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L225)
    - **Регистрация в C++:** `normalize` — [rts/Lua/LuaMathExtra.cpp:43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L43)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.random` {#fn-math-random}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
math.random() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
math.random()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)
    - **Регистрация в C++:** `SyncedRandom` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.randomseed` {#fn-math-randomseed}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

**Назначение.**

Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. Технические подробности и ссылка на исходник — ниже.

#### Сигнатура

```lua
math.randomseed() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaRules (synced).
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
math.randomseed()
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)
    - **Регистрация в C++:** `SyncedRandomSeed` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.round` {#fn-math-round}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns x rounded to n decimals, if n is omitted or <=0, rounds to nearest
integer. Note that Spring's Lua interpreter uses 32-bit floats for all
numbers so max. precision is ~7 decimal digits.

#### Сигнатура

```lua
math.round(x: number, decimals: number) -> number rounded
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |
| `decimals` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `rounded` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local rounded = math.round(x, decimals)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L162)
    - **Регистрация в C++:** `round` — [rts/Lua/LuaMathExtra.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L40)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.sgn` {#fn-math-sgn}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Returns 0 if x == 0, 1 if x > 0, -1 if x < 0

#### Сигнатура

```lua
math.sgn(x: number) -> number sign
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `sign` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local sign = math.sgn(x)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L122)
    - **Регистрация в C++:** `sgn` — [rts/Lua/LuaMathExtra.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L38)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `math.smoothstep` {#fn-math-smoothstep}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Applies the smoothstep function

#### Сигнатура

```lua
math.smoothstep(edge0: number, edge1: number, v: number) -> number smoothstep
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `edge0` | `number` | да | — |  |
| `edge1` | `number` | да | — |  |
| `v` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `number` | `smoothstep` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
local smoothstep = math.smoothstep(edge0, edge1, v)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMathExtra.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L208)
    - **Регистрация в C++:** `smoothstep` — [rts/Lua/LuaMathExtra.cpp:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L42)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
