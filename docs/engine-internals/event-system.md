# Система событий (`CEventHandler`, `CEventClient`)

> Источники: `rts/System/EventHandler.{h,cpp}`, `rts/System/EventClient.{h,cpp}`, `rts/System/Events.def`,
> `rts/Lua/LuaHandle.{h,cpp}`, `rts/Lua/LuaHandleSynced.{h,cpp}`, `rts/Lua/LuaCallInCheck.h`,
> `rts/Lua/LuaHandle.cpp` (`HasCallIn`, `UpdateCallIn`). Pinned commit
> `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Назначение

`CEventHandler` — центральная шина событий движка. Подписчики (`CEventClient`) — это C++-объекты (в первую очередь
Lua-хэндлы, а также, например, `CProjectileDrawer`); движок вызывает их виртуальные методы при симуляции,
рендере, вводе и т.д. События перечислены декларативно в `rts/System/Events.def` с флагами:

- `MANAGED_BIT` — событие управляется `CEventHandler` (есть список подписчиков);
- `UNSYNCED_BIT` — событие доставляется только unsynced-клиентам (synced-клиент не может его получить);
- `CONTROL_BIT` — возвращаемое значение может управлять поведением движка (остановить/разрешить/переопределить);
- `UNMANAGED` — внутренние события, не имеющие списка (`SETUP_UNMANAGED_EVENT`).

([Events.def:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Events.def#L24), [EventHandler.h:341](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.h#L341) — `VERIFIED_SOURCE`.)

## 2. `CEventClient`

`CEventClient` (`rts/System/EventClient.h:57`) — базовый класс подписчика:

- поля `name`, `order`, `synced_`, `autoLinkEvents`, `autoLinkedEvents`;
- `WantsEvent(eventName)` решает, подписан ли клиент на конкретное событие (для Lua — `HasCallIn(L, name)`);
- `GetReadAllyTeam()`/`GetFullRead()`/`CanReadAllyTeam(allyTeam)` — фильтрация событий по LOS/allyteam для
  чувствительных к видимости call-in (`UnitCreated`, `UnitDamaged`, `UnitEnteredLos` и т.п.);
- `RegisterLinkedEvents<T>()` — вспомогательный шаблон для автоматического связывания переопределённых
  виртуальных методов со списками событий;
- `autoLinkedEvents` — отсортированный по имени список пар `<eventName, overridden>`.

В C++-клиентах `synced_` задаётся в конструкторе; в Lua `CLuaHandle` наследует `CEventClient` и передаёт
`synced` в `luaContextData`.

## 3. `CEventHandler`: регистрация и порядок вызова

```mermaid
flowchart LR
  Def["Events.def<br/>SETUP_EVENT(name, props)"] --> Map["eventMap: name → EventInfo{list, bits}"]
  Def --> Lists["EventClientList listName"]
  Add["ec->WantsEvent(name)"] --> Insert["InsertEvent(ec, name)"]
  Insert --> Sort["ListInsert: сортировка по (order, name)"]
  Insert --> Reject{"ec->GetSynced() && event.UNSYNCED?"}
  Reject -- да --> Skip["отказ"]
  Call["eventHandler.GameFrame(...)"] --> Iter["ITERATE_EVENTCLIENTLIST: вызов по списку"]
```

- `CEventHandler::SetupEvents()` проходит по `Events.def`, создаёт `eventMap` (сортируется по имени) и списки
  `list##name`.
- `AddClient(ec)` добавляет `ec` в `handles` и для каждого `MANAGED` события, на которое `ec->WantsEvent(name)`
  вернул `true`, вызывает `InsertEvent(ec, name)`.
- `InsertEvent`:
  - находит `EventInfo` в `eventMap` (binary search);
  - если список отсутствует или имя не найдено — `false`;
  - **если `ec->GetSynced() && event.UNSYNCED_BIT` — отказ** (synced-клиент не получает unsynced-события);
  - иначе `ListInsert` в список.
- `ListInsert` вставляет клиента, сохраняя порядок по возрастанию `order`, а при равном `order` — по имени
  (`ec->GetOrder() < ecIt->GetOrder()`, затем `name`). Таким образом, порядок call-in задаётся константами
  `LUA_HANDLE_ORDER_*` (см. [lua-bindings.md](lua-bindings.md)) и именами.
- `RemoveClient(ec)` удаляет из `handles` и всех списков; `mouseOwner` сбрасывается, если совпадал.
- `GetEventList(list)` возвращает все имена событий из `eventMap`; `IsKnown`, `IsManaged`, `IsUnsynced`,
  `IsController` — проверки по флагам.
- `ITERATE_EVENTCLIENTLIST(name, ...)`: предохраняется от удаления клиента во время вызова (проверяет
  `i < list.size() && ec == list[i]`).
- `ITERATE_ALLYTEAM_EVENTCLIENTLIST` / `ITERATE_UNIT_ALLYTEAM_EVENTCLIENTLIST`: перед вызовом проверяют
  `ec->CanReadAllyTeam(allyTeam)`.
- Control-события (`ControlIterateDefTrue`/`ControlIterateDefFalse`): агрегируют логические результаты всех
  клиентов (`bool result = true; result &= ec->...` для «разрешающих»; `result |= ...` для «перехватывающих»);
  цикл также защищён от удаления клиента.
  ([EventHandler.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L63), [EventHandler.cpp:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L146), [EventHandler.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.cpp#L200), [EventHandler.h:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.h#L392) — `VERIFIED_SOURCE`.)

## 4. Категории событий

### 4.1 Synced (симуляция)

Примеры из `Events.def`: `Load`, `GamePreload`, `GameStart`, `GameLoaded`, `GameOver`, `GamePaused`, `GameFrame`,
`GameFramePost`, `TeamDied`, `TeamChanged`, `ResourceExcess` (control), `PlayerChanged/Added/Removed` (помечены
`UNSYNCED_BIT`), `UnitCreated/Finished/...`, `UnitDamaged`, `UnitEnteredLos/LeftLos`, `UnitCommand`, `UnitIdle`,
`FeatureCreated/Destroyed`, `ProjectileCreated/Destroyed`, `Explosion` (control), `StockpileChanged`,
`AllowCommand`/`CommandFallback`/`AllowUnit*`/`AllowFeature*`/`AllowResource*`/`AllowWeaponTarget*`/`UnitPreDamaged`/
`FeaturePreDamaged`/`ShieldPreDamaged`/`TerraformComplete`/`MoveCtrlNotify` (control), `GameID` и др.
([Events.def:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Events.def#L24) — `VERIFIED_SOURCE`).

### 4.2 Unsynced (UI/рендер/ввод)

`Save`, `UnsyncedHeightMapUpdate`, `Update`, `UpdateTimeOffset` (control), `NanoParticleUpdate`,
`KeyBindingsChanged`, `KeyMapChanged`, `KeyPress`, `KeyRelease`, `TextInput`, `TextEditing`, `MouseMove`,
`MousePress`, `MouseRelease`, `MouseWheel`, `IsAbove`, `GetTooltip`, `Download*`, `LastMessagePosition`,
`DefaultCommand`, `ActiveCommandChanged`, `CameraRotationChanged`, `CameraPositionChanged`, `MiniMap*`,
`CommandNotify`, `AllowQuit`, `AddConsoleLine`, `GroupChanged`, `GameSetup`, `WorldTooltip`, `MapDrawCmd`,
`SunChanged`, `ViewResize`, многочисленные `Draw*` (`DrawGenesis`, `DrawWorld`, `DrawWorldPreUnit`, ...,
`DrawScreenEffects`, `DrawScreenPost`, `DrawInMiniMap`, `DrawOpaqueUnitsLua`, ...), `RenderUnit*`, `RenderFeature*`,
`RenderProjectile*`, `GameProgress`, `FontsChanged`.
([Events.def:101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Events.def#L101) — `VERIFIED_SOURCE`).

`CLuaHandle::WantsEvent` возвращает `HasCallIn(L, name)`; для Lua-хэндла call-in существует, если глобальная
функция с таким именем определена в состоянии. `UpdateCallIn(L, name)` пересчитывает/регистрирует call-in
(используется `Script.UpdateCallIn` и при загрузке). Имена могут быть с префиксом `widget:`/`gadget:` при
определении, но движок ищет глобальную функцию по имени события (`HasCallIn`).
([LuaHandle.cpp:686](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L686), [LuaHandle.cpp:709](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L709) — `VERIFIED_SOURCE`).

## 5. Как события попадают в симуляцию и рендер

- `CGame::SimFrame()` вызывает `eventHandler.GameFrame(gs->frameNum)` после `UpdatePreFrame` и до обновления
  юнитов, а `eventHandler.GameFramePost(...)` — после всех подсистем
  ([Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741) — `VERIFIED_SOURCE`).
- Внутри обновления юнитов/снарядов/оружия движок вызывает `eventHandler.UnitDestroyed`, `UnitDamaged`,
  `AllowUnitCreation`, `Explosion`, `ProjectileDestroyed` и т.п. из соответствующих подсистем; эти методы
  маршрутизируются в списки `CEventHandler`.
- `CGame::Draw()` вызывает `eventHandler.DrawGenesis`, `WorldDrawer` — `DrawWorldPreUnit`/`DrawWorld`,
  `CGame::Draw` — `DrawScreenEffects`/`DrawScreenPost` ([Game.cpp:1488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1488), [WorldDrawer.cpp:323](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L323) — `VERIFIED_SOURCE`).
- `CGame::UpdateUnsynced()` вызывает `eventHandler.Update()`; `CGame::Update()` — `SendClientProcUsage`/сеть
  (события `Pong`, `GameProgress` — из `ClientReadNet`).
- `CEventHandler::CollectGarbage(forced)` вызывается из `SimFrame`/`JobDispatcher` и доставляется всем
  клиентам (Lua реализует свой GC в `CLuaHandle::CollectGarbage`).

## 6. Синхронные/несинхронные разделения и Lua

- У `LuaRules` и `LuaGaia` — раздельные synced/unsynced состояния (`CSplitLuaHandle`); synced-экземпляр
  зарегистрирован в `eventHandler` как `synced=true`, unsynced — как `synced=false`. Synced-клиент не получит
  `UNSYNCED`-события (например, `Update`, `Draw*`, ввод) — это гарантирует `InsertEvent`.
- Unsynced-клиент может получать synced-события? `UNSYNCED_BIT` не запрещает unsynced-клиенту быть в списке;
  `CLuaHandle` unsynced части LuaRules/LuaGaia получает события, для которых у него есть call-in, но многие
  synced-события фильтруются внутри Lua-реализации (`LUA_CALL_IN_CHECK`/`GetHandleSynced`). `LuaUI` — полностью
  unsynced.
- `LUA_CALL_IN_CHECK`/`LUA_CALL_IN_CHECK_NAMED` (в `rts/Lua/LuaCallInCheck.h`) проверяет, что вызов происходит
  в корректном контексте (synced/unsynced/`running`), и отбрасывает/логирует нарушения; точные правила зависят от
  макроса и контекста. См. [lua-bindings.md](lua-bindings.md).
- `GetReadAllyTeam()` фильтрует события юнитов/фич для виджетов/гаджетов, не имеющих `FullRead`:

  ```cpp
  // EventHandler.h:392
  #define ITERATE_ALLYTEAM_EVENTCLIENTLIST(name, allyTeam, ...) \
      for (...) { if (ec->CanReadAllyTeam(allyTeam)) ec->name(__VA_ARGS__); ... }
  ```

  Поэтому unsynced-клиент не получит `UnitDamaged`/`UnitCreated` вражеского юнита вне LOS, если его
  `readAllyTeam` — своя команда; synced-клиенты обычно имеют `readAllyTeam=AllAccessTeam`.
  ([EventHandler.h:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventHandler.h#L392) — `VERIFIED_SOURCE`).

## 7. Точки расширения

- C++: наследуйте `CEventClient` (передайте `name`, `order`, `synced`), переопределите нужные виртуальные методы,
  зарегистрируйте объект `eventHandler.AddClient(this)` (обычно в конструкторе/Init, удаление — в деструкторе
  `CEventClient::~CEventClient` вызывает `RemoveClient`). Для автоподписки можно использовать
  `RegisterLinkedEvents<T>()`.
- Lua: определите глобальную функцию `function GameFrame(frameNum) ... end` (или `widget:...`/`gadget:...` для
  документации/семантики; фактическое имя call-in — `GameFrame`) в соответствующем контексте; `WantsEvent`
  определит наличие функции.
- Новый тип события: добавьте `SETUP_EVENT(Name, флаги)` в `Events.def`, метод в `CEventHandler`/`CEventClient`
  (или используйте существующий шаблон), затем вызывайте `eventHandler.Name(...)` из подсистемы.
  Подробнее — [extension-points.md](extension-points.md) (раздел
  extension-points).

## 8. Ограничения

- `CEventClient` не является потокобезопасным: добавление/удаление/вызов происходят в основном (или загрузочном)
  потоке; `eventHandler` не имеет внутренней блокировки списков.
- Изменение списка во время итерации (удаление клиента) обрабатывается макросами, но добавление новых клиентов
  во время итерации может быть не видно текущему циклу.
- Порядок вызова зависит от `order` и имени; не полагайтесь на нестабильный порядок разных Lua-хэндлов с
  одинаковым `order`, кроме документированных констант `LUA_HANDLE_ORDER_*`.
- `Call-in`-имена чувствительны к регистру; ошибка в имени приводит к тому, что `WantsEvent` вернёт false и
  call-in не будет вызван (частая причина «не работает Lua call-in»).
