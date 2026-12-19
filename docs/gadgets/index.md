# Gadgets (LuaRules)

**Статус:** `VERIFIED_SOURCE` (загрузка `LuaRules`, split-окружение, `LuaGadgets/gadgets.lua`). В движке примеры не запускались.

Gadget (гаджет) — это **соглашение об аддоне** для игровой логики в окружении `LuaRules`, а не отдельный тип объекта движка. Движок загружает две точки входа:

- `LuaRules/main.lua` — **synced** Lua-состояние (влияет на симуляцию);
- `LuaRules/draw.lua` — **unsynced** Lua-состояние того же `LuaRules` (отрисовка/локальные данные).

Обе точки входа обязательны: `CLuaRules` использует `CSplitLuaHandle`, который вызывает `InitSynced()`, затем `InitUnsynced()`, и при пустом/отсутствующем `draw.lua` или `main.lua` весь `LuaRules` не инициализируется ([`LuaRules.cpp#L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [`LuaHandleSynced.cpp#L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [`LuaHandleSynced.cpp#L2435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2435)). Обе загружаются в режиме `SPRING_VFS_MOD_BASE` (`VFS.GAME .. VFS.BASE`) ([`LuaRules.cpp#L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L62)).

Движок **не предоставляет** встроенного объекта `gadget` или встроенного `gadgetHandler`. Это соглашение реализуют библиотеки-менеджеры из basecontent или самой игры. В basecontent есть:

| Компонент | Файл | Роль |
|---|---|---|
| `LuaGadgets/gadgets.lua` | `cont/base/springcontent/LuaGadgets/gadgets.lua` | Классический менеджер гаджетов: сканирует `LuaRules/Gadgets/*.lua`, создаёт `gadgetHandler`, окружение `gadget` с `GetInfo()`, подключает call-in'ы |
| `LuaGadgets/actions.lua` | `cont/base/springcontent/LuaGadgets/actions.lua` | `AddChatAction` (`/luarules ...`) и `AddSyncAction` (`RecvFromSynced`) |
| `LuaGadgets/callins.lua` | `cont/base/springcontent/LuaGadgets/callins.lua` | Список поддерживаемых call-in'ов менеджера |
| `LuaHandler/handler.lua` | `cont/base/springcontent/LuaHandler/handler.lua` | Более новый универсальный менеджер (`addon.InGetInfo`, `handler:Load`, зависимости); по умолчанию настроен на `widget`/`widgets`, но может быть адаптирован конфигом игры для `gadget`/`Gadgets` |

Шаблоны `examples/templates/minimal-game/LuaRules/main.lua` и `draw.lua` просто подключают `VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)` — после этого менеджер сам загружает `LuaRules/Gadgets/*.lua` в обоих окружениях ([`gadgets.lua#L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26), [`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145)).

## Карта раздела

| Тема | Страница |
|---|---|
| Жизненный цикл, порядок загрузки, `GetInfo` | [lifecycle.md](lifecycle.md) |
| API `gadgetHandler`, окружение `gadget`, действия и команды | [gadget-api.md](gadget-api.md) |
| Synced vs unsynced, `SendToUnsynced`, `SYNCED`, RulesParams | [synced-vs-unsynced.md](synced-vs-unsynced.md) |
| Обмен между гаджетами и окружениями | [communication.md](communication.md) |
| Производительность | [performance.md](performance.md) |
| Примеры: экономика, спавн, победа, UI | [examples.md](examples.md) |

## Минимальный гаджет

```lua
-- LuaRules/Gadgets/hello_gadget.lua
function gadget:GetInfo()
    return {
        name    = "Hello Gadget",
        desc    = "Печатает информацию о старте",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

-- Гаджет нужен только в synced-окружении
if not gadgetHandler:IsSyncedCode() then
    return false
end

function gadget:Initialize()
    Spring.Echo("Hello Gadget initialized")
end

function gadget:GameStart()
    Spring.Echo("Game started; teams:", #Spring.GetTeamList())
end

function gadget:GameFrame(frame)
    if frame % 300 == 0 then
        Spring.Echo("frame", frame, "units", #Spring.GetAllUnits())
    end
end

function gadget:Shutdown()
    Spring.Echo("Hello Gadget shutdown")
end
```

`return false` в теле файла — штатный способ «тихо не загружать» гаджет в неподходящем окружении; именно так делают официальные примеры `game_spawn.lua`, `game_end.lua`, `unit_script.lua` ([`gadgets.lua#L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L218), [`game_spawn.lua#L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L25)).

## Gadget vs Widget

| Критерий | Gadget | Widget |
|---|---|---|
| Окружение | `LuaRules` (`main.lua` synced + `draw.lua` unsynced), `LuaGaia` | `LuaUI` (unsynced) |
| Назначение | Правила, экономика, спавн, бой, синхронизируемые изменения | HUD, ввод, отображение, локальные удобства |
| Доступ к `gl` | Только в `LuaRules/draw.lua` (unsynced) | Да, в Draw-callin'ах |
| Синхронизация | Synced-часть должна быть детерминированной; одинаковый код/данные у всех игроков | Не влияет на симуляцию; общение через `SendLuaRulesMsg`/RulesParams |
| Менеджер по умолчанию | `LuaGadgets/gadgets.lua` (basecontent) | `cont/LuaUI/widgets.lua` или `LuaHandler/handler.lua` |
| Общая таблица | `GG` (в каждом окружении своя!) | `WG` / `SG` (в пределах LuaUI) |

Подробнее о Widgets — [../widgets/index.md](../widgets/index.md); о разнице synced/unsynced — [synced-vs-unsynced.md](synced-vs-unsynced.md).

## Важные границы

- `LuaRules/main.lua` и `LuaRules/draw.lua` — **код игры**, движок лишь исполняет их как скрипты в соответствующем Lua-состоянии. Если игра не подключит менеджер гаджетов, файлы `LuaRules/Gadgets/*.lua` сами по себе загружаться не будут (`UNSUPPORTED` как автоматическое поведение движка).
- `LuaRules` не имеет доступа к `gl` в synced-состоянии: `gl` и `GL` регистрируются только в `CUnsyncedLuaHandle::Init` ([`LuaHandleSynced.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L137)); в synced-состоянии регистрация идёт без `gl` ([`LuaHandleSynced.cpp#L498`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L498)).
- RmlUi недоступен в `LuaRules` (и synced, и unsynced): `InitializeRmlUi()` вызывается только в конструкторе `CLuaUI` ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)); UI на RmlUi делайте в `LuaUI`.

## Источники

- [`rts/Lua/LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [`rts/Lua/LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405) — загрузка split-окружения (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26) — классический менеджер (`VERIFIED_SOURCE`).
- [`doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) — официальный обзор (`DOCUMENTED`).
