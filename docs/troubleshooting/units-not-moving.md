# Юниты не двигаются

Симптомы: после приказа `MOVE` юнит стоит, не выбирает путь, застревает или
сразу получает `UnitMoveFailed`/`UnitIdle`. Страница разбирает причины в
Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): `MoveDef`, блокировку приказов,
pathfinding и скрипты. Проверенные по коду факторы отделены от гипотез;
запуски в этом окружении не выполнялись (`PARTIAL`).

## Возможные причины

### 1. Нет `MoveDef` / юнит неподвижен по определению

- Движение ground-юнита использует `MoveDef` (тип поверхности, размеры,
  скорость, `depth`, `waterline`, `badSlopeDepth` и т.д.); если у unitDef нет
  подходящего `movedef`/`canmove=false`, создаётся статический moveType
  (`CStaticMoveType`) или скриптовый (`CScriptMoveType`), и обычный `CMD.MOVE`
  не двигает юнит.
- Проверьте def юнита в игре (`MoveDefs`, поле `movedef` у `UnitDef`).

### 2. Приказ не доходит или блокируется

- `AllowCommand`/`CommandFallback` в synced-гаджетах могут запретить или
  перехватить приказ.
- `fireState`/`moveState`/hold position (юнит в hold position не начинает
  движение по некоторым командам) — проверьте `Spring.GetUnitMoveTypeData`/
  `Spring.GetUnitCommands`/`Spring.GetUnitCurrentCommand`.
- Юнит под `MoveCtrl` (`Spring.MoveCtrl.Enable(unitID)`) — внешнее управление
  движением игнорирует обычные приказы; проверьте, не включён ли MoveCtrl
  другим гаджетом/скриптом.
- Юнит оглушён/парализован/строится: `Spring.GetUnitIsStunned(unitID)`
  возвращает три значения: `stunnedOrBuilt`, `stunned`, `beingBuilt`
  (все boolean).

### 3. Pathfinding не находит путь / юнит застрял

- Нет проходимого пути из-за рельефа/воды/препятствий (movedef не проходит
  тип местности/глубину/склон). В `infolog` могут быть предупреждения
  pathfinding/QTPFS; включите `LogSections` и `/debug` для `Sim::Path::*`.
- Юнит создан в заблокированной клетке/вне карты (`Spring.CreateUnit`
  зажимает позицию в карту — см. doc-комментарий `CreateUnit`).
- `modrules.system.pathFinderSystem`/`PathingThreadCount`/`qt*` — влияют на
  производительность/поведение pathfinding; QTPFS в 2026.09 получил
  исправления гонок и падений, но неправильные настройки/карта могут давать
  застревания.
- Коллизии/yardmap: юнит может быть заблокирован другими юнитами/зданиями
  (`GroundMoveType::HandleStaticObjectCollision`, `QuadField`); проверьте
  `quadFieldQuadSizeInElmos`, `unitQuadPositionUpdateRate` (см.
  [../configuration/modrules.md](../configuration/modrules.md)).

### 4. Скрипт / логика игры

- Unit script (COB/LUS) может вызывать `StopMoving`/`SetUnitMoveGoal`/
  `SetUnitPosition`/`MoveCtrl`, удерживая юнит; проверьте unit script и
  synced-гаджеты.
- Lua-ошибка в обработчике приказа может прервать выполнение (см.
  [lua-script-errors.md](lua-script-errors.md)).
- Юнит — фабрика/строение (`immobile`) или `isBuilding`; `CMD.MOVE` для
  некоторых типов игнорируется.

## Диагностика

1. Включите `LogSections` (Lua/VFS/Pathfinding) и проверьте `infolog.txt`.
2. В отладочном unsynced-контексте (LuaUI/виджет или unsynced-консоль, где
   доступна `Spring.GetSelectedUnits`; в synced-гаджете берите `unitID` из
   `Spring.GetAllUnits()`) проверьте:

   ```lua
   local u = Spring.GetSelectedUnits()[1]
   if u and Spring.ValidUnitID(u) then
       Spring.Echo("pos:", Spring.GetUnitPosition(u))
       Spring.Echo("vel:", Spring.GetUnitVelocity(u))
       Spring.Echo("states:", Spring.GetUnitStates(u))
       Spring.Echo("stunned:", Spring.GetUnitIsStunned(u))
       local mtd = Spring.GetUnitMoveTypeData(u)
       Spring.Echo("moveType:", mtd.name, "state:", mtd.progressState,
           "maxWantedSpeed:", mtd.maxWantedSpeed, "currentSpeed:", mtd.currentSpeed)
       Spring.Echo("cmds:", Spring.GetUnitCommandCount(u),
           "current:", Spring.GetUnitCurrentCommand(u))
   end
   ```

   - `Spring.GetUnitMoveTypeData(unitID)` возвращает таблицу с полями
     `name` (`ground` и т.п.), `progressState` (`done`/`active`/`failed`),
     `goalx/y/z`, `maxSpeed`, `maxWantedSpeed`, `currentSpeed`,
     `wantedSpeed` и др. — состав полей зависит от типа moveType.
   - `Spring.GetUnitIsStunned(unitID)` возвращает
     `stunnedOrBuilt, stunned, beingBuilt`.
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
  (`benchmarks/scenarios/collisions.md`).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Приказ `MOVE` игнорируется | Нет `MoveDef`/`canmove=false` или юнит `immobile`/building | Назначьте `movedef`/`canmove`; не двигайте фабрики командой MOVE |
| `progressState = failed` | Pathfinding не нашёл путь | Проверьте `MoveDef` и рельеф/воду/препятствия; смотрите `UnitMoveFailed` |
| Юнит не реагирует на приказ | `MoveCtrl` включён другим скриптом/гаджетом | Найдите и отключите `Spring.MoveCtrl.Disable(unitID)` в тесте |
| `GetUnitIsStunned` вернул `true` | Юнит оглушён/парализован или строится | Учтите три возвращаемых значения; дождитесь окончания/уберите эффект |
| Приказ отменяется | `AllowCommand`/`CommandFallback` в synced-гаджете | Проверьте обработчики и логи |
| Юнит создан вне проходимой зоны | `CreateUnit` зажимает позицию в карту, клетка заблокирована | Создавайте в свободной проходимой точке |
| Застревание в толпе/у здания | Коллизии/yardmap/QuadField | Уменьшите плотность, проверьте `quadFieldQuadSizeInElmos` |

??? note "Внутреннее устройство движка (C++)"
    - Выбор moveType/`MoveDef`:
      `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/MoveTypes/MoveTypeFactory.cpp`.
    - `CStaticMoveType`/`CScriptMoveType`, `MoveCtrl`:
      `rts/Sim/MoveTypes/*`, `rts/Lua/LuaMoveCtrl.cpp`.
    - `Spring.GetUnitIsStunned`:
      [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4246-L4262).
    - `Spring.GetUnitMoveTypeData`:
      [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L6143-L6220).
    - Pathfinding/QTPFS:
      `rts/Sim/Path/*`, `rts/Sim/MoveTypes/GroundMoveType.cpp`.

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

??? info "Источники и проверка достоверности"
    - `rts/Sim/MoveTypes/*`, `rts/Sim/Path/*`, `rts/Sim/Units/UnitDef.cpp`,
      `rts/Lua/LuaSyncedRead.cpp`, `rts/Lua/LuaSyncedCtrl.cpp`,
      `doc/site/content/changelogs/changelog-2026-09.markdown`.
    - `GetUnitIsStunned`/`GetUnitMoveTypeData` и типы moveType подтверждены по
      pinned-исходникам (`VERIFIED_SOURCE`); запуски не выполнялись
      (`PARTIAL`).

## Следующий шаг

Если юнит двигается, но не атакует, переходите к
[units-not-attacking.md](units-not-attacking.md).
