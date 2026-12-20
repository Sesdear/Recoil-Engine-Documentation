# rml-hud — HUD на RmlUi

??? info "Источники и проверка достоверности"

    **Статус:** статическая проверка (`luac -p`); RML — well-formed XML; RCSS — по правилам RmlUi и исходникам движка. **В движке не запускался** (`PARTIAL`).

## Файлы

| Файл | Назначение |
|---|---|
| `widget.lua` | Виджет `Example Rml HUD`: модель `example_hud_model`, обновление ресурсов/времени/выделения, метод `TogglePanel` |
| `hud.rml` | Документ RML: панель, строки ресурсов, кнопка `Toggle` (`onclick="widget:TogglePanel()"`) |
| `hud.rcss` | Стили: позиционирование, цвета, flex-строки; явные `display` для элементов |

## Установка

Скопируйте файлы в `LuaUI/Widgets/` игры:

```text
LuaUI/Widgets/rml_hud_example.lua
LuaUI/Widgets/rml_hud.rml
LuaUI/Widgets/rml_hud.rcss
```

Пути в `widget.lua` (`luaui/widgets/rml_hud.rml`) и в `hud.rml` (`href="rml_hud.rcss"`) разрешаются через VFS; если вы положили файлы в другое место, поправьте путь `LoadDocument` и `href`. Контекст `shared` создаётся автоматически, если его нет.

## Требования

- `RmlUi` доступен только в `LuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)). Если `RmlUi == nil`, файл виджета завершается с `return false` (тихий отказ без ошибки загрузки).
- `widget:Initialize` сохраняет handle модели в `widget.dm` — это обязательно для работы data model ([`getting-started-with-rmlui.md#L367`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/getting-started-with-rmlui.md#L367)).
- В `Shutdown` вызываются `RemoveDataModel` и `doc:Close()`.

## Ожидаемый результат

В левом верхнем углу — панель с металлом/энергией/временем/числом выделенных; кнопка `Toggle` скрывает/показывает строки через `data-if="expanded"`. Клики по кнопке поглощаются RmlUi и не доходят до мира ([`MouseHandler.cpp#L343`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MouseHandler.cpp#L343)).

## Возможные проблемы

- `Failed to load luaui/widgets/rml_hud.rml` — проверьте путь и `VFS` (RmlUi читает через `VFSFileInterface` в режиме `RAW_FIRST`: файлы игры в архиве и loose-файлы доступны, см. [`RmlUi_VFSFileInterface.cpp#L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rml/Backends/RmlUi_VFSFileInterface.cpp#L22)).
- Панель не видна — проверьте, что в RCSS заданы `display`/размеры/цвета (браузерных стилей нет), и что `document:Show()` вызван.
- Панель не обновляется — убедитесь, что меняются поля `dm.*` (строковые ключи) и что handle модели (`widget.dm`) сохранён.
- RmlUi-события используют оконные координаты (сверху вниз), а LuaUI — GL-координаты; не смешивайте их в одном обработчике.
