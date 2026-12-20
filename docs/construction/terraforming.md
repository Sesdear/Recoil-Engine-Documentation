# Терраформинг и деформация рельефа

Страница объясняет, как в Recoil Engine `2026.11.11` меняется рельеф: когда включена деформация (взрывы, выравнивание площадки под здание, `CMD_RESTORE`), какие Lua-функции высотной карты доступны синхронизированному коду и каких ошибок избегать. Практические инструкции и примеры идут первыми, формулы кратеров, внутренние классы и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Описаны нативная деформация рельефа взрывами (`IMapDamage`/`CBasicMapDamage`), выравнивание площадки под здание (`levelGround`), `CMD_RESTORE`, а также синхронизированные Lua-функции высотной карты. Обзор формата карты и `SmoothHeightMesh` — в [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md).

## Когда деформация включена

`IMapDamage::InitMapDamage` выбирает реализацию при инициализации игры ([`rts/Map/MapDamage.cpp#L18-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L35), `VERIFIED_SOURCE`):

- если `mapinfo.lua` содержит `notDeformable = true` ([`MapInfo.cpp#L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L99), `VERIFIED_SOURCE`), используется `CDummyMapDamage`;
- если в стартовом скрипте/ModOptions включён `DisableMapDamage = 1` ([`GameSetup.cpp#L638`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L638), `VERIFIED_SOURCE`), также используется `CDummyMapDamage`;
- иначе — `CBasicMapDamage`.

`mapDamage->Disabled()` проверяется во всех точках изменения рельефа. В Lua состояние доступно как `Game.mapDamage` (bool) и `Game.mapHardness` ([`LuaConstGame.cpp#L84-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L84-L85), [`LuaConstGame.cpp#L107-L108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L107-L108), `VERIFIED_SOURCE`). **Важно:** `Game.mapDamage` — это включённость деформации рельефа, а не «туман войны» (см. [../game-mechanics/visibility-fog-of-war-los-radar-sonar.md](../game-mechanics/visibility-fog-of-war-los-radar-sonar.md)).

При `CDummyMapDamage`:

- `Spring.LevelHeightMap`/`AdjustHeightMap`/`RevertHeightMap`/`SetHeightMapFunc` и родственные функции возвращают `0` и ничего не меняют ([`LuaSyncedCtrl.cpp#L6375-L6380`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6375-L6380), [`LuaSyncedCtrl.cpp#L6415-L6420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6415-L6420), [`LuaSyncedCtrl.cpp#L6616-L6621`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6616-L6621), `VERIFIED_SOURCE`);
- строители не выравнивают площадку и не могут выполнять `CMD.RESTORE` (см. ниже).

## Практическое использование

### Изменение высот из `LuaRules`

Все функции высотной карты находятся в `LuaSyncedCtrl` — доступны из `LuaRules`/`LuaGaia` (`rules.synced`/`gaia.synced`), фиксированные координаты — **в worldspace** (`Game.mapSizeX/Z`), с шагом `Game.squareSize`; прямоугольные перегрузки принимают `(x1, z1, x2, z2, heightOrFactor?)` ([`LuaSyncedCtrl.cpp#L6350-L6358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6350-L6358), `VERIFIED_SOURCE`). При `mapDamage->Disabled()` все они являются no-op и возвращают `0` ([`LuaSyncedCtrl.cpp#L6375-L6378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6375-L6378), `VERIFIED_SOURCE`).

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

### Выравнивание площадки под здание (`levelGround`)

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

### `CMD_RESTORE`: восстановление исходного рельефа

- Строитель может выполнять `CMD_RESTORE`, если `canRestore = canRestore(default builder) && terraformSpeed > 0` ([`UnitDef.cpp#L389-L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L389-L391), `VERIFIED_SOURCE`); команда `CMD_RESTORE = 110` ([`Command.h#L43-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L43-L45), `VERIFIED_SOURCE`).
- `CBuilderCAI::ExecuteRestore` принимает `x, z, radius` (не 3D-позицию с центром по Y: высота берётся `CGround::GetHeightReal(x,z)`), ограничивает `radius <= 200`, подводит строителя в `MoveInBuildRange(pos, radius * 0.7)` и вызывает `StartRestore` ([`BuilderCAI.cpp#L1358-L1382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1358-L1382), `VERIFIED_SOURCE`).
- `StartRestore` считает `myTerraformLeft` как сумму `|orgHeightMap - curHeightMap|` по квадрату радиуса ([`Builder.cpp#L682-L712`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L682-L712), `VERIFIED_SOURCE`).
- `UpdateTerraform` в режиме `Terraform_Restore` каждый кадр тянет клетки к оригинальной высоте: `height += (orig - cur) * terraformScale`, затем вызывает `SmoothBorders` и останавливается при `myTerraformLeft <= 0` ([`Builder.cpp#L240-L270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L240-L270), `VERIFIED_SOURCE`).
- `CMD_RESTORE` **не расходует металл/энергию** и не проверяет `Allow*` колбэки — это видно из `StartRestore`/`UpdateTerraform` ([`Builder.cpp#L146-L270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L270), `VERIFIED_SOURCE`). `AllowBuilderHoldFire` вызывается (`TempHoldFire(CMD_RESTORE)`), но может быть отклонён Lua.

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `mapinfo.notDeformable` | bool | `false` | Запрещает деформацию рельефа на карте | `notDeformable = true` |
| `DisableMapDamage` (стартовый скрипт/ModOptions) | int/bool | `0` | Отключает деформацию | `DisableMapDamage = 1` |
| `Game.mapDamage` | bool | — | Включена ли деформация (только чтение) | `if Game.mapDamage then ... end` |
| `Game.mapHardness` | number | из `mapinfo.hardness` | Жёсткость грунта | `Game.mapHardness` |
| `levelGround` | bool | `true` (в UnitDef-файле) | Выравнивать грунт под зданием при постройке | `levelGround = true` |
| `canRestore` | bool | `builder && terraformSpeed > 0` | Разрешает `CMD_RESTORE` | `canRestore = true` |
| `terraformSpeed` | number | `buildSpeed` (`workerTime`) | Скорость терраформинга/восстановления | `terraformSpeed = 50` |
| `craterMult` | number | `1.0` (fallback `impulseFactor`) | Множитель силы кратера; `<= 0` отключает деформацию | `craterMult = 1.0` |
| `craterBoost` | number | `0.0` | Плоская добавка к силе кратера | `craterBoost = 0.5` |
| `craterAreaOfEffect` | number | fallback `areaOfEffect`, затем `8.0` | Диаметр зоны деформации (масштабируется `0.5`) | `craterAreaOfEffect = 64` |
| `SetHeightMap(x, z, height [, terraform])` | number | — | Абсолютная высота или смешивание с коэффициентом `terraform` | `SetHeightMap(x, z, h, 0.5)` |
| `RevertHeightMap(x, z, origFactor)` | number | — | `origFactor = 1.0` возвращает оригинал | `RevertHeightMap(x, z, 1.0)` |
| `CMD.RESTORE` параметры | number | — | `x, z, radius` (не 3D-координаты); `radius <= 200` | `{ x, z, 128 }` |

## Проверка в игре

1. Запустите карту с `Game.mapDamage == true` (не `notDeformable`) и локальный матч с читами.
2. Вызовите из synced-гаджета `SetHeightMapFunc` с небольшим изменением высоты в известной точке или создайте взрыв с `craterMult > 0`.
3. Проверьте `Spring.GetGroundHeight(x, z)` и `Spring.GetGroundOrigHeight(x, z)` до/после; для `SetHeightMapFunc` возвращаемое значение `changed` должно быть больше нуля.
4. Постройте здание с `levelGround = true` на неровном месте и проверьте, что площадка выровнялась; при `TerraformComplete` возврат `true` должен остановить строителя после завершения.
5. Выдайте `CMD.RESTORE` строителю с `canRestore = true` в форме `{ x, z, radius }`; проверьте возврат высот к `GetGroundOrigHeight` и что ресурсы не списались.
6. На карте с `notDeformable = true` убедитесь, что все операции возвращают `0`, а `Game.mapDamage == false`.

## Типичные ошибки и ограничения

| Симптом / ограничение | Причина или что проверить | Как проверить и исправить |
|---|---|---|
| `SetHeightMap`/`AddHeightMap` бросают ошибку | Вызываются вне `SetHeightMapFunc` | Оберните изменения в `Spring.SetHeightMapFunc(function() ... end)` |
| `RevertHeightMap(x, z, currentHeight)` даёт странный результат | Третий аргумент — `origFactor`, а не высота | Для полного возврата оригинала передавайте `1.0`; для смешивания — долю `0..1` |
| Высоты не меняются, все функции возвращают `0` | Карта `notDeformable = true` или `DisableMapDamage = 1` → `CDummyMapDamage` | Проверьте `Game.mapDamage` и `mapinfo.lua` |
| Здание не выравнивает площадку | `levelGround = false`, карта недеформируемая или здание плавающее/воздушное/мобильное | Проверьте `UnitDef.levelGround`, `Game.mapDamage` и тип здания |
| `CMD.RESTORE` не выполняется | Нет `canRestore`/`terraformSpeed > 0`, радиус > 200 или карта недеформируемая | Проверьте флаги строителя и параметры команды `{x, z, radius}` |
| Терраформинг вызывает лаги | Каждый `RecalcArea` обновляет heightmap, фичи, smooth mesh, LOS и path manager | Батчите правки в `SetHeightMapFunc`; не вызывайте `RebuildSmoothMesh` часто; уменьшайте площадь |
| Нужно выкопать яму напрямую | Нет встроенного API воронки/эрозии: форма кратера задаётся взрывами (`craterTable`) | Меняйте высоты попиксельно в `SetHeightMapFunc`; это `PARTIAL`, реализуется вручную |
| Вызов высотных функций из LuaUI не работает | Все `*HeightMap*` и `RevertHeightMap` находятся в `LuaSyncedCtrl` | Отправьте сообщение из UI в `LuaRules` через `Spring.SendLuaRulesMsg` |
| `blockHeightChanges` не защищает клетки от Lua-изменения высот | Блокировка действует для взрывов/деформации, но не для прямого Lua-изменения | Проверяйте зоны застройки в своём коде перед изменением высот |
| `CMD_RESTORE` не вызывает `AllowUnitBuildStep` и не тратит ресурсы | Это особенность `StartRestore`/`UpdateTerraform` | Учитывайте при балансе; для ограничения используйте `AllowBuilderHoldFire`/собственную логику |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Деформация от взрывов.** В `CGameHelper::Explosion` взрыв деформирует рельеф при условиях: `altitude = pos.y - CGround::GetHeightReal(pos.x, pos.z)`, `craterAOE = max(1, params.craterAreaOfEffect)`, `altitude >= -1`, `params.damageGround`, `!mapDamage->Disabled()`, `craterAOE > altitude`, `damages.craterMult > 0` ([`GameHelper.cpp#L263-L265`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L263-L265), [`GameHelper.cpp#L304-L318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L304-L318), `VERIFIED_SOURCE`):

    ```text
    craterDepth    = defaultDamage * (1 - altitude / craterAOE)
    damageDepth    = min(craterAOE * 10, craterDepth)
    craterStrength = (damageDepth + craterBoost) * craterMult
    craterRadius   = craterAOE - altitude
    mapDamage->Explosion(pos, craterStrength, craterRadius, maxGroundDeformation)
    ```

    Поля `WeaponDef` ([`WeaponDef.cpp#L93-L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L93-L97), `VERIFIED_SOURCE`): `craterMult` → `damages.craterMult` (default `1.0`, fallback `impulseFactor`); `craterBoost` → `damages.craterBoost` (default `0.0`); `craterAreaOfEffect` → `params.craterAreaOfEffect` (fallback `areaOfEffect`, затем `8.0`, масштабируется `0.5`).

    **`CBasicMapDamage::Explosion`** ([`BasicMapDamage.cpp#L87-L193`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L87-L193), `VERIFIED_SOURCE`): изменения с `strength < 10` или `radius < 8` игнорируются; изменение ставится в очередь `explosionUpdateQueue` и применяется в `Update` за `EXPLOSION_LIFETIME = 10` кадров ([`BasicMapDamage.h#L64-L68`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.h#L64-L68)); форма кратера — таблица `craterTable[201]` («сомбреро»), построенная в `Init` ([`BasicMapDamage.cpp#L21-L33`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L21-L33)); жёсткость делит результат `explDif *= avgInvHardness` с `rawHardness = mapHardness * max(0.001, terrainTypes[tti].hardness)` и взвешенным средним 3×3 ([`BasicMapDamage.cpp#L63-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L63-L69), [`BasicMapDamage.cpp#L136-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L136-L155)); клетки зданий с `blockHeightChanges` не деформируются напрямую, а сами здания с этим флагом поднимаются/опускаются вслед за средним изменением ([`BasicMapDamage.cpp#L117-L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L117-L128), [`BasicMapDamage.cpp#L173-L226`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L173-L226)); повторное углубление ослабляется делителем `(|prevDif| / EXPLOSION_LIFETIME) + 1` ([`BasicMapDamage.cpp#L156-L169`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L156-L169)); после области `RecalcArea` обновляет heightmap, фичи (`featureHandler.TerrainChanged`), `SmoothHeightMesh`, LOS-heightmap и путь (`pathManager->TerrainChange`) ([`BasicMapDamage.cpp#L228-L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L228-L252)).

    **Быстрая проверка глубины кратера в Lua** (иллюстративно):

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

    **Терраформинг и ограничения.** `CBuilder::UpdateTerraform` двигает клетки к `buildee->pos.y` с `terraformScale = min(1, (terraformSpeed + terraformHelp) / terraformLeft)` и сглаживает `SmoothBorders` на `TERRA_SMOOTHING_RADIUS`; `curBuildee->AddBuildPower(this, 0.0f)` защищает нанофрейм от decay ([`Builder.cpp#L146-L239`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L239), `VERIFIED_SOURCE`). `CMD_RESTORE` ограничен радиусом `200` и не вызывает `AllowUnitBuildStep`; прямое Lua-изменение высот обходит `blockHeightChanges`. `SetHeightMapFunc` объединяет правки в один `RecalcArea` ([`LuaSyncedCtrl.cpp#L6616-L6659`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6616-L6659), `VERIFIED_SOURCE`), а `RebuildSmoothMesh` — дорогая операция по всей карте.

??? info "Источники и проверка достоверности"

    - Включение деформации: [`MapDamage.cpp#L18-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapDamage.cpp#L18-L35), [`MapInfo.cpp#L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L99), [`GameSetup.cpp#L638`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L638), [`LuaConstGame.cpp#L84-L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L84-L85).
    - Кратеры и `CBasicMapDamage`: [`GameHelper.cpp#L263-L318`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L263-L318), [`WeaponDef.cpp#L93-L97`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L93-L97), [`BasicMapDamage.cpp#L21-L252`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.cpp#L21-L252), [`BasicMapDamage.h#L64-L68`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/BasicMapDamage.h#L64-L68).
    - Строители/терраформинг: [`UnitDef.cpp#L254`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L254), [`UnitDef.cpp#L389-L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L389-L391), [`UnitDef.cpp#L704`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L704), [`Builder.cpp#L146-L270`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L146-L270), [`Builder.cpp#L682-L913`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L682-L913), [`BuilderCAI.cpp#L1358-L1382`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/BuilderCAI.cpp#L1358-L1382).
    - Lua API и call-in'ы: [`LuaSyncedCtrl.cpp#L333-L347`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L333-L347), [`LuaSyncedCtrl.cpp#L6350-L6953`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L6350-L6953), [`LuaSyncedCtrl.cpp#L7263-L7288`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7263-L7288), [`LuaSyncedRead.cpp#L7854-L7940`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L7854-L7940), [`LuaHandleSynced.cpp#L1278-L1455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L1278-L1455).
    - `VERIFIED_SOURCE`: формулы, условия, API и ограничения подтверждены по pinned-исходникам; `PARTIAL`: примеры `raiseHill`, `CMD.RESTORE` и быстрая проверка кратера иллюстративные и в движке не запускались.

## Связанные материалы

- [index.md](index.md) — создание строителя и фабрики.
- [../maps/heightmap-terrain.md](../maps/heightmap-terrain.md) — формат карты, `SmoothHeightMesh`, `mapinfo.lua`.
- [../maps/mapinfo.md](../maps/mapinfo.md) — `notDeformable`, `hardness`, terrain types.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — `CMD.RESTORE`, `AllowBuilderHoldFire`, `SetHeightMapFunc`.
- [examples.md](examples.md) — практические примеры раздела.

## Следующий шаг

[Примеры строительства →](examples.md)
