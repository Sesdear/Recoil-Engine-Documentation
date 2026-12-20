# Клавиши, горячие клавиши и ввод

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для API и `uikeys.txt`; примеры не запускались (`PARTIAL`).

Страница описывает ввод в `LuaUI` и `LuaMenu`: клавиатурные call-in'ы, действия `AddAction`, систему привязок `uikeys.txt`, чтение состояния клавиш и модификаторов, а также особенности ввода в RmlUi.

## Клавиатура в LuaUI

Все перечисленные API доступны в unsynced-окружениях (LuaUI, unsynced LuaRules, LuaMenu); в synced-контексте их нет.

| API | Сигнатура/назначение | Источник |
|---|---|---|
| `KeyPress` call-in | `KeyPress(keyCode, mods, isRepeat, label, unicode, scanCode, actions)`; `return true` останавливает цепочку; `unicode` устарел (всегда `0`) | [`LuaHandle.cpp#L3426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3426) |
| `KeyRelease` call-in | `KeyRelease(keyCode, mods, label, unicode, scanCode, actions)` | [`LuaHandle.cpp#L3485`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3485) |
| `TextInput` / `TextEditing` | Текстовый ввод UTF-8 | [`LuaHandle.cpp#L3540`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3540) |
| `Spring.GetKeyCode(keySym)` | Код клавиши по имени в нижнем регистре (`"u"`, `"space"`, `"f11"`, `"escape"`) | [`LuaUnsyncedRead.cpp#L4461`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4461) |
| `Spring.GetKeyState(keyCode)` | Нажата ли клавиша | [`LuaUnsyncedRead.cpp#L4352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4352) |
| `Spring.GetModKeyState()` | `alt, ctrl, meta, shift` | [`LuaUnsyncedRead.cpp#L4366`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4366) |
| `Spring.GetPressedKeys()` / `GetPressedScans()` | Таблицы `{[code]=true, ["name"]=true}` | [`LuaUnsyncedRead.cpp#L4384`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4384) |
| `Spring.GetKeySymbol(code)` / `GetScanSymbol(code)` | Имя клавиши/скана (два значения: алиас и имя по умолчанию) | [`LuaUnsyncedRead.cpp#L4474`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4474) |
| `Spring.GetKeyBindings(keyset1?, keyset2?)` | Массив `{command, extra, boundWith}` для всех или отфильтрованных привязок | [`LuaUnsyncedRead.cpp#L4522`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4522) |
| `Spring.GetActionHotKeys(action)` | Список горячих клавиш для действия | [`LuaUnsyncedRead.cpp#L4575`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4575) |
| `Spring.SendCommands({"bind ..."})` / `"unbind ..."` | Изменение привязок на лету (можно строкой или таблицей строк) | [`LuaUnsyncedCtrl.cpp#L519`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L519), [`doc/uikeys.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/uikeys.txt) |

`Spring.SetKeyBinding` в `2026.11.11` **отсутствует** (`UNSUPPORTED`; см. `inventory/lua-api.json`). Используйте `bind`/`unbind` через `Spring.SendCommands` или `uikeys.txt`. `Spring.UnbindAll()` доступна как Lua-функция ([`LuaUnsyncedCtrl.cpp#L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L354)).

## `uikeys.txt` и команды привязок

Формат и команды описаны в [`doc/uikeys.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/uikeys.txt):

- `bind <keyset> <action>` — добавить действие; `unbind <keyset> <action>` — удалить конкретное; `unbindkeyset <keyset>`, `unbindaction <action>`, `unbindall`.
- Модификаторы: `Any`/`*`, `Alt`/`A`, `Ctrl`/`C`, `Meta`/`M`, `Shift`/`S`; пример `bind Ctrl+space firestate 0`. Клавиши без Shift указываются в не-shifted виде (`Shift+.`).
- Keychains: `bind a,b action` (последовательное нажатие с таймаутом).
- `keysym <name> <keycode>`, `fakemeta <keysym>` / `fakemeta none`.
- Рантайм-команды: `/keyload`, `/keyreload`, `/keysave` (пишет `uikeys.tmp`), `/keysyms`, `/keycodes`, `/keyprint`, `/keydebug`.
- Команды можно вызывать из Lua: `Spring.SendCommands("bind f11 luaui selector")` — именно так legacy `widgets.lua` привязывает F11 к селектору и Ctrl+F11 к tweak-режиму ([`widgets.lua#L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L45)).

## Действия (`AddAction`) vs `KeyPress`

- `widget.widgetHandler:AddAction(cmd, func, data, types)` регистрирует обработчик для действия, привязанного к клавише или текстовой команде. `types` — строка из `t` (текст), `p` (press), `R` (repeat), `r` (release); значение по умолчанию `"tpRr"` ([`actions.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L25), [`actions.lua#L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L59)). Вызывайте `AddAction` внутри `widget:Initialize()`.
- Сигнатура: `func(cmd, optLine, optWords, data, isRepeat, release, actions)`; `return true` останавливает обработку. В `KeyPress`-call-in `actionList` содержит `{command, extra, boundWith}` для нажатой клавиши ([`LuaHandle.cpp#L3440`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3440)).
- `KeyPress` в legacy `widgets.lua` сначала прогоняет `actionHandler:KeyAction`, затем `KeyPressList`; при `return true` цепочка останавливается ([`widgets.lua#L1456`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1456)).
- Для одиночного нажатия без повторов укажите `types = "p"` или проверяйте `isRepeat`.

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

`LuaMenuController` передаёт клавиатурные события в `luaInputReceiver` (`KeyPress`/`KeyRelease`) и `eventHandler` (`TextInput`/`TextEditing`) ([`LuaMenuController.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L137)); мышь обрабатывается общим `CMouseHandler`/`luaInputReceiver`. RmlUi в меню не инициализирован, поэтому весь ввод получает LuaMenu-код. Координаты мыши в LuaMenu, как и в LuaUI, приходят в GL-системе (снизу вверх).

## Ввод в RmlUi (LuaUI)

RmlUi перехватывает мышь и клавиатуру раньше LuaUI; если элемент RmlUi обработал событие, виджет `KeyPress`/`MousePress` его не получит ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343), [`GameInputReceiver.cpp#L40`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L40)).

Для текстовых полей используйте `<input>`/`<textarea>` RML и `data-*`/события. Для глобальных горячих клавиш используйте `KeyPress` в виджете (когда фокус не в RmlUi-поле) либо `bind` на команду, запускающую действие через `AddAction` и/или `SendLuaUIMsg`.

**События RmlUi** приходят в оконных координатах (SDL, начало сверху), а не в GL-координатах LuaUI. В inline-обработчиках и `AddEventListener` доступен `event` с полями `parameters.button`, `mouse_x`, `mouse_y`, `ctrl_key`, `shift_key`, `alt_key`, `meta_key` (0/1) ([`Event.cpp#L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/SolLua/bind/Event.cpp#L48)).

## Модификаторы и `mods`

В call-in'ах `mods` — таблица `{alt, ctrl, meta, shift}`; `Spring.GetModKeyState()` возвращает те же 4 boolean.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `KeyPress` не вызывается | Виджет не определил `KeyPress`, или RmlUi поглотил ввод | Проверьте имя функции и фокус RmlUi; для глобальных клавиш используйте `AddAction` + `bind` |
| Клавиша обрабатывается дважды/многократно | Не проверяется `isRepeat` | Игнорируйте повторы: `if isRepeat then return false end` или `types = "p"` |
| `Spring.GetKeyCode("F11")` возвращает не тот код | Имя чувствительно к регистру; используйте нижний регистр | Вызывайте `Spring.GetKeyCode("f11")`; проверяйте `Spring.GetKeySymbol(code)` |
| `AddAction` падает с ошибкой про `Initialize` | Регистрация выполнена до `widget.whInfo` | Перенесите `AddAction` в `widget:Initialize()` |
| `Spring.SendCommands("bind ...")` ничего не делает | Команда не разрешена/вызвана вне игры или неверный синтаксис keyset | Проверьте `doc/uikeys.txt`, логи и `Spring.GetKeyBindings()`; помните, что `SetKeyBinding` отсутствует |
| Действие не срабатывает после `bind` | Действие не зарегистрировано через `AddAction` или неверный `types` | Убедитесь, что `AddAction(cmd, ...)` вызван с тем же именем `cmd`, и что `types` включает `p` |
| В RmlUi координаты клика не совпадают с LuaUI | RmlUi использует оконные координаты сверху, LuaUI — GL-координаты снизу | Преобразуйте координаты только при необходимости; не смешивайте системы в одном обработчике |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaHandle::KeyPress` передаёт в Lua `keyCode = SDL21_keysyms(keyCode)`, таблицу `mods` из `KeyInput::GetKeyModState`, `isRepeat`, `label` из `CKeySet::GetString(true)`, `unicode=0`, `scanCode` и (в игре) `actionList` из `game->GetLastActionList()` ([`LuaHandle.cpp#L3426`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3426)).
    - `CGameInputReceiver::KeyPressed` проверяет `RmlGui::ProcessKeyPressed`, затем `gameTextInput.ConsumePressedKey`, затем `luaInputReceiver->KeyPressed`, затем остальные `CInputReceiver` ([`GameInputReceiver.cpp#L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameInputReceiver.cpp#L27)).
    - `LuaUnsyncedRead::GetKeyBindings` разбирает `keySet1`/`keySet2` через `CKeySet`/`CKeyChain` и возвращает массив таблиц `{command, extra, boundWith}` ([`LuaUnsyncedRead.cpp#L4522`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L4522)).
    - `LuaUnsyncedCtrl::SendCommands` принимает таблицу строк или вариативные строковые аргументы, добавляет префикс `@@` и вызывает `guihandler->RunCustomCommands` ([`LuaUnsyncedCtrl.cpp#L519`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L519)).
    - `actions.lua` `AddAction` проверяет `widget.whInfo`, затем `ParseTypes` (по умолчанию `"tpRr"`) и вставляет обработчик в `textActions`/`keyPressActions`/`keyRepeatActions`/`keyReleaseActions` с сортировкой по `layer` ([`actions.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L25), [`actions.lua#L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/actions.lua#L59)).
    - `LuaMenuController` перенаправляет `KeyPressed`/`KeyReleased` в `luaInputReceiver`, `TextInput`/`TextEditing` — в `eventHandler` ([`LuaMenuController.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L137)).

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE`: API ввода и `uikeys.txt` сверены с исходниками и `doc/uikeys.txt` на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - `PARTIAL`: примеры не запускались в движке; фактическое поведение привязок зависит от `springsettings.cfg` и `uikeys.txt`.
    - [`doc/uikeys.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/uikeys.txt), [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) (`DOCUMENTED`).

## Связанные материалы

- [Обзор UI](index.md) · [RmlUi](rmlui.md) · [События и ввод виджетов](../widgets/events-and-input.md)
- [Панель команд](command-panel.md) · [Камера](camera.md) · [Drag-and-drop](drag-and-drop.md)
- [Урок 05. Первый виджет](../tutorials/05-first-widget.md) · [Урок 06. HUD и панель команд](../tutorials/06-hud-and-commands.md)
- [Команды движка](../configuration/commands.md)

## Следующий шаг

Изучите [панель команд](command-panel.md) и [камеру](camera.md), чтобы использовать ввод в игровых действиях.

<div class="lesson-nav" markdown>

[← Обзор UI](index.md){ .md-button }

[Далее: Камера →](camera.md){ .md-button .md-button--primary .lesson-next }

</div>
