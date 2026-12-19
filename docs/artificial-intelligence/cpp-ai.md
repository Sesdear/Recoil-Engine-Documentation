# Разработка внешнего AI на C/C++

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) для ABI/интерфейса, метаданных, CMake-макроса и примеров `NullAI`/`CppTestAI`. Примеры кода ниже **не компилировались и не запускались в движке** (`PARTIAL`); перед использованием сверяйте заголовки из pinned-версии.

## Что нужно для внешнего AI

1. **Библиотека AI** `libSkirmishAI.so` (Linux) / `SkirmishAI.dll` (Windows), экспортирующая функции `SSkirmishAILibrary` (обязателен `handleEvent`; `init`/`release`/`getLevelOfSupportFor` опциональны) ([`SSkirmishAILibrary.h#L108-L217`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAILibrary.h#L108-L217), `VERIFIED_SOURCE`).
2. **Метаданные** `AIInfo.lua` (обязательно) и `AIOptions.lua` (опционально) в каталоге AI ([`AI/Skirmish/NullAI/data/AIInfo.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/NullAI/data/AIInfo.lua), [`AILibraryManager.cpp#L179-L208`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AILibraryManager.cpp#L179-L208), `VERIFIED_SOURCE`).
3. **Интерфейс `C 0.1`** (`AI/Interfaces/C/0.1/libAIInterface.so` + `InterfaceInfo.lua`) — он загружает `libSkirmishAI.so` и связывает символы ([`Interface.cpp#L31-L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/Interface.cpp#L31-L177), `VERIFIED_SOURCE`).
4. **Установка** в `AI/Skirmish/<Name>/<Version>/` (или data-dir, который сканирует `AILibraryManager`).

```mermaid
flowchart TD
    A["Исходники AI (C/C++)"] --> B["CMake: configure_native_skirmish_ai"]
    B --> C["libSkirmishAI.so / SkirmishAI.dll"]
    D["AIInfo.lua (+ AIOptions.lua)"] --> E["AI/Skirmish/Name/Version/"]
    C --> E
    E --> F["AILibraryManager: GatherSkirmishAILibInfoFromLuaFiles"]
    F --> G["SkirmishAIKey (shortName, version) + interface C 0.1"]
    G --> H["Загрузка в игре: CInterface::LoadSkirmishAILibrary"]
```

## Минимальный `AIInfo.lua`

Ключи должны быть в нижнем регистре; значения — строки (`loadSupported`: `"yes"`/`"no"`) ([`SSkirmishAILibrary.h#L16-L82`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/SSkirmishAILibrary.h#L16-L82), `VERIFIED_SOURCE`):

```lua
-- AI/Skirmish/MyAI/1.0/data/AIInfo.lua (иллюстративно)
local infos = {
    { key = 'shortName',          value = 'MyAI' },
    { key = 'version',            value = '1.0' },
    { key = 'name',               value = 'My C AI' },
    { key = 'description',        value = 'Minimal example' },
    { key = 'url',                value = 'https://example.invalid/myai' },
    { key = 'loadSupported',      value = 'no' },   -- или 'yes' при реализации EVENT_SAVE/EVENT_LOAD
    { key = 'interfaceShortName', value = 'C' },
    { key = 'interfaceVersion',   value = '0.1' },
}
return infos
```

`AIOptions.lua` (если нужны опции) — массив таблиц с `key`, `name`, `desc`, `type` (`bool|number|string|list|section`), `def`, `min`, `max`, `step`, `maxlen`, `items`; поле `scope` пока не поддерживается ([`NullAI/data/AIOptions.lua#L1-L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/NullAI/data/AIOptions.lua#L1-L110), `VERIFIED_SOURCE`). Значения опций AI читает через `callback->SkirmishAI_OptionValues_getValueByKey(skirmishAIId, "key")`.

## Минимальный C-скелет

Файл `AI/Skirmish/MyAI/src/AIExport.c` (упрощённый; для нескольких экземпляров AI нужна таблица по `skirmishAIId`, а не один статический указатель — см. комментарии в [`NullAI/src/AIExport.c#L1-L96`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/NullAI/src/AIExport.c#L1-L96)):

```c
/* Иллюстративно; не компилировалось и не запускалось в движке. */
#include "ExternalAI/Interface/AISEvents.h"
#include "ExternalAI/Interface/AISCommands.h"
#include "System/ExportDefines.h"   /* EXPORT(type), CALLING_CONV */

#include <string.h>

/* Упрощение: один AI-экземпляр. В реальном AI — массив/таблица по skirmishAIId. */
static const struct SSkirmishAICallback* g_callback = NULL;
static int g_aiId = -1;
static int g_engineTeamId = -1;

EXPORT(int) init(int skirmishAIId, const struct SSkirmishAICallback* callback) {
    g_aiId = skirmishAIId;
    g_callback = callback;
    return 0; /* 0 = успех */
}

static void issueBuild(int builderUnitId, int unitDefId, float x, float y, float z) {
    if (!g_callback) return;

    float pos[3] = { x, y, z };
    struct SBuildUnitCommand cmd;
    memset(&cmd, 0, sizeof(cmd));
    cmd.unitId = builderUnitId;
    cmd.groupId = -1;
    cmd.options = 0;
    cmd.timeOut = 0x7fffffff; /* MAX_INT: не отменять по таймауту */
    cmd.toBuildUnitDefId = unitDefId;
    cmd.buildPos_posF3 = pos;
    cmd.facing = UNIT_COMMAND_BUILD_NO_FACING;

    g_callback->Engine_handleCommand(
        g_aiId, COMMAND_TO_ID_ENGINE, -1, COMMAND_UNIT_BUILD, &cmd);
}

EXPORT(int) handleEvent(int skirmishAIId, int topic, const void* data) {
    switch (topic) {
        case EVENT_INIT: {
            const struct SInitEvent* evt = (const struct SInitEvent*)data;
            g_aiId = evt->skirmishAIId;
            g_callback = evt->callback;
            if (g_callback) {
                g_engineTeamId = g_callback->Game_getMyTeam(g_aiId);
                g_callback->Log_log(g_aiId, "MyAI initialized");
            }
            return 0;
        }

        case EVENT_UNIT_CREATED: {
            const struct SUnitCreatedEvent* evt = (const struct SUnitCreatedEvent*)data;
            /* Запомнить юнит; не отдавать приказы нанофрейму — он ещё не готов. */
            (void)evt;
            return 0;
        }

        case EVENT_UNIT_FINISHED: {
            const struct SUnitFinishedEvent* evt = (const struct SUnitFinishedEvent*)data;
            if (!g_callback) return 0;

            const int defId = g_callback->Unit_getDef(g_aiId, evt->unit);
            if (g_callback->UnitDef_isBuilder(g_aiId, defId)) {
                /* Пример: построить здание с именем "solar" в точке (x, y, z).
                 * Координаты и валидность площадки должен выбрать сам AI. */
                const int solarDef = g_callback->getUnitDefByName(g_aiId, "solar");
                float pos[3] = { 0.0f, 0.0f, 0.0f };
                g_callback->Unit_getPos(g_aiId, evt->unit, pos);
                if (solarDef > 0) {
                    issueBuild(evt->unit, solarDef, pos[0] + 128.0f, pos[1], pos[2] + 128.0f);
                }
            }
            return 0;
        }

        case EVENT_UPDATE: {
            /* const struct SUpdateEvent* evt = (const struct SUpdateEvent*)data;
             * evt->frame — номер кадра; вызывается ~30 раз в секунду. */
            return 0;
        }

        case EVENT_RELEASE: {
            g_callback = NULL;
            g_aiId = -1;
            return 0;
        }

        default:
            return 0;
    }
}

/* Опционально:
EXPORT(int) release(int skirmishAIId) { return 0; }
EXPORT(enum LevelOfSupport) getLevelOfSupportFor(
    const char* aiShortName, const char* aiVersion,
    const char* engineVersionString, int engineVersionNumber,
    const char* aiInterfaceShortName, const char* aiInterfaceVersion) {
    return LOS_Working; // см. ELevelOfSupport.h
}
*/
```

Важные моменты:

- **Сигнатуры и типы:** `SInitEvent{skirmishAIId, callback, savedGame}`, `SUnitCreatedEvent{unit, builder}`, `SUnitFinishedEvent{unit}`, `SUpdateEvent{frame}` ([`AISEvents.h#L98-L208`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISEvents.h#L98-L208), `VERIFIED_SOURCE`).
- **`init` и `EVENT_INIT`:** движок вызывает `init(id, callback)` (если экспортирована), затем `EVENT_INIT`; `callback` передаётся в обоих местах ([`SkirmishAIWrapper.cpp#L120-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L120-L145), `VERIFIED_SOURCE`).
- **`SUnitCreatedEvent`** приходит, когда юнит — обычно нанофрейм с 1 HP; приказы стоит отдавать после `EVENT_UNIT_FINISHED` (или проверять `Unit_isBeingBuilt`) ([`AISEvents.h#L148-L166`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISEvents.h#L148-L166), `VERIFIED_SOURCE`).
- **`EVENT_UPDATE`** приходит каждый кадр (≈30 Гц); тяжёлые вычисления делайте раз в N кадров ([performance.md](performance.md)).
- **Несколько AI в одном процессе:** каждая библиотека может обслуживать несколько `skirmishAIId`; храните состояние per-ID (в `NullAI` комментарий прямо показывает такую структуру — `myAIs[skirmishAIId]`) ([`NullAI/src/AIExport.c#L11-L30`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/NullAI/src/AIExport.c#L11-L30), `VERIFIED_SOURCE`).
- **Типы команд:** полный список `CommandTopic` и структур — в [`AISCommands.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISCommands.h); для юнит-команд общий префикс полей `unitId, groupId, options, timeOut`, а `groupId` можно ставить `-1` для одиночного юнита (проверяйте реализацию в `AISCommands.cpp`/`CAICallback`).

## C++ wrapper

В исходниках есть обёртка `AI/Wrappers/Cpp` (namespace `springai`, классы `OOAICallback`, `Unit`, `UnitDef`, `Game` и др.). Пример использования — `CppTestAI` ([`AI/Skirmish/CppTestAI/src/CppTestAI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/CppTestAI/src/CppTestAI.cpp), [`AI/Skirmish/CppTestAI/src/AIExport.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/CppTestAI/src/AIExport.cpp), `VERIFIED_SOURCE`):

```cpp
// Фрагмент CppTestAI (иллюстрация подхода; не компилировался отдельно)
#include "OOAICallback.h"
#include "Unit.h"
#include "UnitDef.h"
#include "Game.h"

int CCppTestAI::HandleEvent(int topic, const void* data) {
    if (topic == EVENT_UNIT_CREATED) {
        const std::vector<springai::Unit*> units = callback->GetFriendlyUnits();
        if (!units.empty()) {
            const std::unique_ptr<springai::UnitDef> def(units[0]->GetDef());
            // ... использовать def->GetName(), callback->GetGame()->SendTextMessage(...)
        }
        for (springai::Unit* u : units) delete u; // см. фактический пример
    }
    return 0;
}
```

- C++ wrapper собирается как отдельная цель (`Cpp_AIWRAPPER_TARGET`); `CppTestAI` линкуется с ней и включается только при `BUILD_Cpp_AIWRAPPER` ([`CppTestAI/CMakeLists.txt#L1-L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/CppTestAI/CMakeLists.txt#L1-L15), `VERIFIED_SOURCE`).
- API wrapper'а (`springai::OOAICallback` и т. д.) генерируется/лежит в `AI/Wrappers/Cpp`; это удобнее C-скелета, но привязывает сборку к C++ ABI и исходникам движка.

## CMake: сборка и установка

Для нативного AI используется макрос `configure_native_skirmish_ai(mySourceDirRel_var additionalSources_var additionalCompileFlags_var additionalLibraries_var)` ([`AI/Interfaces/C/CMakeLists.txt#L14-L63`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/CMakeLists.txt#L14-L63), `VERIFIED_SOURCE`):

```cmake
# AI/Skirmish/MyAI/CMakeLists.txt (иллюстративно)
set(mySourceDirRel         "src")
set(additionalSources      "")
set(additionalCompileFlags "")
set(additionalLibraries    "")

configure_native_skirmish_ai(mySourceDirRel additionalSources additionalCompileFlags additionalLibraries)
```

Макрос:

- определяет имя AI по имени каталога (`get_last_path_part`) и версию (`get_version_plus_dep_file`, из файла `VERSION` рядом с `CMakeLists.txt` — см. `AI/Skirmish/NullAI/VERSION`);
- проверяет `BUILD_C_AIINTERFACE` и `AI_EXCLUDE_REGEX`;
- собирает `MODULE`-библиотеку с `OUTPUT_NAME "SkirmishAI"`;
- устанавливает `AIInfo.lua`/`AIOptions.lua` в `${SKIRMISH_AI_LIBS}/${myName}/${myVersion}` и data-файлы в `${SKIRMISH_AI_DATA}/${myName}/${myVersion}`, библиотеку — в `${SKIRMISH_AI_LIBS}/${myName}/${myVersion}` ([`#L33-L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/CMakeLists.txt#L33-L62), `VERIFIED_SOURCE`).

Корневые опции сборки ([`CMakeLists.txt#L202-L207`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L202-L207), [`CMakeLists.txt#L680-L682`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L680-L682), `VERIFIED_SOURCE`):

| Переменная CMake | Default | Смысл |
|---|---|---|
| `AI_TYPES` | `NATIVE` | `ALL` — собирать интерфейсы и AI; `NATIVE` — нативные; `NONE` — не добавлять каталог `AI` |
| `AI_LIBS_DIR` | `${DATADIR}` | Куда устанавливать библиотеки Skirmish AI |
| `AI_DATA_DIR` | `${AI_LIBS_DIR}` | Куда устанавливать data-файлы AI |

Полная последовательность сборки движка с AI — в [../installation/build-from-source.md](../installation/build-from-source.md); для собственного AI вне дерева движка придётся повторить те же шаги вручную: скомпилировать `libSkirmishAI.so` с `EXPORT`-функциями, положить `AIInfo.lua`/`AIOptions.lua` в `AI/Skirmish/<Name>/<Version>/` и убедиться, что интерфейс `C 0.1` установлен.

## Проверка загрузки и отладка

- Запустите игру/headless с AI в стартовом скрипте; проверьте `infolog.txt`: `AILibraryManager` пишет ошибки при отсутствии интерфейса/дубликатах, `CSkirmishAIWrapper` — ошибки `EVENT_INIT`/`init` (код 5 = failed init) ([`SkirmishAIWrapper.cpp#L190-L203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L190-L203), `VERIFIED_SOURCE`).
- В `Log_log` пишите короткие сообщения (идут в `infolog.txt`); не спамьте каждый кадр.
- Проверяйте, что имя/версия в `AIInfo.lua` совпадают с `[AI]` стартового скрипта и что `interfaceShortName`/`interfaceVersion` совместимы с `C 0.1`.
- Если AI не получает врагов — проверьте LOS/радар (события фильтруются) и не включайте читы без необходимости ([skirmish-ai.md](skirmish-ai.md)).
- Для отладки проще начать с Lua AI ([lua-ai.md](lua-ai.md)): у него нет ABI/сборки, а логика проверяется в `LuaRules`.

## Ограничения

| Ограничение | Детали | Статус |
|---|---|---|
| Один ABI `C 0.1` | Изменения структур ломают совместимость; не меняйте `AISCommands.h`/`AISEvents.h` значения | `VERIFIED_SOURCE` [`AISCommands.h#L31-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/Interface/AISCommands.h#L31-L35) |
| `loadSupported=no` | После загрузки сохранения AI получит только «досланные» события юнитов, а не своё внутреннее состояние | `VERIFIED_SOURCE` [`SkirmishAIWrapper.cpp#L108-L118`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L108-L118) |
| Вызовы callback синхронны | Не блокируйте поток и не делайте долгих операций в `handleEvent` | `VERIFIED_SOURCE` (см. [performance.md](performance.md)) |
| Нет готового примера сборки вне дерева | CMake-макрос живёт в `AI/Interfaces/C/CMakeLists.txt`; для внешнего проекта нужно повторить флаги/имя библиотеки вручную | `PARTIAL` (инструкция не проверялась) |
| C++ wrapper требует сборки движка | `BUILD_Cpp_AIWRAPPER`/`Cpp_AIWRAPPER_TARGET`; без него `CppTestAI` не собирается | `VERIFIED_SOURCE` [`CppTestAI/CMakeLists.txt#L10-L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Skirmish/CppTestAI/CMakeLists.txt#L10-L15) |

## Связанные разделы

- [index.md](index.md), [skirmish-ai.md](skirmish-ai.md), [bot-examples.md](bot-examples.md), [performance.md](performance.md).
- [../installation/build-from-source.md](../installation/build-from-source.md) — сборка движка/опции CMake.
- [../game-mechanics/missions-campaigns-save.md](../game-mechanics/missions-campaigns-save.md) — сохранения и `EVENT_SAVE`/`EVENT_LOAD`.
