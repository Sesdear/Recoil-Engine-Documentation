# LuaRules и Gadgets

`LuaRules` — основной Lua-контекст игровой логики в Recoil. Он состоит из synced-части (`LuaRules/main.lua`), которая выполняется в симуляции на всех клиентах, и unsynced-части (`LuaRules/draw.lua`), которая работает локально для отрисовки/ввода и вспомогательных задач. [VERIFIED_SOURCE]

На этой странице объясняется, как загружается `LuaRules`, как устроены гаджеты поверх базового обработчика `gadgets.lua` и как написать свой первый гаджет.

## Что это такое

`LuaRules` — это split-контекст из двух независимых состояний Lua:

- **synced** (`main.lua`) — игровая логика, влияющая на симуляцию; выполняется одинаково на всех клиентах;
- **unsynced** (`draw.lua`) — локальная часть клиента (ввод, отрисовка, реакция на события synced-кода).

**Гаджет** — Lua-аддон, который базовый обработчик `gadgets.lua` загружает из каталога `LuaRules/Gadgets/` (или `LuaGaia/Gadgets/`) и вызывает у него call-in'ы. Важно: гаджеты не являются сущностями движка — движок знает только глобальные call-in'ы, а `gadgets.lua` — это Lua-конвенция базового контента, которую игра может заменить своим обработчиком. [VERIFIED_SOURCE]

## Зачем это нужно

В RTS-игре `LuaRules` решает задачи, которые движок не может знать заранее:

- подсчёт созданных юнитов и начисление награды;
- специальные правила матча (лимиты, условия победы, телепорты);
- синхронизация данных с интерфейсом через `SendToUnsynced`;
- хранение общей логики для нескольких гаджетов в `GG`.

Для интерфейса используется [luaui.md](luaui.md), а для анимаций юнитов — [unit-scripts.md](unit-scripts.md).

## Как это работает

### Загрузка и точки входа

| Что | Значение |
|---|---|
| Synced entry | `LuaRules/main.lua` |
| Unsynced entry | `LuaRules/draw.lua` |
| VFS mode | `SPRING_VFS_MOD_BASE` = `M` + `b`; в dev mode спереди добавляется `RAW` (`rMb`) |
| Условие загрузки | `CLuaRules::CanLoadHandler()` всегда `true` |
| Права | fullCtrl=true, fullRead=true, ctrl/read=ALL, select=ALL |
| Время жизни | создаётся в `CGame::LoadLua` в порядке `LuaRules` → `LuaGaia` → `LuaUI` |

[VERIFIED_SOURCE]

Оба файла обязательны: `InitSynced` читает `LuaRules/main.lua` и при пустом коде вызывает `KillLua()`; `InitUnsynced` аналогично требует `LuaRules/draw.lua`. Если одного из файлов нет/он пуст, `LuaRules` становится невалидным (оба состояния уничтожаются). [VERIFIED_SOURCE]

После выполнения entry-файла движок вызывает глобальную функцию `Initialize`, если она определена (`CLuaHandle::LoadCode`). Это относится и к `LuaRules/main.lua`, и к `LuaRules/draw.lua`. [VERIFIED_SOURCE]

### Гаджеты: уровень базового контента

Типичный `LuaRules/main.lua` (и `LuaRules/draw.lua`) в базовом контенте вызывает:

```lua
VFS.Include("LuaGadgets/gadgets.lua")
```

После подключения `gadgets.lua` в конце файла сам вызывает `gadgetHandler:Initialize()`. [VERIFIED_SOURCE]

`gadgets.lua` определяет:

- `GADGETS_DIR = Script.GetName():gsub('US$', '') .. '/Gadgets/'` (для `LuaRules` — `LuaRules/Gadgets/`, для `LuaGaia` — `LuaGaia/Gadgets/`); [VERIFIED_SOURCE]
- `VFSMODE = VFS.ZIP_ONLY` (или `VFS.RAW_ONLY`, если `Spring.IsDevLuaEnabled()`); [VERIFIED_SOURCE]
- `gadgetHandler` — менеджер списков call-in'ов, порядка, `GG` (shared table), `globals`, `CMDIDs`, `actionHandler`, `mouseOwner`; [VERIFIED_SOURCE]
- `gadgetHandler:Initialize()` — сканирует `GADGETS_DIR/*.lua` и загружает гаджеты. [VERIFIED_SOURCE]

Обратите внимание: `LuaRules/main.lua` и `LuaRules/draw.lua` подключают **один и тот же** `gadgets.lua` в двух разных Lua-состояниях. Гаджет будет загружен дважды (synced и unsynced); он сам должен проверить режим через `gadgetHandler:IsSyncedCode()` / `Script.GetSynced()`. [VERIFIED_SOURCE]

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

Поля таблицы:

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | имя файла без расширения | Имя гаджета; ключ для `orderList`, сортировки и проверки дублей. | `name = "My Gadget"` |
| `desc` | string | `""` | Описание для меню/подсказок. | `desc = "Считает юниты"` |
| `author` | string | `""` | Автор. | `author = "Author"` |
| `date` | string | не задано явно | Дата версии (конвенция). | `date = "2026"` |
| `license` | string | `""` | Лицензия. | `license = "GPL v2 or later"` |
| `layer` | number | `0` | Порядок вызова: меньше — раньше. | `layer = -10` |
| `enabled` | boolean | `false` | Включает гаджет при отсутствии записи в `orderList`. | `enabled = true` |
| `handler` | boolean | не задано | Даёт сырой `gadgetHandler` вместо ограниченной обёртки. | `handler = true` |
| `unsafe` | boolean | не задано | Базовый `gadgets.lua` игнорирует (`SAFEWRAP = 0`). | `unsafe = true` |

Обработка полей в `FinalizeGadget`:

- `GetInfo` для гаджета необязателен: при его отсутствии имя = basename файла, `layer = 0`; поля `desc`/`author`/`license`/`enabled` в `gi` не заполняются. Гаджет при этом **активен**, если для него не задан `orderList[name]` (условие `info == nil` в `InsertGadget` разрешает загрузку), и получает `orderList[name] = 12345`. [VERIFIED_SOURCE]
- `name`, `layer`, `desc`, `author`, `license`, `enabled` переносятся в `gi`; `gadget.ghInfo` — read-only proxy с `__index` и защищённой метатаблицей; [VERIFIED_SOURCE]
- `GetInfo().handler = true` даёт `gadget.gadgetHandler = self` (сырой менеджер); иначе используется ограниченная обёртка `NewGadget`; [VERIFIED_SOURCE]
- `ValidateGadget` проверяет пары `GetTooltip`/`IsAbove`, `TweakGetTooltip`/`TweakIsAbove`; при нарушении гаджет не загружается. [VERIFIED_SOURCE]
- Дубликат имени среди активных гаджетов отклоняется с сообщением `Failed to load: ... (duplicate name)`. [VERIFIED_SOURCE]

### Окружение гаджета

`NewGadget` создаёт таблицу `gadget` и копирует в неё `System` (таблицы движка `Spring`, `VFS`, `UnitDefs`, `gl`, `Script` и т.д., а также стандартные библиотеки и функции), затем:

```lua
gadget._G = _G          -- настоящая глобальная таблица; не путать с gadget
gadget.GG = self.GG     -- общий table гаджетов данного состояния
gadget.gadget = gadget  -- self reference
gadget.include = function(f) return VFS.Include(f, gadget, VFSMODE) end
gadget.gadgetHandler = { ... }
```

[VERIFIED_SOURCE]

`gadgetHandler`-обёртка предоставляет: `RaiseGadget`, `LowerGadget`, `RemoveGadget`, `GetViewSizes`, `GetHourTimer`, `IsSyncedCode`, `UpdateCallIn`, `RemoveCallIn`, `RegisterCMDID`, `RegisterGlobal`, `DeregisterGlobal`, `SetGlobal`, `AddChatAction`, `RemoveChatAction`, а в unsynced — ещё `AddSyncAction`/`RemoveSyncAction`; плюс `IsMouseOwner`/`DisownMouse`. [VERIFIED_SOURCE]

`GG` — обычная таблица, но **отдельная** в synced и unsynced состояниях (и отдельная в LuaGaia). Для связи между ними используйте `SendToUnsynced`/RulesParam/сообщения. [VERIFIED_SOURCE]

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

- Загрузка кода гаджета: `LoadGadget` читает `VFS.LoadFile(filename, VFSMODE)`, компилирует `loadstring(text, filename)`, выполняет `setfenv(chunk, gadget)`, затем `pcall(chunk)`. Синтаксическая ошибка/ошибка выполнения логируется и гаджет пропускается. [VERIFIED_SOURCE]
- Возврат `false` из чанка — «тихий отказ» без ошибки (часто используется для «гаджет только для unsynced»). [VERIFIED_SOURCE]
- Активность при загрузке определяется `orderList[name]` (если задан и >0 — активен; если 0 — выключен; если `nil` — по `info.enabled`, а при отсутствии `GetInfo` гаджет активен). По умолчанию новому активному гаджету без записи ставится `orderList[name]=12345`. [VERIFIED_SOURCE]
- Сортировка гаджетов: по `layer` (меньше — раньше), затем по `orderList[name]`, затем по `name`. Однако `ArrayInsert`/`r_ipairs` в базовом обработчике формируют списки в обратном порядке и обходят их с конца; при проектировании зависимостей проверяйте фактический порядок на своей версии обработчика. [VERIFIED_SOURCE]
- `InsertGadget`: `ArrayInsert` в общий список и в каждый call-in-список, `UpdateCallIns()` (создаёт глобальные обёртки и вызывает `Script.UpdateCallIn`), затем `gadget:Initialize()`, затем снова `UpdateCallIns()`. [VERIFIED_SOURCE]
- `RemoveGadget` вызывает `gadget:Shutdown()`, удаляет гаджет из списков/глобалов/командных ID, `UpdateCallIns()`. [VERIFIED_SOURCE]
- `gadgetHandler:Shutdown()` при завершении/выгрузке вызывает `Shutdown()` каждого активного гаджета. [VERIFIED_SOURCE]

### Динамическое подключение/отключение call-in'ов

- `gadgetHandler:UpdateCallIn(name)` удаляет `_G[name]`, если есть активные гаджеты — создаёт глобальную функцию-диспетчер, затем вызывает `Script.UpdateCallIn(name)`. [VERIFIED_SOURCE]
- `gadget.gadgetHandler:UpdateCallIn(name)` / `RemoveCallIn(name)` позволяют гаджету добавить/убрать свой обработчик конкретного call-in'а после загрузки; при этом список пересобирается и глобальная функция обновляется. [VERIFIED_SOURCE]
- Базовый список call-in'ов для гаджетов определён в `LuaGadgets/callins.lua` (`CALLIN_LIST`), включая `Initialize`, `Update`, `GameFrame`, `Unit*`, `Feature*`, `Projectile*`, `Draw*`, `RecvFromSynced`, `RecvLuaMsg`, `Allow*` и др. [VERIFIED_SOURCE]

### Обработка ошибок и безопасность базового обработчика

- В `gadgets.lua` `SAFEWRAP = 0`; функция `SafeWrapGadget` определена, но в `InsertGadget` не вызывается. Ошибка в call-in'е гаджета поднимается в глобальный диспетчер и логируется движком; автоматического удаления гаджета при ошибке нет (в отличие от виджетов). [VERIFIED_SOURCE]
- Для гаджета доступны `gadget.include(f)` (VFS.Include в окружение gadget) и `gadgetHandler:RegisterGlobal(name, value)` (защита от перезаписи существующих глобалов и call-in'ов). [VERIFIED_SOURCE]

## Практическая реализация гаджета

### Где разместить файлы

```text
MyGame.sdd/
├── LuaRules/
│   ├── main.lua                    -- VFS.Include("LuaGadgets/gadgets.lua")
│   ├── draw.lua                    -- VFS.Include("LuaGadgets/gadgets.lua")
│   └── Gadgets/
│       └── count_units.lua         -- ваш гаджет
```

Оба `main.lua` и `draw.lua` должны существовать и быть непустыми. После запуска матча гаджет появится в списке загруженных; проверьте `infolog.txt` на ошибки загрузки и запустите `/give` для создания юнита.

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

Разбор:

- `GetInfo` возвращает имя, слой и включённость; `layer = 0` ставит гаджет в общий порядок.
- `gadgetHandler:IsSyncedCode()` истинно только в synced-состоянии: там определяется `UnitCreated` и `GameFrame`.
- `SendToUnsynced` — глобальная synced-функция; первым аргументом передаётся тег, дальше — данные.
- В unsynced определяется `RecvFromSynced`, который базовый `gadgets.lua` вызывает с тегом и данными; `Spring.Echo` пишет в лог.
- В unsynced-ветке `lastCount` здесь только сохраняется; для реального HUD публикуйте его в `GG` (unsynced-таблицу гаджетов) или передавайте в виджет через `Script.LuaUI`.

Дополнительные проверенные примеры: [examples/gadget-counter.lua](examples/gadget-counter.lua) и [examples/calls-between-contexts.lua](examples/calls-between-contexts.lua).

## Специфика LuaRules API

- Synced `LuaRules` добавляет `Script.PermitHelperAIs(boolean)` — управляет `gs->noHelperAIs`. [VERIFIED_SOURCE]
- Unsynced `LuaRules` дополнительно получает `Spring.UnitRendering` и `Spring.FeatureRendering` (объектный рендеринг); в LuaGaia их нет. [VERIFIED_SOURCE]
- В `LuaRules` synced/unsynced есть глобальные `CallAsTeam`, `SendToUnsynced` (только synced), `COBSCALE`, `SYNCED` (только unsynced), `loadstring` (обёртка), `Script.GetCallInList`, `Script.DelayByFrames`, права и `Script.GetSynced()`/`Get*Ctrl*`. [VERIFIED_SOURCE]
- В synced-части доступны `LuaSyncedCtrl`, `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUICommand`, `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `Script`, `VFS`, `Engine`, `Game`, `CMD`, `CMDTYPE`, `COB`, `SFX`, `LOG`. [VERIFIED_SOURCE]
- В unsynced-части доступны `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUnsyncedRead`, `LuaUICommand`, `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `Script` (`LuaInterCall::PushEntriesUnsynced` + `LuaScream`), `debug` (stdlib + `LuaDebugExtra`), `gl`/`GL`, `Engine`/`Platform`/`Game`/`CMD`/`CMDTYPE`/`LOG`, `VFS` (unsynced: `RAW` разрешён), `SYNCED`; нет `LuaSyncedCtrl`. [VERIFIED_SOURCE]

## VFS mode и dev mode

- Entry-файлы `LuaRules/main.lua`, `LuaRules/draw.lua` загружаются в `M` + `b` (`VFS.GAME` + `VFS.BASE`), т.е. без `VFS.RAW` и без `VFS.MAP`/`VFS.MENU`; при `LuaDevMode=1` в начало добавляется `RAW`. [VERIFIED_SOURCE]
- Базовый `gadgets.lua` загружает файлы гаджетов в `VFS.ZIP_ONLY` (т.е. `GAME..MAP..MENU..BASE`) или `VFS.RAW_ONLY` при `Spring.IsDevLuaEnabled()`. Чтобы гаджет попал в архив, кладите его в `LuaRules/Gadgets/` (или `LuaGaia/Gadgets/`) внутри `.sd7`/`.sdz`/`.sdd`. [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `LuaRules` целиком не загрузился | Забыт или пуст `LuaRules/draw.lua`. | Создайте оба файла; движок уничтожает оба состояния при пустом любом из них. |
| `attempt to call field 'SendToUnsynced' (a nil value)` | Используется `Spring.SendToUnsynced`. | Вызывайте глобальную `SendToUnsynced`; `Spring.SendToUnsynced == nil`. |
| `attempt to call field 'CallAsTeam' (a nil value)` | Используется `Spring.CallAsTeam`. | Вызывайте глобальную `CallAsTeam`. |
| Гаджет не виден в списке | `enabled = false` при отсутствии `orderList`, либо `orderList[name] = 0`, либо имя дублируется. | Проверьте `GetInfo().enabled`, `orderList` и лог `Failed to load: ...`. |
| Гаджет без `GetInfo` «не работает» | Ожидалось, что без `GetInfo` он выключится, но на самом деле он активен; проблема в другом. | Проверьте лог и `GetInfo`/`orderList`; отсутствие `GetInfo` допустимо и включает гаджет по умолчанию. |
| `GG` пуст в unsynced | `GG` — отдельная таблица для каждого состояния. | Передавайте данные через `SendToUnsynced` или RulesParams. |
| `math.randomseed(os.time())` падает в synced | `os` отсутствует в synced. | Используйте синхронизированный seed и `math.random` (synced-обёртка `gsRNG`). |
| Ошибка гаджета повторяется и не исчезает | `SAFEWRAP = 0` в `gadgets.lua`: движок не удаляет гаджет. | Исправьте ошибку или оберните код в `pcall`; смотрите traceback в логе. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`CLuaRules` (`rts/Lua/LuaRules.cpp`).** Наследуется от `CSplitLuaHandle`; `GetInitFileModes()` возвращает `SPRING_VFS_MOD_BASE`; `GetInitSelectTeam()` — `AllAccessTeam`; `CanLoadHandler()` всегда `true`. `AddSyncedCode` добавляет `Script.PermitHelperAIs`, `AddUnsyncedCode` — `Spring.UnitRendering` и `Spring.FeatureRendering`. `SendToUnsynced`, `CallAsTeam`, `COBSCALE`, `SYNCED`, `Script.LuaRules` регистрируются в split-handle (`LuaHandleSynced.cpp`).

    **Загрузка (`CSplitLuaHandle`).** `InitSynced` читает `LuaRules/main.lua`, `InitUnsynced` — `LuaRules/draw.lua`; оба `LoadFile(..., modes)` с добавлением `RAW` при `GetDevMode()`. Пустой код вызывает `KillLua()`, который уничтожает synced и unsynced состояния. `CLuaHandle::LoadCode` выполняет entry-чанк и затем `RunCallInTraceback` для глобальной `Initialize`.

    **Регистрация API.** `CSyncedLuaHandle::Init` подключает `LuaUnsyncedCtrl`, `LuaSyncedCtrl`, `LuaSyncedRead`, `LuaUICommand`, `LuaUnitDefs`, `LuaWeaponDefs`, `LuaFeatureDefs`, `LuaInterCall::PushEntriesSynced`, `VFS`, константы `Engine`/`Game`/`CMD`/`CMDTYPE`/`COB`/`SFX`/`LOG`; `CUnsyncedLuaHandle::Init` — `LuaSyncedRead`, `LuaUnsyncedCtrl`, `LuaUnsyncedRead`, `SYNCED`, `gl`/`GL`, `LuaDebugExtra`, `LuaInterCall::PushEntriesUnsynced` + `LuaScream`.

    **`gadgets.lua`.** `GADGETS_DIR` строится как `Script.GetName():gsub('US$', '') .. '/Gadgets/'`; `VFSMODE` — `VFS.ZIP_ONLY` или `VFS.RAW_ONLY` при dev Lua. `LoadGadget` читает файл, компилирует `loadstring`, выполняет с `setfenv(chunk, gadget)` и `pcall(chunk)`; `false` из чанка — тихий отказ. `InsertGadget` вставляет в списки через `ArrayInsert` (обратный порядок + `r_ipairs`), обновляет call-in'ы, вызывает `gadget:Initialize()`, снова обновляет; `RemoveGadget` вызывает `Shutdown` и чистит списки/глобалы/CMDID. `SAFEWRAP = 0`.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Загрузка и API `LuaRules`: [LuaRules.cpp:22-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [LuaRules.cpp:38-70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L38), [Game.cpp:864-895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L864), [LuaHandle.cpp:535-553](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L535), [LuaHandleSynced.cpp:2405-2459](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [LuaRules.cpp:81-88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81), [LuaRules.cpp:125-135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L125), [LuaRules.cpp:91-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L91), [LuaHandleSynced.cpp:112-120](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L112), [LuaHandleSynced.cpp:494-496](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494), [LuaHandle.cpp:4514-4547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4514), [LuaHandleSynced.cpp:498-521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L498), [LuaHandleSynced.cpp:117-146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L117).
    - `gadgets.lua` и конвенция: [widgets-and-gadgets.md:27-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md#L27), [gadgets.lua:1-18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L1), [gadgets.lua:2297-2297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L2297), [gadgets.lua:26-28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26), [gadgets.lua:31-34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L31), [gadgets.lua:61-84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L61), [gadgets.lua:145-194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145), [gadgets.lua:95-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L95), [gadgets.lua:352-368](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L352), [gadgets.lua:361-376](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L361), [gadgets.lua:222-225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L222), [gadgets.lua:275-348](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L275), [gadgets.lua:380-388](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L380), [system.lua:14-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/system.lua#L14), [gadgets.lua:290-346](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L290), [wupget.md:8-13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L8), [gadgets.lua:71-71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L71), [gadgets.lua:197-220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197), [gadgets.lua:218-220](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L218), [gadgets.lua:255-269](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L255), [gadgets.lua:166-182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L166), [gadgets.lua:437-467](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L437), [gadgets.lua:113-127](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L113), [gadgets.lua:470-488](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L470), [gadgets.lua:491-516](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L491), [gadgets.lua:843-847](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L843), [gadgets.lua:521-540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L521), [gadgets.lua:301-306](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L301), [gadgets.lua:543-569](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L543), [callins.lua:14-225](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/callins.lua#L14), [gadgets.lua:20-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L20), [gadgets.lua:416-433](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L416), [gadgets.lua:757-766](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L757), [gadgets.lua:290-292](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L290).
    - VFS/dev mode: [LuaRules.cpp:62-65](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L62), [LuaHandleSynced.cpp:2521-2526](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2521), [LuaVFS.cpp:151-185](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L151), [LuaHandleSynced.cpp:2435-2459](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2435), [LuaHandleSynced.cpp:2462-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462), [wupget.md:10-13](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/wupget.md#L10), [LuaHandleSynced.cpp:1955-1960](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1955).

## Связанные материалы

- [synced-vs-unsynced.md](synced-vs-unsynced.md) — обмен данными между synced и unsynced.
- [luagaia.md](luagaia.md) — похожий split-контекст для карты.
- [luaui.md](luaui.md) — интерфейс и виджеты.
- [examples/gadget-counter.lua](examples/gadget-counter.lua) и [examples/calls-between-contexts.lua](examples/calls-between-contexts.lua) — примеры.
- [lua-cpp-interaction.md](lua-cpp-interaction.md) — как C++ вызывает call-in'ы.

## Следующий шаг

Перейдите к [LuaUI и виджетам](luaui.md); если вам нужны анимации юнитов — к [Lua Unit Scripts](unit-scripts.md).
