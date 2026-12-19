# MoveDefs — классы движения

**Статус:** `VERIFIED_SOURCE` (`cont/base/springcontent/gamedata/movedefs.lua`, `defs_post.lua`, `rts/Sim/MoveTypes/MoveDefHandler.cpp/.h`, `rts/Lua/LuaUnitDefs.cpp` (`MoveDefTable`)). Справочник 33 ключей и 14 Lua-полей — [`reference.md`](reference.md); машинный индекс — `inventory/movedefs.json`.

## Загрузка

```mermaid
flowchart LR
  A[gamedata/moveinfo.tdf] --> B[movedefs.lua: class0, class1, ...]
  B --> C[defs.lua: MoveDefs array]
  C --> D[defs_post.lua: удаление неиспользуемых movedef'ов]
  D --> E[MoveDefHandler::Init: pathType = индекс]
  E --> F[UnitDefs[id].moveDef]
```

1. `gamedata/movedefs.lua` читает TDF-файл `gamedata/moveinfo.tdf` через `parse_tdf.lua`. Если файла нет — возвращает `{}`. В TDF ожидаются секции `class0`, `class1`, ...; чтение идёт циклом `while type(moveTdf['class'..i]) == 'table'`, результат — массив `moveInfo[1..N]` (TDF-секции `class0` соответствует индекс 1 Lua-массива).
2. `gamedata/defs.lua` загружает `moveDefs` как `DEFS.moveDefs`.
3. `gamedata/defs_post.lua` удаляет movedef'ы, на которые не ссылается ни один `UnitDef` (`def.movementclass` / ключ `movementclass` в таблице `UnitDefs`), **кроме** записей с `dont_remove = true`. Это уменьшает число классов и влияет на индексацию `pathType` (индексы в итоговом массиве).
4. `MoveDefHandler::Init(LuaParser*)`:
   - читает `rootTable = GetRoot().SubTable("MoveDefs")`; если таблица невалидна — `content_error`;
   - максимум записей — `MoveDefHandler::MAX_MOVE_DEFS = 256` (`moveDefs` — `std::array<MoveDef, 256>`); превышение → `content_error`; пустая ячейка обрывает чтение;
   - для каждой записи `MoveDef(const LuaTable&)`; `pathType = moveDefID` (0-based индекс в массиве); `name` приводится к нижнему регистру; `nameMap[hash(name)] = pathType`;
   - `MoveDefHandler::PostSimInit` после инициализации pathfinding сбрасывает `allowDirectionalPathing &= pathManager->AllowDirectionalPathing()` и `preferShortestPath &= pathManager->AllowShortestPath()`.
5. В Lua `UnitDefs[id].moveDef` (`MoveDefTable` в `LuaUnitDefs.cpp#L454-L469`) возвращает таблицу из 14 полей: `id` (= `md->pathType`), `smClass` (`speedModClass`), `xsize`, `zsize`, `depth`, `maxSlope`, `slopeMod`, `depthMod`, `crushStrength`, `isSubmarine`, `heatMapping`, `heatMod`, `heatProduced`, `name`. Глобальной таблицы `MoveDefs` в Lua нет — смотрите `UnitDefs[id].moveDef`.

## Ключи конфигурации `MoveDef`

Все 33 входных ключа (с точными значениями по умолчанию и ссылками) перечислены в [`reference.md`](reference.md) / [`reference-01.md`](reference-01.md). Ниже — семантика и значения по умолчанию из `MoveDefHandler.cpp#L97-L350`:

| Группа | Ключ | По умолчанию | Смысл |
|---|---|---|---|
| Идентификация | `name` | `""` | Имя класса (lower-case); используется для поиска `UnitDef.movementClass` и fallback-класса `speedModClass` |
| | `speedModClass` | `-1` (авто) | `0=Tank`, `1=KBot`, `2=Hover`, `3=Ship` (`MoveDefHandler.h#L117`); если не задан/`-1`, угадывается по подстрокам имени: `boat`/`ship` → Ship, `hover` → Hover, `tank` → Tank, иначе KBot (`ParseSpeedModClass`, `#L97-L117`) |
| | `dont_remove` | — (нет) | Служебный ключ `defs_post.lua`: не удалять неиспользуемый movedef |
| Вода/глубина | `minWaterDepth` | `-1e6` | Порог глубины воды (для Ship становится `depth`; для Tank/KBot/Hover участвует в выборе `minWaterDepth`/`terrainClass`/water constraints) |
| | `maxWaterDepth` | `+1e6` | Макс. глубина воды; для Tank/KBot/Hover задаёт `depth = maxWaterDepth`, для Ship `depth = minWaterDepth` |
| | `waterline` | для Hover/Ship: 0 (Hover), 1 (Ship); подлодка (`subMarine`): `xsize * SQUARE_SIZE`; иначе `INT_MAX` | Ватерлиния (читается как int, хранится float; для не-плавающих типов принудительно `INT_MAX`) |
| | `overrideUnitWaterline` | `true` | Переопределяет ли movedef ватерлинию юнита (влияет на `hasUnderwaterCollision`/`IsComplexSubmersible`) |
| | `subMarine` | `false` | Только для Ship: подводная лодка; **отдельно** от `UnitDef.canSubmerge` (последний только для `canFly=true`) |
| Уклон/высота | `maxSlope` | `60.0` (Hover: `15.0`; Ship — не задаётся) | Вход в градусах; хранится как `1 - cos(clamp(deg, 0, 60) * 1.5°)` (`DegreesToMaxSlope`, `#L82-L95`) — т.е. clamp до 60° перед умножением на 1.5 |
| | `slopeMod` | `4.0 / (maxSlope + 0.001)` | Коэффициент замедления на склоне |
| | `height` | `xsize * SQUARE_SIZE` (KBot: пополам, минимум 1) | Высота корпуса/габарита для движения |
| Глубинный модификатор | `depthMod` | `0.1` | Сокращение для `depthModParams.linearCoeff`, если `linearCoeff` не задан отдельно |
| | `depthModParams.minHeight` | `0.0` | Начало диапазона высот |
| | `depthModParams.maxHeight` | `FLT_MAX` | Конец диапазона высот (clamp ≥ `minHeight`) |
| | `depthModParams.maxScale` | `FLT_MAX` | Макс. масштаб (clamp ≥ 0.01) |
| | `depthModParams.quadraticCoeff` | `0.0` | Квадратичный коэффициент |
| | `depthModParams.linearCoeff` | `depthMod`/0.1 | Линейный коэффициент |
| | `depthModParams.constantCoeff` | `1.0` | Константа |
| Скорости | `speedModMults.mobileBusyMult` | `1.0` (комментарий в коде: `0.10`) | Множитель скорости в busy-состоянии (clamp ≥0.01) |
| | `speedModMults.mobileIdleMult` | `1.0` (комм.: `0.35`) | Множитель скорости в idle (clamp ≥0.01) |
| | `speedModMults.mobileMoveMult` | `1.0` (комм.: `0.65`) | Множитель скорости при движении (clamp ≥0.01) |
| | `crushStrength` | `10.0` | Сила раздавливания объектов (сравнивается с `crushResistance` целей) |
| Тепло/потоки | `heatMapping` | `false` | Учитывать тепловую карту pathfinding |
| | `heatMod` | `(1.0 / (GAME_SPEED * 2)) * 0.25` | Множитель тепла |
| | `heatProduced` | `GAME_SPEED * 2` | Тепло, оставляемое юнитом (int) |
| | `flowMapping` | `true` | Учитывать карту потоков (flow) |
| | `flowMod` | `1.0` | Множитель потоков |
| Футпринт | `footprintX` | `1` | Ширина в клетках: `xsize = footprintX*2`, затем `xsize -= ((xsize & 1) ? 0 : 1)` делает размер нечётным (для `footprintX=n` результат `2n-1`) |
| | `footprintZ` | = `footprintX` | Аналогично `zsize` |
| Флаги pathfinding | `avoidMobilesOnPath` | `true` | Обходить мобильные юниты на пути |
| | `allowTerrainCollisions` | `true` | Разрешать столкновения с террейном при движении |
| | `allowRawMovement` | `false` | Разрешить raw movement без pathfinding |
| | `allowDirectionalPathing` | `false` | Читается как `GetBool("allowDirectionalPathing", allowDirectionalPathing)`; член `MoveDef` инициализирован `false` (`MoveDefHandler.h#L198`) |
| | `preferShortestPath` | `false` | Предпочитать кратчайший путь (может быть отключён `PostSimInit`) |

> В `inventory/movedefs.json` для `allowDirectionalPathing` и `overrideUnitWaterline` в поле `defaultValue` записано имя переменной (парсер не смог вычислить константу); фактические значения по умолчанию: `allowDirectionalPathing = false`, `overrideUnitWaterline = true` (`MoveDef` member initializers, `MoveDefHandler.h#L184-L199`).

## Поведение и производные поля

- `speedModClass` определяет, какие множители скорости местности (`MapInfo::TerrainType`: `tankSpeed`/`kbotSpeed`/`hoverSpeed`/`shipSpeed`) применяются; `followGround = (Tank || KBot)`.
- `terrainClass` (Land/Water/Mixed) вычисляется по `followGround`, `speedModClass`, `minWaterDepth`, `maxWaterDepth` и не является входным ключом.
- `depth = maxWaterDepth` для Tank/KBot/Hover, `minWaterDepth` для Ship. `FloatOnWater()` = `Hover || Ship`.
- `hasUnderwaterCollision = isSubmarine || (followGround && depth > height) || (waterline > 0 && maxWaterDepth > waterline)`.
- `xsize/zsize` изменяются до нечётных значений, чтобы футпринт имел уникальный центр; `xsizeh = xsize >> 1`, `zsizeh = zsize >> 1`; `MoveDefHandler::largestSize`/`largestSizeH` учитывают максимумы.
- `speedModMults` — 3 множителя (`SPEEDMOD_MOBILE_IDLE_MULT=0`, `BUSY=1`, `MOVE=2`); массив имеет 4 элемента (последний нулевой, не используется).
- `crushResistance` юнита по умолчанию = `mass`, а `MoveDef::crushStrength` задаёт, кого может раздавить движущийся юнит.
- `MoveDefHandler::GetMoveDefByName` ищет по hash lower-case имени; `UnitDef.cpp` получает `movementClass = StringToLower(udTable.GetString("movementClass", ""))`; если `UnitDef::RequireMoveDef()` истинно (`canMove && speed > 0 && !canFly`), отсутствие класса — фатальная ошибка загрузки UnitDef (`content_error`).
- Для юнитов без `movementClass` (здания, самолёты с `canFly=true`) `pathType = -1` (у самолётов свой `MoveType`, у зданий — `StaticMoveType`).

## Пример `moveinfo.tdf`

```ini
// gamedata/moveinfo.tdf (иллюстративно; не запускалось)
[class0]
{
    name = Tank2;
    speedModClass = 0;        // Tank
    footprintX = 2;
    footprintZ = 2;
    maxSlope = 28;
    maxWaterDepth = 0;
    minWaterDepth = 0;
    crushStrength = 12;
    avoidMobilesOnPath = true;
    allowTerrainCollisions = true;
    depthMod = 0.15;
    speedModMults = {
        mobileBusyMult = 0.75;
        mobileIdleMult = 0.9;
        mobileMoveMult = 0.95;
    };
    dont_remove = true;
}

[class1]
{
    name = Hover1;
    speedModClass = 2;        // Hover
    footprintX = 2;
    footprintZ = 2;
    maxSlope = 12;
    minWaterDepth = 0;
    maxWaterDepth = 1000;
    waterline = 1;
    slopeMod = 20;
}
```

TDF-секции в `moveinfo.tdf` индексируются с `class0`; после `defs_post.lua` class1 останется, только если на него ссылается `UnitDef` с `movementClass = "hover1"` (или установлен `dont_remove = true`).

## Ссылки

- [Сгенерированный справочник ключей `MoveDef`](reference.md)
- [`cont/base/springcontent/gamedata/movedefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/movedefs.lua#L15)
- [`cont/base/springcontent/gamedata/defs_post.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs_post.lua#L1)
- [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L82-L350`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L82)
- [`rts/Sim/MoveTypes/MoveDefHandler.h#L33-L212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L33)
- [`rts/Lua/LuaUnitDefs.cpp#L454-L469`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L454)
- [Юниты: движение](../../units/movement-basics.md) · [UnitDefs](../unitdefs/index.md) · [Юниты](../../units/index.md)
