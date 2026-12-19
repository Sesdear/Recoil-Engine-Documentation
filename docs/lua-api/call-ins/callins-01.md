<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Callins (базовые события Lua handle) — ActiveCommandChanged … GameFramePost

Записей на странице: 45.

---

### `Callins:ActiveCommandChanged` {#fn-callins-activecommandchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:ActiveCommandChanged(cmdId: integer?, cmdType: integer?) -> nil
```

Called when a command is issued.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cmdId` | `integer?` | нет | — |  |
| 2 | `cmdType` | `integer?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3781](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3781)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:AddConsoleLine` {#fn-callins-addconsoleline}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:AddConsoleLine(msg: string, priority: integer) -> nil
```

Called when text is entered into the console (e.g. `Spring.Echo`).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `msg` | `string` | да | — |  |
| 2 | `priority` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4000](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4000)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:AllowQuit` {#fn-callins-allowquit}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:AllowQuit() -> boolean allow
```

Called when the window is about to be closed (close button, Alt+F4, or a quit request from the OS).

Every unsynced handle is asked and one `false` is enough to keep the game running. `Spring.Quit` and `/quitforce` do not ask, so a game that vetoed can still quit later and the user can always force an exit. One click can trigger this twice, once per SDL event. Not asked while the game is still loading, so LuaIntro never receives it.

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `allow` | false keeps the game running |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3974](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3974)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:CameraPositionChanged` {#fn-callins-camerapositionchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:CameraPositionChanged(posX: number, posY: number, posZ: number) -> nil
```

Called whenever the camera position changes

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `posX` | `number` | да | — | Camera position x in world coordinates |
| 2 | `posY` | `number` | да | — | Camera position y in world coordinates |
| 3 | `posZ` | `number` | да | — | Camera position z in world coordinates |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3830](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3830)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:CameraRotationChanged` {#fn-callins-camerarotationchanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:CameraRotationChanged(rotX: number, rotY: number, rotZ: number) -> nil
```

Called whenever the camera rotation changes

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `rotX` | `number` | да | — | Camera rotation around the x axis in radians. |
| 2 | `rotY` | `number` | да | — | Camera rotation around the y axis in radians. |
| 3 | `rotZ` | `number` | да | — | Camera rotation around the z axis in radians. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3807](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3807)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:CommandNotify` {#fn-callins-commandnotify}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:CommandNotify(cmdID: integer, cmdParams: table, options: CommandOptions) -> boolean delete
```

Called when a command is issued.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `cmdID` | `integer` | да | — |  |
| 2 | `cmdParams` | `table` | да | — |  |
| 3 | `options` | `CommandOptions` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `delete` | Returning true deletes the command and does not send it through the network. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3938](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3938)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DefaultCommand` {#fn-callins-defaultcommand}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DefaultCommand(type: "unit"|"feature", id: ObjectID, cmd: integer) -> integer cmdID
```

Used to set the default command when a unit is selected.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `type` | `"unit"\|"feature"` | да | — | The type of the object pointed at. |
| 2 | `id` | `ObjectID` | да | — | The `unitID` or `featureID`. |
| 3 | `cmd` | `integer` | да | — | The current command ID. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `integer` | `cmdID` | The command ID to use as the default, or nil to keep the current ID. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2824](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2824)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DownloadFailed` {#fn-callins-downloadfailed}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DownloadFailed(id: integer, errorID: integer) -> nil
```

Called when a Pr-downloader download fails to complete.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `id` | `integer` | да | — |  |
| 2 | `errorID` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4387](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4387)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DownloadFinished` {#fn-callins-downloadfinished}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DownloadFinished(id: integer) -> nil
```

Called when a Pr-downloader download finishes successfully.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `id` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4364](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4364)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DownloadProgress` {#fn-callins-downloadprogress}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DownloadProgress(id: integer, downloaded: integer, total: integer) -> nil
```

Called incrementally during a Pr-downloader download.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `id` | `integer` | да | — |  |
| 2 | `downloaded` | `integer` | да | — |  |
| 3 | `total` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4412](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4412)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DownloadQueued` {#fn-callins-downloadqueued}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DownloadQueued(id: integer, name: string, type: string) -> nil
```

Called when a Pr-downloader download is queued

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `id` | `integer` | да | — |  |
| 2 | `name` | `string` | да | — |  |
| 3 | `type` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4313](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4313)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DownloadStarted` {#fn-callins-downloadstarted}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DownloadStarted(id: integer) -> nil
```

Called when a Pr-downloader download is started via VFS.DownloadArchive.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `id` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:4341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4341)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawBuildSquare` {#fn-callins-drawbuildsquare}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawBuildSquare(unitDefID: UnitDefID, x: integer, z: integer, facing: number, statuses: table) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `unitDefID` | `UnitDefID` | да | — |  |
| 2 | `x` | `integer` | да | — | build position x |
| 3 | `z` | `integer` | да | — | build position z |
| 4 | `facing` | `number` | да | — | build facing |
| 5 | `statuses` | `table` | да | — | flat 1D row-major array of BuildSquareStatus values: BLOCKED=0, OCCUPIED=1, RECLAIMABLE=2, OPEN=3 |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3026](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3026)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawFeaturesPostDeferred` {#fn-callins-drawfeaturespostdeferred}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawFeaturesPostDeferred() -> nil
```

Runs at the end of the feature deferred pass to inform Lua code it should make use of the $model_gbuffer_* textures before another pass overwrites them (and to allow proper blending with e.g. cloaked objects which are drawn between these events and DrawWorld via gl.CopyToTexture). N.B. The *PostDeferred events are only sent (and only have a real purpose) if forward drawing is disabled.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3010](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3010)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawGenesis` {#fn-callins-drawgenesis}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawGenesis() -> nil
```

Use this callin to update textures, shaders, etc.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2918](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2918)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawGroundDeferred` {#fn-callins-drawgrounddeferred}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawGroundDeferred() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2989](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2989)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawGroundPostDeferred` {#fn-callins-drawgroundpostdeferred}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawGroundPostDeferred() -> nil
```

This runs at the end of its respective deferred pass.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2994](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2994)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawGroundPostForward` {#fn-callins-drawgroundpostforward}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawGroundPostForward() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2978](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2978)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawGroundPreDeferred` {#fn-callins-drawgroundpredeferred}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawGroundPreDeferred() -> nil
```

Runs at the start of the deferred pass when a custom map shader has been assigned via `Spring.SetMapShader` (convenient for setting uniforms).

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2983](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2983)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawGroundPreForward` {#fn-callins-drawgroundpreforward}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawGroundPreForward() -> nil
```

Runs at the start of the forward pass when a custom map shader has been assigned via `Spring.SetMapShader` (convenient for setting uniforms).

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2972](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2972)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawInMiniMap` {#fn-callins-drawinminimap}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawInMiniMap(sx: integer, sy: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `sx` | `integer` | да | — | relative to the minimap's position and scale. |
| 2 | `sy` | `integer` | да | — | relative to the minimap's position and scale. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3197)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawInMiniMapBackground` {#fn-callins-drawinminimapbackground}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawInMiniMapBackground(sx: integer, sy: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `sx` | `integer` | да | — | relative to the minimap's position and scale. |
| 2 | `sy` | `integer` | да | — | relative to the minimap's position and scale. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3225)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawPreDecals` {#fn-callins-drawpredecals}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawPreDecals() -> nil
```

Called before decals are drawn

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2939](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2939)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawSceneDisplay` {#fn-callins-drawscenedisplay}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawSceneDisplay(winSizeX: integer, winSizeY: integer) -> boolean drawn
```

Lets the game draw the display pass of the HDR scene target (`SceneTarget=hdr`) instead of the engine.

Called once per frame at `DisplayBoundary`, with the window framebuffer bound and `$scene_color` and
`$scene_tonemap_mask` readable as single-sample textures. Return true after writing every window pixel;
the engine then skips its own display pass. The engine copies depth and stencil into the window afterwards.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `winSizeX` | `integer` | да | — |  |
| 2 | `winSizeY` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `drawn` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3162)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawScreen` {#fn-callins-drawscreen}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawScreen(viewSizeX: integer, viewSizeY: integer) -> nil
```

Also available to LuaMenu.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `viewSizeX` | `integer` | да | — |  |
| 2 | `viewSizeY` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3109](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3109)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawScreenEffects` {#fn-callins-drawscreeneffects}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawScreenEffects(viewSizeX: integer, viewSizeY: integer) -> nil
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `viewSizeX` | `integer` | да | — |  |
| 2 | `viewSizeY` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3126)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawScreenPost` {#fn-callins-drawscreenpost}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawScreenPost(viewSizeX: integer, viewSizeY: integer) -> nil
```

Similar to DrawScreenEffects, this can be used to alter the contents of a frame after it has been completely rendered (i.e. World, MiniMap, Menu, UI).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `viewSizeX` | `integer` | да | — |  |
| 2 | `viewSizeY` | `integer` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3142](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3142)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawShadowFeaturesLua` {#fn-callins-drawshadowfeatureslua}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawShadowFeaturesLua() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3021](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3021)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawShadowPassTransparent` {#fn-callins-drawshadowpasstransparent}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawShadowPassTransparent() -> nil
```

Invoked after semi-transparent shadows pass is about to conclude

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2950](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2950)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawShadowUnitsLua` {#fn-callins-drawshadowunitslua}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawShadowUnitsLua() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3016](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3016)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawUnitsPostDeferred` {#fn-callins-drawunitspostdeferred}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawUnitsPostDeferred() -> nil
```

Runs at the end of the unit deferred pass.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3002](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3002)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawWaterPost` {#fn-callins-drawwaterpost}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawWaterPost() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2945](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2945)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawWorld` {#fn-callins-drawworld}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawWorld() -> nil
```

Spring draws command queues, 'map stuff', and map marks.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2927](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2927)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawWorldPreParticles` {#fn-callins-drawworldpreparticles}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawWorldPreParticles(drawAboveWater: boolean, drawBelowWater: boolean, drawReflection: boolean, drawRefraction: boolean) -> nil
```

DrawWorldPreParticles is called multiples times per draw frame.
Each call has a different permutation of values for drawAboveWater, drawBelowWater, drawReflection, and drawRefraction.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `drawAboveWater` | `boolean` | да | — |  |
| 2 | `drawBelowWater` | `boolean` | да | — |  |
| 3 | `drawReflection` | `boolean` | да | — |  |
| 4 | `drawRefraction` | `boolean` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:3061](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3061)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawWorldPreUnit` {#fn-callins-drawworldpreunit}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawWorldPreUnit() -> nil
```

Spring draws units, features, some water types, cloaked units, and the sun.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2933](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2933)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawWorldReflection` {#fn-callins-drawworldreflection}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawWorldReflection() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2962](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2962)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawWorldRefraction` {#fn-callins-drawworldrefraction}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawWorldRefraction() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2967](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2967)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:DrawWorldShadow` {#fn-callins-drawworldshadow}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:DrawWorldShadow() -> nil
```

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2957](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2957)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:Explosion` {#fn-callins-explosion}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:Explosion(weaponDefID: WeaponDefID, px: number, py: number, pz: number, attackerID: UnitID, projectileID: ProjectileID) -> boolean noGfx
```

Called when an explosion occurs.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `weaponDefID` | `WeaponDefID` | да | — |  |
| 2 | `px` | `number` | да | — |  |
| 3 | `py` | `number` | да | — |  |
| 4 | `pz` | `number` | да | — |  |
| 5 | `attackerID` | `UnitID` | да | — |  |
| 6 | `projectileID` | `ProjectileID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `noGfx` | if then no graphical effects are drawn by the engine for this explosion. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2330)

**См. также:** `Script.SetWatchExplosion`, `Script.SetWatchWeapon`

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:FeatureCreated` {#fn-callins-featurecreated}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:FeatureCreated(featureID: FeatureID, allyTeamID: AllyTeamID) -> nil
```

Called when a feature is created.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `allyTeamID` | `AllyTeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2103)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:FeatureDamaged` {#fn-callins-featuredamaged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:FeatureDamaged(featureID: FeatureID, featureDefID: FeatureDefID, featureTeam: TeamID, damage: number, weaponDefID: WeaponDefID, projectileID: ProjectileID, attackerID: UnitID, attackerDefID: UnitDefID, attackerTeam: TeamID) -> nil
```

Called when a feature is damaged.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `featureDefID` | `FeatureDefID` | да | — |  |
| 3 | `featureTeam` | `TeamID` | да | — |  |
| 4 | `damage` | `number` | да | — |  |
| 5 | `weaponDefID` | `WeaponDefID` | да | — |  |
| 6 | `projectileID` | `ProjectileID` | да | — |  |
| 7 | `attackerID` | `UnitID` | да | — |  |
| 8 | `attackerDefID` | `UnitDefID` | да | — |  |
| 9 | `attackerTeam` | `TeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2157)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:FeatureDestroyed` {#fn-callins-featuredestroyed}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:FeatureDestroyed(featureID: FeatureID, allyTeamID: AllyTeamID) -> nil
```

Called when a feature is destroyed.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `featureID` | `FeatureID` | да | — |  |
| 2 | `allyTeamID` | `AllyTeamID` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2130)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:FontsChanged` {#fn-callins-fontschanged}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:FontsChanged() -> nil
```

Called whenever fonts are updated. Signals the game display lists
  and other caches should be discarded.

Gets called before other Update and Draw callins.

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:2724](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2724)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GameFrame` {#fn-callins-gameframe}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GameFrame(frame: integer) -> nil
```

Called for every game simulation frame (30 per second).

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `frame` | `integer` | да | — | Starts at frame 1 |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:869](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `Callins:GameFramePost` {#fn-callins-gameframepost}

**call-in** · **VERIFIED_SOURCE**

```lua
Callins:GameFramePost(frame: integer) -> nil
```

Called at the end of every game simulation frame

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `frame` | `integer` | да | — | Starts at frame 1 |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaHandle.cpp:903](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L903)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
