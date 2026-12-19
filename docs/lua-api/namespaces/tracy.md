<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# tracy — LuaTracyPlot — LuaTracyPlotConfig

Страниц в группе: 1; функций на странице: 2.

---

### `tracy.LuaTracyPlot` {#fn-tracy-luatracyplot}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Update a Tracy plot with a value

#### Сигнатура

```lua
tracy.LuaTracyPlot(plotName: string, plotValue: number) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `plotName` | `string` | да | — | Which LuaPlot should be updated |
| `plotValue` | `number` | да | — | the number to show on the Tracy plot |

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
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
tracy.LuaTracyPlot(plotName, plotValue)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaTracyExtra.cpp:62](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp#L62)
    - **Регистрация в C++:** `LuaTracyPlot` — [rts/Lua/LuaTracyExtra.cpp:79](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp#L79)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---

### `tracy.LuaTracyPlotConfig` {#fn-tracy-luatracyplotconfig}

**call-out** · **VERIFIED_SOURCE**

**Назначение.**

Configure custom appearance for a Tracy plot for use in debugging or profiling

#### Сигнатура

```lua
tracy.LuaTracyPlotConfig(plotName: string, plotFormatType?: "Number"|"Percentage"|"Memory"|nil, stepwise: boolean?, fill: boolean?, color: integer?) -> nil
```

#### Аргументы

| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |
|---|---|:---:|---|---|
| `plotName` | `string` | да | — | name of the plot to customize |
| `plotFormatType` | `"Number"\|"Percentage"\|"Memory"\|nil` | нет | `""` | (Default: `"Number"`) |
| `stepwise` | `boolean?` | нет | `true` | (Default: `true`) stepwise chart |
| `fill` | `boolean?` | нет | `false` | (Default: `false`) whether to fill color |
| `color` | `integer?` | нет | `0xFFFFFF` | (Default: `0xFFFFFF`) uint32 number as BGR color |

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
-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).
-- Подставьте значения аргументов, полученные в вашей игре.
tracy.LuaTracyPlotConfig(plotName, plotFormatType, stepwise, fill, color)
```

*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*

??? info "Технические подробности и источники"
    - **Источник:** [rts/Lua/LuaTracyExtra.cpp:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp#L32)
    - **Регистрация в C++:** `LuaTracyPlotConfig` — [rts/Lua/LuaTracyExtra.cpp:80](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaTracyExtra.cpp#L80)
    - **Совместимость:** Verified at 2026.11.11 (bf703434be).
    - **Статус:** VERIFIED_SOURCE.

---
