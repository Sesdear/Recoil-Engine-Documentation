# API гаджетов (`LuaGadgets/gadgets.lua`)

**Статус:** `VERIFIED_SOURCE` для basecontent-менеджера `cont/base/springcontent/LuaGadgets/gadgets.lua` и официальных примеров. В движке не запускалось.

## Что реально существует в `2026.11.11`

| Метод/сущность | Статус | Комментарий |
|---|---|---|
| `gadget:GetInfo()` | `VERIFIED_SOURCE` | Соглашение base-менеджера; возвращает таблицу с `name`, `desc`, `author`, `license`, `layer`, `enabled` (и др.) |
| `gadgetHandler:IsSyncedCode()` | `VERIFIED_SOURCE` | В base `gadgets.lua` определяется как `SendToUnsynced ~= nil` ([`gadgets.lua#L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L96), [`gadgets.lua#L299`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L299)) |
| `gadgetHandler:RemoveGadget()` | `VERIFIED_SOURCE` | Доступен в обёртке гаджета; вызывает `Shutdown` и вычищает гаджет из всех списков |
| `gadget.gadgetHandler:UpdateCallIn(name)` / `RemoveCallIn(name)` | `VERIFIED_SOURCE` | Динамическое добавление/удаление call-in'а; проверяет имя по `CALLIN_LIST` |
| `gadget.gadgetHandler:AddChatAction(cmd, func, help)` / `RemoveChatAction(cmd)` | `VERIFIED_SOURCE` | Обработка `/luarules <cmd> ...` через `GotChatMsg`; help выводится по `help` |
| `gadget.gadgetHandler:AddSyncAction(cmd, func, help)` / `RemoveSyncAction(cmd)` | `VERIFIED_SOURCE` | Только в unsynced; обработчик `RecvFromSynced(cmd, ...)` по строковому ключу |
| `gadget.gadgetHandler:RegisterCMDID(id)` | `VERIFIED_SOURCE` | Регистрирует кастомный `CMD_ID` (id > 1000, без дублей; иначе `Script.Kill`) ([`gadgets.lua#L820`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L820)) |
| `gadget.gadgetHandler:RegisterGlobal` / `DeregisterGlobal` / `SetGlobal` | `VERIFIED_SOURCE` | Регистрирует глобал в `_G` окружения, запрещая перезапись существующих и `CALLIN_MAP` ([`gadgets.lua#L757`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L757)) |
| `gadget.gadgetHandler:GetViewSizes()` / `GetHourTimer()` / `IsMouseOwner()` / `DisownMouse()` | `VERIFIED_SOURCE` | Вспомогательные методы обёртки |
| `gadgetHandler:AddGadget(file)` | **`UNSUPPORTED`** | В базовом `gadgets.lua` такого метода нет; гаджеты загружаются сканированием `LuaRules/Gadgets/*.lua` или `EnableGadget`/`InsertGadget` |
| `gadgetHandler:AddSyncGadget` / `AddUnsyncedGadget` | **`UNSUPPORTED`** | Отсутствуют в `gadgets.lua` (`2026.11.11`) |
| `gadgetHandler:EnableGadget(name)` / `DisableGadget(name)` / `ToggleGadget(name)` / `FindGadget(name)` | `VERIFIED_SOURCE` | Есть на полном `gadgetHandler`; чтобы получить его в гаджете, верните `handler = true` из `GetInfo()` ([`gadgets.lua#L222`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L222)) |

> Проверка отсутствия `AddGadget`/`AddSyncGadget`/`AddUnsyncedGadget`: поиск по `cont/LuaGadgets`, `cont/base/springcontent/LuaGadgets`, `LuaHandler` и `rts` не находит этих имён; `gadgetHandler.gadgets` наполняется только в `gadgetHandler:Initialize()` по `VFS.DirList(GADGETS_DIR, "*.lua", VFSMODE)` ([`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145), [`gadgets.lua#L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L158)). Если нужен программный API `AddGadget`, его реализует сама игра или новый `LuaHandler` (см. ниже).

## Поля `GetInfo()`

`FinalizeGadget` копирует в `ghInfo` ([`gadgets.lua#L352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L352)):

| Поле | По умолчанию | Примечание |
|---|---|---|
| `name` | basename файла | Уникальное имя; дубликат => `Failed to load (duplicate name)` |
| `desc` | `""` | Описание (не `description`; в official examples используется `desc`) |
| `author` | `""` | Автор |
| `license` | `""` | Лицензия |
| `layer` | `0` | Порядок исполнения: меньший `layer` вызывается раньше (см. [lifecycle.md](lifecycle.md)) |
| `enabled` | `false` | Если `GetInfo` отсутствует или `enabled` истинно — гаджет активен (при пустом `orderList`) |
| `handler` | `false` | При `true` `gadget.gadgetHandler` заменяется на полный `gadgetHandler` ([`gadgets.lua#L222`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L222)) |
| `date` / `version` / `api` / `before` / `after` / `depend` | — | `FinalizeGadget` их не сохраняет; это поля `LuaHandler`, а не классического `LuaGadgets` |

`ghInfo` — read-only прокси: запись в него вызывает ошибку `ghInfo tables are read-only` ([`gadgets.lua#L378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L378)).

## Окружение `gadget`

`NewGadget` создаёт таблицу, доступную в файле как `gadget`, и копирует в неё `System` ([`gadgets.lua#L275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L275), [`LuaGadgets/system.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/system.lua)):

- `gadget`, `gadget._G` — сама таблица-окружение и глобальная таблица Lua;
- `gadget.GG` — общая таблица гаджетов **этого** Lua-состояния (`LuaRules` synced и unsynced имеют разные `GG`);
- `Spring`, `Script`, `VFS`, `Engine`, `Platform`, `Game`, `gl`, `GL`, `CMD`, `CMDTYPE`, `COB`, `SFX`, `LOG`, `Encoding`;
- `UnitDefs`, `UnitDefNames`, `FeatureDefs`, `FeatureDefNames`, `WeaponDefs`, `WeaponDefNames`;
- `COBSCALE`, `CallAsTeam`, `SendToUnsynced` (в unsynced равно `nil`), `SYNCED` (таблица есть только в unsynced);
- стандартные библиотеки Lua 5.1 (`table`, `string`, `math`, `coroutine`, ...), `print`, `pairs` (в synced — специальный `SyncedPairs`), `loadstring`, `setfenv`, `getfenv` и др.;
- `gadget.include(filename)` — `VFS.Include(filename, gadget, VFSMODE)`;
- обёртка `gadget.gadgetHandler` с методами из таблицы выше; при `GetInfo().handler = true` — полный `gadgetHandler`.

Пример использования действий и кастомного CMDID:

```lua
function gadget:GetInfo()
    return { name = "Chat And Cmd", desc = "Команда /luarules hello и CMD_ID", author = "Me",
             layer = 0, enabled = true, handler = false }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local customCmd = 1001

function gadget:Initialize()
    gadgetHandler:RegisterCMDID(customCmd)
    gadgetHandler:AddChatAction("hello", function(cmd, line, words, playerID)
        Spring.Echo("Hello from", playerID, "args:", line)
        return true
    end, " [text]: prints a greeting")
end

function gadget:Shutdown()
    gadgetHandler:RemoveChatAction("hello")
end
```

## Действия `AddChatAction` / `AddSyncAction`

- `AddChatAction(cmd, func, help)` регистрирует команду `/luarules <cmd> [args]` (и `/luagaia ...` в `LuaGaia`). Функция вызывается с `(cmd, msg, words, playerID)` и возвращает `true`, если команда обработана ([`actions.lua#L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L125), [`actions.lua#L201`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L201)).
- `AddSyncAction(cmd, func, help)` доступен только в unsynced-части (`not IsSyncedCode()`); он регистрирует обработчик для строкового первого аргумента `RecvFromSynced(cmd, ...)`. Функция вызывается с `(cmd, ...)` и должна вернуть `true`, чтобы остановить дальнейшую обработку ([`gadgets.lua#L329`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L329), [`actions.lua#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L236)).
- `Script.AddActionFallback`/`RemoveActionFallback` в synced-состоянии позволяют также зарегистрировать текстовую команду, которая не требует префикса `/luarules` (см. `cmd_nocost.lua`: `Script.AddActionFallback(cmd .. ' ', help)`) ([`cmd_nocost.lua#L65`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/cmd_nocost.lua#L65), [`LuaHandleSynced.cpp#L2064`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2064)).

## Альтернатива: `LuaHandler` для гаджетов

`cont/base/springcontent/LuaHandler/handler.lua` — универсальный менеджер аддонов. В базовой конфигурации он называет аддоны `widget`/`Widgets/` ([`handler.lua#L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L90), [`config.lua#L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L35)); тем не менее игра может подключить его и для `LuaRules`, задав в своём `LuaRules/config.lua` `handler.addonName = "gadget"`, `handler.AddonName = "Gadget"`, `handler.name = "gadgetHandler"` до `handler:Initialize()`. Тогда работают rev2-формат `if addon.InGetInfo then return {...} end`, `addon.Initialize`, поля `before/after/depend/api/unsafe`, `addon.AddAction`, `addon.RegisterGlobal`, `addon.Remove`, а загрузка файлов идёт через `handler:Load(filepath)` или сканирование `ADDON_DIRS` (включая `LuaRules/Gadgets/` при соответствующей конфигурации) ([`addonRevisions.lua#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L47), [`handler.lua#L572`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L572)). В базовых шаблонах Recoil для `LuaRules` используется именно `LuaGadgets/gadgets.lua`, а `LuaHandler` — для `LuaUI`.

## Ссылки

- [../lua-api/call-ins/index.md](../lua-api/call-ins/index.md) — полный список call-in'ов движка и их параметров.
- [../lua-api/synced-control/spring-01.md](../lua-api/synced-control/spring-01.md) — synced `Spring.*`.
- [`cont/base/springcontent/LuaGadgets/Gadgets/`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/README.txt) — официальные примеры гаджетов.
