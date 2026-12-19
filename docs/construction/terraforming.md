# Терраформинг и деформация рельефа

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описаны нативная деформация рельефа взрывами (`IMapDamage`/`CBasicMapDamage`), выравнивание площадки под здание (`levelGround`), `CMD_RESTORE`, а также синхронизированные Lua-функции высотной карты. Обзор формата карты и `SmoothHeightMesh` — в [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md).

## Когда деформация включена

`IMapDamage::InitMapDamage` выбирает реализацию при инициализации игры ([`rts/Map/MapDamage.cpp#L18-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L35), `VERIFIED_SOURCE`):

- если `mapinfo.lua` содержит `notDeformable = true` ([`MapInfo.cpp#L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L99), `VERIFIED_SOURCE`), используется `CDummyMapDamage`;
- если в стартовом скрипте/ModOptions включён `DisableMapDamage = 1` ([`GameSetup.cpp#L638`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L638), `VERIFIED_SOURCE`), также используется `CDummyMapDamage`;
- иначе — `CBasicMapDamage`.

`mapDamage->Disabled()` проверяется во всех точках изменения рельефа. В Lua состояние доступно как `Game.mapDamage` (bool) и `Game.mapHardness` ([`LuaConstGame.cpp#L84-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L84-L85), [`LuaConstGame.cpp#L107-L108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L107-L108), `VERIFIED_SOURCE`). **Важно:** `Game.mapDamage` — это включённость деформации рельефа, а не «туман войны» (см. [../game-mechanics/visibility-fog-of-war-los-radar-sonar.md](../game-mechanics/visibility-fog-of-war-los-radar-sonar.md)).

При `CDummyMapDamage`:

- `Spring.LevelHeightMap`/`AdjustHeightMap`/`RevertHeightMap`/`SetHeightMapFunc` и родственные функции возвращают `0` и ничего не меняют ([`LuaSyncedCtrl.cpp#L6375-L6380`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6375-L6380), [`LuaSyncedCtrl.cpp#L6415-L6420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6415-L6420), [`LuaSyncedCtrl.cpp#L6616-L6621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6616-L6621), `VERIFIED_SOURCE`);
- строители не выравнивают площадку и не могут выполнять `CMD_RESTORE` (см. ниже).

## Деформация от взрывов

### Условия и формула

В `CGameHelper::Explosion` взрыв деформирует рельеф, если выполнены все условия ([`GameHelper.cpp#L263-L265`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L263-L265), [`GameHelper.cpp#L304-L318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L304-L318), `VERIFIED_SOURCE`):

```text
craterAOE = max(1, params.craterAreaOfEffect)
altitude  = pos.y - CGround::GetHeightReal(pos.x, pos.z)

если altitude >= -1 и params.damageGround и !mapDamage->Disabled()
   и craterAOE > altitude и damages.craterMult > 0:
       craterDepth    = defaultDamage * (1 - altitude / craterAOE)
       damageDepth    = min(craterAOE * 10, craterDepth)
       craterStrength = (damageDepth + craterBoost) * craterMult
       craterRadius   = craterAOE - altitude
       mapDamage->Explosion(pos, craterStrength, craterRadius, maxGroundDeformation)
```

Поля `WeaponDef` ([`WeaponDef.cpp#L93-L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L93-L97), `VERIFIED_SOURCE`):

| Тег | Lua/внутреннее поле | По умолчанию | Комментарий |
|---|---|---|---|
| `craterMult` | `damages.craterMult` | `1.0`, fallback `impulseFactor` | Множитель силы кратера; при `<= 0` деформации нет |
| `craterBoost` | `damages.craterBoost` | `0.0` | Плоская добавка к силе кратера после учёта высоты |
| `craterAreaOfEffect` | `params.craterAreaOfEffect` | fallback `areaOfEffect`, затем `8.0` | Диаметр зоны деформации (масштабируется `0.5` в `WeaponDef`); внутренняя половина — воронка, внешняя — приподнятый вал |

### Как `CBasicMapDamage` меняет карту

В `CBasicMapDamage::Explosion` ([`BasicMapDamage.cpp#L87-L193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L87-L193), `VERIFIED_SOURCE`):

- слишком слабые воздействия (`strength < 10` или `radius < 8`) игнорируются;
- изменение ставится в очередь `explosionUpdateQueue` и применяется в `Update` в течение `EXPLOSION_LIFETIME = 10` кадров ([`BasicMapDamage.h#L64-L68`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.h#L64-L68), `VERIFIED_SOURCE`);
- форма кратера — таблица «сомбреро» (`craterTable`), построенная в `Init` ([`BasicMapDamage.cpp#L21-L33`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L21-L33), `VERIFIED_SOURCE`);
- жёсткость (`hardness`) делит результат: `explDif *= avgInvHardness`, где `rawHardness = mapHardness * max(0.001, terrainTypes[tti].hardness)`; для 3×3 соседей берётся взвешенное среднее, чтобы избежать «шипов» на мягких пятнах ([`BasicMapDamage.cpp#L63-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L63-L69), [`BasicMapDamage.cpp#L136-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L136-L155), `VERIFIED_SOURCE`);
- клетки, занятые зданиями с `blockHeightChanges`, не деформируются напрямую; для самих зданий с `blockHeightChanges` считается среднее изменение и здание/грунт под ним приподнимаются или опускаются вместе ([`BasicMapDamage.cpp#L117-L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L117-L128), [`BasicMapDamage.cpp#L173-L226`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L173-L226), `VERIFIED_SOURCE`);
- если предыдущая деформация (`cur - orig`) направлена туда же, куда текущая, амплитуда уменьшается делителем `(|prevDif| / EXPLOSION_LIFETIME) + 1` — повторные взрывы не углубляют воронку линейно ([`BasicMapDamage.cpp#L156-L169`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L156-L169), `VERIFIED_SOURCE`);
- после изменения области `RecalcArea` обновляет карту высот, фичи (`featureHandler.TerrainChanged`), `SmoothHeightMesh`, LOS-heightmap и путь (`pathManager->TerrainChange`) ([`BasicMapDamage.cpp#L228-L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L228-L252), `VERIFIED_SOURCE`).

Быстрая проверка в Lua (иллюстративно, не запускалось):

```lua
local craterRadius = 64
local maxDepth = 0
for angle = 0, 359, 15 do
    local rad = math.rad(angle)
    local x = targetX + math.cos(rad) * craterRadius
    local z = targetZ + math.sin(rad) * craterRadius
    local orig = Spring.GetGroundOrigHeight(x, z)
    local cur  = Spring.GetGroundHeight(x, z)
    maxDepth = math.max(maxDepth, math.abs(cur - orig))
end
```

`Spring.GetGroundHeight(x, z)` возвращает текущую высоту (на воде — отрицательную глубину дна), `Spring.GetGroundOrigHeight(x, z)` — высоту из оригинальной карты ([`LuaSyncedRead.cpp#L7854-L7870`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7854-L7870), [`LuaSyncedRead.cpp#L7905-L7918`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7905-L7918), `VERIFIED_SOURCE`).

## Выравнивание площадки под здание (`levelGround`)

`CUnit::UpdateTerraform`/`CBuilder::StartBuild` используют `UnitDef.levelGround`. Поле инициализируется `false` в конструкторе `UnitDef` и читается из UnitDef с default `true` ([`UnitDef.cpp#L254`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L254), [`UnitDef.cpp#L704`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L704), `VERIFIED_SOURCE`):

```lua
-- unitdefs/example.lua (иллюстративно)
return {
    name = "Example Building",
    builder = true,
    workerTime = 100,
    buildDistance = 128,
    levelGround = true, -- по умолчанию true
}
```

Порядок:

1. `CBuilder::StartBuild` создаёт недостроенный юнит (`beingBuilt = true`).
2. Терраформинг запускается, если `!mapDamage->Disabled() && buildeeDef->levelGround`, и не пропускается для плавающих зданий на воде (`FloatOnWater() && IsInWater()`), воздушных и не-неподвижных юнитов ([`Builder.cpp#L848-L872`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L848-L872), `VERIFIED_SOURCE`).
3. `CalculateBuildTerraformCost` суммирует по клеткам footprint стоимость изменения высоты с учётом отклонения от оригинальной карты (`max(3, ...)`), результат пишется в `buildee->terraformLeft` ([`Builder.cpp#L889-L913`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L889-L913), `VERIFIED_SOURCE`).
4. Пока `CBuilder::UpdateTerraform` (вызывается, когда `terraforming && inBuildStance`) не завершит выравнивание, он сдвигает высоты клеток к `buildee->pos.y` долей `terraformScale = min(1, (terraformSpeed + terraformHelp) / terraformLeft)` и сглаживает границы `SmoothBorders` на `TERRA_SMOOTHING_RADIUS` ([`Builder.cpp#L146-L239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L239), `VERIFIED_SOURCE`). На время терраформинга `curBuildee->AddBuildPower(this, 0.0f)` не даёт нанофрейму распасться.
5. По завершении (`terraformLeft <= 0`) выставляется `groundLevelled = true` и вызывается синхронизированный call-in `TerraformComplete(unitID, unitDefID, unitTeam, buildUnitID, buildUnitDefID, buildUnitTeam)`; если он вернул `true`, строитель вызывает `StopBuild()` ([`Builder.cpp#L230-L237`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L230-L237), [`LuaHandleSynced.cpp#L1419-L1455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1419-L1455), `VERIFIED_SOURCE`).
6. Помогать терраформировать может другой строитель: `terraformHelp` копится через `AssistTerraform`/`HelpTerraform` ([`Builder.cpp#L275-L295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L275-L295), [`BuilderCAI.cpp#L897-L1007`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L897-L1007), `VERIFIED_SOURCE`).

## `CMD_RESTORE`: восстановление исходного рельефа

- Строитель может выполнять `CMD_RESTORE`, если `canRestore = canRestore(default builder) && terraformSpeed > 0` ([`UnitDef.cpp#L389-L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L389-L391), `VERIFIED_SOURCE`); команда `CMD_RESTORE = 110` ([`Command.h#L43-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L43-L45), `VERIFIED_SOURCE`).
- `CBuilderCAI::ExecuteRestore` принимает `x, z, radius` (не 3D-позицию с центром по Y: высота берётся `CGround::GetHeightReal(x,z)`), ограничивает `radius <= 200`, подводит строителя в `MoveInBuildRange(pos, radius * 0.7)` и вызывает `StartRestore` ([`BuilderCAI.cpp#L1358-L1382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1358-L1382), `VERIFIED_SOURCE`).
- `StartRestore` считает `myTerraformLeft` как сумму `|orgHeightMap - curHeightMap|` по квадрату радиуса ([`Builder.cpp#L682-L712`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L682-L712), `VERIFIED_SOURCE`).
- `UpdateTerraform` в режиме `Terraform_Restore` каждый кадр тянет клетки к оригинальной высоте: `height += (orig - cur) * terraformScale`, затем вызывает `SmoothBorders` и останавливается при `myTerraformLeft <= 0` ([`Builder.cpp#L240-L270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L240-L270), `VERIFIED_SOURCE`).
- `CMD_RESTORE` **не расходует металл/энергию** и не проверяет `Allow*` колбэки — это видно из `StartRestore`/`UpdateTerraform` ([`Builder.cpp#L146-L270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L270), `VERIFIED_SOURCE`). `AllowBuilderHoldFire` вызывается (`TempHoldFire(CMD_RESTORE)`), но может быть отклонён Lua.

## Lua API высотной карты

Все перечисленные функции находятся в `LuaSyncedCtrl` — доступны из `LuaRules`/`LuaGaia` (`rules.synced`/`gaia.synced`), фиксированные координаты — **в worldspace** (`Game.mapSizeX/Z`), с шагом `Game.squareSize`; прямоугольные перегрузки принимают `(x1, z1, x2, z2, heightOrFactor?)` ([`LuaSyncedCtrl.cpp#L6350-L6358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6350-L6358), `VERIFIED_SOURCE`). При `mapDamage->Disabled()` все они являются no-op и возвращают `0` ([`LuaSyncedCtrl.cpp#L6375-L6378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6375-L6378), `VERIFIED_SOURCE`).

| Функция | Поведение | Источник | Статус |
|---|---|---|---|
| `Spring.LevelHeightMap(x, z, height)` / `LevelHeightMap(x1,z1,x2,z2,height)` | Устанавливает абсолютную высоту в точке/прямоугольнике; вызывает `RecalcArea` | [`LuaSyncedCtrl.cpp#L6359-L6395`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6359-L6395) | `VERIFIED_SOURCE` |
| `Spring.AdjustHeightMap(x, z, height)` / вариант с прямоугольником | Прибавляет `height` к текущей высоте; `RecalcArea` | [`LuaSyncedCtrl.cpp#L6398-L6435`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6398-L6435) | `VERIFIED_SOURCE` |
| `Spring.RevertHeightMap(x, z, origFactor)` / `(x1,z1,x2,z2,origFactor)` | Третий (или пятый) аргумент — фактически `origFactor`: `1.0` полностью возвращает оригинал; иначе смешивает `origFactor*orig + (1-origFactor)*cur` (документация ошибочно называет его `height`); `RecalcArea` | [`LuaSyncedCtrl.cpp#L6438-L6490`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6438-L6490) | `VERIFIED_SOURCE` (doc-комментарий `PARTIAL` — описывает параметр как `height`) |
| `Spring.SetHeightMapFunc(fn, ...)` | Вызывает `fn(...)` внутри транзакции `inHeightMap = true`, затем один `RecalcArea` по затронутому прямоугольнику; возвращает суммарное `absTotalHeightMapAmountChanged`; рекурсия запрещена | [`LuaSyncedCtrl.cpp#L6598-L6659`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6598-L6659) | `VERIFIED_SOURCE` |
| `Spring.AddHeightMap(x, z, height)` | Только внутри `SetHeightMapFunc`: добавляет высоту, возвращает новый `heightDiff`/изменение; вне функции — `luaL_error` | [`LuaSyncedCtrl.cpp#L6493-L6537`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6493-L6537) | `VERIFIED_SOURCE` |
| `Spring.SetHeightMap(x, z, height [, terraform])` | Только внутри `SetHeightMapFunc`: при наличии 4-го аргумента — `height = old + (h - old) * terraform`, иначе абсолютная высота; возвращает `absHeightDiff`; вне функции — ошибка | [`LuaSyncedCtrl.cpp#L6540-L6591`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6540-L6591) | `VERIFIED_SOURCE` |
| `Spring.RebuildSmoothMesh()` | Принудительно перестраивает `SmoothHeightMesh` по всей карте (обычно изменения доходят до него до 25 с) | [`LuaSyncedCtrl.cpp#L6938-L6953`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6938-L6953) | `VERIFIED_SOURCE` |
| `Spring.SetSquareBuildingMask(x, z, mask)` | Меняет 16-битную маску застройки клетки `x,z` (`0..65535`); не то же самое, что высота | [`LuaSyncedCtrl.cpp#L7263-L7288`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7263-L7288) | `VERIFIED_SOURCE` |
| `Spring.GetGroundHeight(x, z)`, `GetGroundOrigHeight(x, z)`, `GetGroundNormal(x, z [, smoothed])` | Чтение текущей/оригинальной высоты и нормали | [`LuaSyncedRead.cpp#L7854-L7870`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7854-L7870), [`LuaSyncedRead.cpp#L7905-L7918`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7905-L7918), [`LuaSyncedRead.cpp#L7921-L7940`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7921-L7940) | `VERIFIED_SOURCE` |
| `LevelOriginalHeightMap`, `AdjustOriginalHeightMap`, `RevertOriginalHeightMap`, `SetOriginalHeightMapFunc`, `SetOriginalHeightMap`, `AddOriginalHeightMap` | Меняют **оригинальную** карту высот, с которой сравнивает `CMD_RESTORE` и `GetGroundOrigHeight`; регистрируются в `LuaSyncedCtrl` | [`LuaSyncedCtrl.cpp#L341-L347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L341-L347), [`LuaSyncedCtrl.cpp#L6664-L6935`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6664-L6935) | `VERIFIED_SOURCE` |

> **Ловушка `RevertHeightMap`:** третий аргумент в документации назван `height`, но в коде это множитель `origFactor`. Если хотите вернуть точную исходную высоту в точке, вызывайте `Spring.RevertHeightMap(x, z, 1.0)`; если передать текущую высоту как число, результат будет неожиданным смешиванием ([`LuaSyncedCtrl.cpp#L6455-L6485`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6455-L6485), `VERIFIED_SOURCE`).

### Пример: плавное изменение высоты в LuaRules

```lua
-- Иллюстративно; не запускалось в движке. LuaRules, synced.
local function raiseHill(cx, cz, radius, height)
    if not Game.mapDamage then return 0 end

    local changed = Spring.SetHeightMapFunc(function()
        local step = Game.squareSize
        for z = cz - radius, cz + radius, step do
            for x = cx - radius, cx + radius, step do
                local dx, dz = x - cx, z - cz
                local dist = math.sqrt(dx * dx + dz * dz)
                if dist <= radius then
                    local falloff = math.cos((dist / radius) * math.pi * 0.5) ^ 2
                    local cur = Spring.GetGroundHeight(x, z)
                    Spring.SetHeightMap(x, z, cur + height * falloff)
                end
            end
        end
    end)

    Spring.RebuildSmoothMesh()
    return changed
end
```

Пояснения: `SetHeightMapFunc` сам вызовет `RecalcArea` по изменённому прямоугольнику; `RebuildSmoothMesh` нужен, если хотите немедленно обновить сглаженную сетку (иначе подождите до ~25 с). Не вызывайте `Spring.SetHeightMap`/`AddHeightMap` вне `SetHeightMapFunc`.

### Пример: `CMD_RESTORE` и `TerraformComplete`

```lua
-- Иллюстративно; не запускалось.
local restoreBuilderID = ... -- строитель с canRestore
local x, z, radius = 1000, 1200, 128

-- Возврат рельефа к оригиналу в радиусе (Y вычисляется движком).
Spring.GiveOrderToUnit(restoreBuilderID, CMD.RESTORE, { x, z, radius }, 0)

function TerraformComplete(unitID, unitDefID, unitTeam,
                           buildUnitID, buildUnitDefID, buildUnitTeam)
    -- Верните true, чтобы завершить/снять заказ строителя после выравнивания.
    return false
end

function AllowBuilderHoldFire(unitID, unitDefID, action)
    if action == CMD.RESTORE then
        -- Например, запретить восстановление рельефа определённым командам:
        -- return Spring.GetUnitTeam(unitID) ~= restrictedTeam
    end
    return true
end
```

`AllowBuilderHoldFire` получает `action = -1` (стройка) либо `CMD.REPAIR`/`CMD.RECLAIM`/`CMD.RESTORE`/`CMD.RESURRECT`/`CMD.CAPTURE` ([`LuaHandleSynced.cpp#L1278-L1320`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1278-L1320), `VERIFIED_SOURCE`). `TerraformComplete` возвращает `stop`; если колбэк не определён, возвращается `false` ([`LuaHandleSynced.cpp#L1428-L1455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1428-L1455), `VERIFIED_SOURCE`).

## Ограничения и производительность

| Ограничение | Детали | Статус |
|---|---|---|
| Только synced Lua | Все `*HeightMap*` и `RevertHeightMap` — в `LuaSyncedCtrl`; из `LuaUI` недоступны. Для запроса из UI отправьте сообщение в `LuaRules` (`Spring.SendLuaRulesMsg`) | `VERIFIED_SOURCE` [`LuaSyncedCtrl.cpp#L333-L347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L333-L347) |
| Нет API «выкопать яму» напрямую | Форма воронки задаётся взрывами (`craterTable`); из Lua можно менять высоты попиксельно, но без встроенной эрозии/воронки | `PARTIAL` (строится вручную в Lua) |
| Карта может запрещать деформацию | `notDeformable = true` в `mapinfo.lua` или `DisableMapDamage` в стартовом скрипте отключают и взрывы, и `levelGround`, и `CMD_RESTORE`, и Lua-функции высот | `VERIFIED_SOURCE` [`MapDamage.cpp#L18-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L35) |
| Производительность | Каждый `RecalcArea` обновляет heightmap, фичи, smooth mesh, LOS и path manager; `SetHeightMapFunc` объединяет множество правок в один `RecalcArea`, поэтому используйте его вместо тысяч одиночных `AdjustHeightMap`. `RebuildSmoothMesh` — дорогая операция по всей карте | `VERIFIED_SOURCE` [`BasicMapDamage.cpp#L228-L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L228-L252), [`LuaSyncedCtrl.cpp#L6616-L6659`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6616-L6659) |
| `CMD_RESTORE` и вода/здания | Восстановление ограничено радиусом 200; `StartRestore` не проверяет стоимость ресурсов и не вызывает `AllowUnitBuildStep`; блокировка изменения клеток под зданиями (`blockHeightChanges` при взрывах) не действует на прямое Lua-изменение высот | `VERIFIED_SOURCE` [`BuilderCAI.cpp#L1358-L1382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1358-L1382), [`Builder.cpp#L682-L712`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L682-L712) |

## Связанные разделы

- [index.md](index.md) — общий пайплайн строительства и `Allow*` call-in'ы.
- [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md) — формат карты, `SmoothHeightMesh`, `mapinfo.lua`.
- [../maps/mapinfo.md](../maps/mapinfo.md) — `notDeformable`, `hardness`, terrain types.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — `CMD.RESTORE`, `AllowBuilderHoldFire`, `SetHeightMapFunc`.
- [examples.md](examples.md) — практические примеры раздела.
