# Жизненный цикл гаджета

**Статус:** `VERIFIED_SOURCE` (по `rts/Lua/LuaRules.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `cont/base/springcontent/LuaGadgets/*`). В движке не запускалось.

## Порядок инициализации

```mermaid
flowchart TD
    G[Game::LoadLua] --> R1[CLuaRules LoadFreeHandler]
    R1 --> S[InitSynced: LuaRules/main.lua]
    R1 --> U[InitUnsynced: LuaRules/draw.lua]
    S --> GS[gadgets.lua: gadgetHandler:Initialize]
    U --> GU[gadgets.lua: gadgetHandler:Initialize]
    GS --> LS[LuaRules/Gadgets/*.lua в synced]
    GU --> LU[те же файлы в unsynced]
    LS --> I1[Filter enabled / return false]
    LU --> I2[Filter enabled / return false]
    I1 --> N1[InsertGadget -> Initialize]
    I2 --> N2[InsertGadget -> Initialize]
```

1. `CLuaRules` создаётся с именем `"LuaRules"` и порядком `LUA_HANDLE_ORDER_RULES`; он наследует `CSplitLuaHandle`, то есть создаёт два независимых Lua-состояния ([`LuaRules.cpp#L38`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [`LuaHandleSynced.h#L224`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L224)).
2. `InitSynced` читает `LuaRules/main.lua`; если файл отсутствует или пуст — `KillLua()` и `false`. Затем создаётся synced Lua state и исполняется код; `eventHandler.AddClient(this)` регистрирует synced-обработчик событий ([`LuaHandleSynced.cpp#L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [`LuaHandleSynced.cpp#L532`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L532)).
3. `InitUnsynced` читает `LuaRules/draw.lua`; он тоже обязателен и не может быть пустым. Создаётся unsynced Lua state, исполняется `draw.lua`, обработчик регистрируется в `eventHandler` ([`LuaHandleSynced.cpp#L2435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2435), [`LuaHandleSynced.cpp#L163`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L163)).
4. Если оба файла содержат `VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)`, в каждом состоянии выполняется один и тот же `gadgets.lua` (в `VFS.BASE` — `springcontent.sdz`); при этом `Script.GetName()` возвращает `"LuaRules"`, поэтому `GADGETS_DIR = "LuaRules/Gadgets/"` ([`gadgets.lua#L27`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L27)).
5. В конце `gadgets.lua` вызывается `gadgetHandler:Initialize()` ([`gadgets.lua#L2297`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L2297)). Он сканирует `Gadgets/*.lua`: `VFS.ZIP_ONLY` по умолчанию, `VFS.RAW_ONLY` при `Spring.IsDevLuaEnabled()` ([`gadgets.lua#L31`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L31), [`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145)).
6. Файлы сортируются по `layer` (возрастание), затем по `orderList[name]` (в базовом менеджере пуст), затем по имени ([`gadgets.lua#L166`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L166)).
7. Каждый файл загружается `loadstring` в отдельную таблицу-окружение `gadget` (`setfenv(chunk, gadget)`); `return false` означает тихий отказ; `GetInfo()` (если есть) вызывается для `ghInfo` ([`gadgets.lua#L197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197), [`gadgets.lua#L212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L212)).
8. `InsertGadget` добавляет гаджет в списки call-in'ов, обновляет глобальные обёртки (`gadgetHandler:UpdateCallIns` → `Script.UpdateCallIn`) и только затем вызывает `gadget:Initialize()` ([`gadgets.lua#L480`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L480)). Поэтому `Initialize` уже может регистрировать действия/глобалы.

> В `gadgets.lua` в отличие от `LuaHandler`/`widgets.lua` нет файла конфигурации порядка/данных: `orderList` пуст, `LoadGadget` включает гаджет, если `info == nil` или `info.enabled` истинно (или если `orderList[name] > 0`) ([`gadgets.lua#L255`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L255)). Дублирующиеся имена отклоняются; `GetInfo()` в базовом gadget-менеджере формально не обязателен (при отсутствии используется basename и `layer=0`), но все официальные примеры его определяют.

## Порядок вызова call-in'ов и слои

- В `gadgets.lua` списки вызовов хранятся в обратном порядке слоёв (`ArrayInsert`: `layer < v.layer` вставляет в конец) и обходятся `r_ipairs` — результирующий порядок вызова: **низкий `layer` → высокий** ([`gadgets.lua#L420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L420), [`gadgets.lua#L114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L114), [`gadgets.lua#L881`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L881)).
- Обход в обратную сторону также позволяет гаджету вызвать `gadgetHandler:RemoveGadget()` прямо внутри своего call-in без сбоя итерации (комментарий в исходнике) ([`gadgets.lua#L106`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L106)).
- Если гаджет возвращает `true` в call-in с булевым контрактом (`AllowCommand`, `CommandFallback`, `AllowUnitCreation`, `AllowUnitTransfer`, ...), менеджер возвращает это значение движку и может остановить цепочку (см. реализации в `gadgets.lua`, например `AllowCommand`/`CommandFallback` около строк 1040–1500). Проверяйте контракт конкретного call-in в [../lua-api/call-ins/index.md](../lua-api/call-ins/index.md).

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

- `gadgetHandler:RemoveGadget()` доступен из обёртки гаджета; вызывает `Shutdown`, удаляет из списков, снимает глобалы и действия, чистит `CMDIDs`, обновляет регистрацию call-in'ов ([`gadgets.lua#L491`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L491)).
- `EnableGadget(name)`/`DisableGadget(name)`/`ToggleGadget(name)` — только на полном `gadgetHandler` (нужен `GetInfo().handler = true` или свой код; в обёртке их нет) ([`gadgets.lua#L582`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L582), [`gadgets.lua#L602`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L602)). В чате (host/cheat) доступны `togglegadget`, `enablegadget`, `disablegadget` ([`gadgets.lua#L924`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L924)).
- `gadgetHandler:EnableGadget`/`DisableGadget` использует `orderList`, но не сохраняет его в файл — после перезагрузки список гаджетов определяется содержимым `Gadgets/`.
- Перезагрузка `/luarules reload` (требует cheat и не до первого кадра) пересоздаёт `CLuaRules`; `/luarules reloadunsynced` перезагружает только unsynced-состояние; `/luarules scallins|ucallins` отключает/включает доставку call-in'ов для synced/unsynced без выгрузки состояния ([`SyncedGameCommands.cpp#L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L311), [`SyncedGameCommands.cpp#L325`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L325)).

## Типичные ошибки

- Забыт `LuaRules/draw.lua` — `LuaRules` не загрузится целиком, даже если `main.lua` корректен.
- Гаджет не возвращает `false` в unsynced-части, но пытается вызывать synced-only API (`Spring.CreateUnit`, `Spring.SetUnitRulesParam`) — в `draw.lua` таких функций нет.
- Ошибка в synced-гаджете может привести к рассинхронизации; при `gadgets.lua` `SAFEWRAP=0` ошибки не изолируются автоматически ([`gadgets.lua#L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L20)).
- Использование `math.random` без учёта synced-окружения: в synced-состоянии движок подменяет `math.random`/`math.randomseed` детерминированными версиями (`SyncedRandom`/`SyncedRandomSeed`) ([`LuaHandleSynced.cpp#L465`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L465)); локальные rand в unsynced не влияют на synced.
- `GetInfo().name` должен быть уникальным: дубликат отклоняется при загрузке.

## Ссылки

- [Обзор Gadgets](index.md) · [gadget-api.md](gadget-api.md) · [synced-vs-unsynced.md](synced-vs-unsynced.md) · [communication.md](communication.md)
- [../widgets/lifecycle.md](../widgets/lifecycle.md) — сравнение с Widget lifecycle
