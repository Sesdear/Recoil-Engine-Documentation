<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# math (расширения) — bit_and — smoothstep

Страниц в группе: 1; функций на странице: 16.

---

### `math.bit_and` {#fn-math-bit-and}

**call-out** · **VERIFIED_SOURCE**

```lua
math.bit_and(...: integer) -> integer result
```

Returns the bitwise AND of all arguments. Only use up to 24 bit integers.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `...` | `integer` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:289](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L289)

**Регистрация в C++:** `bit_and` — [rts/Lua/LuaMathExtra.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L46)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.bit_bits` {#fn-math-bit-bits}

**call-out** · **VERIFIED_SOURCE**

```lua
math.bit_bits(...: integer) -> integer result
```

Set each of the bits of a 24 bit integer. Returns result = result OR (1 << a1) OR (1 << a2) OR ...;)

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `...` | `integer` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:337](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L337)

**Регистрация в C++:** `bit_bits` — [rts/Lua/LuaMathExtra.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L49)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.bit_inv` {#fn-math-bit-inv}

**call-out** · **VERIFIED_SOURCE**

```lua
math.bit_inv(value: integer) -> integer result
```

Returns the bitwise NOT of the 24 bit integer argument.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `value` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L323)

**Регистрация в C++:** `bit_inv` — [rts/Lua/LuaMathExtra.cpp:48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L48)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.bit_or` {#fn-math-bit-or}

**call-out** · **VERIFIED_SOURCE**

```lua
math.bit_or(...: integer) -> integer result
```

Returns the bitwise OR of all arguments. Only use up to 24 bit integers.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `...` | `integer` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L272)

**Регистрация в C++:** `bit_or` — [rts/Lua/LuaMathExtra.cpp:45](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L45)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.bit_xor` {#fn-math-bit-xor}

**call-out** · **VERIFIED_SOURCE**

```lua
math.bit_xor(...: integer) -> integer result
```

Returns the bitwise XOR of all arguments. Only use up to 24 bit integers.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `...` | `integer` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `result` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L306)

**Регистрация в C++:** `bit_xor` — [rts/Lua/LuaMathExtra.cpp:47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L47)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.clamp` {#fn-math-clamp}

**call-out** · **VERIFIED_SOURCE**

```lua
math.clamp(value: number, min: number, max: number) -> number clamped
```

Returns x clamped to min and max boundaries.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `value` | `number` | да | — |  |
| 2 | `min` | `number` | да | — |  |
| 3 | `max` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `clamped` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L99)

**Регистрация в C++:** `clamp` — [rts/Lua/LuaMathExtra.cpp:37](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L37)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.diag` {#fn-math-diag}

**call-out** · **VERIFIED_SOURCE**

```lua
math.diag(x: number, ...: number) -> number diagonal
```

Returns the length of the diagonal of an n-dimensional box (or the length of
an n-component vector). Rather quick method that does not handle intermediate
overflows/underflows nor is made for numerical stability.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `...` | `number` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `diagonal` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L76)

**Регистрация в C++:** `diag` — [rts/Lua/LuaMathExtra.cpp:36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L36)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.erf` {#fn-math-erf}

**call-out** · **VERIFIED_SOURCE**

```lua
math.erf(x: number) -> number erf
```

Returns erf(x), the Gauss error function, between -1 and 1.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `erf` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L195)

**Регистрация в C++:** `erf` — [rts/Lua/LuaMathExtra.cpp:41](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L41)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.hypot` {#fn-math-hypot}

**call-out** · **VERIFIED_SOURCE**

```lua
math.hypot(x: number, y: number) -> number hypotenuse
```

Returns the length of hypotenuse of right angle triangle with sides x and y,
equivalent to `sqrt(x*x + y*y)`, but has better numerical stability and
internally handles intermediate overflows/underflows, but is also slower.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `hypotenuse` | `sqrt(x*x+y*y)` |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L59)

**Регистрация в C++:** `hypot` — [rts/Lua/LuaMathExtra.cpp:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L35)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.mix` {#fn-math-mix}

**call-out** · **VERIFIED_SOURCE**

```lua
math.mix(x: number, y: number, a: number) -> number mixed
```

Returns linear interpolation between x and y with ratio a (x+(y-x)*a).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `a` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `mixed` | (x+(y-x)*a) |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L143)

**Регистрация в C++:** `mix` — [rts/Lua/LuaMathExtra.cpp:39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L39)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.normalize` {#fn-math-normalize}

**call-out** · **VERIFIED_SOURCE**

```lua
math.normalize(x: number, ...: number) -> number ...
```

Returns the normalize vector of an given vector.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `...` | `number` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `...` | normalized |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L225)

**Регистрация в C++:** `normalize` — [rts/Lua/LuaMathExtra.cpp:43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L43)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.random` {#fn-math-random}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
math.random() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**Регистрация в C++:** `SyncedRandom` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.randomseed` {#fn-math-randomseed}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
math.randomseed() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (synced), LuaRules (synced)

**Источник:** [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

**Регистрация в C++:** `SyncedRandomSeed` — [rts/Lua/LuaHandleSynced.cpp:427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L427)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.round` {#fn-math-round}

**call-out** · **VERIFIED_SOURCE**

```lua
math.round(x: number, decimals: number) -> number rounded
```

Returns x rounded to n decimals, if n is omitted or <=0, rounds to nearest
integer. Note that Spring's Lua interpreter uses 32-bit floats for all
numbers so max. precision is ~7 decimal digits.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `decimals` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `rounded` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L162)

**Регистрация в C++:** `round` — [rts/Lua/LuaMathExtra.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L40)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.sgn` {#fn-math-sgn}

**call-out** · **VERIFIED_SOURCE**

```lua
math.sgn(x: number) -> number sign
```

Returns 0 if x == 0, 1 if x > 0, -1 if x < 0

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `sign` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L122)

**Регистрация в C++:** `sgn` — [rts/Lua/LuaMathExtra.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L38)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `math.smoothstep` {#fn-math-smoothstep}

**call-out** · **VERIFIED_SOURCE**

```lua
math.smoothstep(edge0: number, edge1: number, v: number) -> number smoothstep
```

Applies the smoothstep function

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `edge0` | `number` | да | — |  |
| 2 | `edge1` | `number` | да | — |  |
| 3 | `v` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `number` | `smoothstep` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaMathExtra.cpp:208](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L208)

**Регистрация в C++:** `smoothstep` — [rts/Lua/LuaMathExtra.cpp:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMathExtra.cpp#L42)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
