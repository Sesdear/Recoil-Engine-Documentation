# Организация Lua-кода

Ключевая идея Recoil: **движок загружает только точки входа окружений**, а гаджеты и виджеты — это соглашение, реализованное Lua-обработчиками из basecontent (или вашими собственными). Понимание этого избавляет от попыток написать `function widget:GetInfo()` прямо в `LuaUI/main.lua` без обработчика.

## Точки входа и аддоны

| Окружение | Файл-точка входа | Кто вызывает | Где лежат аддоны (с base-обработчиком) |
|---|---|---|---|
| LuaRules (synced) | `LuaRules/main.lua` | `CLuaRules` | `LuaRules/Gadgets/*.lua` |
| LuaRules (unsynced) | `LuaRules/draw.lua` | `CUnsyncedLuaHandle` | `LuaRules/Gadgets/*.lua` (те же файлы, но unsynced-экземпляр) |
| LuaGaia (synced/unsynced) | `LuaGaia/main.lua`, `LuaGaia/draw.lua` | `CLuaGaia` | `LuaGaia/Gadgets/*.lua` |
| LuaUI | `LuaUI/main.lua` (или `luaui.lua`) | `CLuaUI` | `LuaUI/Widgets/*.lua` |
| LuaIntro | `LuaIntro/main.lua` | `CLuaIntro` | `LuaIntro/Addons/` (в basecontent) |
| LuaMenu | `LuaMenu/main.lua` | `CLuaMenu` | `LuaMenu/Widgets/` (если используется handler) |

Точки входа подключают обработчик и (опционально) общие утилиты. Пример из шаблона `minimal-game`:

```lua
-- LuaRules/main.lua и LuaRules/draw.lua
VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
```

Этот вызов загружает стандартный обработчик гаджетов из `basecontent` в режиме `VFS.BASE`; он сам найдёт файлы в `LuaRules/Gadgets/` и вызовет их call-in'ы.

```lua
-- LuaUI/main.lua (адаптировано из RecoilExampleMod)
LUA_NAME    = Script.GetName()
LUA_DIRNAME = Script.GetName() .. "/"
LUA_VERSION = Script.GetName() .. " v1.0"
_G[("%s_DIRNAME"):format(LUA_NAME:upper())] = LUA_DIRNAME
_G[("%s_VERSION"):format(LUA_NAME:upper())] = LUA_VERSION
VFS.DEF_MODE = VFS.RAW_FIRST

VFS.Include("LuaHandler/Utilities/utils.lua", nil, VFS.DEF_MODE)
include "LuaHandler/handler.lua"
```

`LuaUI/main.lua` — код окружения, который подключает `LuaHandler/handler.lua`. Именно обработчик создаёт таблицу `widget` для каждого файла из `LuaUI/Widgets/` и вызывает `widget:GetInfo()`, `widget:Initialize()`, `widget:DrawScreen()` и другие call-in'ы.

### Почему нельзя просто положить `function widget:GetInfo()` в `main.lua`?

`CLuaUI` выполняет `LuaUI/main.lua` как код окружения и регистрирует сам `CLuaUI` как `CEventClient`. Он не ищет `function widget:...` в этом файле. `function widget:GetInfo()` имеет смысл только тогда, когда обработчик (например, `LuaHandler/handler.lua` или `LuaUI/widgets.lua`) загрузил файл из `LuaUI/Widgets/`, создал таблицу `widget` (или окружение с self) и передал её в обработку. Аналогично для гаджетов: `gadgetHandler` создаёт таблицу `gadget` и вызывает `gadget:GetInfo()`.

## Формат `GetInfo()`

### Гаджет

```lua
function gadget:GetInfo()
    return {
        name    = "My Gadget",          -- уникальное имя (обязательно для логов/менеджера)
        desc    = "Описание",           -- обработчик читает именно desc
        author  = "Author",
        date    = "2026-12-19",
        license = "GPL-3.0-or-later",
        layer   = 0,                    -- порядок вызова: меньше — раньше
        enabled = true,                 -- false => не загружать (если нет принудительного order)
    }
end
```

`FinalizeGadget` копирует поля `name`, `layer`, `desc`, `author`, `license`, `enabled` в read-only `ghInfo`. Если `GetInfo` отсутствует, имя берётся из basename, `layer=0`, `enabled=false`. Дополнительное поле `unsafe = true` позволяет обойти `SafeWrap` при `SAFEWRAP == 1` (осторожно: ошибки в таком гаджете не изолируются). Возврат `false` на верхнем уровне скрипта — «тихий отказ от загрузки» (используется в unsynced-части).

### Виджет

```lua
function widget:GetInfo()
    return {
        name    = "My Widget",
        desc    = "Описание HUD",
        author  = "Author",
        date    = "2026-12-19",
        license = "GPL-3.0-or-later",
        layer   = 0,       -- меньше — раньше вызов (по умолчанию 0)
        enabled = true,    -- для пользовательских виджетов из RAW должно быть true/разрешено
    }
end
```

В base `LuaHandler/handler.lua` сортировка сложнее: `before`/`after`, `api`, `layer` (по умолчанию `math.huge`), `orderList`, `fromZip`, имя. В `cont/LuaUI/widgets.lua` используется `whInfo.layer`. Для пользовательских виджетов (`RAW`) автозагрузка зависит от `LuaAutoEnableUserWidgets`/`enabled` и порядка; для виджетов в архиве игры (`fromZip`) `enabled = true` достаточно.

!!! note "Поле описания — `desc`, а не `description`"
    Пример в `widgets-and-gadgets.md` использует поле `description`, но base-обработчики (`gadgets.lua` L363, `handler.lua` L460, `widgets.lua`) читают **`desc`**. Используйте `desc`, если хотите, чтобы описание отображалось в логах/менеджере; `description` можно продублировать для совместимости с внешними инструментами, но оно не гарантируется обработчиками.

## Synced и unsynced

- `LuaRules/main.lua` — **synced**: влияет на симуляцию. Детерминизм обязателен: не используйте `math.random` без synced RNG, `os.time`, `os.clock`, чтение локальных файлов, `io`/`os`/`debug` (в synced они недоступны или ограничены).
- `LuaRules/draw.lua` — **unsynced**: локальная часть. Может читать `SYNCED`-прокси (копия данных из synced), получать сообщения `RecvFromSynced`, отправлять сообщения в synced через `Spring.SendLuaRulesMsg`.
- Один и тот же файл гаджета загружается в обоих экземплярах `LuaRules` (synced и unsynced), если обработчик не разделяет их. В начале файла проверяйте окружение:

  ```lua
  if not gadgetHandler:IsSyncedCode() then
      return false -- не грузить в unsynced
  end
  ```

- `sendToUnsynced` — функция synced-окружения `LuaRules`/`LuaGaia` (в документации также фигурирует как `SyncedCallins.SendToUnsynced`); unsynced-получатель реализует `gadget:RecvFromSynced(...)`.

## Коммуникация между окружениями

| Механизм | Направление | Комментарий |
|---|---|---|
| `WG` / `GG` | Внутри одного окружения (и его аддонов) | `WG` — LuaUI, `GG` — LuaRules/LuaGaia; в synced/unsynced это **разные** таблицы |
| `Spring.SendLuaRulesMsg(msg)` + `gadget:RecvLuaMsg(msg, playerID)` | LuaUI/unsynced → LuaRules | Проверено API: `LuaUnsyncedCtrl.cpp` L3878–L3893 |
| `Spring.SendLuaUIMsg(msg, mode)` + `widget:RecvLuaMsg(msg, playerID)` | Между игроками/UI (allies/all/specs) | Реализовано в `LuaUnsyncedCtrl.cpp` L3834–L3875 |
| `Spring.SendLuaGaiaMsg(msg)` | В LuaGaia | `LuaUnsyncedCtrl.cpp` L3859–L3876 |
| `Script.LuaUI("Event", ...)` / `Script.LuaRules(...)` | Вызов глобальной функции в другом окружении | `wupget.md` L22–L41; безопасно, если функции нет |
| `SYNCED.foo` | Unsynced читает копию synced `_G` | Копия, не живая ссылка; ограниченные типы |
| Rules params (`Spring.SetUnitRulesParam` и т. п.) | Synced пишет, остальные читают | Для игровых параметров/состояний; подробности в Lua API |
| `/luarules <msg>` | Консоль/скрипты → LuaRules | `SyncedGameCommands.cpp`; модулируйте по `playerID` |
| FFM/JSON через `io`/сокеты | Только unsynced/LuaMenu/LuaUI | В synced не используйте |

## Рекомендуемая структура каталогов Lua

```text
LuaRules/
├── main.lua                 # entry (synced)
├── draw.lua                 # entry (unsynced)
├── Gadgets/
│   ├── gameplay_*.lua       # synced-логика
│   └── ui_bridge.lua        # unsynced часть (if IsSyncedCode check)
└── libs/                    # ваши модули, подключаемые VFS.Include

LuaUI/
├── main.lua                 # entry
├── Widgets/
│   ├── hud_*.lua
│   └── util_*.lua
├── Config/                  # создаётся handler (настройки виджетов)
└── libs/                    # общие модули (если используете свои include)
```

- Не храните состояние игры в LuaUI-виджетах: UI — только отображение и ввод; авторитетное состояние — в synced LuaRules.
- Не полагайтесь на порядок загрузки файлов без явного `layer`/`before`/`after`; если гаджету нужен другой — задайте `layer` или используйте `GG` и проверку готовности.
- Разделяйте большие гаджеты на модули и подключайте их через `VFS.Include(..., nil, VFS.ZIP_ONLY)`/`include`, чтобы избежать глобального загрязнения.
- В `LuaHandler/handler.lua` есть обработка `Handler`-ревизий и `before`/`after`; для переносимости между обработчиками лучше использовать `layer`.

## Песочница и devmode

- Synced Lua: удалены/запрещены `dofile`, `loadfile`, `loadlib`, `require`; `io`/`os`/`debug` ограничены (см. `LuaHandleSynced.cpp` L70–L115; `LuaLibs::OpenSynced`).
- Unsynced LuaRules: с `2026.07` имеет доступ к `io`, `os`, `debug` по умолчанию (changelog `2026-07` L23).
- `LuaDevMode=1` (modoption) включает devmode: LuaUI загружается с `VFS.RAW_FIRST`, `loadstring` снова принимает байткод (changelog `2025-04`), gadget handler использует `VFS.RAW_ONLY`. Проверить режим из Lua: `Spring.IsDevLuaEnabled()`.
- `LuaSocketEnabled` (config, default `true`) управляет инициализацией LuaSocket; см. `LuaUI.cpp` L47–L55.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `widget:GetInfo()` не вызывается | Код виджета лежит прямо в `LuaUI/main.lua`, а не в `LuaUI/Widgets/` с обработчиком | Перенесите виджет в `LuaUI/Widgets/*.lua`; проверьте `include "LuaHandler/handler.lua"` в `main.lua` |
| Гаджет выполняется дважды или падает в unsynced | Нет проверки `gadgetHandler:IsSyncedCode()`; один файл загружается в оба экземпляра `LuaRules` | Верните `false` на верхнем уровне unsynced-ветки или разделите логику по `IsSyncedCode()` |
| `attempt to call field ... (a nil value)` в synced-коде | Вызов API, доступного только в unsynced/LuaUI (например, `gl`, `DrawScreen`, `Spring.GetSelectedUnits`) | Сверьте окружение функции в [Lua API](../lua-api/index.md); перенесите код в нужное окружение или передайте данные через `RulesParam`/`SendToUnsynced` |
| Описание гаджета/виджета пустое в менеджере | Указано `description` вместо `desc` | Используйте `desc` |
| Гаджет/виджет загружается не в том порядке | Нет явного `layer`/`before`/`after`; одинаковые имена | Задайте `layer` и уникальное `name`; помните о сортировке обработчика |
| Изменения вроде `os.time` в synced вызывают desync | Нарушен детерминизм | Уберите `os.time`/`os.clock`/локальные файлы из synced; используйте `Spring.GetGameFrame()` и synced RNG |
| Файл не найден в LuaUI, хотя лежит в игре | Неверный режим VFS (например, `VFS.RAW` вместо `VFS.RAW_FIRST`/`VFS.ZIP`) | Проверьте `VFS.DEF_MODE` в `main.lua` и путь; см. [archives.md](archives.md) |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - **Загрузка окружений.** `CLuaRules` выполняет `LuaRules/main.lua` (synced) и `LuaRules/draw.lua` (unsynced) через `CSplitLuaHandle`; `CLuaUI` ищет `luaui.lua`, затем `LuaUI/main.lua`; `CLuaGaia`, `CLuaIntro`, `CLuaMenu` работают аналогично собственным загрузчикам. Только Lua-обработчики из `basecontent` сканируют `Gadgets/` и `Widgets/` ([`LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22), [`LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90), [`LuaGaia.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18), [`LuaIntro.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L59), [`LuaMenu.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L57)).
    - **`FinalizeGadget` и `LoadAddonInfo`.** `gadgets.lua` L197–L270, L352–L380, L395–L450 копирует `name`, `layer`, `desc`, `author`, `license`, `enabled` в `ghInfo`; при отсутствии `GetInfo` имя берётся из basename, `layer=0`, `enabled=false`. `handler.lua` L300–L470 (`LoadAddonInfo`/`ParseAddon`) создаёт таблицу `addon`/`widget` и вызывает `GetInfo`; `widgets.lua` L330–L470 сортирует виджеты по `whInfo.layer` ([`gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197), [`handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L300), [`widgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L330)).
    - **Сортировка аддонов.** `handler.lua` L45–L80, L590–L720 учитывает `before`/`after`, `api`, `layer` (default `math.huge`), `orderList`, `fromZip` и имя; `config.lua` L1–L65 задаёт `ADDON_DIRS` и настройки; `gadgets.lua` L26–L45 сортирует гаджеты по `layer`, `orderList` и имени.
    - **Ограничения synced Lua.** `LuaHandleSynced.cpp` L70–L125 (`LuaLibs::OpenSynced`) удаляет/ограничивает `dofile`, `loadfile`, `loadlib`, `require`, `io`, `os`, `debug`; `CSyncedLuaHandle::SendToUnsynced` L2035 передаёт данные только в парный `CUnsyncedLuaHandle`; `LuaInterCall::PushEntriesSynced` L139 не добавляет `LuaUI`, поэтому `Script.LuaUI` доступен только из unsynced-контекстов ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L70), [`LuaInterCall.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaInterCall.cpp#L139)).
    - **Основные источники:** `rts/Lua/LuaRules.cpp` L22–L65; `LuaGaia.cpp` L18–L72; `LuaUI.cpp` L47–L115; `LuaIntro.cpp` L59–L63; `LuaMenu.cpp` L57–L61; `LuaHandleSynced.cpp` L70–L125, L2405–L2475; `LuaUnsyncedCtrl.cpp` L3834–L3895; `LuaHandleSynced.h` L189; `LuaSyncedCtrl.cpp`; `SyncedGameCommands.cpp`; `doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md`; `doc/site/content/docs/guides/wupget.md`; `rts/Lua/library/RulesSyncedCallins.lua`, `RulesUnsyncedCallins.lua`; changelogs `2026-07` L20–L24, `2025-04` L28–L31. Статусы: `VERIFIED_SOURCE` / `DOCUMENTED`.

??? info "Источники и проверка достоверности"
    - Точки входа, формат `GetInfo`, разделение synced/unsynced, каналы связи и песочница сверены с перечисленными файлами исходников на коммите `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`).
    - Примеры точек входа соответствуют `examples/templates/minimal-game/LuaRules/main.lua`, `draw.lua`, `LuaUI/main.lua`; синтаксис проверялся `luac -p` (`VERIFIED_TEST`), полный runtime-лог шаблона — `reports/runtime/minimal-game-headless.log` (`VERIFIED_RUNTIME` для загрузки Lua, без OpenGL-отрисовки).
    - Правило про `desc` подтверждено исходниками обработчиков (`VERIFIED_SOURCE`), несмотря на пример с `description` в `widgets-and-gadgets.md`.

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/Lua/LuaRules.cpp L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22)
    - [`rts/Lua/LuaGaia.cpp L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18)
    - [`rts/Lua/LuaUI.cpp L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)
    - [`rts/Lua/LuaIntro.cpp L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L59)
    - [`rts/Lua/LuaMenu.cpp L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L57)
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26)
    - [`cont/base/springcontent/LuaHandler/handler.lua L300`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L300)
    - [`cont/LuaUI/widgets.lua L330`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/widgets.lua#L330)
    - [`cont/base/springcontent/LuaHandler/config.lua L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/config.lua#L1)
    - [`rts/Lua/LuaHandleSynced.cpp L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L70)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp L3834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834)
    - [`rts/Lua/library/RulesSyncedCallins.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/RulesSyncedCallins.lua)
    - [`rts/Lua/library/RulesUnsyncedCallins.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/library/RulesUnsyncedCallins.lua)
    - [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp)
    - [`rts/Game/SyncedGameCommands.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp)
    - [`rts/Game/GameSetup.cpp L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L630)
    - [`rts/Lua/LuaSyncedRead.cpp L807`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L807)
    - [`doc/site/content/changelogs/changelog-2026-07.markdown L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-07.markdown#L20)
    - [`doc/site/content/changelogs/changelog-2025-04.markdown L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L28)

## Связанные материалы

- [load-order.md](load-order.md) — порядок загрузки окружений и аддонов.
- [templates.md](templates.md) — готовые точки входа `minimal-game` и `rts-starter`.
- [../getting-started/editor-setup.md](../getting-started/editor-setup.md) — настройка редактора.
- [../lua/index.md](../lua/index.md) — язык Lua и окружения Recoil.
- [../gadgets/index.md](../gadgets/index.md) · [../widgets/index.md](../widgets/index.md) — практические разделы о гаджетах и виджетах.
