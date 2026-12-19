# Юниты

Этот раздел описывает симуляцию юнитов в Recoil Engine `2026.11.11`: определение (`UnitDef`), экземпляр (`CUnit`), жизненный цикл, движение, команды, строительство, транспорт, бой, опыт, маскировку и группы. Материал построен на исходниках движка (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`); примеры конфигураций не запускались в движке, если это не указано отдельно.

> **Статус раздела.** Факты о классах, полях и порядке вызовов помечены `VERIFIED_SOURCE`. Полный перечень полей `UnitDef` — в сгенерированном `../definitions/unitdefs/reference.md` и `inventory/unitdefs.json`.

## Карта раздела

| Тема | Страница |
|---|---|
| Что такое юнит, `CUnit`, `UnitDef`, `UnitHandler`, ID | [what-is-unit.md](what-is-unit.md) |
| Создание, строительство, смерть, уничтожение, TeamChanged | [lifecycle.md](lifecycle.md) |
| Здоровье, броня, категории урона, `DamageArrayHandler` | [stats-armor-categories.md](stats-armor-categories.md) |
| Скорость, ускорение, поворот, `MoveDef` и типы движения | [movement-basics.md](movement-basics.md) |
| `Command`, `CommandAI`, очередь, `CMD.*`, `CommandDescription` | [commands.md](commands.md) |
| Строители и фабрики | [builders-and-factories.md](builders-and-factories.md) |
| Транспорт | [transports.md](transports.md) |
| Ремонт, реклейм, ресёррект, захват | [repair-reclaim-capture.md](repair-reclaim-capture.md) |
| Маскировка, сенсоры, LOS/радар/сонар/сейсмика | [cloaking-detection.md](cloaking-detection.md) |
| Ветеранство и боевой опыт | [veterancy.md](veterancy.md), [experience.md](experience.md) |
| Смерть, обломки, самоуничтожение | [wrecks-and-death.md](wrecks-and-death.md) |
| Группы и выделение | [groups-and-selection.md](groups-and-selection.md) |
| Типовые классы юнитов | [unit-types-infantry.md](unit-types-infantry.md), [unit-types-tanks.md](unit-types-tanks.md), [unit-types-apc-transport.md](unit-types-apc-transport.md), [unit-types-siege-artillery.md](unit-types-siege-artillery.md), [unit-types-aircraft.md](unit-types-aircraft.md), [unit-types-gunships-helicopters.md](unit-types-gunships-helicopters.md), [unit-types-naval.md](unit-types-naval.md), [unit-types-submarines.md](unit-types-submarines.md), [unit-types-buildings-factories.md](unit-types-buildings-factories.md), [unit-types-engineers-builders.md](unit-types-engineers-builders.md), [unit-types-resource-extractors.md](unit-types-resource-extractors.md) |
| Практические примеры `UnitDef`/Lua | [examples.md](examples.md) |

## Ключевые исходники

- `rts/Sim/Units/Unit.h`, `rts/Sim/Units/Unit.cpp` — экземпляр юнита (`CUnit`), урон, стройка, транспорт, маскировка, опыт.
- `rts/Sim/Units/UnitDef.h`, `rts/Sim/Units/UnitDef.cpp` — разбор и хранение определения.
- `rts/Sim/Units/UnitHandler.cpp`, `rts/Sim/Units/UnitLoader.cpp` — реестр ID, создание и удаление, выбор подкласса и `CommandAI`.
- `rts/Sim/Units/UnitTypes/` — специализированные подклассы `CBuilder`, `CFactory`, `CExtractorBuilding`.
- `rts/Sim/Units/CommandAI/` — очереди команд и их исполнители.
- `rts/Sim/Units/Scripts/` — COB- и Lua-скрипты юнитов, см. [docs/animations](../animations/index.md).
- `rts/Lua/LuaUnitDefs.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`, `rts/Lua/LuaSyncedRead.cpp` — Lua-интерфейс.
- `rts/Sim/Misc/ModInfo.h`, `rts/Sim/Misc/ModInfo.cpp` — правила мода (`gamedata/modrules.lua`), влияющие на реклейм, транспорт, опыт и так далее.

## Важные границы

- В движке нет отдельного C++-класса юнита для танка, пехоты, самолёта или корабля. Поведение складывается из полей `UnitDef`, выбранного `AMoveType`, `CCommandAI`, типа оружия/снаряда и скрипта. Исключения — специализированные подклассы `CBuilder`, `CFactory`, `CExtractorBuilding` (`CUnitHandler::NewUnit`, [`UnitHandler.cpp#L73`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitHandler.cpp#L73)).
- Определения (`UnitDef`) меняются только при загрузке (или в режиме редактирования определений, если он включён); экземпляр хранит копии многих величин (здоровье, броня, радиусы сенсоров, стоимость) и может менять их во время игры (`VERIFIED_SOURCE`).
- Связанные разделы: [Оружие](../weapons/index.md), [Снаряды](../projectiles/index.md), [Фичи](../features/index.md), [Определения](../definitions/unitdefs/index.md), [Анимации](../animations/index.md).
