<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# debug (расширения) — clearEmulatedInput — emulateMouseWheel

Страниц в группе: 1; функций на странице: 7.

---

### `debug.clearEmulatedInput` {#fn-debug-clearemulatedinput}

**call-out** · **VERIFIED_SOURCE**

```lua
debug.clearEmulatedInput() -> nil
```

Release everything currently held via emulation.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaDebugExtra.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L200)

**Регистрация в C++:** `ClearEmulatedInputLua` — [rts/Lua/LuaDebugExtra.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L49)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `debug.emulateKeyPress` {#fn-debug-emulatekeypress}

**call-out** · **VERIFIED_SOURCE**

```lua
debug.emulateKeyPress(keycode: integer) -> nil
```

Emulate a keyboard key being pressed and held.

Fires the KeyPress event and holds the key down (merged with real hardware
state) until released or cleared. The accompanying scancode is derived from
the keycode using the currently active system keyboard layout.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `keycode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaDebugExtra.cpp:100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L100)

**Регистрация в C++:** `EmulateKeyPress` — [rts/Lua/LuaDebugExtra.cpp:43](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L43)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `debug.emulateKeyRelease` {#fn-debug-emulatekeyrelease}

**call-out** · **VERIFIED_SOURCE**

```lua
debug.emulateKeyRelease(keycode: integer) -> nil
```

Emulate a held keyboard key being released.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `keycode` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaDebugExtra.cpp:113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L113)

**Регистрация в C++:** `EmulateKeyRelease` — [rts/Lua/LuaDebugExtra.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L44)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `debug.emulateMouseMove` {#fn-debug-emulatemousemove}

**call-out** · **VERIFIED_SOURCE**

```lua
debug.emulateMouseMove(x: integer, y: integer) -> nil
```

Emulate the cursor moving to a screen position.

Fires a MouseMove through the normal pipeline. Coordinates use the bottom-left
origin like the rest of the Lua screen API. Does not move the OS cursor.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — |  |
| 2 | `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaDebugExtra.cpp:174](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L174)

**Регистрация в C++:** `EmulateMouseMove` — [rts/Lua/LuaDebugExtra.cpp:47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L47)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `debug.emulateMousePress` {#fn-debug-emulatemousepress}

**call-out** · **VERIFIED_SOURCE**

```lua
debug.emulateMousePress(button: integer) -> nil
```

Emulate a mouse button being pressed and held.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaDebugExtra.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L122)

**Регистрация в C++:** `EmulateMousePress` — [rts/Lua/LuaDebugExtra.cpp:45](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L45)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `debug.emulateMouseRelease` {#fn-debug-emulatemouserelease}

**call-out** · **VERIFIED_SOURCE**

```lua
debug.emulateMouseRelease(button: integer) -> nil
```

Emulate a held mouse button being released.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaDebugExtra.cpp:153](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L153)

**Регистрация в C++:** `EmulateMouseRelease` — [rts/Lua/LuaDebugExtra.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L46)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `debug.emulateMouseWheel` {#fn-debug-emulatemousewheel}

**call-out** · **VERIFIED_SOURCE** · **без doc-комментария**

```lua
debug.emulateMouseWheel() -> nil
```

> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. См. ссылку на исходник ниже.

**Контексты:** LuaGaia (unsynced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaDebugExtra.cpp:48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L48)

**Регистрация в C++:** `EmulateMouseWheel` — [rts/Lua/LuaDebugExtra.cpp:48](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L48)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
