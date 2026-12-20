# Матрица поддержки игровых механик

Эта справочная таблица показывает, где заканчивается нативная поддержка игровых механик в Recoil Engine `2026.11.11`, что настраивается файлами мода или карты, что реализуется только в synced Lua и для чего нужен форк C++. Используйте её как карту при выборе подхода к новой механике.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) для классификации по исходникам. Матрица показывает, где заканчивается нативная поддержка и начинается конфигурация, Lua или C++.

## Как пользоваться матрицей

| Обозначение | Значение |
|---|---|
| **Нативно** | Реализовано в C++ симуляции; Lua API/Callins являются обёртками |
| **Конфиг** | Управляется файлами мода/карты (`gamedata/*`, `unitdefs`, `weapondefs`, `modrules.lua`, `mapinfo.lua`, стартовый скрипт) |
| **Lua** | Штатной нативной механики нет либо есть только примитивы; логика реализуется в synced Lua (`LuaRules`/`LuaGaia`) |
| **C++** | Для полноценной поддержки требуется форк/патч движка |
| **UNSUPPORTED** | Функция/API отсутствует в `2026.11.11` |

Колонка «Нативно» отвечает на вопрос «есть ли структура/логика в симуляции», «Конфиг / данные» — «можно ли включить без кода», «Lua API / Callins» — «какими функциями управлять», «Требует C++?» — «нужен ли форк для полноценной поддержки». Статусы `VERIFIED_SOURCE`/`UNSUPPORTED`/`EXPERIMENTAL` относятся к проверке по исходникам и не означают, что Lua-примеры запускались в движке.

## Сводная таблица

### Экономика, строительство и производство

| Механика | Нативно | Конфиг / данные | Lua API / Callins | Требует C++? | Статус |
|---|---|---|---|---|---|
| Два ресурса (`metal`, `energy`) | Да, `SResourcePack res[2]`, `MAX_RESOURCES=2` | `UnitDef` cost/make/upkeep/storage; `mapinfo.lua` | `GetTeamResources`, `AddTeamResource`, `UseTeamResource`, `SetTeamResource` (в т. ч. лимиты `"ms"`/`"es"`) | Для 3-го нативного ресурса — да | `VERIFIED_SOURCE`; 3-й ресурс `UNSUPPORTED` |
| Строительство, ремонт, реклейм, захват, ресёррект | Да (`CBuilder`, `CUnit::AddBuildPower`, `CFeature::AddBuildPower`) | `workerTime`, `repairSpeed`, `reclaimSpeed`, `captureSpeed`, `resurrectSpeed`, `modrules.lua` | `CMD.*`, `AllowUnitBuildStep`, `AllowUnitCreation`, `AllowUnitTransfer`, `TransferUnit` | Нет | `VERIFIED_SOURCE` |
| Очереди фабрик и rally | Да (`CFactoryCAI::commandQue` / `newUnitCommands`) | `buildOptions`, `fullHealthFactory`, `insertBuiltUnitMoveCommand` | `GiveOrderToUnit`, `GetFactoryCommands`, `GetFactoryCounts`, `InsertUnitCmdDesc` | Нет | `VERIFIED_SOURCE` |
| Терраформинг и деформация рельефа | Да (`IMapDamage`/`CBasicMapDamage`, `levelGround`, `CMD_RESTORE`) | `mapinfo.lua` (`notDeformable`, `hardness`), `crater*` в WeaponDef, `levelGround` | `Spring.*HeightMap*`, `SetHeightMapFunc`, `RebuildSmoothMesh` | Нет | `VERIFIED_SOURCE` |

### Фракции, дипломатия, победа и видимость

| Механика | Нативно | Конфиг / данные | Lua API / Callins | Требует C++? | Статус |
|---|---|---|---|---|---|
| Фракции/стороны (`side`) | Частично: `SideParser` читает `sidedata.lua`; движок не спавнит стартовый юнит | `gamedata/sidedata.lua` (базовый конвертирует `sidedata.tdf`), `startUnit`, `[TEAM] Side` | `Spring.GetSideData`, `GetTeamInfo` (5-й возврат), `game_spawn.lua` (базовый гаджет) | Для нативных бонусов фракций — да | `VERIFIED_SOURCE`; бонусы фракций `UNSUPPORTED` |
| Команды/альянсы/дипломатия | Да: `CTeam`, `AllyTeam`; динамические альянсы через сетевой `NETMSG_ALLIANCE` при `!fixedAllies` | `[TEAM] AllyTeam`, `[ALLYTEAM]`, `FixedAllies`, стартовый скрипт | `SetAlly` (односторонняя запись!), `AreTeamsAllied`, `GetTeamList`, `AssignPlayerToTeam`, `SetTeamStartPosition`, `SetAllyTeamStartBox` | Для полноценной дипломатии с пактами — да | `VERIFIED_SOURCE` |
| Условия победы | Нет нативных win conditions; `CGame::GameEnd` + `Spring.GameOver` | `game_end.lua` и ModOptions (`teamdeathmode`, `shareddynamicalliancevictory`, `ignoregaiawinner`) | `Spring.GameOver`, `Callins:GameOver`, `Spring.KillTeam`, `TeamDied` | Нет | `VERIFIED_SOURCE`; win conditions `UNSUPPORTED` |
| Скрытые зоны/туман войны/LOS/радар/сонар/джаммер/сейсмика | Да (`CLosHandler`, `ILosType`, `losStatus`) | `modrules.lua` (`sensors`, mip levels, `featureLOS`), `UnitDef` radii/stealth | `GetUnitLosState`, `IsPosInLos`, `SetUnitLosMask/State`, `GetUnitSensorRadius`, `SetUnitSensorRadius`, `SetGlobalLos` | Нет | `VERIFIED_SOURCE` |
| Маскировка (cloak) | Частично: состояние `wantCloak`/`isCloaked`, `AllowUnitCloak/Decloak`, `decloakOnFire`; **`cloakCost` не списывается** | `canCloak`, `cloakCost`, `cloakCostMoving`, `initCloaked`, `minCloakDistance`, `decloakSpherical`, `decloakOnFire` | `SetUnitCloak`, `GetUnitIsCloaked`, `AllowUnitCloak`, `AllowUnitDecloak`, `UnitCloaked/Decloaked` | Для нативной оплаты маскировки — да | `VERIFIED_SOURCE`; оплата `UNSUPPORTED` |

### Команды, опыт, сохранения и Lua-механики

| Механика | Нативно | Конфиг / данные | Lua API / Callins | Требует C++? | Статус |
|---|---|---|---|---|---|
| Пользовательские команды и командные события | Да: `CMD.*`, очереди, `CommandFallback`, `AllowCommand`, `CommandNotify` | `Command.h` (ID), `CMDTYPE` | `GiveOrderToUnit`, `InsertUnitCmdDesc`, `GetUnitCmdDescs`, `SetCustomCommandDrawData`, `CommandFallback`, `AllowCommand`, `CommandNotify` | Нет | `VERIFIED_SOURCE` |
| Технологии, исследования, улучшения (tech tree) | **Нет** | Нет | `TeamRulesParam` + `InsertUnitCmdDesc`/`RemoveUnitCmdDesc` + `AllowCommand`/`AllowUnitCreation` + `SetUnitMaxHealth`/`SetUnitWeaponState`/`SetUnitArmored` и др. | Нет (через Lua); нативная система — да | `UNSUPPORTED` (нативно); `EXPERIMENTAL` (Lua) |
| Территориальный контроль / зоны влияния | **Нет** | Нет | `Spring.GetUnitsInCylinder/Rectangle/Sphere/Box`, `GameFrame`, `TeamRulesParam` | Нет (через Lua); нативная система — да | `UNSUPPORTED` (нативно); `EXPERIMENTAL` (Lua) |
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

## Типичные ошибки при работе с матрицей

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Ожидание нативной системы технологий/территорий/миссий | Это Lua-надстройки, а не часть движка | Сверьтесь с таблицей и страницами [tech-tree-research-upgrades.md](tech-tree-research-upgrades.md), [territory-control.md](territory-control.md), [missions-campaigns-save.md](missions-campaigns-save.md) |
| Попытка использовать `SetTeamStorage` | Функции нет; лимит склада меняется через `SetTeamResource(teamID, "ms"/"es", value)` | См. [../economy/storage-and-income.md](../economy/storage-and-income.md) |
| `SetAlly` считается полноценным союзом | Меняет только одну ячейку `allies[a][b]`, не трогает атаки/`FixedAllies`/`TeamChanged` | Пишите союз в обе стороны и останавливайте атаки вручную — [teams-allies-diplomacy.md](teams-allies-diplomacy.md) |
| `cloakCost` не тратит энергию | Движок не списывает стоимость маскировки | Реализуйте оплату в `AllowUnitCloak` — [cloaking-detection.md](cloaking-detection.md) |
| Lua-примеры из `EXPERIMENTAL` не запускались | Это паттерны, а не готовый код движка | Проверяйте в своей игре и сохраняйте состояние в `.ssf`/через `Save`/`Load` |
| Смешение `UNSUPPORTED` и «невозможно» | `UNSUPPORTED` означает отсутствие нативного API/механики, но Lua-обход возможен | Читайте раздел «Как читать „нет нативного API“» выше |

## Технические подробности

??? info "Источники и проверка достоверности"

    Матрица составлена по pinned-исходникам Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) и инвентаризациям `inventory/lua-api.json`, `inventory/callins.json`, `inventory/unitdefs.json`, `inventory/weapondefs.json`. Подробные ссылки на строки исходников находятся на тематических страницах раздела:

    - экономика и строительство — [../economy/index.md](../economy/index.md), [../construction/index.md](../construction/index.md);
    - дипломатия, победа, видимость и маскировка — [teams-allies-diplomacy.md](teams-allies-diplomacy.md), [victory-modes.md](victory-modes.md), [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md), [cloaking-detection.md](cloaking-detection.md);
    - команды, опыт, сохранения и Lua-механики — [custom-commands-and-events.md](custom-commands-and-events.md), [experience-veterancy-statuses.md](experience-veterancy-statuses.md), [missions-campaigns-save.md](missions-campaigns-save.md), [tech-tree-research-upgrades.md](tech-tree-research-upgrades.md), [territory-control.md](territory-control.md);
    - AI — [../artificial-intelligence/index.md](../artificial-intelligence/index.md).

    `VERIFIED_SOURCE`: классификация подтверждена по исходникам и инвентаризациям; статусы `UNSUPPORTED`/`EXPERIMENTAL`/`PARTIAL` сохранены с тематических страниц.

## Связанные материалы

- [index.md](index.md) — обзор игровых механик и сквозной пример «полевой скан».
- [factions.md](factions.md), [teams-allies-diplomacy.md](teams-allies-diplomacy.md), [victory-modes.md](victory-modes.md).
- [visibility-fog-of-war-los-radar-sonar.md](visibility-fog-of-war-los-radar-sonar.md), [cloaking-detection.md](cloaking-detection.md).
- [custom-commands-and-events.md](custom-commands-and-events.md), [missions-campaigns-save.md](missions-campaigns-save.md), [experience-veterancy-statuses.md](experience-veterancy-statuses.md).
- [../configuration/modrules.md](../configuration/modrules.md), [../configuration/start-scripts.md](../configuration/start-scripts.md).

## Следующий шаг

[Команды, альянсы и дипломатия →](teams-allies-diplomacy.md)
