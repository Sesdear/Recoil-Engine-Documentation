# Матрица поддержки игровых механик

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) для классификации по исходникам. Матрица показывает, где заканчивается нативная поддержка и начинается конфигурация, Lua или C++.

## Легенда

| Обозначение | Значение |
|---|---|
| **Нативно** | Реализовано в C++ симуляции; Lua API/Callins являются обёртками |
| **Конфиг** | Управляется файлами мода/карты (`gamedata/*`, `unitdefs`, `weapondefs`, `modrules.lua`, `mapinfo.lua`, стартовый скрипт) |
| **Lua** | Штатной нативной механики нет либо есть только примитивы; логика реализуется в synced Lua (`LuaRules`/`LuaGaia`) |
| **C++** | Для полноценной поддержки требуется форк/патч движка |
| **UNSUPPORTED** | Функция/API отсутствует в `2026.11.11` |

## Сводная таблица

| Механика | Нативно | Конфиг / данные | Lua API / Callins | Требует C++? | Статус |
|---|---|---|---|---|---|
| Два ресурса (`metal`, `energy`) | Да, `SResourcePack res[2]`, `MAX_RESOURCES=2` | `UnitDef` cost/make/upkeep/storage; `mapinfo.lua` | `GetTeamResources`, `AddTeamResource`, `UseTeamResource`, `SetTeamResource`, `SetTeamStorage` | Для 3-го нативного ресурса — да | `VERIFIED_SOURCE`; 3-й ресурс `UNSUPPORTED` |
| Строительство, ремонт, реклейм, захват, ресёррект | Да (`CBuilder`, `CUnit::AddBuildPower`, `CFeature::AddBuildPower`) | `workerTime`, `repairSpeed`, `reclaimSpeed`, `captureSpeed`, `resurrectSpeed`, `modrules.lua` | `CMD.*`, `AllowUnitBuildStep`, `AllowUnitCreation`, `AllowUnitTransfer`, `TransferUnit` | Нет | `VERIFIED_SOURCE` |
| Очереди фабрик и rally | Да (`CFactoryCAI::commandQue` / `newUnitCommands`) | `buildOptions`, `fullHealthFactory`, `insertBuiltUnitMoveCommand` | `GiveOrderToUnit`, `GetFactoryCommands`, `GetFactoryCounts`, `InsertUnitCmdDesc` | Нет | `VERIFIED_SOURCE` |
| Терраформинг и деформация рельефа | Да (`IMapDamage`/`CBasicMapDamage`, `levelGround`, `CMD_RESTORE`) | `mapinfo.lua` (`notDeformable`, `hardness`), `crater*` в WeaponDef, `levelGround` | `Spring.*HeightMap*`, `SetHeightMapFunc`, `RebuildSmoothMesh` | Нет | `VERIFIED_SOURCE` |
| Фракции/стороны (`side`) | Частично: `SideParser` читает `sidedata.lua`; движок не спавнит стартовый юнит | `gamedata/sidedata.lua` (базовый конвертирует `sidedata.tdf`), `startUnit`, `[TEAM] Side` | `Spring.GetSideData`, `GetTeamInfo` (5-й возврат), `game_spawn.lua` (базовый гаджет) | Для нативных бонусов фракций — да | `VERIFIED_SOURCE`; бонусы фракций `UNSUPPORTED` |
| Команды/альянсы/дипломатия | Да: `CTeam`, `AllyTeam`; динамические альянсы через сетевой `NETMSG_ALLIANCE` при `!fixedAllies` | `[TEAM] AllyTeam`, `[ALLYTEAM]`, `FixedAllies`, стартовый скрипт | `SetAlly` (односторонняя запись!), `AreTeamsAllied`, `GetTeamList`, `AssignPlayerToTeam`, `SetTeamStartPosition`, `SetAllyTeamStartBox` | Для полноценной дипломатии с пактами — да | `VERIFIED_SOURCE` |
| Условия победы | Нет нативных win conditions; `CGame::GameEnd` + `Spring.GameOver` | `game_end.lua` и ModOptions (`teamdeathmode`, `shareddynamicalliancevictory`, `ignoregaiawinner`) | `Spring.GameOver`, `Callins:GameOver`, `Spring.KillTeam`, `TeamDied` | Нет | `VERIFIED_SOURCE`; win conditions `UNSUPPORTED` |
| Скрытые зоны/туман войны/LOS/радар/сонар/джаммер/сейсмика | Да (`CLosHandler`, `ILosType`, `losStatus`) | `modrules.lua` (`sensors`, mip levels, `featureLOS`), `UnitDef` radii/stealth | `GetUnitLosState`, `IsPosInLos`, `SetUnitLosMask/State`, `GetUnitSensorRadius`, `SetUnitSensorRadius`, `SetGlobalLos` | Нет | `VERIFIED_SOURCE` |
| Маскировка (cloak) | Частично: состояние `wantCloak`/`isCloaked`, `AllowUnitCloak/Decloak`, `decloakOnFire`; **`cloakCost` не списывается** | `canCloak`, `cloakCost`, `cloakCostMoving`, `initCloaked`, `minCloakDistance`, `decloakSpherical`, `decloakOnFire` | `SetUnitCloak`, `GetUnitIsCloaked`, `AllowUnitCloak`, `AllowUnitDecloak`, `UnitCloaked/Decloaked` | Для нативной оплаты маскировки — да | `VERIFIED_SOURCE`; оплата `UNSUPPORTED` |
| Пользовательские команды и командные события | Да: `CMD.*`, очереди, `CommandFallback`, `AllowCommand`, `CommandNotify` | `Command.h` (ID), `CMDTYPE` | `GiveOrderToUnit`, `InsertUnitCmdDesc`, `GetUnitCmdDescs`, `SetCustomCommandDrawData`, `CommandFallback`, `AllowCommand`, `CommandNotify` | Нет | `VERIFIED_SOURCE` |
| Технологии, исследования, улучшения (tech tree) | **Нет** | Нет | `TeamRulesParam` + `InsertUnitCmdDesc`/`RemoveUnitCmdDesc` + `AllowCommand`/`AllowUnitCreation` + `SetUnitMaxHealth`/`SetUnitWeaponState`/`SetUnitArmored` и др. | Нет (через Lua); нативная система — да | `UNSUPPORTED` (нативно); `EXPERIMENTAL` (Lua) |
| Территориальный контроль / зоны влияния | **Нет** | Нет | `Spring.GetUnitsInCylinder/Rectangle/Sphere`, `GameFrame`, `TeamRulesParam` | Нет (через Lua); нативная система — да | `UNSUPPORTED` (нативно); `EXPERIMENTAL` (Lua) |
| Миссии и кампании | **Нет** | Нет | `LuaRules` + `RulesParams` + `CreateUnit`/`GiveOrderToUnit`/`GameOver` + `Save`/`Load` | Нет (через Lua); нативная система — да | `UNSUPPORTED` (нативно); `EXPERIMENTAL` (Lua) |
| Опыт и «ветеранство» | Да: `CUnit::AddExperience`, `limExperience`, бонусы `power`/`health`/`reloadSpeed` | `modrules.lua` (`experience`: `experienceMult`, `powerScale`, `healthScale`, `reloadScale`, `experienceGrade`) | `GetUnitExperience`, `SetUnitExperience`, `AddUnitExperience`, `SetExperienceGrade`, `UnitExperience` | Нет | `VERIFIED_SOURCE` |
| Статусы, эффекты, баффы/дебаффы | **Нет** общей системы статусов; есть точечные механики (оглушение, маскировка, «активирован») | `UnitDef` (paralyze, cloak, etc.) | `UnitRulesParam` + `SetUnitHealth` (paralyze/build/capture), `SetUnitCloak`, `SetUnitStealth`, `SetUnitResourcing`, `SetUnitWeaponState`, `SetUnitWeaponDamages`, `SetUnitMaxHealth`, `SetUnitArmored`, `SetUnitBuildSpeed`, `SetUnitSensorRadius` | Для нативной системы статусов — да | `UNSUPPORTED` (нативно); `EXPERIMENTAL` (Lua) |
| Сохранение игры `.ssf` | Да (`CCregLoadSaveHandler`, полный `creg`-снимок + Lua `LuaRules`/`LuaGaia`) | `/save <name> [-y]` | `Callins:Save`/`Load` для `.slsf` (LuaZip); для `.ssf` Lua state сериализуется целиком | Нет | `VERIFIED_SOURCE` |
| Lua-сохранение `.slsf` | Да (`CLuaLoadSaveHandler`), но сохраняет только startscript, AI data, heightmap и данные Lua через `Save`/`Load` | `/luasave <name> [-y]` | `Save(zip)` / `Load(zipReader)` в LuaRules/LuaGaia (LuaUI исключён) | Нет | `VERIFIED_SOURCE` |
| Демо/реплеи | Да (`CDemoRecorder`/`CDemoReader`) | start script `RecordDemo`, `DemoFile`, конфиг `DemoFileExtension` | Только чтение `Game.demoPlayName`; API записи/чтения демо нет | Нет | `VERIFIED_SOURCE`; Lua API демо `UNSUPPORTED` |
| Нативные Lua AI | Да (концепт `LuaAI` + `LuaRules`) | `LuaAI.lua` в моде, `[TEAM] LuaAI`/`[AI] ShortName` | `Spring.GetTeamLuaAI`, `VFS.GetAvailableAIs`; логика в `LuaRules` | Нет | `VERIFIED_SOURCE` |
| Внешние AI (C/C++/Java/Python и др.) | Да: интерфейс `C 0.1`, `libSkirmishAI`, события/команды/колбэки | `AIInfo.lua`, `AIOptions.lua`, `InterfaceInfo.lua` | `EVENT_*`, `AISCommands`, `SSkirmishAICallback` | Для нового интерфейса/языка — да | `VERIFIED_SOURCE` |

## Как читать «нет нативного API»

Если в таблице указано `UNSUPPORTED`, это не всегда значит «невозможно». Различайте:

- **Нет нативной механики** (технологии, территории, миссии, статусы): её можно реализовать в LuaRules, но это будет логика конкретного мода, а не движка; сохранения `.slsf` без вашего кода её не восстановят, а `.ssf` восстановит состояние LuaRules, если оно сериализуемо.
- **Нет конкретной Lua-функции** (например, `Spring.SetUnitTeam`, `Spring.SetUnitFactoryAddOnMenu`, `Spring.SetDiplomacy`, `Spring.RegisterCommand`): используйте существующие API (`TransferUnit`, `InsertUnitCmdDesc`, `SetAlly`, `CommandFallback`/`CommandNotify`).
- **Нативная механика есть, но с оговорками** (например, `minCloakDistance` без Lua `AllowUnitCloak` не снимает маскировку, `SetUnitCloak(1..4)` не реализует режимы 1–4): смотрите соответствующие страницы.

## Связанные разделы

- [index.md](index.md) — обзор игровых механик.
- [factions.md](factions.md), [teams-allies-diplomacy.md](teams-allies-diplomacy.md), [victory-modes.md](victory-modes.md).
- [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md), [cloaking-detection.md](cloaking-detection.md).
- [custom-commands-and-events.md](custom-commands-and-events.md), [missions-campaigns-save.md](missions-campaigns-save.md), [experience-veterancy-statuses.md](experience-veterancy-statuses.md).
- [../configuration/modrules.md](../configuration/modrules.md), [../configuration/start-scripts.md](../configuration/start-scripts.md).
