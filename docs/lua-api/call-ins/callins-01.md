<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Callins (базовые события Lua handle) — ActiveCommandChanged … GameFramePost

Записей на странице: 45.

---

### `Callins:ActiveCommandChanged` {#fn-callins-activecommandchanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a command is issued.

#### Сигнатура

```lua
Callins:ActiveCommandChanged(cmdId: integer?, cmdType: integer?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `cmdId` | `integer?` | нет | — |  |
| `cmdType` | `integer?` | нет | — |  |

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
function handler:ActiveCommandChanged(cmdId, cmdType)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3781](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3781)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:AddConsoleLine` {#fn-callins-addconsoleline}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when text is entered into the console (e.g. `Spring.Echo`).

#### Сигнатура

```lua
Callins:AddConsoleLine(msg: string, priority: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `msg` | `string` | да | — |  |
| `priority` | `integer` | да | — |  |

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
function handler:AddConsoleLine(msg, priority)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4000](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4000)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:AllowQuit` {#fn-callins-allowquit}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when the window is about to be closed (close button, Alt+F4, or a quit request from the OS).

Every unsynced handle is asked and one `false` is enough to keep the game running. `Spring.Quit` and `/quitforce` do not ask, so a game that vetoed can still quit later and the user can always force an exit. One click can trigger this twice, once per SDL event. Not asked while the game is still loading, so LuaIntro never receives it.

#### Сигнатура

```lua
Callins:AllowQuit() -> boolean allow
```

#### Аргументы

Функция не принимает аргументов (кроме неявного `self` для методов).

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | false keeps the game running |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:AllowQuit()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3974](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3974)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:CameraPositionChanged` {#fn-callins-camerapositionchanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever the camera position changes

#### Сигнатура

```lua
Callins:CameraPositionChanged(posX: number, posY: number, posZ: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `posX` | `number` | да | — | Camera position x in world coordinates |
| `posY` | `number` | да | — | Camera position y in world coordinates |
| `posZ` | `number` | да | — | Camera position z in world coordinates |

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
function handler:CameraPositionChanged(posX, posY, posZ)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3830](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3830)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:CameraRotationChanged` {#fn-callins-camerarotationchanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever the camera rotation changes

#### Сигнатура

```lua
Callins:CameraRotationChanged(rotX: number, rotY: number, rotZ: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `rotX` | `number` | да | — | Camera rotation around the x axis in radians. |
| `rotY` | `number` | да | — | Camera rotation around the y axis in radians. |
| `rotZ` | `number` | да | — | Camera rotation around the z axis in radians. |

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
function handler:CameraRotationChanged(rotX, rotY, rotZ)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3807](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3807)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:CommandNotify` {#fn-callins-commandnotify}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a command is issued.

#### Сигнатура

```lua
Callins:CommandNotify(cmdID: integer, cmdParams: table, options: CommandOptions) -> boolean delete
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `cmdID` | `integer` | да | — |  |
| `cmdParams` | `table` | да | — |  |
| `options` | `CommandOptions` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `delete` | Returning true deletes the command and does not send it through the network. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:CommandNotify(cmdID, cmdParams, options)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3938](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3938)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DefaultCommand` {#fn-callins-defaultcommand}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Used to set the default command when a unit is selected.

#### Сигнатура

```lua
Callins:DefaultCommand(type: "unit"|"feature", id: ObjectID, cmd: integer) -> integer cmdID
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `type` | `"unit"\|"feature"` | да | — | The type of the object pointed at. |
| `id` | `ObjectID` | да | — | The `unitID` or `featureID`. |
| `cmd` | `integer` | да | — | The current command ID. |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `cmdID` | The command ID to use as the default, or nil to keep the current ID. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:DefaultCommand(type, id, cmd)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2824](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2824)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DownloadFailed` {#fn-callins-downloadfailed}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a Pr-downloader download fails to complete.

#### Сигнатура

```lua
Callins:DownloadFailed(id: integer, errorID: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `id` | `integer` | да | — |  |
| `errorID` | `integer` | да | — |  |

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
function handler:DownloadFailed(id, errorID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4387](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4387)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DownloadFinished` {#fn-callins-downloadfinished}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a Pr-downloader download finishes successfully.

#### Сигнатура

```lua
Callins:DownloadFinished(id: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `id` | `integer` | да | — |  |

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
function handler:DownloadFinished(id)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4364)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DownloadProgress` {#fn-callins-downloadprogress}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called incrementally during a Pr-downloader download.

#### Сигнатура

```lua
Callins:DownloadProgress(id: integer, downloaded: integer, total: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `id` | `integer` | да | — |  |
| `downloaded` | `integer` | да | — |  |
| `total` | `integer` | да | — |  |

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
function handler:DownloadProgress(id, downloaded, total)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4412](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4412)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DownloadQueued` {#fn-callins-downloadqueued}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a Pr-downloader download is queued

#### Сигнатура

```lua
Callins:DownloadQueued(id: integer, name: string, type: string) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `id` | `integer` | да | — |  |
| `name` | `string` | да | — |  |
| `type` | `string` | да | — |  |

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
function handler:DownloadQueued(id, name, type)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4313](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4313)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DownloadStarted` {#fn-callins-downloadstarted}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a Pr-downloader download is started via VFS.DownloadArchive.

#### Сигнатура

```lua
Callins:DownloadStarted(id: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `id` | `integer` | да | — |  |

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
function handler:DownloadStarted(id)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:4341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4341)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawBuildSquare` {#fn-callins-drawbuildsquare}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawBuildSquare(unitDefID: UnitDefID, x: integer, z: integer, facing: number, statuses: table) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `unitDefID` | `UnitDefID` | да | — |  |
| `x` | `integer` | да | — | build position x |
| `z` | `integer` | да | — | build position z |
| `facing` | `number` | да | — | build facing |
| `statuses` | `table` | да | — | flat 1D row-major array of BuildSquareStatus values: BLOCKED=0, OCCUPIED=1, RECLAIMABLE=2, OPEN=3 |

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
function handler:DrawBuildSquare(unitDefID, x, z, facing, statuses)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3026](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3026)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawFeaturesPostDeferred` {#fn-callins-drawfeaturespostdeferred}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Runs at the end of the feature deferred pass to inform Lua code it should make use of the $model_gbuffer_* textures before another pass overwrites them (and to allow proper blending with e.g. cloaked objects which are drawn between these events and DrawWorld via gl.CopyToTexture). N.B. The *PostDeferred events are only sent (and only have a real purpose) if forward drawing is disabled.

#### Сигнатура

```lua
Callins:DrawFeaturesPostDeferred() -> nil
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
function handler:DrawFeaturesPostDeferred()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3010)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawGenesis` {#fn-callins-drawgenesis}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Use this callin to update textures, shaders, etc.

#### Сигнатура

```lua
Callins:DrawGenesis() -> nil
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
function handler:DrawGenesis()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2918)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawGroundDeferred` {#fn-callins-drawgrounddeferred}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawGroundDeferred() -> nil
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
function handler:DrawGroundDeferred()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2989](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2989)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawGroundPostDeferred` {#fn-callins-drawgroundpostdeferred}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

This runs at the end of its respective deferred pass.

#### Сигнатура

```lua
Callins:DrawGroundPostDeferred() -> nil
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
function handler:DrawGroundPostDeferred()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2994](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2994)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawGroundPostForward` {#fn-callins-drawgroundpostforward}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawGroundPostForward() -> nil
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
function handler:DrawGroundPostForward()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2978](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2978)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawGroundPreDeferred` {#fn-callins-drawgroundpredeferred}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Runs at the start of the deferred pass when a custom map shader has been assigned via `Spring.SetMapShader` (convenient for setting uniforms).

#### Сигнатура

```lua
Callins:DrawGroundPreDeferred() -> nil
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
function handler:DrawGroundPreDeferred()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2983](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2983)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawGroundPreForward` {#fn-callins-drawgroundpreforward}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Runs at the start of the forward pass when a custom map shader has been assigned via `Spring.SetMapShader` (convenient for setting uniforms).

#### Сигнатура

```lua
Callins:DrawGroundPreForward() -> nil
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
function handler:DrawGroundPreForward()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2972](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2972)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawInMiniMap` {#fn-callins-drawinminimap}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawInMiniMap(sx: integer, sy: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `sx` | `integer` | да | — | relative to the minimap's position and scale. |
| `sy` | `integer` | да | — | relative to the minimap's position and scale. |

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
function handler:DrawInMiniMap(sx, sy)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3197)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawInMiniMapBackground` {#fn-callins-drawinminimapbackground}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawInMiniMapBackground(sx: integer, sy: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `sx` | `integer` | да | — | relative to the minimap's position and scale. |
| `sy` | `integer` | да | — | relative to the minimap's position and scale. |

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
function handler:DrawInMiniMapBackground(sx, sy)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3225)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawPreDecals` {#fn-callins-drawpredecals}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called before decals are drawn

#### Сигнатура

```lua
Callins:DrawPreDecals() -> nil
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
function handler:DrawPreDecals()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2939](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2939)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawSceneDisplay` {#fn-callins-drawscenedisplay}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Lets the game draw the display pass of the HDR scene target (`SceneTarget=hdr`) instead of the engine.

Called once per frame at `DisplayBoundary`, with the window framebuffer bound and `$scene_color` and
`$scene_tonemap_mask` readable as single-sample textures. Return true after writing every window pixel;
the engine then skips its own display pass. The engine copies depth and stencil into the window afterwards.

#### Сигнатура

```lua
Callins:DrawSceneDisplay(winSizeX: integer, winSizeY: integer) -> boolean drawn
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `winSizeX` | `integer` | да | — |  |
| `winSizeY` | `integer` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `drawn` |  |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:DrawSceneDisplay(winSizeX, winSizeY)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3162)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawScreen` {#fn-callins-drawscreen}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Also available to LuaMenu.

#### Сигнатура

```lua
Callins:DrawScreen(viewSizeX: integer, viewSizeY: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `viewSizeX` | `integer` | да | — |  |
| `viewSizeY` | `integer` | да | — |  |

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
function handler:DrawScreen(viewSizeX, viewSizeY)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3109](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3109)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawScreenEffects` {#fn-callins-drawscreeneffects}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawScreenEffects(viewSizeX: integer, viewSizeY: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `viewSizeX` | `integer` | да | — |  |
| `viewSizeY` | `integer` | да | — |  |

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
function handler:DrawScreenEffects(viewSizeX, viewSizeY)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3126)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawScreenPost` {#fn-callins-drawscreenpost}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Similar to DrawScreenEffects, this can be used to alter the contents of a frame after it has been completely rendered (i.e. World, MiniMap, Menu, UI).

#### Сигнатура

```lua
Callins:DrawScreenPost(viewSizeX: integer, viewSizeY: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `viewSizeX` | `integer` | да | — |  |
| `viewSizeY` | `integer` | да | — |  |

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
function handler:DrawScreenPost(viewSizeX, viewSizeY)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3142)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawShadowFeaturesLua` {#fn-callins-drawshadowfeatureslua}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawShadowFeaturesLua() -> nil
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
function handler:DrawShadowFeaturesLua()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3021](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3021)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawShadowPassTransparent` {#fn-callins-drawshadowpasstransparent}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Invoked after semi-transparent shadows pass is about to conclude

#### Сигнатура

```lua
Callins:DrawShadowPassTransparent() -> nil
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
function handler:DrawShadowPassTransparent()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2950](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2950)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawShadowUnitsLua` {#fn-callins-drawshadowunitslua}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawShadowUnitsLua() -> nil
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
function handler:DrawShadowUnitsLua()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3016](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3016)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawUnitsPostDeferred` {#fn-callins-drawunitspostdeferred}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Runs at the end of the unit deferred pass.

#### Сигнатура

```lua
Callins:DrawUnitsPostDeferred() -> nil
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
function handler:DrawUnitsPostDeferred()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3002](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3002)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawWaterPost` {#fn-callins-drawwaterpost}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawWaterPost() -> nil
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
function handler:DrawWaterPost()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2945](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2945)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawWorld` {#fn-callins-drawworld}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Spring draws command queues, 'map stuff', and map marks.

#### Сигнатура

```lua
Callins:DrawWorld() -> nil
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
function handler:DrawWorld()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2927](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2927)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawWorldPreParticles` {#fn-callins-drawworldpreparticles}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

DrawWorldPreParticles is called multiples times per draw frame.
Each call has a different permutation of values for drawAboveWater, drawBelowWater, drawReflection, and drawRefraction.

#### Сигнатура

```lua
Callins:DrawWorldPreParticles(drawAboveWater: boolean, drawBelowWater: boolean, drawReflection: boolean, drawRefraction: boolean) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `drawAboveWater` | `boolean` | да | — |  |
| `drawBelowWater` | `boolean` | да | — |  |
| `drawReflection` | `boolean` | да | — |  |
| `drawRefraction` | `boolean` | да | — |  |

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
function handler:DrawWorldPreParticles(drawAboveWater, drawBelowWater, drawReflection, drawRefraction)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:3061](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3061)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawWorldPreUnit` {#fn-callins-drawworldpreunit}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Spring draws units, features, some water types, cloaked units, and the sun.

#### Сигнатура

```lua
Callins:DrawWorldPreUnit() -> nil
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
function handler:DrawWorldPreUnit()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2933](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2933)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawWorldReflection` {#fn-callins-drawworldreflection}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawWorldReflection() -> nil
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
function handler:DrawWorldReflection()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2962](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2962)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawWorldRefraction` {#fn-callins-drawworldrefraction}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawWorldRefraction() -> nil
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
function handler:DrawWorldRefraction()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2967](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2967)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:DrawWorldShadow` {#fn-callins-drawworldshadow}

**call-in** · **VERIFIED_SOURCE**

#### Сигнатура

```lua
Callins:DrawWorldShadow() -> nil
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
function handler:DrawWorldShadow()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2957](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2957)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:Explosion` {#fn-callins-explosion}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when an explosion occurs.

#### Сигнатура

```lua
Callins:Explosion(weaponDefID: WeaponDefID, px: number, py: number, pz: number, attackerID: UnitID, projectileID: ProjectileID) -> boolean noGfx
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `weaponDefID` | `WeaponDefID` | да | — |  |
| `px` | `number` | да | — |  |
| `py` | `number` | да | — |  |
| `pz` | `number` | да | — |  |
| `attackerID` | `UnitID` | да | — |  |
| `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*

#### Возвращаемые значения

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `noGfx` | if then no graphical effects are drawn by the engine for this explosion. |

#### Контекст выполнения

- **Доступно в контекстах:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI.
- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.

#### Ограничения и примечания

- В doc-комментарии дополнительные ограничения не указаны.

#### Практический пример

```lua
-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`
function handler:Explosion(weaponDefID, px, py, pz, attackerID, projectileID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

#### Связанные функции

`Script.SetWatchExplosion`, `Script.SetWatchWeapon`

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2330)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:FeatureCreated` {#fn-callins-featurecreated}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a feature is created.

#### Сигнатура

```lua
Callins:FeatureCreated(featureID: FeatureID, allyTeamID: AllyTeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |
| `allyTeamID` | `AllyTeamID` | да | — |  |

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
function handler:FeatureCreated(featureID, allyTeamID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2103)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:FeatureDamaged` {#fn-callins-featuredamaged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a feature is damaged.

#### Сигнатура

```lua
Callins:FeatureDamaged(featureID: FeatureID, featureDefID: FeatureDefID, featureTeam: TeamID, damage: number, weaponDefID: WeaponDefID, projectileID: ProjectileID, attackerID: UnitID, attackerDefID: UnitDefID, attackerTeam: TeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |
| `featureDefID` | `FeatureDefID` | да | — |  |
| `featureTeam` | `TeamID` | да | — |  |
| `damage` | `number` | да | — |  |
| `weaponDefID` | `WeaponDefID` | да | — |  |
| `projectileID` | `ProjectileID` | да | — |  |
| `attackerID` | `UnitID` | да | — |  |
| `attackerDefID` | `UnitDefID` | да | — |  |
| `attackerTeam` | `TeamID` | да | — |  |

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
function handler:FeatureDamaged(featureID, featureDefID, featureTeam, damage, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2157)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:FeatureDestroyed` {#fn-callins-featuredestroyed}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called when a feature is destroyed.

#### Сигнатура

```lua
Callins:FeatureDestroyed(featureID: FeatureID, allyTeamID: AllyTeamID) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `featureID` | `FeatureID` | да | — |  |
| `allyTeamID` | `AllyTeamID` | да | — |  |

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
function handler:FeatureDestroyed(featureID, allyTeamID)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2130)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:FontsChanged` {#fn-callins-fontschanged}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called whenever fonts are updated. Signals the game display lists
  and other caches should be discarded.

Gets called before other Update and Draw callins.

#### Сигнатура

```lua
Callins:FontsChanged() -> nil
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
function handler:FontsChanged()
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:2724](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2724)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GameFrame` {#fn-callins-gameframe}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called for every game simulation frame (30 per second).

#### Сигнатура

```lua
Callins:GameFrame(frame: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `frame` | `integer` | да | — | Starts at frame 1 |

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
function handler:GameFrame(frame)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:869](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `Callins:GameFramePost` {#fn-callins-gameframepost}

**call-in** · **VERIFIED_SOURCE**

**Назначение.**

Called at the end of every game simulation frame

#### Сигнатура

```lua
Callins:GameFramePost(frame: integer) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `frame` | `integer` | да | — | Starts at frame 1 |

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
function handler:GameFramePost(frame)
    -- ...
end
```

См. практические руководства: [Gadgets → жизненный цикл](../../gadgets/lifecycle.md), [Widgets → жизненный цикл](../../widgets/lifecycle.md), [События и call-in'ы](../../lua/contexts-overview.md).

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaHandle.cpp:903](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L903)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
