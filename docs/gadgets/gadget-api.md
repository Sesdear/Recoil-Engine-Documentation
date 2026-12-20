# API гаджетов (`LuaGadgets/gadgets.lua`)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для basecontent-менеджера `cont/base/springcontent/LuaGadgets/gadgets.lua` и официальных примеров. В движке примеры не запускались (`PARTIAL`).

Страница описывает, какие методы реально доступны гаджету в `LuaRules`, как устроены `GetInfo()`, окружение `gadget`, обёртка `gadgetHandler`, чат-команды, синхронизация и регистрация `CMD_ID` в Recoil `2026.11.11`.

## Обзор доступных методов

| Метод/сущность | Статус | Комментарий |
|---|---|---|
| `gadget:GetInfo()` | `VERIFIED_SOURCE` | Соглашение base-менеджера; возвращает таблицу с `name`, `desc`, `author`, `license`, `layer`, `enabled` (и др.) |
| `gadgetHandler:IsSyncedCode()` | `VERIFIED_SOURCE` | В base `gadgets.lua` определяется как `SendToUnsynced ~= nil` ([`gadgets.lua#L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L96), [`gadgets.lua#L299`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L299)) |
| `gadgetHandler:RemoveGadget()` | `VERIFIED_SOURCE` | Доступен в обёртке гаджета; вызывает `Shutdown` и удаляет гаджет из всех списков |
| `gadget.gadgetHandler:UpdateCallIn(name)` / `RemoveCallIn(name)` | `VERIFIED_SOURCE` | Динамическое добавление/удаление call-in'а; проверяет имя по `CALLIN_LIST` |
| `gadget.gadgetHandler:AddChatAction(cmd, func, help)` / `RemoveChatAction(cmd)` | `VERIFIED_SOURCE` | Обработка `/luarules <cmd> ...` через `GotChatMsg`; `help` выводится по команде `/luarules help <cmd>` |
| `gadget.gadgetHandler:AddSyncAction(cmd, func, help)` / `RemoveSyncAction(cmd)` | `VERIFIED_SOURCE` | Только в unsynced; обработчик `RecvFromSynced(cmd, ...)` по строковому ключу |
| `gadget.gadgetHandler:RegisterCMDID(id)` | `VERIFIED_SOURCE` | Регистрирует кастомный `CMD_ID` (`id > 1000`, без дублей; иначе `Script.Kill`) |
| `gadget.gadgetHandler:RegisterGlobal` / `DeregisterGlobal` / `SetGlobal` | `VERIFIED_SOURCE` | Регистрирует глобал в `_G` окружения, запрещая перезапись существующих и `CALLIN_MAP` |
| `gadget.gadgetHandler:GetViewSizes()` / `GetHourTimer()` / `IsMouseOwner()` / `DisownMouse()` | `VERIFIED_SOURCE` | Вспомогательные методы обёртки; `GetHourTimer` в базовом `gadgets.lua` возвращает локальный `hourTimer`, который там не обновляется |
| `gadgetHandler:AddGadget(file)` | **`UNSUPPORTED`** | В базовом `gadgets.lua` такого метода нет; гаджеты загружаются сканированием `LuaRules/Gadgets/*.lua` или `EnableGadget`/`InsertGadget` |
| `gadgetHandler:AddSyncGadget` / `AddUnsyncedGadget` | **`UNSUPPORTED`** | Отсутствуют в `gadgets.lua` (`2026.11.11`) |
| `gadgetHandler:EnableGadget(name)` / `DisableGadget(name)` / `ToggleGadget(name)` / `FindGadget(name)` | `VERIFIED_SOURCE` | Есть только на полном `gadgetHandler`; чтобы получить его в гаджете, верните `handler = true` из `GetInfo()` ([`gadgets.lua#L222`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L222)) |

> Проверка отсутствия `AddGadget`/`AddSyncGadget`/`AddUnsyncedGadget`: поиск по `cont/LuaGadgets`, `cont/base/springcontent/LuaGadgets`, `LuaHandler` и `rts` не находит этих имён.

Таблица `gadgetHandler.gadgets` наполняется только в `gadgetHandler:Initialize()` по `VFS.DirList(GADGETS_DIR, "*.lua", VFSMODE)` ([`gadgets.lua#L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145), [`gadgets.lua#L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L158)). Если нужен программный API `AddGadget`, его реализует сама игра или `LuaHandler`.

## `GetInfo()`: назначение, поля, ограничения

**Назначение.** `GetInfo()` возвращает метаданные гаджета для менеджера (`FinalizeGadget`). Он вызывается при загрузке файла и не является обычным call-in'ом с аргументами.

**Сигнатура:** `function gadget:GetInfo() -> table`.

`FinalizeGadget` копирует в `ghInfo` следующие поля ([`gadgets.lua#L352`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L352)):

| Поле | Тип | По умолчанию | Назначение и ограничения |
|---|---|---|---|
| `name` | string | имя файла (`basename`) | Уникальное имя; дубликат загруженного активного гаджета отвергается (`Failed to load ... (duplicate name)`) |
| `desc` | string | `""` | Описание; в официальных примерах именно `desc`, не `description` |
| `author` | string | `""` | Автор |
| `license` | string | `""` | Лицензия |
| `layer` | number | `0` | Порядок исполнения: меньший `layer` вызывается раньше |
| `enabled` | boolean | `false` | Если `GetInfo` отсутствует или `enabled` истинно — гаджет активен (при пустом `orderList`) |
| `handler` | boolean | `false` | При `true` `gadget.gadgetHandler` заменяется на полный `gadgetHandler` |
| `date` / `version` / `api` / `before` / `after` / `depend` | — | не сохраняются | `FinalizeGadget` их не копирует; это поля `LuaHandler`, а не классического `LuaGadgets` |

**Ограничения:**

- `ghInfo` — read-only прокси: запись в него вызывает ошибку `ghInfo tables are read-only` ([`gadgets.lua#L378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L378)).
- `GetInfo()` вызывается до `FinalizeGadget`; ошибка внутри `GetInfo()` приведёт к ошибке загрузки.
- `date` встречается в официальных примерах, но в базовом менеджере не сохраняется.

## Окружение `gadget`

`NewGadget` создаёт таблицу, доступную в файле как `gadget`, и копирует в неё `System` ([`gadgets.lua#L275`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L275), [`LuaGadgets/system.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/system.lua)):

- `gadget`, `gadget._G` — сама таблица-окружение и глобальная таблица Lua;
- `gadget.GG` — общая таблица гаджетов **этого** Lua-состояния (`LuaRules` synced и unsynced имеют разные `GG`);
- `Spring`, `Script`, `VFS`, `Engine`, `Platform`, `Game`, `gl`, `GL`, `CMD`, `CMDTYPE`, `COB`, `SFX`, `LOG`, `Encoding`;
- `UnitDefs`, `UnitDefNames`, `FeatureDefs`, `FeatureDefNames`, `WeaponDefs`, `WeaponDefNames`;
- `COBSCALE`, `CallAsTeam`, `SendToUnsynced` (в unsynced равно `nil`), `SYNCED` (таблица есть только в unsynced);
- стандартные библиотеки Lua 5.1 (`table`, `string`, `math`, `coroutine`, ...), `print`, `pairs` (в synced — специальный `SyncedPairs`), `loadstring`, `setfenv`, `getfenv` и др.;
- `gadget.include(filename)` — `VFS.Include(filename, gadget, VFSMODE)`;
- обёртка `gadget.gadgetHandler` с методами из таблиц ниже; при `GetInfo().handler = true` — полный `gadgetHandler`.

**Ограничение контекста:** в synced-состоянии `gl`/`GL`/`io`/`os` равны `nil`; `AddSyncAction` определён только в unsynced-обёртке. Один и тот же файл исполняется в обоих состояниях, поэтому проверяйте `gadgetHandler:IsSyncedCode()`.

## Методы и сигнатуры

### `gadgetHandler:IsSyncedCode()`

- **Назначение:** проверить, в каком состоянии исполняется файл.
- **Сигнатура:** `gadgetHandler:IsSyncedCode() -> boolean`.
- **Контекст:** synced и unsynced. В base `gadgets.lua` возвращает `SendToUnsynced ~= nil`: `true` в synced, `false` в unsynced.
- **Ограничения:** не путайте с `Script.GetSynced()` (тот возвращает synced-флаг конкретного Lua-состояния, но в LuaUI/меню ведёт себя иначе; для гаджетов используйте `IsSyncedCode`).

### `gadgetHandler:RemoveGadget()`, `UpdateCallIn`, `RemoveCallIn`

- **Сигнатуры:** `gadgetHandler:RemoveGadget()`, `gadgetHandler:UpdateCallIn(name)`, `gadgetHandler:RemoveCallIn(name)`.
- **Назначение:** выгрузить гаджет из текущего состояния (вызывает `Shutdown`, чистит списки, глобалы, действия и `CMDIDs`) или включить/выключить отдельный call-in без перезагрузки файла.
- **Контекст:** доступны в обёртке `gadget.gadgetHandler` в обоих состояниях.
- **Ограничения:** `UpdateCallIn`/`RemoveCallIn` проверяют имя по `CALLIN_LIST`; повторное удаление или неизвестное имя пишется в лог.

### `AddChatAction` / `RemoveChatAction`

- **Назначение:** зарегистрировать команду `/luarules <cmd> [args]` (в `LuaGaia` — `/luagaia <cmd>`) и её справку.
- **Сигнатура:** `gadgetHandler:AddChatAction(cmd, func, help)` → boolean; `func(cmd, msg, words, playerID) -> boolean`; `gadgetHandler:RemoveChatAction(cmd)` → boolean.
- **Аргументы `func`:**
  - `cmd` — имя команды (`string`);
  - `msg` — строка аргументов после команды (`string`, может быть `""`);
  - `words` — таблица слов аргументов без имени команды;
  - `playerID` — ID игрока, отправившего команду.
- **Контекст:** доступно в synced и unsynced. Движок вызывает `GotChatMsg`; `/luarules ...` доставляется в `LuaRules`. `actions.lua` диспетчеризует команды по имени.
- **Ограничения:** `func` должна вернуть `true`, чтобы команда считалась обработанной; `RemoveChatAction` снимает действие именно этого гаджета. Удалять команду в `Shutdown`, чтобы после перезагрузки не оставалась старая регистрация, полезно для чистоты.

### `AddSyncAction` / `RemoveSyncAction`

- **Назначение:** зарегистрировать обработчик сообщений `RecvFromSynced`, приходящих из synced-состояния через `SendToUnsynced`.
- **Сигнатура:** `gadgetHandler:AddSyncAction(cmd, func, help)` → boolean; `func(cmd, ...) -> boolean`; `gadgetHandler:RemoveSyncAction(cmd)` → boolean.
- **Контекст:** **только unsynced** (`not IsSyncedCode()`); в synced-обёртке метода нет.
- **Ограничения:** первый аргумент сообщения должен быть строкой (`cmd`), иначе `actionHandler.RecvFromSynced` вернёт `false`; `func` возвращает `true`, чтобы остановить дальнейшую обработку. Если `RecvFromSynced` определён и в гаджете, менеджер сначала пробует `actionHandler:RecvFromSynced`, затем перебирает `RecvFromSyncedList`.

### `RegisterGlobal` / `DeregisterGlobal` / `SetGlobal`

- **Сигнатуры:** `gadgetHandler:RegisterGlobal(name, value) -> boolean`, `DeregisterGlobal(name) -> boolean`, `SetGlobal(name, value) -> boolean`.
- **Назначение:** опубликовать функцию или значение в `_G` данного Lua-состояния для других гаджетов и окружений (например, через `Script.LuaUI`).
- **Контекст:** synced и unsynced (глобалы раздельны, как и состояния).
- **Ограничения:** `RegisterGlobal` возвращает `false`, если имя уже есть в `_G`, уже зарегистрировано или совпадает с именем call-in'а из `CALLIN_MAP`; `SetGlobal` меняет значение только у своего владельца; при `RemoveGadget` все его глобалы удаляются.

### `RegisterCMDID(id)`

- **Назначение:** зарезервировать числовой `CMD_ID` для кастомной команды.
- **Сигнатура:** `gadgetHandler:RegisterCMDID(id)`.
- **Контекст:** synced и unsynced (обычно synced).
- **Ограничения:** `id <= 1000` или повторная регистрация вызывает `Script.Kill` с сообщением `Reserved CMD_ID code` / `Duplicate CMD_ID code`; при `RemoveGadget` записи этого гаджета удаляются ([`gadgets.lua#L820`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L820)).

### Полный `gadgetHandler`

Доступен, если `GetInfo().handler = true`: `EnableGadget(name)`, `DisableGadget(name)`, `ToggleGadget(name)`, `FindGadget(name)`, `RaiseGadget(gadget)`, `LowerGadget(gadget)`. В ограниченной обёртке этих методов нет.

## Пример: чат-команда и `CMD_ID`

```lua
-- LuaRules/Gadgets/chat_and_cmd.lua
function gadget:GetInfo()
    return {
        name    = "Chat And Cmd",
        desc    = "Команда /luarules hello и кастомный CMD_ID",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
        handler = false,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

local customCmd = 1001

function gadget:Initialize()
    gadgetHandler:RegisterCMDID(customCmd)
    gadgetHandler:AddChatAction("hello", function(cmd, msg, words, playerID)
        Spring.Echo("[chat-cmd] hello from player", playerID, "args:", msg)
        return true
    end, " [text]: prints a greeting")
end

function gadget:Shutdown()
    gadgetHandler:RemoveChatAction("hello")
end
```

**Проверка:**

- В логе при загрузке не должно быть `Reserved CMD_ID code` и `Duplicate CMD_ID code`.
- В чате матча (при необходимости включите `/cheat`) команда `/luarules hello test` выведет `[chat-cmd] hello from player ... args: test`.
- `/luarules help hello` выведет справку `hello [text]: prints a greeting`.
- Пример синтаксически проверяется `luac -p`; в движке не запускался (`PARTIAL`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `/luarules hello` не отвечает | Команда зарегистрирована в unsynced-копии, а `GotChatMsg` для `/luarules` обрабатывает synced-часть | Перенесите `AddChatAction` в synced-ветку или проверьте `gadgetHandler:IsSyncedCode()` |
| `AddSyncAction` падает с `attempt to call field ... nil` | Метод вызван в synced-состоянии | `AddSyncAction` существует только в unsynced; зарегистрируйте его в `draw.lua`/unsynced-ветке |
| `RegisterGlobal` возвращает `false` | Имя уже занято (`_G`, другой гаджет или call-in) | Используйте уникальное имя с префиксом мода |
| `RegisterCMDID` приводит к остановке Lua (`Script.Kill`) | `id <= 1000` или ID уже занят | Используйте число больше 1000 и уникальное в пределах игры |
| `gadgetHandler:EnableGadget` равен `nil` | В обёртке гаджета нет методов полного handler'а | Верните `handler = true` из `GetInfo()` или управляйте гаджетами через `LuaHandler`/консоль |
| Ошибка при записи в `ghInfo` | `ghInfo` — read-only прокси | Не изменяйте `gadget.ghInfo`; храните своё состояние в `GG` или локальных переменных |
| `RegisterGlobal` не виден в LuaUI | `_G` synced и unsynced раздельны; LuaUI — третье состояние | Опубликуйте данные через RulesParams/`SendToUnsynced` → unsynced → `Script.LuaUI` |

## Универсальный `LuaHandler` для гаджетов (внутреннее)

`cont/base/springcontent/LuaHandler/handler.lua` — универсальный менеджер аддонов. В базовой конфигурации он называет аддоны `widget`/`Widgets/` ([`handler.lua#L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L90), [`config.lua#L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L35)).

Игра может подключить его и для `LuaRules`, задав в своём `LuaRules/config.lua` `handler.addonName = "gadget"`, `handler.AddonName = "Gadget"`, `handler.name = "gadgetHandler"` до `handler:Initialize()`.

В этом режиме работают rev2-формат `if addon.InGetInfo then return {...} end`, `addon.Initialize`, поля `before`/`after`/`depend`/`api`/`unsafe`, `addon.AddAction`, `addon.RegisterGlobal`, `addon.Remove`; загрузка идёт через `handler:Load(filepath)` или сканирование `ADDON_DIRS` ([`addonRevisions.lua#L47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/Utilities/addonRevisions.lua#L47), [`handler.lua#L572`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L572)).

В базовых шаблонах Recoil для `LuaRules` используется `LuaGadgets/gadgets.lua`, а `LuaHandler` — для `LuaUI`.

## Связанные материалы

- [Обзор Gadgets](index.md) · [Жизненный цикл](lifecycle.md) · [Synced и unsynced](synced-vs-unsynced.md) · [Обмен данными](communication.md)
- [Примеры гаджетов](examples.md) · [Производительность](performance.md)
- [Справочник call-in'ов](../lua-api/call-ins/index.md) · [Synced `Spring.*`](../lua-api/synced-control/spring-01.md)
- [Официальные примеры гаджетов](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/README.txt)
- [Проект 17-custom-gadget](../projects/17-custom-gadget.md) · [Проект 19-custom-command](../projects/19-custom-command.md)

## Следующий шаг

Разберитесь, чем synced-часть отличается от unsynced и как передавать данные между ними, в [synced-vs-unsynced.md](synced-vs-unsynced.md).

<div class="lesson-nav" markdown>

[← Жизненный цикл](lifecycle.md){ .md-button }

[Далее: Synced и unsynced →](synced-vs-unsynced.md){ .md-button .md-button--primary .lesson-next }

</div>
