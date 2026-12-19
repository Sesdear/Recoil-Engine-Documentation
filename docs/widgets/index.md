# Widgets (LuaUI)

**Статус:** `VERIFIED_SOURCE` для загрузки, полей `GetInfo()`, порядка сортировки и прав окружения. Примеры не запускались в движке.

Widget (виджет) — это **не объект движка**, а соглашение об аддоне в unsynced-окружении `LuaUI`: файл `LuaUI/Widgets/*.lua`, который менеджер (handler) загружает в отдельную таблицу-окружение и которому перенаправляет call-in'ы. Движок исполняет только точку входа `LuaUI` (`luaui.lua` или `LuaUI/main.lua`), а менеджер виджетов — это Lua-код игры или basecontent ([`LuaUI.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92), [`widgets.lua#L329`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L329), [`handler.lua#L239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L239)).

## Карта раздела

| Тема | Страница |
|---|---|
| Жизненный цикл, загрузка, перезагрузка, конфиг | [lifecycle.md](lifecycle.md) |
| События, мышь, клавиатура, команды, `IsAbove` | [events-and-input.md](events-and-input.md) |
| Рисование через `gl` / OpenGL | [drawing.md](drawing.md) |
| Обмен данными: `WG`, `widgetHandler`, `RecvLuaMsg` | [widget-communication.md](widget-communication.md) |
| Производительность виджетов | [performance.md](performance.md) |
| Интерфейс и RmlUi | [../user-interface/index.md](../user-interface/index.md) |

## Где живёт виджет и как он загружается

| Элемент | Путь/имя | Источник |
|---|---|---|
| Точка входа движка | `luaui.lua` (если найден), иначе `LuaUI/main.lua`; режим VFS — `RAW_FIRST` в dev-mode, иначе `SPRING_VFS_MOD` | [`LuaUI.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92) |
| Базовый загрузчик | `cont/luaui.lua`: задаёт `LUAUI_DIRNAME='LuaUI/'`, `LUAUI_VERSION`, поддерживает каталог `LuaUI-<Engine.version>/`, затем исполняет `LuaUI/main.lua` | [`luaui.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/luaui.lua#L14) |
| Базовый legacy-менеджер | `cont/LuaUI/main.lua` подключает `widgets.lua`; `widgets.lua` сканирует `LUAUI_DIRNAME .. 'Widgets/'` | [`main.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14), [`widgets.lua#L31`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L31), [`widgets.lua#L340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L340) |
| Универсальный менеджер из basecontent | `LuaHandler/handler.lua`; используется `LuaIntro` и шаблонами Recoil (в `LuaUI/main.lua` игры), сканирует `LuaUI/Widgets/`, `LuaUI/Addons/`, `LuaUI/SystemWidgets/`, `LuaUI/SystemAddons/` | [`handler.lua#L88`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L88), [`config.lua#L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L35) |
| Конфиг legacy-менеджера | `LuaUI/Config/<Game.modShortName>.lua` (порядок и данные виджетов, `order[name]=0` отключает) | [`widgets.lua#L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L30), [`widgets.lua#L279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L279) |
| Конфиг `LuaHandler` | `LuaUI/Config/<Game.modShortName>_order.lua`, `_data.lua`, `_known.lua` | [`config.lua#L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L39) |

> В `2026.11.11` существуют два поколения менеджеров. `cont/LuaUI/widgets.lua` — legacy-менеджер, установленный в `cont/LuaUI`; `LuaHandler/handler.lua` — более новый менеджер (`addon`/`SG`, `InGetInfo`, зависимости), используемый base-`LuaIntro` и шаблонами `examples/templates/*/LuaUI/main.lua`. Движок не навязывает ни один из них: игра может написать собственную точку входа `LuaUI/main.lua` или `luaui.lua`.

## Минимальный виджет

```lua
-- LuaUI/Widgets/hello_widget.lua
function widget:GetInfo()
    return {
        name    = "Hello Widget",
        desc    = "Минимальный пример виджета",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:Initialize()
    Spring.Echo("Hello Widget loaded")
end

function widget:DrawScreen()
    -- legacy-менеджер не передаёт размеры; берём их из API
    local vsx, vsy = Spring.GetViewGeometry()
    gl.Color(1, 1, 1, 1)
    gl.Text("Hello from widget", vsx * 0.5, vsy * 0.5, 18, "cs")
end

function widget:Shutdown()
    Spring.Echo("Hello Widget removed")
end
```

Для `LuaHandler` сигнатура `DrawScreen` получает `(viewSizeX, viewSizeY)` от движка через проброс аргументов ([`specialCallinHandlers.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua)); поэтому в шаблонах используется `function widget:DrawScreen(viewSizeX, viewSizeY)`. В legacy `widgets.lua` вызов идёт как `w:DrawScreen()` без аргументов ([`widgets.lua#L1282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282)). Универсальный код может использовать `Spring.GetViewGeometry()` или `widgetHandler:GetViewSizes()`.

## Поля `GetInfo()`

Legacy `widgets.lua` копирует в `whInfo` только следующие поля ([`widgets.lua#L578`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L578)):

| Поле | Тип | Значение по умолчанию | Назначение и статус |
|---|---|---|---|
| `name` | string | basename файла | Уникальное имя; дубликат отвергается при загрузке (`VERIFIED_SOURCE`, [`widgets.lua#L432`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L432)) |
| `desc` | string | `""` | Описание для менеджера/селектора (`VERIFIED_SOURCE`) |
| `author` | string | `""` | Автор (`VERIFIED_SOURCE`) |
| `license` | string | `""` | Лицензия (`VERIFIED_SOURCE`) |
| `layer` | number | `0` | Порядок: меньшее значение обрабатывается/инициализируется раньше; влияет на сортировку (`VERIFIED_SOURCE`, [`widgets.lua#L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L358)) |
| `enabled` | boolean | `false` | Включать по умолчанию; для raw-виджетов также зависит от `LuaAutoEnableUserWidgets` (`VERIFIED_SOURCE`, [`widgets.lua#L332`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L332), [`widgets.lua#L458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L458)) |
| `date` | string | — | Встречается в официальных примерах, но legacy `FinalizeWidget` его не копирует; `LuaHandler` сохраняет ключи `GetInfo()`/`InGetInfo` через `tcopy` (`PARTIAL` для legacy, [`addonRevisions.lua#L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L26)) |
| `handler` | boolean | `false` | Если true, виджет получает **реальный** `widgetHandler` вместо ограниченной обёртки (`VERIFIED_SOURCE`, [`widgets.lua#L415`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L415)) |
| `unsafe` | boolean | `false` | При `SAFEWRAP=1` отключает `pcall`-обёртку call-in'ов; при `SAFEWRAP=2` игнорируется (`VERIFIED_SOURCE`, [`widgets.lua#L686`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686)) |
| `api` | boolean | `false` | Поддерживается только `LuaHandler`: API-аддоны сортируются раньше обычных; `before`/`after`/`depend` задают зависимости (`VERIFIED_SOURCE`, [`handler.lua#L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L48), [`addonRevisions.lua#L37`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L37)) |

`LuaHandler` (rev2) вместо `GetInfo()` использует шапку `if addon.InGetInfo then return {...} end`; rev1-совместимость с `widget:GetInfo()` сохранена ([`addonRevisions.lua#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L47), [`addonRevisions.lua#L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L72)).

## Отличия Widget от Gadget

| Свойство | Widget | Gadget |
|---|---|---|
| Окружение | `LuaUI` (unsynced, локальный клиент) | `LuaRules` synced (`main.lua`) и/или unsynced (`draw.lua`); также `LuaGaia` |
| Назначение | UI, HUD, ввод, отображение | Игровая логика, правила, симуляция |
| Доступ к `gl` | Да, в Draw-callin'ах | Только в unsynced-части `LuaRules/draw.lua`/`LuaGaia/draw.lua` |
| Общая таблица | `WG` (legacy) / `SG` (`LuaHandler`) в пределах одного Lua-состояния | `GG` в каждом окружении отдельно (synced и unsynced — разные таблицы) |
| Точка входа движка | `luaui.lua` / `LuaUI/main.lua` | `LuaRules/main.lua` (`synced`) + `LuaRules/draw.lua` (`unsynced`), обе обязательны |
| Ошибка в call-in | При `SAFEWRAP=1` виджет удаляется после логирования ошибки | В `LuaGadgets/gadgets.lua` `SAFEWRAP=0` по умолчанию (обёртки нет); в `LuaHandler` зависит от конфига |

Подробнее о различии synced/unsynced и загрузке Gadget'ов — [../gadgets/index.md](../gadgets/index.md), [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md).

## Источники

- [`rts/Lua/LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92) — выбор точки входа и инициализация RmlUi (`VERIFIED_SOURCE`).
- [`cont/luaui.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/luaui.lua#L14), [`cont/LuaUI/main.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14), [`cont/LuaUI/widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L329) — legacy-загрузчик и менеджер (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaHandler/handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L88), [`Utilities/addonRevisions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L26) — универсальный handler (`VERIFIED_SOURCE`).
- [`doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) — обзорная статья движка (`DOCUMENTED`).
