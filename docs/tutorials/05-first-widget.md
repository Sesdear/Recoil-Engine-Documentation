---
hide:
  - footer
---

# Урок 05. Первый виджет

**Результат:** вы напишете LuaUI-виджет `tutorial_hud.lua`, который рисует панель с ресурсами, временем и числом выделенных юнитов. Научитесь отличать менеджеры виджетов и перезагружать интерфейс командой `/luaui reload`.

Продолжайте работать с `minimal-game.sdd` из [урока 01](01-first-game.md).

??? info "Источники и проверка достоверности"

    **Статус:** сверено с `LuaUI.cpp`, `cont/LuaUI/widgets.lua`, `LuaHandler/handler.lua`, `LuaOpenGL.cpp`; **в движке не запускалось** (`PARTIAL`).

## Что это такое

**Виджет** — это Lua-скрипт в `LuaUI/Widgets/`, который работает в **unsynced**-окружении LuaUI. Он отвечает за то, что видит игрок: HUD, панели, подсказки, элементы управления камерой и другие визуальные элементы. Виджет не меняет состояние симуляции напрямую.

Виджеты, как и гаджеты, — соглашение менеджера из basecontent, а не отдельный тип объекта движка. Движок запускает точку входа `LuaUI/main.lua` (или `luaui.lua`), а менеджер загружает файлы из `LuaUI/Widgets/`.

## Зачем это нужно

Игроку нужно видеть ресурсы, время матча и выбранных юнитов. В простой RTS-игре можно быстро сделать панель через OpenGL-функции `gl.*`, не подключая RmlUi.

Виджет удобно использовать для:

- HUD с ресурсами, таймером и выделением;
- отладочных подсказок и счётчиков;
- панелей команд и собственных кнопок;
- визуальных эффектов, не влияющих на симуляцию.

## Как это работает

1. Движок запускает `LuaUI/main.lua`; в шаблоне `minimal-game` этот файл подключает универсальный `LuaHandler/handler.lua` из basecontent.
2. Менеджер сканирует `LuaUI/Widgets/*.lua`, вызывает `widget:GetInfo()` и загружает включённые виджеты.
3. Движок вызывает call-in'ы `Initialize`, `DrawScreen`, `Update`, `MousePress`, `Shutdown` и другие.
4. В `DrawScreen` виджет рисует интерфейс через `gl.*` или RmlUi. В `Initialize` можно загрузить шрифт.
5. `/luaui reload` перезагружает весь LuaUI: старые виджеты получают `Shutdown`, затем создаются заново.

### Два менеджера виджетов

| Менеджер | Точка входа | Особенности |
|---|---|---|
| Legacy `cont/LuaUI/widgets.lua` | `cont/luaui.lua` → `LuaUI/main.lua` | Поля `GetInfo()`, ограниченный `widget.widgetHandler`; `DrawScreen` вызывается **без аргументов** |
| `LuaHandler/handler.lua` из basecontent | например, `LuaUI/main.lua` шаблона `minimal-game` | rev1/rev2 API; call-in'ы пробрасываются как есть, поэтому `DrawScreen` получает `(viewSizeX, viewSizeY)` |

Чтобы виджет работал в обоих случаях, берите размеры экрана через `Spring.GetViewGeometry()` (или `widgetHandler:GetViewSizes()`), а не полагайтесь только на аргументы `DrawScreen`.

??? note "Внутреннее устройство движка (C++)"
    - [`widgets.lua` L1282](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L1282) — legacy-менеджер вызывает `DrawScreen` без аргументов.
    - [`specialCallinHandlers.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/specialCallinHandlers.lua) и [`handler.lua` L988](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L988) — в `LuaHandler` `DrawScreen` получает `(viewSizeX, viewSizeY)`.
    - [`UnsyncedGameCommands.cpp` L2945](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945) — обработка `/luaui reload`.
    - [`Game.cpp` L1618](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1618) — при `HideInterface` (F5) движок не вызывает LuaUI `DrawScreen`.
    - [`LuaFonts.cpp` L95](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaFonts.cpp#L95) — ограничение вызовов шрифтовых/GL-функций вне Draw-callin'а.
    - [`widgets.lua` L630](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L630) — safe-wrap удаляет виджет при ошибке в call-in.

## Практическая реализация

1. Создайте файл `LuaUI/Widgets/tutorial_hud.lua` с кодом из раздела [«Пример кода»](#пример-кода).
2. Запустите игру с `minimal-game` (в шаблоне уже есть `LuaUI/main.lua`, подключающий `LuaHandler`).
3. Найдите в `infolog.txt` строку загрузки `Tutorial HUD`.
4. Убедитесь, что в верхнем левом углу появилась панель с металлом, энергией, временем и числом выделенных юнитов.
5. Измените текст или цвет и выполните `/luaui reload` — интерфейс перезагрузится без перезапуска матча.

### Как проверить без движка

```bash
luac -p LuaUI/Widgets/tutorial_hud.lua
```

### Ожидаемый результат

- `Tutorial HUD` есть в списке загруженных виджетов, панель видна вверху слева.
- При F5 (`HideInterface`) панель скрывается: движок не вызывает `DrawScreen`, а при `Spring.IsGUIHidden()` виджет тоже выходит сразу.
- `Shutdown` удаляет шрифт; при `/luaui reload` старый виджет выгружается и создаётся заново.

## Пример кода

### `LuaUI/Widgets/tutorial_hud.lua`

```lua
-- LuaUI/Widgets/tutorial_hud.lua
function widget:GetInfo()
    return {
        name    = "Tutorial HUD",
        desc    = "Простой HUD: ресурсы, время, число выделенных",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

local font

function widget:Initialize()
    -- LoadFont можно вызывать вне Draw; рисовать шрифтом — только в DrawScreen
    font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
end

function widget:Shutdown()
    if font then
        gl.DeleteFont(font)
        font = nil
    end
end

function widget:DrawScreen()
    if Spring.IsGUIHidden() then
        return
    end
    local vsx, vsy = Spring.GetViewGeometry()
    local team = Spring.GetMyTeamID()
    local metal, mMax = Spring.GetTeamResources(team, "metal")
    local energy, eMax = Spring.GetTeamResources(team, "energy")
    local selected = #Spring.GetSelectedUnits()
    local seconds = math.floor(Spring.GetGameSeconds() or 0)

    gl.Color(0.05, 0.07, 0.11, 0.8)
    gl.Rect(10, vsy - 52, 430, vsy - 10)
    gl.Color(0.25, 0.65, 1.0, 1.0)
    gl.Rect(10, vsy - 52, 14, vsy - 10)

    if not font then
        font = gl.LoadFont("fonts/FreeSansBold.otf", 14, 2, 15.0)
    end
    font:Begin()
    font:SetTextColor({ 1, 1, 1, 1 })
    font:Print(string.format("M %.0f/%.0f  E %.0f/%.0f  t %ds  sel %d",
        metal or 0, mMax or 0, energy or 0, eMax or 0, seconds, selected),
        22, vsy - 31, 14, "v")
    font:End()
end
```

### Как устроен код

- `GetInfo()` описывает виджет и включает его (`enabled = true`). Legacy-менеджер требует функцию `GetInfo`, иначе выводит `Failed to load ... (no GetInfo() call)`.
- `Initialize` один раз загружает шрифт. `LoadFont` можно вызывать вне `DrawScreen`; рисовать шрифтом можно только в `DrawScreen`.
- `DrawScreen` проверяет `Spring.IsGUIHidden()` и сразу выходит, если интерфейс скрыт. Размеры окна берутся через `Spring.GetViewGeometry()`, поэтому виджет не зависит от того, передаёт ли менеджер аргументы `DrawScreen`.
- В верхнем левом углу рисуется полупрозрачная полоса и акцентная линия, затем строка `M ... E ... t ... sel ...`.
- `Shutdown` освобождает шрифт через `gl.DeleteFont`, чтобы при перезагрузке не оставалось утечек.

## Описание параметров

### Поля `GetInfo()`

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | имя файла | Имя виджета в логах и списке | `"Tutorial HUD"` |
| `desc` | string | — | Описание назначения | `"Простой HUD: ..."` |
| `author` | string | — | Автор | `"Me"` |
| `date` | string | — | Дата или версия | `"2026"` |
| `license` | string | — | Лицензия | `"GPL-3.0-or-later"` |
| `layer` | number | — | Порядок отрисовки относительно других виджетов | `0` |
| `enabled` | bool | — | Загружать виджет | `true` |

### Используемые функции

| Функция | Параметры примера | Назначение |
|---|---|---|
| `gl.LoadFont` | `"fonts/FreeSansBold.otf", 14, 2, 15.0` | Загружает шрифт для `font:Print` |
| `Spring.GetViewGeometry()` | — | Возвращает размеры области вывода `vsx, vsy` |
| `Spring.GetTeamResources(team, kind)` | `team`, `"metal"` / `"energy"` | Текущее количество и лимит ресурса |
| `Spring.GetGameSeconds()` | — | Время матча в секундах |
| `Spring.GetSelectedUnits()` | — | Массив ID выделенных юнитов |
| `gl.Rect`, `gl.Color` | координаты и RGBA | Рисование прямоугольников и выбор цвета |
| `gl.DeleteFont(font)` | handle шрифта | Освобождение шрифта в `Shutdown` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Failed to load ... (no GetInfo() call)` | нет функции `widget:GetInfo` | определите `widget:GetInfo`; legacy-менеджер её требует |
| HUD не рисуется | вызов `gl.*` вне Draw-callin'а | перенесите `gl.Text`/`gl.Rect` в `DrawScreen` |
| Ошибка `widgetHandler:GetViewSizes` | неверный менеджер или метод недоступен | используйте `Spring.GetViewGeometry()` |
| Шрифт не найден | путь `fonts/FreeSansBold.otf` отсутствует в вашей сборке | проверьте наличие файла или положите свой шрифт и укажите путь |
| Виджет удалён после ошибки | safe-wrap удаляет виджет при ошибке в call-in | найдите в `infolog.txt` строку `Error in DrawScreen(): ... Removed widget` |

## Технические подробности

??? info "Источники и проверка достоверности"
    - Сверено с `LuaUI.cpp`, `cont/LuaUI/widgets.lua`, `LuaHandler/handler.lua`, `LuaOpenGL.cpp`.
    - Запуск в движке не выполнялся (`PARTIAL`).
    - Дополнительно: [LuaUI и Widgets](../lua/luaui.md), [RmlUi](../user-interface/rmlui.md).

## Связанные материалы

- [Виджеты](../widgets/index.md)
- [Жизненный цикл виджета](../widgets/lifecycle.md)
- [События и ввод](../widgets/events-and-input.md)
- [Рисование в HUD](../widgets/drawing.md)
- [HUD](../user-interface/hud.md)
- [RmlUi — альтернативный HUD](../user-interface/rmlui.md)

## Следующий шаг

Добавьте к интерфейсу список выделенных юнитов и панель команд: переходите к [уроку 06 «HUD и панель команд»](06-hud-and-commands.md).

<div class="lesson-nav" markdown>

[← Первый гаджет](04-first-gadget.md){ .md-button }

[Далее: HUD и команды →](06-hud-and-commands.md){ .md-button .md-button--primary .lesson-next }

</div>
