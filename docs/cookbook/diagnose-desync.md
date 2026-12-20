# Диагностировать desync (рассинхронизацию)

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для команд/API/настроек; процедура основана на исходниках и [../networking/desync.md](../networking/desync.md). Реальный desync в рамках этого рецепта не воспроизводился (`PARTIAL`).

## Задача

Понять, почему клиенты мультиплеерного матча разошлись по состоянию симуляции, и найти первое расхождение (обычно в synced Lua или C++).

## Контекст

Recoil не пересылает состояние мира: каждый клиент вычисляет его из одинаковых входов и сверяет контрольные суммы (`CSyncChecker`) каждый кадр. Сервер (`CGameServer::CheckSync`) сравнивает checksum'ы и помечает расхождения; подробное устройство — в [../networking/desync.md](../networking/desync.md) ([`GameServer.cpp#L617`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L617)).

## Минимальный пример

Включите логирование checksum в unsynced-гаджете (файл `LuaRules/Gadgets/sync_log.lua`) и сравните строки у клиентов:

```lua
-- LuaRules/Gadgets/sync_log.lua (только unsynced-экземпляр)
if gadgetHandler:IsSyncedCode() then
    return false
end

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

`Platform.hasSyncChecksums` проверяет, включена ли поддержка sync checksum в сборке. В `LuaUI`-виджете используйте `widget:GameFrame(frame)` аналогично; в synced-гаджете `Spring.GetPrevFrameSyncChecksum` недоступна. Не оставляйте такой лог в релизе — он быстро растёт.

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

`Spring.GetPrevFrameSyncChecksum()` — **unsynced-read** функция: возвращает строку из 8 hex-цифр (checksum предыдущего закрытого кадра) или `"00000000"`, если сборка без `SYNCCHECK`/кадров ещё не было ([`LuaUnsyncedRead.cpp#L1334`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L1334)). `Platform.hasSyncChecksums` показывает, включена ли поддержка sync checksum ([`LuaConstPlatform.cpp#L154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstPlatform.cpp#L154)).

Используйте пример из раздела «Минимальный пример»: он выводит checksum раз в 300 кадров. Сравните строки checksum у клиентов на одинаковых кадрах; первое расхождение укажет интервал, в котором нужно искать причину. Для `Spring.GetPlayerInfo(playerID)` 12-й возврат — `desynced` (boolean), флаг рассинхронизации игрока в матче ([`LuaSyncedRead.cpp#L2189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L2189)).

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

## Проверка результата

1. Запустите локальный матч (лучше headless или два клиента) и выполните `/desync` с включённым cheat-режимом. Ожидаемо в логе появятся сообщения о рассинхронизации/checksum, а при `DumpGameStateOnDesync=true` — дампы состояния в write-dir.
2. Добавьте `LuaRules/Gadgets/sync_log.lua` и убедитесь, что в `infolog.txt` периодически появляются строки `[sync] frame=... checksum=...`; при `Platform.hasSyncChecksums == false` логов не будет.
3. Сравните checksum двух клиентов на одинаковых кадрах: первое несовпадение покажет момент расхождения.
4. Проверьте, что в synced-гаджетах нет `os.time`/`os.clock`/локальных файлов и что все клиенты используют одинаковые архивы и `modversion`.

## Пояснение

- Desync — не всегда ошибка Lua: причиной может быть расхождение C++-кода, FPU-режима, версии движка, порядка обхода контейнеров, разный контент или сетевые аномалии.
- `Spring.GetPrevFrameSyncChecksum()` доступен только в unsynced-контексте; в synced-гаджете его нет. Для диагностики из synced публикуйте данные/счётчики в `RulesParam` и сравнивайте в UI/логах.
- Не пытайтесь «исправить» desync отключением проверок или подавлением ошибок: это скрывает причину и ломает мультиплеер.

??? note "Внутреннее устройство движка (C++): SyncChecker и дампы"
    - `CGameServer::CheckSync` (`GameServer.cpp` L617+) под `#ifdef SYNCCHECK` собирает `syncResponse` клиентов по `outstandingSyncFrames`; при локальном клиенте использует его checksum как эталон, иначе выбирает наиболее частый; помечает `p.desynced` при несовпадении и формирует `desyncGroups`/`desyncSpecs`. Сообщения о SyncError рассылаются игрокам.
    - `Spring.GetPrevFrameSyncChecksum` (`LuaUnsyncedRead.cpp` L1334–L1351) возвращает `CSyncChecker::GetPrevChecksum()` в формате `%08x`; без `SYNCCHECK` возвращает `0` → `"00000000"`. `Platform.hasSyncChecksums` выставляется по `#ifdef SYNCCHECK` в `LuaConstPlatform.cpp` L154–L159.
    - `DesyncActionExecutor` (`SyncedGameCommands.cpp` L445–L480) сдвигает `midPos.x` у юнитов только у игрока-инициатора (`actionPlayerID == gu->myPlayerNum`), у остальных выполняет эквивалентные операции, не меняющие состояние; `/dumpstate` регистрируется в `UnsyncedGameCommands.cpp` L3717+; `DumpGameStateOnDesync` объявлен в `GlobalConfig.cpp` L70 (`defaultValue(true)`).
    - `LuaHandleSynced` заменяет `math.random`/`math.randomseed` на `SyncedRandom`/`SyncedRandomSeed` (gsRNG) и `pairs`/`next` на `SyncedPairs`/`SyncedNext`; synced Lua удаляет/ограничивает `dofile`, `loadfile`, `loadlib`, `require`, `io`, `os`, `debug`.
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Нет строк `[sync] frame=... checksum=...` | `Platform.hasSyncChecksums == false` (сборка без `SYNCCHECK`) или гаджет загрузился в synced | Проверьте `Platform.hasSyncChecksums`, `IsSyncedCode()` guard и лог загрузки гаджета |
| `GetPrevFrameSyncChecksum` недоступна / ошибка | Вызов из synced-кода | Вызывайте только в unsynced-гаджете `LuaRules/draw.lua`/unsynced-гаджете или LuaUI-виджете |
| `/desync` не вызывает расхождение | Cheat-режим не включён или в матче нет юнитов, у которых можно изменить `midPos` | Включите cheat, создайте юнита; помните, что `/desync` — намеренный тестовый триггер |
| Дампы не создаются | `DumpGameStateOnDesync=false` в `springsettings.cfg` или write-dir недоступен | Проверьте настройку и `--write-dir`; смотрите `infolog.txt` |
| Первое расхождение не находится | Используются `pairs`, `os.time` или плавающие вычисления в synced | Проверьте все synced-гаджеты на детерминизм; используйте `SyncedPairs`/сортировку, `ENABLE_STREFLOP` |
| Разные checksum при старте | У клиентов разные версии игры/карты/архивов | Сравните `modinfo`/checksum архивов и start script; проверьте `PATH_CHECKSUM` |

## Ограничения

- `DumpGameStateOnDesync`/`SYNCDEBUG`/`SYNCDEBUG`-сборка могут быть недоступны в вашей сборке; уточняйте `Platform.hasSyncChecksums` и версию бинарника.
- В `spring-headless` нет графики/UI, поэтому проверка LuaUI-части требует обычного клиента.
- Точный формат дампов и имена файлов зависят от версии/настроек; смотрите `infolog.txt` и `--write-dir`.

## Связанные разделы

- [../networking/desync.md](../networking/desync.md) · [../debugging/index.md](../debugging/index.md) · [../debugging/logging.md](../debugging/logging.md) · [../multiplayer/architecture.md](../multiplayer/architecture.md)
- [../tutorials/09-multiplayer-test.md](../tutorials/09-multiplayer-test.md) · [../lua-api/unsynced-read/spring-01.md](../lua-api/unsynced-read/spring-01.md)

??? info "Источники и проверка достоверности"
    - `rts/Net/GameServer.cpp` L617+; `rts/Lua/LuaUnsyncedRead.cpp` L1334–L1351; `rts/Lua/LuaConstPlatform.cpp` L154–L159; `rts/Game/SyncedGameCommands.cpp` L445–L480; `rts/Game/UnsyncedGameCommands.cpp` L3717+; `rts/System/GlobalConfig.cpp` L70; `rts/Lua/LuaHandleSynced.cpp`; `rts/Lua/LuaSyncedRead.cpp` L2189–L2230.
    - Статус: `VERIFIED_SOURCE`; реальный desync в рамках рецепта не воспроизводился (`PARTIAL`).
