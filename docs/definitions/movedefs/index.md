# MoveDefs — классы движения

Если юнит появляется, но не едет, проверьте два места: имя `movementClass` в его описании и запись с тем же именем в таблице классов движения. Сначала проверьте движение на ровной суше, потом добавляйте ограничения местности.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`cont/base/springcontent/gamedata/movedefs.lua`, `defs_post.lua`, `rts/Sim/MoveTypes/MoveDefHandler.cpp/.h`, `rts/Lua/LuaUnitDefs.cpp` (`MoveDefTable`)). Справочник 33 ключей и 14 Lua-полей — [`reference.md`](reference.md); машинный индекс — `inventory/movedefs.json`.

`MoveDef` (movement class) описывает, **как** юнит передвигается по карте: тип движения (танк, бот, ховер, корабль), проходимость по склонам и воде, футпринт, раздавливание и параметры pathfinding. В `UnitDef` на `MoveDef` ссылаются через `movementClass = "<имя>"`; без подходящего класса наземный движущийся юнит не загрузится. Страница объясняет формат, минимальный пример, ключевые параметры и как проверить класс в игре.

## Минимальный пример

Базовый загрузчик читает `gamedata/moveinfo.tdf`; проект может переопределить `gamedata/movedefs.lua` и вернуть массив таблиц (так сделано в [`examples/templates/rts-starter/gamedata/movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/gamedata/movedefs.lua)):

```lua
-- gamedata/movedefs.lua (вариант шаблона rts-starter; иллюстративно)
return {
    {
        name          = "ground_small",
        footprintX    = 2,
        footprintZ    = 2,
        maxSlope      = 30,
        maxWaterDepth = 12,
        speedModClass = 0, -- 0 = Tank
        crushStrength = 0,
    },
}
```

Эквивалент в TDF (`gamedata/moveinfo.tdf`):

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

## Как загружается

1. Базовый `gamedata/movedefs.lua` читает TDF `gamedata/moveinfo.tdf` через `parse_tdf.lua` (если файла нет — возвращает `{}`). Секции `class0`, `class1`, ... читаются циклом в массив `moveInfo[1..N]` (`class0` → индекс 1 Lua-массива).
2. `gamedata/defs.lua` загружает результат как `DEFS.moveDefs`.
3. `gamedata/defs_post.lua` удаляет `MoveDef`, не используемые ни одним `UnitDef` (если нет `dont_remove = true`), что влияет на индексацию `pathType`.
4. `MoveDefHandler::Init(LuaParser*)` создаёт `MoveDef` (не более `MAX_MOVE_DEFS = 256`, `pathType = moveDefID` с 0), `name` приводится к нижнему регистру; `UnitDef.cpp` находит класс по `movementClass` и требует его при `RequireMoveDef()` (`canMove && speed > 0 && !canFly`).

??? note "Внутреннее устройство движка (C++): полный конвейер загрузки MoveDef"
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

    > В `inventory/movedefs.json` для `allowDirectionalPathing` и `overrideUnitWaterline` в поле `defaultValue` записано имя переменной (парсер не смог вычислить константу); фактические значения по умолчанию: `allowDirectionalPathing = false`, `overrideUnitWaterline = true` (`MoveDef` member initializers, `MoveDefHandler.h#L184-L199`).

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

## Как проверить

```lua
-- Synced-гаджет: проверить movementClass у юнита.
function gadget:UnitCreated(unitID, unitDefID, teamID)
    local ud = UnitDefs[unitDefID]
    local md = ud.moveDef
    if md then
        Spring.Echo(ud.name, "moveDef:", md.name, "id:", md.id, "smClass:", md.smClass,
                    "xsize/zsize:", md.xsize, md.zsize, "depth:", md.depth,
                    "maxSlope:", md.maxSlope, "isSubmarine:", md.isSubmarine)
    else
        Spring.Echo(ud.name, "has no MoveDef (pathType -1)")
    end
end
```

В игре проверьте, что юнит двигается с ожидаемой скоростью и не проходит склоны/воду за пределами `maxSlope`/`minWaterDepth`; в логе ищите `Couldn't find a MoveClass named ...`. Значения `moveDef` возвращаются уже в преобразованном виде (`maxSlope` — внутреннее `1 - cos(...)`, `xsize/zsize` — нечётные).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Couldn't find a MoveClass named ...` | Имя `movementClass` не совпадает с `name` (или класс удалён `defs_post.lua`) | Сверьте lower-case имя; добавьте `dont_remove = true` или ссылку из `UnitDef`; помните, что класс без ссылок удаляется |
| Пустая карта или ошибка `content_error` при загрузке MoveDefs | Нет `MoveDefs`-таблицы/`moveinfo.tdf`, превышен `MAX_MOVE_DEFS = 256`, или неверный формат массива | Проверьте `gamedata/movedefs.lua`/`moveinfo.tdf` и лог; `class0`... должны быть таблицами |
| `maxSlope` в Lua не похож на градусы | `DegreesToMaxSlope`: вход clamp 0..60, затем ×1.5 и `1 - cos`, результат [0..1] | Не сравнивайте с градусами; в конфиге задавайте градусы (≤60), в Lua используйте внутреннее значение |
| Здание/самолёт с `movementClass` ведёт себя странно | Для зданий/самолётов `movementClass` не требуется; `pathType = -1` | Уберите `movementClass`; для самолёта `canFly=true`, для здания `canMove=false` |
| Юнит проходит там, где не должен | `maxWaterDepth`/`minWaterDepth`/`speedModClass` не соответствуют карте | Настройте класс (`Tank`/`KBot`/`Hover`/`Ship`) и глубины; проверьте `depth`/`terrainClass` |
| `subMarine` не работает | Ключ читается только при `speedModClass == Ship` | Задайте `speedModClass = 3` и `subMarine = true`; `UnitDef.canSubmerge` — про авиацию |
| `footprintX/Z` в Lua отличаются от заданных | Внутри `xsize = footprint*2`, затем делается нечётным (`2n-1`) | Учитывайте преобразование; проверьте `moveDef.xsize`/`zsize` |
| `waterline` в `UnitDef` не действует | `overrideUnitWaterline=true` по умолчанию берёт `MoveDef.waterline` | Измените `MoveDef.waterline` или установите `overrideUnitWaterline=false` |
| `allowDirectionalPathing`/`preferShortestPath` сброшены | `PostSimInit` умножает на возможности pathfinder (`AllowDirectionalPathing`/`AllowShortestPath`) | Это ожидаемо; проверяйте фактические значения после инициализации |

## Технические подробности

??? note "Внутреннее устройство движка (C++): парсинг и defaults"
    - `MoveDef::MoveDef(const LuaTable&)` (`MoveDefHandler.cpp#L97-L350`): `speedModClass = GetInt("speedModClass", -1)`, fallback `ParseSpeedModClass(name)`; `minWaterDepth`/`maxWaterDepth` defaults `GetDefaultMinWaterDepth() = -1e6f`, `GetDefaultMaxWaterDepth() = +1e6f`; `waterline` default по типу (`defaultWaterline`); `maxSlope` default `60.0f`/`15.0f` (Hover); `slopeMod` default `4 / (maxSlope + 0.001)`; `height` default `xsize * SQUARE_SIZE` (KBot пополам, min 1); `depthMod` default `0.1` → `depthModParams.linearCoeff`; `speedModMults` defaults `1.0` (комментарии `0.10`/`0.35`/`0.65`); `crushStrength` `10.0f`; `heatMod = (1 / (GAME_SPEED * 2)) * 0.25`; `heatProduced = GAME_SPEED * 2`; `flowMapping = true`; `flowMod = 1.0`; `avoidMobilesOnPath = true`; `allowTerrainCollisions = true`; `allowRawMovement = false`; `allowDirectionalPathing = false`; `preferShortestPath = false`; `footprintX` `1`, `footprintZ = footprintX`, оба преобразуются к нечётным (`2n - 1`).
    - `MoveDefHandler::Init` (`#L120`): `MAX_MOVE_DEFS = 256`; `pathType` = 0-based индекс; `nameMap[hash(name)] = pathType`; `PostSimInit` (`#L120+`) применяет `allowDirectionalPathing &= pathManager->AllowDirectionalPathing()` и `preferShortestPath &= pathManager->AllowShortestPath()`.
    - `MoveDefHandler::GetMoveDefByName` по hash lower-case; `UnitDef.cpp` (`#L599`): если `RequireMoveDef()` и класс не найден — `throw content_error`.
    - `MoveDef::FloatOnWater()` = `speedModClass == Hover || speedModClass == Ship`; `followGround = Tank || KBot`; `hasUnderwaterCollision = isSubmarine || (followGround && depth > height) || (waterline > 0 && maxWaterDepth > waterline)` (`#L286-L289`, `#L346`).
    - `MoveDefTable()` в `LuaUnitDefs.cpp#L454-L469`: 14 Lua-полей (`id`, `smClass`, `xsize`, `zsize`, `depth`, `maxSlope`, `slopeMod`, `depthMod`, `crushStrength`, `isSubmarine`, `heatMapping`, `heatMod`, `heatProduced`, `name`); глобальной `MoveDefs` в Lua нет.
    - `inventory/movedefs.json` фиксирует placeholder-значения для `allowDirectionalPathing`/`overrideUnitWaterline`; фактические defaults — `false`/`true` из member initializers `MoveDefHandler.h#L184-L199`.

??? info "Источники и проверка достоверности"
    - [Сгенерированный справочник ключей `MoveDef`](reference.md)
    - [`cont/base/springcontent/gamedata/movedefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/movedefs.lua#L15)
    - [`cont/base/springcontent/gamedata/defs_post.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/defs_post.lua#L1)
    - [`rts/Sim/MoveTypes/MoveDefHandler.cpp#L82-L350`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.cpp#L82)
    - [`rts/Sim/MoveTypes/MoveDefHandler.h#L33-L212`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/MoveTypes/MoveDefHandler.h#L33)
    - [`rts/Lua/LuaUnitDefs.cpp#L454-L469`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L454)
    - [Юниты: движение](../../units/movement-basics.md) · [UnitDefs](../unitdefs/index.md) · [Юниты](../../units/index.md)
    - Пример `gamedata/movedefs.lua` совпадает с форматом `examples/templates/rts-starter`; TDF-пример иллюстративный и не запускался.

## Связанные материалы

- [Основы движения](../../units/movement-basics.md) · [Движение: полный раздел](../../movement/index.md) · [Pathfinding](../../pathfinding/index.md)
- [Юниты: танки](../../units/unit-types-tanks.md) · [Корабли](../../units/unit-types-naval.md) · [Подлодки](../../units/unit-types-submarines.md)
- [Сгенерированный справочник MoveDef](reference.md) · [UnitDefs](../unitdefs/index.md) · [`examples/templates/rts-starter`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md)

## Следующий шаг

Изучите [UnitDefs](../unitdefs/index.md) и [основы движения](../../units/movement-basics.md).
