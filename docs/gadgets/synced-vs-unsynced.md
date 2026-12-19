# Synced и unsynced в LuaRules

**Статус:** `VERIFIED_SOURCE` (по `rts/Lua/LuaRules.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `rts/Lua/LuaSyncedTable.cpp`, `LuaRulesParams.h`). В запущенном матче не проверялось.

## Два независимых Lua-состояния

`LuaRules` — split-обработчик ([`LuaRules.cpp#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [`LuaHandleSynced.cpp#L2389`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2389)):

| | `LuaRules/main.lua` (synced) | `LuaRules/draw.lua` (unsynced) |
|---|---|---|
| `Script.GetSynced()` | `true` | `false` |
| `Script.GetName()` | `"LuaRules"` | `"LuaRules"` |
| `gadgetHandler:IsSyncedCode()` (base) | `true` (`SendToUnsynced` есть) | `false` (`SendToUnsynced == nil`) ([`gadgets.lua#L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L96)) |
| `gl`, `GL` | **нет** | да ([`LuaHandleSynced.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L137)) |
| `Spring` | `LuaUnsyncedCtrl` + `LuaSyncedCtrl` + `LuaSyncedRead` + `LuaUICommand` | `LuaSyncedRead` + `LuaUnsyncedCtrl` + `LuaUnsyncedRead` + `LuaUICommand` |
| `SendToUnsynced` | да (глобальная) | `nil` |
| `SYNCED` | нет | да, read-only прокси ([`LuaHandleSynced.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120), [`LuaSyncedTable.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L92)) |
| `Spring.UnitRendering`, `Spring.FeatureRendering` | нет | да ([`LuaRules.cpp#L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L91)) |
| RmlUi | нет | нет (только `LuaUI`) |
| `dofile`/`loadfile`/`loadlib`/`require` | удалены | удалены |
| `pairs`/`next` | подменены (`SyncedPairs`/`SyncedNext`) | стандартные |
| `math.random`/`randomseed` | детерминированные (`SyncedRandom`) | обычные |
| `collectgarbage`/`gcinfo`/`newproxy`/`rawget`/`rawset`/`rawequal` | удалены в synced | `collectgarbage`/`gcinfo` есть в unsynced ([`LuaHandleSynced.cpp#L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96)) |
| Права чтения | `FullRead=true`, `ReadAllyTeam=AllAccessTeam` | также `FullRead=true`, `AllAccessTeam` (LuaRules unsynced видит всё состояние симуляции; см. [`LuaHandleSynced.cpp#L2462`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462)) |

Оба состояния загружаются из `SPRING_VFS_MOD_BASE`: synced-часть может использовать `VFS.GAME`/`VFS.BASE`, но не raw-файлы; unsynced `LuaRules` тоже загружается в этом режиме, однако внутри `draw.lua` через `VFS.*` с явным `VFS.RAW` можно читать локальные файлы, если это разрешено (`LuaVFS::PushUnsynced`). В synced-состоянии `VFS` — `PushSynced`, raw-режимы игнорируются ([`LuaHandleSynced.cpp#L502`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L502), [`LuaHandleSynced.cpp#L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L123)).

## Что можно и нельзя в synced

- **Можно:** изменять состояние симуляции (`Spring.CreateUnit`, `Spring.DestroyUnit`, `Spring.SetUnitHealth`, `Spring.SetUnitRulesParam`, `Spring.GiveOrderToUnit`, `Spring.TransferUnit`, работа с картой/фичами, `Script.SetWatchUnit` и др.), обрабатывать `Allow*`, `UnitPreDamaged`, `CommandFallback`, `GameFrame`.
- **Нельзя:** использовать `gl`, `Spring.Echo` (есть, но только для лога), функции unsynced-контроля (часть может быть зарегистрирована, но помечена проверками доступа/`LUA_CALL_IN_CHECK`), полагаться на локальные настройки/файлы. Список контекстов каждой функции — в [../lua-api/index.md](../lua-api/index.md) (колонка contexts) и `inventory/lua-api.json`.
- **Детерминизм:** одинаковые входные данные и порядок операций у всех клиентов; не используйте `os.time`, `os.clock`, неупорядоченные `pairs` по таблицам с потенциально разным порядком (в synced `pairs`/`next` предупреждают при ключах не базового типа; [`LuaHandleSynced.cpp#L1960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1960)).
- **`Script.AddActionFallback`/`RemoveActionFallback`** — регистрация текстовых команд без префикса `/luarules`, только synced ([`LuaHandleSynced.cpp#L2064`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2064)).

## Что можно в unsynced (`draw.lua`)

- Рисование (`gl`), `Update`, `DrawWorld`, `DrawScreen`, `DrawInMiniMap`, `ViewResize`, `FontsChanged`.
- `Spring.UnitRendering`/`Spring.FeatureRendering` для кастомного рендера ([`LuaRules.cpp#L95`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L95)).
- Чтение состояния симуляции через `LuaSyncedRead` (полный доступ, так как `FullRead=true` для split-handle).
- Локальные настройки и UI-подготовка; для воздействия на симуляцию отправляйте сообщения в synced-часть (`Spring.SendLuaRulesMsg`, `GotChatMsg`, `Spring.SendLuaUIMsg` и т. п.).

## Канал synced → unsynced: `SendToUnsynced`

```lua
-- LuaRules/main.lua / synced gadget
function gadget:GameFrame(frame)
    if frame % 30 == 0 then
        SendToUnsynced("status", frame, { units = #Spring.GetAllUnits() })
    end
end

-- LuaRules/draw.lua / unsynced gadget
function gadget:RecvFromSynced(kind, frame, payload)
    if kind == "status" then
        Spring.Echo("unsynced got frame", frame, "units", payload.units)
        return true
    end
    return false
end
```

- `SendToUnsynced` вызывает `CUnsyncedLuaHandle::RecvFromSynced` **напрямую в том же процессе** (не по сети); synced-часть каждого клиента шлёт своему unsynced-состоянию ([`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [`LuaHandleSynced.cpp#L2058`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2058)).
- Аргументы: `nil`, boolean, number, string, table; таблицы копируются рекурсивно, функции/метатаблицы отбрасываются; другие типы вызывают ошибку ([`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022)). Хотя бы один аргумент обязателен.
- В `LuaGadgets` можно не писать `RecvFromSynced` вручную, а в unsynced-части вызвать `gadgetHandler:AddSyncAction("status", func, help)` — `actions.lua` диспетчеризует по первому строковому аргументу ([`actions.lua#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L236)).

## `SYNCED` и RulesParams

### `SYNCED` proxy

```lua
-- synced: _G.inventory = { metal = 100 }
-- unsynced:
local inv = SYNCED.inventory -- копия таблицы на момент чтения
```

Ограничения (`VERIFIED_SOURCE`): только чтение; копируются только числа/строки/boolean/таблицы рекурсивно; функции недоступны; каждое обращение создаёт копию и не отражает последующие изменения — кэшируйте и обновляйте по событиям ([`LuaSyncedTable.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L73)). `SYNCED` есть только в `LuaRules/draw.lua`/`LuaGaia/draw.lua` (split unsynced) и не регистрируется в `LuaUI`/`LuaMenu` ([`LuaHandleSynced.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120)).

### RulesParams

Synced-код задаёт параметры, остальные окружения читают их с учётом `losAccess` ([`LuaSyncedCtrl.cpp#L1536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1536), [`LuaRulesParams.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14)):

| API | Область | Значения |
|---|---|---|
| `Spring.SetGameRulesParam(name, value?, losAccess?)` | все | `number/string/boolean`; читается `Spring.GetGameRulesParam(s)` |
| `Spring.SetTeamRulesParam(teamID, name, value?, losAccess?)` | команда | + `Spring.GetTeamRulesParams(teamID)` |
| `Spring.SetPlayerRulesParam(playerID, name, value?, losAccess?)` | игрок | + `Spring.GetPlayerRulesParams(playerID)` |
| `Spring.SetUnitRulesParam(unitID, name, value?, losAccess?)` | юнит | + `Spring.GetUnitRulesParam(s)(unitID)`; `losAccess` ограничивает видимость в LuaUI |
| `Spring.SetFeatureRulesParam(featureID, name, value?, losAccess?)` | фича | + `Spring.GetFeatureRulesParam(s)(featureID)` |

`losAccess` — таблица флагов: `{ allied = true }`, `{ inlos = true }`, `{ typed = true }`, `{ inradar = true }`, `{ public = true }` (можно комбинировать; по умолчанию параметр `private`). В 2026.11.11 C++ разбирает именно таблицу (`lua_istable`), а не строку ([`LuaSyncedCtrl.cpp#L1585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1585)). Для LuaUI `GetUnitRulesParam` дополнительно проверяет LOS/радарные маски ([`LuaSyncedRead.cpp#L1088`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1088)).

## Ограничения `pairs` в synced

`SyncedNext` пропускает только ключи типов string/number/boolean/nil/thread (thread — для LUS); при встрече с ключом-таблицей/функцией пишется предупреждение с traceback, но итерация продолжается ([`LuaHandleSynced.cpp#L1960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1960)). Не используйте таблицы/функции в качестве ключей в synced-таблицах, участвующих в симуляции.

## Ссылки

- [communication.md](communication.md) · [performance.md](performance.md) · [../widgets/widget-communication.md](../widgets/widget-communication.md)
- [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — практики обмена между окружениями (`DOCUMENTED`)
