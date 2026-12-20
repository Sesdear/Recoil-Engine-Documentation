---
hide:
  - footer
---

# Урок 04. Первый гаджет

**Результат:** вы напишете synced-гаджет `tutorial_gadget.lua`, который пишет события в журнал, считает юнитов и добавляет чат-команду `/luarules hello`. Вы научитесь перезагружать гаджет без перезапуска игры.

Продолжайте работать с `minimal-game.sdd` из [урока 01](01-first-game.md).

??? info "Источники и проверка достоверности"

    **Статус:** сверено с `LuaRules.cpp`, `LuaGadgets/gadgets.lua`, `LuaGadgets/actions.lua`; **в движке не запускалось** (`PARTIAL`).

## Что это такое

**Гаджет** — это Lua-скрипт в `LuaRules/Gadgets/`, который выполняется в **synced**-окружении и меняет правила игры. Движок не вызывает гаджеты напрямую: он запускает обработчик `gadgets.lua` из basecontent, а тот загружает файлы из папки `Gadgets` и передаёт им игровые события.

Гаджет — обычный Lua-файл с глобальной таблицей `gadget` и функциями-обработчиками: `GetInfo`, `Initialize`, `GameStart`, `GameFrame`, `Shutdown` и другими.

## Зачем это нужно

Гаджет нужен для правил, которые не описать одним статическим `UnitDef`:

- начислять ресурсы или опыт по таймеру;
- реагировать на создание и уничтожение юнитов;
- добавлять консольные команды для тестирования;
- управлять производством, волнами противника или условиями победы.

В отличие от виджета, synced-гаджет должен одинаково работать у всех участников сетевой игры — только детерминированные операции.

## Как это работает

1. Движок запускает `LuaRules/main.lua` (synced) и `LuaRules/draw.lua` (unsynced). **Оба файла обязательны** для split-обработчика LuaRules.
2. В шаблоне оба файла подключают `VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)` — менеджер гаджетов из basecontent.
3. Менеджер создаёт `gadgetHandler`, сканирует `LuaRules/Gadgets/*.lua` и загружает каждый файл в отдельное окружение с таблицей `gadget`.
4. Если файл возвращает `false`, экземпляр тихо не загружается. Это стандартный способ сделать файл только synced- или только unsynced.
5. Менеджер вызывает `GetInfo()`, `Initialize()`, затем игровые call-in'ы. В synced-окружении доступны synced-функции `Spring.*` и `UnitDefs`.

??? note "Внутреннее устройство движка (C++)"
    - [`LuaRules.cpp` L22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22) — точки входа `LuaRules/main.lua` и `LuaRules/draw.lua`.
    - [`LuaHandleSynced.cpp` L2405](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405) — требование обеих точек входа split-обработчика.
    - [`gadgets.lua` L145](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L145) — загрузка менеджера и таблицы `gadget`; [L197](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L197) — вызовы `GetInfo`/`Initialize`; [L218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L218) — обработка возврата `false`.
    - [`SyncedGameCommands.cpp` L311](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L311) — реализация `/luarules reload` (требует cheat и запуска после первого кадра).
    - [`actions.lua` L125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L125) и [L201](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L201) — регистрация и вызов чат-команд.

## Практическая реализация

1. Создайте файл `LuaRules/Gadgets/tutorial_gadget.lua` с кодом из раздела [«Пример кода»](#пример-кода).
2. Запустите игру с `minimal-game` (урок 01).
3. В чате матча выполните `/luarules hello world` — гаджет должен ответить `[tutorial] hello from player ... args: world`.
4. Подождите 10 секунд симуляции — появится строка `frame=300 ... units=...`.
5. Измените файл и перезагрузите LuaRules: сначала `/cheat`, затем `/luarules reload`. Эта команда перезагружает весь `LuaRules`, включая synced и unsynced, и требует cheat; запускать её нужно после первого кадра.

### Как проверить без движка

```bash
luac -p LuaRules/Gadgets/tutorial_gadget.lua
```

### Ожидаемый результат

В `infolog.txt` должны появиться:

- строка загрузки `Tutorial Gadget` с пометкой `SYNCED gadget`;
- `[tutorial] gadget initialized` и `[tutorial] GameStart; teams: ... units: ...`;
- периодические строки `frame=... t=... units=... ticks=...`;
- ответ на `/luarules hello`, а при перезагрузке — `gadget shutdown` и повторная инициализация.

## Пример кода

### `LuaRules/Gadgets/tutorial_gadget.lua`

```lua
-- LuaRules/Gadgets/tutorial_gadget.lua
function gadget:GetInfo()
    return {
        name    = "Tutorial Gadget",
        desc    = "Логирует события, считает юнитов, дает команду /luarules hello",
        author  = "Me",
        date    = "2026",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

-- Только synced-часть
if not gadgetHandler:IsSyncedCode() then
    return false
end

local LOG_INTERVAL_FRAMES = 30 * 10 -- каждые 10 секунд симуляции (30 fps)
local counter = 0

function gadget:Initialize()
    Spring.Echo("[tutorial] gadget initialized")
    gadgetHandler:AddChatAction("hello", function(cmd, line, words, playerID)
        Spring.Echo("[tutorial] hello from player", playerID, "args:", line)
        return true
    end, " [text]: prints a greeting")
end

function gadget:GameStart()
    Spring.Echo("[tutorial] GameStart; teams:", #Spring.GetTeamList(),
        "units:", #Spring.GetAllUnits())
end

function gadget:GameFrame(frame)
    if frame % LOG_INTERVAL_FRAMES ~= 0 then
        return
    end
    counter = counter + 1
    Spring.Echo(string.format("[tutorial] frame=%d t=%.1fs units=%d ticks=%d",
        frame, Spring.GetGameSeconds(), #Spring.GetAllUnits(), counter))
end

function gadget:UnitCreated(unitID, unitDefID, unitTeam, builderID)
    local ud = UnitDefs[unitDefID]
    Spring.Echo("[tutorial] UnitCreated", unitID, ud and ud.name or "?", "team", unitTeam)
end

function gadget:Shutdown()
    gadgetHandler:RemoveChatAction("hello")
    Spring.Echo("[tutorial] gadget shutdown")
end
```

### Как устроен код

- `gadget:GetInfo()` возвращает описание гаджета: имя, описание, автора, слой загрузки и флаг `enabled`. Без `name` менеджер использует имя файла.
- `if not gadgetHandler:IsSyncedCode() then return false end` отключает копию гаджета в unsynced-части `LuaRules/draw.lua`.
- `Initialize` вызывается один раз при загрузке. Здесь гаджет пишет сообщение и регистрирует чат-команду `hello` через `AddChatAction`.
- `AddChatAction(cmd, func, help)` регистрирует команду в `actions.lua`. Движок вызывает `GotChatMsg` для `/luarules <cmd> ...`; функция получает `(cmd, msg, words, playerID)` и возвращает `true`, если обработала команду. `AddChatAction` работает и в unsynced-части, но `GotChatMsg` для synced-команды приходит в synced-состояние.
- `GameStart` вызывается при старте матча, `GameFrame(frame)` — каждый симуляционный кадр (30 fps). Проверка `frame % LOG_INTERVAL_FRAMES ~= 0` делает тяжёлую работу раз в 10 секунд.
- `UnitCreated` получает ID нового юнита, ID его определения и команду; `UnitDefs[unitDefID]` даёт имя юнита.
- `Shutdown` снимает чат-команду, чтобы после перезагрузки не осталось старой регистрации.

## Описание параметров

### Поля `GetInfo()`

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `name` | string | имя файла | Отображаемое имя гаджета в логах | `"Tutorial Gadget"` |
| `desc` | string | — | Описание для менеджера и пользователя | `"Логирует события..."` |
| `author` | string | — | Автор гаджета | `"Me"` |
| `date` | string | — | Дата или версия | `"2026"` |
| `license` | string | — | Лицензия кода | `"GPL-3.0-or-later"` |
| `layer` | number | — | Порядок загрузки относительно других гаджетов | `0` |
| `enabled` | bool | — | Загружать ли гаджет | `true` |

### Параметры примера

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `LOG_INTERVAL_FRAMES` | number | — | Интервал логирования в симуляционных кадрах (30 кадров = 1 секунда) | `30 * 10` |
| `counter` | number | `0` в примере | Счётчик срабатываний периодического вывода | `counter = counter + 1` |
| `AddChatAction(cmd, func, help)` | string, function, string | — | Регистрирует команду `/luarules <cmd>` | `AddChatAction("hello", ..., " [text]: prints a greeting")` |
| `RemoveChatAction(cmd)` | string | — | Убирает ранее зарегистрированную команду | `RemoveChatAction("hello")` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Гаджет не загружается | ошибка синтаксиса или `return false` в synced-части | найдите `Failed to load: ...` в `infolog.txt`; проверьте `gadgetHandler:IsSyncedCode()` |
| `/luarules hello` не отвечает | гаджет загружен только в unsynced или `AddChatAction` не вызван в `Initialize` | проверьте `IsSyncedCode()` и вызов регистрации в `Initialize` |
| В логе нет имени гаджета | в `GetInfo` не задано `name` | задайте `name`; иначе используется basename файла |
| Ошибка при `GetAllUnits` в unsynced | код попал в `draw.lua` | добавьте `if not gadgetHandler:IsSyncedCode() then return false end` |
| Изменения не подхватываются | не выполнен reload/cheat | введите `/cheat`, затем `/luarules reload`; в dev-режиме доступны raw-файлы, иначе VFS `ZIP_ONLY` |

## Технические подробности

??? info "Источники и проверка достоверности"
    - Сверено с `LuaRules.cpp`, `LuaGadgets/gadgets.lua`, `LuaGadgets/actions.lua`.
    - Запуск в движке не выполнялся (`PARTIAL`).
    - Связанные внутренние ссылки: [gadgets.lua](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua) и [actions.lua](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua).

## Связанные материалы

- [Гаджеты](../gadgets/index.md)
- [Жизненный цикл гаджета](../gadgets/lifecycle.md)
- [Gadget API](../gadgets/gadget-api.md)
- [Synced и unsynced](../gadgets/synced-vs-unsynced.md)
- [Lua и контексты выполнения](../lua/index.md)
- [Читать RulesParams](../cookbook/read-rules-params.md)
- [Реагировать на создание и уничтожение юнита](../cookbook/detect-unit-created.md)

## Следующий шаг

Теперь создайте элемент интерфейса игрока: переходите к [уроку 05 «Первый виджет»](05-first-widget.md).

<div class="lesson-nav" markdown>

[← Первое оружие](03-first-weapon.md){ .md-button }

[Далее: Первый виджет →](05-first-widget.md){ .md-button .md-button--primary .lesson-next }

</div>
