# Lua в Recoil Engine: учебный курс и справочник

Начните с двух действий: напечатайте сообщение из гаджета и покажите надпись через виджет. Первое правило действует в игре, второе рисуется у отдельного игрока. [Оба файла и проверка](#пример-кода) находятся на этой странице.

Этот раздел объясняет, зачем в Recoil нужен Lua, как устроены Lua-контексты выполнения и как написать первый работающий гаджет или виджет. Здесь же собраны учебный курс по языку, описание synced/unsynced-механики, ограничений и внутреннего устройства движка для версии **2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

Материал ориентирован на разработчиков игр, виджетов, гаджетов, unit-скриптов и меню. Для старта достаточно базовых знаний Lua; C++-подробности спрятаны в закрытых блоках и не нужны для написания игровой логики.

## Что это такое

Lua в Recoil — встроенный язык сценариев. На нём пишут:

- **игровые правила** — гаджеты в `LuaRules` (например, подсчёт созданных юнитов, экономика, специальные режимы);
- **интерфейс игрока** — виджеты в `LuaUI` (HUD, панели, оверлеи, элементы на RmlUi);
- **анимации и оружие юнитов** — Lua unit scripts, которые заменяют старые COB-скрипты;
- **экран загрузки и главное меню** — `LuaIntro` и `LuaMenu`;
- **нейтральные объекты карты** — `LuaGaia`.

Движок использует модифицированный **Lua 5.1** (не Lua 5.4): числа — 32-битный `float`, нет `goto`, `//`, `table.unpack` и битовых операторов языка. Подробнее об отличиях — в [implementation.md](implementation.md) и [limitations.md](limitations.md).

## Зачем это нужно

Представьте RTS-матч. Вам нужно:

1. Посчитать, сколько юнитов построила каждая команда, и показать это в интерфейсе.
2. Отрисовать металл и энергию локального игрока в углу экрана.
3. Заставить башню поворачивать ствол к цели и воспроизводить анимацию выстрела.

Первые две задачи решаются разными контекстами: подсчёт юнитов влияет на игровую логику и должен быть одинаковым на всех клиентах, а оверлей ресурсов — локальная картинка на конкретном компьютере. Третья задача выполняется unit-скриптом внутри симуляции. **Lua-контексты разделяют эти обязанности**, чтобы интерфейс не мог случайно изменить симуляцию, а игровая логика не зависела от локальной отрисовки.

## Как устроены контексты

Каждый контекст — это отдельное состояние Lua (`lua_State`) со своей глобальной таблицей `_G`, своими таблицами `Spring`, `Script`, `VFS` и своим набором разрешённых функций. Состояния не делят глобальные переменные: `GG` в synced `LuaRules` и `GG` в unsynced `LuaRules` — разные таблицы.

```mermaid
flowchart TB
    subgraph Synced["Synced simulation"]
        LR_S["LuaRules main.lua (synced)"]
        LG_S["LuaGaia main.lua (synced)"]
        US["Lua Unit Scripts (внутри LuaRules/LuaGaia synced)"]
    end
    subgraph Unsynced["Unsynced client"]
        LR_U["LuaRules draw.lua (unsynced)"]
        LG_U["LuaGaia draw.lua (unsynced)"]
        UI["LuaUI: luaui.lua или LuaUI/main.lua"]
        MENU["LuaMenu: LuaMenu/main.lua"]
        INTRO["LuaIntro: LuaIntro/main.lua"]
        RML["RmlUi/Sol2 (внутри LuaUI)"]
    end
    LR_S <-->|"SendToUnsynced / RecvFromSynced"| LR_U
    LR_S -.->|"SYNCED proxy (копия)"| LR_U
    LG_S <-->|"SendToUnsynced / RecvFromSynced"| LG_U
    LG_S -.->|"SYNCED proxy (копия)"| LG_U
    UI --> RML
    UI -->|"Script.LuaUI (свой вызов)"| UI
    LR_U -->|"Script.LuaUI"| UI
    LG_U -->|"Script.LuaUI"| UI
    UI -->|"Spring.SendLuaRulesMsg"| LR_S
    UI -->|"Spring.SendLuaGaiaMsg"| LG_S
```

Краткая карта контекстов:

| Контекст | Где выполняется | Файлы входа | Назначение | Особенности |
|---|---|---|---|---|
| `LuaRules` | synced + unsynced | `LuaRules/main.lua`, `LuaRules/draw.lua` | Игровые правила, гаджеты | Полный доступ к симуляции в synced; в unsynced — отрисовка и локальные задачи. Оба файла обязательны. |
| `LuaGaia` | synced + unsynced | `LuaGaia/main.lua`, `LuaGaia/draw.lua` | Нейтральные объекты Gaia-команды | Загружается, только если файлы лежат в архиве карты; нет `Spring.UnitRendering`/`FeatureRendering`. |
| `LuaUI` | unsynced | `luaui.lua` или `LuaUI/main.lua` | Игровой интерфейс, виджеты, RmlUi | Нет `LuaSyncedCtrl`, `CallAsTeam`, `SYNCED`, `require`; права зависят от команд/наблюдения. |
| `LuaMenu` | unsynced | `LuaMenu/main.lua` | Главное меню и лобби | Вручную урезанный API; нет `UnitDefs`, `RmlUi`, `Script.LuaUI`. |
| `LuaIntro` | unsynced | `LuaIntro/main.lua` | Экран загрузки | Ограниченный API; нет `UnitDefs`, `RmlUi`, `LuaSocket`. |
| Unit Scripts | внутри synced `LuaRules`/`LuaGaia` | `scripts/<scriptName>` | Анимации и оружие юнита | Используют `Spring.UnitScript` и фреймворк `unit_script.lua`. |

Полная таблица с классами C++, режимами VFS и правами — в [contexts-overview.md](contexts-overview.md).

## Практическая реализация

Начнём с двух минимальных аддонов: гаджета, который считает созданные юниты, и виджета, который показывает металл и энергию. Это разные контексты, но оба запускаются из базового контента.

### Файлы

Разместите в архиве игры:

```text
MyGame.sdd/
├── LuaRules/
│   ├── main.lua                 -- synced точка входа
│   ├── draw.lua                 -- unsynced точка входа
│   └── Gadgets/
│       └── gadget-counter.lua   -- наш гаджет
└── LuaUI/
    └── Widgets/
        └── widget-resource-overlay.lua -- наш виджет
```

`LuaRules/main.lua` и `LuaRules/draw.lua` должны существовать оба и подключать базовый обработчик:

```lua
-- LuaRules/main.lua и LuaRules/draw.lua
VFS.Include("LuaGadgets/gadgets.lua")
```

Без этих файлов (или если один из них пуст) движок уничтожает оба состояния `LuaRules`. Виджеты подхватываются штатным `LuaUI/main.lua`, если он подключён в вашей игре.

### Проверка

Запустите локальный матч, создайте юнит командой `/give` (после `/cheat`) и откройте `infolog.txt`:

- в гаджете появится строка `created units: ...` с уровнем `INFO`;
- в углу экрана появится оверлей `Metal: ... / Energy: ...`.

Готовые файлы примеров лежат в [examples/](examples/README.md): [gadget-counter.lua](examples/gadget-counter.lua), [widget-resource-overlay.lua](examples/widget-resource-overlay.lua) и [calls-between-contexts.lua](examples/calls-between-contexts.lua).

## Пример кода

### Гаджет: счётчик созданных юнитов

Файл `LuaRules/Gadgets/gadget-counter.lua` (сокращённая версия [examples/gadget-counter.lua](examples/gadget-counter.lua)):

```lua
function gadget:GetInfo()
  return {
    name    = "Example Unit Counter",
    desc    = "Считает созданные юниты и пишет в лог через unsynced",
    author  = "Recoil docs example",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
  }
end

local count = 0

if gadgetHandler:IsSyncedCode() then
  function gadget:UnitCreated(unitID, unitDefID, teamID)
    count = count + 1
    SendToUnsynced("example_unit_count", count, unitID, unitDefID, teamID)
  end

  function gadget:GameFrame(frame)
    if frame % 300 == 0 and count > 0 then
      SendToUnsynced("example_unit_count", count, nil, nil, nil)
    end
  end
else
  local lastLogged = -1

  function gadget:RecvFromSynced(tag, value, unitID, unitDefID, teamID)
    if tag ~= "example_unit_count" then
      return
    end
    if value ~= lastLogged then
      lastLogged = value
      Spring.Log("example", LOG.INFO, "created units:", value,
                 "lastUnit:", tostring(unitID),
                 "unitDef:", tostring(unitDefID),
                 "team:", tostring(teamID))
    end
  end
end
```

Разбор по частям:

- `gadget:GetInfo()` сообщает обработчику имя, слой и включённость гаджета. Для гаджета `GetInfo` необязателен: без него имя берётся из имени файла, слой равен `0`, а гаджет активен, пока явно не выключен в `orderList`.
- Гаджет загружается дважды: в synced и unsynced состояниях `LuaRules`. Проверка `gadgetHandler:IsSyncedCode()` выбирает нужную ветку.
- В synced-ветке `SendToUnsynced` — **глобальная** функция (не `Spring.SendToUnsynced`). Она копирует допустимые данные в unsynced-состояние того же процесса.
- В unsynced-ветке движок вызывает глобальный call-in `RecvFromSynced`, а базовый `gadgets.lua` передаёт аргументы в `gadget:RecvFromSynced`.
- `Spring.Log(section, level, ...)` требует минимум три аргумента; `LOG.INFO` — константа уровня.

### Виджет: оверлей ресурсов

Файл `LuaUI/Widgets/widget-resource-overlay.lua`:

```lua
function widget:GetInfo()
  return {
    name    = "Example Resource Overlay",
    desc    = "Рисует металл и энергию локальной команды",
    author  = "Recoil docs example",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
  }
end

local teamID

function widget:Initialize()
  teamID = Spring.GetLocalTeamID()
end

function widget:DrawScreen()
  if not teamID then
    teamID = Spring.GetLocalTeamID()
    if not teamID then return end
  end

  local metal = Spring.GetTeamResources(teamID, "metal") or 0
  local energy = Spring.GetTeamResources(teamID, "energy") or 0
  local vsx, vsy = gl.GetViewSizes()

  local x, y = 10, vsy - 58
  gl.Color(0, 0, 0, 0.55)
  gl.Rect(x, y, x + 190, y + 48)
  gl.Color(1, 1, 1, 1)
  gl.Text(string.format("Metal:  %d", math.floor(metal)), x + 8, y + 30, 16, "o")
  gl.Text(string.format("Energy: %d", math.floor(energy)), x + 8, y + 8, 16, "o")
end

function widget:Shutdown()
  teamID = nil
end
```

Здесь `GetInfo` для виджета **обязателен**: без него `widgets.lua` не загрузит файл. `DrawScreen` вызывается каждый кадр в контексте OpenGL; `gl.GetViewSizes` возвращает размеры окна, а `Spring.GetTeamResources` — первое значение как текущий уровень ресурса. Оба примера проверены статически (Lua 5.1/LuaJIT) и используют API, подтверждённый по исходникам; отдельного запуска внутри окна движка для них нет (`UNVERIFIED` для поведения в игре).

## Описание параметров

### Поля `GetInfo()` для гаджета и виджета

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | имя файла без расширения | Отображаемое имя; по нему работает `orderList` и сортировка. | `name = "Example Unit Counter"` |
| `desc` | string | `""` (если `GetInfo` есть) | Описание для меню/подсказок. | `desc = "Считает юниты"` |
| `author` | string | `""` (если `GetInfo` есть) | Автор аддона. | `author = "Your Name"` |
| `date` | string | не хранится в `gi` | Конвенция метаданных; обработчик не использует поле для логики. | `date = "2026"` |
| `license` | string | `""` (если `GetInfo` есть) | Лицензия. | `license = "GPL v2 or later"` |
| `layer` | number | `0` | Порядок загрузки/отрисовки: меньше — раньше. | `layer = 10` |
| `enabled` | boolean | `false` (если `GetInfo` есть и поле не задано) | Включает аддон, если `orderList[name]` не задан. Для гаджета без `GetInfo` активность определяется `orderList` (при `nil` гаджет активен). | `enabled = true` |
| `handler` | boolean | не задано | Даёт сырой доступ к `gadgetHandler`/`widgetHandler`. | `handler = true` |
| `unsafe` | boolean | не задано | Для виджетов отключает `SafeWrap`; для базового `gadgets.lua` не используется (`SAFEWRAP = 0`). | `unsafe = true` |

Точные правила обработки полей и жизненный цикл — в [luarules.md](luarules.md) и [luaui.md](luaui.md). Значения по умолчанию не задавайте в коде вслепую: обработчик может изменить их для конкретной игры.

## Карта курса

| Документ | О чём |
|---|---|
| [syntax-basics.md](syntax-basics.md) | Синтаксис, переменные, операторы, управляющие конструкции, области видимости, отличия диалекта. |
| [types-tables.md](types-tables.md) | Типы, числа/строки, таблицы, массивы и словари, `table.new`, идиомы. |
| [functions-closures-metatables.md](functions-closures-metatables.md) | Функции, замыкания, varargs, метатаблицы, ООП-паттерны. |
| [coroutines.md](coroutines.md) | Корутины в Lua и их использование в unit-скриптах Recoil. |
| [modules-errors.md](modules-errors.md) | `VFS.Include`, отсутствие `require`, ошибки, traceback, логирование, `loadstring`, `Script.DelayByFrames`. |
| [memory-gc.md](memory-gc.md) | Память, `LuaMemPool`, `SLuaAllocState`, GC, `LuaGarbageCollectCtrl`, лимиты и утечки. |
| [implementation.md](implementation.md) | Реализация Lua 5.1 в Recoil, отличия от стандарта, библиотеки, `luaContextData`, `RmlUi`/Sol2. |
| [contexts-overview.md](contexts-overview.md) | Обзор всех контекстов, точек входа и порядка инициализации. |
| [synced-vs-unsynced.md](synced-vs-unsynced.md) | Synced/unsynced, `SYNCED`, `SendToUnsynced`, `CallAsTeam`, права, desync-риски. |
| [luarules.md](luarules.md) | LuaRules, Gadgets, жизненный цикл. |
| [luaui.md](luaui.md) | LuaUI, Widgets, ввод и отрисовка, RmlUi. |
| [luagaia.md](luagaia.md) | LuaGaia, Gaia-контроллер, особенности загрузки. |
| [luamenu.md](luamenu.md) | LuaMenu, ограниченный API, примеры. |
| [luaintro.md](luaintro.md) | LuaIntro, загрузочный экран, call-in'ы. |
| [unit-scripts.md](unit-scripts.md) | Lua Unit Scripts, `Spring.UnitScript`, таблица call-in'ов. |
| [lua-cpp-interaction.md](lua-cpp-interaction.md) | Регистрация и вызовы из C++, userdata, `LuaInterCall`, Sol2. |
| [sandboxing-security.md](sandboxing-security.md) | Ограничения файловой системы/сети/процессов, VFS и доверие к Lua. |
| [limitations.md](limitations.md) | Сводка ограничений и отличий от стандартного Lua. |
| [debugging-performance.md](debugging-performance.md) | Отладка, логирование, `LuaDevMode`, профилирование и диагностика памяти. |
| [examples/README.md](examples/README.md) | Проверенные синтаксически примеры гаджета, виджета и обмена между контекстами. |

## Статусы и проверка достоверности

Каждое существенное утверждение помечено статусом и, где применимо, ссылкой на исходник в закреплённом commit:

| Статус | Значение |
|---|---|
| `VERIFIED_SOURCE` | Подтверждено по C++/Lua-исходнику из pinned commit. |
| `VERIFIED_RUNTIME` | Подтверждено запуском `spring-headless` 2026.11.11 в изолированной тестовой сцене. |
| `DOCUMENTED` | Встречается в doc-комментариях/документации исходников, но не проверялось отдельным запуском. |
| `PARTIAL` | Подтверждено частично или с оговорками; ограничения указаны рядом. |
| `UNSUPPORTED` | Возможности нет или она явно отключена/удалена в движке. |

Ссылки на исходники ведут только на pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` в формате GitHub `blob/<path>#L<line>`.

### Что именно проверялось runtime-запуском

В изолированной сцене (`spring-headless`, встроенная blank-map; тестовая игра `tests/runtime/probe-game` с `LuaRules/main.lua`, `LuaRules/draw.lua` и `LuaUI/main.lua`; `LuaIntro`/`LuaMenu` в probe не входили) фактически проверены и сохранены в `reports/runtime/probe-lua-facts.log` (`VERIFIED_RUNTIME`):

- `LuaRules` synced/unsynced: глобальные `CallAsTeam`, `SendToUnsynced`, `require`, `package`, `debug`, `dofile`, `loadfile`, `loadstring`, `io`, `os`, `SYNCED`, `Spring.GetUnitCOBValue`/`Spring.SetUnitCOBValue` и `Spring.GetSideData`;
- `LuaUI`: отсутствие `CallAsTeam` и `require`, наличие `dofile`/`loadfile`, `debug.traceback` и `debug.emulateKeyPress`;
- `Spring.SendToUnsynced == nil`, `Spring.CallAsTeam == nil`, `Spring.UnitScript.GetUnitCOBValue == nil`/`SetUnitCOBValue == nil`, тогда как `Spring.GetUnitCOBValue`/`SetUnitCOBValue` — функции;
- `debug.traceback == nil` в synced LuaRules; `io`/`os`/`SYNCED` отсутствуют в synced и доступны в unsynced LuaRules.

Не всё, что помечено `VERIFIED_SOURCE`, проверялось в рантайме; отсутствие пометки `VERIFIED_RUNTIME` означает, что поведение выведено из исходников и может требовать проверки в вашей сборке. Факты о `LuaIntro`, `LuaMenu`, `Script.GetSynced`, `Script.Kill`, `table.new`, `math.hypot`, отклонении bytecode и `RmlUi` в этой версии подтверждены исходниками (`VERIFIED_SOURCE`), но не входили в сохранённый runtime probe.

## Важные фактические уточнения

Ниже — места, где имя в doc-комментарии расходится с фактической регистрацией; все они подтверждены исходником и, где указано, рантаймом:

1. **`CallAsTeam` — глобальная функция, а не `Spring.CallAsTeam`.** Она регистрируется в глобальном окружении и в synced, и в unsynced split-контекстах; `Spring.CallAsTeam` в рантайме `nil`. Doc-комментарий при этом пишет `@function Spring.CallAsTeam`. `[VERIFIED_RUNTIME]` `[VERIFIED_SOURCE]`
2. **`SendToUnsynced` — глобальная функция только в synced-части `LuaRules`/`LuaGaia`, а не `Spring.SendToUnsynced`.** В рантайме `Spring.SendToUnsynced == nil`; в unsynced `SendToUnsynced == nil`. `[VERIFIED_RUNTIME]` `[VERIFIED_SOURCE]`
3. **`Spring.GetUnitCOBValue`/`Spring.SetUnitCOBValue` лежат в таблице `Spring`, а не в `Spring.UnitScript`.** Doc-комментарии называют их `UnitScriptTable.*`, но регистрация после `lua_rawset` попадает в текущую таблицу `Spring`; в рантайме `Spring.GetUnitCOBValue` — функция, `Spring.UnitScript.GetUnitCOBValue == nil`. `[VERIFIED_RUNTIME]`
4. **`LuaIntro` и `LuaMenu` не имеют `Script.LuaUI`/`Script.LuaRules`/`Script.LuaGaia`** (в `LuaIntro.cpp` вызов `LuaInterCall::PushEntriesUnsynced` закомментирован; `LuaMenu.cpp` не подключает `LuaInterCall`). В `LuaUI` есть только `Script.LuaUI`. `[VERIFIED_SOURCE]`
5. **`require` отсутствует как штатная функция движка**, но `dofile`/`loadfile` остаются доступными в `LuaUI`/`LuaMenu`/`LuaIntro` (в split-контекстах `LuaRules`/`LuaGaia` они удалены). В `LuaUI` наличие `dofile`/`loadfile` и отсутствие `require` подтверждены runtime (`reports/runtime/probe-lua-facts.log`); для `LuaIntro`/`LuaMenu` это следует из исходников. `[VERIFIED_RUNTIME]` `[VERIFIED_SOURCE]`

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `LuaRules` не загружается, хотя `main.lua` корректен | Отсутствует или пуст `LuaRules/draw.lua`; движок уничтожает оба состояния. | Создайте оба файла и подключите `LuaGadgets/gadgets.lua`. |
| `attempt to call field 'SendToUnsynced' (a nil value)` | Используется `Spring.SendToUnsynced`; такой функции нет. | Вызывайте глобальную `SendToUnsynced` в synced-ветке. |
| `attempt to call field 'CallAsTeam' (a nil value)` | Используется `Spring.CallAsTeam`; это глобальная функция split-контекстов. | Вызывайте `CallAsTeam(...)` и помните, что в `LuaUI` её нет. |
| `Spring.CreateUnit`/`Spring.SetUnitHealth` равны `nil` в виджете | В `LuaUI` не подключён `LuaSyncedCtrl`. | Отправьте запрос в synced-гаджет через `Spring.SendLuaRulesMsg`/`Script.LuaRules` и меняйте симуляцию там. |
| `require` отсутствует | Движок не открывает `package`; `require` нет. | Подключайте файлы через `VFS.Include` или `dofile`/`loadfile` в unsynced-контекстах. |
| В synced `debug.traceback == nil` | Библиотека `debug` в synced по умолчанию пуста. | Проверяйте наличие `debug.traceback` или включайте `LuaDevMode` только локально. |
| `print()` не виден в игровом логе | `print` пишет в `stdout`, а не в лог движка. | Используйте `Spring.Echo` или `Spring.Log`. |
| Виджет не рисуется | Нет `widget:GetInfo()` или виджет выключен/не проходит валидацию. | Проверьте `GetInfo`, порядок загрузки и лог движка. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    Все контексты создают независимые `lua_State` через `CLuaHandle`/`CSplitLuaHandle`. `LuaRules` и `LuaGaia` — split-handle с двумя состояниями (synced и unsynced), `LuaUI`, `LuaMenu`, `LuaIntro` — unsynced-состояния с разными наборами зарегистрированных C-функций. Права доступа проверяются в C++ на каждом вызове через `luaContextData`.

    Гаджеты и виджеты не являются встроенными сущностями C++: движок ищет глобальные call-in'ы, а загрузку файлов и маршрутизацию выполняют Lua-обработчики базового контента `LuaGadgets/gadgets.lua` и `LuaUI/widgets.lua`. Игра может заменить их собственными.

    Техническое описание механизмов `luaContextData`, `luaL_loadbuffer`, `CopyData`, `LuaInterCall`, GC и памяти — в [implementation.md](implementation.md), [lua-cpp-interaction.md](lua-cpp-interaction.md), [memory-gc.md](memory-gc.md) и [sandboxing-security.md](sandboxing-security.md).

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` репозитория `beyond-all-reason/RecoilEngine`.

    - `CallAsTeam` как глобальная функция: [LuaHandleSynced.cpp:113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L113), [LuaHandleSynced.cpp:495](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L495), [LuaHandleSynced.cpp:2548](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2548).
    - `SendToUnsynced` как глобальная функция: [LuaHandleSynced.cpp:494](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494).
    - `GetUnitCOBValue`/`SetUnitCOBValue` в таблице `Spring`: [LuaUnitScript.cpp:1087-1091](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1087).
    - Отсутствие `Script.LuaUI` в `LuaIntro`/`LuaMenu`: [LuaIntro.cpp:86-87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L86), [LuaUI.cpp:126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L126).
    - `dofile`/`loadfile` и отсутствие `require`: [LuaHandleSynced.cpp:96-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaUI.cpp:104-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104).
    - Runtime probe: `reports/runtime/probe-lua-facts.log`; сохранённые факты — раздел «Что именно проверялось runtime-запуском» выше.
    - EmmyLua-библиотека типов (не часть runtime): [working-with-lua.md:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/working-with-lua.md#L8). `[DOCUMENTED]`
    - Локальные инвентаризации (`inventory/lua-api.json`, `inventory/constants.json`, `inventory/callins.json`) сгенерированы из этого же дерева и используются для сверки имён и контекстов; при расхождении с исходником приоритет у исходника и рантайма.

## Связанные материалы

- [Структура проекта](../project-structure/index.md) — где размещать `LuaRules/`, `LuaUI/` и другие каталоги.
- [Справочник Lua API](../lua-api/index.md) — сгенерированный справочник всех зарегистрированных функций с контекстами.
- [Урок 01. Первый проект](../tutorials/01-first-game.md) и [Урок 02. Первый юнит](../tutorials/02-first-unit.md) — практика с `LuaRules` и `UnitDef`.
- [Отладка и профилирование Lua](debugging-performance.md) — `Spring.Echo`/`Spring.Log`, `LuaDevMode`, профилировщик.
- [Ограничения Lua-окружения Recoil](limitations.md) — краткая сводка отличий от стандартного Lua.

## Следующий шаг

Если вы впервые пишете на Lua для Recoil, начните с [синтаксиса Lua и особенностей диалекта Recoil](syntax-basics.md); если уже знакомы с языком — переходите к [обзору контекстов](contexts-overview.md) и [справочнику Lua API](../lua-api/index.md).

<div class="lesson-nav" markdown>

[← Структура проекта](../project-structure/index.md){ .md-button }

[Далее: справочник Lua API →](../lua-api/index.md){ .md-button .md-button--primary .lesson-next }

</div>
