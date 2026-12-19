# Клавиши, горячие клавиши и ввод

**Статус:** `VERIFIED_SOURCE` для API и `uikeys.txt`; примеры не запускались (`PARTIAL`).

## Клавиатура в LuaUI

| API | Сигнатура/назначение | Источник |
|---|---|---|
| `KeyPress` call-in | `KeyPress(keyCode, mods, isRepeat, label, unicode, scanCode, actions)`; `return true` останавливает цепочку | [`LuaHandle.cpp#L3426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3426) |
| `KeyRelease` call-in | `KeyRelease(keyCode, mods, label, unicode, scanCode, actions)` | [`LuaHandle.cpp#L3485`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3485) |
| `TextInput` / `TextEditing` | Текстовый ввод UTF-8 | [`LuaHandle.cpp#L3540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3540) |
| `Spring.GetKeyCode(keySym)` | Код клавиши по имени в нижнем регистре (`"u"`, `"space"`, `"f11"`) | [`LuaUnsyncedRead.cpp#L4461`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4461) |
| `Spring.GetKeyState(keyCode)` | Нажата ли клавиша | [`LuaUnsyncedRead.cpp#L4352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4352) |
| `Spring.GetModKeyState()` | `alt, ctrl, meta, shift` | [`LuaUnsyncedRead.cpp#L4366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4366) |
| `Spring.GetPressedKeys()` / `GetPressedScans()` | Таблицы `{[code]=true, ["name"]=true}` | [`LuaUnsyncedRead.cpp#L4384`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4384) |
| `Spring.GetKeySymbol(code)` / `GetScanSymbol(code)` | Имя клавиши/скана | [`LuaUnsyncedRead.cpp#L4474`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4474) |
| `Spring.GetKeyBindings(keyset1?, keyset2?)` | Массив `{command, extra, boundWith}` для всех или отфильтрованных привязок | [`LuaUnsyncedRead.cpp#L4522`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4522) |
| `Spring.GetActionHotKeys(action)` | Список горячих клавиш для действия | [`LuaUnsyncedRead.cpp#L4575`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4575) |
| `Spring.SendCommands({"bind ..."})` / `"unbind ..."` | Изменение привязок на лету | [`LuaUnsyncedCtrl.cpp#L508`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L508), [`doc/uikeys.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/uikeys.txt) |

`Spring.SetKeyBinding` в `2026.11.11` **отсутствует** (`UNSUPPORTED`; см. `inventory/lua-api.json`); используйте `bind`/`unbind` через `Spring.SendCommands` или `uikeys.txt`. `Spring.UnbindAll()` доступна как Lua-функция ([`LuaUnsyncedCtrl.cpp#L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L354)).

## `uikeys.txt` и команды привязок

Формат и команды описаны в [`doc/uikeys.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/uikeys.txt):

- `bind <keyset> <action>` — добавить действие; `unbind <keyset> <action>` — удалить конкретное; `unbindkeyset <keyset>`, `unbindaction <action>`, `unbindall`.
- Модификаторы: `Any`/`*`, `Alt`/`A`, `Ctrl`/`C`, `Meta`/`M`, `Shift`/`S`; пример `bind Ctrl+space firestate 0`. Клавиши без Shift указываются в не-shifted виде (`Shift+.`).
- Keychains: `bind a,b action` (последовательное нажатие с таймаутом `KeyChainTimeout`).
- `keysym <name> <keycode>`, `fakemeta <keysym>` / `fakemeta none`.
- Рантайм-команды: `/keyload`, `/keyreload`, `/keysave` (пишет `uikeys.tmp`), `/keysyms`, `/keycodes`, `/keyprint`, `/keydebug` ([`doc/uikeys.txt#L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/uikeys.txt#L125)).
- Команды можно вызывать из Lua: `Spring.SendCommands("bind f11 luaui selector")` — именно так legacy `widgets.lua` привязывает F11 к селектору и Ctrl+F11 к tweak-режиму ([`widgets.lua#L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L45)).

### Действия (`AddAction`) vs `KeyPress`

- `widget.widgetHandler:AddAction(cmd, func, data, types)` регистрирует обработчик для действия, привязанного к клавише или текстовой команде. `types`: `t` — текст, `p` — press, `R` — repeat, `r` — release; по умолчанию `"tpRr"` ([`actions.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L25), [`actions.lua#L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L59)).
- Сигнатура: `func(cmd, optLine, optWords, data, isRepeat, release, actions)`; `return true` останавливает обработку. В `KeyPress`-call-in `actionList` содержит `{command, extra, boundWith}` для нажатой клавиши ([`LuaHandle.cpp#L3440`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3440)).
- `KeyPress` в legacy `widgets.lua` сначала прогоняет `actionHandler:KeyAction`, затем `KeyPressList`; при `return true` цепочка останавливается ([`widgets.lua#L1456`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1456)).

```lua
function widget:Initialize()
    widget.widgetHandler:AddAction("my_toggle", function(cmd, line, words, data, isRepeat)
        if isRepeat then return true end
        WG.myEnabled = not WG.myEnabled
        Spring.Echo("my_toggle:", WG.myEnabled)
        return true
    end, nil, "p")
end

-- Привязка из Lua (аналог /bind):
Spring.SendCommands("bind Any+m my_toggle")
```

## Ввод в LuaMenu

`LuaMenuController` передаёт клавиатурные события в `luaInputReceiver` (`KeyPress`/`KeyRelease`) и `eventHandler` (`TextInput`/`TextEditing`) ([`LuaMenuController.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L137)); мышь обрабатывается общим `CMouseHandler`/`luaInputReceiver`. RmlUi в меню не инициализирован, поэтому весь ввод получает LuaMenu-код.

## Ввод в RmlUi (LuaUI)

RmlUi перехватывает мышь и клавиатуру раньше LuaUI; если элемент RmlUi обработал событие, виджет `KeyPress`/`MousePress` его не получит ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`GameInputReceiver.cpp#L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L40)). Для текстовых полей используйте `<input>`/`<textarea>` RML и `data-*`/события; для глобальных горячих клавиш — либо `KeyPress` в виджете (когда фокус не в RmlUi-поле), либо `bind` на команду, которая дергает действие через `AddAction` и/или `SendLuaUIMsg`.

## Модификаторы и `mods`

В call-in'ах `mods` — таблица `{alt, ctrl, meta, shift}`; `Spring.GetModKeyState()` возвращает те же 4 boolean. В RmlUi событиях `event.parameters` содержит `ctrl_key`, `shift_key`, `alt_key`, `meta_key` (0/1), `button`, `mouse_x`, `mouse_y` ([`Event.cpp#L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Event.cpp#L48)).

## Ссылки

- [../widgets/events-and-input.md](../widgets/events-and-input.md) · [camera.md](camera.md) · [drag-and-drop.md](drag-and-drop.md)
- [../configuration/commands.md](../configuration/commands.md) · [../configuration/commands-unsynced.md](../configuration/commands-unsynced.md)
- [`doc/uikeys.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/uikeys.txt) (`DOCUMENTED`)
