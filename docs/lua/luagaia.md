# LuaGaia: Gaia-контроллер

`LuaGaia` — второй split-контекст (`CSplitLuaHandle`) наряду с `LuaRules`. Он предназначен для управления «нейтральным» миром и объектами Gaia-команды (например, фичами и объектами карты, не принадлежащими игрокам); код исполняется в synced и unsynced состояниях, как в `LuaRules`. [VERIFIED_SOURCE]

## Что это такое

**Gaia-команда** — специальная команда движка для нейтральных объектов. **LuaGaia** — отдельное Lua-окружение с двумя состояниями (synced `main.lua` и unsynced `draw.lua`), которое загружается из архива карты и обычно используется картами или играми для скриптов окружения.

## Зачем это нужно

Например, карта может содержать нейтральные турели, которые стреляют по проходящим юнитам, или скрипт, который считает фичи и меняет окружение. Выносить такую логику в `LuaRules` не всегда удобно: `LuaGaia` имеет собственный `selectTeam` (Gaia) и загружается вместе с картой.

## Как это работает

### Файлы входа и условие загрузки

| Параметр | Значение |
|---|---|
| Synced entry | `LuaGaia/main.lua` |
| Unsynced entry | `LuaGaia/draw.lua` |
| VFS mode | `SPRING_VFS_MOD SPRING_VFS_MAP_BASE` = `M` + `m` + `b` (`Mmb`) |
| Условие `CanLoadHandler()` | `gs->useLuaGaia && (vfsHandler->FileExists("LuaGaia/main.lua", CVFSHandler::Map) == 1 \|\| vfsHandler->FileExists("LuaGaia/draw.lua", CVFSHandler::Map) == 1)` |
| Modoption | `GAME\ModOptions\LuaGaia`, default `1` (`gs->useLuaGaia`) |
| Select team | `teamHandler.GaiaTeamID()` |
| Права | fullCtrl=true, fullRead=true, ctrl/read/readAllyTeam=ALL, select=GaiaTeamID |

[VERIFIED_SOURCE]

### Важная особенность `CanLoadHandler`

`CanLoadHandler()` проверяет наличие `LuaGaia/main.lua` или `LuaGaia/draw.lua` именно в секции `CVFSHandler::Map` (архив карты), а не в mod/base. Поэтому для включения LuaGaia карта должна содержать хотя бы один из этих файлов. После этого `Init` загружает `main.lua` и `draw.lua` через `LoadFile` с режимом `Mmb` (game, map, base) и требует **оба** файла непустыми (как и LuaRules): если одного нет, `KillLua` уничтожает оба состояния. [VERIFIED_SOURCE]

> Если вы используете Lua-код игры и хотите LuaGaia, проверяйте, что карта (или сборочный процесс) предоставляет `LuaGaia/main.lua` и `LuaGaia/draw.lua`. В базовом контенте `springcontent.sdz` их нет. [VERIFIED_SOURCE]

### Отличия от LuaRules

| Аспект | LuaRules | LuaGaia |
|---|---|---|
| `selectTeam` | `AllAccessTeam` | `teamHandler.GaiaTeamID()` |
| Условие загрузки | всегда (`CanLoadHandler() == true`) | `useLuaGaia` и файлы в секции Map |
| `AddSyncedCode` | `Script.PermitHelperAIs` | `return true` (ничего) |
| `AddUnsyncedCode` | `Spring.UnitRendering`, `Spring.FeatureRendering` | `return true` (ничего) |
| `Spring.UnitRendering`/`FeatureRendering` | есть (unsynced) | **нет** |
| `Script.PermitHelperAIs` | есть (synced) | **нет** |
| Остальной API | одинаковый (LuaSyncedCtrl/Read, LuaUnsyncedCtrl/Read, VFS, Script, UnitDefs и т.д.) | одинаковый |

[VERIFIED_SOURCE]

Локальная инвентаризация `inventory/lua-api.json` подтверждает: `gaia.synced` (936 уникальных имён) и `gaia.unsynced` (1079) не имеют собственных эксклюзивных API по сравнению с `rules.*`; разница только в отсутствии `rules`-эксклюзивных функций (`Script.PermitHelperAIs`, `Spring.UnitRendering.*`, `Spring.FeatureRendering.*`). [VERIFIED_SOURCE] (inventory)

### Взаимодействие с движком

- Gaia-команда — отдельная команда (`teamHandler.GaiaTeamID()`), поэтому LuaGaia-код может управлять юнитами Gaia, но `selectTeam` ограничивает выбор/выдачу приказов (при этом `fullCtrl=true`/`ctrlTeam=ALL` дают полный контроль в `CallAsTeam`/API; см. таблицу прав). [VERIFIED_SOURCE]
- В `LuaGaia` доступны те же механизмы `SYNCED`, `SendToUnsynced`/`RecvFromSynced`, `CallAsTeam`, `Script.LuaGaia` (в synced — сам себя; в unsynced — сам себя), `Script.LuaRules` (соответствующей syncedness) и `Script.LuaUI` (только unsynced). [VERIFIED_SOURCE]
- **Unit scripts**: `CLuaUnitScript` помнит, в каком handle (`LuaRules` или `LuaGaia`) он создан; `Serialize` сохраняет признак `isLuaGaia`; после загрузки сейва восстанавливает связь с соответствующим synced-handle. [VERIFIED_SOURCE]

## Практическая реализация

### Подключение обработчика гаджетов

Если `LuaGaia/main.lua`/`draw.lua` подключают `LuaGadgets/gadgets.lua`, то `GADGETS_DIR` будет `LuaGaia/Gadgets/`, а обработчик загрузит гаджеты из этого каталога. Гаджеты, написанные для LuaGaia, также проверяют `gadgetHandler:IsSyncedCode()`. [VERIFIED_SOURCE]

```lua
-- LuaGaia/main.lua (synced)
VFS.Include("LuaGadgets/gadgets.lua")

-- LuaGaia/draw.lua (unsynced)
VFS.Include("LuaGadgets/gadgets.lua")
```

Файлы должны лежать в архиве карты (секция Map); modoption `LuaGaia` должен быть включён. Проверьте загрузку в логе матча и убедитесь, что оба файла непусты.

### Пример: подсчёт фич в Gaia-гаджете

```lua
-- LuaGaia/Gadgets/gaia_features.lua
function gadget:GetInfo()
  return {
    name    = "Gaia Feature Counter",
    desc    = "Считает фичи и отправляет счёт в unsynced",
    author  = "Example",
    date    = "2026",
    license = "GPL v2 or later",
    layer   = 0,
    enabled = true,
  }
end

if gadgetHandler:IsSyncedCode() then
  local featureCount = 0

  function gadget:GameFrame(frame)
    if frame % 30 ~= 0 then return end
    local features = Spring.GetAllFeatures()
    featureCount = #features
    SendToUnsynced("gaia_feature_count", featureCount)
  end
else
  local lastCount = 0

  function gadget:RecvFromSynced(tag, value)
    if tag == "gaia_feature_count" then
      lastCount = value
      Spring.Echo("Gaia features:", lastCount)
    end
  end
end
```

Используемые API существуют в `gaia.synced`/`gaia.unsynced`: `Spring.GetAllFeatures` и `SendToUnsynced` (глобальная synced), `RecvFromSynced` (call-in unsynced). [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| **LuaGaia не загрузилась** | Modoption `LuaGaia` выключен, или ни одного из `main.lua`/`draw.lua` нет в архиве карты, или один из файлов пуст. | Проверьте `gs->useLuaGaia`, наличие файлов именно в секции Map и непустоту обоих файлов. [VERIFIED_SOURCE] |
| **Нет `LuaSyncedCtrl` в unsynced** | `draw.lua` не может создавать/изменять юниты. | Используйте synced-гаджет и `SendToUnsynced`. [VERIFIED_SOURCE] |
| **Попытка выбрать юнита не из Gaia** | `selectTeam` = GaiaTeamID. | Для временных прав используйте глобальный `CallAsTeam` (только split-контексты). [VERIFIED_SOURCE] |
| `Spring.UnitRendering` равен `nil` | Это эксклюзив unsynced `LuaRules`, в LuaGaia отсутствует. | Проверяйте `if Spring.UnitRendering then ... end` или перенесите код в LuaRules. |
| `Script.PermitHelperAIs` отсутствует | `AddSyncedCode` в LuaGaia пустой. | Не вызывайте эту функцию из Gaia. |
| Гаджет Gaia не найден | Файл лежит в `LuaRules/Gadgets/` вместо `LuaGaia/Gadgets/`. | Переместите в `LuaGaia/Gadgets/` карты. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`CLuaGaia` (`rts/Lua/LuaGaia.cpp`).** Наследуется от `CSplitLuaHandle`; `GetInitFileModes()` возвращает `SPRING_VFS_MOD | SPRING_VFS_MAP_BASE` (`Mmb`); `GetInitSelectTeam()` — `teamHandler.GaiaTeamID()`. `CanLoadHandler()` проверяет `gs->useLuaGaia` (modoption `GAME\ModOptions\LuaGaia`, default 1) и `FileExists("LuaGaia/main.lua"|"LuaGaia/draw.lua", CVFSHandler::Map)`. `Init` загружает оба файла через `LoadFile`; пустой файл приводит к `KillLua()`.

    **API.** `LuaGaia.h` переопределяет `AddSyncedCode`/`AddUnsyncedCode` как `return true`, поэтому `Script.PermitHelperAIs`, `Spring.UnitRendering`, `Spring.FeatureRendering` не регистрируются. Остальные наборы совпадают с `LuaRules` (`CSplitLuaHandle::Init`/`CUnsyncedLuaHandle::Init`).

    **Unit scripts.** `CLuaUnitScript` хранит `isLuaGaia` и в `Serialize` сохраняет признак; при загрузке сейва восстанавливает связь с synced-handle `LuaGaia`.

    **Взаимосвязи.** `Script` в LuaGaia содержит `LuaGaia`, `LuaRules` (через `LuaInterCall::PushEntriesSynced`/`PushEntriesUnsynced`) и `LuaUI` (только unsynced); `CallAsTeam` и `SendToUnsynced`/`SYNCED` работают так же, как в `LuaRules`.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Назначение и загрузка: [LuaGaia.cpp:16-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L16), [LuaGaia.cpp:18-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18), [LuaREADME.txt:1-11](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L1), [widgets-and-gadgets.md:16-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md#L16), [LuaHandleSynced.cpp:2405-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [GameSetup.cpp:634-635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L634).
    - Особенность `CanLoadHandler`: [LuaGaia.cpp:58-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L58), [VFSHandler.h:31-46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSHandler.h#L31), [LuaHandleSynced.cpp:2405-2459](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405), [LuaGaia.cpp:69-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L69), [CMakeLists.txt:110-150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/CMakeLists.txt#L110).
    - Отличия от LuaRules: [LuaRules.cpp:67-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L67), [LuaGaia.cpp:58-72](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L58), [LuaGaia.h:21-23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.h#L21), [LuaRules.cpp:81-110](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L81), [LuaGaia.cpp:63-66](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L63), [LuaHandleSynced.cpp:2462-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462).
    - Взаимодействие и unit scripts: [LuaHandleSynced.cpp:117-145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L117), [LuaHandleSynced.cpp:494-521](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L494), [LuaInterCall.cpp:131-145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L131), [LuaUnitScript.cpp:66-82](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L66), [LuaUnitScript.cpp:257-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L257).
    - Гаджеты и пример: [gadgets.lua:26-28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26), [gadgets.lua:145-194](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145), [gadgets.lua:95-99](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L95), [LuaSyncedRead.cpp:6933-6960](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6933), [LuaHandleSynced.cpp:2035-2060](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [LuaHandleSynced.cpp:184-201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L184), [LuaHandleSynced.cpp:2563-2653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2563).

## Связанные материалы

- [luarules.md](luarules.md) — основной split-контекст.
- [synced-vs-unsynced.md](synced-vs-unsynced.md) — synced/unsynced и `SendToUnsynced`.
- [contexts-overview.md](contexts-overview.md) — карта всех контекстов.
- [unit-scripts.md](unit-scripts.md) — unit-скрипты и их привязка к handle.

## Следующий шаг

Перейдите к [LuaUI и виджетам](luaui.md).
