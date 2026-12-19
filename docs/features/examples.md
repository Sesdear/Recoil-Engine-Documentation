# Примеры фич

**Статус:** `VERIFIED_SOURCE` в части имён полей/API; **примеры не запускались в движке**. Полный список входных ключей — в [featuredefs.md](featuredefs.md), сгенерированная таблица Lua-полей — [`../definitions/featuredefs/reference.md`](../definitions/featuredefs/reference.md).

## 1. Дерево (модель) и обломок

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

## 2. Цепочка обломков юнита

`UnitDef.corpse = "tank_wreck"`, `features/tank_wreck.lua`:

```lua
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

При `Killed` → `1` создаётся `tank_wreck` (`resurrectProgress`, `udef` = юнит); `Killed` → `2` — сразу `tank_wreck_dead` (с `resurrectable=1` тоже можно возродить в исходный юнит); `Killed` → `3` — цепочка оборвалась, обломка нет. Если у `tank_wreck` `resurrectable = -1`, а `tank_wreck_dead.resurrectable = 0`, то `Killed` → `2` создаст `tank_scrap` без возможности ресёрректа (`udef=nullptr`).

## 3. Гаджет: пометить все созданные фичи и логировать урон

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

## 5. Ресёррект-кастом: разрешить только своим

```lua
function gadget:AllowFeatureBuildStep(builderID, builderTeam, featureID, featureDefID, part)
    -- вызовите Spring.GetFeatureResurrect(featureID), если нужно проверить, что это ресёррект
    return true
end
```

## См. также

- [FeatureDefs: guide](../definitions/featuredefs/index.md) · [Справочник](../definitions/featuredefs/reference.md) · [Wrecks](wrecks.md) · [Reclaim/resurrect](reclaim-resurrect.md) · [Юниты: примеры](../units/examples.md)
