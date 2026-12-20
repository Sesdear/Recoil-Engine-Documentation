# Примеры UI

??? info "Источники и проверка достоверности"

    **Статус:** все примеры проверены только статически (`luac -p` для Lua; RML/RCSS — вручную по правилам RmlUi и исходникам движка). **В движке не запускались** (`PARTIAL`).

| Пример | Файлы | Назначение |
|---|---|---|
| [gl-hud/](gl-hud/README.md) | `widget.lua` | HUD на Lua OpenGL: ресурсы, время, выделение; совместим с legacy `widgets.lua` и `LuaHandler` |
| [rml-hud/](rml-hud/README.md) | `widget.lua`, `hud.rml`, `hud.rcss` | HUD на RmlUi: data model, обновление ресурсов/времени/выделения, кнопка сворачивания панели |
| [menu/](menu/README.md) | `main.lua` | Главное меню `LuaMenu` на OpenGL: кнопки, переключение языка, запуск игры через `script.txt`, выход |

## Куда устанавливать

- `gl-hud/widget.lua` и `rml-hud/*` — в `LuaUI/Widgets/` вашей игры (при использовании базового `LuaHandler` или legacy `widgets.lua`). Для legacy-менеджера `DrawScreen` вызывается без аргументов, поэтому `gl-hud` сам вызывает `Spring.GetViewGeometry()`. Файлы RmlUi требуют `RmlUi` (доступен только в `LuaUI`).
- `menu/main.lua` — как `LuaMenu/main.lua` в архиве меню (`--menu <archive>` или `DefaultLuaMenu` в `springsettings.cfg`), либо замените `LuaMenu/main.lua` для теста.

## Проверка синтаксиса

```bash
for f in docs/user-interface/examples/**/*.lua; do luac -p "$f"; done
```

RML должен быть well-formed XML; RCSS — корректные правила (в RmlUi нет браузерных стилей по умолчанию; alpha в `rgba()` — 0..255). См. [../rmlui.md](../rmlui.md).

## Общие замечания

- Кнопки `gl-hud` рисуются в GL-координатах (начало в левом нижнем углу); координаты событий LuaUI совпадают с ними.
- `rml-hud` использует контекст `shared`, data model `example_hud_model`; handle модели сохраняется в `widget.dm`.
- `menu/main.lua` формирует `script.txt` и передаёт его в `Spring.Start("", script)`, поскольку в `2026.11.11` аргументы командной строки в `Spring.Start` игнорируются.
