# Диагностировать desync (рассинхронизацию)

**Статус:** `VERIFIED_SOURCE` для команд/API/настроек; процедура основана на исходниках и [../networking/desync.md](../networking/desync.md). Реальный desync в рамках этого рецепта не воспроизводился (`PARTIAL`).

## Задача

Понять, почему клиенты мультиплеерного матча разошлись по состоянию симуляции, и найти первое расхождение (обычно в synced Lua или C++).

## Контекст

Recoil не пересылает состояние мира: каждый клиент вычисляет его из одинаковых входов и сверяет контрольные суммы (`CSyncChecker`) каждый кадр. Сервер (`CGameServer::CheckSync`) сравнивает checksum'ы и помечает расхождения; подробное устройство — в [../networking/desync.md](../networking/desync.md) ([`GameServer.cpp#L617`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617)).

## Пошаговая диагностика

### 1. Зафиксируйте факт и время desync

- Сервер/хост пишет в лог `SyncError` с именами игроков, кадром и checksum; клиент может писать `[DESYNC WARNING]`/`Sync warning`.
- Включите подробные дампы: `DumpGameStateOnDesync` (springsetting, по умолчанию `true`) заставляет сервер при desync разослать `NETMSG_GAMESTATE_DUMP`, а клиентов — записать дампы состояния ([`GlobalConfig.cpp#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L70), `inventory/engine-config.json`).
- Для воспроизводимого минимума используйте локальный/headless-матч с одинаковым start script и `fixedrngseed` (как в `test/synctest`); см. [../networking/desync.md](../networking/desync.md).

### 2. Искусственный desync и дампы

| Команда/API | Назначение | Источник |
|---|---|---|
| `/desync` (cheat) | Намеренно меняет `midPos.x` у одного юнита локального игрока, вызывая контролируемое расхождение | [`SyncedGameCommands.cpp#L445`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L445) |
| `/dumpstate` | Записывает хэши состояния; можно задать кадры/период | [`UnsyncedGameCommands.cpp#L3717`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L3717) |
| `DumpGameStateOnDesync` | Springsetting: разослать дампы при обнаружении desync (default `true`) | [`GlobalConfig.cpp#L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L70) |

Не путайте `/desync` с реальным багом: это тестовый триггер; после него полезно убедиться, что дампы/логи формируются на всех клиентах.

### 3. Проверка checksum из Lua (unsynced)

`Spring.GetPrevFrameSyncChecksum()` — **unsynced-read** функция: возвращает строку из 8 hex-цифр (checksum предыдущего закрытого кадра) или фиктивное значение, если сборка без `SYNCCHECK`/кадров ещё не было ([`LuaUnsyncedRead.cpp#L1334`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1334)). `Platform.hasSyncChecksums` показывает, включена ли поддержка sync checksum ([`LuaConstPlatform.cpp#L154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstPlatform.cpp#L154)).

Пример виджета/гаджета для логирования checksum (не оставляйте в релизе — лог быстро растёт):

```lua
-- LuaRules/draw.lua или LuaUI-виджет (unsynced)
function gadget:GameFrame(frame)
    if not Platform.hasSyncChecksums then
        return
    end
    if frame % 300 == 0 then -- раз в 10 секунд при 30 Гц
        Spring.Echo(string.format("[sync] frame=%d checksum=%s",
            frame, Spring.GetPrevFrameSyncChecksum()))
    end
end
```

В `LuaUI`-виджете используйте `widget:GameFrame(frame)` аналогично. Сравните строки checksum у клиентов на одинаковых кадрах; первое расхождение укажет интервал, в котором нужно искать причину. Для `Spring.GetPlayerInfo(playerID)` 12-й возврат — `desynced` (boolean), флаг рассинхронизации игрока в матче ([`LuaSyncedRead.cpp#L2189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2189)).

### 4. Проверьте типичные причины в Lua

| Причина | Что проверить | Как исправить |
|---|---|---|
| Локальное время/ввод | `os.time`, `os.clock`, `io.*`, `Spring.GetTimer` в synced-коде, чтение unsynced-состояния | Убрать из synced; использовать `Spring.GetGameFrame()`/`GetGameSeconds()` |
| Случайность | `math.random` вне synced-замены, собственный PRNG, seed из времени | В synced Lua движок заменяет `math.random`/`math.randomseed` на `gsRNG`; не используйте `os.time` как seed ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp)) |
| Порядок обхода таблиц | `pairs`/`next` в synced-коде, зависящий от порядка | Сортируйте ключи (`table.sort`) или используйте массивы/явный порядок; в synced `pairs` заменён на `SyncedPairs`, но порядок строковых хэш-ключей не гарантируется как игровой контракт |
| Разный контент | Разные версии игры/карты/архивов у клиентов | Проверьте `modinfo`, checksum архивов, одинаковый start script; `PATH_CHECKSUM` предупреждает о расхождении |
| Разные вычисления с плавающей точкой | `double`/`long double`/FMA/порядок суммирования в `for_mt` с плавающей точкой | Используйте детерминированные операции/одинаковый порядок; сборка движка с `ENABLE_STREFLOP` обязательна для онлайн-игры |
| Несинхронные команды | Приказы из LuaUI/локальных таймеров приходят в разные кадры | Отправляйте через synced-логику/`SendLuaRulesMsg`; `LuaUI` в `synctest` отключается намеренно |
| Ошибка/исключение в synced-коде | Разный stack trace/ошибка на клиенте | Смотрите `infolog.txt` и `[LuaRules::RunCallIn]` |

### 5. Инструменты для C++/глубокой отладки

- `SYNCCHECK`/`SYNCDEBUG` — параметры сборки движка; `SYNCDEBUG` хранит историю присваиваний и позволяет искать первое расхождение (см. [../networking/desync.md](../networking/desync.md)).
- `--sync-version` — печатает sync-версию движка; у всех клиентов она должна совпадать.
- `synctest` — эталонный сценарий `spring-headless` с фиксированным seed и проверкой digest; см. `test/synctest/README.md` (ссылка в [../networking/desync.md](../networking/desync.md)).
- Логи и дампы: `infolog.txt` в `--write-dir`; не публикуйте дампы с приватными данными без необходимости.

## Пояснение

- Desync — не всегда ошибка Lua: причиной может быть расхождение C++-кода, FPU-режима, версии движка, порядка обхода контейнеров, разный контент или сетевые аномалии.
- `Spring.GetPrevFrameSyncChecksum()` доступен только в unsynced-контексте; в synced-гаджете его нет. Для диагностики из synced публикуйте данные/счётчики в `RulesParam` и сравнивайте в UI/логах.
- Не пытайтесь «исправить» desync отключением проверок или подавлением ошибок: это скрывает причину и ломает мультиплеер.

## Ограничения

- `DumpGameStateOnDesync`/`SYNCDEBUG`/`SYNCDEBUG`-сборка могут быть недоступны в вашей сборке; уточняйте `Platform.hasSyncChecksums` и версию бинарника.
- В `spring-headless` нет графики/UI, поэтому проверка LuaUI-части требует обычного клиента.
- Точный формат дампов и имена файлов зависят от версии/настроек; смотрите `infolog.txt` и `--write-dir`.

## Связанные разделы

- [../networking/desync.md](../networking/desync.md) · [../debugging/index.md](../debugging/index.md) · [../debugging/logging.md](../debugging/logging.md) · [../multiplayer/architecture.md](../multiplayer/architecture.md)
- [../tutorials/09-multiplayer-test.md](../tutorials/09-multiplayer-test.md) · [../lua-api/unsynced-read/spring-01.md](../lua-api/unsynced-read/spring-01.md)
