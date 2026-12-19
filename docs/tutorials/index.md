# Руководства (Tutorials)

**Статус раздела:** учебные тексты и примеры кода проверяются статически (`luac -p`, сверка с `inventory/lua-api.json` и исходниками `2026.11.11`); **в движке примеры не запускались**, если в конкретном уроке не указано иное (`PARTIAL`). Базовый шаблон `minimal-game` прошёл headless smoke-тест отдельно — см. [../getting-started/hello-world.md](../getting-started/hello-world.md).

Если вы только начинаете, пройдите [установку движка](../getting-started/first-steps.md) и следуйте кнопкам внизу уроков.

Пошаговый курс от пустого проекта до игры с юнитами, оружием, гаджетами, виджетами, HUD, экономикой, ботом и оптимизацией.

## Уроки

| № | Урок | Тема | Предварительные знания |
|---|---|---|---|
| 01 | [01-first-game.md](01-first-game.md) | Первая игра: структура `.sdd`, `modinfo.lua`, точки входа, запуск `minimal-game` | Базовый Lua, командная строка |
| 02 | [02-first-unit.md](02-first-unit.md) | Первый юнит: `units/*.lua`, модель, `UnitDef`, спавн через `/give` | Урок 01 |
| 03 | [03-first-weapon.md](03-first-weapon.md) | Первое оружие: `weapons/*.lua`, `weaponType`, Lua unit script</br>`AimWeapon` | Уроки 01–02 |
| 04 | [04-first-gadget.md](04-first-gadget.md) | Первый гаджет: `GetInfo`, `Initialize`, `GameFrame`, `/luarules` | Урок 01 |
| 05 | [05-first-widget.md](05-first-widget.md) | Первый виджет: `GetInfo`, `DrawScreen`, `/luaui reload` | Урок 01 |
| 06 | [06-hud-and-commands.md](06-hud-and-commands.md) | HUD и панель команд: ресурсы, выделение, `GetActiveCmdDescs` | Уроки 02, 05 |
| 07 | [07-custom-economy.md](07-custom-economy.md) | Своя экономика: RulesParams, бонусы, счётчики, отображение в HUD | Уроки 04, 06 |
| 08 | [08-ai-opponent.md](08-ai-opponent.md) | Простой AI-противник на Lua-гаджете | Уроки 02, 04 |
| 09 | [09-multiplayer-test.md](09-multiplayer-test.md) | Проверка мультиплеера, синхронизации и dedicated/headless | Уроки 01–08 |
| 10 | [10-optimization.md](10-optimization.md) | Оптимизация Lua, кэширование, профилирование | Уроки 06–08 |

## Что понадобится

- **Движок Recoil `2026.11.11`**: бинарник `spring` (или `spring-headless` для симуляции без графики; `spring-dedicated` только ретранслирует сетевой трафик) и карта в `.sd7`/`.sdz`/`.sdd`; установка — [../installation/index.md](../installation/index.md), первый запуск — [../getting-started/first-steps.md](../getting-started/first-steps.md).
- **Шаблон игры**: `examples/templates/minimal-game/` (минимальный каркас) и `examples/templates/rts-starter/` (пример с юнитами, оружием, movedefs).
- **Редактор с LuaLS/EmmyLua**: [../getting-started/editor-setup.md](../getting-started/editor-setup.md), [../lua/index.md](../lua/index.md).

## Как устроен проект игры

```text
MyGame.sdd/
├── modinfo.lua              -- имя, версия, modtype=1, зависимости
├── gamedata/                -- необязательные переопределения defs/modrules
├── units/*.lua              -- UnitDef-ы (формат «имя -> таблица»)
├── weapons/*.lua            -- WeaponDef-ы
├── objects3d/*.s3o|*.3do    -- модели
├── unittextures/*.tga|*.dds -- текстуры
├── scripts/*.lua            -- Lua unit scripts (через unit_script framework)
├── LuaRules/
│   ├── main.lua             -- synced точка входа
│   ├── draw.lua             -- unsynced точка входа (обязательна)
│   └── Gadgets/*.lua        -- гаджеты
└── LuaUI/
    ├── main.lua             -- точка входа LuaUI (или luaui.lua)
    └── Widgets/*.lua        -- виджеты
```

Подробнее: [../project-structure/directory-layout.md](../project-structure/directory-layout.md), [../project-structure/lua-code-organization.md](../project-structure/lua-code-organization.md), [../project-structure/templates.md](../project-structure/templates.md). Важно: движок исполняет только точки входа окружений (`LuaRules/main.lua`, `LuaRules/draw.lua`, `LuaUI/main.lua`/`luaui.lua`, `LuaMenu/main.lua`), а `gadget`/`widget` — соглашения менеджеров из basecontent ([`LuaRules.cpp#L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [`LuaUI.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L92), [`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145), [`handler.lua#L239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L239)).

## Проверка и отладка

- `luac -p file.lua` — синтаксис Lua (локальный `luac` может быть Lua 5.4; движок использует Lua 5.1 с правками, поэтому избегайте `goto`, `//`, битовых операторов и т. п.).
- `infolog.txt` в write-dir (`--write-dir`) и консоль — основные журналы; `Spring.Echo(...)`/`Spring.Log(section, level, ...)`.
- `/cheat` + `/luarules reload` (перезагрузка LuaRules), `/luaui reload` (перезагрузка LuaUI) — требуют прав/cheat там, где это предусмотрено ([`SyncedGameCommands.cpp#L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L311), [`UnsyncedGameCommands.cpp#L2945`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945)).
- Подробнее: [../debugging/index.md](../debugging/index.md), [../troubleshooting/index.md](../troubleshooting/index.md).
