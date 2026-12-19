# Внешние Skirmish AI (C/C++ интерфейс)

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) для интерфейса `C 0.1`, загрузчика, событий, команд и callback-структуры; `VERIFIED_RUNTIME` для состава установленных AI (см. `inventory/runtime/skirmish-ais.txt`, `ai-interfaces.txt`). Архитектура внешнего AI: движок загружает разделяемую библиотеку AI через библиотеку-интерфейс, передаёт ей события и callback для чтения состояния и отправки команд.

## Компоненты и поток управления

```mermaid
sequenceDiagram
    participant E as CEngineOutHandler / SkirmishAIHandler
    participant IF as AI Interface (C 0.1)
    participant AI as libSkirmishAI.so
    participant CB as SSkirmishAICallback

    E->>IF: loadSkirmishAILibrary(shortName, version)
    IF->>AI: dlopen + поиск init/handleEvent/release
    E->>AI: init(skirmishAIId, callback*) (опционально)
    E->>AI: handleEvent(EVENT_INIT, SInitEvent{id, callback, savedGame})
    loop каждый кадр (≈30 Гц)
        E->>AI: handleEvent(EVENT_UPDATE, SUpdateEvent{frame})
    end
    E->>AI: handleEvent(EVENT_UNIT_CREATED / ... / EVENT_ENEMY_*)
    AI->>CB: Engine_handleCommand(id, COMMAND_TO_ID_ENGINE, -1, topic, &cmd)
    CB->>E: выполнить синхронизированную команду (build/move/attack/...)
    E->>AI: handleEvent(EVENT_RELEASE, SReleaseEvent{reason})
    E->>AI: release(skirmishAIId)
    E->>IF: unloadSkirmishAILibrary(...)
```

Источники: [`Interface.cpp#L31-L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/Interface.cpp#L31-L177), [`SkirmishAIWrapper.cpp#L120-L203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L120-L203), [`EngineOutHandler.cpp#L523-L558`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L558), [`SSkirmishAICallback.h#L26-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAICallback.h#L26-L52) (`VERIFIED_SOURCE`).

## Интерфейс `C 0.1`

`AI/Interfaces/C/data/InterfaceInfo.lua` ([`InterfaceInfo.lua#L16-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/data/InterfaceInfo.lua#L16-L50), `VERIFIED_SOURCE`):

| Свойство | Значение |
|---|---|
| `shortName` | `C` |
| `version` | `0.1` |
| `name` | `default C AI Interface` |
| `description` | `This interface is needed for C and C++ AIs` |
| `url` | `https://springrts.com/wiki/AIInterface:C` |
| `supportedLanguages` | `C, C++` |
| `supportsLookup` | `false` |

`CInterface::LoadSkirmishAILibrary` ([`Interface.cpp#L31-L58`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/Interface.cpp#L31-L58), [`Interface.cpp#L96-L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/Interface.cpp#L96-L177), `VERIFIED_SOURCE`):

- находит файл `libSkirmishAI.so` (или `SkirmishAI.dll`) в `dataDir` из `AIInfo.lua` (`SkirmishAI_Info_getValueByKey(..., SKIRMISH_AI_PROPERTY_DATA_DIR)`), загружает `sharedLib_load`;
- ищет символы:
  - `getLevelOfSupportFor` — **опционально** (если отсутствует, не ошибка);
  - `init` — опционально (можно инициализироваться в `EVENT_INIT`);
  - `release` — опционально (можно освобождаться в `EVENT_RELEASE`);
  - `handleEvent` — **обязательно**: если символа нет, пишется ошибка `reportInterfaceFunctionError`, библиотека бесполезна.
- вызывающие соглашения задаются `CALLING_CONV` (`ExportDefines.h`: `__cdecl`/`__stdcall` в зависимости от платформы) ([`ExportDefines.h#L51-L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/ExportDefines.h#L51-L76), `VERIFIED_SOURCE`); экспортируемые функции объявляются через `EXPORT(type)`.
- У интерфейса также есть экспорты `initStatic`, `releaseStatic`, `loadSkirmishAILibrary`, `unloadSkirmishAILibrary`, `unloadAllSkirmishAILibraries` ([`InterfaceExport.cpp#L15-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/InterfaceExport.cpp#L15-L50), `VERIFIED_SOURCE`).

### `SSkirmishAILibrary` (что экспортирует AI)

Определён в [`SSkirmishAILibrary.h#L108-L217`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAILibrary.h#L108-L217) (`VERIFIED_SOURCE`):

| Функция | Обязательна | Назначение |
|---|---|---|
| `getLevelOfSupportFor(aiShortName, aiVersion, engineVersionString, engineVersionNumber, aiInterfaceShortName, aiInterfaceVersion)` | Нет | Уровень поддержки версии движка/интерфейса (`enum LevelOfSupport`) |
| `init(skirmishAIId, callback)` | Нет | Создать/инициализировать экземпляр AI до `EVENT_INIT`; вернуть `0` при успехе |
| `release(skirmishAIId)` | Нет | Освободить экземпляр после `EVENT_RELEASE`; вернуть `0` |
| `handleEvent(skirmishAIId, topicId, data)` | **Да** | Основной обработчик событий; `topicId` — `EVENT_*`, `data` — указатель на соответствующую `S*Event`-структуру; `0` = успех |

> `AIInfo.lua` задаёт `loadSupported` (`"yes"`/`"no"`): если `"no"`, то `IsLoadSupported()` возвращает `false`, и при загрузке сохранения движок не полагается на `EVENT_LOAD`, а заново «проигрывает» состояние через `PostLoad`/события юнитов ([`SkirmishAIWrapper.cpp#L108-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L108-L118), [`SkirmishAIWrapper.h#L100`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.h#L100), `VERIFIED_SOURCE`).

## События (`AISEvents.h`)

28 топиков, значения фиксированы для совместимости ([`AISEvents.h#L30-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISEvents.h#L30-L60), `VERIFIED_SOURCE`):

| ID | Событие | Структура / примечание |
|---|---|---|
| 0 | `EVENT_NULL` | — |
| 1 | `EVENT_INIT` | `SInitEvent{skirmishAIId, callback, savedGame}` — первый событие экземпляра; `callback` — тот же `SSkirmishAICallback*` |
| 2 | `EVENT_RELEASE` | `SReleaseEvent{reason}` — последний событие; `reason`: 0 unspecified, 1 game ended, 2 team died, 3 AI killed, 4 AI crashed, 5 failed init, 6 connection lost, 7 other |
| 3 | `EVENT_UPDATE` | `SUpdateEvent{frame}` — каждый игровой кадр (≈30 Гц); `frame` — номер кадра |
| 4 | `EVENT_MESSAGE` | `SMessageEvent{player, message}` — чат |
| 5 | `EVENT_UNIT_CREATED` | `SUnitCreatedEvent{unit, builder}` — юнит создан (обычно нанофрейм, 1 HP, ещё не принимает команды) |
| 6 | `EVENT_UNIT_FINISHED` | `SUnitFinishedEvent{unit}` — достроен, готов принимать команды |
| 7 | `EVENT_UNIT_IDLE` | `SUnitIdleEvent{unit}` — завершил команду/стройку и очередь пуста |
| 8 | `EVENT_UNIT_MOVE_FAILED` | `SUnitMoveFailedEvent{unit}` |
| 9 | `EVENT_UNIT_DAMAGED` | `SUnitDamagedEvent{unit, attacker, damage, dir_posF3, weaponDefId, paralyzer}` |
| 10 | `EVENT_UNIT_DESTROYED` | `SUnitDestroyedEvent{unit, attacker, weaponDefID}` |
| 11 | `EVENT_UNIT_GIVEN` | `SUnitGivenEvent{unitId, oldTeamId, newTeamId}` — при передаче и захвате обе команды получают событие |
| 12 | `EVENT_UNIT_CAPTURED` | `SUnitCapturedEvent{unitId, oldTeamId, newTeamId}` |
| 13/14 | `EVENT_ENEMY_ENTER_LOS` / `LEAVE_LOS` | `SEnemyEnterLOSEvent`/`SEnemyLeaveLOSEvent{enemy}` |
| 15/16 | `EVENT_ENEMY_ENTER_RADAR` / `LEAVE_RADAR` | аналогично |
| 17 | `EVENT_ENEMY_DAMAGED` | `SEnemyDamagedEvent{enemy, attacker, damage, dir_posF3, weaponDefId, paralyzer}` |
| 18 | `EVENT_ENEMY_DESTROYED` | `SEnemyDestroyedEvent{enemy, attacker}` |
| 19 | `EVENT_WEAPON_FIRED` | `SWeaponFiredEvent{unitId, weaponDefId}` |
| 20 | `EVENT_PLAYER_COMMAND` | `SPlayerCommandEvent` — выделенные юниты, команда, игрок |
| 21 | `EVENT_SEISMIC_PING` | `SSeismicPingEvent{pos_posF3, strength}` |
| 22 | `EVENT_COMMAND_FINISHED` | `SCommandFinishedEvent{unitId, commandId, commandTopicId}` |
| 23 | `EVENT_LOAD` | `SLoadEvent{file}` — абсолютный путь к временному файлу (read-only) |
| 24 | `EVENT_SAVE` | `SSaveEvent{file}` — абсолютный путь к временному файлу (writable) |
| 25 | `EVENT_ENEMY_CREATED` | `SEnemyCreatedEvent{enemy}` |
| 26 | `EVENT_ENEMY_FINISHED` | `SEnemyFinishedEvent{enemy}` |
| 27 | `EVENT_LUA_MESSAGE` | `SLuaMessageEvent{inData}` — сообщение из unsynced Lua через `Spring.SendSkirmishAIMessage(aiTeam, message)` (`eoh->SendLuaMessages` → `SendLuaMessage`; поле `inData`) |

### Сохранение/загрузка через `EVENT_SAVE`/`EVENT_LOAD`

`CSkirmishAIWrapper::Save` создаёт временный файл `save-team<team>_id<id>.tmp`, отправляет `EVENT_SAVE` с его путём, затем копирует содержимое в поток сохранения (если файл создан) и удаляет временный файл. `Load` — обратный процесс: копирует поток во временный файл, отправляет `EVENT_LOAD`, удаляет файл ([`SkirmishAIWrapper.cpp#L255-L303`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L255-L303), `VERIFIED_SOURCE`). AI должен сам сериализовать/восстановить своё состояние в этот файл. Если `loadSupported=no` или AI не поддерживает загрузку, движок может «дослать» события по существующим юнитам (`PostLoadSkirmishAI` → `PostLoad`), но это не заменяет точное восстановление произвольного состояния.

## Команды AI → движок (`AISCommands.h`)

Все изменения состояния идут через `Engine_handleCommand` (синхронизированные команды; `AISCommands.h#L20-L30`), а «чтение» — через callback-функции `SSkirmishAICallback` (unsynced-снимок). Всего 97 топиков (`NUM_CMD_TOPICS = 97`) ([`AISCommands.h#L38-L144`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISCommands.h#L38-L144), `VERIFIED_SOURCE`):

| Группа | Примеры топиков |
|---|---|
| Юниты: производство/приказы | `COMMAND_UNIT_BUILD`, `STOP`, `WAIT`, `WAIT_TIME`, `WAIT_DEATH`, `WAIT_SQUAD`, `WAIT_GATHER`, `MOVE`, `PATROL`, `FIGHT`, `ATTACK`, `ATTACK_AREA`, `GUARD`, `REPAIR`, `RECLAIM_UNIT`, `RECLAIM_AREA`, `RECLAIM_FEATURE`, `CLOAK`, `STOCKPILE`, `RESTORE_AREA`, `RESURRECT`, `CAPTURE`, `CAPTURE_AREA`, `LOAD_UNITS`, `LOAD_UNITS_AREA`, `LOAD_ONTO`, `UNLOAD_UNIT`, `UNLOAD_UNITS_AREA`, `SET_FIRE_STATE`, `SET_MOVE_STATE`, `SET_ON_OFF`, `SET_REPEAT`, `SET_TRAJECTORY`, `SET_AUTO_REPAIR_LEVEL`, `SET_IDLE_MODE`, `SELF_DESTROY`, `CUSTOM` |
| Экономика/дипломатия | `COMMAND_SEND_RESOURCES`, `COMMAND_SEND_UNITS`, `COMMAND_SEND_START_POS` |
| Сообщения | `COMMAND_SEND_TEXT_MESSAGE`, `COMMAND_SET_LAST_POS_MESSAGE`, `COMMAND_CALL_LUA_RULES`, `COMMAND_CALL_LUA_UI` |
| Пути | `COMMAND_PATH_INIT`, `GET_APPROXIMATE_LENGTH`, `GET_NEXT_WAYPOINT`, `FREE` |
| Читы | `COMMAND_CHEATS_SET_MY_INCOME_MULTIPLIER`, `GIVE_ME_RESOURCE`, `GIVE_ME_NEW_UNIT` (только при `Cheats_isEnabled`) |
| Отрисовка | `COMMAND_DRAWER_*`, `COMMAND_DEBUG_DRAWER_*` |
| Прочее | `COMMAND_TRACE_RAY`, `COMMAND_TRACE_RAY_FEATURE`, `COMMAND_PAUSE` |

Структура команд содержит `unitId`, `groupId`, `options` (`UNIT_COMMAND_OPTION_*`: `INTERNAL_ORDER=8`, `RIGHT_MOUSE_KEY=16`, `SHIFT=32`, `CONTROL=64`, `ALT=128`), `timeOut` и параметры. Пример `SBuildUnitCommand` ([`AISCommands.h#L590-L609`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISCommands.h#L590-L609), `VERIFIED_SOURCE`):

```c
struct SBuildUnitCommand {
    int unitId;
    int groupId;
    short options;             // см. UnitCommandOptions
    int timeOut;               // кадр отмены; MAX_INT = не отменять
    int toBuildUnitDefId;
    float* buildPos_posF3;     // [x, y, z]
    int facing;                // UNIT_COMMAND_BUILD_NO_FACING (-1) или 0..3
};
```

Отправка:

```c
int ret = callback->Engine_handleCommand(
    skirmishAIId, COMMAND_TO_ID_ENGINE, -1, COMMAND_UNIT_BUILD, &cmd);
// ret == 0 — команда принята; != 0 — ошибка/отказ
```

`COMMAND_TO_ID_ENGINE = -1` ([`AISCommands.h#L18`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISCommands.h#L18), `VERIFIED_SOURCE`). Команды `COMMAND_SEND_RESOURCES`/`SEND_UNITS` не проверяют союз, но LuaRules может запретить перевод; AI должен проверять фактические результаты (поля `ret_isExecuted`/`ret_sentUnits`, а также события `UNIT_GIVEN`/`UNIT_CAPTURED`) ([`AISCommands.h#L312-L340`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISCommands.h#L312-L340), `VERIFIED_SOURCE`).

`Engine_executeCommand` — вспомогательная функция, превращающая C++-подобные команды (получаемые из Lua/движка) в `Engine_handleCommand` с соответствующим топиком; внешним AI обычно не нужна, используется для передачи команд игрока/Lua ([`SSkirmishAICallbackImpl.cpp#L291-L639`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L291-L639), `VERIFIED_SOURCE`).

## Callback `SSkirmishAICallback` (AI → движок)

`SSkirmishAICallback` — большая структура указателей на функции; все функции принимают `skirmishAIId` первым параметром ([`SSkirmishAICallback.h#L13-L52`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAICallback.h#L13-L52), `VERIFIED_SOURCE`). Основные разделы:

| Раздел | Примеры функций | Примечания |
|---|---|---|
| Версия/команды | `Engine_handleCommand`, `Engine_executeCommand`, `Engine_Version_getSync`, `getNumTeams`, `getNumSkirmishAIs`, `SkirmishAI_getTeamId` | `Engine_handleCommand` — единственный путь менять состояние |
| Данные AI | `SkirmishAI_Info_getValueByKey`, `SkirmishAI_OptionValues_getValueByKey`, `Log_log`, `Log_exception`, `DataDirs_*` | Опции из `AIOptions.lua` и стартового скрипта; логи идут в `infolog.txt` |
| Игра | `Game_getMyTeam`, `Game_getMyAllyTeam`, `Game_getTeams`, `Game_getRulesParamFloat/String`, `Game_getSetupScript`, `Game_isAllied`, `Game_getTeamResourceCurrent/Income/Usage/Storage/Pull/Share/Sent/Received/Excess` | Данные чужой команды — только союзникам или при читах (`#L329-L372`) |
| Экономика | `getResources`, `Resource_getName`, `Economy_getCurrent`, `Economy_getIncome`, `Economy_getUsage`, `Economy_getStorage` | Ресурсы по `resourceId` |
| Карта/пути/файлы | `getMapWidth/Height`, `Map_getHeight`, `Pathing_*` через команды, `File_getContent`, `DataDirs_Roots_locatePath` | Чтение файлов и путей |
| `UnitDef` | `getUnitDefs`, `getUnitDefByName`, `UnitDef_getName/HumanName`, `getBuildTime`, `getCost`, `getHealth`, `getSpeed`, `isBuilder`, `getBuildDistance`, `Weapon*`, сенсоры/категории и т. д. | Только чтение; ~сотни функций (`#L489-L1027`) |
| `Unit` | `getEnemyUnits` (враги в LOS), `getEnemyUnitsIn` (враги в LOS в области), `getEnemyUnitsInRadarAndLos` (враги в LOS или радаре), `getFriendlyUnits`, `getNeutralUnits` (нейтралы в LOS/радаре), `getTeamUnits`, `getSelectedUnits`, `Unit_getDef`, `Unit_getTeam/AllyTeam`, `Unit_getHealth`, `getParalyzeDamage`, `getCaptureProgress`, `getBuildProgress`, `getPower`, `getResourceUse/Make`, `getPos`, `getVel`, `isActivated`, `isBeingBuilt`, `isCloaked`, `isParalyzed`, `isNeutral`, `getBuildingFacing`, `getCurrentCommands`, `getSupportedCommands`, `getWeapons` | Без читов враги/нейтралы фильтруются по LOS (или LOS/радару для `getEnemyUnitsInRadarAndLos`) (`#L1031-L1238`, [`AICallback.cpp#L862-L910`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AICallback.cpp#L862-L910); примеры `#L1054-L1070`) |
| `Team` | `Team_hasAIController`, `getEnemyTeams`, `getAlliedTeams`, `Team_getRulesParam*` | Команды/альянсы |
| Читы | `Cheats_isEnabled`, `Cheats_setEnabled`, `Cheats_setEventsEnabled`, `Cheats_isOnlyPassive` | Включают активные читы/cheat-events; требуют осторожности (`#L418-L442`) |

Полная структура и сигнатуры — в [`SSkirmishAICallback.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAICallback.h) (`VERIFIED_SOURCE`).

### Видимость и фильтрация событий

`CEngineOutHandler` фильтрует события по командам/альянсам (см. [`EngineOutHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp), `VERIFIED_SOURCE`):

- **Свои события** (`UnitCreated/Finished/Destroyed/Damaged/Idle/MoveFailed/Given/Captured`, `WeaponFired`, `PlayerCommandGiven`, `CommandFinished`, `SeismicPing`) идут AI, чья команда владеет юнитом/является его альянсом (`DO_FOR_TEAM_SKIRMISH_AIS`/`DO_FOR_ALLIED_SKIRMISH_AIS`).
- **События врагов** (`EnemyCreated`, `EnemyFinished`, `EnemyEnter/LeaveLOS`, `EnemyEnter/LeaveRadar`, `EnemyDamaged`, `EnemyDestroyed`) отправляются только если `CheatEventsEnabled()` **или** юнит находится в LOS/радаре альянса AI (`DO_FOR_ENEMY_SKIRMISH_AIS`, [`#L199-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L199-L216)); `UnitEnteredLos/Radar` вызывают `EnemyEnterLOS/Radar` для не-союзных AI, у которых юнит не свой (`#L135-L185`).
- **`UnitDamaged`/`UnitDestroyed`:** `attacker` передаётся как `-1`, если атакующий не в LOS/радаре (и cheat-events выключены) ([`#L334-L431`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L334-L431), `VERIFIED_SOURCE`).
- **`getEnemyUnits`/`getEnemyUnitsIn`** при `Cheats_isEnabled` возвращают всех врагов; иначе — только врагов в LOS (`unit_IsEnemyAndInLos`, [`AICallback.cpp#L862-L884`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AICallback.cpp#L862-L884)); `getEnemyUnitsInRadarAndLos` — врагов в LOS или радаре ([`AICallback.cpp#L869-L874`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AICallback.cpp#L869-L874)); `getNeutralUnits` — нейтралов в LOS или радаре (`unit_IsNeutralAndInLosOrRadar`, [`AICallback.cpp#L905-L910`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AICallback.cpp#L905-L910)). Диспетчеризация в `skirmishAiCallback_getEnemyUnits` — [`SSkirmishAICallbackImpl.cpp#L3797-L3817`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L3797-L3817).
- **`Unit_getRulesParam*` / `Game_getRulesParam*` / `Team_getRulesParam*`** применяют LOS-маску к `RulesParams` (`public/private/allied/inlos/typed/inradar`): AI видит приватные параметры своей команды и (при читах) чужих, а для врагов — только разрешённые маской уровни ([`SSkirmishAICallbackImpl.cpp#L116-L200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L116-L200), `VERIFIED_SOURCE`).

### Читы и безопасность

- `Cheats_isEnabled` читает флаг `AI_CHEAT_FLAGS[id].first`; `Cheats_setEnabled(id, enable)` включает/выключает его и **логирует первое использование читов**; `Cheats_setEventsEnabled` работает только если читы уже включены ([`SSkirmishAICallbackImpl.cpp#L1425-L1451`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L1425-L1451), `VERIFIED_SOURCE`).
- `Cheats_isOnlyPassive` возвращает `CAICheats::OnlyPassiveCheats()` — `true`, если AI не является одновременно хостом и единственным клиентом: использование активных читов в мультиплеере вызывает desync; предупреждайте игрока/не используйте их ([`SSkirmishAICallback.h#L436-L440`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAICallback.h#L436-L440), `VERIFIED_SOURCE`).
- Внешний AI — разделяемая библиотека, исполняемая в процессе хоста; она имеет доступ к файловой системе через `DataDirs_*`/`File_getContent` и к callback-данным. Не запускайте непроверенные AI-библиотеки в недоверенной среде.
- Callback даёт **read-only** снимок состояния (в основном unsynced-данные); менять игру можно только через `Engine_handleCommand`/`Engine_executeCommand` (`SSkirmishAICallback.h#L18-L22`). Это не гарантирует синхронизацию Lua-правил: `AllowCommand`/`AllowUnitCreation`/`AllowUnitBuildStep` всё ещё могут отклонить команду AI.

## Обнаружение, метаданные и установка

### Поиск AI и проверка интерфейса

- `AILibraryManager::GatherInterfaceLibInfo` ищет `InterfaceInfo.lua` в `{AI_INTERFACES_DATA_DIR}/{*}/{*}/` (обычно `AI/Interfaces/C/0.1/InterfaceInfo.lua`); при дубликатах пишет ошибки и выбирает последний каталог ([`AILibraryManager.cpp#L74-L135`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AILibraryManager.cpp#L74-L135), `VERIFIED_SOURCE`).
- `GatherSkirmishAILibInfoFromLuaFiles` ищет `{SKIRMISH_AI_DATA_DIR}/{*}/{*}/AIInfo.lua` и опциональный `AIOptions.lua`; строит `SkirmishAIKey`; проверяет совместимость с интерфейсом по `interfaceShortName`/`interfaceVersion` (версия интерфейса — минимальное требование) ([`AILibraryManager.cpp#L137-L208`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AILibraryManager.cpp#L137-L208), [`SSkirmishAILibrary.h#L56-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAILibrary.h#L56-L82), `VERIFIED_SOURCE`).
- `supportsLookup=false` у интерфейса `C 0.1` означает, что интерфейс не предоставляет поиск AI через свою библиотеку (`GatherSkirmishAILibInfoFromInterfaceLib` пропускает такие интерфейсы) ([`AILibraryManager.cpp#L210-L220`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AILibraryManager.cpp#L210-L220), [`InterfaceInfo.lua#L45-L48`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/data/InterfaceInfo.lua#L45-L48), `VERIFIED_SOURCE`).

### `AIInfo.lua` и `AIOptions.lua`

`AIInfo.lua` — обязательные метаданные (ключи `SKIRMISH_AI_PROPERTY_*` из [`SSkirmishAILibrary.h#L16-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAILibrary.h#L16-L82), `VERIFIED_SOURCE`):

```lua
-- AI/Skirmish/MyAI/1.0/data/AIInfo.lua (иллюстративно; ключи должны быть в нижнем регистре)
return {
    { key = 'shortName',         value = 'MyAI' },
    { key = 'version',           value = '1.0' },
    { key = 'name',              value = 'My Example AI' },
    { key = 'description',       value = 'Example Skirmish AI' },
    { key = 'url',               value = 'https://example.invalid/myai' },
    { key = 'loadSupported',     value = 'no' },   -- 'yes' только если реализованы EVENT_SAVE/EVENT_LOAD
    { key = 'interfaceShortName', value = 'C' },    -- обязателен интерфейс C
    { key = 'interfaceVersion',   value = '0.1' },  -- минимальная версия интерфейса
}
```

`AIOptions.lua` описывает пользовательские опции (типы `bool`, `number`, `string`, `list`, `section`; `scope` пока не поддерживается — см. комментарий в [`NullAI/data/AIOptions.lua#L1-L32`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/NullAI/data/AIOptions.lua#L1-L32), `VERIFIED_SOURCE`). Значения опций доступны AI через `SkirmishAI_OptionValues_*`; список/значения приходят из стартового скрипта `[AI]` и лобби.

### CMake и установка

- В корневом [`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt) задаются `AI_LIBS_DIR` (по умолчанию `${DATADIR}`), `AI_DATA_DIR` и `AI_TYPES` (`ALL|NATIVE|NONE`, default `NATIVE`); при `AI_TYPES == NONE` каталог `AI` не добавляется ([`CMakeLists.txt#L202-L207`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L202-L207), [`CMakeLists.txt#L680-L682`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L680-L682), `VERIFIED_SOURCE`).
- Макрос `configure_native_skirmish_ai(...)` в [`AI/Interfaces/C/CMakeLists.txt#L16-L63`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/CMakeLists.txt#L16-L63) (`VERIFIED_SOURCE`):
  - проверяет `BUILD_C_AIINTERFACE` и `AI_EXCLUDE_REGEX`;
  - собирает `MODULE`-библиотеку, `OUTPUT_NAME "SkirmishAI"` (итог `libSkirmishAI.so`/`SkirmishAI.dll`);
  - устанавливает `AIInfo.lua`/`AIOptions.lua` в `${SKIRMISH_AI_LIBS}/${myName}/${myVersion}` и `${SKIRMISH_AI_DATA}/${myName}/${myVersion}` (data-файлы без копирования в data-dir), а библиотеку — в `${SKIRMISH_AI_LIBS}/${myName}/${myVersion}`.
- В исходниках движка есть:
  - `NullAI` (`AI/Skirmish/NullAI`, `AIInfo.lua` `loadSupported=no`, минимальный `handleEvent` возвращает 0) ([`NullAI/src/AIExport.c#L91-L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/NullAI/src/AIExport.c#L91-L97), `VERIFIED_SOURCE`);
  - `CppTestAI` — пример с C++ wrapper (`springai::OOAICallback`, `Unit`, `UnitDef`, `Game`), собирается только при `BUILD_Cpp_AIWRAPPER` (иначе предупреждение) ([`CppTestAI/CMakeLists.txt#L1-L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/CppTestAI/CMakeLists.txt#L1-L15), [`CppTestAI/src/CppTestAI.cpp#L18-L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/CppTestAI/src/CppTestAI.cpp#L18-L62), `VERIFIED_SOURCE`).

Типичная установка (в проверенном рантайме `/tmp/opencode/engine-bin`):

```text
engine-bin/
  AI/Interfaces/C/0.1/
    libAIInterface.so
    InterfaceInfo.lua
  AI/Skirmish/<Name>/<Version>/
    libSkirmishAI.so
    AIInfo.lua
    AIOptions.lua
```

Это соответствует `VERIFIED_RUNTIME` (`inventory/runtime/ai-interfaces.txt`: `C 0.1`; `skirmish-ais.txt`: `BARb stable`, `CampaignAI stable`, `CircuitAI stable`, `NullAI 0.1`).

## Ограничения

| Ограничение | Детали | Статус |
|---|---|---|
| Только интерфейс `C 0.1` | Нет встроенных Java/Python/JS интерфейсов; `supportedLanguages = "C, C++"` | `VERIFIED_SOURCE` |
| AI-библиотека выполняется в процессе хоста | Ошибка/падение в AI может уронить клиент; тяжёлый код тормозит симуляцию | `VERIFIED_SOURCE` |
| `handleEvent` обязателен | Без экспорта `handleEvent` интерфейс не сможет загрузить AI | `VERIFIED_SOURCE` [`Interface.cpp#L163-L174`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/Interface.cpp#L163-L174) |
| События врагов скрыты без LOS/радара | Включение cheat-events даёт полную картину, но может desync'ить | `VERIFIED_SOURCE` [`EngineOutHandler.cpp#L199-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L199-L216) |
| `loadSupported` должен быть `"yes"` для точного сохранения | Иначе AI теряет внутреннее состояние при `.ssf` загрузке; движок может только повторить события юнитов | `VERIFIED_SOURCE` [`SkirmishAIWrapper.cpp#L108-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L108-L118) |
| Команды AI могут быть отклонены Lua | `AllowCommand`, `AllowUnitCreation`, `AllowUnitBuildStep` работают и для AI-команд | `VERIFIED_SOURCE` |
| Никаких «магических» знаний о карте | `Unit_getPos` для врагов вне LOS/радара/читы недоступны/искажены; используйте `getEnemyUnitsInRadarAndLos`, `Map_getHeight`, `Pathing_*` | `VERIFIED_SOURCE` |

## Связанные разделы

- [index.md](index.md), [unit-ai.md](unit-ai.md), [lua-ai.md](lua-ai.md), [cpp-ai.md](cpp-ai.md), [bot-examples.md](bot-examples.md), [performance.md](performance.md).
- [../game-mechanics/visibility-fog-of-war-los-radar-sonar.md](../game-mechanics/visibility-fog-of-war-los-radar-sonar.md) — LOS/радар, на которых основана фильтрация событий.
- [../game-mechanics/missions-campaigns-save.md](../game-mechanics/missions-campaigns-save.md) — `.ssf`/`.slsf`, `EVENT_SAVE`/`EVENT_LOAD`.
- [../configuration/start-scripts.md](../configuration/start-scripts.md) — секции `[AI]` и `AIOptions`.
