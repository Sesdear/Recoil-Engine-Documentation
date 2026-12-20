# Жизненный цикл виджета

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (порядок вызовов и условия проверены по `cont/LuaUI/widgets.lua`, `cont/LuaUI/main.lua`, `cont/base/springcontent/LuaHandler/*`, `rts/Lua/LuaUI.cpp`, `rts/Game/UI/GuiHandler.cpp`). В движке виджеты не запускались, кроме загрузки `Hello HUD` в headless-режиме (`PARTIAL`).

Страница описывает полный путь виджета: от выбора точки входа `LuaUI` и сканирования папки `Widgets/` до вызовов `Initialize`, `Update`, `DrawScreen`, горячей перезагрузки и сохранения конфигурации.

## Последовательность загрузки

```mermaid
flowchart TD
    A["CLuaUI ctor"] --> B{"luaui.lua есть?"}
    B -- да --> C["Загрузить luaui.lua"]
    B -- нет --> D["Загрузить LuaUI/main.lua"]
    C --> E["LuaUI/main.lua"]
    D --> E
    E --> F["LuaHandler или legacy widgets.lua"]
    F --> G["Сканировать Widgets/*.lua"]
    G --> H["loadstring + setfenv/wrapper"]
    H --> I["GetInfo/InGetInfo: фильтр enabled/order"]
    I --> J["SetConfigData, если есть"]
    J --> K["InsertWidget -> Initialize"]
    K --> L["Update / call-ins каждый кадр"]
    L --> M["RemoveWidget / Shutdown"]
```

1. **Точка входа.**
   `CLuaUI` в конструкторе ищет `luaui.lua` в VFS-режиме (`RAW_FIRST` в dev-mode, иначе `SPRING_VFS_MOD`); если файла нет, загружает `LuaUI/main.lua`.
   Код исполняется через `LoadCode`: `luaL_loadbuffer` и немедленный `lua_pcall` ([`LuaUI.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92), [`LuaHandle.cpp#L535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535)).
   Отдельного автоматического вызова глобального `Initialize()` движок для `LuaUI/main.lua` не делает: `Callins:Initialize` относится к аддонам/менеджерам, которые сами вызывают `widget:Initialize()` ([`widgets.lua#L753`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L753), [`handler.lua#L651`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L651)).
2. **Legacy `widgets.lua`.** `main.lua` подключает `rml_setup.lua`, `utils.lua`, `setupdefs.lua`, `savetable.lua`, `debug.lua`, `fonts.lua`, `layout.lua`, `widgets.lua` ([`main.lua#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14)). В конце `widgets.lua` вызывается `widgetHandler:Initialize()` ([`widgets.lua#L2246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2246)).
3. **Сканирование.** Legacy-менеджер читает `Config/<Game.modShortName>.lua`, затем `Widgets/*.lua`: сначала `VFS.RAW_ONLY`, затем `VFS.ZIP_ONLY`.
   - Сортировка: по `layer` (возрастание), затем по `orderList[name]`, затем по имени ([`widgets.lua#L329`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L329), [`widgets.lua#L340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L340), [`widgets.lua#L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L358)).
4. **Загрузка файла.** `LoadWidget` читает текст, компилирует `loadstring`, создаёт таблицу `widget` (`NewWidget`), исполняет чанк с `setfenv(chunk, widget)`. Возврат `false` из чанка означает «тихо не загружать» ([`widgets.lua#L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L391), [`widgets.lua#L404`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L404)).
5. **Валидация.** `GetInfo()` обязателен; дубликат имени отвергается; `ValidateWidget` требует, чтобы `GetTooltip` сопровождался `IsAbove`, а `TweakGetTooltip` — `TweakIsAbove` ([`widgets.lua#L432`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L432), [`widgets.lua#L453`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L453), [`widgets.lua#L606`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L606)).
6. **Включение.** Для известного виджета решает `orderList[name] > 0`; для неизвестного (нового) — `enabled` и (`fromZip` или `autoUserWidgets`). `LuaAutoEnableUserWidgets` читается из конфига через `Spring.GetConfigInt('LuaAutoEnableUserWidgets', 1)` ([`widgets.lua#L332`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L332), [`widgets.lua#L458`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L458)).
7. **`SetConfigData` и `Initialize`.** Если есть сохранённые данные, `widget:SetConfigData(data)` вызывается сразу после фильтрации, до `InsertWidget`; `InsertWidget` добавляет виджет во все списки call-in'ов, обновляет регистрацию call-in'ов в движке (`Script.UpdateCallIn`) и затем вызывает `widget:Initialize()` ([`widgets.lua#L476`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L476), [`widgets.lua#L737`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L737)).
8. **Универсальный `LuaHandler`.** Порядок похож: `handler:Initialize()` → `UpdateAddonList()` → `Load()`.
   - Rev2 читает шапку `if addon.InGetInfo then return {...} end` в отдельном окружении `{addon = {InGetInfo = true}, math = math}`, затем повторно загружает файл в `addonEnv`.
   - После подключения call-in'ов вызывается `addon.Initialize`, затем `SetConfigData` (если конфиг есть), затем уведомление других аддонов `AddonAdded` ([`addonRevisions.lua#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L47), [`handler.lua#L572`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L572)).

## Жизненный цикл вызовов

| Call-in | Когда вызывается | Особенности |
|---|---|---|
| `Initialize()` | Один раз после загрузки и `InsertWidget` | В `LuaHandler` получает управление после подключения call-in'ов; ошибка в legacy-виджете удаляет виджет |
| `Update(dt)` | Каждый draw-frame из `Update()` | `dt = Spring.GetLastUpdateSeconds()`, может быть 0/разным; НЕ синхронно с `GameFrame` |
| `GameFrame(frame)` / `GameFramePost(frame)` | На каждый симуляционный кадр (обычно 30/с) | В LuaUI приходят как события; для тяжёлой логики лучше `GameFrame`/`Update` с фильтрацией |
| `DrawScreen` | Каждый кадр, поверх мира и `DrawInputReceivers`, до `RmlGui::RenderFrame` | Legacy — без аргументов; `LuaHandler` пробрасывает `(vsx, vsy)` |
| `DrawWorld`, `DrawWorldPreUnit`, `DrawGenesis`, `DrawInMiniMap`, `DrawScreenPost`… | В соответствующих фазах рендера | `gl.*` разрешён только внутри Draw-call-in'ов; см. [drawing.md](drawing.md) |
| `Shutdown()` | При удалении виджета или выгрузке `LuaUI` | Перед `Shutdown` при `RemoveWidget` сохраняются `GetConfigData()`; ошибка `Shutdown` логируется |
| `ViewResize` | При изменении размеров вида | Legacy: `widgetHandler:SetViewSize`/engine `ViewResize` вызывает `(vsx, vsy)`; `LuaHandler`: `(vsx, vsy, viewGeometry)` |
| `ConfigureLayout` / `TextCommand` | Команды `/luaui ...` | Legacy: `ConfigureLayout`; `LuaHandler`: `TextCommand`; встроенные команды: `reconf`, `selector`, `togglewidget<name>`, `enablewidget<name>`, `disablewidget<name>`, `tweakgui` |

## Управление во время работы

Legacy `widgetHandler`:

- `widgetHandler:RemoveWidget()` — доступен из обёртки виджета (`widget.widgetHandler:RemoveWidget()`); вызывает `Shutdown`, удаляет из списков и сохраняет конфиг; при ошибке в call-in safe-wrap делает это автоматически ([`widgets.lua#L759`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L759)).
- `EnableWidget(name)` / `DisableWidget(name)` / `ToggleWidget(name)` — загрузка/выгрузка по имени; состояние `orderList[name] = 0` означает отключён ([`widgets.lua#L857`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L857), [`widgets.lua#L883`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L883)).
- `widget.widgetHandler:UpdateCallIn(name)` / `RemoveCallIn(name)` — динамически добавить/убрать call-in, если функция появилась/исчезла; вызывает `Script.UpdateCallIn` для движка ([`widgets.lua#L811`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L811), [`LuaHandle.cpp#L4731`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4731)).
- `widgetHandler:AddWidget`/`widgetHandler:Reload` **отсутствуют** в базовом менеджере (`UNSUPPORTED` как API движка). Загрузка нового файла — через `EnableWidget`/`InsertWidget` либо перезагрузку `LuaUI`.
- `widget.widgetHandler:AddSyncAction` — legacy action handler для сообщений `RecvFromSynced` ([`widgets.lua#L538`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L538)).

## Горячая перезагрузка

- `/luaui reload` (и `/luaui enable`) через `LuaUIActionExecutor` вызывает `CGuiHandler::EnableLuaUI`; при запущенном LuaUI запрос ставится в очередь, затем `CLuaUI::FreeHandler()`, `RmlGui::Shutdown()` и повторная загрузка `CLuaUI` ([`UnsyncedGameCommands.cpp#L2945`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945), [`GuiHandler.cpp#L174`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L174)).
- `/luaui disable` выгружает весь `LuaUI`; `/luaui <text>` передаёт текст в `GotChatMsg` LuaUI, при отсутствии глобального `GotChatMsg` legacy `LuaHandle` вызывает `ConfigureLayout` ([`LuaHandle.cpp#L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L630)).
- Точка входа может кэшироваться: при загрузке `luaui.lua` используется `VFS.LoadFile(..., VFS.RAW_ONLY)` для `LuaUI/main.lua` ([`luaui.lua#L42`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/luaui.lua#L42)); в dev-режиме (`DevLua`) доступны raw-файлы.
- Перезагрузка отдельного виджета не встроена: пример из документации RmlUi реализует `widget:Reload()` вручную через `Shutdown()+Initialize()`; при этом нужно освобождать RmlUi-документы и ресурсы модели самостоятельно.

## Конфигурация и сохранение состояния

| Файл | Кто читает | Содержимое |
|---|---|---|
| `LuaUI/Config/<Game.modShortName>.lua` | legacy `widgets.lua` | `{order = {[name]=number}, data = {[name]=...}}`; `order=0` отключает, `SaveConfigData` пишет при `Shutdown`/загрузке/удалении |
| `LuaUI/Config/<Game.modShortName>_order.lua` | `LuaHandler` | порядковый список аддонов (`LoadOrderList`/`SaveOrderList`) |
| `LuaUI/Config/<Game.modShortName>_data.lua` | `LuaHandler` | данные `GetConfigData`/`SetConfigData` |
| `LuaUI/Config/<Game.modShortName>_known.lua` | `LuaHandler` | кэш метаданных известных аддонов |

Механизм `GetConfigData()`/`SetConfigData(data)`:

- менеджер сохраняет возврат `GetConfigData` при `RemoveWidget` и в `Shutdown`/`SaveConfigData`;
- при следующем запуске и при `/luaui reconf` (`SendConfigData`) вызывает `SetConfigData` у активных виджетов ([`widgets.lua#L279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L279), [`widgets.lua#L300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L300), [`widgets.lua#L1135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1135)).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Виджет не загружен, в логе `no GetInfo() call` | Нет `widget:GetInfo()` или файл вернулся до его определения | Определите `GetInfo()`; для тихого отказа используйте `return false` |
| `Failed to load: ... (duplicate name)` | Два виджета с одинаковым `GetInfo().name` | Сделайте имя уникальным; проверьте конфиг/другой мод |
| Возврат `false` из файла не даёт видимого эффекта | Это штатный «тихий отказ»; виджет не попадёт в `knownWidgets` | Не используйте `false` для отладки ошибок; проверяйте лог и возвращайте `nil` в обычном случае |
| `DrawScreen(vsx, vsy)` получает `nil` | Legacy `widgets.lua` вызывает `w:DrawScreen()` без аргументов | Берите размеры через `Spring.GetViewGeometry()` или `widgetHandler:GetViewSizes()` |
| Ошибка в call-in удаляет виджет | При `SAFEWRAP=1` включена `pcall`-обёртка | Найдите traceback `Error in <callin>(): ... Removed widget: ...` в `infolog.txt`; исправьте ошибку |
| Не удаётся синхронизировать логику по `GameFrame` в LuaUI | `LuaUI` — unsynced; `GameFrame` может приходить с задержкой/пачками | Правила и синхронизируемые решения — в [гаджетах](../gadgets/index.md); LuaUI только отображает данные |
| Изменения не видны после правки | Не выполнен `/luaui reload` | Перезагрузите LuaUI; проверьте `LuaUI Entry Point` и `Loading widget` в логе |
| Виджет пропал после удаления/ошибки | `RemoveWidget` сохранил `orderList[name] = 0` или ошибка привела к удалению | Проверьте `LuaUI/Config`; при необходимости включите виджет через selector/`EnableWidget` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaUI` создаёт `CLuaHandle("LuaUI", LUA_HANDLE_ORDER_UI, true, false)` (userMode=true, synced=false), читает точку входа и исполняет её в `LoadCode`. В `CGame::LoadLua` после `LuaRules`/`LuaGaia` вызывается `CLuaUI::LoadFreeHandler()` ([`LuaUI.cpp#L65`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L65), [`LuaHandle.cpp#L535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535), [`Game.cpp#L874`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L874)).
    - `LoadCode` вызывает `lua_pcall` для загруженного чанка; `Initialize` вызывается менеджером (`widgets.lua`/`handler.lua`), а не движком ([`LuaHandle.cpp#L535`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535)).
    - `CLuaUI` регистрирует `LuaUnsyncedCtrl`/`LuaUnsyncedRead`/часть `LuaSyncedRead`, `gl`/`GL`, `RmlUi` (через `InitializeRmlUi()`) и `LuaOpenGL`; `RmlUi` отсутствует в остальных окружениях ([`LuaUI.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L100), [`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)).
    - Legacy `widgets.lua` `LoadConfigData` использует `loadfile(CONFIG_FILENAME)` с `setfenv` в песочницу `{math={huge=math.huge}}`; `SaveConfigData` сохраняет `order` и `data` через `table.save` ([`widgets.lua#L279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L279), [`widgets.lua#L300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L300)).
    - `widgetHandler:UpdateCallIn` в legacy отказывается трогать `Update`/`DrawScreen` (они вызываются напрямую из `main.lua`/`widgetHandler:DrawScreen`), для остальных создаёт глобальную обёртку `_G[name]` и вызывает `Script.UpdateCallIn(name)`; `RecvFromSynced` назначается всегда ([`widgets.lua#L788`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L788)).
    - `LuaHandler` использует `CreateHookFunc`: для имён с префиксом `Draw`/`TweakDraw` обходит список в обратном порядке (`rev_iter`), для остальных — в прямом; `Update` и `ConfigureLayout`/`TextCommand` имеют специальные обработчики в `specialCallinHandlers.lua` ([`handler.lua#L956`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L956), [`specialCallinHandlers.lua#L12`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua#L12)).
    - `CGuiHandler::EnableLuaUI`/`DisableLuaUI` освобождают LuaUI и вызывают `RmlGui::Shutdown()` перед повторной загрузкой ([`GuiHandler.cpp#L174`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L174), [`GuiHandler.cpp#L223`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L223)).
    - `LuaUI` не получает `SYNCED`; `CSplitLuaHandle` регистрирует его только в unsynced-состоянии LuaRules/LuaGaia ([`LuaHandleSynced.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120)).

??? info "Источники и проверка достоверности"
    - [`rts/Lua/LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92) — выбор точки входа и RmlUi (`VERIFIED_SOURCE`).
    - [`cont/LuaUI/widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L329), [`cont/LuaUI/main.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14) — legacy-менеджер (`VERIFIED_SOURCE`).
    - [`cont/base/springcontent/LuaHandler/handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L572), [`addonRevisions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L47) — универсальный менеджер (`VERIFIED_SOURCE`).
    - [`rts/Game/UI/GuiHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/GuiHandler.cpp#L174) — перезагрузка LuaUI (`VERIFIED_SOURCE`).
    - Headless-лог `reports/runtime/minimal-game-headless.log` подтверждает загрузку `LuaUI/main.lua` и виджета `Hello HUD` через `LuaHandler`; визуальные кадры не проверялись (`PARTIAL`).

## Связанные материалы

- [Обзор Widgets](index.md) · [События и ввод](events-and-input.md) · [Обмен данными](widget-communication.md) · [Рисование](drawing.md)
- [Жизненный цикл гаджета](../gadgets/lifecycle.md) · [Справочник call-in'ов](../lua-api/call-ins/index.md)
- [Проект 16-custom-widget](../projects/16-custom-widget.md) · [Урок 05. Первый виджет](../tutorials/05-first-widget.md)
- [Устранение неполадок: виджет не отображается](../troubleshooting/widget-not-shown.md)

## Следующий шаг

Изучите обработку ввода и мыши в [events-and-input.md](events-and-input.md), затем переходите к рисованию в [drawing.md](drawing.md).

<div class="lesson-nav" markdown>

[← Обзор Widgets](index.md){ .md-button }

[Далее: События и ввод →](events-and-input.md){ .md-button .md-button--primary .lesson-next }

</div>
