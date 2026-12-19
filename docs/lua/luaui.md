# LuaUI и Widgets

`LuaUI` — клиентский unsynced-контекст для игрового интерфейса: отрисовка, ввод, меню, панели, оверлеи и RmlUi. Он не изменяет симуляцию напрямую, но может читать состояние с учётом прав игрока (LoS/radar/spectator) и отправлять сообщения/команды. [VERIFIED_SOURCE]

На этой странице объясняется, как загрузить виджет, какие API доступны в `LuaUI` и как сделать простой HUD.

## Что это такое

**LuaUI** — отдельное Lua-состояние на компьютере игрока. **Виджет** — Lua-аддон в `LuaUI/Widgets/`, который менеджер `widgets.lua` загружает и вызывает через call-in'ы (например, `Initialize`, `DrawScreen`, `MousePress`, `Shutdown`).

Движок сам не знает о виджетах: он вызывает глобальные call-in'ы в `LuaUI`, а `cont/LuaUI/main.lua` передаёт их `widgetHandler`.

## Зачем это нужно

Почти всё, что игрок видит поверх карты, делается в `LuaUI`:

- панель ресурсов и оверлеи (например, металл/энергия в углу);
- меню команд, подсказки, список выделенных юнитов;
- панели RmlUi с HTML-подобной разметкой;
- обработка горячих клавиш и кликов по HUD.

При этом `LuaUI` не может напрямую создавать юниты или менять их здоровье: для этого он отправляет команды/сообщения в synced-контекст.

## Как это работает

### Точка входа и загрузка

- `CLuaUI` имеет `LUA_HANDLE_ORDER_UI = 2000`, `userMode=true`, unsynced. [VERIFIED_SOURCE]
- Режим загрузки: `LuaDevMode ? SPRING_VFS_RAW_FIRST : SPRING_VFS_MOD`.
- Сначала проверяется `luaui.lua`; если он есть в выбранном режиме — загружается он, иначе `LuaUI/main.lua`. [VERIFIED_SOURCE]
- Если entry-файл отсутствует или пуст, `LuaUI` вызывает `KillLua()` и прекращает загрузку; в обычной установке `luaui.lua` или `LuaUI/main.lua` присутствуют в базовом контенте. [VERIFIED_SOURCE]

### Штатный `cont/luaui.lua`

```lua
LUAUI_VERSION = "LuaUI v0.3"
LUAUI_DIRNAME = 'LuaUI/'
VFS.DEF_MODE = VFS.RAW_FIRST
local STARTUP_FILENAME = LUAUI_DIRNAME .. 'main.lua'
-- если существует LuaUI-<Engine.version>/main.lua (RAW_ONLY), использовать его
```

Далее `luaui.lua` читает `STARTUP_FILENAME` через `VFS.LoadFile(..., VFS.RAW_ONLY)`, компилирует `loadstring(text)` и вызывает `chunk()`; при ошибке — `Script.Kill(...)`. [VERIFIED_SOURCE]

### Штатный `cont/LuaUI/main.lua`

1. `Spring.SendCommands({"ctrlpanel " .. LUAUI_DIRNAME .. "ctrlpanel.txt"})`.
2. `VFS.Include(LUAUI_DIRNAME .. "rml_setup.lua", nil, VFS.ZIP)` и `VFS.Include(LUAUI_DIRNAME .. "utils.lua", nil, VFS.ZIP)`.
3. `include("setupdefs.lua")`, `include("savetable.lua")`, `include("debug.lua")`, `include("fonts.lua")`, `include("layout.lua")`, `include("widgets.lua")`.
4. Определяются глобальные `Update`, `Shutdown`, `ConfigureLayout`, `DrawScreen`, ввод и другие call-in'ы, делегирующие `widgetHandler`. [VERIFIED_SOURCE]

`setupdefs.lua` добавляет в таблицы `UnitDefs`/`WeaponDefs`/`FeatureDefs` удобные поля (`ud.cost`, `ud.hasShield`, `ud.canParalyze`, `ud.canStockpile`, `ud.canAttackWater`, `ud.wDefs`) и создаёт `UnitDefNames`/`FeatureDefNames`/`WeaponDefNames`; это Lua-код базового контента, а не C++ API. [VERIFIED_SOURCE]

## Практическая реализация виджета

Разместите файл в `LuaUI/Widgets/` (raw-виджет) или внутри игрового архива:

```text
MyGame.sdd/
└── LuaUI/
    └── Widgets/
        └── widget-resource-overlay.lua
```

Минимальный виджет, показывающий металл и энергию локальной команды:

```lua
function widget:GetInfo()
  return {
    name    = "Hello Widget",
    desc    = "Показывает прямоугольник и ресурс металла",
    author  = "Example",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
  }
end

function widget:Initialize()
  self.team = Spring.GetMyTeamID()
end

function widget:DrawScreen()
  local vsx, vsy = gl.GetViewSizes()
  local metal = Spring.GetTeamResources(self.team, "metal") or 0

  gl.Color(0, 0, 0, 0.5)
  gl.Rect(8, vsy - 40, 200, vsy - 8)
  gl.Color(1, 1, 1, 1)
  gl.Text(string.format("Metal: %d", math.floor(metal)), 14, vsy - 30, 16)
end
```

Разбор:

- `GetInfo` для виджета обязателен; без него файл не загрузится.
- `Initialize` вызывается один раз при загрузке виджета; здесь сохраняется ID команды в `self.team`.
- `DrawScreen` вызывается каждый кадр; `gl.GetViewSizes` возвращает размеры окна, `Spring.GetTeamResources(teamID, "metal")` — 9 значений, первое из которых текущий металл.
- `gl.Color`/`gl.Rect`/`gl.Text` доступны в `LuaUI`. [VERIFIED_SOURCE]

Как проверить: запустите матч и убедитесь, что в углу экрана появился прямоугольник с металлом. Если виджета нет, проверьте `infolog.txt` на сообщения `Failed to load`, `no GetInfo()` или `Removed widget`.

Более полный вариант из примеров: [examples/widget-resource-overlay.lua](examples/widget-resource-overlay.lua).

### Виджет, реагирующий на клик

Для обработки мыши виджет должен корректно объявить `IsAbove` и `GetTooltip`, если он их использует (валидатор требует пару):

```lua
local function isOverPanel(x, y)
  local _, vsy = gl.GetViewSizes()
  return x >= 8 and x <= 200 and y >= vsy - 40 and y <= vsy - 8
end

function widget:IsAbove(x, y)
  return isOverPanel(x, y)
end

function widget:GetTooltip(x, y)
  if isOverPanel(x, y) then
    return "Ресурсы команды"
  end
end

function widget:MousePress(x, y, button)
  if button == 1 and isOverPanel(x, y) then
    return true -- consume input
  end
end
```

`widget:IsAbove` и `GetTooltip` должны возвращать согласованные результаты; `MousePress` возвращает `true`, чтобы «захватить» мышь (после этого `MouseMove`/`MouseRelease` идут владельцу до отпускания кнопок). [VERIFIED_SOURCE] Константа кнопки `1` — левая кнопка (так её используют штатные `selector.lua`/`tweakmode.lua`).

## Доступный API

`CLuaUI::CLuaUI` после `LuaLibs::OpenUnsynced` подключает:

- `Script`: `AddBasicCalls` (`Kill`, `UpdateCallIn`, `GetName`, `GetSynced`, `GetFullCtrl`, `GetFullRead`, `GetCtrlTeam`, `GetReadTeam`, `GetReadAllyTeam`, `GetSelectTeam`, `GetGlobal`, `GetRegistry`, `GetCallInList`, `DelayByFrames`, `IsEngineMinVersion`, `NO_ACCESS_TEAM`, `ALL_ACCESS_TEAM`), `LuaInterCall::PushEntriesLuaUI` (только `Script.LuaUI`), `LuaScream::PushEntries`, плюс `Script.GetWatchExplosion`/`SetWatchExplosion`. [VERIFIED_SOURCE]
- `Spring`: `LuaSyncedRead` (read-only, но с учётом прав LuaUI), `LuaUnsyncedCtrl`, `LuaUnsyncedRead`, `LuaUICommand`, `SetShockFrontFactors` (из `LoadCFunctions`). [VERIFIED_SOURCE]
- `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `VFS` (unsynced: `RAW` разрешён, zip/archive/download), `gl`, `GL`, `Engine`, `Platform`, `Game`, `CMD`, `CMDTYPE`, `LOG`, `Encoding`, `math`-расширения, `table.new`. [VERIFIED_SOURCE]
- `debug`: стандартная библиотека + `LuaDebugExtra` (`emulateKeyPress`, ...); в probe подтверждены `debug.traceback` и `debug.emulateKeyPress`. [VERIFIED_SOURCE] [VERIFIED_RUNTIME]
- `LuaSocket` — если включён `LuaSocketEnabled` (`InitLuaSocket`). [VERIFIED_SOURCE]
- `RmlUi` — через `InitializeRmlUi` (Sol2). [VERIFIED_SOURCE]

### Чего нет в LuaUI

- `LuaSyncedCtrl` в LuaUI отсутствует: `Spring.CreateUnit`, `Spring.SetUnitHealth`, `Spring.SetTeamResource` недоступны. При этом `Spring.GiveOrderToUnit` относится к `LuaUnsyncedCtrl` и в LuaUI доступна. [VERIFIED_SOURCE]
- `CallAsTeam`, `SendToUnsynced`, `SYNCED`, `Script.LuaRules`, `Script.LuaGaia` (`Script.LuaUI` — userdata). [VERIFIED_SOURCE]
- `require`, `package`; `loadlib` (stdlib не открывает `package`). [VERIFIED_SOURCE]
- `LuaInterCall` в UI даёт только `Script.LuaUI` (вызов собственных глобальных функций), но не другие контексты. [VERIFIED_SOURCE]

### Запрещённые call-in'ы LuaUI

`CLuaUI::HasCallIn` запрещает `DrawUnit`, `DrawFeature`, `DrawShield`, `DrawProjectile`, `DrawMaterial` (даже если глобальные функции определены, движок их не вызывает). [VERIFIED_SOURCE]

### Права и видимость

`UpdateTeams()` в `LuaUI`:

- `fullCtrl = (godMode == GODMODE_MAX_VAL)`;
- `ctrlTeam = fullCtrl ? ALL : (godMode == 0 && spectating ? NONE : myTeam)`;
- `fullRead = spectatingFullView`; `readTeam = fullRead ? ALL : myTeam`; `readAllyTeam = fullRead ? ALL : myAllyTeam`;
- `selectTeam = spectatingFullSelect ? ALL : myTeam`. [VERIFIED_SOURCE]

`userMode=true` у LuaUI означает, в частности, что `CLuaHandle::Save` не вызывает Lua-`Save` для UI (в `Save` при `GetUserMode()` происходит ранний возврат). В таблице Access Modes (`LuaREADME.txt`) `userMode` также указан как `true` для LuaUI и `false` для LuaRules/LuaGaia. [VERIFIED_SOURCE]

Для чтения вражеских юнитов `LuaSyncedRead` использует `readAllyTeam`/`fullRead`: при отсутствии полного обзора враг виден только в пределах LoS/radar (см. [synced-vs-unsynced.md](synced-vs-unsynced.md#права-доступа-и-видимость)). [VERIFIED_SOURCE]

## Widgets: базовый обработчик

### Загрузка

`cont/LuaUI/widgets.lua` — менеджер виджетов (аналог `gadgets.lua` для LuaUI):

- `WIDGET_DIRNAME = LUAUI_DIRNAME .. 'Widgets/'`, `CONFIG_FILENAME = LUAUI_DIRNAME .. 'Config/' .. Game.modShortName .. '.lua'`; [VERIFIED_SOURCE]
- `widgetHandler:Initialize()` вызывается в конце `widgets.lua`; [VERIFIED_SOURCE]
- загружает **raw** виджеты из `WIDGET_DIRNAME/*.lua` в режиме `VFS.RAW_ONLY` (`LoadWidget(wf, false)`), затем **zip** виджеты в `VFS.ZIP_ONLY` (`LoadWidget(wf, true)`); [VERIFIED_SOURCE]
- `autoUserWidgets = (Spring.GetConfigInt('LuaAutoEnableUserWidgets', 1) ~= 0)`; [VERIFIED_SOURCE]
- порядок сортировки виджетов: `layer` (меньше — раньше), `orderList[name]`, затем `name`; [VERIFIED_SOURCE]
- активность: `orderList[name]` (если >0 — активен, если 0 — выключен; если nil — активен при `info.enabled` и (`fromZip` или `autoUserWidgets`)). [VERIFIED_SOURCE]
- `LoadConfigData` читает конфиг через `loadfile(CONFIG_FILENAME)` (в LuaUI `loadfile` доступен) с окружением `{math={huge=math.huge}}`; `SaveConfigData` сохраняет `order` и `data` через `table.save`. [VERIFIED_SOURCE]

### `widget:GetInfo()`

В отличие от гаджета, **`GetInfo` для виджета обязателен**: если его нет, `LoadWidget` логирует `Failed to load ... (no GetInfo() call)` и не загружает виджет. [VERIFIED_SOURCE]

```lua
function widget:GetInfo()
  return {
    name    = "My Widget",
    desc    = "Описание",
    author  = "Author",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
    -- unsafe = true, -- при SAFEWRAP=1 отключает SafeWrap (не оборачивать call-in'ы в pcall)
    -- handler = true, -- даёт widget.widgetHandler = сырой widgetHandler
  }
end
```

Поля таблицы:

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | имя файла без расширения | Имя виджета; ключ для `orderList` и проверки дублей. | `name = "My Widget"` |
| `desc` | string | `""` | Описание для списка/подсказок. | `desc = "Оверлей ресурсов"` |
| `author` | string | `""` | Автор. | `author = "Author"` |
| `date` | string | не задано явно | Дата версии (конвенция). | `date = "2026"` |
| `license` | string | `""` | Лицензия. | `license = "GPL v2 or later"` |
| `layer` | number | `0` | Порядок отрисовки/вызова: меньше — раньше. | `layer = 0` |
| `enabled` | boolean | `false` | Включает виджет при отсутствии записи в `orderList` (для raw-виджетов также нужен `LuaAutoEnableUserWidgets`). | `enabled = true` |
| `handler` | boolean | не задано | Даёт сырой `widgetHandler`. | `handler = true` |
| `unsafe` | boolean | не задано | Отключает `SafeWrap` для call-in'ов (`SAFEWRAP = 1`). | `unsafe = true` |

- Поля по умолчанию: `name = basename`, `layer = 0`, `desc/author/license = ""`, `enabled = false`. [VERIFIED_SOURCE]
- `whInfo` — read-only proxy; [VERIFIED_SOURCE]
- `ValidateWidget`: `GetTooltip` требует `IsAbove`, `TweakGetTooltip` требует `TweakIsAbove`; [VERIFIED_SOURCE]
- дубликат имени среди активных виджетов отклоняется. [VERIFIED_SOURCE]

### Окружение виджета

`NewWidget` создаёт таблицу `widget`, копирует в неё `System` (включая `RmlUi`, `UnitDefs`, `gl`, `Spring`, стандартные библиотеки и т.д.) и добавляет:

```lua
widget._G = _G           -- настоящая глобальная таблица
widget.WG = self.WG      -- общая таблица виджетов
widget.widget = widget   -- self reference
widget.include = function(f) return include(f, widget) end
widget.widgetHandler = { ... }
```

[VERIFIED_SOURCE]

> В `NewWidget` есть строка `widget["SendToUnsynced"] = Spring.SendToUnsynced`. В `LuaUI` `Spring.SendToUnsynced` не регистрируется, поэтому фактически это поле равно `nil`; не используйте его для отправки данных в synced — используйте `Spring.SendLuaRulesMsg`/`Spring.SendLuaGaiaMsg`/`Spring.SendLuaUIMsg` или цепочку через unsynced LuaRules. [VERIFIED_SOURCE]

`widgetHandler`-обёртка предоставляет: `ForceLayout`, `RaiseWidget`, `LowerWidget`, `RemoveWidget`, `GetCommands`, `InTweakMode`, `GetViewSizes`, `GetHourTimer`, `IsMouseOwner`, `DisownMouse`, `UpdateCallIn`, `RemoveCallIn`, `AddAction`, `RemoveAction`, `AddSyncAction`, `RemoveSyncAction`, `AddLayoutCommand`, `RegisterGlobal`, `DeregisterGlobal`, `SetGlobal`, `ConfigLayoutHandler`. [VERIFIED_SOURCE]

### Безопасная обёртка (SafeWrap)

В базовом `widgets.lua` `SAFEWRAP = 1`, `SAFEDRAW = false`. При `InsertWidget` вызывается `SafeWrapWidget(widget)`:

- при `unsafe=true` обёртка не применяется и логируется `"loaded unsafe widget"`; [VERIFIED_SOURCE]
- каждый call-in виджета оборачивается в `SafeWrapFunc` (`pcall`); при ошибке виджет удаляется (`RemoveWidget`), ошибка и имя пишутся в лог; `Initialize` также оборачивается. [VERIFIED_SOURCE]
- `SAFEDRAW = false` означает, что `SafeWrapFuncGL` (сохранение/восстановление GL-атрибутов вокруг Draw-функций) сейчас не используется. [VERIFIED_SOURCE]

### Ввод и отрисовка

- `main.lua` принимает глобальные call-in'ы (`KeyPress`, `KeyRelease`, `TextInput`, `MousePress`, `MouseWheel`, `IsAbove`, `GetTooltip`, `DrawScreen` и др.) и передаёт их `widgetHandler`. [VERIFIED_SOURCE]
- `widgetHandler:KeyPress` проверяет TweakMode/actionHandler, затем перебирает `KeyPressList`; если виджет вернул `true`, обработка останавливается (consume input). Аналогично `KeyRelease`, `MousePress`, `MouseWheel`, `TextInput`. [VERIFIED_SOURCE]
- `MousePress` устанавливает `mouseOwner` на первый виджет, вернувший `true`; `MouseMove`/`MouseRelease` затем идут только этому владельцу до отпускания всех кнопок. [VERIFIED_SOURCE]
- `IsAbove`/`WidgetAt`: первый виджет в `IsAboveList`, вернувший `true`; `GetTooltip` перебирает `GetTooltipList` и берёт первый непустой ответ у виджета, у которого `IsAbove` истинно. [VERIFIED_SOURCE]
- **Отрисовка**: `DrawScreen`, `DrawGenesis`, `DrawWorld`, `DrawWorldPreUnit`, `DrawWorldShadow`, `DrawGround*`, `DrawScreenEffects`, `DrawScreenPost`, `DrawInMiniMap` обходят соответствующие списки в **обратном порядке** (`ripairs`); `DrawScreen` вызывается без аргументов (размеры вида сохранены в `xViewSize`/`yViewSize` после `SetViewSize`). [VERIFIED_SOURCE]
- Если `widget:IsAbove(x, y)` или `GetTooltip` есть, `ValidateWidget` требует второй метод; это проверяется при загрузке. [VERIFIED_SOURCE]

## RmlUi в LuaUI

`CLuaUI` вызывает `InitializeRmlUi()` → `RmlGui::InitializeLua(L)`: создаётся `sol::state_view` на том же `lua_State`, регистрируется глобальная таблица `RmlUi` (Sol2 bindings). Основные группы API (см. `inventory/lua-api.json` и `rts/Rml/SolLua/bind/`):

- глобальные: `RmlUi.CreateContext`, `RmlUi.RemoveContext`, `RmlUi.GetContext`, `RmlUi.LoadFontFace`, `RmlUi.RegiserEventType` (именно с опечаткой в исходнике), `RmlUi.AddTranslationString`, `RmlUi.ClearTranslations`, `RmlUi.SetMouseCursorAlias`, `RmlUi.SetDebugContext`, `RmlUi.ClearDocumentPathRequests`, `RmlUi.GetDocumentPathRequests`;
- `RmlUi.Context:*`: `LoadDocument`, `CreateDocument`, `UnloadDocument`, `UnloadAllDocuments`, `GetDocument`, `OpenDataModel`, `RemoveDataModel`, `Update`, `Render`, `AddEventListener`, `ProcessMouse*`, `ProcessKey*`, `ProcessTextInput`, `ActivateTheme`, `GetElementAtPoint` и др.;
- `RmlUi.Document:*`, `RmlUi.Element:*`, `RmlUi.ElementForm*`, `RmlUi.Event:*`, `RmlUi.Vector2i/Vector2f`. [VERIFIED_SOURCE]

Минимальный пример:

```lua
function widget:Initialize()
  if not RmlUi then return end
  local ctx = RmlUi.CreateContext("my_ctx")
  ctx:LoadDocument("LuaUI/Widgets/my_panel.rml")
  RmlUi.LoadFontFace("fonts/FreeSansBold.otf", true)
end
```

Полный учебник по RmlUi — в `doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md` (в репозитории движка); обратите внимание, что в исходном guide указано, что RmlUi доступен в LuaUI (анонсированное расширение на другие контексты в этой версии не реализовано: в `LuaIntro`/`LuaMenu` `RmlUi` отсутствует, по исходникам). [VERIFIED_SOURCE]

## Отличия Widget от Gadget

| Аспект | Gadget (`gadgets.lua`) | Widget (`widgets.lua`) |
|---|---|---|
| Контекст | `LuaRules`/`LuaGaia` (synced и/или unsynced части) | только `LuaUI` (unsynced) |
| `GetInfo` | необязателен (без него гаджет активен, если не выключен в `orderList`) | обязателен |
| Загрузка файлов | `VFSMODE` (`ZIP_ONLY` / `RAW_ONLY` в dev); один каталог `LuaRules/Gadgets` или `LuaGaia/Gadgets` | raw из `LuaUI/Widgets` (`RAW_ONLY`) + zip из `LuaUI/Widgets` (`ZIP_ONLY`) |
| Конфиг/порядок | `orderList` внутри handler (без файла) | `LuaUI/Config/<modShortName>.lua` (`order` + `data`), `GetConfigData`/`SetConfigData` |
| `enabled` по умолчанию | если `GetInfo` отсутствует — гаджет активен по умолчанию; иначе `orderList`/`enabled` | `enabled` в `GetInfo`; для raw-виджетов также `LuaAutoEnableUserWidgets` |
| SafeWrap | `SAFEWRAP = 0` (не применяется) | `SAFEWRAP = 1`, ошибка удаляет виджет |
| Shared table | `GG` (отдельная в каждом состоянии) | `WG` (только LuaUI) |
| `_G` | настоящая глобальная таблица контекста | настоящая глобальная таблица LuaUI |
| Отрисовка | через общие call-in'ы LuaRules unsynced (если подключена) | `Draw*` call-in'ы + `gl`/`RmlUi` |
| RmlUi | недоступен | доступен (`RmlUi`) |
| `Script.Lua*` | synced: `LuaRules`/`LuaGaia`; unsynced: `LuaRules`/`LuaGaia`/`LuaUI` | только `Script.LuaUI` |

[VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| **`DrawScreen` не вызывается** | Виджет не загружен, выключен, нет `GetInfo`, дубликат имени или `widgetHandler` не подключён. | Проверьте `GetInfo`, `orderList`/`enabled`, `LuaUI/main.lua` и лог. |
| **Виджет исчез после ошибки** | `SafeWrap` удаляет виджет при ошибке в call-in'е. | Ищите в логе `Error in <CallIn>()` и `Removed widget: <name>`. [VERIFIED_SOURCE] |
| **Попытка изменить симуляцию из LuaUI** | `LuaSyncedCtrl` недоступен. | Используйте `Spring.GiveOrder*`/`Spring.SendLuaRulesMsg`, для данных — RulesParams/чтение. |
| **`Spring.SendToUnsynced` не работает** | В LuaUI его нет; `widget.SendToUnsynced` фактически `nil`. | Используйте `Spring.SendLuaUIMsg`/`SendLuaRulesMsg` или unsynced-гаджет. |
| `attempt to call field 'CallAsTeam' (a nil value)` | В `LuaUI` нет `CallAsTeam`. | Выполняйте вызов из `LuaRules`/`LuaGaia`. |
| `GetTooltip` не работает / виджет не загружен | Есть `GetTooltip` без `IsAbove` (или наоборот). | Добавьте парный метод; см. `ValidateWidget`. |
| Виджет из raw-файла не включается | `enabled = false` или `LuaAutoEnableUserWidgets = 0`. | Установите `enabled = true` или включите авто-включение. |
| `RmlUi == nil` в LuaUI | RmlUi выключен или это не LuaUI-контекст. | Проверяйте `if not RmlUi then return end`; RmlUi есть только в `LuaUI`. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`CLuaUI` (`rts/Lua/LuaUI.cpp`).** `LUA_HANDLE_ORDER_UI = 2000`, `userMode=true`, unsynced. Entry выбирается по `CFileHandler::FileExists("luaui.lua", mode)`; режим — `GetDevMode() ? SPRING_VFS_RAW_FIRST : SPRING_VFS_MOD`. `UpdateTeams()` вызывается до загрузки API, затем `LuaLibs::OpenUnsynced`, `AddBasicCalls`, `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUnsyncedRead`, `LuaUICommand`, `UnitDefs`/`WeaponDefs`/`FeatureDefs`, `LuaInterCall::PushEntriesLuaUI`, `LuaScream`, `VFS`, `gl`/`GL`, `LuaDebugExtra`, `RmlUi` (через `InitializeRmlUi`), `LuaSocket` при `LuaSocketEnabled`. После загрузки кода `eventHandler.AddClient(this)` и обновление call-in'ов `WorldTooltip`, `MapDrawCmd`, `DrawBuildSquare`.

    **`HasCallIn`.** `CLuaUI::HasCallIn` возвращает `false` для `DrawUnit`, `DrawFeature`, `DrawShield`, `DrawProjectile`, `DrawMaterial`.

    **`widgets.lua`.** `GADGETS`-аналог: `WIDGET_DIRNAME`, `CONFIG_FILENAME`, `autoUserWidgets`; raw-виджеты загружаются в `VFS.RAW_ONLY`, zip — в `VFS.ZIP_ONLY`; сортировка по `layer`/`orderList`/`name`. `LoadWidget` требует `GetInfo`; `FinalizeWidget` создаёт read-only `whInfo`; `NewWidget` копирует `System` (включая `RmlUi`) и добавляет `WG`, `include`, `widgetHandler`. `SendToUnsynced = Spring.SendToUnsynced` даёт `nil`, так как в LuaUI этой функции нет. `SafeWrapWidget` (`SAFEWRAP=1`, `SAFEDRAW=false`) оборачивает call-in'ы в `pcall` и при ошибке вызывает `RemoveWidget`. `widgetHandler` обходит списки `KeyPressList`/`MousePressList`/`IsAboveList`/`Draw*List`; отрисовка — через `ripairs` (обратный порядок), `DrawScreen` без аргументов.

    **RmlUi/Sol2.** `CLuaUI::InitializeRmlUi` → `RmlGui::InitializeLua(L)` → `sol::state_view` на том же `lua_State`; `Rml::SolLua::Initialise` регистрирует таблицу `RmlUi` и биндинги (`Global.cpp`, `Context.cpp`, `Document.cpp`, `Element.cpp`, `Event.cpp`, `Vector.cpp`, `Convert.cpp`, `StyleSheet.cpp`). Документы загружаются через `VFSFileInterface` в режиме `SPRING_VFS_RAW_FIRST`. При выгрузке LuaUI вызывается `RmlGui::RemoveLua()` до `LUA_CLOSE`.

    **`setupdefs.lua`.** Чистый Lua базового контента: добавляет в `UnitDefs`/`WeaponDefs`/`FeatureDefs` вычисляемые поля и создаёт `UnitDefNames`/`WeaponDefNames`/`FeatureDefNames`.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Загрузка `LuaUI`: [LuaUI.cpp:73-170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73), [LuaREADME.txt:27-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L27), [LuaUI.cpp:73-75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L73), [LuaHandle.h:19-27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L19), [LuaUI.cpp:90-96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90), [LuaUI.cpp:99-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L99), [luaui.lua:14-53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/luaui.lua#L14), [LuaUI/main.lua:14-25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L14), [LuaUI/main.lua:70-180](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L70), [setupdefs.lua:15-67](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/setupdefs.lua#L15).
    - API: [LuaHandle.cpp:4514-4547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514), [LuaUI.cpp:126-127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L126), [LuaUI.cpp:147-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L147), [LuaUI.cpp:128-131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128), [LuaUI.cpp:267-281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L267), [LuaUI.cpp:116-145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L116), [LuaUI.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L132), [LuaDebugExtra.cpp:41-52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDebugExtra.cpp#L41), [LuaUI.cpp:152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152), [LuaUI.cpp:47-51](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L47), [LuaUnsyncedCtrl.cpp:248-254](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L248), [LuaUnsyncedCtrl.cpp:249-257](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L249), [LuaInterCall.cpp:147-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L147), [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaUI.cpp:223-244](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L223).
    - Права и видимость: [LuaUI.cpp:247-261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L247), [LuaHandle.cpp:2572-2577](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2572), [LuaHandle.h:364-366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L364), [LuaREADME.txt:27-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L27), [LuaSyncedRead.cpp:2443-2461](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2443), [LuaUtils.cpp:1877-1891](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp#L1877).
    - `widgets.lua` (источники: [widgets.lua](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua), [gadgets.lua](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua), [LuaUI.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp)): [widgets.lua:391-482](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L391), [widgets.lua:30-33](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L30), [widgets.lua:2246-2246](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L2246), [widgets.lua:338-356](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L338), [widgets.lua:332-333](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L332), [widgets.lua:358-374](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L358), [widgets.lua:458-473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L458), [widgets.lua:279-323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L279), [widgets.lua:453-456](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L453), [widgets.lua:578-603](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L578), [widgets.lua:596-603](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L596), [widgets.lua:606-614](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L606), [widgets.lua:432-437](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L432), [widgets.lua:485-565](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L485), [system.lua:16-105](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/system.lua#L16), [widgets.lua:492-492](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L492), [widgets.lua:505-564](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L505), [widgets.lua:686-694](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L686), [widgets.lua:620-704](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L620), [widgets.lua:620-643](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L620), [widgets.lua:40-40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L40), [widgets.lua:673-683](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L673), [LuaUI/main.lua:130-173](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L130), [LuaUI/main.lua:130-133](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/main.lua#L130), [widgets.lua:1456-1527](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1456), [widgets.lua:1553-1637](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553), [widgets.lua:1553-1618](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1553), [widgets.lua:1535-1550](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1535), [widgets.lua:1675-1695](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1675), [widgets.lua:1282-1427](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282), [widgets.lua:1019](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1019).
    - RmlUi: [RmlSolLua.cpp:54-74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/RmlSolLua.cpp#L54), [Global.cpp:142-330](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Global.cpp#L142), [getting-started-with-rmlui.md:25-29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L25), [LuaUI.cpp:152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152).
    - Пример и OpenGL: [LuaOpenGL.cpp:2988-3004](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2988), [LuaOpenGL.cpp:1565-1576](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1565), [LuaOpenGL.cpp:3143-3157](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L3143), [LuaSyncedRead.cpp:1831-1880](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1831), [LuaUnsyncedRead.cpp:2746](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L2746).

## Связанные материалы

- [synced-vs-unsynced.md](synced-vs-unsynced.md) — права, видимость и передача данных.
- [luarules.md](luarules.md) — synced-логика и гаджеты.
- [examples/widget-resource-overlay.lua](examples/widget-resource-overlay.lua) — пример оверлея ресурсов.
- [RmlUi руководство движка](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md) — углублённое руководство.
- [debugging-performance.md](debugging-performance.md) — отладка виджетов.

## Следующий шаг

Если вам нужны анимации и оружие юнитов, переходите к [Lua Unit Scripts](unit-scripts.md); для синхронизации с игровой логикой — к [synced-vs-unsynced.md](synced-vs-unsynced.md).
