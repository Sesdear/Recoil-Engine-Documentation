# Юниты не двигаются

Симптомы: после приказа `MOVE` юнит стоит, не выбирает путь, застревает или
сразу получает `UnitMoveFailed`/`UnitIdle`.

## Возможные причины

Ниже разделены проверенные по коду факторы и диагностические гипотезы
(`PARTIAL`); конкретная причина зависит от игры/карты.

### 1. Нет `MoveDef`/юнит неподвижен по определению

- Движение ground-юнита использует `MoveDef` (тип поверхности, размеры,
  скорость, `depth`, `waterline`, `badSlopeDepth` и т.д.); если у unitDef нет
  подходящего `movedef`/`canmove=false`, создаётся статический moveType
  (`CStaticMoveType`) или скриптовый (`CScriptMoveType`), и обычный `CMD.MOVE`
  не двигает юнит.
- Проверьте def юнита в игре (`MoveDefs`, поле `movedef` у `UnitDef`;
  исходники `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/MoveTypes/MoveTypeFactory.cpp`).

### 2. Приказ не доходит/блокируется

- `AllowCommand`/`CommandFallback` в synced-гаджетах могут запретить или
  перехватить приказ.
- `fireState`/`moveState`/`hold position` (юнит в hold position не начинает
  движение по некоторым командам) — проверьте `Spring.GetUnitMoveTypeData`/
  `Spring.GetUnitCommands`/`Spring.GetUnitCurrentCommand` (справочник:
  [../lua-api/index.md](../lua-api/index.md)).
- Юнит под `MoveCtrl` (`Spring.MoveCtrl.Enable(unitID)`) — внешнее управление
  движением игнорирует обычные приказы; проверьте, не включён ли MoveCtrl
  другим гаджетом/скриптом.
- Юнит оглушён/парализован (`Spring.GetUnitIsStunned(unitID)` возвращает
  `stunned, paralyzed, buildStunned` — проверьте точный возврат в справочнике).

### 3. Pathfinding не находит путь/юнит застрял

- Нет проходимого пути из-за рельефа/воды/препятствий (movedef не проходит
  тип местности/глубину/склон). В `infolog` могут быть предупреждения
  pathfinding/QTPFS; включите `LogSections` и `/debug` для `Sim::Path::*`.
- Юнит создан в заблокированной клетке/вне карты (`Spring.CreateUnit`
  зажимает позицию в карту — см. doc-комментарий `CreateUnit`).
- `modrules.system.pathFinderSystem`/`PathingThreadCount`/`qt*` — влияют на
  производительность/поведение pathfinding; QTPFS в 2026.09 получил
  исправления гонок и падений (см. `changelog-2026-09.markdown`), но
  неправильные настройки/карта могут давать застревания.
- Коллизии/yardmap: юнит может быть заблокирован другими юнитами/зданиями
  (`GroundMoveType::HandleStaticObjectCollision`, `QuadField`); проверьте
  `quadFieldQuadSizeInElmos`, `unitQuadPositionUpdateRate` (см.
  [../configuration/modrules.md](../configuration/modrules.md)).

### 4. Скрипт/логика игры

- Unit script (COB/LUS) может вызывать `StopMoving`/`SetUnitMoveGoal`/
  `SetUnitPosition`/`MoveCtrl`, удерживая юнит; проверьте unit script и
  synced-гаджеты.
- Lua-ошибка в обработчике приказа может прервать выполнение (см.
  [lua-script-errors.md](lua-script-errors.md)).
- Юнит — фабрика/строение (`immobile`) или `isBuilding`; `CMD.MOVE` для
  некоторых типов игнорируется.

## Диагностика

1. Включите `LogSections` (Lua/VFS/Pathfinding) и проверьте `infolog.txt`.
2. В тестовом synced-гаджете/консоли проверьте:
   - `Spring.GetUnitPosition(unitID)`, `Spring.GetUnitVelocity(unitID)`;
   - `Spring.GetUnitCommands(unitID)`, `Spring.GetUnitCommandCount(unitID)`;
   - `Spring.GetUnitMoveTypeData(unitID)` (таблица с текущими параметрами
     движения/желаемой скоростью/целью, если поле есть);
   - `Spring.GetUnitIsStunned(unitID)`.
3. Подпишитесь на callin `UnitMoveFailed(unitID)` (см. Callins в
   [../lua-api/index.md](../lua-api/index.md)) и залогируйте событие — это
   покажет, что pathfinding/движение не удались.
4. Проверьте `MoveDef` юнита и карту: проходит ли тип поверхности под
   `movedef` (например, наземный юнит не может идти по глубокой воде).
5. Сравните с простым тестом на ровной карте с обычным юнитом: если он
   двигается, проблема в конкретном def/карте/скрипте.

## Решения (по найденной причине)

- Назначьте корректный `movedef` (и `canmove`) в unitDef.
- Уберите блокирующий `AllowCommand`/`MoveCtrl`/скрипт или скорректируйте
  условия.
- Исправьте карту/зону старта (проходимость, вода, уклон) или movedef
  (`minWaterDepth`/`maxWaterDepth`/`maxSlope` и т.д. — см. справочник
  MoveDefs).
- При проблемах pathfinding проверьте настройки `pathFinderSystem` и логи;
  для QTPFS-багов обновитесь до версии с исправлением (2026.09+).
- Если юнит застревает в толпе — уменьшите плотность/проверьте коллизии
  (`../../benchmarks/scenarios/collisions.md`).

## Ограничения

- Часть причин — гипотезы, требующие проверки на конкретной игре (`PARTIAL`);
  в этом окружении запуски не выполнялись.
- API-поля `GetUnitMoveTypeData` зависят от типа moveType; проверяйте
  фактический вывод в вашей версии.

## Связанные разделы

- [units-not-attacking.md](units-not-attacking.md),
  [weapon-not-firing.md](weapon-not-firing.md)
- [../configuration/modrules.md](../configuration/modrules.md),
  [../configuration/start-scripts.md](../configuration/start-scripts.md)
- [../maps/mapinfo.md](../maps/mapinfo.md),
  [../file-formats/maps.md](../file-formats/maps.md)
- `../../benchmarks/scenarios/moving-units.md`

## Источники

`rts/Sim/MoveTypes/*`, `rts/Sim/Path/*`, `rts/Sim/Units/UnitDef.cpp`,
`rts/Lua/LuaSyncedRead.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`,
`doc/site/content/changelogs/changelog-2026-09.markdown`.
