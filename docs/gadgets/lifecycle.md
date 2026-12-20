# Жизненный цикл гаджета

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (по `rts/Lua/LuaRules.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `cont/base/springcontent/LuaGadgets/*`). В движке не запускалось (`PARTIAL`).

Страница описывает, в каком порядке загружаются и вызываются гаджеты `LuaRules`, как влияют `layer` и возврат `false`, какие команды перезагружают гаджеты и почему гаджет может не загрузиться.

## Порядок инициализации

```mermaid
flowchart TD
    G["Game::LoadLua"] --> R1["CLuaRules LoadFreeHandler"]
    R1 --> S["InitSynced: LuaRules/main.lua"]
    R1 --> U["InitUnsynced: LuaRules/draw.lua"]
    S --> GS["gadgets.lua: gadgetHandler:Initialize"]
    U --> GU["gadgets.lua: gadgetHandler:Initialize"]
    GS --> LS["LuaRules/Gadgets/*.lua в synced"]
    GU --> LU["те же файлы в unsynced"]
    LS --> I1["Filter enabled / return false"]
    LU --> I2["Filter enabled / return false"]
    I1 --> N1["InsertGadget -> Initialize"]
    I2 --> N2["InsertGadget -> Initialize"]
```

1. `CLuaRules` создаётся с именем `"LuaRules"` и наследует `CSplitLuaHandle`, то есть создаёт два независимых Lua-состояния: synced и unsynced.
2. `InitSynced` читает `LuaRules/main.lua`; если файл отсутствует или пуст — `KillLua()` и `false`. Затем создаётся synced Lua state, исполняется код и synced-обработчик регистрируется в `eventHandler`.
3. `InitUnsynced` читает `LuaRules/draw.lua`; он тоже обязателен и не может быть пустым. Создаётся unsynced Lua state, исполняется `draw.lua`, обработчик регистрируется в `eventHandler`.
4. Если оба файла содержат `VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)`, в каждом состоянии выполняется один и тот же `gadgets.lua` (из `springcontent.sdz`). `Script.GetName()` возвращает `"LuaRules"`, поэтому `GADGETS_DIR = "LuaRules/Gadgets/"`.
5. В конце `gadgets.lua` вызывается `gadgetHandler:Initialize()`. Он сканирует `Gadgets/*.lua`: `VFS.ZIP_ONLY` по умолчанию, `VFS.RAW_ONLY` при `Spring.IsDevLuaEnabled()`.
6. Файлы сортируются по `layer` (возрастание), затем по `orderList[name]` (в базовом менеджере пуст), затем по имени.
7. Каждый файл загружается `loadstring` в отдельную таблицу-окружение `gadget` (`setfenv(chunk, gadget)`); `return false` означает тихий отказ; `GetInfo()` (если есть) вызывается для `ghInfo`.
8. `InsertGadget` добавляет гаджет в списки call-in'ов, обновляет глобальные обёртки (`gadgetHandler:UpdateCallIns` → `Script.UpdateCallIn`) и только затем вызывает `gadget:Initialize()`. Поэтому `Initialize` уже может регистрировать действия и глобалы.

> В `gadgets.lua`, в отличие от `LuaHandler`/`widgets.lua`, нет файла конфигурации порядка/данных: `orderList` пуст. `LoadGadget` включает гаджет, если `info == nil` или `info.enabled` истинно (или если `orderList[name] > 0`). Дублирующиеся имена отклоняются. Поля `date`/`version` не сохраняются менеджером.

## Порядок вызова call-in'ов и слои

- В `gadgets.lua` списки вызовов хранятся в обратном порядке слоёв (`ArrayInsert`: `layer < v.layer` вставляет в конец) и обходятся `r_ipairs`. Итоговый порядок вызова: **низкий `layer` → высокий**.
- Обход в обратную сторону также позволяет гаджету вызвать `gadgetHandler:RemoveGadget()` прямо внутри своего call-in без сбоя итерации (комментарий в исходнике).
- Если гаджет возвращает `true` в call-in с булевым контрактом (`AllowCommand`, `CommandFallback`, `AllowUnitCreation`, `AllowUnitTransfer`, ...), менеджер возвращает это значение движку и может остановить цепочку. Проверяйте контракт конкретного call-in в [../lua-api/call-ins/index.md](../lua-api/call-ins/index.md).

## События и частоты

| Call-in | Когда вызывается | Источник |
|---|---|---|
| `Initialize()` | Один раз после загрузки файла и подключения call-in'ов | [`gadgets.lua#L480`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L480) |
| `GamePreload()` | До 0-го игрового кадра (кроме загрузки сохранения) | [`LuaHandle.cpp#L724`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L724) |
| `GameStart()` | При старте игры (не при загрузке сейва) | [`LuaHandle.cpp#L747`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L747) |
| `GameFrame(frameNum)` | Каждый симуляционный кадр (30/с) | [`LuaHandle.cpp#L869`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869) |
| `GameFramePost(frameNum)` | В конце симуляционного кадра | [`LuaHandle.cpp#L903`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L903) |
| `Shutdown()` | При выгрузке `LuaRules`; в `LuaGadgets` `gadgetHandler:Shutdown()` обходит `ShutdownList` в `r_ipairs` | [`gadgets.lua#L843`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L843), [`LuaHandle.cpp#L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L608) |
| `UnitCreated(unitID, unitDefID, unitTeam, builderID?)` | В момент создания юнита | [`LuaHandle.cpp#L1121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1121) |
| `UnitFinished` / `UnitDestroyed` / `UnitGiven` / `UnitTaken` | Завершение постройки, уничтожение, смена команды | [`LuaHandle.cpp#L1152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1152), [`LuaHandle.cpp#L1253`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1253), [`LuaHandle.cpp#L1291`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1291), [`LuaHandle.cpp#L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1320) |
| `TeamChanged` / `TeamDied` / `PlayerChanged` | Изменения команд/игроков | [`LuaHandle.cpp#L958`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L958), [`LuaHandle.cpp#L982`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L982) |
| `Allow*` (`AllowCommand`, `AllowUnitCreation`, ...) | Только synced; можно запретить/изменить действие | [`LuaHandleSynced.cpp#L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L608), [`LuaHandleSynced.cpp#L652`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L652) |
| `UnitPreDamaged` / `FeaturePreDamaged` / `ShieldPreDamaged` | Только synced; модификация урона/импульса | [`LuaHandleSynced.cpp#L1475`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1475) |
| `RecvFromSynced(...)` | Только unsynced; данные из `SendToUnsynced` | [`LuaHandleSynced.cpp#L179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L179) |
| `Draw*` / `Update` | Только unsynced (`draw.lua`) | [`LuaHandle.cpp#L2620`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2620), [`LuaHandle.cpp#L2927`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2927) |

## Удаление и управление

- `gadgetHandler:RemoveGadget()` доступен из обёртки гаджета; вызывает `Shutdown`, удаляет гаджет из списков, снимает глобалы и действия, чистит `CMDIDs`, обновляет регистрацию call-in'ов.
- `EnableGadget(name)` / `DisableGadget(name)` / `ToggleGadget(name)` есть только на полном `gadgetHandler` (нужен `GetInfo().handler = true` или свой код; в ограниченной обёртке их нет).
- В чате (при включённом cheat и `player == 0`) доступны команды `togglegadget`, `enablegadget`, `disablegadget`.
- `gadgetHandler:EnableGadget`/`DisableGadget` использует `orderList`, но не сохраняет его в файл — после перезагрузки состав гаджетов определяется содержимым `Gadgets/`.
- Перезагрузка `/luarules reload` требует cheat и выполняется не раньше первого кадра; она пересоздаёт `CLuaRules`. `/luarules reloadunsynced` перезагружает только unsynced-состояние. `/luarules scallins`/`ucallins` отключают/включают доставку call-in'ов для synced/unsynced без выгрузки состояния.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `LuaRules` не загрузился целиком, хотя `main.lua` корректен | Забыт или пуст `LuaRules/draw.lua` | Проверьте в `infolog.txt` ошибки `LuaRules Entry Point`/`Failed to load`; добавьте `LuaRules/draw.lua` с подключением менеджера |
| Гаджет не возвращает `false` в unsynced-части и вызывает synced-API | В `draw.lua` нет синхронизируемых функций вроде `Spring.CreateUnit`, `Spring.SetUnitRulesParam` | Добавьте `if not gadgetHandler:IsSyncedCode() then return false end` в synced-гаджет |
| Ошибка в synced-гаджете приводит к рассинхронизации | В `gadgets.lua` `SAFEWRAP = 0`, ошибка не изолируется автоматически | Проверяйте `infolog.txt`, тестируйте сетевой матч; не используйте недетерминированные операции |
| Гаджет исчез после ошибки в `Initialize` | Ошибка Lua в `Initialize` или call-in | Ищите `Failed to load:`/`Error in`; проверьте синтаксис `luac -p` и вызовы API |
| Два гаджета не загружаются одновременно | Одинаковый `GetInfo().name` | Менеджер пишет `Failed to load: ... (duplicate name)`; сделайте имена уникальными |
| Нельзя отключить/включить гаджет из кода | В ограниченной обёртке нет `EnableGadget`/`DisableGadget` | Верните `handler = true` из `GetInfo()` или используйте полный `gadgetHandler` |
| Недетерминированный результат в synced | `math.random` без synced-версии, `os.time`/`os.clock`, локальные файлы | В synced `math.random`/`randomseed` детерминированы, `os`/`io` недоступны; не читайте локальные настройки в правилах |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - `CLuaRules` создаётся с именем `"LuaRules"` и порядком `LUA_HANDLE_ORDER_RULES`; он наследует `CSplitLuaHandle`, который создаёт `syncedLuaHandle` и `unsyncedLuaHandle` ([`LuaRules.cpp#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [`LuaHandleSynced.h#L224`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L224)).
    - `InitSynced` читает `main.lua`; пустой файл вызывает `KillLua()`. `InitUnsynced` читает `draw.lua`; пустой файл также вызывает `KillLua()` ([`LuaHandleSynced.cpp#L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [`LuaHandleSynced.cpp#L2435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2435), [`LuaHandleSynced.cpp#L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L163)).
    - Выбор VFS-режима: `GetInitFileModes()` возвращает `SPRING_VFS_MOD_BASE` (`"Mb"`); `VFS.GAME` — синоним `SPRING_VFS_MOD`, `VFS.BASE` — `"b"`. Оба состояния загружаются в этом режиме, хотя unsynced может явно запросить raw-режимы через `VFS.*` ([`LuaRules.cpp#L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L62), [`LuaVFS.cpp#L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L157)).
    - `gadgets.lua` задаёт `SAFEWRAP = 0`, `HANDLER_DIR = 'LuaGadgets/'` и `GADGETS_DIR = Script.GetName():gsub('US$', '') .. '/Gadgets/'`; загрузка идёт через `VFS.Include` и `loadstring`/`pcall` ([`gadgets.lua#L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26), [`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145), [`gadgets.lua#L197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197)).
    - `gadgetHandler:Initialize()` в конце вызывает `gadgetHandler:InsertGadget(g)` для отсортированного списка; `UpdateCallIn` выставляет/снимает глобальные функции call-in'ов через `Script.UpdateCallIn` ([`gadgets.lua#L521`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L521), [`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145)).
    - `EnableGadget`/`DisableGadget`/`ToggleGadget`: загрузка/выгрузка по имени с обновлением `orderList`, без сохранения в файл; команды чата `togglegadget`/`enablegadget`/`disablegadget` обрабатываются в `GotChatMsg` при `player == 0` и `Spring.IsCheatingEnabled()` ([`gadgets.lua#L582`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L582), [`gadgets.lua#L602`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L602), [`gadgets.lua#L924`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L924)).
    - `/luarules reload` и `enable` требуют `cheatEnabled` и запуска после первого кадра; `scallins`/`ucallins` отключают/включают доставку call-in'ов; `reloadunsynced` вызывает `ReloadUnsynced()` ([`SyncedGameCommands.cpp#L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L311), [`SyncedGameCommands.cpp#L325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L325), [`SyncedGameCommands.cpp#L383`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L383)).

??? info "Источники и проверка достоверности"
    - Все ссылки в таблицах ведут на закреплённый коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
    - Статус `VERIFIED_SOURCE`: порядок вызовов и условия проверены по исходникам движка; примеры не запускались (`PARTIAL`).
    - См. также [`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405) и [`gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145).

## Связанные материалы

- [Обзор Gadgets](index.md) · [Gadget API](gadget-api.md) · [Synced и unsynced](synced-vs-unsynced.md) · [Обмен данными](communication.md)
- [Жизненный цикл виджета](../widgets/lifecycle.md) — сравнение с Widget lifecycle
- [Справочник call-in'ов](../lua-api/call-ins/index.md) · [Отладка Lua-ошибок](../debugging/lua-errors.md)

## Следующий шаг

Изучите [Gadget API](gadget-api.md) и [примеры гаджетов](examples.md), чтобы перейти к реальной игровой логике.

<div class="lesson-nav" markdown>

[← Обзор Gadgets](index.md){ .md-button }

[Далее: Gadget API →](gadget-api.md){ .md-button .md-button--primary .lesson-next }

</div>
