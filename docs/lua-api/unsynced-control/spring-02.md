<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Unsynced Control API — SendLuaMenuMsg — SetGroundDecalTexture

Функции управления клиентской частью: звук, ввод, UI, конфигурация.

Страниц в группе: 3; функций на странице: 57.

Другие страницы группы: [AddMapLight — SendLuaGaiaMsg](spring-01.md) · [SetGroundDecalTextureParams — Yield](spring-03.md)

---

### `Spring.SendLuaMenuMsg` {#fn-spring-sendluamenumsg}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendLuaMenuMsg(msg: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `msg` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3896](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3896)

**Регистрация в C++:** `SendLuaMenuMsg` — [rts/Lua/LuaUnsyncedCtrl.cpp:261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L261)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendLuaRulesMsg` {#fn-spring-sendluarulesmsg}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendLuaRulesMsg(message: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3878](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878)

**Регистрация в C++:** `SendLuaRulesMsg` — [rts/Lua/LuaUnsyncedCtrl.cpp:260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L260)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendLuaUIMsg` {#fn-spring-sendluauimsg}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendLuaUIMsg(message: string, mode: string?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |
| 2 | `mode` | `string?` | нет | `""` | "s"/"specs" \| "a"/"allies" |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3834](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834)

**Регистрация в C++:** `CLuaMenu::SendLuaUIMsg` — [rts/Lua/LuaMenu.cpp:221](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L221); `SendLuaUIMsg` — [rts/Lua/LuaUnsyncedCtrl.cpp:258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L258)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendMessage` {#fn-spring-sendmessage}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendMessage(message: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:668](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L668)

**Регистрация в C++:** `SendMessage` — [rts/Lua/LuaUnsyncedCtrl.cpp:134](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L134)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendMessageToAllyTeam` {#fn-spring-sendmessagetoallyteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendMessageToAllyTeam(allyID: AllyTeamID, message: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `allyID` | `AllyTeamID` | да | — |  |
| 2 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:731](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L731)

**Регистрация в C++:** `SendMessageToAllyTeam` — [rts/Lua/LuaUnsyncedCtrl.cpp:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L137)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendMessageToPlayer` {#fn-spring-sendmessagetoplayer}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendMessageToPlayer(playerID: PlayerID, message: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `playerID` | `PlayerID` | да | — |  |
| 2 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:703](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L703)

**Регистрация в C++:** `SendMessageToPlayer` — [rts/Lua/LuaUnsyncedCtrl.cpp:135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L135)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendMessageToSpectators` {#fn-spring-sendmessagetospectators}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendMessageToSpectators(message: string) -> nil
```

Send a message to spectators.

If `message` contains ``"`<PLAYER#>`"`` (where `#` is a player ID) it will be
replaced with the player's name. e.g.

```lua
Spring.SendMessageToSpectators("`<PLAYER1>` did something") -- "ProRusher did something"
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — | Message to send. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:679](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L679)

**Регистрация в C++:** `SendMessageToSpectators` — [rts/Lua/LuaUnsyncedCtrl.cpp:138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L138)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendMessageToTeam` {#fn-spring-sendmessagetoteam}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendMessageToTeam(teamID: TeamID, message: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `teamID` | `TeamID` | да | — |  |
| 2 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:717](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L717)

**Регистрация в C++:** `SendMessageToTeam` — [rts/Lua/LuaUnsyncedCtrl.cpp:136](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L136)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendPrivateChat` {#fn-spring-sendprivatechat}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendPrivateChat(message: string, playerID: PlayerID) -> nil
```

Sends a private chat message to a specific player ID.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |
| 2 | `playerID` | `PlayerID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:638](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L638)

**Регистрация в C++:** `SendPrivateChat` — [rts/Lua/LuaUnsyncedCtrl.cpp:143](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L143)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendPublicChat` {#fn-spring-sendpublicchat}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendPublicChat(message: string) -> nil
```

Sends a chat message to everyone (players and spectators).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:592](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L592)

**Регистрация в C++:** `SendPublicChat` — [rts/Lua/LuaUnsyncedCtrl.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L140)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendSkirmishAIMessage` {#fn-spring-sendskirmishaimessage}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendSkirmishAIMessage(aiTeam: TeamID, message: string) -> boolean? ai_processed
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `aiTeam` | `TeamID` | да | — |  |
| 2 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `ai_processed` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4424](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4424)

**Регистрация в C++:** `SendSkirmishAIMessage` — [rts/Lua/LuaUnsyncedCtrl.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L314)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SendSpectatorChat` {#fn-spring-sendspectatorchat}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SendSpectatorChat(message: string) -> nil
```

Sends a chat message to spectators. Works even if you're a player.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `message` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:623](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L623)

**Регистрация в C++:** `SendSpectatorChat` — [rts/Lua/LuaUnsyncedCtrl.cpp:142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L142)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetActiveCommand` {#fn-spring-setactivecommand}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetActiveCommand(action: string, actionExtra: string?) -> boolean? commandSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `action` | `string` | да | — |  |
| 2 | `actionExtra` | `string?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `commandSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2875](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2875)

**Регистрация в C++:** `SetActiveCommand` — [rts/Lua/LuaUnsyncedCtrl.cpp:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L266)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetActiveCommand` {#fn-spring-setactivecommand-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
Spring.SetActiveCommand(cmdIndex: integer, button: integer?, leftClick: boolean?, rightClick: boolean?, alt: boolean?, ctrl: boolean?, meta: boolean?, shift: boolean?) -> boolean? commandSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cmdIndex` | `integer` | да | — |  |
| 2 | `button` | `integer?` | нет | — | (Default: `1`) |
| 3 | `leftClick` | `boolean?` | нет | — |  |
| 4 | `rightClick` | `boolean?` | нет | — |  |
| 5 | `alt` | `boolean?` | нет | — |  |
| 6 | `ctrl` | `boolean?` | нет | — |  |
| 7 | `meta` | `boolean?` | нет | — |  |
| 8 | `shift` | `boolean?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean?` | `commandSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2882](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2882)

**Регистрация в C++:** `SetActiveCommand` — [rts/Lua/LuaUnsyncedCtrl.cpp:266](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L266)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetAtmosphere` {#fn-spring-setatmosphere}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetAtmosphere(params: AtmosphereParams) -> nil
```

Set atmosphere parameters

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `params` | `AtmosphereParams` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4154)

**Регистрация в C++:** `SetAtmosphere` — [rts/Lua/LuaUnsyncedCtrl.cpp:307](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L307)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetAutoShowMetal` {#fn-spring-setautoshowmetal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetAutoShowMetal(autoShow: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `autoShow` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4505](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4505)

**Регистрация в C++:** `SetAutoShowMetal` — [rts/Lua/LuaUnsyncedCtrl.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L193)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetBoxSelectionByEngine` {#fn-spring-setboxselectionbyengine}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetBoxSelectionByEngine(state: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `state` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2967](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2967)

**Регистрация в C++:** `SetBoxSelectionByEngine` — [rts/Lua/LuaUnsyncedCtrl.cpp:174](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L174)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetBuildFacing` {#fn-spring-setbuildfacing}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetBuildFacing(facing: FacingInteger) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `facing` | `FacingInteger` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3812](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3812)

**Регистрация в C++:** `SetBuildFacing` — [rts/Lua/LuaUnsyncedCtrl.cpp:305](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L305)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetBuildSpacing` {#fn-spring-setbuildspacing}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetBuildSpacing(spacing: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `spacing` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3797](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3797)

**Регистрация в C++:** `SetBuildSpacing` — [rts/Lua/LuaUnsyncedCtrl.cpp:304](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L304)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetCameraOffset` {#fn-spring-setcameraoffset}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetCameraOffset(posX: number?, posY: number?, posZ: number?, tiltX: number?, tiltY: number?, tiltZ: number?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number?` | нет | `0.0f` | (Default: `0`) |
| 2 | `posY` | `number?` | нет | `0.0f` | (Default: `0`) |
| 3 | `posZ` | `number?` | нет | `0.0f` | (Default: `0`) |
| 4 | `tiltX` | `number?` | нет | `0.0f` | (Default: `0`) |
| 5 | `tiltY` | `number?` | нет | `0.0f` | (Default: `0`) |
| 6 | `tiltZ` | `number?` | нет | `0.0f` | (Default: `0`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1267](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1267)

**Регистрация в C++:** `SetCameraOffset` — [rts/Lua/LuaUnsyncedCtrl.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L274)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetCameraState` {#fn-spring-setcamerastate}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetCameraState(cameraState: CameraState, transitionTime: number?, transitionTimeFactor: number?, transitionTimeExponent: number?) -> boolean set
```

Set camera state.

`transitionTimeFactor` defaults to "CamTimeFactor" springsetting unless set
previously.

`transitionTimeExponent` defaults to "CamTimeExponent" springsetting unless
set previously.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cameraState` | `CameraState` | да | — | The fields must be consistent with the name/mode and current/new camera mode. |
| 2 | `transitionTime` | `number?` | нет | `0.0f` | (Default: `0`) in nanoseconds |
| 3 | `transitionTimeFactor` | `number?` | нет | `camHandler->GetTransitionTimeFactor()` | Multiplicative factor applied to this and all subsequent transition times for this camera mode. |
| 4 | `transitionTimeExponent` | `number?` | нет | `camHandler->GetTransitionTimeExponent()` | Tween factor applied to this and all subsequent transitions for this camera mode. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `set` | `true` when applied without errors, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1292](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1292)

**Регистрация в C++:** `SetCameraState` — [rts/Lua/LuaUnsyncedCtrl.cpp:154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L154)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetCameraTarget` {#fn-spring-setcameratarget}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetCameraTarget(x: number, y: number, z: number, transTime: number?, dirX: number?, dirY: number?, dirZ: number?) -> nil
```

For Spring Engine XZ represents horizontal, from north west corner of map and Y vertical, from water level and rising.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |
| 4 | `transTime` | `number?` | нет | `0.5f` | (Default: `0.5`) transition duration; values below zero are clamped to zero |
| 5 | `dirX` | `number?` | нет | `(camera->GetDir()).x` | (Default: current camera direction X) |
| 6 | `dirY` | `number?` | нет | `(camera->GetDir()).y` | (Default: current camera direction Y) |
| 7 | `dirZ` | `number?` | нет | `(camera->GetDir()).z` | (Default: current camera direction Z) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1226)

**Регистрация в C++:** `SetCameraTarget` — [rts/Lua/LuaUnsyncedCtrl.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L155)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetClipboard` {#fn-spring-setclipboard}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetClipboard(text: string) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `text` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5594](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5594)

**Регистрация в C++:** `LuaUnsyncedCtrl::SetClipboard` — [rts/Lua/LuaMenu.cpp:198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L198); `SetClipboard` — [rts/Lua/LuaUnsyncedCtrl.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L272)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetConfigFloat` {#fn-spring-setconfigfloat}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetConfigFloat(name: string, value: number, useOverlay: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |
| 2 | `value` | `number` | да | — |  |
| 3 | `useOverlay` | `boolean?` | нет | `false` | (Default: `false`) If `true`, the value will only be set in memory, and not be restored for the next game. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3357](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3357)

**Регистрация в C++:** `LuaUnsyncedCtrl::SetConfigFloat` — [rts/Lua/LuaIntro.cpp:180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L180); `LuaUnsyncedCtrl::SetConfigFloat` — [rts/Lua/LuaMenu.cpp:189](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L189); `SetConfigFloat` — [rts/Lua/LuaUnsyncedCtrl.cpp:244](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L244)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetConfigInt` {#fn-spring-setconfigint}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetConfigInt(name: string, value: integer, useOverlay: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |
| 2 | `value` | `integer` | да | — |  |
| 3 | `useOverlay` | `boolean?` | нет | `false` | (Default: `false`) If `true`, the value will only be set in memory, and not be restored for the next game. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3328)

**Регистрация в C++:** `LuaUnsyncedCtrl::SetConfigInt` — [rts/Lua/LuaIntro.cpp:179](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L179); `LuaUnsyncedCtrl::SetConfigInt` — [rts/Lua/LuaMenu.cpp:188](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L188); `SetConfigInt` — [rts/Lua/LuaUnsyncedCtrl.cpp:243](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L243)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetConfigString` {#fn-spring-setconfigstring}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetConfigString(name: string, value: string, useOverlay: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `name` | `string` | да | — |  |
| 2 | `value` | `string` | да | — |  |
| 3 | `useOverlay` | `boolean?` | нет | `false` | (Default: `false`) If `true`, the value will only be set in memory, and not be restored for the next game. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3381](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3381)

**Регистрация в C++:** `LuaUnsyncedCtrl::SetConfigString` — [rts/Lua/LuaIntro.cpp:181](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L181); `LuaUnsyncedCtrl::SetConfigString` — [rts/Lua/LuaMenu.cpp:190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L190); `SetConfigString` — [rts/Lua/LuaUnsyncedCtrl.cpp:245](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L245)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetCustomCommandDrawData` {#fn-spring-setcustomcommanddrawdata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetCustomCommandDrawData(cmdID: integer, cmdReference: string|integer|nil, color: rgba?, showArea: boolean?) -> nil
```

Register your custom cmd so it gets visible in the unit's cmd queue

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cmdID` | `integer` | да | — |  |
| 2 | `cmdReference` | `string\|integer\|nil` | да | — | The name or ID of an icon for command. Pass `nil` to clear draw data for command. |
| 3 | `color` | `rgba?` | нет | — | (Default: white) |
| 4 | `showArea` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3141)

**Регистрация в C++:** `SetCustomCommandDrawData` — [rts/Lua/LuaUnsyncedCtrl.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L191)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetCustomPaletteColor` {#fn-spring-setcustompalettecolor}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetCustomPaletteColor(index: integer, r: number, g: number, b: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `index` | `integer` | да | — | 0-based index into custom palette (0..1791, maps to palette slots 256..2047) |
| 2 | `r` | `number` | да | — |  |
| 3 | `g` | `number` | да | — |  |
| 4 | `b` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3009](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3009)

**Регистрация в C++:** `SetCustomPaletteColor` — [rts/Lua/LuaUnsyncedCtrl.cpp:184](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L184)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDollyCameraCurve` {#fn-spring-setdollycameracurve}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDollyCameraCurve(degree: integer, cpoints: ControlPoint[], knots: table) -> nil
```

Sets Dolly Camera movement Curve

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `degree` | `integer` | да | — |  |
| 2 | `cpoints` | `ControlPoint[]` | да | — | NURBS control point positions. |
| 3 | `knots` | `table` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1406](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1406)

**Регистрация в C++:** `SetDollyCameraCurve` — [rts/Lua/LuaUnsyncedCtrl.cpp:162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L162)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDollyCameraLookCurve` {#fn-spring-setdollycameralookcurve}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDollyCameraLookCurve(degree: integer, cpoints: ControlPoint[], knots: table) -> nil
```

Sets Dolly Camera Look Curve

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `degree` | `integer` | да | — |  |
| 2 | `cpoints` | `ControlPoint[]` | да | — | NURBS control point positions. |
| 3 | `knots` | `table` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1460](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1460)

**Регистрация в C++:** `SetDollyCameraLookCurve` — [rts/Lua/LuaUnsyncedCtrl.cpp:163](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L163)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDollyCameraLookPosition` {#fn-spring-setdollycameralookposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDollyCameraLookPosition(x: number, y: number, z: number) -> nil
```

Sets Dolly Camera Look Position

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1484](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1484)

**Регистрация в C++:** `SetDollyCameraLookPosition` — [rts/Lua/LuaUnsyncedCtrl.cpp:164](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L164)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDollyCameraLookUnit` {#fn-spring-setdollycameralookunit}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDollyCameraLookUnit(unitID: UnitID) -> nil
```

Sets target unit for Dolly Camera to look towards

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitID` | `UnitID` | да | — | The unit to look at. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1504](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1504)

**Регистрация в C++:** `SetDollyCameraLookUnit` — [rts/Lua/LuaUnsyncedCtrl.cpp:165](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L165)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDollyCameraMode` {#fn-spring-setdollycameramode}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDollyCameraMode(mode: 1|2) -> nil
```

Sets Dolly Camera movement mode

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `mode` | `1\|2` | да | — | `1` static position, `2` nurbs curve |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1429](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1429)

**Регистрация в C++:** `SetDollyCameraMode` — [rts/Lua/LuaUnsyncedCtrl.cpp:160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L160)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDollyCameraPosition` {#fn-spring-setdollycameraposition}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDollyCameraPosition(x: number, y: number, z: number) -> nil
```

Sets Dolly Camera Position

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `x` | `number` | да | — |  |
| 2 | `y` | `number` | да | — |  |
| 3 | `z` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1376](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1376)

**Регистрация в C++:** `SetDollyCameraPosition` — [rts/Lua/LuaUnsyncedCtrl.cpp:161](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L161)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDollyCameraRelativeMode` {#fn-spring-setdollycamerarelativemode}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDollyCameraRelativeMode(relativeMode: integer) -> nil
```

Sets Dolly Camera movement curve to world relative or look target relative

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `relativeMode` | `integer` | да | — | `1` world, `2` look target |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:1444](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L1444)

**Регистрация в C++:** `SetDollyCameraRelativeMode` — [rts/Lua/LuaUnsyncedCtrl.cpp:166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L166)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDrawGround` {#fn-spring-setdrawground}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDrawGround(drawGround: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `drawGround` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4538](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4538)

**Регистрация в C++:** `SetDrawGround` — [rts/Lua/LuaUnsyncedCtrl.cpp:196](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L196)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDrawGroundDeferred` {#fn-spring-setdrawgrounddeferred}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDrawGroundDeferred(drawGroundDeferred: boolean, drawGroundForward: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `drawGroundDeferred` | `boolean` | да | — |  |
| 2 | `drawGroundForward` | `boolean?` | нет | `gd->DrawForward()` | allows disabling of the forward pass |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4549](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4549)

**Регистрация в C++:** `SetDrawGroundDeferred` — [rts/Lua/LuaUnsyncedCtrl.cpp:197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L197)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDrawModelsDeferred` {#fn-spring-setdrawmodelsdeferred}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDrawModelsDeferred(drawUnitsDeferred: boolean, drawFeaturesDeferred: boolean, drawUnitsForward: boolean?, drawFeaturesForward: boolean?) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `drawUnitsDeferred` | `boolean` | да | — |  |
| 2 | `drawFeaturesDeferred` | `boolean` | да | — |  |
| 3 | `drawUnitsForward` | `boolean?` | нет | `unitDrawer->DrawForward()` | allows disabling of the respective forward passes |
| 4 | `drawFeaturesForward` | `boolean?` | нет | `featureDrawer->DrawForward()` | allows disabling of the respective forward passes |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4566](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4566)

**Регистрация в C++:** `SetDrawModelsDeferred` — [rts/Lua/LuaUnsyncedCtrl.cpp:198](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L198)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDrawSelectionInfo` {#fn-spring-setdrawselectioninfo}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDrawSelectionInfo(enable: boolean) -> nil
```

Disables the "Selected Units x" box in the GUI.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `enable` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2952](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2952)

**Регистрация в C++:** `SetDrawSelectionInfo` — [rts/Lua/LuaUnsyncedCtrl.cpp:302](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L302)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDrawSky` {#fn-spring-setdrawsky}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDrawSky(drawSky: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `drawSky` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4516](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4516)

**Регистрация в C++:** `SetDrawSky` — [rts/Lua/LuaUnsyncedCtrl.cpp:194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L194)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetDrawWater` {#fn-spring-setdrawwater}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetDrawWater(drawWater: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `drawWater` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4527)

**Регистрация в C++:** `SetDrawWater` — [rts/Lua/LuaUnsyncedCtrl.cpp:195](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L195)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetEngineBuildSquareRendering` {#fn-spring-setenginebuildsquarerendering}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetEngineBuildSquareRendering(enabled: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `enabled` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:4590](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4590)

**Регистрация в C++:** `SetEngineBuildSquareRendering` — [rts/Lua/LuaUnsyncedCtrl.cpp:199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L199)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureAlwaysUpdateMatrix` {#fn-spring-setfeaturealwaysupdatematrix}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeatureAlwaysUpdateMatrix(featureID: FeatureID, alwaysUpdateMat: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `alwaysUpdateMat` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2429](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2429)

**Регистрация в C++:** `SetFeatureAlwaysUpdateMatrix` — [rts/Lua/LuaUnsyncedCtrl.cpp:226](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L226)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureEngineDrawMask` {#fn-spring-setfeatureenginedrawmask}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeatureEngineDrawMask(featureID: FeatureID, engineDrawMask: number) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `engineDrawMask` | `number` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2410](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2410)

**Регистрация в C++:** `SetFeatureEngineDrawMask` — [rts/Lua/LuaUnsyncedCtrl.cpp:225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L225)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureFade` {#fn-spring-setfeaturefade}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeatureFade(featureID: FeatureID, allow: boolean) -> nil
```

Control whether a feature will fade or not when zoomed out.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `allow` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2448](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2448)

**Регистрация в C++:** `SetFeatureFade` — [rts/Lua/LuaUnsyncedCtrl.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L227)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureNoDraw` {#fn-spring-setfeaturenodraw}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeatureNoDraw(featureID: FeatureID, noDraw: boolean) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `noDraw` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2389](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2389)

**Регистрация в C++:** `SetFeatureNoDraw` — [rts/Lua/LuaUnsyncedCtrl.cpp:224](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L224)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeaturePaletteIndex` {#fn-spring-setfeaturepaletteindex}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeaturePaletteIndex(featureID: FeatureID, customIndex: integer?) -> nil
```

Sets a custom color for a feature from the palette. Custom assignments are permanent
until explicitly reset by passing nil, and are NOT affected by team changes.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `customIndex` | `integer?` | нет | — | [0..MAX_CUSTOM_COLORS) index into custom palette, or nil to reset to team color |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:3057](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3057)

**Регистрация в C++:** `SetFeaturePaletteIndex` — [rts/Lua/LuaUnsyncedCtrl.cpp:186](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L186)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetFeatureSelectionVolumeData` {#fn-spring-setfeatureselectionvolumedata}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetFeatureSelectionVolumeData(featureID: FeatureID, scaleX: number, scaleY: number, scaleZ: number, offsetX: number, offsetY: number, offsetZ: number, vType: integer, tType: integer, Axis: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `scaleX` | `number` | да | — |  |
| 3 | `scaleY` | `number` | да | — |  |
| 4 | `scaleZ` | `number` | да | — |  |
| 5 | `offsetX` | `number` | да | — |  |
| 6 | `offsetY` | `number` | да | — |  |
| 7 | `offsetZ` | `number` | да | — |  |
| 8 | `vType` | `integer` | да | — |  |
| 9 | `tType` | `integer` | да | — |  |
| 10 | `Axis` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:2469](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2469)

**Регистрация в C++:** `SetFeatureSelectionVolumeData` — [rts/Lua/LuaUnsyncedCtrl.cpp:228](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L228)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalAlpha` {#fn-spring-setgrounddecalalpha}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalAlpha(decalID: DecalID, alpha: number?, alphaFalloff: number?) -> boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `alpha` | `number?` | нет | `decal->alpha` | (Default: currAlpha) Between 0 and 1 |
| 3 | `alphaFalloff` | `number?` | нет | `decal->alphaFalloff * GAME_SPEED` | (Default: currAlphaFalloff) Between 0 and 1, per second |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5155)

**Регистрация в C++:** `SetGroundDecalAlpha` — [rts/Lua/LuaUnsyncedCtrl.cpp:333](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L333)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalCreationFrame` {#fn-spring-setgrounddecalcreationframe}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalCreationFrame(decalID: DecalID, creationFrameMin: number?, creationFrameMax: number?) -> boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `creationFrameMin` | `number?` | нет | `decal->createFrameMin` | (Default: currCreationFrameMin) |
| 3 | `creationFrameMax` | `number?` | нет | `decal->createFrameMax` | (Default: currCreationFrameMax) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5272)

**Регистрация в C++:** `SetGroundDecalCreationFrame` — [rts/Lua/LuaUnsyncedCtrl.cpp:337](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L337)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalGlowParams` {#fn-spring-setgrounddecalglowparams}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalGlowParams(decalID: DecalID, glow: number?, glowFalloff: number?) -> boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `glow` | `number?` | нет | `decal->glow` | Between 0 and 1 (Default: currGlow) |
| 3 | `glowFalloff` | `number?` | нет | `decal->glowFalloff * GAME_SPEED` | Between 0 and 1, per second (Default: currGlowFallOff) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5298)

**Регистрация в C++:** `SetGroundDecalGlowParams` — [rts/Lua/LuaUnsyncedCtrl.cpp:338](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L338)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalMisc` {#fn-spring-setgrounddecalmisc}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalMisc(decalID: DecalID, dotElimExp: number?, refHeight: number?, minHeight: number?, maxHeight: number?, forceHeightMode: number?) -> boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `dotElimExp` | `number?` | нет | `decal->dotElimExp` | (Default: curValue) pow(max(dot(decalProjVector, SurfaceNormal), 0.0), dotElimExp), used to reduce decal artifacts on surfaces non-collinear with the projection vector |
| 3 | `refHeight` | `number?` | нет | `decal->refHeight` | (Default: curValue) |
| 4 | `minHeight` | `number?` | нет | `decal->minHeight` | (Default: curValue) |
| 5 | `maxHeight` | `number?` | нет | `decal->maxHeight` | (Default: curValue) |
| 6 | `forceHeightMode` | `number?` | нет | `decal->forceHeightMode` | (Default: curValue) in case forceHeightMode==1.0 ==> force relative height: midPoint.y = refHeight + clamp(midPoint.y - refHeight, minHeight); forceHeightMode==2.0 ==> force absolute height: midPoint.y = midPoint.y, clamp(midPoint.y, minHeight, maxHeight); other forceHeightMode values do not enforce the height of the center position |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5242](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5242)

**Регистрация в C++:** `SetGroundDecalMisc` — [rts/Lua/LuaUnsyncedCtrl.cpp:336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L336)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalNormal` {#fn-spring-setgrounddecalnormal}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalNormal(decalID: DecalID, normalX: number?, normalY: number?, normalZ: number?) -> boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `normalX` | `number?` | нет | `0.0f` | (Default: `0`) |
| 3 | `normalY` | `number?` | нет | `0.0f` | (Default: `0`) |
| 4 | `normalZ` | `number?` | нет | `0.0f` | (Default: `0`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5178](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5178)

**Регистрация в C++:** `SetGroundDecalNormal` — [rts/Lua/LuaUnsyncedCtrl.cpp:334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L334)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalPosAndDims` {#fn-spring-setgrounddecalposanddims}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalPosAndDims(decalID: DecalID, midPosX: number?, midPosZ: number?, sizeX: number?, sizeZ: number?, projCubeHeight: number?) -> boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `midPosX` | `number?` | нет | `midPointCurr.x` | (Default: currMidPosX) |
| 3 | `midPosZ` | `number?` | нет | `midPointCurr.y` | (Default: currMidPosZ) |
| 4 | `sizeX` | `number?` | нет | `(decal->posTL.Distance(decal->posTR) + decal->posBL.Distance(decal->posBR)) * 0.25f` | (Default: currSizeX) |
| 5 | `sizeZ` | `number?` | нет | `(decal->posTL.Distance(decal->posBL) + decal->posTR.Distance(decal->posBR)) * 0.25f` | (Default: currSizeZ) |
| 6 | `projCubeHeight` | `number?` | нет | `math::sqrt(sizex * sizex + sizez * sizez)` | (Default: calculateProjCubeHeight) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5007](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5007)

**Регистрация в C++:** `SetGroundDecalPosAndDims` — [rts/Lua/LuaUnsyncedCtrl.cpp:328](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L328)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalQuadPosAndHeight` {#fn-spring-setgrounddecalquadposandheight}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalQuadPosAndHeight(decalID: DecalID, posTL: xz?, posTR: xz?, posBR: xz?, posBL: xz?, projCubeHeight: number?) -> boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `posTL` | `xz?` | нет | `decal->posTL.x` | (Default: currPosTL) |
| 3 | `posTR` | `xz?` | нет | `decal->posTL.y` | (Default: currPosTR) |
| 4 | `posBR` | `xz?` | нет | `decal->posTR.x` | (Default: currPosBR) |
| 5 | `posBL` | `xz?` | нет | `decal->posTR.y` | (Default: currPosBL) |
| 6 | `projCubeHeight` | `number?` | нет | `decal->posBR.x` | (Default: calculateProjCubeHeight) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5057](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5057)

**Регистрация в C++:** `SetGroundDecalQuadPosAndHeight` — [rts/Lua/LuaUnsyncedCtrl.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L329)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalRotation` {#fn-spring-setgrounddecalrotation}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalRotation(decalID: DecalID, rot: number?) -> boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `rot` | `number?` | нет | `guRNG.NextFloat() * math::TWOPI` | (Default: random) in radians |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5093](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5093)

**Регистрация в C++:** `SetGroundDecalRotation` — [rts/Lua/LuaUnsyncedCtrl.cpp:330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L330)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Spring.SetGroundDecalTexture` {#fn-spring-setgrounddecaltexture}

**call-out** · **VERIFIED_SOURCE**

```lua
Spring.SetGroundDecalTexture(decalID: DecalID, textureName: string, isMainTex: boolean?) -> nil|boolean decalSet
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `decalID` | `DecalID` | да | — |  |
| 2 | `textureName` | `string` | да | — | The texture has to be on the atlas which seems to mean it's defined as an explosion, unit tracks, or building plate decal on some unit already (no arbitrary textures) |
| 3 | `isMainTex` | `boolean?` | нет | `false` | (Default: `true`) If false, it sets the normals/glow map |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `nil\|boolean` | `decalSet` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaUnsyncedCtrl.cpp:5115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5115)

**Регистрация в C++:** `SetGroundDecalTexture` — [rts/Lua/LuaUnsyncedCtrl.cpp:331](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L331)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
