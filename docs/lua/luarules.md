# LuaRules и Gadgets

## Назначение

`LuaRules` — основной Lua-контекст игровой логики. Он состоит из synced-части (`LuaRules/main.lua`), которая выполняется в симуляции на всех клиентах, и unsynced-части (`LuaRules/draw.lua`), которая работает локально для отрисовки/ввода и вспомогательных задач. [VERIFIED_SOURCE] ([LuaRules.cpp:22-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405))

## Загрузка и точки входа

| Что | Значение |
|---|---|
| Synced entry | `LuaRules/main.lua` |
| Unsynced entry | `LuaRules/draw.lua` |
| VFS mode | `SPRING_VFS_MOD_BASE` = `M` + `b`; в dev mode спереди добавляется `RAW` (`rMb`) |
| Условие загрузки | `CLuaRules::CanLoadHandler()` всегда `true` |
| Права | fullCtrl=true, fullRead=true, ctrl/read=ALL, select=ALL |
| Время жизни | создаётся в `CGame::LoadLua` в порядке `LuaRules` → `LuaGaia` → `LuaUI` |

[VERIFIED_SOURCE] ([LuaRules.cpp:38-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [Game.cpp:864-895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L864), [LuaHandleSynced.cpp:2462-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462))

Оба файла обязательны: `InitSynced` читает `LuaRules/main.lua` и при пустом коде вызывает `KillLua()`; `InitUnsynced` аналогично требует `LuaRules/draw.lua`. Если одного из файлов нет/он пуст, `LuaRules` становится невалидным (оба состояния уничтожаются). [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:2405-2459](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405))

После выполнения entry-файла движок вызывает глобальную функцию `Initialize`, если она определена (`CLuaHandle::LoadCode`). Это относится и к `LuaRules/main.lua`, и к `LuaRules/draw.lua`. [VERIFIED_SOURCE] ([LuaHandle.cpp:535-553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535))

## Gadgets: уровень базового контента

Важно: **гаджеты не являются сущностями движка**. Движок знает только глобальные call-in'ы (`UnitCreated`, `GameFrame`, `Initialize` и т.д.). Гаджеты — это конвенция базового контента (`cont/base/springcontent/LuaGadgets/gadgets.lua`), которую игра может использовать или заменить своим обработчиком. [VERIFIED_SOURCE] ([widgets-and-gadgets.md:27-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md#L27), [gadgets.lua:1-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L1))

### Подключение

Типичный `LuaRules/main.lua` (и `LuaRules/draw.lua`) в базовом контенте вызывает:

```lua
VFS.Include("LuaGadgets/gadgets.lua")
```

После подключения `gadgets.lua` в конце файла сам вызывает `gadgetHandler:Initialize()`. [VERIFIED_SOURCE] ([gadgets.lua:2297-2297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L2297))

`gadgets.lua` определяет:

- `GADGETS_DIR = Script.GetName():gsub('US$', '') .. '/Gadgets/'` (для `LuaRules` — `LuaRules/Gadgets/`, для `LuaGaia` — `LuaGaia/Gadgets/`); [VERIFIED_SOURCE] ([gadgets.lua:26-28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26))
- `VFSMODE = VFS.ZIP_ONLY` (или `VFS.RAW_ONLY`, если `Spring.IsDevLuaEnabled()`); [VERIFIED_SOURCE] ([gadgets.lua:31-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L31))
- `gadgetHandler` — менеджер списков call-in'ов, порядка, `GG` (shared table), `globals`, `CMDIDs`, `actionHandler`, `mouseOwner`; [VERIFIED_SOURCE] ([gadgets.lua:61-84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L61))
- `gadgetHandler:Initialize()` — сканирует `GADGETS_DIR/*.lua` и загружает гаджеты. [VERIFIED_SOURCE] ([gadgets.lua:145-194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145))

Обратите внимание: `LuaRules/main.lua` и `LuaRules/draw.lua` подключают **один и тот же** `gadgets.lua` в двух разных Lua-состояниях. Гаджет будет загружен дважды (synced и unsynced); он сам должен проверить режим через `gadgetHandler:IsSyncedCode()` / `Script.GetSynced()`. [VERIFIED_SOURCE] ([gadgets.lua:95-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L95), [LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405))

### `gadget:GetInfo()`

```lua
function gadget:GetInfo()
  return {
    name    = "My Gadget",
    desc    = "Что делает гаджет",
    author  = "Author",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
    -- unsafe = true, -- не используется базовым gadgets.lua (SAFEWRAP=0)
    -- handler = true, -- даёт сырой доступ к gadgetHandler
  }
end
```

Обработка полей в `FinalizeGadget`:

- при отсутствии `GetInfo` имя = basename файла, `layer = 0`, `enabled = false` (гаджет будет неактивен, если не включён в `orderList`); [VERIFIED_SOURCE] ([gadgets.lua:352-368](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L352))
- `name`, `layer`, `desc`, `author`, `license`, `enabled` переносятся в `gi`; `gadget.ghInfo` — read-only proxy с `__index` и защищённой метатаблицей; [VERIFIED_SOURCE] ([gadgets.lua:361-376](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L361))
- `GetInfo().handler = true` даёт `gadget.gadgetHandler = self` (сырой менеджер); иначе используется ограниченная обёртка `NewGadget`; [VERIFIED_SOURCE] ([gadgets.lua:222-225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L222), [gadgets.lua:275-348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L275))
- `ValidateGadget` проверяет пары `GetTooltip`/`IsAbove`, `TweakGetTooltip`/`TweakIsAbove`; при нарушении гаджет не загружается. [VERIFIED_SOURCE] ([gadgets.lua:380-388](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L380))

### Окружение гаджета

`NewGadget` создаёт таблицу `gadget` и копирует в неё `System` (таблицы движка `Spring`, `VFS`, `UnitDefs`, `gl`, `Script` и т.д., а также стандартные библиотеки и функции), затем:

```lua
gadget._G = _G          -- настоящая глобальная таблица; не путать с gadget
gadget.GG = self.GG     -- общий table гаджетов данного состояния
gadget.gadget = gadget  -- self reference
gadget.include = function(f) return VFS.Include(f, gadget, VFSMODE) end
gadget.gadgetHandler = { ... }
```

[VERIFIED_SOURCE] ([gadgets.lua:275-348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L275), [system.lua:14-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/system.lua#L14))

`gadgetHandler`-обёртка предоставляет: `RaiseGadget`, `LowerGadget`, `RemoveGadget`, `GetViewSizes`, `GetHourTimer`, `IsSyncedCode`, `UpdateCallIn`, `RemoveCallIn`, `RegisterCMDID`, `RegisterGlobal`, `DeregisterGlobal`, `SetGlobal`, `AddChatAction`, `RemoveChatAction`, а в unsynced — ещё `AddSyncAction`/`RemoveSyncAction`; плюс `IsMouseOwner`/`DisownMouse`. [VERIFIED_SOURCE] ([gadgets.lua:290-346](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L290))

`GG` — обычная таблица, но **отдельная** в synced и unsynced состояниях (и отдельная в LuaGaia). Для связи между ними используйте `SendToUnsynced`/RulesParam/сообщения. [VERIFIED_SOURCE] ([wupget.md:8-13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L8), [gadgets.lua:71-71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L71))

### Жизненный цикл загрузки

```mermaid
flowchart TD
    A["VFS.Include('LuaGadgets/gadgets.lua')"] --> B["gadgetHandler:Initialize()"]
    B --> C["VFS.DirList(GADGETS_DIR, '*.lua', VFSMODE)"]
    C --> D["LoadGadget(file):\nVFS.LoadFile + loadstring + setfenv(chunk, gadget) + pcall(chunk)"]
    D --> E{"return false?"}
    E -->|да| F["тихий отказ (гаджет не загружен)"]
    E -->|нет| G["FinalizeGadget + ValidateGadget + duplicate name check"]
    G --> H{"orderList/name\nenabled?"}
    H -->|нет| I["orderList[name]=0; не активен"]
    H -->|да| J["сортировка: layer, orderList, name"]
    J --> K["InsertGadget: ArrayInsert -> UpdateCallIns -> gadget:Initialize() -> UpdateCallIns"]
```

- Загрузка кода гаджета: `LoadGadget` читает `VFS.LoadFile(filename, VFSMODE)`, компилирует `loadstring(text, filename)`, выполняет `setfenv(chunk, gadget)`, затем `pcall(chunk)`. Синтаксическая ошибка/ошибка выполнения логируется и гаджет пропускается. [VERIFIED_SOURCE] ([gadgets.lua:197-220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197))
- Возврат `false` из чанка — «тихий отказ» без ошибки (часто используется для «гаджет только для unsynced»). [VERIFIED_SOURCE] ([gadgets.lua:218-220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L218))
- Активность при загрузке определяется `orderList[name]` (если задан и >0 — активен; если 0 — выключен; если `nil` — по `info.enabled`). По умолчанию новому гаджету без записи ставится `orderList[name]=12345`. [VERIFIED_SOURCE] ([gadgets.lua:255-269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L255))
- Сортировка гаджетов: по `layer` (меньше — раньше), затем по `orderList[name]`, затем по `name`. Однако `ArrayInsert`/`r_ipairs` в базовом обработчике формируют списки в обратном порядке и обходят их с конца; при проектировании зависимостей проверяйте фактический порядок на своей версии обработчика. [VERIFIED_SOURCE] ([gadgets.lua:166-182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L166), [gadgets.lua:437-467](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L437), [gadgets.lua:113-127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L113))
- `InsertGadget`: `ArrayInsert` в общий список и в каждый call-in-список, `UpdateCallIns()` (создаёт глобальные обёртки и вызывает `Script.UpdateCallIn`), затем `gadget:Initialize()`, затем снова `UpdateCallIns()`. [VERIFIED_SOURCE] ([gadgets.lua:470-488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L470))
- `RemoveGadget` вызывает `gadget:Shutdown()`, удаляет гаджет из списков/глобалов/командных ID, `UpdateCallIns()`. [VERIFIED_SOURCE] ([gadgets.lua:491-516](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L491))
- `gadgetHandler:Shutdown()` при завершении/выгрузке вызывает `Shutdown()` каждого активного гаджета. [VERIFIED_SOURCE] ([gadgets.lua:843-847](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L843))

### Динамическое подключение/отключение call-in'ов

- `gadgetHandler:UpdateCallIn(name)` удаляет `_G[name]`, если есть активные гаджеты — создаёт глобальную функцию-диспетчер, затем вызывает `Script.UpdateCallIn(name)`. [VERIFIED_SOURCE] ([gadgets.lua:521-540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L521))
- `gadget.gadgetHandler:UpdateCallIn(name)` / `RemoveCallIn(name)` позволяют гаджету добавить/убрать свой обработчик конкретного call-in'а после загрузки; при этом список пересобирается и глобальная функция обновляется. [VERIFIED_SOURCE] ([gadgets.lua:301-306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L301), [gadgets.lua:543-569](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L543))
- Базовый список call-in'ов для гаджетов определён в `LuaGadgets/callins.lua` (`CALLIN_LIST`), включая `Initialize`, `Update`, `GameFrame`, `Unit*`, `Feature*`, `Projectile*`, `Draw*`, `RecvFromSynced`, `RecvLuaMsg`, `Allow*` и др. [VERIFIED_SOURCE] ([callins.lua:14-225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/callins.lua#L14))

### Обработка ошибок и безопасность базового обработчика

- В `gadgets.lua` `SAFEWRAP = 0`; функция `SafeWrapGadget` определена, но в `InsertGadget` не вызывается. Ошибка в call-in'е гаджета поднимается в глобальный диспетчер и логируется движком; автоматического удаления гаджета при ошибке нет (в отличие от виджетов). [VERIFIED_SOURCE] ([gadgets.lua:20-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L20), [gadgets.lua:416-433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L416), [gadgets.lua:470-488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L470))
- Для гаджета доступны `gadget.include(f)` (VFS.Include в окружение gadget) и `gadgetHandler:RegisterGlobal(name, value)` (защита от перезаписи существующих глобалов и call-in'ов). [VERIFIED_SOURCE] ([gadgets.lua:290-292](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L290), [gadgets.lua:757-766](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L757))

### Пример гаджета (synced + unsynced)

```lua
-- LuaRules/Gadgets/count_units.lua
function gadget:GetInfo()
  return {
    name = "Unit Counter",
    desc = "Считает созданные юниты и сообщает в unsynced",
    author = "Example",
    date = "2026",
    license = "GPL v2 or later",
    layer = 0,
    enabled = true,
  }
end

local count = 0

if gadgetHandler:IsSyncedCode() then
  function gadget:UnitCreated(unitID, unitDefID, teamID)
    count = count + 1
    SendToUnsynced("unit_count", count, unitID)
  end

  function gadget:GameFrame(frame)
    if frame % 30 == 0 then
      SendToUnsynced("unit_count_tick", count)
    end
  end
else
  local lastCount = 0

  function gadget:RecvFromSynced(tag, value)
    if tag ~= "unit_count" and tag ~= "unit_count_tick" then
      return
    end
    lastCount = value
    Spring.Echo("Units created:", lastCount)
  end
end
```

## Специфика LuaRules API

- Synced `LuaRules` добавляет `Script.PermitHelperAIs(boolean)` — управляет `gs->noHelperAIs`. [VERIFIED_SOURCE] ([LuaRules.cpp:81-88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81), [LuaRules.cpp:125-135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L125))
- Unsynced `LuaRules` дополнительно получает `Spring.UnitRendering` и `Spring.FeatureRendering` (объектный рендеринг); в LuaGaia их нет. [VERIFIED_SOURCE] ([LuaRules.cpp:91-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L91))
- В `LuaRules` synced/unsynced есть глобальные `CallAsTeam`, `SendToUnsynced` (только synced), `COBSCALE`, `SYNCED` (только unsynced), `loadstring` (обёртка), `Script.GetCallInList`, `Script.DelayByFrames`, права и `Script.GetSynced()`/`Get*Ctrl*`. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:112-120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L112), [LuaHandleSynced.cpp:494-496](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494), [LuaHandle.cpp:4514-4547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514))
- В synced-части доступны `LuaSyncedCtrl`, `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUICommand`, `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `Script`, `VFS`, `Engine`, `Game`, `CMD`, `CMDTYPE`, `COB`, `SFX`, `LOG`. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:498-521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L498))
- В unsynced-части доступны `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUnsyncedRead`, `LuaUICommand`, `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `Script` (`LuaInterCall::PushEntriesUnsynced` + `LuaScream`), `debug` (stdlib + `LuaDebugExtra`), `gl`/`GL`, `Engine`/`Platform`/`Game`/`CMD`/`CMDTYPE`/`LOG`, `VFS` (unsynced: `RAW` разрешён), `SYNCED`; нет `LuaSyncedCtrl`. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:117-146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L117))

## VFS mode и dev mode

- Entry-файлы `LuaRules/main.lua`, `LuaRules/draw.lua` загружаются в `M` + `b` (`VFS.GAME` + `VFS.BASE`), т.е. без `VFS.RAW` и без `VFS.MAP`/`VFS.MENU`; при `LuaDevMode=1` в начало добавляется `RAW`. [VERIFIED_SOURCE] ([LuaRules.cpp:62-65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L62), [LuaHandleSynced.cpp:2521-2526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2521))
- Базовый `gadgets.lua` загружает файлы гаджетов в `VFS.ZIP_ONLY` (т.е. `GAME..MAP..MENU..BASE`) или `VFS.RAW_ONLY` при `Spring.IsDevLuaEnabled()`. Чтобы гаджет попал в архив, кладите его в `LuaRules/Gadgets/` (или `LuaGaia/Gadgets/`) внутри `.sd7`/`.sdz`/`.sdd`. [VERIFIED_SOURCE] ([gadgets.lua:31-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L31), [LuaVFS.cpp:151-185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L151))

## Частые ошибки

- Забыть `draw.lua` — `LuaRules` целиком не загрузится, хотя `main.lua` может содержать ошибки/логи. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:2435-2459](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2435))
- Писать `Spring.SendToUnsynced`/`Spring.CallAsTeam` — таких полей нет; используйте глобальные `SendToUnsynced` (synced) и `CallAsTeam` (split). [VERIFIED_RUNTIME]
- Полагаться на `GG` как общий для synced/unsynced — это разные таблицы; используйте `SendToUnsynced`/RulesParams. [VERIFIED_SOURCE] ([wupget.md:10-13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L10))
- Делать `math.randomseed(os.time())` в synced — `os` там отсутствует, а `math.randomseed` в synced меняет `gsRNG` (детерминированный), синхронизация seed должна быть одинаковой на всех клиентах. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:1955-1960](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1955))

## См. также

- [synced-vs-unsynced.md](synced-vs-unsynced.md)
- [luagaia.md](luagaia.md)
- [examples/gadget-counter.lua](examples/gadget-counter.lua)
