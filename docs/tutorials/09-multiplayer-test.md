---
hide:
  - footer
---

# Урок 09. Проверка мультиплеера и синхронизации

**Цели:** научиться запускать матч с несколькими клиентами/сервером, проверять синхронность Lua-логики, находить desync и тестировать UI-сообщения.  
**Статус:** команды и форматы сверены с `inventory/commands.json`, `doc/uikeys`, `rts/Lua/LuaHandleSynced.cpp`; конкретные запуски не выполнялись (`PARTIAL`). Практические шаблоны start script и сетевые детали — в [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md), [../multiplayer/architecture.md](../multiplayer/architecture.md), [../networking/desync.md](../networking/desync.md).

## Предварительные знания

- Уроки 01–08; ваша игра собирается в `.sdz`/`.sd7` или `.sdd`.
- Понимание synced/unsynced: [../gadgets/synced-vs-unsynced.md](../gadgets/synced-vs-unsynced.md).

## Шаг 1. Подготовьте start script

Минимальный серверный/хост-скрипт (адаптировано из [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md)):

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

- Для `spring-dedicated` обязателен `IsHost=1`; dedicated не симулирует игру, а только ретранслирует пакеты ([`dedicated-server.md`](../multiplayer/dedicated-server.md)).
- Для локального smoke-теста без сети: `spring-headless --only-local script.txt`.
- Для двух клиентов на одной машине: хост `spring --server 0.0.0.0 script.txt`, второй клиент — с `IsHost=0`, `HostIP=127.0.0.1`, `HostPort=8452`, `MyPlayerName=bob` (см. [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md)).

## Шаг 2. Проверьте синхронность кода

1. **Synced-код не должен зависеть от локального состояния:** не используйте `os.time`/`os.clock`, `math.random` без synced-подмены, файлы `VFS.RAW`, локальные настройки, `gl` (в synced его нет). `LuaRules` synced имеет `VFS` только `PushSynced`, без raw-файлов ([`LuaHandleSynced.cpp#L502`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L502)).
2. **Итерации таблиц:** в synced `pairs`/`next` подменены `SyncedPairs`/`SyncedNext`; ключи таблиц/функций дают предупреждение. Для детерминированного порядка сортируйте ключи или используйте массивы ([`LuaHandleSynced.cpp#L1960`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1960)).
3. **Случайность:** в synced используйте `math.random`/`math.randomseed` — движок заменяет их синхронизированными версиями ([`LuaHandleSynced.cpp#L457`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L457)). Не берите seed из локального времени.
4. **`SendToUnsynced`** передаёт данные только в локальную unsynced-часть; не используйте его для игрового состояния других игроков.

## Шаг 3. Проверьте каналы связи

Добавьте в гаджет и виджет тестовые сообщения:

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

- `Spring.SendLuaRulesMsg` доставляется в synced `LuaRules` (см. [`LuaHandleSynced.h#L189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L187)); `SendLuaUIMsg` с `mode = ""` уходит всем (см. [`LuaUnsyncedCtrl.cpp#L3834`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834)).
- `SendToUnsynced` вызывает `RecvFromSynced` в unsynced-части `LuaRules` **того же процесса** (это не LuaUI); в `LuaGadgets` для приёма можно использовать `gadgetHandler:AddSyncAction` ([`actions.lua#L236`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua#L236)). Для передачи данных в LuaUI используйте `RulesParam` (как `probe_value` здесь) или `Script.LuaUI` из unsynced-части.

## Шаг 4. Диагностика desync

| Инструмент/команда | Назначение | Источник |
|---|---|---|
| `/desync` | Создать искусственный desync для проверки диагностики (cheat) | [`inventory/commands.json`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L445) |
| `Spring.GetPrevFrameSyncChecksum()` | Проверить sync checksum (если сборка с sync-check) | [`LuaUnsyncedRead.cpp#L1334`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1325) |
| `Platform.hasSyncChecksums` | Доступны ли sync checksums в сборке | `inventory/constants.json` |
| `infolog.txt` | Ошибки `LuaRules::RunCallIn`, расхождения, stack trace | [../debugging/index.md](../debugging/index.md) |
| `DumpGameStateOnDesync` (springsettings) | Дамп состояния при desync | [../configuration/engine-config.md](../configuration/engine-config.md), [../networking/desync.md](../networking/desync.md) |

Типичные причины desync в Lua: недетерминированный `pairs`/случайность, чтение локальных файлов/настроек в synced, вызовы unsynced API из synced, разные версии игры/движка, деление на ноль/NaN-ы. Подробнее — [../networking/desync.md](../networking/desync.md) и [../cookbook/diagnose-desync.md](../cookbook/diagnose-desync.md).

## Шаг 5. Проверьте UI и перезагрузку

- `/luaui reload`, `/luarules reload` во время матча: перезагрузка `LuaRules` в MP — синхронизируемое действие; `luaui reload` локален для клиента ([`SyncedGameCommands.cpp#L311`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L311), [`UnsyncedGameCommands.cpp#L2945`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945)).
- Сравните `probe_value` у обоих клиентов: оно должно совпадать (RulesParam синхронизируется из synced-кода).
- Проверьте, что виджет не влияет на симуляцию: любые его действия на игру идут через `SendLuaRulesMsg`/команды и валидируются synced-кодом.

## Ожидаемый результат

- При `/luarules probe 7` в synced-логе появляется `[probe] synced received 7 ...`, в unsynced-части `LuaRules` — `[probe] unsynced received 14`, у всех клиентов `probe_value = 7` в HUD.
- При старте матча synced-гаджет получает `ping_from_ui` в `RecvLuaMsg`, а виджеты — сообщение `ui_alive` в `RecvLuaMsg`.
- При `/desync` (cheat) движок инициирует штатную обработку desync; логи содержат диагностику.

## Ограничения и предупреждения

- Dedicated-сервер не запускает Lua и не симулирует игру — Lua-логи ошибок смотрите в логах клиентов.
- Проверка с `spring-headless` не отрисовывает HUD/OpenGL, поэтому UI-часть тестируйте в графическом клиенте.
- Не тестируйте sync-изменения с `DevLua`/`--devlua` в сетевой игре: dev-режим разрешает raw-файлы и может привести к расхождению.

## Ссылки

- [../multiplayer/index.md](../multiplayer/index.md) · [../multiplayer/architecture.md](../multiplayer/architecture.md) · [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md) · [../multiplayer/guide-infrastructure.md](../multiplayer/guide-infrastructure.md) · [../networking/desync.md](../networking/desync.md)

<div class="lesson-nav" markdown>

[← AI-противник](08-ai-opponent.md){ .md-button }

[Далее: Оптимизация →](10-optimization.md){ .md-button .md-button--primary .lesson-next }

</div>
