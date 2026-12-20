# Аудио и Skirmish AI подсистемы

Страница описывает внутреннее устройство двух независимых подсистем движка — звука (`ISound`/`CSound`/`NullSound`) и Skirmish AI (`CSkirmishAIHandler`, `CEngineOutHandler`, `AILibraryManager`): их классы, потоки, жизненный цикл и ограничения. Она нужна C++-разработчику, который меняет звук/EFX или интегрирует нового Skirmish AI.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Звук

### 1.1 Интерфейс и реализации

| Компонент | Файл | Роль | Статус |
|---|---|---|---|
| `ISound` | `rts/System/Sound/ISound.h` | Абстрактный интерфейс: `Initialize`, `Shutdown`, `GetInstance`, `HasSoundItem`, `PreloadSoundItem`, `GetDefSoundId`/`GetSoundId`, `GetSoundItem`, `GetNextBestSource`, `StopSoundItem`, `UpdateListener`, `NewFrame`, `ConfigNotify`, `PitchAdjust`, `Mute`, `SoundThreadQuit`, `CanLoadSoundDefs`, `LoadSoundDefs`, `GetSoundDevices` | `VERIFIED_SOURCE` ([ISound.h:21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.h#L21)) |
| `CSound` (OpenAL) | `rts/System/Sound/OpenAL/Sound.{h,cpp}` | Реализация через OpenAL: `Init`, `Kill`, `NewFrame`, `UpdateListener`, `PitchAdjust`, поток `UpdateThread`, менеджмент `CSoundSource`/`SoundItem`/каналов (`IAudioChannel`), EFX | `VERIFIED_SOURCE` ([Sound.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L122), [Sound.cpp:826](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L826)) |
| `NullSound` | `rts/System/Sound/Null/NullSound.{h,cpp}` | Заглушка для `NO_SOUND`/headless/отключённого звука: методы ничего не делают, `Mute()` возвращает `true` | `VERIFIED_SOURCE` ([NullSound.h:14](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/Null/NullSound.h#L14)) |
| `ISoundChannels`/`IAudioChannel` | `rts/System/Sound/ISoundChannels.h`, `IAudioChannel.*`, `Sound/OpenAL/AudioChannel.*` | Каналы `General`, `UnitReply`, `Battle`, `UserInterface`, `Music`; громкости `snd_vol*` | `VERIFIED_SOURCE` (`rts/System/Sound/ISound.cpp:33`) |

`ISound::Initialize(false)` вызывается в `SpringApp::Init()` после `LuaOpenGL::Init()`; `ISound::Shutdown` — в
`SpringApp::Kill`, `ISound::Shutdown(false)` при reload. Конфиги: `Sound` (bool, default true), `UseEFX`,
`UseSDLAudio`, `MaxSounds=128`, `PitchAdjust` (0/1/2), `snd_*` громкости, `snd_device`; headless-значения
отключают звук/EFX/SDL audio ([ISound.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L24) — `VERIFIED_SOURCE`).

### 1.2 Поток выполнения

- `CSound` создаёт отдельный поток `soundThread = Threading::CreateNewThread(std::bind(&CSound::UpdateThread, this,
  configHandler->GetInt("MaxSounds")), ...)`, внутри `SetAudioThread()`/`SetThreadName("openal"|"audio")`
  ([Sound.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L122), [Sound.cpp:831](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L831)).
- Общий `spring::recursive_mutex soundMutex` (глобальный в `Sound.cpp`) защищает вызовы `CSound`/`AudioChannel` из
  главного и звукового потоков ([Sound.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L49) — `VERIFIED_SOURCE`).
- В `SimFrame()` (unsynced-часть) вызывается `sound->NewFrame()`; в `UpdateUnsynced()` (не чаще 30 Гц/new sim frame)
  — `sound->UpdateListener(camera->GetPos(), camera->GetDir(), camera->GetUp())`; `PitchAdjust(gs->speedFactor)`
  при получении `NETMSG_INTERNAL_SPEED` ([Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741), [NetCommands.cpp:403](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L403) — `VERIFIED_SOURCE`).
- `CGame::LoadDefs` загружает `gamedata/sounds.lua` через `sound->LoadSoundDefs(&soundDefsParser)`; `chatSound =
  sound->GetDefSoundId("IncomingChat")` ([Game.cpp:640](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L640) — `VERIFIED_SOURCE`).
- Watchdog регистрирует `WDT_AUDIO` для потока звука (`Watchdog.h:11`).

### 1.3 Ограничения

- `ISound::LoadSoundDefs` — точка расширения: новая реализация звука должна реализовать `ISound` и подмениться в
  `ISound::Initialize`/`ChangeOutput`.
- Поток звука не должен напрямую обращаться к synced-состоянию без синхронизации; звук — unsynced подсистема.
- Подробнее о звуковых каналах/EFX см. раздел [../audio/index.md](../audio/index.md) и исходники
  `rts/System/Sound/OpenAL/*`.

## 2. Skirmish AI (внешние и Lua AI)

### 2.1 Компоненты

| Компонент | Файл | Роль | Статус |
|---|---|---|---|
| `CSkirmishAIHandler` | `rts/ExternalAI/SkirmishAIHandler.{h,cpp}` | Хранит synced-данные AI-инстансов (id → `SkirmishAIData`, библиотека, опции, хост-игрок, команда, состояние), сопоставление AI↔игрок↔команда; `LoadFromSetup`, `LoadPreGame` (Lua AI из `LuaAI.lua`), `CreateLocalSkirmishAI`, `NetCreateLocalSkirmishAI`, `SetLocalKillFlag`, `GetSkirmishAIsInTeam/ByPlayer` | `VERIFIED_SOURCE` ([SkirmishAIHandler.h:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.h#L22)) |
| `CEngineOutHandler` (`eoh`) | `rts/ExternalAI/EngineOutHandler.{h,cpp}` | Локальный диспетчер событий AI: `Create`/`Destroy`, `Update`, `UnitCreated/Finished/Destroyed/Damaged`, `WeaponFired`, `PlayerCommandGiven`, `CommandFinished`, `SendChatMessage`, `SendLuaMessages`, `CreateSkirmishAI`/`DestroySkirmishAI`, `Save`/`Load`; содержит `hostSkirmishAIs[MAX_AIS]`, `teamSkirmishAIs[MAX_TEAMS]` | `VERIFIED_SOURCE` ([EngineOutHandler.h:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.h#L24), [EngineOutHandler.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128)) |
| `AILibraryManager` | `rts/ExternalAI/AILibraryManager.{h,cpp}` | Обнаружение AI Interfaces (`InterfaceInfo.lua`) и Skirmish AI (`AIInfo.lua`, `AIOptions.lua`) в data-dir (`AI/Interfaces`, `AI/Skirmish`), загрузка/выгрузка разделяемых библиотек, версии/ключи (`AIInterfaceKey`, `SkirmishAIKey`), `--list-ai-interfaces`/`--list-skirmish-ais` | `VERIFIED_SOURCE` ([AILibraryManager.h:26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AILibraryManager.h#L26)) |
| `CSkirmishAIWrapper`/`CSkirmishAILibrary`/`CAIInterfaceLibrary` | `rts/ExternalAI/SkirmishAIWrapper.*`, `SkirmishAILibrary.*`, `AIInterfaceLibrary.*` | Обёртки загрузки shared library и вызовов C-интерфейса AI; мост событий/команд | `VERIFIED_SOURCE` ([EngineOutHandler.h:103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.h#L103)) |
| `CLuaAIImplHandler` | `rts/ExternalAI/LuaAIImplHandler.*` | Регистрация/поиск Lua-AI реализаций (`LuaAI.lua`), `GetLuaAIImplShortNames` | `VERIFIED_SOURCE` (`rts/ExternalAI/LuaAIImplHandler.h`) |
| Сетевые сообщения AI | `NETMSG_AICOMMAND`, `NETMSG_AICOMMAND_TRACKED`, `NETMSG_AICOMMANDS`, `NETMSG_AISHARE`, `NETMSG_AI_CREATED`, `NETMSG_AI_STATE_CHANGED` | Команды/создание/состояние AI в сети; сервер проверяет `ValidateAICommandTeam`/права | `VERIFIED_SOURCE` ([GameServer.cpp:1971](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1971)) |

### 2.2 Жизненный цикл AI в матче

```mermaid
sequenceDiagram
  participant Setup as GameSetup ([AI0]) / LuaRules
  participant SAI as CSkirmishAIHandler
  participant Net as CGameServer/сеть
  participant EOH as CEngineOutHandler
  participant Lib as AILibraryManager/SkirmishAIWrapper
  participant Sim as SimFrame/события

  Setup->>SAI: LoadFromSetup/LoadPreGame (SkirmishAIData)
  SAI->>SAI: CreateLocalSkirmishAI(id) (локальный хост)
  SAI->>Net: (при /aicontrol) NetCreateLocalSkirmishAI → NETMSG_AI_CREATED
  Net-->>SAI: broadcast AI_CREATED (server assigns skirmishAIId)
  SAI->>EOH: CreateSkirmishAI(id, savedGame)
  EOH->>Lib: AILibraryManager::FetchSkirmishAILibrary(key)
  Lib-->>EOH: CSkirmishAIWrapper (Init/события)
  loop каждый SimFrame (unsynced часть)
    Sim->>EOH: eoh->Update(gs->frameNum)
    EOH->>Lib: AI::Update
  end
  Sim->>EOH: UnitCreated/Damaged/Destroyed/WeaponFired/PlayerCommandGiven...
  EOH->>Lib: события AI (с фильтрацией по team/allied/LOS)
  Lib->>Sim: команды через callback/AICallback → NETMSG_AICOMMAND/COMMAND
```

- AI описывается в start script секцией `[AI0] { Name; ShortName; Team; Host; Version; [OPTIONS] }`; `ShortName`
  — короткое имя библиотеки Skirmish AI или Lua AI (`LuaAI.lua`). `CGameSetup::LoadSkirmishAIs` создаёт
  `SkirmishAIData` и проверяет имена (не допускает дубликаты имён игроков/AI) ([GameSetup.cpp:358](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L358) — `VERIFIED_SOURCE`).
- `CGame::LoadSkirmishAIs()` после загрузки Lua создаёт локальные AI игрока (`skirmishAIHandler.CreateLocalSkirmishAI(localAI, IsSavedGame())`), а для save — `LoadAIData()`/`PostLoadSkirmishAI` ([Game.cpp:898](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L898)).
- `CEngineOutHandler::Update()` вызывается в `SimFrame` (unsynced-часть, если `!skipping`) и передаёт AI их
  `Update(frame)`; события симуляции идут через `eoh->...` вызовы (юниты, оружие, команды, чат), с фильтрами
  `DO_FOR_TEAM_SKIRMISH_AIS`/`DO_FOR_ENEMY_SKIRMISH_AIS` (например, `UnitDestroyed`/`EnemyDestroyed` только
  видимым/своим AI) ([EngineOutHandler.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128), [EngineOutHandler.cpp:334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L334) — `VERIFIED_SOURCE`).
- `/aicontrol` (`AIControlActionExecutor`, unsynced command) позволяет создать AI в игре; сервер проверяет
  `aiControlFlags` (по умолчанию true = запрещено; см. `aiControlFlags.fill(true)` и `/aicontrol`), права на
  команду (`weAreLeader || singlePlayer || (weAreAllied && (cheating || !tai->HasLeader()))`), резервирует
  `skirmishAIId` и рассылает `NETMSG_AI_CREATED`. Клиент-хост создаёт локальный AI ([GameServer.cpp:1657](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1657), [UnsyncedGameCommands.cpp:1000](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1000) — `VERIFIED_SOURCE`).
- Lua AI (ShortName из `LuaAI.lua`) запускается через `LuaRules`/движковые Lua-биндинги, а не через C shared
  library; `CSkirmishAIHandler::IsLuaAI` проверяет `luaAIShortNames`.

### 2.3 Ограничения

- Максимум AI: `MAX_AIS = 255`; `CGameServer::Initialize()` предупреждает `Too many AIs ...` при превышении
  ([GameServer.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L247) — `VERIFIED_SOURCE`).
- Внешние AI-библиотеки загружаются как shared libraries и исполняются в процессе клиента (на машине `Host`);
  это доверенный код, не изолированный античитом.
- `AILibraryManager` читает `InterfaceInfo.lua`/`AIInfo.lua`/`AIOptions.lua` из data-dir; при отсутствии
  библиотеки AI не создаётся, ошибки логируются.
- Подробнее об интерфейсе AI — раздел документации [../artificial-intelligence/index.md](../artificial-intelligence/index.md) и
  `rts/ExternalAI/Interface/*`.

## 3. Типичные ошибки

| Симптом | Причина | Как проверить/исправить |
|---|---|---|
| Звука нет даже при `Sound=true` | Выбрана заглушка `NullSound` (`NO_SOUND`/headless/safemode/ошибка инициализации) или неверный `snd_device` | Проверьте логи `ISound::Initialize`/`ChangeOutput`, значения `Sound`/`UseSDLAudio`/`UseEFX`/`snd_*` |
| Артефакты/гонки звука | Обращение к `CLuaHandle`/synced-состоянию из потока звука | Звук — unsynced-подсистема; не вызывайте Lua/GL из `CSound::UpdateThread`; используйте `soundMutex`/существующие API |
| Треск/перегрузка при большом числе звуков | Мало `MaxSounds` или тяжёлые EFX | Увеличьте `MaxSounds` осторожно, проверьте `PitchAdjust`/EFX; headless принудительно ограничивает звук |
| AI не создаётся | Нет библиотеки/`AIInfo.lua` в data-dir или неверный `ShortName` в start script | Проверьте `--list-ai-interfaces`/`--list-skirmish-ais`, `AILibraryManager`, `LuaAI.lua` для Lua AI |
| AI не видит врага/событие | Событие отфильтровано по team/allied/LOS | Сверьте `DO_FOR_TEAM_SKIRMISH_AIS`/`DO_FOR_ENEMY_SKIRMISH_AIS` в `EngineOutHandler.cpp` |
| `Too many AIs` | Превышен `MAX_AIS = 255` | Уменьшите число AI или увеличьте лимит осознанно (нужна проверка сети/памяти) |

## 4. Связанные материалы

- [../audio/index.md](../audio/index.md), [../artificial-intelligence/index.md](../artificial-intelligence/index.md) — пользовательские разделы по звуку и AI.
- [../engine-internals/subsystem-interactions.md](subsystem-interactions.md) — как звук/AI встроены в кадр и сеть.
- [../engine-internals/extension-points.md](extension-points.md) — точки расширения звука и AI.
- [../multiplayer/security.md](../multiplayer/security.md), [../multiplayer/dedicated-server.md](../multiplayer/dedicated-server.md) — доверие к AI-библиотекам и хостинг.
- [../configuration/engine-config.md](../configuration/engine-config.md) — `Sound`, `MaxSounds`, `snd_*`.

## Следующий шаг

[Перейти к replay-системе →](replay-system.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/System/Sound/**`, `rts/ExternalAI/**`, `rts/Game/Game.cpp`, `rts/System/SpringApp.cpp`, `rts/Sim/Units/UnitHandler.cpp`, `rts/Net/GameServer.cpp`, `rts/Lua/LuaRules.cpp`.

    Ключевые ссылки: [ISound.h:21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.h#L21), [Sound.cpp:122](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L122), [Sound.cpp:826](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L826), [Sound.cpp:49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L49), [Sound.cpp:831](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L831), [ISound.cpp:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L24), [NullSound.h:14](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/Null/NullSound.h#L14), [Game.cpp:640](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L640), [Game.cpp:1741](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1741), [SkirmishAIHandler.h:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIHandler.h#L22), [EngineOutHandler.h:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.h#L24), [EngineOutHandler.cpp:128](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128), [EngineOutHandler.cpp:334](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L334), [AILibraryManager.h:26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AILibraryManager.h#L26), [EngineOutHandler.h:103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.h#L103), [GameServer.cpp:1971](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1971), [GameSetup.cpp:358](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L358), [Game.cpp:898](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L898), [GameServer.cpp:1657](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1657), [UnsyncedGameCommands.cpp:1000](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L1000), [GameServer.cpp:247](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L247), [NullSound.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/Null/NullSound.h#L15).

    Статус: классы, потоки, конфиги и ограничения — `VERIFIED_SOURCE` по pinned commit; пользовательские руководства по звуку/AI — отдельные разделы документации. Сборка/запуск не выполнялись.
