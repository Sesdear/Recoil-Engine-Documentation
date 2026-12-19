# Жизненный цикл виджета

**Статус:** `VERIFIED_SOURCE` (порядок вызовов и условия проверены по `cont/LuaUI/widgets.lua`, `cont/LuaUI/main.lua`, `cont/base/springcontent/LuaHandler/*`, `rts/Lua/LuaUI.cpp`, `rts/Game/UI/GuiHandler.cpp`). В движке виджеты не запускались.

## Последовательность загрузки

```mermaid
flowchart TD
    A[CLuaUI ctor] --> B{luaui.lua есть?}
    B -- да --> C[Загрузить luaui.lua]
    B -- нет --> D[Загрузить LuaUI/main.lua]
    C --> E[LuaUI/main.lua]
    D --> E
    E --> F[LuaHandler или legacy widgets.lua]
    F --> G[Сканировать Widgets/*.lua]
    G --> H[loadstring + setfenv/wrapper]
    H --> I[GetInfo/InGetInfo: фильтр enabled/order]
    I --> J[SetConfigData, если есть]
    J --> K[InsertWidget -> Initialize]
    K --> L[Update / call-ins каждый кадр]
    L --> M[RemoveWidget / Shutdown]
```

1. **Точка входа.** `CLuaUI` в конструкторе ищет `luaui.lua` в VFS-режиме (`RAW_FIRST` в dev-mode, иначе `SPRING_VFS_MOD`); если файла нет, загружает `LuaUI/main.lua` ([`LuaUI.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92)). Код исполняется через `LoadCode`: `luaL_loadbuffer` и немедленный `lua_pcall` ([`LuaHandle.cpp#L535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535)). Отдельного автоматического вызова глобального `Initialize()` движок для `LuaUI/main.lua` не делает: `Callins:Initialize` в документации относится к аддонам/менеджерам, которые сами вызывают `widget:Initialize()` ([`widgets.lua#L753`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L753), [`handler.lua#L651`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L651)).
2. **Legacy `widgets.lua`.** `main.lua` подключает `rml_setup.lua`, `utils.lua`, `setupdefs.lua`, `savetable.lua`, `debug.lua`, `fonts.lua`, `layout.lua`, `widgets.lua` ([`main.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14)). В конце `widgets.lua` вызывается `widgetHandler:Initialize()` ([`widgets.lua#L2246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2246)).
3. **Сканирование.** Legacy-менеджер читает `Config/<Game.modShortName>.lua`, затем `Widgets/*.lua`: сначала `VFS.RAW_ONLY`, затем `VFS.ZIP_ONLY`; сортирует по `layer` (по возрастанию), затем по `orderList[name]`, затем по имени ([`widgets.lua#L329`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L329), [`widgets.lua#L340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L340), [`widgets.lua#L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L358)).
4. **Загрузка файла.** `LoadWidget` читает текст, компилирует `loadstring`, создаёт таблицу `widget` (`NewWidget`), выполняет чанк с `setfenv(chunk, widget)`. Возврат `false` из чанка означает «тихо не загружать» ([`widgets.lua#L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L391), [`widgets.lua#L404`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L404)).
5. **Валидация.** `GetInfo()` обязателен; дубликат имени отвергается; `ValidateWidget` требует, чтобы `GetTooltip` сопровождался `IsAbove`, а `TweakGetTooltip` — `TweakIsAbove` ([`widgets.lua#L432`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L432), [`widgets.lua#L453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L453), [`widgets.lua#L606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L606)).
6. **Включение.** Для известного виджета решает `orderList[name] > 0`; для неизвестного (нового) — `enabled` и (`fromZip` или `autoUserWidgets`). `LuaAutoEnableUserWidgets` читается из конфига (по умолчанию `1`) ([`widgets.lua#L332`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L332), [`widgets.lua#L458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L458)).
7. **`SetConfigData` и `Initialize`.** Если есть сохранённые данные, `widget:SetConfigData(data)` вызывается сразу после фильтрации, до `InsertWidget`; `InsertWidget` добавляет виджет во все списки call-in'ов, обновляет регистрацию call-in'ов в движке (`Script.UpdateCallIn`) и затем вызывает `widget:Initialize()` ([`widgets.lua#L476`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L476), [`widgets.lua#L737`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L737)).
8. **Универсальный `LuaHandler`.** Порядок похож: `handler:Initialize()` → `UpdateAddonList()` → `Load()`; rev2 читает шапку `if addon.InGetInfo then return {...} end` в отдельном окружении, затем повторно загружает файл в `addonEnv`, подключает call-in'ы, вызывает `addon.Initialize`, затем `SetConfigData`, если конфиг есть, и уведомляет другие аддоны `AddonAdded` ([`addonRevisions.lua#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L47), [`handler.lua#L572`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L572)).

## Жизненный цикл вызовов

| Call-in | Когда вызывается | Особенности |
|---|---|---|
| `Initialize()` | Один раз после загрузки и `InsertWidget` | В `LuaHandler` получает `initialize` только после подключения call-in'ов; ошибка в legacy-виджете удаляет виджет |
| `Update(dt)` | Каждый draw-frame из `main.lua` `Update()` | `dt = Spring.GetLastUpdateSeconds()`, может быть 0/разным; НЕ синхронно с `GameFrame` (`VERIFIED_SOURCE`, [`main.lua#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70), [`widgets.lua#L1107`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1107), [`LuaHandle.cpp#L2620`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2620)) |
| `GameFrame(frame)` / `GameFramePost(frame)` | На каждый симуляционный кадр (обычно 30/с) | В LuaUI приходят как события; для тяжёлой логики лучше `GameFrame`/`Update` с фильтрацией |
| `DrawScreen` | Каждый кадр, поверх мира и `DrawInputReceivers`, до `RmlGui::RenderFrame` | Legacy — без аргументов; `LuaHandler` пробрасывает `(vsx, vsy)` (`VERIFIED_SOURCE`, [`widgets.lua#L1282`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282), [`Game.cpp#L1579`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1579)) |
| `DrawWorld`, `DrawWorldPreUnit`, `DrawGenesis`, `DrawInMiniMap`, `DrawScreenPost`… | В соответствующих фазах рендера | `gl.*` разрешён только внутри Draw-call-in'ов; см. [drawing.md](drawing.md) |
| `Shutdown()` | При удалении виджета или выгрузке `LuaUI` | Перед `Shutdown` при `RemoveWidget` сохраняются `GetConfigData()`; в legacy ошибка `Shutdown` не удаляет виджет повторно, а логируется |
| `ViewResize(vsx, vsy)` | При изменении `viewSize` (legacy: из `DrawScreen` через `SetViewSize`; `LuaHandler`: из `eventHandler.ViewResize`) | Кэшируйте размеры/списки отрисовки |
| `ConfigureLayout` / `TextCommand` | Команды `/luaui ...` (legacy: `ConfigureLayout`; `LuaHandler`: `TextCommand`) | Встроенные: `reconf`, `selector`, `togglewidget<name>`, `enablewidget<name>`, `disablewidget<name>`, `tweakgui` |

## Управление во время работы

Legacy `widgetHandler`:

- `widgetHandler:RemoveWidget()` — доступен из обёртки виджета (`widget.widgetHandler:RemoveWidget()`); вызывает `Shutdown`, удаляет из списков и сохраняет конфиг; при ошибке в call-in safe-wrap делает это автоматически ([`widgets.lua#L759`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L759)).
- `EnableWidget(name)` / `DisableWidget(name)` / `ToggleWidget(name)` — загрузка/выгрузка по имени; состояние `orderList[name] = 0` означает отключён ([`widgets.lua#L857`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L857), [`widgets.lua#L883`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L883)).
- `widget.widgetHandler:UpdateCallIn(name)` / `RemoveCallIn(name)` — динамически добавить/убрать call-in, если функция появилась/исчезла; вызывает `Script.UpdateCallIn` для движка ([`widgets.lua#L811`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L811), [`LuaHandle.cpp#L4731`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4731)).
- `widgetHandler:AddWidget`/`widgetHandler:Reload` **отсутствуют** в base-менеджере (`UNSUPPORTED` как API движка). Загрузка нового файла — через `EnableWidget`/`InsertWidget` либо перезагрузку `LuaUI`; для своего handler'а можно реализовать собственные методы.
- `AddWidgetSyncAction`/`widget.widgetHandler:AddSyncAction` — legacy action handler для сообщений `RecvFromSynced` ([`widgets.lua#L538`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L538)).

## Горячая перезагрузка

- `/luaui reload` (и `/luaui enable`) через `LuaUIActionExecutor` вызывают `CGuiHandler::EnableLuaUI`; при запущенном LuaUI запрос ставится в очередь, затем `CLuaUI::FreeHandler()`, `RmlGui::Shutdown()` и повторная загрузка `CLuaUI` ([`UnsyncedGameCommands.cpp#L2945`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945), [`GuiHandler.cpp#L174`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L174)).
- `/luaui disable` выгружает весь `LuaUI`; `/luaui <text>` передаёт текст в `GotChatMsg` LuaUI, при отсутствии глобального `GotChatMsg` legacy `LuaHandle` вызывает `ConfigureLayout` ([`LuaHandle.cpp#L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L630)).
- Точка входа может кэшироваться: при загрузке `luaui.lua` используется `VFS.LoadFile(..., VFS.RAW_ONLY)` для `LuaUI/main.lua` ([`luaui.lua#L42`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/luaui.lua#L42)); в dev-режиме (`DevLua`) доступны raw-файлы.
- Перезагрузка отдельного виджета не встроена: пример из документации RmlUi реализует `widget:Reload()` вручную через `Shutdown()+Initialize()`; при этом нужно освобождать RmlUi-документы/контекстные ресурсы самостоятельно.

## Конфигурация и сохранение состояния

| Файл | Кто читает | Содержимое |
|---|---|---|
| `LuaUI/Config/<Game.modShortName>.lua` | legacy `widgets.lua` | `{order = {[name]=number}, data = {[name]=...}}`; `order=0` отключает, `SaveConfigData` пишет при `Shutdown`/загрузке/удалении |
| `LuaUI/Config/<Game.modShortName>_order.lua` | `LuaHandler` | порядковый список аддонов (`LoadOrderList`/`SaveOrderList`) |
| `LuaUI/Config/<Game.modShortName>_data.lua` | `LuaHandler` | данные `GetConfigData`/`SetConfigData` |
| `LuaUI/Config/<Game.modShortName>_known.lua` | `LuaHandler` | кэш метаданных известных аддонов |

Механизм `GetConfigData()`/`SetConfigData(data)`: менеджер сохраняет возврат `GetConfigData` при `RemoveWidget` и в `Shutdown`/`SaveConfigData`; при следующем запуске и при `/luaui reconf` (`SendConfigData`) вызывает `SetConfigData` у активных виджетов ([`widgets.lua#L279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L279), [`widgets.lua#L300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L300), [`widgets.lua#L1135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1135)).

## Типичные ошибки

- Возврат `false` из файла виджета — это «тихий отказ», виджет не загрузится и не попадёт в `knownWidgets`.
- Неверный `GetInfo().name` (дубликат) или отсутствие `GetInfo` — загрузка отклоняется.
- Ожидание аргументов `DrawScreen(vsx, vsy)` под legacy `widgets.lua` — их нет; используйте `Spring.GetViewGeometry()`/`widgetHandler:GetViewSizes()`.
- Использование `widget:Initialize` без соответствующего `function` (например, `widget.Initialize = ...` в неверном месте) — менеджер вызывает только существующую функцию.
- Полагаться на порядок вызова `GameFrame` в LuaUI для синхронизации: LuaUI — unsynced, а `GameFrame` может приходить пачками/с задержкой; синхронные правила — в Gadget'ах.

## Ссылки

- [Обзор Widgets](index.md) · [События и ввод](events-and-input.md) · [Обмен данными](widget-communication.md)
- [Gadgets: жизненный цикл](../gadgets/lifecycle.md) · [Lua API: Call-ins](../lua-api/call-ins/index.md)
