<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# tracy — LuaTracyPlot — LuaTracyPlotConfig

Страниц в группе: 1; функций на странице: 2.

---

### `tracy.LuaTracyPlot` {#fn-tracy-luatracyplot}

**call-out** · **VERIFIED_SOURCE**

```lua
tracy.LuaTracyPlot(plotName: string, plotValue: number) -> nil
```

Update a Tracy plot with a value

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `plotName` | `string` | да | — | Which LuaPlot should be updated |
| 2 | `plotValue` | `number` | да | — | the number to show on the Tracy plot |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaTracyExtra.cpp:62](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp#L62)

**Регистрация в C++:** `LuaTracyPlot` — [rts/Lua/LuaTracyExtra.cpp:79](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp#L79)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `tracy.LuaTracyPlotConfig` {#fn-tracy-luatracyplotconfig}

**call-out** · **VERIFIED_SOURCE**

```lua
tracy.LuaTracyPlotConfig(plotName: string, plotFormatType?: "Number"|"Percentage"|"Memory"|nil, stepwise: boolean?, fill: boolean?, color: integer?) -> nil
```

Configure custom appearance for a Tracy plot for use in debugging or profiling

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `plotName` | `string` | да | — | name of the plot to customize |
| 2 | `plotFormatType` | `"Number"\|"Percentage"\|"Memory"\|nil` | нет | `""` | (Default: `"Number"`) |
| 3 | `stepwise` | `boolean?` | нет | `true` | (Default: `true`) stepwise chart |
| 4 | `fill` | `boolean?` | нет | `false` | (Default: `false`) whether to fill color |
| 5 | `color` | `integer?` | нет | `0xFFFFFF` | (Default: `0xFFFFFF`) uint32 number as BGR color |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaTracyExtra.cpp:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp#L32)

**Регистрация в C++:** `LuaTracyPlotConfig` — [rts/Lua/LuaTracyExtra.cpp:80](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp#L80)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
