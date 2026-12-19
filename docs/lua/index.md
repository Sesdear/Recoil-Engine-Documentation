# Lua в Recoil Engine: учебный курс и справочник

Курс описывает язык Lua и все Lua-контексты Recoil Engine версии **2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Материал ориентирован на разработчиков игр, виджетов, гаджетов, unit-скриптов и меню.

## Статусы и источники

Каждое существенное утверждение помечено статусом и, где применимо, ссылкой на исходник в закреплённом commit:

| Статус | Значение |
|---|---|
| `VERIFIED_SOURCE` | Подтверждено по C++/Lua-исходнику из pinned commit. |
| `VERIFIED_RUNTIME` | Подтверждено запуском `spring-headless` 2026.11.11 в изолированной тестовой сцене. |
| `DOCUMENTED` | Встречается в doc-комментариях/документации исходников, но не проверялось отдельным запуском. |
| `PARTIAL` | Подтверждено частично или с оговорками; ограничения указаны рядом. |
| `UNSUPPORTED` | Возможности нет или она явно отключена/удалена в движке. |

Ссылки на исходники ведут только на pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` в формате GitHub `blob/<path>#L<line>`.

### Что именно проверялось runtime-запуском

В изолированной сцене (`spring-headless`, встроенная blank-map; тестовая игра
`tests/runtime/probe-game` с `LuaRules/main.lua`, `LuaRules/draw.lua` и
`LuaUI/main.lua`; `LuaIntro`/`LuaMenu` в probe не входили) фактически проверены
и сохранены в `reports/runtime/probe-lua-facts.log` (`VERIFIED_RUNTIME`):

- `LuaRules` synced/unsynced: глобальные `CallAsTeam`, `SendToUnsynced`,
  `require`, `package`, `debug`, `dofile`, `loadfile`, `loadstring`, `io`, `os`,
  `SYNCED`, `Spring.GetUnitCOBValue`/`Spring.SetUnitCOBValue` и
  `Spring.GetSideData`;
- `LuaUI`: отсутствие `CallAsTeam` и `require`, наличие `dofile`/`loadfile`,
  `debug.traceback` и `debug.emulateKeyPress`;
- `Spring.SendToUnsynced == nil`, `Spring.CallAsTeam == nil`,
  `Spring.UnitScript.GetUnitCOBValue == nil`/`SetUnitCOBValue == nil`, тогда как
  `Spring.GetUnitCOBValue`/`SetUnitCOBValue` — функции;
- `debug.traceback == nil` в synced LuaRules; `io`/`os`/`SYNCED` отсутствуют в
  synced и доступны в unsynced LuaRules.

Не всё, что помечено `VERIFIED_SOURCE`, проверялось в рантайме; отсутствие
пометки `VERIFIED_RUNTIME` означает, что поведение выведено из исходников и
может требовать проверки в вашей сборке. Факты о `LuaIntro`, `LuaMenu`,
`Script.GetSynced`, `Script.Kill`, `table.new`, `math.hypot`, отклонении
bytecode и `RmlUi` в этой версии подтверждены исходниками (`VERIFIED_SOURCE`),
но не входили в сохранённый runtime probe.

## Карта курса

| Документ | О чём |
|---|---|
| [syntax-basics.md](syntax-basics.md) | Синтаксис, переменные, операторы, управляющие конструкции, области видимости, отличия диалекта. |
| [types-tables.md](types-tables.md) | Типы, числа/строки, таблицы, массивы и словари, `table.new`, идиомы. |
| [functions-closures-metatables.md](functions-closures-metatables.md) | Функции, замыкания, varargs, метатаблицы, ООП-паттерны. |
| [coroutines.md](coroutines.md) | Корутины в Lua и их использование в unit-скриптах Recoil. |
| [modules-errors.md](modules-errors.md) | `VFS.Include`, отсутствие `require`, ошибки, traceback, логирование, `loadstring`, `Script.DelayByFrames`. |
| [memory-gc.md](memory-gc.md) | Память, `LuaMemPool`, `SLuaAllocState`, GC, `LuaGarbageCollectCtrl`, лимиты и утечки. |
| [implementation.md](implementation.md) | Реализация Lua 5.1 в Recoil, отличия от стандарта, библиотеки, `luaContextData`, `RmlUi`/Sol2. |
| [contexts-overview.md](contexts-overview.md) | Обзор всех контекстов, точек входа и порядка инициализации. |
| [synced-vs-unsynced.md](synced-vs-unsynced.md) | Synced/unsynced, `SYNCED`, `SendToUnsynced`, `CallAsTeam`, права, desync-риски. |
| [luarules.md](luarules.md) | LuaRules, Gadgets, жизненный цикл. |
| [luaui.md](luaui.md) | LuaUI, Widgets, ввод и отрисовка, RmlUi. |
| [luagaia.md](luagaia.md) | LuaGaia, Gaia-контроллер, особенности загрузки. |
| [luamenu.md](luamenu.md) | LuaMenu, ограниченный API, примеры. |
| [luaintro.md](luaintro.md) | LuaIntro, загрузочный экран, call-in'ы. |
| [unit-scripts.md](unit-scripts.md) | Lua Unit Scripts, `Spring.UnitScript`, таблица call-in'ов. |
| [lua-cpp-interaction.md](lua-cpp-interaction.md) | Регистрация и вызовы из C++, userdata, `LuaInterCall`, Sol2. |
| [sandboxing-security.md](sandboxing-security.md) | Ограничения файловой системы/сети/процессов, VFS и доверие к Lua. |
| [limitations.md](limitations.md) | Сводка ограничений и отличий от стандартного Lua. |
| [debugging-performance.md](debugging-performance.md) | Отладка, логирование, `LuaDevMode`, профилирование и диагностика памяти. |
| [examples/README.md](examples/README.md) | Проверенные синтаксически примеры гаджета, виджета и обмена между контекстами. |

## Быстрая карта контекстов

```mermaid
flowchart TB
    subgraph Synced["Synced simulation"]
        LR_S["LuaRules main.lua (synced)"]
        LG_S["LuaGaia main.lua (synced)"]
        US["Lua Unit Scripts (внутри LuaRules/LuaGaia synced)"]
    end
    subgraph Unsynced["Unsynced client"]
        LR_U["LuaRules draw.lua (unsynced)"]
        LG_U["LuaGaia draw.lua (unsynced)"]
        UI["LuaUI: luaui.lua или LuaUI/main.lua"]
        MENU["LuaMenu: LuaMenu/main.lua"]
        INTRO["LuaIntro: LuaIntro/main.lua"]
        RML["RmlUi/Sol2 (внутри LuaUI)"]
    end
    LR_S <-->|"SendToUnsynced / RecvFromSynced"| LR_U
    LR_S -.->|"SYNCED proxy (копия)"| LR_U
    LG_S <-->|"SendToUnsynced / RecvFromSynced"| LG_U
    LG_S -.->|"SYNCED proxy (копия)"| LG_U
    UI --> RML
    UI -->|"Script.LuaUI (свой вызов)"| UI
    LR_U -->|"Script.LuaUI"| UI
    LG_U -->|"Script.LuaUI"| UI
    UI -->|"Spring.SendLuaRulesMsg"| LR_S
    UI -->|"Spring.SendLuaGaiaMsg"| LG_S
```

Подробности — в [contexts-overview.md](contexts-overview.md).

## Важные фактические уточнения

Ниже — места, где имя в doc-комментарии расходится с фактической регистрацией; все они подтверждены исходником и, где указано, рантаймом:

1. **`CallAsTeam` — глобальная функция, а не `Spring.CallAsTeam`.** В `LuaHandleSynced.cpp` она регистрируется в глобальном окружении (`LuaPushNamedCFunc(L, "CallAsTeam", ...)`) и в synced, и в unsynced split-контекстах; `Spring.CallAsTeam` в рантайме `nil`. Doc-комментарий при этом пишет `@function Spring.CallAsTeam`. [VERIFIED_RUNTIME] [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L113), [LuaHandleSynced.cpp:495](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L495), [LuaHandleSynced.cpp:2548](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2548))
2. **`SendToUnsynced` — глобальная функция только в synced-части `LuaRules`/`LuaGaia`, а не `Spring.SendToUnsynced`.** В рантайме `Spring.SendToUnsynced == nil`; в unsynced `SendToUnsynced == nil`. [VERIFIED_RUNTIME] [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:494](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494))
3. **`Spring.GetUnitCOBValue`/`Spring.SetUnitCOBValue` лежат в таблице `Spring`, а не в `Spring.UnitScript`.** Doc-комментарии называют их `UnitScriptTable.*`, но регистрация после `lua_rawset` попадает в текущую таблицу `Spring`; в рантайме `Spring.GetUnitCOBValue` — функция, `Spring.UnitScript.GetUnitCOBValue == nil`. [VERIFIED_RUNTIME] ([LuaUnitScript.cpp:1087-1091](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1087))
4. **`LuaIntro` и `LuaMenu` не имеют `Script.LuaUI`/`Script.LuaRules`/`Script.LuaGaia`** (в `LuaIntro.cpp` вызов `LuaInterCall::PushEntriesUnsynced` закомментирован; `LuaMenu.cpp` не подключает `LuaInterCall`). В `LuaUI` есть только `Script.LuaUI`. [VERIFIED_SOURCE] ([LuaIntro.cpp:86-87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L86), [LuaUI.cpp:126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L126))
5. **`require` отсутствует как штатная функция движка**, но `dofile`/`loadfile` остаются доступными в `LuaUI`/`LuaMenu`/`LuaIntro` (в split-контекстах `LuaRules`/`LuaGaia` они удалены). В `LuaUI` наличие `dofile`/`loadfile` и отсутствие `require` подтверждены runtime (`reports/runtime/probe-lua-facts.log`); для `LuaIntro`/`LuaMenu` это следует из исходников. [VERIFIED_RUNTIME] [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:96-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaUI.cpp:104-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104))

## С чего начать

- Если вы пишете **гаджет** — [luarules.md](luarules.md) и [synced-vs-unsynced.md](synced-vs-unsynced.md).
- Если вы пишете **виджет** — [luaui.md](luaui.md) и [types-tables.md](types-tables.md).
- Если вы пишете **unit script** — [unit-scripts.md](unit-scripts.md) и [coroutines.md](coroutines.md).
- Если вы пишете **меню или загрузочный экран** — [luamenu.md](luamenu.md) и [luaintro.md](luaintro.md).
- Если вы хотите понять ограничения движка — [implementation.md](implementation.md), [sandboxing-security.md](sandboxing-security.md), [limitations.md](limitations.md).
- Если нужно отлаживать код или измерять производительность — [debugging-performance.md](debugging-performance.md).

## Инструменты разработки

Recoil предоставляет библиотеку определений типов для EmmyLua: её можно подключить как submodule к проекту для type checking и autocomplete в IDE ([рабочий документ](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/working-with-lua.md#L8)). Это не часть runtime и не добавляет API в движок. [DOCUMENTED]

## Лицензия и исходники

Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` репозитория `beyond-all-reason/RecoilEngine`. Локальные инвентаризации (`inventory/lua-api.json`, `inventory/constants.json`, `inventory/callins.json`) сгенерированы из этого же дерева и используются для сверки имён и контекстов; при расхождении с исходником приоритет у исходника и рантайма.
