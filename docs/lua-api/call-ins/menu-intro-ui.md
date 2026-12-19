<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Menu / Intro / UI call-in'ы

Записей на странице: 6.

---

### `Menu:ActivateGame` {#fn-menu-activategame}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever LuaMenu is on with a game loaded.

#### Сигнатура

```lua
Menu:ActivateGame() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaMenu.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:ActivateGame()
    -- ...
end
```

См. практические руководства: [LuaMenu](../../lua/luamenu.md), [LuaIntro](../../lua/luaintro.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMenu.cpp:350](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L350)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Menu:ActivateMenu` {#fn-menu-activatemenu}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever LuaMenu is on with no game loaded.

#### Сигнатура

```lua
Menu:ActivateMenu() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaMenu.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:ActivateMenu()
    -- ...
end
```

См. практические руководства: [LuaMenu](../../lua/luamenu.md), [LuaIntro](../../lua/luaintro.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMenu.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L329)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Menu:AllowDraw` {#fn-menu-allowdraw}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Enables Draw{Genesis,Screen,ScreenPost} callins if true is returned,
otherwise they are called once every 30 seconds. Only active when a game
isn't running.

#### Сигнатура

```lua
Menu:AllowDraw() -> boolean allowDraw
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allowDraw` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaMenu.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowDraw()
    -- ...
end
```

См. практические руководства: [LuaMenu](../../lua/luamenu.md), [LuaIntro](../../lua/luaintro.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaMenu.cpp:370](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L370)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `UI:ConfigureLayout` {#fn-ui-configurelayout}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
UI:ConfigureLayout() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:ConfigureLayout()
    -- ...
end
```

См. практические руководства: [LuaMenu](../../lua/luamenu.md), [LuaIntro](../../lua/luaintro.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaUI.cpp:281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L281)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Intro:DrawLoadScreen` {#fn-intro-drawloadscreen}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Draws custom load screens.

#### Сигнатура

```lua
Intro:DrawLoadScreen() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaIntro.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:DrawLoadScreen()
    -- ...
end
```

См. практические руководства: [LuaMenu](../../lua/luamenu.md), [LuaIntro](../../lua/luaintro.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaIntro.cpp:305](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L305)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Intro:LoadProgress` {#fn-intro-loadprogress}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Intro:LoadProgress(message: string, replaceLastLine: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `message` | `string` | да | — |  |
| `replaceLastLine` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaIntro.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:LoadProgress(message, replaceLastLine)
    -- ...
end
```

См. практические руководства: [LuaMenu](../../lua/luamenu.md), [LuaIntro](../../lua/luaintro.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaIntro.cpp:332](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L332)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
