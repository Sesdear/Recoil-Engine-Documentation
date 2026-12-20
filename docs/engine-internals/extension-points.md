# Точки расширения движка

Страница сводит в одну таблицу, где и как расширять Recoil Engine: Lua API и call-in'ы, теги определений, конфиги, чат-команды, `CEventClient`, VFS/архивы, pathfinding/move types, рендер, звук, Skirmish AI, Lua inter-call и `creg`-сериализацию. Она нужна разработчику движка, чтобы выбрать правильную точку входа до написания кода.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Практические пошаговые инструкции с примерами патчей — в [../engine-development/index.md](../engine-development/index.md).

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

## 4. Типичные ошибки при выборе точки расширения

| Ошибка | Последствие | Как исправить |
|---|---|---|
| Пытаться изменить поведение игры C++-патчем вместо Lua call-in'а | Лишняя пересборка движка и сложность поддержки | Сначала проверьте, хватает ли `LuaRules`/`LuaGaia`/`LuaUI` и существующих call-in'ов |
| Добавить synced-поле без детерминированного API/синхронизации | Desync у клиентов | Используйте `gsRNG`, `SyncedPrimitive`/простые типы, одинаковый порядок; см. `modifying-simulation.md` |
| Добавить `CONFIG(...)` без `headlessValue`/`dedicatedValue` | Неожиданное поведение в headless/dedicated | Задайте значения для особых сборок, см. [../engine-development/adding-config-variable.md](../engine-development/adding-config-variable.md) |
| Зарегистрировать Lua-функцию не в том `PushEntries`/таблице | Функция не видна моду или видна не в том контексте | Сверьтесь с [lua-bindings.md](lua-bindings.md) и [../engine-development/adding-lua-api.md](../engine-development/adding-lua-api.md) |
| Добавить synced-команду в `commandBlacklist` без серверной обработки | Клиенты не могут её выполнить | Оставьте команду вне blacklist или реализуйте `CGameServer::PushAction` |
| Менять `IPathManager`/`AMoveType` без учёта пулов и фоновых задач | UAF/переполнение буфера/desync | Проверьте `IPathManager` реализации, `for_mt_background` и размеры пулов |

## 5. Связанные материалы

- [../engine-development/index.md](../engine-development/index.md) — практические инструкции по каждой точке расширения.
- [../engine-development/adding-lua-api.md](../engine-development/adding-lua-api.md), [../engine-development/adding-definition-tag.md](../engine-development/adding-definition-tag.md), [../engine-development/adding-config-variable.md](../engine-development/adding-config-variable.md), [../engine-development/adding-game-command.md](../engine-development/adding-game-command.md).
- [../engine-development/modifying-simulation.md](../engine-development/modifying-simulation.md), [../engine-development/modifying-rendering.md](../engine-development/modifying-rendering.md), [../engine-development/modifying-pathfinding.md](../engine-development/modifying-pathfinding.md).
- [lua-bindings.md](lua-bindings.md), [event-system.md](event-system.md), [vfs.md](vfs.md), [commands.md](commands.md).
- [../lua/index.md](../lua/index.md), [../multiplayer/security.md](../multiplayer/security.md).

## Следующий шаг

[Перейти к иерархии классов →](class-hierarchy.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Lua/**`, `rts/Sim/Misc/DefinitionTag.*`, `rts/System/Config/ConfigVariable.h`, `rts/Game/{IGameCommands.h,IActionExecutor.h,SyncedGameCommands.cpp,UnsyncedGameCommands.cpp}`, `rts/System/EventClient.h`, `rts/System/EventHandler.*`, `rts/System/FileSystem/ArchiveLoader.cpp`, `rts/System/FileSystem/Archives/*`, `rts/Sim/Path/IPathManager.*`, `rts/Sim/MoveTypes/MoveTypeFactory.*`, `rts/ExternalAI/**`, `rts/Rendering/**`.

    Статус: перечень точек расширения и привязка к файлам/классам — `VERIFIED_SOURCE` по pinned commit; примеры патчей — `EXPERIMENTAL`.
