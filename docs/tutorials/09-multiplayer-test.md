---
hide:
  - footer
---

# Урок 09. Проверка мультиплеера и синхронизации

**Результат:** вы научитесь запускать матч с несколькими клиентами или сервером, проверять синхронность Lua-логики, находить desync и тестировать обмен сообщениями между synced- и unsynced-частями.

Продолжайте после [уроков 01–08](08-ai-opponent.md); ваша игра должна собираться в `.sdz`/`.sd7` или работать как каталог `.sdd`.

??? info "Источники и проверка достоверности"

    **Статус:** команды и форматы сверены с `inventory/commands.json`, `doc/uikeys`, `rts/Lua/LuaHandleSynced.cpp`; конкретные запуски не выполнялись (`PARTIAL`).

## Что это такое

**Синхронизация (sync)** — это совпадение состояния симуляции у всех клиентов сетевого матча. В Recoil игровая логика в synced-окружении должна быть детерминированной: при одинаковых командах и данных каждый клиент получает одинаковый результат.

**Desync** — расхождение состояний между клиентами. Причинами обычно становятся случайность, основанная на локальном времени, чтение локальных файлов, разный порядок обхода таблиц или ошибки в synced-коде.

Этот урок показывает, как подготовить start script, проверить обмен сообщениями и воспользоваться диагностикой движка.

## Зачем это нужно

Локальная игра не замечает недетерминированный код, пока вы не запустите сетевой матч или реплей. Проверка синхронизации заранее помогает:

- не ломать мультиплеер случайным `math.random` или `os.clock`;
- убедиться, что гаджеты и виджеты общаются через разрешённые каналы;
- быстро локализовать desync с помощью логов и штатных команд.

Практические шаблоны start script и сетевые детали — в [Dedicated server, headless и хостинг](../multiplayer/dedicated-server.md), [Архитектура multiplayer-матча](../multiplayer/architecture.md), [Детерминизм и отладка desync](../networking/desync.md).

## Как это работает

1. Start script (`[GAME]` в формате TDF) описывает карту, игру, игроков, команды, альянсы и параметры хоста/клиента.
2. Хост (`spring --server 0.0.0.0 script.txt` или `spring-dedicated`) принимает подключения; клиент подключается с `IsHost=0`, `HostIP`, `HostPort`, `MyPlayerName`.
3. Synced-гаджет `LuaRules` меняет состояние игры и публикует данные через `RulesParam` и `SendToUnsynced`.
4. Unsynced-часть `LuaRules` принимает `SendToUnsynced` через `RecvFromSynced` / `AddSyncAction` и может передать данные в LuaUI через `Script.LuaUI` или `RulesParam`.
5. LuaUI-виджет читает `RulesParam`, отправляет сообщения в synced `LuaRules` через `Spring.SendLuaRulesMsg` и другим клиентам через `Spring.SendLuaUIMsg`.
6. `SendToUnsynced` доставляет данные только в unsynced-часть `LuaRules` **того же процесса** — это не LuaUI.

??? note "Внутреннее устройство движка (C++)"
    - [`LuaHandleSynced.cpp` L502](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L502) — synced `LuaRules` имеет `VFS` только `PushSynced`, без raw-файлов.
    - [`LuaHandleSynced.cpp` L1960](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1960) — в synced `pairs`/`next` подменены `SyncedPairs`/`SyncedNext`; ключи таблиц/функций дают предупреждение.
    - [`LuaHandleSynced.cpp` L457](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L457) — `math.random`/`math.randomseed` подменены синхронизированными версиями.
    - [`LuaHandleSynced.h` L187](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L187) — доставка `Spring.SendLuaRulesMsg` в synced `LuaRules`.
    - [`LuaUnsyncedCtrl.cpp` L3834](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834) — `SendLuaUIMsg` с `mode = ""` уходит всем.
    - [`actions.lua` L236](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L236) — `gadgetHandler:AddSyncAction` для приёма `SendToUnsynced`.
    - [`SyncedGameCommands.cpp` L311](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L311) и [`UnsyncedGameCommands.cpp` L2945](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945) — `/luarules reload` и `/luaui reload`.

## Практическая реализация

### Шаг 1. Подготовьте start script

Создайте файл `script.txt` с минимальным хост-скриптом из раздела [«Пример кода»](#пример-кода). В нём:

- для `spring-dedicated` обязателен `IsHost=1`; dedicated не симулирует игру, а только ретранслирует пакеты;
- для локального smoke-теста без сети используйте `spring-headless --only-local script.txt`;
- для двух клиентов на одной машине запустите хост `spring --server 0.0.0.0 script.txt`, а второй клиент — с `IsHost=0`, `HostIP=127.0.0.1`, `HostPort=8452`, `MyPlayerName=bob`.

### Шаг 2. Проверьте синхронность кода

1. **Synced-код не должен зависеть от локального состояния:** не используйте `os.time`/`os.clock`, `math.random` без synced-подмены, файлы `VFS.RAW`, локальные настройки, `gl` (в synced его нет). `LuaRules` synced имеет `VFS` только `PushSynced`, без raw-файлов.
2. **Итерации таблиц:** в synced `pairs`/`next` подменены `SyncedPairs`/`SyncedNext`; ключи таблиц/функций дают предупреждение. Для детерминированного порядка сортируйте ключи или используйте массивы.
3. **Случайность:** в synced используйте `math.random`/`math.randomseed` — движок заменяет их синхронизированными версиями. Не берите seed из локального времени.
4. **`SendToUnsynced`** передаёт данные только в локальную unsynced-часть; не используйте его для игрового состояния других игроков.

### Шаг 3. Добавьте каналы связи

Добавьте в проект гаджет `LuaRules/Gadgets/sync_probe.lua` и виджет `LuaUI/Widgets/sync_probe_ui.lua` из [«Пример кода»](#пример-кода). Они проверяют:

- `Spring.SendLuaRulesMsg` доставляется в synced `LuaRules`;
- `SendToUnsynced` вызывает `AddSyncAction` в unsynced-части `LuaRules` того же процесса;
- `Spring.SendLuaUIMsg("ui_alive", "")` с пустым режимом уходит всем;
- `RulesParam` `probe_value` публикуется с `{ public = true }` и виден в LuaUI.

### Шаг 4. Диагностика desync

| Инструмент/команда | Назначение | Источник |
|---|---|---|
| `/desync` | Создать искусственный desync для проверки диагностики (cheat) | [`inventory/commands.json`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L445) |
| `Spring.GetPrevFrameSyncChecksum()` | Проверить sync checksum (если сборка с sync-check) | [`LuaUnsyncedRead.cpp#L1334`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1325) |
| `Platform.hasSyncChecksums` | Доступны ли sync checksums в сборке | `inventory/constants.json` |
| `infolog.txt` | Ошибки `LuaRules::RunCallIn`, расхождения, stack trace | [../debugging/index.md](../debugging/index.md) |
| `DumpGameStateOnDesync` (springsettings) | Дамп состояния при desync | [../configuration/engine-config.md](../configuration/engine-config.md), [../networking/desync.md](../networking/desync.md) |

Типичные причины desync в Lua: недетерминированный `pairs`/случайность, чтение локальных файлов/настроек в synced, вызовы unsynced API из synced, разные версии игры/движка, деление на ноль/NaN-ы. Подробнее — [../networking/desync.md](../networking/desync.md) и [../cookbook/diagnose-desync.md](../cookbook/diagnose-desync.md).

### Шаг 5. Проверьте UI и перезагрузку

- `/luaui reload`, `/luarules reload` во время матча: перезагрузка `LuaRules` в мультиплеере — синхронизируемое действие; `luaui reload` локален для клиента.
- Сравните `probe_value` у обоих клиентов: оно должно совпадать (`RulesParam` синхронизируется из synced-кода).
- Проверьте, что виджет не влияет на симуляцию: любые его действия на игру идут через `SendLuaRulesMsg`/команды и валидируются synced-кодом.

## Пример кода

### 1. Start script `script.txt`

```ini
[GAME]
{
    MapName=map.smf;
    GameType=MyGame;
    IsHost=1;
    MyPlayerName=alice;
    HostIP=0.0.0.0;
    HostPort=8452;
    GameStartDelay=4;
    StartPosType=2;
    OnlyLocal=0;

    [PLAYER0]
    {
        Name=alice;
        Spectator=0;
        Team=0;
    }
    [PLAYER1]
    {
        Name=bob;
        Spectator=0;
        Team=1;
    }
    [TEAM0]
    {
        TeamLeader=0;
        AllyTeam=0;
        Side=Aurora;
    }
    [TEAM1]
    {
        TeamLeader=1;
        AllyTeam=1;
        Side=Ember;
    }
    [ALLYTEAM0] { NumAllies=0; }
    [ALLYTEAM1] { NumAllies=0; }
}
```

### 2. Гаджет `LuaRules/Gadgets/sync_probe.lua`

```lua
-- LuaRules/Gadgets/sync_probe.lua
function gadget:GetInfo()
    return { name = "Sync Probe", desc = "Проверка каналов связи", author = "Me",
             layer = 0, enabled = true }
end

if gadgetHandler:IsSyncedCode() then
    -- Synced-часть LuaRules
    function gadget:Initialize()
        gadgetHandler:AddChatAction("probe", function(cmd, line, words, playerID)
            local n = tonumber(words[1]) or 0
            Spring.SetGameRulesParam("probe_value", n, { public = true })
            SendToUnsynced("probe_unsynced", n * 2)
            Spring.Echo("[probe] synced received", n, "from player", playerID)
            return true
        end, " <number>: test RulesParam + SendToUnsynced")
    end

    function gadget:RecvLuaMsg(msg, playerID)
        if msg == "ping_from_ui" then
            Spring.Echo("[probe] RecvLuaMsg from player", playerID)
            return true
        end
        return false
    end
else
    -- Unsynced-часть LuaRules (LuaRules/draw.lua) принимает SendToUnsynced
    function gadget:Initialize()
        gadgetHandler:AddSyncAction("probe_unsynced", function(kind, v)
            Spring.Echo("[probe] unsynced received", v)
            return true
        end, "probe_unsynced")
    end
end
```

### 3. Виджет `LuaUI/Widgets/sync_probe_ui.lua`

```lua
-- LuaUI/Widgets/sync_probe_ui.lua
function widget:GetInfo()
    return { name = "Sync Probe UI", desc = "Отправляет ping и показывает probe_value",
             author = "Me", layer = 0, enabled = true }
end

function widget:Initialize()
    -- отправить сообщение в synced LuaRules (валидно для LuaUI)
    Spring.SendLuaRulesMsg("ping_from_ui")
    -- отправить сообщение другим клиентам (виджетам) через сеть
    Spring.SendLuaUIMsg("ui_alive", "")
end

function widget:RecvLuaMsg(msg, playerID)
    if msg == "ui_alive" then
        Spring.Echo("[probe] UI message from", playerID)
        return true
    end
    return false
end

function widget:DrawScreen()
    local v = Spring.GetGameRulesParam("probe_value") or 0
    gl.Color(1, 1, 1, 1)
    gl.Text("probe_value = " .. tostring(v), 20, 40, 14, "v")
end
```

### Как устроен код

- `sync_probe.lua` загружает две ветки: в synced-части регистрирует чат-команду `probe` и обрабатывает `RecvLuaMsg`, в unsynced-части — принимает `SendToUnsynced` через `AddSyncAction`.
- `/luarules probe 7` записывает `probe_value = 7` в `GameRulesParam` с `{ public = true }`, отправляет `probe_unsynced` со значением `14` и пишет в synced-лог.
- `SendToUnsynced` вызывает `RecvFromSynced` в unsynced-части `LuaRules` **того же процесса** (это не LuaUI). Для передачи данных в LuaUI используйте `RulesParam` (как `probe_value`) или `Script.LuaUI` из unsynced-части.
- `sync_probe_ui.lua` при инициализации отправляет `ping_from_ui` в synced `LuaRules` и `ui_alive` другим клиентам; рисует `probe_value` в HUD.

## Описание параметров

### Поля `[GAME]` в примере

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `MapName` | string | — | Имя/версия карты | `map.smf` |
| `GameType` | string | — | Имя/версия игры | `MyGame` |
| `IsHost` | 0/1 | — | Запуск в роли хоста | `1` |
| `MyPlayerName` | string | — | Имя локального игрока | `alice` |
| `HostIP` | string | — | IP сервера | `0.0.0.0` |
| `HostPort` | number | `8452` | Порт сервера | `8452` |
| `GameStartDelay` | number | `4` | Задержка старта после готовности, сек | `4` |
| `StartPosType` | number | — | Режим выбора стартовых позиций; в примере `2` — выбор в игре | `2` |
| `OnlyLocal` | 0/1 | — | Запрет сетевых сокетов | `0` |
| `Side` | string | — | Фракция/сторона команды | `Aurora` |

### Каналы связи

| API | Назначение | Пример использования |
|---|---|---|
| `Spring.SendLuaRulesMsg` | Отправить сообщение в synced `LuaRules` | `Spring.SendLuaRulesMsg("ping_from_ui")` |
| `Spring.SendLuaUIMsg` | Отправить сообщение LuaUI; пустой режим — всем | `Spring.SendLuaUIMsg("ui_alive", "")` |
| `SendToUnsynced` | Передать данные в unsynced-часть `LuaRules` того же процесса | `SendToUnsynced("probe_unsynced", n * 2)` |
| `gadgetHandler:AddSyncAction` | Принять `SendToUnsynced` в unsynced-гаджете | `gadgetHandler:AddSyncAction("probe_unsynced", ...)` |
| `Spring.SetGameRulesParam` | Опубликовать синхронизированное значение для UI | `Spring.SetGameRulesParam("probe_value", n, { public = true })` |
| `Spring.GetGameRulesParam` | Прочитать значение `RulesParam` в LuaUI | `Spring.GetGameRulesParam("probe_value")` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Клиент не подключается | неверный `HostIP`/`HostPort`, разная версия движка/игры или клиент запущен с `IsHost=1` | проверьте start script и `infolog.txt`; у клиента `IsHost=0`, тот же `GameType` |
| `spring-dedicated` завершается сразу | в скрипте нет `IsHost=1` | добавьте `IsHost=1`; dedicated не симулирует игру |
| Desync после изменения Lua | недетерминированный `pairs`/случайность или локальные данные в synced | проверьте `SyncedPairs`/`SyncedNext`, synced RNG, отсутствие `VFS.RAW`/`os.time` |
| `probe_value` различается у клиентов | значение изменено в unsynced или не опубликовано в synced | публикуйте `RulesParam` из synced-гаджета с `{ public = true }` |
| `SendToUnsynced` не доходит до LuaUI | это канал только в unsynced-часть `LuaRules` того же процесса | передайте данные в LuaUI через `RulesParam` или `Script.LuaUI` |
| HUD не виден в headless | headless не отрисовывает OpenGL/HUD | тестируйте UI в графическом клиенте |

## Ограничения и предупреждения

- Dedicated-сервер не запускает Lua и не симулирует игру — Lua-логи ошибок смотрите в логах клиентов.
- Проверка с `spring-headless` не отрисовывает HUD/OpenGL, поэтому UI-часть тестируйте в графическом клиенте.
- Не тестируйте sync-изменения с `DevLua`/`--devlua` в сетевой игре: dev-режим разрешает raw-файлы и может привести к расхождению.

## Ожидаемый результат

- При `/luarules probe 7` в synced-логе появляется `[probe] synced received 7 ...`, в unsynced-части `LuaRules` — `[probe] unsynced received 14`, у всех клиентов `probe_value = 7` в HUD.
- При старте матча synced-гаджет получает `ping_from_ui` в `RecvLuaMsg`, а виджеты — сообщение `ui_alive` в `RecvLuaMsg`.
- При `/desync` (cheat) движок инициирует штатную обработку desync; логи содержат диагностику.

## Технические подробности

??? info "Источники и проверка достоверности"
    - Команды и форматы сверены с `inventory/commands.json`, `doc/uikeys`, `rts/Lua/LuaHandleSynced.cpp`.
    - Конкретные запуски не выполнялись (`PARTIAL`).
    - Сетевые детали: [Архитектура multiplayer-матча](../multiplayer/architecture.md), [Dedicated server](../multiplayer/dedicated-server.md), [Дезсинхронизация](../networking/desync.md), [Инфраструктура](../multiplayer/guide-infrastructure.md).

## Связанные материалы

- [Multiplayer](../multiplayer/index.md)
- [Архитектура multiplayer-матча](../multiplayer/architecture.md)
- [Dedicated server, headless и хостинг](../multiplayer/dedicated-server.md)
- [Руководство по инфраструктуре multiplayer RTS](../multiplayer/guide-infrastructure.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Synced и unsynced](../gadgets/synced-vs-unsynced.md)
- [Диагностировать desync (cookbook)](../cookbook/diagnose-desync.md)

## Следующий шаг

Научитесь измерять производительность и оптимизировать Lua-код: переходите к [уроку 10 «Оптимизация»](10-optimization.md).

<div class="lesson-nav" markdown>

[← AI-противник](08-ai-opponent.md){ .md-button }

[Далее: Оптимизация →](10-optimization.md){ .md-button .md-button--primary .lesson-next }

</div>
