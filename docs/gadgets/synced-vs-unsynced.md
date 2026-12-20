# Synced и unsynced в LuaRules

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (по `rts/Lua/LuaRules.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `rts/Lua/LuaSyncedTable.cpp`, `LuaSyncedCtrl.cpp`, `LuaRulesParams.h`). В запущенном матче примеры не проверялись (`PARTIAL`).

Страница объясняет, чем отличаются два Lua-состояния `LuaRules`, какие API в них доступны, как передать данные из synced в unsynced и как через RulesParams показать игровое состояние в LuaUI.

## Два независимых Lua-состояния

`LuaRules` — split-обработчик: `CLuaRules` наследует `CSplitLuaHandle` и загружает два разных файла в два независимых Lua state ([`LuaRules.cpp#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [`LuaHandleSynced.cpp#L2389`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2389)):

| | `LuaRules/main.lua` (synced) | `LuaRules/draw.lua` (unsynced) |
|---|---|---|
| `Script.GetSynced()` | `true` | `false` |
| `Script.GetName()` | `"LuaRules"` | `"LuaRules"` |
| `gadgetHandler:IsSyncedCode()` (base) | `true` (`SendToUnsynced` есть) | `false` (`SendToUnsynced == nil`) |
| `gl`, `GL` | **нет** | да |
| `Spring` | `LuaUnsyncedCtrl` + `LuaSyncedCtrl` + `LuaSyncedRead` + `LuaUICommand` | `LuaSyncedRead` + `LuaUnsyncedCtrl` + `LuaUnsyncedRead` + `LuaUICommand` |
| `SendToUnsynced` | да (глобальная) | `nil` |
| `SYNCED` | нет | да, read-only прокси |
| `Spring.UnitRendering`, `Spring.FeatureRendering` | нет | да |
| RmlUi | нет | нет (только `LuaUI`) |
| `dofile`/`loadfile`/`loadlib`/`require` | удалены | удалены |
| `pairs`/`next` | подменены (`SyncedPairs`/`SyncedNext`) | стандартные |
| `math.random`/`randomseed` | детерминированные (`SyncedRandom`) | обычные |
| `collectgarbage`/`gcinfo`/`newproxy`/`rawget`/`rawset`/`rawequal` | удалены в synced | `collectgarbage`/`gcinfo` есть в unsynced |
| `io`/`os`/`debug` | не открываются (в таблице окружения равны `nil`) | открываются (с ограничениями: удалены `io.popen`, `os.execute` и т. п.) |
| Права чтения | `FullRead=true`, `ReadAllyTeam=AllAccessTeam` | также `FullRead=true`, `AllAccessTeam` (LuaRules unsynced видит всё состояние симуляции) |

Оба состояния загружаются из `SPRING_VFS_MOD_BASE`: synced-часть может использовать `VFS.GAME`/`VFS.BASE`, но не raw-файлы; unsynced `LuaRules` тоже загружается в этом режиме, однако внутри `draw.lua` через `VFS.*` с явным `VFS.RAW` можно читать локальные файлы, если это разрешено. В synced-состоянии `VFS` — `PushSynced`, raw-режимы отбрасываются (кроме dev-режима).

## Что можно и нельзя в synced

**Можно:**

- изменять состояние симуляции: `Spring.CreateUnit`, `Spring.DestroyUnit`, `Spring.SetUnitHealth`, `Spring.SetUnitRulesParam`, `Spring.GiveOrderToUnit`, `Spring.TransferUnit`, работу с картой/фичами, `Script.SetWatchUnit` и др.;
- обрабатывать `Allow*`, `UnitPreDamaged`, `CommandFallback`, `GameFrame`;
- писать в лог через `Spring.Echo` и публиковать данные в RulesParams.

**Нельзя:**

- использовать `gl` и рисовать HUD;
- открывать локальные файлы и полагаться на локальные настройки/`os`/`io`;
- использовать несинхронизируемые функции unsynced-контроля (даже если функция зарегистрирована, проверки доступа/`LUA_CALL_IN_CHECK` могут её отклонить);
- предполагать, что `SendToUnsynced` есть в synced-коде? Он есть только в synced-состоянии; в unsynced он `nil`.

**Детерминизм:**

- одинаковые входные данные и порядок операций у всех клиентов;
- не используйте `os.time`/`os.clock` (в synced `os` вообще недоступен) и недетерминированные источники;
- не используйте таблицы/функции как ключи в synced-таблицах, участвующих в симуляции (см. ниже);
- в synced `math.random`/`math.randomseed` подменены детерминированными версиями `SyncedRandom`/`SyncedRandomSeed`.

## Что можно в unsynced (`draw.lua`)

- Рисование через `gl`: `Update`, `DrawWorld`, `DrawScreen`, `DrawInMiniMap`, `ViewResize`, `FontsChanged`.
- `Spring.UnitRendering`/`Spring.FeatureRendering` для кастомного рендера.
- Чтение состояния симуляции через `LuaSyncedRead` (полный доступ, так как `FullRead=true` для split-handle).
- Локальные настройки и подготовка UI; для воздействия на симуляцию отправляйте сообщения в synced-часть (`Spring.SendLuaRulesMsg`, `GotChatMsg`, `Spring.SendLuaUIMsg` и т. п.).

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

- `SendToUnsynced` вызывает `CUnsyncedLuaHandle::RecvFromSynced` **напрямую в том же процессе**, не по сети. Synced-часть каждого клиента шлёт сообщение своему unsynced-состоянию.
- Принимаются аргументы типов `nil`, boolean, number, string, table; таблицы копируются рекурсивно; функции и метатаблицы не копируются. Хотя бы один аргумент обязателен; неподдерживаемый тип на верхнем уровне вызывает Lua-ошибку.
- В `LuaGadgets` можно не писать `RecvFromSynced` вручную: в unsynced-части вызовите `gadgetHandler:AddSyncAction("status", func, help)` — `actions.lua` диспетчеризует по первому строковому аргументу.

## `SYNCED` и RulesParams

### `SYNCED` proxy

```lua
-- synced: _G.inventory = { metal = 100 }
-- unsynced:
local inv = SYNCED.inventory -- копия таблицы на момент чтения
```

Ограничения (`VERIFIED_SOURCE`): только чтение (запись вызывает `Attempt to write to SYNCED table`); копируются только числа, строки, boolean и таблицы рекурсивно; функции/метатаблицы недоступны; каждое обращение создаёт копию и не отражает последующие изменения — кэшируйте значение и обновляйте по событиям. `SYNCED` есть только в `LuaRules/draw.lua`/`LuaGaia/draw.lua` (split unsynced) и не регистрируется в `LuaUI`/`LuaMenu`.

### RulesParams

Synced-код задаёт параметры, остальные окружения читают их с учётом `losAccess`:

| API | Область | Значения и чтение |
|---|---|---|
| `Spring.SetGameRulesParam(name, value?, losAccess?)` | все | `number/string/boolean`; читается `Spring.GetGameRulesParam(s)` |
| `Spring.SetTeamRulesParam(teamID, name, value?, losAccess?)` | команда | + `Spring.GetTeamRulesParam(s)(teamID)` |
| `Spring.SetPlayerRulesParam(playerID, name, value?, losAccess?)` | игрок | + `Spring.GetPlayerRulesParams(playerID)` |
| `Spring.SetUnitRulesParam(unitID, name, value?, losAccess?)` | юнит | + `Spring.GetUnitRulesParam(s)(unitID)`; `losAccess` ограничивает видимость в LuaUI |
| `Spring.SetFeatureRulesParam(featureID, name, value?, losAccess?)` | фича | + `Spring.GetFeatureRulesParam(s)(featureID)` |

`losAccess` — таблица флагов: `{ allied = true }`, `{ inlos = true }`, `{ typed = true }`, `{ inradar = true }`, `{ public = true }` (можно комбинировать; по умолчанию параметр `private`). В `2026.11.11` C++ разбирает именно таблицу (`lua_istable`), а не строку. Для LuaUI `GetUnitRulesParam` дополнительно проверяет LOS/радарные маски.

## Ограничения `pairs` в synced

`SyncedNext` пропускает только ключи типов string/number/boolean/nil/thread; при встрече с ключом-таблицей/функцией пишется предупреждение с traceback, но итерация продолжается. Не используйте таблицы и функции в качестве ключей в synced-таблицах, участвующих в симуляции.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| В unsynced `SendToUnsynced` равен `nil` | В `draw.lua` нет этой глобальной функции, она есть только в synced | Проверьте `gadgetHandler:IsSyncedCode()`; передавайте данные из synced-части |
| `Attempt to write to SYNCED table` | Попытка изменить таблицу через `SYNCED.x = ...` | `SYNCED` только для чтения; публикуйте данные через RulesParams или `SendToUnsynced` |
| `Incorrect data type for SendToUnsynced()` | Передан функция, userdata или другой неподдерживаемый тип | Передавайте `nil`/boolean/number/string/table |
| LuaUI не видит `Spring.SetUnitRulesParam` | Параметр создан без подходящего `losAccess` (`private` по умолчанию) | Передайте `{ public = true }` (или `allied`/`inlos`/`inradar`) |
| `Spring.SetUnitRulesParam` недоступна в `draw.lua` | Setter зарегистрирован только в synced-состоянии | Вызывайте из `main.lua`/synced-гаджета |
| Предупреждение `Iterating a table with keys of type "table" in synced context` | В synced-таблице ключ-таблица/функция | Используйте строковые/числовые ключи |
| Рассинхронизация (desync) | В synced используются `os`/`io`, локальные файлы или недетерминированные вызовы | Проверьте, что synced-код не обращается к локальным данным; см. [diagnose-desync.md](../cookbook/diagnose-desync.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaRules` использует `CSplitLuaHandle`, создающий `syncedLuaHandle` и `unsyncedLuaHandle` ([`LuaRules.cpp#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [`LuaHandleSynced.h#L224`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L224)).
    - `CSyncedLuaHandle::Init` открывает `LuaLibs::OpenSynced` (base/math/table/string), удаляет `dofile`, `loadfile`, `loadlib`, `require`, `rawequal`, `rawget`, `rawset`, `newproxy`, `gcinfo`, `collectgarbage`; подменяет `pairs`/`next` на `SyncedPairs`/`SyncedNext` и `math.random`/`randomseed` на `SyncedRandom`/`SyncedRandomSeed`; добавляет `SendToUnsynced` и `Script.AddActionFallback`/`RemoveActionFallback` ([`LuaHandleSynced.cpp#L446`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L446), [`LuaHandleSynced.cpp#L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L465), [`LuaHandleSynced.cpp#L1960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1960)).
    - `CUnsyncedLuaHandle::Init` открывает `LuaLibs::OpenUnsynced` (включая `io`, `os`, `debug` с удалёнными опасными функциями), добавляет `SYNCED` через `LuaSyncedTable::PushEntries`, `gl`/`GL`, `LuaOpenGL`, `LuaUnsyncedCtrl`/`LuaUnsyncedRead` и `LuaUICommand`; `SendToUnsynced` и `Script.AddActionFallback` в unsynced не добавляются ([`LuaHandleSynced.cpp#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L100), [`LuaHandleSynced.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120), [`LuaHandleSynced.cpp#L137`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L137)).
    - `CSplitLuaHandle::InitSynced` читает `GetSyncedFileName()` в режиме `SPRING_VFS_MOD_BASE`; `LoadFile` добавляет `SPRING_VFS_RAW` только в dev-режиме; `InitUnsynced` делает то же для `draw.lua` ([`LuaHandleSynced.cpp#L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [`LuaHandleSynced.cpp#L2435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2435), [`LuaHandleSynced.cpp#L2521`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2521)).
    - `SendToUnsynced` проверяет допустимые типы (`nil`, boolean, number, string, table), находит unsynced-обработчик и напрямую вызывает его `RecvFromSynced(L, args)`; `LuaUtils::CopyData` копирует таблицы рекурсивно с защитой от циклов; `CUnsyncedLuaHandle::RecvFromSynced` передаёт данные глобальной `RecvFromSynced` ([`LuaHandleSynced.cpp#L2022`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2022), [`LuaHandleSynced.cpp#L2035`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [`LuaHandleSynced.cpp#L2058`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2058)).
    - `gadgets.lua` определяет `isSyncedCode = (SendToUnsynced ~= nil)` и `IsSyncedCode()`; `AddSyncAction` доступен только в unsynced-обёртке (`actions.lua` диспетчеризует по первому строковому аргументу) ([`gadgets.lua#L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L96), [`actions.lua#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L236)).
    - `SYNCED` — прокси с метатаблицей, индексирующей synced-`_G`; при чтении таблицы создаётся новая копия с `__newindex`, вызывающим ошибку; `__metatable` защищена ([`LuaSyncedTable.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L73), [`LuaSyncedTable.cpp#L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L86), [`LuaSyncedTable.cpp#L92`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedTable.cpp#L92)).
    - RulesParams: `SetGameRulesParam`/`SetTeamRulesParam`/`SetUnitRulesParam` — `LuaSyncedCtrl`; `Get*` — `LuaSyncedRead`; `losAccess` разбирается как таблица в `LuaSyncedCtrl`, а для LuaUI проверяется в `LuaSyncedRead` ([`LuaSyncedCtrl.cpp#L1536`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1536), [`LuaSyncedCtrl.cpp#L1585`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1585), [`LuaSyncedRead.cpp#L1088`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1088), [`LuaRulesParams.h#L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L14)).
    - `LuaRules` unsynced получает `Spring.UnitRendering`/`Spring.FeatureRendering` в `CLuaRules::AddUnsyncedCode`; `LuaUI`/`LuaMenu` не имеют `SYNCED` ([`LuaRules.cpp#L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L91), [`LuaHandleSynced.cpp#L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L120)).

??? info "Источники и проверка достоверности"
    - Статус `VERIFIED_SOURCE`: таблицы контекстов, подмены функций, `SYNCED` и RulesParams проверены по исходникам на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - [`doc/site/content/docs/guides/wupget.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md) — практики обмена между окружениями (`DOCUMENTED`).
    - Примеры `SendToUnsynced` и `SYNCED` не запускались (`PARTIAL`).
    - См. также [communication.md](communication.md) и [../widgets/widget-communication.md](../widgets/widget-communication.md).

## Связанные материалы

- [Обзор Gadgets](index.md) · [Жизненный цикл](lifecycle.md) · [Gadget API](gadget-api.md)
- [Обмен данными в Gadgets](communication.md) · [Производительность](performance.md)
- [Обмен данными виджетов](../widgets/widget-communication.md)
- [Поваренная книга: отправка synced → unsynced](../cookbook/send-synced-to-unsynced.md) · [Диагностика desync](../cookbook/diagnose-desync.md)
- [Справочник Lua API](../lua-api/index.md)

## Следующий шаг

Изучите [обмен данными между гаджетами и окружениями](communication.md), чтобы связать synced-логику с UI и другими состояниями.

<div class="lesson-nav" markdown>

[← Gadget API](gadget-api.md){ .md-button }

[Далее: Обмен данными →](communication.md){ .md-button .md-button--primary .lesson-next }

</div>
