# Примеры UI

**Статус:** все примеры проверены только статически (`luac -p` для Lua; RML/RCSS — вручную по правилам RmlUi и исходникам движка). **В движке не запускались** (`PARTIAL`).

| Пример | Файлы | Назначение |
|---|---|---|
| [gl-hud/](gl-hud/README.md) | `widget.lua` | HUD на Lua OpenGL: ресурсы, время, выделение; совместим с legacy `widgets.lua` и `LuaHandler` |
| [rml-hud/](rml-hud/README.md) | `widget.lua`, `hud.rml`, `hud.rcss` | HUD на RmlUi: data model, обновление ресурсов/времени/выделения, кнопка сворачивания панели |
| [menu/](menu/README.md) | `main.lua` | Главное меню `LuaMenu` на OpenGL: кнопки, переключение языка, запуск игры, выход |

## Куда устанавливать

- `gl-hud/widget.lua` и `rml-hud/*` — в `LuaUI/Widgets/` вашей игры (при использовании базового `LuaHandler` или legacy `widgets.lua`; для legacy-менеджера `DrawScreen` вызывается без аргументов, поэтому пример сам вызывает `Spring.GetViewGeometry()`).
- `menu/main.lua` — как `LuaMenu/main.lua` в архиве меню (`--menu <archive>` или `DefaultLuaMenu` в `springsettings.cfg`), либо замените `LuaMenu/main.lua` для теста.

## Проверка синтаксиса

```bash
for f in docs/user-interface/examples/**/*.lua; do luac -p "$f"; done
```

RML должен быть well-formed XML; RCSS — корректные правила (в RmlUi нет браузерных стилей по умолчанию; alpha в `rgba()` — 0..255). См. [../rmlui.md](../rmlui.md).
