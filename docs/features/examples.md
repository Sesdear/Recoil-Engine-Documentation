# Примеры фич

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` в части имён полей/API; **примеры не запускались в движке**. Полный список входных ключей — в [featuredefs.md](featuredefs.md), сгенерированная таблица Lua-полей — [`../definitions/featuredefs/reference.md`](../definitions/featuredefs/reference.md).

Страница содержит готовые заготовки для типовых задач: камень с реклеймом, цепочка обломков танка, гаджет-монитор фич, создание и изменение фичи из Lua и фильтр шагов ресёрректа. Практический пошаговый пример с `starter_rock` из `rts-starter` — в [Features: как создать объект окружения](index.md).

## 1. Камень (модель, реклейм)

```lua
-- features/rock.lua (иллюстративно; возвращает таблицу defs)
return {
    rock_big = {
        description  = "Big rock",
        object       = "rock_big.s3o",
        blocking     = true,
        flammable    = false,
        indestructible = false,
        reclaimable  = true,
        autoreclaimable = true,
        metal        = 15,
        energy       = 0,
        health       = 250,
        reclaimTime  = 20,
        footprintX   = 2,
        footprintZ   = 2,
        mass         = 200,
        upright      = true,
        customParams = { kind = "rock" },
    },
}
```

Модель `rock_big.s3o` должна лежать в `objects3d/`. При `reclaimable = true` строитель сможет получить `metal = 15`; `reclaimTime = 20` задаёт время полного реклейма при мощности 1. Для готового ассета из шаблона используйте `object = "starter_rock.s3o"` и имя `starter_rock` (см. `examples/templates/rts-starter/gamedata/featuredefs.lua`).

## 2. Цепочка обломков юнита

`UnitDef.corpse = "tank_wreck"`, `features/tank_wreck.lua`:

```lua
-- features/tank_wreck.lua (иллюстративно)
return {
    tank_wreck = {
        description  = "Tank wreck",
        object       = "tank_wreck.s3o",
        blocking     = false,
        reclaimable  = true,
        destructable = true,
        resurrectable = 1,            -- можно ресёрректить даже после перехода по цепочке
        metal        = 80,
        energy       = 0,
        health       = 600,
        reclaimTime  = 40,
        smokeTime    = 300,
        footprintX   = 2,
        footprintZ   = 2,
        mass         = 400,
        featureDead  = "tank_wreck_dead",
        customParams = { kind = "wreck" },
    },
    tank_wreck_dead = {
        description  = "Tank scrap",
        object       = "tank_scrap.s3o",
        blocking     = false,
        reclaimable  = true,
        destructable = true,
        resurrectable = 1,
        metal        = 20,
        health       = 100,
        reclaimTime  = 10,
        footprintX   = 2,
        footprintZ   = 2,
        mass         = 100,
        customParams = { kind = "scrap" },
    },
}
```

Как это работает:

- `Killed` → `1` создаёт `tank_wreck` (`resurrectProgress`, `udef` = юнит);
- `Killed` → `2` — сразу `tank_wreck_dead` (с `resurrectable = 1` тоже можно возродить в исходный юнит);
- `Killed` → `3` — цепочка оборвалась, обломка нет;
- если у `tank_wreck` `resurrectable = -1`, а `tank_wreck_dead.resurrectable = 0`, то `Killed` → `2` создаст `tank_scrap` без возможности ресёрректа (`udef = nullptr`).

## 3. Гаджет: пометить созданные фичи и логировать урон

```lua
-- gadgets/feature_monitor.lua (иллюстративно)
function gadget:FeatureCreated(featureID, allyTeamID)
    local fdID = Spring.GetFeatureDefID(featureID)
    local fd = FeatureDefs[fdID]
    if fd and fd.customParams and fd.customParams.kind == "wreck" then
        Spring.SetFeatureRulesParam(featureID, "wreck", 1)
    end
end

function gadget:FeatureDamaged(featureID, featureDefID, featureTeam, damage,
                               weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
    -- пример: ослаблять урон по камням в 2 раза (но реальный урон уже применён;
    -- для изменения используйте FeaturePreDamaged)
end

function gadget:FeaturePreDamaged(featureID, featureDefID, featureTeam, damage,
                                  weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
    local fd = FeatureDefs[featureDefID]
    if fd and fd.customParams and fd.customParams.kind == "rock" then
        return damage * 0.5, 1.0
    end
    return damage, 1.0
end
```

`FeatureDamaged` вызывается после применения урона — изменить урон там нельзя. `FeaturePreDamaged` вызывается до применения и возвращает `newDamage, impulseMult`; возврат `true` вместо чисел полностью отменяет обработку урона движком.

## 4. Lua: создать фичу, изменить её и уничтожить

```lua
-- synced gadget (иллюстративно)
local fid = Spring.CreateFeature("rock_big", 1200, 50, 1200, 0, Spring.GetMyTeamID())
if fid then
    Spring.SetFeatureHealth(fid, 100)
    Spring.SetFeatureResources(fid, 10, 0, 10, 1.0, 15, 0)
    Spring.SetFeatureReclaimable(fid, false)
    Spring.SetFeatureFireTime(fid, 2.0)   -- загорится на 2 секунды, затем DestroyFeature
    -- Spring.DestroyFeature(fid)
end
```

`Spring.SetFeatureResources(fid, metal, energy, reclaimTime, reclaimLeft, defMetal, defEnergy)` задаёт текущие ресурсы, время реклейма, долю `reclaimLeft` и предельные значения; `SetFeatureFireTime(fid, 2.0)` запускает таймер огня в секундах, по истечении которого фича удаляется (визуал огня `CFireProjectile` в `2026.11.11` не создаётся — см. [feature-lifecycle.md](feature-lifecycle.md)).

## 5. Ресёррект-кастом: разрешить только своим

```lua
function gadget:AllowFeatureBuildStep(builderID, builderTeam, featureID, featureDefID, part)
    -- вызовите Spring.GetFeatureResurrect(featureID), если нужно проверить, что это ресёррект
    return true
end
```

`AllowFeatureBuildStep` вызывается на каждый шаг ремонта/реклейма/ресёрректа; `part` положителен для ремонта/ресёрректа и отрицателен для реклейма. Верните `false`, чтобы запретить шаг; чтобы разрешить ресёррект только своей команде, сравните команду строителя с нужной и верните `false` для остальных.

## Как проверить

1. Спавньте фичу из synced-гаджета (`Spring.CreateFeature(...)`), как в примере 4, или загрузите карту с фичей.
2. Проверьте лог: гаджет `feature_monitor` должен получить `FeatureCreated`, а при уроне — `FeatureDamaged`/`FeaturePreDamaged`.
3. Проверьте ресурсы и здоровье через `Spring.GetFeatureResources(fid)`, `Spring.GetFeatureHealth(fid)`, `Spring.GetFeatureDefID(fid)`.
4. Для обломков проверьте `Killed` → возврат `1`/`2` и появление соответствующих `FeatureDef`; `Spring.CreateUnitWreck(unitID)` создаёт обломок вручную.
5. Для ресёрректа используйте `Spring.SetFeatureResurrect(fid, "tank", "south", 0)` и строителя с `canResurrect = true`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `rock_big` не появляется | Нет `features/rock.lua` в загрузке (игра переопределила `gamedata/featuredefs.lua`) или модели `rock_big.s3o` нет в `objects3d/` | Проверить `FeatureDefs` и лог `couldn't load model` |
| `FeaturePreDamaged` не ослабляет урон | Возвращён `true` или не числа; либо урон уже применён в `FeatureDamaged` | Возвращать `damage * 0.5, 1.0`; `FeatureDamaged` только для логирования |
| `Spring.SetFeatureHealth(fid, 100)` не удаляет фичу | `SetFeatureHealth` не уничтожает фичу без 3-го аргумента `true` | Вызвать `SetFeatureHealth(fid, 0, true)` или `DestroyFeature(fid)` |
| `SetFeatureResources` не меняет `defMetal`/`defEnergy` | Переданы не все аргументы или значения меньше 0 | Указывать `defMetal`/`defEnergy` 6-м и 7-м аргументами (клампятся снизу в 0) |
| Обломок не создаётся после смерти | У `UnitDef` нет `corpse` или `FeatureDef` отсутствует; `Killed` не вернул число | Проверить `UnitDef.corpse` и `Killed`; см. [wrecks.md](wrecks.md) |
| Ресёррект разрешён всем | Хук `AllowFeatureBuildStep` всегда возвращает `true` | Добавить проверку команды/юнита и вернуть `false` для запрещённых |

## Связанные материалы

- [Features: как создать объект окружения](index.md) · [FeatureDef: ключи и Lua-прокси](featuredefs.md) · [Жизненный цикл фичи](feature-lifecycle.md)
- [Обломки](wrecks.md) · [Реклейм и ресёррект](reclaim-resurrect.md) · [Фичи на карте](map-features.md)
- [Сгенерированный справочник FeatureDefs](../definitions/featuredefs/reference.md) · [Юниты: примеры](../units/examples.md)

## Следующий шаг

Переходите к [Определениям](../definitions/index.md), чтобы увидеть все сгенерированные справочники `*Def`.
