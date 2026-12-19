# Точки расширения движка

> Источники: `rts/Lua/**`, `rts/Sim/Misc/DefinitionTag.*`, `rts/System/Config/ConfigVariable.h`,
> `rts/Game/{IGameCommands.h,IActionExecutor.h,SyncedGameCommands.cpp,UnsyncedGameCommands.cpp}`,
> `rts/System/EventClient.h`, `rts/System/EventHandler.*`, `rts/System/FileSystem/ArchiveLoader.cpp`,
> `rts/System/FileSystem/Archives/*`, `rts/Sim/Path/IPathManager.*`, `rts/Sim/MoveTypes/MoveTypeFactory.*`,
> `rts/ExternalAI/**`, `rts/Rendering/**`. Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.
> Практические пошаговые инструкции с примерами патчей — в [../engine-development/index.md](../engine-development/index.md).

## 1. Сводная таблица точек расширения

| Точка | Что расширяет | Где подключать | Пример/статус |
|---|---|---|---|
| Lua API (synced/unsynced) | Новые функции/константы в `Spring.*`, `Engine.*`, call-in'ы/out'ы | `rts/Lua/Lua*Ctrl/Read/Const*/Defs` + регистрация в `PushEntries` соответствующего контекста | [lua-bindings.md](lua-bindings.md), [../engine-development/adding-lua-api.md](../engine-development/adding-lua-api.md) — `VERIFIED_SOURCE` |
| Lua call-in/control | Логика мода без изменения C++ | `Events.def` + `CEventHandler`/`CEventClient`; для игры — `LuaRules`/`LuaGaia`/`LuaUI` | [event-system.md](event-system.md) — `VERIFIED_SOURCE` |
| Определения (`DEFTAG`/`WEAPONTAG`) | Новые поля `UnitDef`/`WeaponDef`/`FeatureDef`/`MoveDef` и Lua-доступ | `rts/Sim/Units/UnitDef.cpp`, `WeaponDef.cpp`, `FeatureDef.cpp`, `MoveDef.cpp` (`DEFTAG(Defs, ...)`), затем `Lua*Defs.cpp` (`ADD_*`, `ADD_FUNCTION`) | [../engine-development/adding-definition-tag.md](../engine-development/adding-definition-tag.md) — `VERIFIED_SOURCE` |
| Config variables | Новые настройки `springsettings.cfg`/CLI-метаданные | `CONFIG(type, Name)` в `.cpp` около использования; чтение через `configHandler->Get*`; observer через `NotifyOnChange` | [../engine-development/adding-config-variable.md](../engine-development/adding-config-variable.md) — `VERIFIED_SOURCE` |
| Чат-команды | `/command` synced/unsynced | Наследник `ISyncedActionExecutor`/`IUnsyncedActionExecutor`, регистрация в `AddDefaultActionExecutors()`; при необходимости — `commandBlacklist` в `GameServer.cpp` | [../engine-development/adding-game-command.md](../engine-development/adding-game-command.md), [commands.md](commands.md) — `VERIFIED_SOURCE` |
| C++ `CEventClient` | Собственный слушатель событий движка | Наследовать `CEventClient`, зарегистрировать через `eventHandler.AddClient(this)`; `RegisterLinkedEvents<T>()`; учитывать `synced_`/`GetReadAllyTeam` | [event-system.md](event-system.md) — `VERIFIED_SOURCE` |
| VFS/архивы | Новый формат архивов/загрузчик | `IArchive`/`IArchiveFactory`, фабрика в `CArchiveLoader` (`ArchiveTypes.h`, `rts/lib/CMakeLists.txt`/`rts/System/FileSystem/CMakeLists.txt`) | [vfs.md](vfs.md), `rts/System/FileSystem/ArchiveLoader.cpp` — `VERIFIED_SOURCE` |
| Pathfinding | Новый/альтернативный path manager | Наследник `IPathManager`, выбор в `IPathManager::GetInstance(int type)` и `ModInfo::pathFinderSystem` (`HAPFS_TYPE=0`, `QTPFS_TYPE=1`) | [../engine-development/modifying-pathfinding.md](../engine-development/modifying-pathfinding.md) — `VERIFIED_SOURCE` |
| Move types | Новые стратегии движения | Наследник `AMoveType`, создание в `MoveTypeFactory::GetMoveType`/`GetScriptMoveType`, inline-буфер `CUnit::amtMemBuffer`/`smtMemBuffer` (проверить размер) | `rts/Sim/MoveTypes/*`, [units-and-objects.md](units-and-objects.md) — `VERIFIED_SOURCE` |
| Rendering | Новые проходы/шейдеры/формы отрисовки | `CWorldDrawer`, `CEventHandler::Draw*`, `Shader::IProgramObject`/`CShaderHandler`, `CSceneTarget`, `CGlobalRendering` | [rendering-loop.md](rendering-loop.md), [../engine-development/modifying-rendering.md](../engine-development/modifying-rendering.md) — `VERIFIED_SOURCE` |
| Audio | Новая звуковая реализация | Реализовать `ISound`, подменить в `ISound::Initialize`/сборке (`sound-impl` target) | [audio-and-ai-subsystems.md](audio-and-ai-subsystems.md) — `VERIFIED_SOURCE` |
| Skirmish AI | Новый AI/интерфейс | C++ shared library с `InterfaceInfo.lua`/`AIInfo.lua`/`AIOptions.lua` в data-dir; либо Lua AI через `LuaAI.lua`; `AILibraryManager`/`CEngineOutHandler` | [audio-and-ai-subsystems.md](audio-and-ai-subsystems.md), `rts/ExternalAI/**` — `VERIFIED_SOURCE` |
| Lua inter-call | Вызовы между Lua-контекстами | `Script.LuaRules`/`LuaGaia`/`LuaUI` (`LuaInterCall.cpp`) и `SendToUnsynced` | [lua-bindings.md](lua-bindings.md) — `VERIFIED_SOURCE` |
| `creg` сериализация | Сохранение/загрузка пользовательских классов | `CR_DECLARE_STRUCT`/`CR_BIND`/`CR_REG_METADATA` в типах, используемых в `CregLoadSaveHandler`; `--test-creg` | `rts/System/creg/*`, `rts/System/LoadSave/CregLoadSaveHandler.*` — `VERIFIED_SOURCE` |

## 2. Как выбрать точку расширения

1. **Правило игры/режима/UI** → Lua (LuaRules/LuaGaia/LuaUI) и call-in'ы; C++ не требуется. Проверьте, что
   логика не использует unsynced-состояние в synced-контексте.
2. **Новое поле юнита/оружия/фичи** → `DEFTAG`/`WEAPONTAG` + чтение в C++ и (при необходимости) `Lua*Defs`;
   если поле влияет на симуляцию — оно должно быть детерминированным и попадать в sync/сеть только через
   существующие механизмы (сетевых полей определений нет: они загружаются из одинаковых архивов у всех клиентов).
3. **Новая настройка** → `CONFIG(...)` + чтение, при необходимости `ConfigNotify`; помните о `headlessValue`/
   `dedicatedValue`/`safemodeValue` для разных сборок.
4. **Новая чат-команда** → `SyncedGameCommands` (если меняет симуляцию у всех) или `UnsyncedGameCommands`
   (локальная); если команда должна исполняться только хостом — добавьте её в `CGameServer::commandBlacklist`.
5. **Новый формат файла/архива** → `IArchive`/`IArchiveFactory` + `CArchiveLoader`; не забудьте, что `unitsync`
   и `pr-downloader` могут иметь собственную поддержку форматов (проверьте `tools/unitsync`, `tools/pr-downloader`).
6. **Новый pathfinder/movetype/renderer** → наследование существующих интерфейсов и регистрация в фабрике/выборе;
   проверьте лимиты пулов (`Capital`/inline-буферы) и синхронизацию/потоки.

## 3. Ограничения и правила безопасности

- Не добавляйте новые глобальные состояния, влияющие на симуляцию, без детерминизма и синхронизации версии;
  любое изменение synced-поведения требует согласованной версии у всех клиентов (см. `SYNCCHECK`/`--sync-version`,
  [../networking/desync.md](../networking/desync.md)).
- Не вызывайте Lua/GL/симуляцию из рабочих потоков без предусмотренных блокировок (`CLoadLock`, `CModelsLock`,
  главный поток); см. [../multithreading/index.md](../multithreading/index.md).
- Не ослабляйте проверки входных данных Lua/сети (`luaL_check*`, `UnpackPacketException`, проверки `playerNum`);
  см. [../multiplayer/security.md](../multiplayer/security.md).
- Публичные Lua API — контракт совместимости; для изменений используйте `deprecated`/`Engine.FeatureSupport`/
  новые поля, не ломая существующие сигнатуры (см. [../engine-development/backward-compatibility.md](../engine-development/backward-compatibility.md)).
- Примеры патчей в `docs/engine-development/patches/` — демонстрационные, не применялись к движку и не
  проверялись сборкой (`EXPERIMENTAL`).
