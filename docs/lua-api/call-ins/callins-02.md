<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Callins (базовые события Lua handle) — GameID … TextEditing

Записей на странице: 45.

---

### `Callins:GameID` {#fn-callins-gameid}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GameID(gameID: string) -> nil
```

Called once to deliver the gameID

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `gameID` | `string` | да | — | encoded in hex. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:927](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L927)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GameLoaded` {#fn-callins-gameloaded}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GameLoaded() -> nil
```

Called once when a game finishes loading from a native save (`.ssf`), paused at the saved frame.

Takes the place of `GameStart`. Not called for old style Lua saves, which use `GameStart` plus `Load`.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:770](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L770)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GameOver` {#fn-callins-gameover}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GameOver(winningAllyTeams: AllyTeamID[]) -> nil
```

Called when the game ends

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `winningAllyTeams` | `AllyTeamID[]` | да | — | list of winning allyTeams, if empty the game result was undecided (like when dropping from an host). |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:792](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L792)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GamePaused` {#fn-callins-gamepaused}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GamePaused(playerID: PlayerID, paused: boolean) -> nil
```

Called when the game is paused.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `paused` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:819](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L819)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GamePreload` {#fn-callins-gamepreload}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GamePreload() -> nil
```

Called before the 0 gameframe.

Is not called when a saved game is loaded.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:724](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L724)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GameProgress` {#fn-callins-gameprogress}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GameProgress(serverFrameNum: integer) -> nil
```

Called every 60 frames, calculating delta between `GameFrame` and `GameProgress`.

Can give an ETA about catching up with simulation for mid-game join players.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `serverFrameNum` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3300](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3300)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GameSetup` {#fn-callins-gamesetup}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GameSetup(state: READY_MESSAGE, ready: boolean, playerStates: table<PlayerID,READY_STATE>) -> boolean? gameHandled, boolean? newReady
```

Fired when the pregame stage is reached

Pregame is the stage where player readiness is managed before a game starts.
Game only starts once all players are ready.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `state` | `READY_MESSAGE` | да | — | the current message the engine would display to the player |
| 2 | `ready` | `boolean` | да | — | whether the player is currently ready or not |
| 3 | `playerStates` | `table<PlayerID,READY_STATE>` | да | — | indexed by playerID |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `gameHandled` | disables the engine ui when true |
| `boolean?` | `newReady` | whether the player is ready (ignored unless `gameHandled = true`) |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4214)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GameStart` {#fn-callins-gamestart}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GameStart() -> nil
```

Called upon the start of the game.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:747](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L747)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GetTooltip` {#fn-callins-gettooltip}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GetTooltip(x: integer, y: integer) -> string tooltip
```

Called when `Spring.IsAbove` returns true.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — |  |
| 2 | `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `tooltip` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3753](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3753)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GotChatMsg` {#fn-callins-gotchatmsg}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GotChatMsg(msg: string, playerID: PlayerID) -> nil
```

Called when a player issues a UI command e.g. types /foo or /luarules foo.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `msg` | `string` | да | — |  |
| 2 | `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:630](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L630)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GroupChanged` {#fn-callins-groupchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GroupChanged(groupID: GroupID) -> nil
```

Called when a unit is added to or removed from a control group.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `groupID` | `GroupID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4023](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4023)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:Initialize` {#fn-callins-initialize}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:Initialize() -> nil
```

Called when the addon is (re)loaded.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L526)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:IsAbove` {#fn-callins-isabove}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:IsAbove(x: integer, y: integer) -> boolean isAbove
```

Called every `Update`.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — |  |
| 2 | `y` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `isAbove` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3722](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3722)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:KeyBindingsChanged` {#fn-callins-keybindingschanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:KeyBindingsChanged() -> nil
```

Called after a keybinding command runs.

Called when:

- A keybinding command runs, e.g. `bind k action`. This may fire even when nothing actually changed (e.g. a redundant bind), so treat it as "a binding command ran", not a guarantee that bindings differ. An operation covering multiple keybindings fires a single event at the end, e.g. `keyreload`.
- Any operation that changes how actions are retrieved from input triggers happened, e.g. `fakemeta space`.

Nothing is passed; call `Spring.GetKeyBindings` to read the current state.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3343](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3343)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:KeyMapChanged` {#fn-callins-keymapchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:KeyMapChanged() -> nil
```

Called when the keymap changes

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3369](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3369)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:KeyPress` {#fn-callins-keypress}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:KeyPress(keyCode: integer, mods: KeyModifiers, isRepeat: boolean, label: string, utf32char: integer, scanCode: integer, actionList: table?) -> boolean halt
```

Called repeatedly when a key is pressed down.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `keyCode` | `integer` | да | — |  |
| 2 | `mods` | `KeyModifiers` | да | — |  |
| 3 | `isRepeat` | `boolean` | да | — | If you want an action to occur only once check for isRepeat == false. |
| 4 | `label` | `string` | да | — | the name of the key |
| 5 | `utf32char` | `integer` | да | — | (deprecated) always 0 |
| 6 | `scanCode` | `integer` | да | — |  |
| 7 | `actionList` | `table?` | нет | — | the list of actions for this keypress, when available |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `halt` | whether to halt the chain for consumers of the keypress |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3411](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3411)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:KeyRelease` {#fn-callins-keyrelease}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:KeyRelease(keyCode: integer, mods: KeyModifiers, label: string, utf32char: integer, scanCode: integer, actionList: table?) -> boolean
```

Called when the key is released.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `keyCode` | `integer` | да | — |  |
| 2 | `mods` | `KeyModifiers` | да | — |  |
| 3 | `label` | `string` | да | — | the name of the key |
| 4 | `utf32char` | `integer` | да | — | (deprecated) always 0 |
| 5 | `scanCode` | `integer` | да | — |  |
| 6 | `actionList` | `table?` | нет | — | the list of actions for this keyrelease, when available |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3479](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3479)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:Load` {#fn-callins-load}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:Load(zipReader: table) -> nil
```

Called after `GamePreload` and before `GameStart`. See Lua_SaveLoad.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `zipReader` | `table` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:662](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L662)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:LoadCode` {#fn-callins-loadcode}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:LoadCode() -> nil
```

Called when the game is (re)loaded.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:531](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L531)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MapDrawCmd` {#fn-callins-mapdrawcmd}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:MapDrawCmd(playerID: PlayerID, type: "point", posX: number, posY: number, posZ: number, label: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `type` | `"point"` | да | — |  |
| 3 | `posX` | `number` | да | — |  |
| 4 | `posY` | `number` | да | — |  |
| 5 | `posZ` | `number` | да | — |  |
| 6 | `label` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4111](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4111)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MapDrawCmd` {#fn-callins-mapdrawcmd-2}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Callins:MapDrawCmd(playerID: PlayerID, type: "line", pos1X: number, pos1Y: number, pos1Z: number, pos2X: number, pos2Y: number, pos2Z: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `type` | `"line"` | да | — |  |
| 3 | `pos1X` | `number` | да | — |  |
| 4 | `pos1Y` | `number` | да | — |  |
| 5 | `pos1Z` | `number` | да | — |  |
| 6 | `pos2X` | `number` | да | — |  |
| 7 | `pos2Y` | `number` | да | — |  |
| 8 | `pos2Z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4120)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MapDrawCmd` {#fn-callins-mapdrawcmd-3}

**call-in** · **VERIFIED_SOURCE** · **перегрузка 3**

```lua
Callins:MapDrawCmd(playerID: PlayerID, type: "erase", posX: number, posY: number, posZ: number, radius: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `type` | `"erase"` | да | — |  |
| 3 | `posX` | `number` | да | — |  |
| 4 | `posY` | `number` | да | — |  |
| 5 | `posZ` | `number` | да | — |  |
| 6 | `radius` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4131)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MiniMapGeometryChanged` {#fn-callins-minimapgeometrychanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:MiniMapGeometryChanged(newPosX: integer, newPosY: integer, newDimX: integer, newDimY: integer, oldPosX: integer, oldPosY: integer, oldDimX: integer, oldDimY: integer) -> nil
```

Called when the MiniMap Geometry changes

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `newPosX` | `integer` | да | — | New x position in pixels. |
| 2 | `newPosY` | `integer` | да | — | New y position in pixels. |
| 3 | `newDimX` | `integer` | да | — | New width in pixels. |
| 4 | `newDimY` | `integer` | да | — | New height in pixels. |
| 5 | `oldPosX` | `integer` | да | — | Old x position in pixels. |
| 6 | `oldPosY` | `integer` | да | — | Old y position in pixels. |
| 7 | `oldDimX` | `integer` | да | — | Old width in pixels. |
| 8 | `oldDimY` | `integer` | да | — | Old height in pixels. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3903](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3903)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MiniMapRotationChanged` {#fn-callins-minimaprotationchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:MiniMapRotationChanged(newRot: number, oldRot: number) -> nil
```

Called when the MiniMap rotation changes

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `newRot` | `number` | да | — | MiniMap rotation in radians |
| 2 | `oldRot` | `number` | да | — | MiniMap old rotation in radians |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3854](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3854)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MiniMapStateChanged` {#fn-callins-minimapstatechanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:MiniMapStateChanged(isMinimized: boolean, isMaximized: boolean, isSlaved: boolean) -> nil
```

Called when the MiniMap minimizes or maximizes changes

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `isMinimized` | `boolean` | да | — |  |
| 2 | `isMaximized` | `boolean` | да | — |  |
| 3 | `isSlaved` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3876](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3876)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MouseMove` {#fn-callins-mousemove}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:MouseMove(x: integer, y: integer, dx: integer, dy: integer, button: integer) -> nil
```

Called when the mouse is moved.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — | final x position |
| 2 | `y` | `integer` | да | — | final y position |
| 3 | `dx` | `integer` | да | — | distance travelled in x |
| 4 | `dy` | `integer` | да | — | distance travelled in y |
| 5 | `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3660](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3660)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MousePress` {#fn-callins-mousepress}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:MousePress(x: integer, y: integer, button: integer) -> boolean becomeMouseOwner
```

Called when a mouse button is pressed.

The button parameter supports up to 7 buttons. Must return true for `MouseRelease` and other functions to be called.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — |  |
| 2 | `y` | `integer` | да | — |  |
| 3 | `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `becomeMouseOwner` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3598](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3598)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MouseRelease` {#fn-callins-mouserelease}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:MouseRelease(x: integer, y: integer, button: integer) -> boolean becomeMouseOwner
```

Called when a mouse button is released.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `integer` | да | — |  |
| 2 | `y` | `integer` | да | — |  |
| 3 | `button` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `becomeMouseOwner` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3631](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3631)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:MouseWheel` {#fn-callins-mousewheel}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:MouseWheel(up: boolean, value: number) -> nil
```

Called when the mouse wheel is moved.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `up` | `boolean` | да | — | the direction |
| 2 | `value` | `number` | да | — | the amount travelled |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3695](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3695)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:NanoParticleUpdate` {#fn-callins-nanoparticleupdate}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:NanoParticleUpdate(events: number[], eventCount: integer, gameFrame: integer) -> nil
```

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

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `events` | `number[]` | да | — | Flat event records. |
| 2 | `eventCount` | `integer` | да | — | Number of records in `events`. |
| 3 | `gameFrame` | `integer` | да | — | Current simulation frame. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2761](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2761)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:PlayerAdded` {#fn-callins-playeradded}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:PlayerAdded(playerID: PlayerID) -> nil
```

Called whenever a new player joins the game.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1029](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1029)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:PlayerChanged` {#fn-callins-playerchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:PlayerChanged(playerID: PlayerID) -> nil
```

Called whenever a player's status changes e.g. becoming a spectator.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1005](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1005)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:PlayerRemoved` {#fn-callins-playerremoved}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:PlayerRemoved(playerID: PlayerID, reason: integer) -> nil
```

Called whenever a player is removed from the game.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `reason` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:1053](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1053)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:ProjectileCreated` {#fn-callins-projectilecreated}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:ProjectileCreated(proID: ProjectileID, proOwnerID: UnitID, weaponDefID: WeaponDefID) -> nil
```

Called when the projectile is created.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `proID` | `ProjectileID` | да | — |  |
| 2 | `proOwnerID` | `UnitID` | да | — |  |
| 3 | `weaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2212)

**См. также:** `Script.SetWatchProjectile`, `Script.SetWatchWeapon`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:ProjectileDestroyed` {#fn-callins-projectiledestroyed}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:ProjectileDestroyed(proID: ProjectileID, ownerID: UnitID, proWeaponDefID: WeaponDefID) -> nil
```

Called when the projectile is destroyed.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `proID` | `ProjectileID` | да | — |  |
| 2 | `ownerID` | `UnitID` | да | — |  |
| 3 | `proWeaponDefID` | `WeaponDefID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2264)

**См. также:** `Script.SetWatchProjectile`, `Script.SetWatchWeapon`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:RecvLuaMsg` {#fn-callins-recvluamsg}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:RecvLuaMsg(msg: string, playerID: PlayerID) -> nil
```

Receives messages from unsynced sent via `Spring.SendLuaRulesMsg` or `Spring.SendLuaUIMsg`.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `msg` | `string` | да | — |  |
| 2 | `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2431](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2431)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:RecvSkirmishAIMessage` {#fn-callins-recvskirmishaimessage}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:RecvSkirmishAIMessage(aiTeam: TeamID, dataStr: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `aiTeam` | `TeamID` | да | — |  |
| 2 | `dataStr` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4268](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4268)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:RenderUnitDestroyed` {#fn-callins-renderunitdestroyed}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:RenderUnitDestroyed(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID) -> nil
```

Called just before a unit is invalid, after it finishes its death animation.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2065](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2065)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:Save` {#fn-callins-save}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:Save(zip: table) -> nil
```

Called when a chat command '/save' or '/savegame' is received.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `zip` | `table` | да | — | a userdatum representing the savegame zip file. See Lua_SaveLoad. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2567](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2567)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:Shutdown` {#fn-callins-shutdown}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:Shutdown() -> nil
```

Called when the addon or the game is shutdown.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:608](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L608)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:StockpileChanged` {#fn-callins-stockpilechanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:StockpileChanged(unitID: UnitID, unitDefID: UnitDefID, unitTeam: TeamID, weaponNum: integer, oldCount: integer, newCount: integer) -> nil
```

Called when a units stockpile of weapons increases or decreases.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — |  |
| 2 | `unitDefID` | `UnitDefID` | да | — |  |
| 3 | `unitTeam` | `TeamID` | да | — |  |
| 4 | `weaponNum` | `integer` | да | — |  |
| 5 | `oldCount` | `integer` | да | — |  |
| 6 | `newCount` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2396](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2396)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:SunChanged` {#fn-callins-sunchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:SunChanged() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2745](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2745)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:TeamChanged` {#fn-callins-teamchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:TeamChanged(teamID: TeamID) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:982](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L982)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:TeamDied` {#fn-callins-teamdied}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:TeamDied(teamID: TeamID) -> nil
```

Called when a team dies (see `Spring.KillTeam`).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:958](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L958)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:TextEditing` {#fn-callins-textediting}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:TextEditing(utf8: string, start: integer, length: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `utf8` | `string` | да | — |  |
| 2 | `start` | `integer` | да | — |  |
| 3 | `length` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3568](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3568)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
