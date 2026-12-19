<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Callins (базовые события Lua handle) — GameID … TextEditing

Записей на странице: 45.

---

### `Callins:GameID` {#fn-callins-gameid}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called once to deliver the gameID

#### Сигнатура

```lua
Callins:GameID(gameID: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `gameID` | `string` | да | — | encoded in hex. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GameID(gameID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:927](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L927)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GameLoaded` {#fn-callins-gameloaded}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called once when a game finishes loading from a native save (`.ssf`), paused at the saved frame.

Takes the place of `GameStart`. Not called for old style Lua saves, which use `GameStart` plus `Load`.

#### Сигнатура

```lua
Callins:GameLoaded() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GameLoaded()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:770](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L770)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GameOver` {#fn-callins-gameover}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the game ends

#### Сигнатура

```lua
Callins:GameOver(winningAllyTeams: AllyTeamID[]) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `winningAllyTeams` | `AllyTeamID[]` | да | — | list of winning allyTeams, if empty the game result was undecided (like when dropping from an host). |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GameOver(winningAllyTeams)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:792](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L792)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GamePaused` {#fn-callins-gamepaused}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the game is paused.

#### Сигнатура

```lua
Callins:GamePaused(playerID: PlayerID, paused: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |
| `paused` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GamePaused(playerID, paused)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:819](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L819)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GamePreload` {#fn-callins-gamepreload}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called before the 0 gameframe.

Is not called when a saved game is loaded.

#### Сигнатура

```lua
Callins:GamePreload() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GamePreload()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:724](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L724)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GameProgress` {#fn-callins-gameprogress}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called every 60 frames, calculating delta between `GameFrame` and `GameProgress`.

Can give an ETA about catching up with simulation for mid-game join players.

#### Сигнатура

```lua
Callins:GameProgress(serverFrameNum: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `serverFrameNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GameProgress(serverFrameNum)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3300](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3300)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GameSetup` {#fn-callins-gamesetup}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Fired when the pregame stage is reached

Pregame is the stage where player readiness is managed before a game starts.
Game only starts once all players are ready.

#### Сигнатура

```lua
Callins:GameSetup(state: READY_MESSAGE, ready: boolean, playerStates: table<PlayerID,READY_STATE>) -> boolean? gameHandled, boolean? newReady
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `state` | `READY_MESSAGE` | да | — | the current message the engine would display to the player |
| `ready` | `boolean` | да | — | whether the player is currently ready or not |
| `playerStates` | `table<PlayerID,READY_STATE>` | да | — | indexed by playerID |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `gameHandled` | disables the engine ui when true |
| `boolean?` | `newReady` | whether the player is ready (ignored unless `gameHandled = true`) |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GameSetup(state, ready, playerStates)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4214)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GameStart` {#fn-callins-gamestart}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called upon the start of the game.

#### Сигнатура

```lua
Callins:GameStart() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GameStart()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:747](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L747)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GetTooltip` {#fn-callins-gettooltip}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when `Spring.IsAbove` returns true.

#### Сигнатура

```lua
Callins:GetTooltip(x: integer, y: integer) -> string tooltip
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — |  |
| `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GetTooltip(x, y)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3753](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3753)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GotChatMsg` {#fn-callins-gotchatmsg}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a player issues a UI command e.g. types /foo or /luarules foo.

#### Сигнатура

```lua
Callins:GotChatMsg(msg: string, playerID: PlayerID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `msg` | `string` | да | — |  |
| `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GotChatMsg(msg, playerID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:630](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L630)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GroupChanged` {#fn-callins-groupchanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a unit is added to or removed from a control group.

#### Сигнатура

```lua
Callins:GroupChanged(groupID: GroupID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `groupID` | `GroupID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:GroupChanged(groupID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4023](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4023)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:Initialize` {#fn-callins-initialize}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the addon is (re)loaded.

#### Сигнатура

```lua
Callins:Initialize() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:Initialize()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L526)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:IsAbove` {#fn-callins-isabove}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called every `Update`.

#### Сигнатура

```lua
Callins:IsAbove(x: integer, y: integer) -> boolean isAbove
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — |  |
| `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `isAbove` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:IsAbove(x, y)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3722](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3722)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:KeyBindingsChanged` {#fn-callins-keybindingschanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called after a keybinding command runs.

Called when:

- A keybinding command runs, e.g. `bind k action`. This may fire even when nothing actually changed (e.g. a redundant bind), so treat it as "a binding command ran", not a guarantee that bindings differ. An operation covering multiple keybindings fires a single event at the end, e.g. `keyreload`.
- Any operation that changes how actions are retrieved from input triggers happened, e.g. `fakemeta space`.

Nothing is passed; call `Spring.GetKeyBindings` to read the current state.

#### Сигнатура

```lua
Callins:KeyBindingsChanged() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:KeyBindingsChanged()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3343](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3343)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:KeyMapChanged` {#fn-callins-keymapchanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the keymap changes

#### Сигнатура

```lua
Callins:KeyMapChanged() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:KeyMapChanged()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3369](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3369)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:KeyPress` {#fn-callins-keypress}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called repeatedly when a key is pressed down.

#### Сигнатура

```lua
Callins:KeyPress(keyCode: integer, mods: KeyModifiers, isRepeat: boolean, label: string, utf32char: integer, scanCode: integer, actionList: table?) -> boolean halt
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `keyCode` | `integer` | да | — |  |
| `mods` | `KeyModifiers` | да | — |  |
| `isRepeat` | `boolean` | да | — | If you want an action to occur only once check for isRepeat == false. |
| `label` | `string` | да | — | the name of the key |
| `utf32char` | `integer` | да | — | (deprecated) always 0 |
| `scanCode` | `integer` | да | — |  |
| `actionList` | `table?` | нет | — | the list of actions for this keypress, when available |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `halt` | whether to halt the chain for consumers of the keypress |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:KeyPress(keyCode, mods, isRepeat, label, utf32char, scanCode, actionList)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3411](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3411)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:KeyRelease` {#fn-callins-keyrelease}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the key is released.

#### Сигнатура

```lua
Callins:KeyRelease(keyCode: integer, mods: KeyModifiers, label: string, utf32char: integer, scanCode: integer, actionList: table?) -> boolean
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `keyCode` | `integer` | да | — |  |
| `mods` | `KeyModifiers` | да | — |  |
| `label` | `string` | да | — | the name of the key |
| `utf32char` | `integer` | да | — | (deprecated) always 0 |
| `scanCode` | `integer` | да | — |  |
| `actionList` | `table?` | нет | — | the list of actions for this keyrelease, when available |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:KeyRelease(keyCode, mods, label, utf32char, scanCode, actionList)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3479](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3479)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:Load` {#fn-callins-load}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called after `GamePreload` and before `GameStart`. See Lua_SaveLoad.

#### Сигнатура

```lua
Callins:Load(zipReader: table) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `zipReader` | `table` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:Load(zipReader)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L662)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:LoadCode` {#fn-callins-loadcode}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the game is (re)loaded.

#### Сигнатура

```lua
Callins:LoadCode() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:LoadCode()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L531)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MapDrawCmd` {#fn-callins-mapdrawcmd}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:MapDrawCmd(playerID: PlayerID, type: "point", posX: number, posY: number, posZ: number, label: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |
| `type` | `"point"` | да | — |  |
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `label` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MapDrawCmd(playerID, type, posX, posY, posZ, label)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4111)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MapDrawCmd` {#fn-callins-mapdrawcmd-2}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 2**

#### Сигнатура

```lua
Callins:MapDrawCmd(playerID: PlayerID, type: "line", pos1X: number, pos1Y: number, pos1Z: number, pos2X: number, pos2Y: number, pos2Z: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |
| `type` | `"line"` | да | — |  |
| `pos1X` | `number` | да | — |  |
| `pos1Y` | `number` | да | — |  |
| `pos1Z` | `number` | да | — |  |
| `pos2X` | `number` | да | — |  |
| `pos2Y` | `number` | да | — |  |
| `pos2Z` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 2:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MapDrawCmd(playerID, type, pos1X, pos1Y, pos1Z, pos2X, pos2Y, pos2Z)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4120)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MapDrawCmd` {#fn-callins-mapdrawcmd-3}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 3**

#### Сигнатура

```lua
Callins:MapDrawCmd(playerID: PlayerID, type: "erase", posX: number, posY: number, posZ: number, radius: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |
| `type` | `"erase"` | да | — |  |
| `posX` | `number` | да | — |  |
| `posY` | `number` | да | — |  |
| `posZ` | `number` | да | — |  |
| `radius` | `number` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- **Перегрузка 3:** проверяйте число и типы аргументов по сигнатуре выше.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MapDrawCmd(playerID, type, posX, posY, posZ, radius)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4131)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MiniMapGeometryChanged` {#fn-callins-minimapgeometrychanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the MiniMap Geometry changes

#### Сигнатура

```lua
Callins:MiniMapGeometryChanged(newPosX: integer, newPosY: integer, newDimX: integer, newDimY: integer, oldPosX: integer, oldPosY: integer, oldDimX: integer, oldDimY: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `newPosX` | `integer` | да | — | New x position in pixels. |
| `newPosY` | `integer` | да | — | New y position in pixels. |
| `newDimX` | `integer` | да | — | New width in pixels. |
| `newDimY` | `integer` | да | — | New height in pixels. |
| `oldPosX` | `integer` | да | — | Old x position in pixels. |
| `oldPosY` | `integer` | да | — | Old y position in pixels. |
| `oldDimX` | `integer` | да | — | Old width in pixels. |
| `oldDimY` | `integer` | да | — | Old height in pixels. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MiniMapGeometryChanged(newPosX, newPosY, newDimX, newDimY, oldPosX, oldPosY, oldDimX, oldDimY)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3903](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3903)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MiniMapRotationChanged` {#fn-callins-minimaprotationchanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the MiniMap rotation changes

#### Сигнатура

```lua
Callins:MiniMapRotationChanged(newRot: number, oldRot: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `newRot` | `number` | да | — | MiniMap rotation in radians |
| `oldRot` | `number` | да | — | MiniMap old rotation in radians |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MiniMapRotationChanged(newRot, oldRot)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3854](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3854)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MiniMapStateChanged` {#fn-callins-minimapstatechanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the MiniMap minimizes or maximizes changes

#### Сигнатура

```lua
Callins:MiniMapStateChanged(isMinimized: boolean, isMaximized: boolean, isSlaved: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `isMinimized` | `boolean` | да | — |  |
| `isMaximized` | `boolean` | да | — |  |
| `isSlaved` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MiniMapStateChanged(isMinimized, isMaximized, isSlaved)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3876](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3876)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MouseMove` {#fn-callins-mousemove}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the mouse is moved.

#### Сигнатура

```lua
Callins:MouseMove(x: integer, y: integer, dx: integer, dy: integer, button: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — | final x position |
| `y` | `integer` | да | — | final y position |
| `dx` | `integer` | да | — | distance travelled in x |
| `dy` | `integer` | да | — | distance travelled in y |
| `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MouseMove(x, y, dx, dy, button)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3660)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MousePress` {#fn-callins-mousepress}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a mouse button is pressed.

The button parameter supports up to 7 buttons. Must return true for `MouseRelease` and other functions to be called.

#### Сигнатура

```lua
Callins:MousePress(x: integer, y: integer, button: integer) -> boolean becomeMouseOwner
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — |  |
| `y` | `integer` | да | — |  |
| `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `becomeMouseOwner` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MousePress(x, y, button)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3598](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3598)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MouseRelease` {#fn-callins-mouserelease}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a mouse button is released.

#### Сигнатура

```lua
Callins:MouseRelease(x: integer, y: integer, button: integer) -> boolean becomeMouseOwner
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `x` | `integer` | да | — |  |
| `y` | `integer` | да | — |  |
| `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `becomeMouseOwner` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MouseRelease(x, y, button)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3631](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3631)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:MouseWheel` {#fn-callins-mousewheel}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the mouse wheel is moved.

#### Сигнатура

```lua
Callins:MouseWheel(up: boolean, value: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `up` | `boolean` | да | — | the direction |
| `value` | `number` | да | — | the amount travelled |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:MouseWheel(up, value)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3695](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3695)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:NanoParticleUpdate` {#fn-callins-nanoparticleupdate}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Batched nano particle lifecycle changes.

Only sent while the `NanoParticlesGL4` and `NanoParticlesUpdateLuaUI`
springsettings are both on, and only for the sampled fraction of particles
set by `NanoParticlesUpdateLuaUISampleRate` - one event per particle per
frame would overwhelm any consumer. Intended for deferred-lighting widgets.

Events are passed as one flat numeric array to keep the marshalling cost
down. Each event occupies 13 consecutive entries:
`{operation, lightID, px, py, pz, vx, vy, vz, remainingLife, r, g, b, builderBuildSpeed}`.

Operations are 1 = spawn, 2 = update, 3 = remove, 4 = reset.

A particle's lifetime is fixed when it spawns, so `remainingLife` is exact and
consumers are expected to expire their own state from it; operation 3 is
reserved and currently never sent. A reset means every previously reported
lightID is gone and any state keyed on them should be dropped; it is always
the first event of its batch.

Particles are not projectiles and have no projectile ID; `lightID` is unique,
negative, and only valid until the particle expires or a reset arrives.

#### Сигнатура

```lua
Callins:NanoParticleUpdate(events: number[], eventCount: integer, gameFrame: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `events` | `number[]` | да | — | Flat event records. |
| `eventCount` | `integer` | да | — | Number of records in `events`. |
| `gameFrame` | `integer` | да | — | Current simulation frame. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:NanoParticleUpdate(events, eventCount, gameFrame)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2761](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2761)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:PlayerAdded` {#fn-callins-playeradded}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever a new player joins the game.

#### Сигнатура

```lua
Callins:PlayerAdded(playerID: PlayerID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:PlayerAdded(playerID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1029](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1029)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:PlayerChanged` {#fn-callins-playerchanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever a player's status changes e.g. becoming a spectator.

#### Сигнатура

```lua
Callins:PlayerChanged(playerID: PlayerID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:PlayerChanged(playerID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1005](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1005)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:PlayerRemoved` {#fn-callins-playerremoved}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever a player is removed from the game.

#### Сигнатура

```lua
Callins:PlayerRemoved(playerID: PlayerID, reason: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `playerID` | `PlayerID` | да | — |  |
| `reason` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:PlayerRemoved(playerID, reason)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:1053](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1053)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:ProjectileCreated` {#fn-callins-projectilecreated}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the projectile is created.

#### Сигнатура

```lua
Callins:ProjectileCreated(proID: ProjectileID, proOwnerID: UnitID, weaponDefID: WeaponDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `proID` | `ProjectileID` | да | — |  |
| `proOwnerID` | `UnitID` | да | — |  |
| `weaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:ProjectileCreated(proID, proOwnerID, weaponDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Script.SetWatchProjectile`, `Script.SetWatchWeapon`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2212)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:ProjectileDestroyed` {#fn-callins-projectiledestroyed}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the projectile is destroyed.

#### Сигнатура

```lua
Callins:ProjectileDestroyed(proID: ProjectileID, ownerID: UnitID, proWeaponDefID: WeaponDefID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `proID` | `ProjectileID` | да | — |  |
| `ownerID` | `UnitID` | да | — |  |
| `proWeaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:ProjectileDestroyed(proID, ownerID, proWeaponDefID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Script.SetWatchProjectile`, `Script.SetWatchWeapon`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2264)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:RecvLuaMsg` {#fn-callins-recvluamsg}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Receives messages from unsynced sent via `Spring.SendLuaRulesMsg` or `Spring.SendLuaUIMsg`.

#### Сигнатура

```lua
Callins:RecvLuaMsg(msg: string, playerID: PlayerID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `msg` | `string` | да | — |  |
| `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:RecvLuaMsg(msg, playerID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2431](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2431)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:RecvSkirmishAIMessage` {#fn-callins-recvskirmishaimessage}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:RecvSkirmishAIMessage(aiTeam: TeamID, dataStr: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `aiTeam` | `TeamID` | да | — |  |
| `dataStr` | `string` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:RecvSkirmishAIMessage(aiTeam, dataStr)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4268)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:RenderUnitDestroyed` {#fn-callins-renderunitdestroyed}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called just before a unit is invalid, after it finishes its death animation.

#### Сигнатура

```lua
Callins:RenderUnitDestroyed(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:RenderUnitDestroyed(unitID, unitDefID, unitTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2065](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2065)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:Save` {#fn-callins-save}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a chat command '/save' or '/savegame' is received.

#### Сигнатура

```lua
Callins:Save(zip: table) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `zip` | `table` | да | — | a userdatum representing the savegame zip file. See Lua_SaveLoad. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:Save(zip)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2567](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2567)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:Shutdown` {#fn-callins-shutdown}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the addon or the game is shutdown.

#### Сигнатура

```lua
Callins:Shutdown() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:Shutdown()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:608](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L608)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:StockpileChanged` {#fn-callins-stockpilechanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a units stockpile of weapons increases or decreases.

#### Сигнатура

```lua
Callins:StockpileChanged(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, weaponNum: integer, oldCount: integer, newCount: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitID` | `UnitID` | да | — |  |
| `unitDefID` | `UnitDefID` | да | — |  |
| `unitTeam` | `TeamID` | да | — |  |
| `weaponNum` | `integer` | да | — |  |
| `oldCount` | `integer` | да | — |  |
| `newCount` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:StockpileChanged(unitID, unitDefID, unitTeam, weaponNum, oldCount, newCount)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2396](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2396)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:SunChanged` {#fn-callins-sunchanged}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:SunChanged() -> nil
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:SunChanged()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2745](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2745)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:TeamChanged` {#fn-callins-teamchanged}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:TeamChanged(teamID: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:TeamChanged(teamID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:982](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L982)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:TeamDied` {#fn-callins-teamdied}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a team dies (see `Spring.KillTeam`).

#### Сигнатура

```lua
Callins:TeamDied(teamID: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:TeamDied(teamID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:958](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L958)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:TextEditing` {#fn-callins-textediting}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:TextEditing(utf8: string, start: integer, length: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `utf8` | `string` | да | — |  |
| `start` | `integer` | да | — |  |
| `length` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

Не возвращает значений (`nil`).

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:TextEditing(utf8, start, length)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3568](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3568)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
