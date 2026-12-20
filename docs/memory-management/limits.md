# Лимиты памяти и численные ограничения

Страница собирает жёсткие лимиты и конфигурационные ограничения Recoil Engine `2026.11.11`: размеры мира, число юнитов/снарядов/игроков, лимиты Lua и пулов, сетевые и серверные пороги. Она нужна разработчику мода и администратору сервера, чтобы понимать, что произойдёт при достижении предела. Утверждения сверены с pinned-коммитом `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Жёсткие лимиты симуляции и протокола

| Константа | Значение | Где используется / последствия | Источник |
|---|---:|---|---|
| `GAME_SPEED` | `30` | Базовая частота симуляции (sim-кадров/с), `INV_GAME_SPEED=1/30`; тайминги GC/снарядов/скоростей | [GlobalConstants.h:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52) |
| `MAX_PLAYERS` | `251` | `CPlayerHandler`/`CGameServer::players` (reserve, assert); `playerNum` в пакетах — `uint8`, `SERVER_PLAYER=255` | [GlobalConstants.h:87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L87), [PlayerHandler.cpp:27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Players/PlayerHandler.cpp#L27) |
| `MAX_TEAMS` | `255` | `CTeamHandler`, `losStatus` массивы, `teamNum` в пакетах — `uint8` | [GlobalConstants.h:77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L77) |
| `MAX_AIS` | `255` | `CSkirmishAIHandler`, `CEngineOutHandler`, `skirmishAIId` — `uint8`; при превышении `Too many AIs` | [GlobalConstants.h:96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L96), [GameServer.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L247) |
| `MAX_UNITS` | `32000` | `UnitMemPool`, `CUnitHandler::idPool`, `MAX_UNITS + MAX_FEATURES < 65536` для 16-битной упаковки в сети | [GlobalConstants.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114) |
| `MAX_FEATURES` | `32000` | `FeatureMemPool`, `CFeatureHandler` | [GlobalConstants.h:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L115) |
| `MAX_PROJECTILES` | `128000` | `ProjMemPool`, `CProjectileHandler` | [GlobalConstants.h:116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L116) |
| `MAX_WEAPONS_PER_UNIT` | `32` | `WeaponMemPool` (capacity `MAX_UNITS*32`), `UnitDefWeapon` массив | [GlobalConstants.h:126](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L126) |
| `UNIT_SLOWUPDATE_RATE` | `15` | `CUnitHandler::SlowUpdateUnits` (порция юнитов раз в 15 кадров) | [GlobalConstants.h:60](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L60) |
| `MAX_COMMAND_PARAMS` | `8` | `Command::params[8]`; большие наборы — через пул параметров/`CCommandQueue` | [Command.h:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L146) |
| `CCommandQueue::maxTagValue` | `1 << 24` (16777216) | Тег команды циклически `1..maxTagValue-1` | [CommandQueue.h:23](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandQueue.h#L23) |
| `GameData::MAX_PACKED_SIZE` | `65535` | Пакет `NETMSG_GAMEDATA` (`uint16` размер); больше — `Pack()` возвращает nullptr, `GameDataTooLarge` | [GameData.h:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.h#L17), [GameData.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L83) |
| `ChatMessage::MAX_MSG_SIZE` | `127` (`UINT8_MAX/2`) | Максимальная длина сообщения чата | [ChatMessage.h:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ChatMessage.h#L22) |
| UDP chunk | `254` байт данных, `headerSize=5` | `Chunk::maxSize=254`; фрагментация сообщений | [UDPConnection.h:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L30) |
| UDP packet buffer / MTU | `4096` buffer, MTU default `1400` (min `400`) | `Configured MaximumTransmissionUnit`; Packet собирается до MTU | [UDPConnection.cpp:25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L25), [GlobalConfig.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L34) |
| `ThreadPool::MAX_THREADS` | `32` | Максимум воркеров (включая главный в `GetNumThreads()`), `WorkerThreadCount` clamp | [ThreadPool.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.h#L137), [ThreadPool.cpp:135](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L135) |

## 2. Ограничения пулов и конфигурационные лимиты

| Параметр | Default / диапазон | Что ограничивает | Источник |
|---|---|---|---|
| `SLuaAllocLimit::MAX_ALLOC_BYTES` | `1536 MiB` default; `system.LuaAllocLimit` в `modrules.lua` (MB) | Суммарная память Lua (все состояния); превышение → OOM; synced OOM завершает игру | [LuaAllocState.h:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8), [ModInfo.cpp:212](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L212) |
| `UseLuaMemPools` | `true` | Включает `LuaMemPool` (smmalloc-пулы) | [SpringApp.cpp:113](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L113) |
| `LuaMemPool` бакеты | 32 бакета × 16 байт (`INTERNAL_ALLOC_SIZE=512`), `PassThroughPool<32, 4*1024*1024>` | Внутренние аллокации Lua до 512 байт идут из smmalloc-пула | [LuaMemPool.h:53](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMemPool.h#L53) |
| `LuaGarbageCollectCtrl` defaults | `itersPerBatch=INT_MAX`, `numStepsPerIter=10`, `min=1`, `max=10000`, `minLoopRunTime=0`, `maxLoopRunTime=100` мс | Квантование GC Lua | [LuaGarbageCollectCtrl.h:8](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGarbageCollectCtrl.h#L8) |
| `LuaGarbageCollectionMemLoadMult` | `1.33` (1..100) | Влияние занятой памяти на частоту GC | [LuaHandle.cpp:75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L75) |
| `LuaGarbageCollectionRunTimeMult` | `5.0` мс (min 1) | Бюджет времени GC-цикла | [LuaHandle.cpp:76](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L76) |
| `TextureMemPoolSize` | `512` MB (min 0; 0 = отключить) | RAM-пул `CBitmap` (`TexMemPool`); не VRAM | [SpringApp.cpp:112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L112), [Bitmap.cpp:1089](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L1089) |
| `MaxParticles` | `10000` (headless 0, min 0) | Лимит частиц эффектов | [ProjectileHandler.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L49) |
| `MaxNanoParticles` | `2000` (headless 0, min 0) | Лимит nano-частиц | [ProjectileHandler.cpp:50](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ProjectileHandler.cpp#L50) |
| `WorkerThreadCount` | `-1` (auto), `safemodeValue=0`, min `-1` | Число потоков пула, включая главный; clamp до `min(32, logicalCores)` | [ThreadPool.cpp:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Threading/ThreadPool.cpp#L44) |
| `LoadingMT` | `0` (экспериментальный) | Многопоточная загрузка; увеличивает потребление памяти из-за offscreen GL-контекста/потоков | [LoadScreen.cpp:46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/LoadScreen.cpp#L46) |
| `LinkOutgoingBandwidth` | `64*1024` Б/с (0 = без лимита) | Исходящий трафик `UDPConnection` | [GlobalConfig.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L38) |
| `LinkIncomingSustainedBandwidth` / `PeakBandwidth` / `MaxPacketRate` / `MaxWaitingPackets` | `2048` / `32768` Б/с / `64` / `512` | Входящие лимиты сервера; при превышении droppable-пакеты отбрасываются/задерживаются | [GlobalConfig.cpp:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L42) |
| `MaximumTransmissionUnit` | `1400` (min 400) | Размер UDP Packet, собираемого из chunks | [GlobalConfig.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L34) |
| `NetworkTimeout` / `InitialNetworkTimeout` / `ReconnectTimeout` | `120` / `30` / `15` с | Таймауты соединения/pre-game/reconnect | [GlobalConfig.cpp:16](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L16) |
| `MaxUnits` (`modoptions`) | default `32000` | `CGameSetup::maxUnitsPerTeam`; влияет на лимиты команд/`CUnitHandler::CalcMaxUnits`; не может превышать `MAX_UNITS` в сумме | [GameSetup.cpp:637](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L637), [UnitHandler.cpp:518](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L518) |
| `MaxSounds` | `128` (headless 1, min 1) | Одновременные звуки (аудио-поток) | [ISound.cpp:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L30) |
| `HangTimeout` | `60` с (-1..600) | Watchdog: порог зависания | [Watchdog.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/Watchdog.cpp#L24) |

## 3. Оценки памяти из комментариев кода

- `WeaponMemPool.h`: комментарий `// NOTE: ~742MB, way too big for 32-bit builds` для `StaticMemPool<MAX_UNITS *
  MAX_WEAPONS_PER_UNIT, AlignUp(sizeof(CPlasmaRepulser),8), 8>` на x86_64 — это **оценка авторов в комментарии**,
  не измерение (`DOCUMENTED`), и она объясняет, почему на не-x86_64 используется `FixedDynMemPool` с меньшим
  начальным выделением ([WeaponMemPool.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponMemPool.h#L15)).
- `UnitMemPool`/`FeatureMemPool`/`ProjMemPool` на x86_64 статически резервируют память под `MAX_*` объектов
  (через `StaticMemPool` — `std::array` страниц), поэтому фактическое потребление = `N * sizeof(largest type)` +
  служебный массив `indcs` (`N * sizeof(size_t)`). Точные размеры зависят от компилятора/платформы; при
  необходимости измеряйте `sizeof` в своей сборке, не полагайтесь на оценок.
- `CDemoRecorder` резервирует `8 MiB` на строковый буфер клиента/сервера (`reserve(8*1024*1024)`) — это
  фиксированный запас памяти на активную запись ([DemoRecorder.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L63) — `VERIFIED_SOURCE`).
- `packetCache` сервера не имеет лимита и хранит копии broadcast-пакетов, пока `canReconnect || allowSpecJoin`
  (иначе очищается при старте игры) ([GameServer.cpp:579](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L579), [GameServer.cpp:2264](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2264) — `VERIFIED_SOURCE`).

## 4. Что происходит при достижении лимитов

| Лимит | Поведение | Источник |
|---|---|---|
| Единицы юнитов команды | `CTeam::AtUnitLimit()`/`CUnitHandler::CanBuildUnit`: производство/создание отклоняется; `maxThisUnit` ограничивает число юнитов одного типа | [UnitHandler.cpp:510](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L510) |
| `UnitMemPool`/`FeatureMemPool`/`ProjMemPool`/`WeaponMemPool` | `FixedDynMemPool` возвращает `nullptr`, вызывающий код проверяет `CanAdd*`/`CanAddUnit`; `StaticMemPool` — assert в `allocMem`, в release UB → не допускайте переполнения | [MemPoolTypes.h:250](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L250), [MemPoolTypes.h:296](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/MemPoolTypes.h#L296) |
| `MAX_PLAYERS`/`MAX_TEAMS`/`MAX_AIS` | `PlayerHandler` assert на resize > `MAX_PLAYERS`; сервер `Too many Players/AIs`; ID `uint8` не вместит больше | [PlayerHandler.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Players/PlayerHandler.cpp#L38), [GameServer.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L247) |
| Lua OOM | `spring_lua_alloc` возвращает nullptr → Lua OOM; лог `[OOM]`; synced OOM → `gu->globalQuit=true` (принудительный рестарт) | [LuaUser.cpp:272](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/LuaUser.cpp#L272), [Game.cpp:1217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1217) |
| `TextureMemPoolSize` | При исчерпании `TexMemPool` логирует ошибку `failed to allocate bitmap ... from pool`, `Alloc` может вернуть некорректный индекс/использовать fallback (см. `TexMemPool::AllocIdx`); при `0` используется `TexNoMemPool` (обычный new/delete) | [Bitmap.cpp:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L146), [Bitmap.cpp:355](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L355) |
| `GameDataTooLarge` | Start script + хэши после zlib > 65535 байт → клиент не получит `GameData`, подключение отклоняется/сервер пишет `GameDataTooLarge` | [GameData.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L83), [GameServer.cpp:200](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L200) |
| Входящий трафик | Сервер отбрасывает/задерживает droppable-пакеты (`NETMSG_SYNCRESPONSE`/`KEYFRAME` не дропаются), может прислать предупреждение `Bandwidth limit ...`/`Waiting packet limit ...` | [GameServer.cpp:2020](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2020) |

## 5. Типичные ошибки

| Ошибка | Что происходит | Как избежать |
|---|---|---|
| Планировать юнитов больше `MAX_UNITS`/`MaxUnits` | Лимит команды/`CalcMaxUnits` отклоняет создание; `StaticMemPool` в release не проверяет переполнение | Задавайте `MaxUnits` в разумных пределах и проверяйте лимиты |
| Ожидать неограниченный Lua | `LuaAllocLimit` (default 1536 MiB) → `[OOM]`; synced OOM завершает игру | Настраивайте `system.LuaAllocLimit`, следите за утечками |
| Держать `packetCache` без нужды | Кэш растёт при `canReconnect || allowSpecJoin` до конца партии | Отключайте reconnect/spectator join, если не нужны |
| Считать `TextureMemPoolSize` лимитом VRAM | Это RAM-пул битмапов | VRAM контролируйте через Tracy/`GetVidMemUsage` |
| Забыть про `GameDataTooLarge` | Start script + хэши > 65535 байт после сжатия — подключение не состоится | Сокращайте скрипт/опции |
| Ожидать, что `spring-dedicated` освободит память клиента | Каждый клиент симулирует сам; dedicated лишь хранит кэш/демо | Планируйте RAM клиентов и сервера отдельно |

## Связанные материалы

- [Управление памятью: обзор](index.md)
- [Lua GC и `LuaMemPool`](lua-gc.md)
- [Пулы и аллокаторы](pools-and-allocators.md)
- [Локальность данных и кэш](cache-locality.md)
- [Сеть и синхронизация](../networking/index.md)
- [Multiplayer: dedicated server](../multiplayer/dedicated-server.md)
- [Конфигурация движка](../configuration/engine-config.md)

## Следующий шаг

Перейдите к измерению производительности и поиску узких мест: [Производительность](../performance/index.md).

??? info "Источники и проверка достоверности"

    Значения и поведение при достижении лимитов сверены с pinned-коммитом
    `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`VERIFIED_SOURCE`), кроме явно помеченных оценок из комментариев
    (`DOCUMENTED`, не измерения).

    Источники: `rts/Sim/Misc/GlobalConstants.h`, `rts/Sim/Units/UnitMemPool.h`,
    `rts/Sim/Features/FeatureMemPool.h`, `rts/Sim/Projectiles/ProjectileMemPool.h`,
    `rts/Sim/Weapons/WeaponMemPool.h`, `rts/Lua/LuaAllocState.h`, `rts/Sim/Misc/ModInfo.cpp`,
    `rts/Lua/LuaGarbageCollectCtrl.h`, `rts/Lua/LuaMemPool.h`, `rts/Sim/Units/CommandAI/CommandQueue.h`,
    `rts/Sim/Units/CommandAI/Command.h`, `rts/System/Net/UDPConnection.{h,cpp}`,
    `rts/Game/GameData.h`, `rts/Game/ChatMessage.h`, `rts/System/GlobalConfig.cpp`,
    `rts/System/Threading/ThreadPool.cpp`, `rts/System/SpringApp.cpp`, `rts/Game/LoadScreen.cpp`,
    `rts/Sim/Projectiles/ProjectileHandler.cpp`.
