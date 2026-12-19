<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Menu / Intro / UI call-in'ы

Записей на странице: 6.

---

### `Menu:ActivateGame` {#fn-menu-activategame}

**call-in** · **VERIFIED_SOURCE**

```lua
Menu:ActivateGame() -> nil
```

Called whenever LuaMenu is on with a game loaded.

**Контексты:** LuaMenu

**Источник:** [rts/Lua/LuaMenu.cpp:350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L350)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Menu:ActivateMenu` {#fn-menu-activatemenu}

**call-in** · **VERIFIED_SOURCE**

```lua
Menu:ActivateMenu() -> nil
```

Called whenever LuaMenu is on with no game loaded.

**Контексты:** LuaMenu

**Источник:** [rts/Lua/LuaMenu.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L329)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Menu:AllowDraw` {#fn-menu-allowdraw}

**call-in** · **VERIFIED_SOURCE**

```lua
Menu:AllowDraw() -> boolean allowDraw
```

Enables Draw{Genesis,Screen,ScreenPost} callins if true is returned,
otherwise they are called once every 30 seconds. Only active when a game
isn't running.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowDraw` |  |

**Контексты:** LuaMenu

**Источник:** [rts/Lua/LuaMenu.cpp:370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L370)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `UI:ConfigureLayout` {#fn-ui-configurelayout}

**call-in** · **VERIFIED_SOURCE**

```lua
UI:ConfigureLayout() -> nil
```

**Контексты:** LuaUI

**Источник:** [rts/Lua/LuaUI.cpp:281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L281)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Intro:DrawLoadScreen` {#fn-intro-drawloadscreen}

**call-in** · **VERIFIED_SOURCE**

```lua
Intro:DrawLoadScreen() -> nil
```

Draws custom load screens.

**Контексты:** LuaIntro

**Источник:** [rts/Lua/LuaIntro.cpp:305](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L305)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Intro:LoadProgress` {#fn-intro-loadprogress}

**call-in** · **VERIFIED_SOURCE**

```lua
Intro:LoadProgress(message: string, replaceLastLine: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |
| 2 | `replaceLastLine` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaIntro

**Источник:** [rts/Lua/LuaIntro.cpp:332](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L332)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
