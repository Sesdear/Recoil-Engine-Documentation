---
hide:
  - footer
---

# Урок 04. Первый гаджет

**Цели:** понять, как `LuaRules` загружает гаджеты, написать synced-гаджет с `GetInfo`, `Initialize`, `GameFrame`, `Shutdown`, добавить чат-команду `/luarules` и перезагрузить его.  
**Статус:** сверено с `LuaRules.cpp`, `LuaGadgets/gadgets.lua`, `LuaGadgets/actions.lua`; **в движке не запускалось** (`PARTIAL`).

## Предварительные знания

- Урок [01-first-game.md](01-first-game.md).
- Понимание разницы synced/unsynced: [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md), [../lua/index.md](../lua/index.md).

## Как это работает

- Движок исполняет `LuaRules/main.lua` (synced) и `LuaRules/draw.lua` (unsynced) как обычные Lua-скрипты; **оба обязательны** ([`LuaRules.cpp#L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [`LuaHandleSynced.cpp#L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405)).
- В шаблоне оба файла вызывают `VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)` — это менеджер из basecontent. Он создаёт глобальный `gadgetHandler`, сканирует `LuaRules/Gadgets/*.lua`, загружает каждый файл в отдельное окружение с таблицей `gadget` и вызывает `GetInfo()` / `Initialize()` / call-in'ы ([`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145), [`gadgets.lua#L197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197)).
- Возврат `false` из файла — «тихо не загружать» этот экземпляр; стандартный приём для файла, который должен работать только в synced- или только в unsynced-части ([`gadgets.lua#L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L218)).

## Шаги

### 1. Создайте `LuaRules/Gadgets/tutorial_gadget.lua`

```lua
-- LuaRules/Gadgets/tutorial_gadget.lua
function gadget:GetInfo()
    return {
        name    = "Tutorial Gadget",
        desc    = "Логирует события, считает юнитов, дает команду /luarules hello",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

-- Только synced-часть
if not gadgetHandler:IsSyncedCode() then
    return false
end

local LOG_INTERVAL_FRAMES = 30 * 10 -- каждые 10 секунд симуляции (30 fps)
local counter = 0

function gadget:Initialize()
    Spring.Echo("[tutorial] gadget initialized")
    gadgetHandler:AddChatAction("hello", function(cmd, line, words, playerID)
        Spring.Echo("[tutorial] hello from player", playerID, "args:", line)
        return true
    end, " [text]: prints a greeting")
end

function gadget:GameStart()
    Spring.Echo("[tutorial] GameStart; teams:", #Spring.GetTeamList(),
        "units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
    if frame % LOG_INTERVAL_FRAMES ~= 0 then
        return
    end
    counter = counter + 1
    Spring.Echo(string.format("[tutorial] frame=%d t=%.1fs units=%d ticks=%d",
        frame, Spring.GetGameSeconds(), #Spring.GetAllUnits(), counter))
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam, builderID)
    local ud = UnitDefs[unitDefID]
    Spring.Echo("[tutorial] UnitCreated", unitID, ud and ud.name or "?", "team", unitTeam)
end

function gadget:Shutdown()
    gadgetHandler:RemoveChatAction("hello")
    Spring.Echo("[tutorial] gadget shutdown")
end
```

### 2. Запустите и проверьте

1. Запустите игру с `minimal-game` (урок 01).
2. В консоли введите `/luarules hello world` — гаджет должен ответить `[tutorial] hello from player ... args: world`.
3. Подождите 10 секунд симуляции — появится строка `frame=300 ... units=...`.
4. Измените файл и перезагрузите: `/cheat`, затем `/luarules reload` (перезагружает весь `LuaRules`, включая synced и unsynced; требует cheat и не до первого кадра, [`SyncedGameCommands.cpp#L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L311)).

## Ожидаемый результат

В `infolog.txt`:
- `Tutorial Gadget` загружается с пометкой `SYNCED gadget`;
- `[tutorial] gadget initialized`, `[tutorial] GameStart; teams: ... units: ...`;
- периодические строки `frame=... t=... units=... ticks=...`;
- команда `/luarules hello` работает, при перезагрузке выводится `gadget shutdown` и повторная инициализация.

## Как работает `AddChatAction`

`gadgetHandler:AddChatAction(cmd, func, help)` регистрирует команду в `actions.lua`; `GotChatMsg` вызывается движком для `/luarules <cmd> ...`; функция получает `(cmd, msg, words, playerID)` и возвращает `true`, если обработала команду ([`actions.lua#L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L125), [`actions.lua#L201`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L201)). `AddChatAction` работает и в unsynced-части, но `GotChatMsg` для synced-команды приходит в synced-состояние — в примере гаджет загружается только synced.

## Как проверить без движка

```bash
luac -p LuaRules/Gadgets/tutorial_gadget.lua
```

## Типичные ошибки

| Проблема | Причина | Решение |
|---|---|---|
| гаджет не загружается | ошибка синтаксиса/`return false` в synced | смотрите `Failed to load: ...` в `infolog.txt`; проверьте `gadgetHandler:IsSyncedCode()` |
| `/luarules hello` не отвечает | гаджет только в unsynced или `AddChatAction` не вызван в `Initialize` | проверьте `IsSyncedCode()` и вызов в `Initialize` |
| `gadget:GetInfo` без имени | нет `name` | задайте `name`, иначе используется basename файла |
| ошибка при `GetAllUnits` в unsynced | запуск в `draw.lua` | `if not gadgetHandler:IsSyncedCode() then return false end` |
| изменения не подхватываются | нужен reload/cheat | `/cheat`, `/luarules reload`; в dev-режиме доступны raw-файлы, иначе VFS `ZIP_ONLY` |

## Ссылки

- [../gadgets/index.md](../gadgets/index.md) · [../gadgets/lifecycle.md](../gadgets/lifecycle.md) · [../gadgets/gadget-api.md](../gadgets/gadget-api.md) · [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md)
- [../cookbook/read-rules-params.md](../cookbook/read-rules-params.md) · [../cookbook/detect-unit-created.md](../cookbook/detect-unit-created.md)

<div class="lesson-nav" markdown>

[← Первое оружие](03-first-weapon.md){ .md-button }

[Далее: Первый виджет →](05-first-widget.md){ .md-button .md-button--primary .lesson-next }

</div>
