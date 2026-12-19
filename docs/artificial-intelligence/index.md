# Искусственный интеллект

**Статус:** `VERIFIED_SOURCE` для архитектуры движка (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), `VERIFIED_RUNTIME` для состава установленных AI-интерфейсов/библиотек (инвентаризация `inventory/runtime/skirmish-ais.txt`, `ai-interfaces.txt`). Примеры кода — иллюстративные (в движке не запускались).

В Recoil Engine под «AI» понимаются два разных уровня:

1. **Unit AI (`CCommandAI` и наследники)** — встроенное поведение каждого юнита: очередь команд, автонаведение, движение, стройка, ремонт, захват, очередь фабрики. Это не «бот» и не настраивается внешним AI напрямую: внешний AI и Lua лишь выдают юнитам команды и могут влиять на них через `Allow*` call-in'ы/`UnitRulesParam`.
2. **Skirmish AI (AI команды/игрока)** — контроллер, который принимает решения за команду. В `2026.11.11` есть два вида:
   - **внешний (native) Skirmish AI** — разделяемая библиотека (`libSkirmishAI.so`/`SkirmishAI.dll`), загружаемая через интерфейс `C 0.1`; получает события и вызывает callback-функции движка;
   - **Lua AI** — имя, объявленное в `LuaAI.lua` мода; отдельного процесса/потока/библиотеки нет — логика пишется в `LuaRules` (synced), а движок лишь помечает команду как управляемую Lua AI.

## Архитектура

```mermaid
flowchart TD
    subgraph Engine["Recoil Engine (симуляция)"]
        CMD["CCommandAI / CMobileCAI / CAirCAI /<br/>CBuilderCAI / CFactoryCAI"]
        EOH["CEngineOutHandler"]
        W["CSkirmishAIWrapper<br/>+ SSkirmishAICallback"]
        LH["SkirmishAIHandler<br/>LuaAIImplHandler / AILibraryManager"]
        RULES["LuaRules (synced)<br/>гаджеты, Lua AI, экономика"]
    end
    subgraph Ext["Внешние библиотеки"]
        IF["AI Interface: C 0.1<br/>libAIInterface.so"]
        AI["Skirmish AI: libSkirmishAI.so<br/>+ AIInfo.lua / AIOptions.lua"]
    end
    subgraph Lua["Lua-скрипты"]
        LAI["LuaAI.lua<br/>(список имён Lua AI)"]
    end

    RULES -->|"GiveOrderToUnit / Allow*"| CMD
    EOH -->|"EVENT_* (30 Гц + события)"| W
    W --> AI
    AI -->|"Engine_handleCommand"| W
    W -->|"AISCommands"| EOH
    EOH -->|"Unit/Move/Build/..."| CMD
    LH -->|"AIInfo.lua / InterfaceInfo.lua"| IF
    IF -->|"loadSkirmishAILibrary"| AI
    LAI --> LH
    LH -->|"isLuaAI"| EOH
    EOH -.->|"Lua AI: wrapper не создаётся"| RULES
    CMD -->|"UnitRulesParam / события"| RULES
```

Источники: [`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), [`EngineOutHandler.cpp#L79-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L79-L131), [`EngineOutHandler.cpp#L523-L545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L545), [`SkirmishAIWrapper.cpp#L102-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SkirmishAIWrapper.cpp#L102-L145), [`Interface.cpp#L31-L177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/src/Interface.cpp#L31-L177), [`LuaAIImplHandler.cpp#L25-L91`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/LuaAIImplHandler.cpp#L25-L91) (`VERIFIED_SOURCE`).

## Карта раздела

| Страница | Содержание | Статус |
|---|---|---|
| [unit-ai.md](unit-ai.md) | Встроенный Unit AI: классы `CCommandAI`, `CMobileCAI`, `CAirCAI`, `CBuilderCAI`, `CFactoryCAI`, выбор класса, fire/move state, автонаведение, команды | `VERIFIED_SOURCE` |
| [skirmish-ai.md](skirmish-ai.md) | Внешние Skirmish AI: интерфейс `C 0.1`, `SSkirmishAILibrary`/`SSkirmishAICallback`, события/команды, загрузка, фильтрация событий по LOS, читы, сохранение, CMake/установка | `VERIFIED_SOURCE` / `VERIFIED_RUNTIME` |
| [lua-ai.md](lua-ai.md) | Lua AI: `LuaAI.lua`, `SkirmishAIHandler`, `Spring.GetTeamLuaAI`, `VFS.GetAvailableAIs`, стартовый скрипт, архитектура логики в `LuaRules`, пример | `VERIFIED_SOURCE` |
| [cpp-ai.md](cpp-ai.md) | Разработка внешнего AI на C/C++: минимальный C-скелет, C++ wrapper, `AIInfo.lua`/`AIOptions.lua`, CMake, сборка и установка | `VERIFIED_SOURCE`; примеры не компилировались |
| [bot-examples.md](bot-examples.md) | Практические иллюстративные примеры: Lua AI (экономика/стройка) и внешний C AI; чек-листы и ограничения | `PARTIAL` (не запускались) |
| [performance.md](performance.md) | Производительность AI: 30 Гц, синхронные вызовы, таймеры/профайлер, LOS-фильтрация, советы для Lua AI и внешних AI | `VERIFIED_SOURCE` + рекомендации (`DOCUMENTED`) |

## Ключевые факты

- **Выбор Unit AI** полностью определяется `UnitDef`: фабрика (`IsFactoryUnit`) → `CFactoryCAI`; мобильный/статический строитель → `CBuilderCAI`; strafing-air (истребитель/бомбардировщик) → `CAirCAI`; остальные самолёты, наземные юниты и транспорты → `CMobileCAI`; иначе базовый `CCommandAI` ([`UnitLoader.cpp#L44-L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitLoader.cpp#L44-L70), `VERIFIED_SOURCE`).
- **Классов `CGroundCAI`, `CUnitAI`, `CGlobalAI` в исходниках `2026.11.11` нет**; если они встречаются в старых описаниях/инвентаризациях — это устаревшие имена (`UNSUPPORTED`/`REMOVED` в данной версии; проверено по `rts/Sim/Units/CommandAI/*.h`).
- **Интерфейс внешних AI в движке один — `C 0.1`** (`shortName = "C"`, `version = "0.1"`, `supportedLanguages = "C, C++"`, `supportsLookup = false`) ([`AI/Interfaces/C/data/InterfaceInfo.lua#L16-L50`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI/Interfaces/C/data/InterfaceInfo.lua#L16-L50), `VERIFIED_SOURCE`). Нативных интерфейсов Java/Python/JS в этой версии нет: для них потребуется собственная библиотека-интерфейс или внешний bridge (`UNSUPPORTED` «из коробки»).
- **Lua AI не создаёт отдельного AI-контекста:** `CEngineOutHandler::CreateSkirmishAI` при `aiData->isLuaAI` только отправляет состояние `SKIRMAISTATE_ALIVE` и возвращает; вся логика — в `LuaRules` ([`EngineOutHandler.cpp#L523-L537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L523-L537), `VERIFIED_SOURCE`).
- **Внешний AI выполняется на хосте игрока и получает события синхронно в игровом цикле:** `CEngineOutHandler::Update` вызывается из симуляции каждый кадр (около 30 Гц) и вызывает `Update(gs->frameNum)` для каждого активного AI; обработчики событий/команд также вызываются движком напрямую ([`Game.cpp#L1792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L1792), [`EngineOutHandler.cpp#L128-L131`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L128-L131), `VERIFIED_SOURCE`).
- **События врагов фильтруются по LOS/радару** (если не включены cheat-events): `DO_FOR_ENEMY_SKIRMISH_AIS` проверяет `CheatEventsEnabled()` или `IsUnitInLosOrRadarOfAllyTeam`; `getEnemyUnits` без читов отдаёт только врагов в LOS (а `getEnemyUnitsInRadarAndLos` — в LOS/радаре) ([`EngineOutHandler.cpp#L199-L216`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.cpp#L199-L216), [`SSkirmishAICallbackImpl.cpp#L3797-L3810`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L3797-L3810), `VERIFIED_SOURCE`).

## Установленные AI в проверенном рантайме

По инвентаризации рантайма (`VERIFIED_RUNTIME`, файлы `inventory/runtime/ai-interfaces.txt` и `skirmish-ais.txt`, каталог `/tmp/opencode/engine-bin`):

- интерфейс: `C`, версия `0.1` (`AI/Interfaces/C/0.1/libAIInterface.so`, `InterfaceInfo.lua`);
- Skirmish AI (все через интерфейс `C 0.1`):
  - `BARb` `stable` — `AI/Skirmish/BARb/stable/` (`libSkirmishAI.so`, `AIInfo.lua`, `AIOptions.lua`; в `AIInfo.lua` `loadSupported=yes`, описание «uses the new C++ wrapper»);
  - `CampaignAI` `stable`;
  - `CircuitAI` `stable`;
  - `NullAI` `0.1` (`loadSupported=no`, «does absolutely nothing»).

> Это состав конкретной проверенной сборки/установки, а не жёстко зашитый в движок список. В исходниках движка из Skirmish AI присутствуют `NullAI` и `CppTestAI` (`AI/Skirmish/`), а сторонние AI (BARb, CircuitAI, CampaignAI) устанавливаются отдельно.

## Связанные разделы

- [unit-ai.md](unit-ai.md), [skirmish-ai.md](skirmish-ai.md), [lua-ai.md](lua-ai.md), [cpp-ai.md](cpp-ai.md), [bot-examples.md](bot-examples.md), [performance.md](performance.md).
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — команды, `AllowCommand`, `UnitCommand`.
- [../game-mechanics/visibility-fog-of-war-los-radar-sonar.md](../game-mechanics/visibility-fog-of-war-los-radar-sonar.md) — LOS/радар, влияющие на видимость для AI.
- [../game-mechanics/teams-allies-diplomacy.md](../game-mechanics/teams-allies-diplomacy.md) — команды/альянсы, `GetTeamLuaAI` и дипломатия.
- [../configuration/start-scripts.md](../configuration/start-scripts.md) — секции `[AI]`, `[TEAM] LuaAI`.
- [../engine-internals/audio-and-ai-subsystems.md](../engine-internals/audio-and-ai-subsystems.md) — обзор подсистем движка.
