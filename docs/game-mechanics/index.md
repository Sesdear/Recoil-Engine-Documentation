# Игровые механики

**Статус:** `VERIFIED_SOURCE` для описанных нативных механизмов Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`); расширения на Lua и отсутствующие нативные системы помечены отдельно (`UNSUPPORTED`, `PARTIAL`, `EXPERIMENTAL`). Раздел описывает правила игры на уровне движка и синхронизированного Lua: фракции/стороны (`side`), команды и альянсы, дипломатию, условия окончания игры, видимость, маскировку, команды и события, сохранения/демо и опыт. Нативные системы, которых в движке нет (технологии, территории, миссии, баффы/статусы), разобраны как Lua-надстройки с указанием ограничений.

## Архитектура игровых правил

```mermaid
flowchart TD
    SS["Стартовый скрипт + gameSetup<br/>[TEAM]/[ALLYTEAM]"] --> TH["CTeamHandler / CTeam / AllyTeam"]
    GD["gamedata/sidedata.lua (sideParser)"] --> SIDE["sideName / startUnit"]
    SIDE --> TH
    TH --> GS["game_spawn.lua<br/>CreateUnit + стартовые ресурсы"]
    TH --> DIP["Видимость и дипломатия<br/>AllyTeam::allies + LOS"]
    TH --> END["game_end.lua<br/>teamdeathmode / GameOver"]
    GAME["CGame::GameEnd"] --> CALLOUT["Callins:GameOver"]
    LUA["LuaRules (synced)"] --> RULES["RulesParams (Game/Team/Player/Unit/Feature)"]
    RULES --> CUSTOM["Технологии, территории, статусы, миссии<br/>(Lua-реализация; нативно UNSUPPORTED)"]
    UNIT["CUnit: опыт, LOS-биты, маскировка"] --> CALLINS["UnitEnteredLos/LeftLos, UnitExperience,<br/>UnitCloaked/Decloaked, Allow* call-in'ы"]
```

Источники: [`TeamHandler.h#L15-L125`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.h#L15-L125), [`SideParser.cpp#L24-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/SideParser.cpp#L24-L75), [`game_spawn.lua#L27-L113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_spawn.lua#L27-L113), [`game_end.lua#L1-L280`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/game_end.lua#L1-L280), [`LosHandler.cpp#L870-L990`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/LosHandler.cpp#L870-L990), [`Unit.cpp#L1513-L1545`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1513-L1545) (`VERIFIED_SOURCE`).

## Карта раздела

| Страница | Что описывает | Ключевой статус |
|---|---|---|
| [support-matrix.md](support-matrix.md) | Сводная матрица: что нативно, что через конфиг, что только Lua, что требует C++ | Смешанный |
| [factions.md](factions.md) | Стороны (`side`), `sidedata.lua`/`sidedata.tdf`, стартовый юнит, `GetSideData`, `game_spawn.lua` | `VERIFIED_SOURCE` |
| [teams-allies-diplomacy.md](teams-allies-diplomacy.md) | `CTeam`, `AllyTeam`, дипломатия, `SetAlly`, `FixedAllies`, стартовые боксы, Gaia | `VERIFIED_SOURCE` |
| [victory-modes.md](victory-modes.md) | `Spring.GameOver`, `Callins:GameOver`, `game_end.lua`, `teamdeathmode`, `shareddynamicalliancevictory` | `VERIFIED_SOURCE` |
| [tech-tree-research-upgrades.md](tech-tree-research-upgrades.md) | Технологии и улучшения: нативной системы нет, реализация через `RulesParams`, `InsertUnitCmdDesc`, `Allow*` | `UNSUPPORTED` (нативно) / `EXPERIMENTAL` (Lua) |
| [territory-control.md](territory-control.md) | Территории и зоны контроля: нативной системы нет, Lua-паттерны и запросы | `UNSUPPORTED` (нативно) / `EXPERIMENTAL` (Lua) |
| [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md) | LOS, airLOS, радар, сонар, джаммеры, сейсмика, `losStatus`, туман войны, `ghostedBuildings` | `VERIFIED_SOURCE` |
| [cloaking-detection.md](cloaking-detection.md) | Маскировка (`cloakCost`, `decloakDistance`, `AllowUnitCloak`), обнаружение, `SetUnitCloak` | `VERIFIED_SOURCE` |
| [custom-commands-and-events.md](custom-commands-and-events.md) | `CMD.*`, опции, очереди, `CommandFallback`, `AllowCommand`, `CommandNotify`, `InsertUnitCmdDesc` | `VERIFIED_SOURCE` |
| [missions-campaigns-save.md](missions-campaigns-save.md) | Миссии/кампании (Lua), сохранения `.ssf`/`.slsf`, `Callins:Save/Load`, демо | `VERIFIED_SOURCE` / `UNSUPPORTED` |
| [experience-veterancy-statuses.md](experience-veterancy-statuses.md) | Опыт, `limExperience`, бонусы, `UnitExperience`, статусы/баффы | `VERIFIED_SOURCE` / `UNSUPPORTED` |

## Базовые принципы

1. **Симуляция детерминирована и синхронизирована.** Игровые правила должны выполняться в `LuaRules`/`LuaGaia` (synced). `LuaUI`/`LuaUnsynced` не могут менять состояние симуляции напрямую — только через сетевые команды (`Spring.GiveOrderToUnit` из unsynced-контекста, `Spring.SendLuaRulesMsg` и т. п.) или синхронизируемые API-обёртки.
2. **`RulesParams` — штатный контейнер расширяемого состояния.** `GameRulesParam`, `TeamRulesParam`, `PlayerRulesParam`, `UnitRulesParam`, `FeatureRulesParam` хранят `bool`/`number`/`string`; таблицы как значения не сериализуются ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), `VERIFIED_SOURCE`). Подробнее — [../economy/custom-resources.md](../economy/custom-resources.md).
3. **Call-in'ы `Allow*` — точки валидации, а не готовые механики.** `AllowCommand`, `AllowUnitCreation`, `AllowUnitBuildStep`, `AllowUnitTransfer`, `AllowUnitCloak`, `AllowUnitDecloak`, `AllowWeaponTarget` и т. д. по умолчанию разрешают действие, если функция не определена.
4. **Многие «ожидаемые» стратегические системы отсутствуют.** В ядре нет технологий, исследований, территориального контроля, миссий/кампаний, нативных win conditions, системы баффов/статусов, топлива и третьего ресурса. Всё это строится в Lua поверх `RulesParams` и call-in'ов; статус — `UNSUPPORTED` для нативного API.

## Связанные разделы

- [../construction/index.md](../construction/index.md) — строительство, захват, `AllowUnitCreation`.
- [../economy/index.md](../economy/index.md) — экономика, `TeamRulesParam` и ресурсы.
- [../units/index.md](../units/index.md) — юниты, опыт и маскировка на уровне UnitDef.
- [../lua-api/index.md](../lua-api/index.md) — справочник синхронизированного и несинхронизированного Lua API.
- [../configuration/commands.md](../configuration/commands.md) — команды движка.
