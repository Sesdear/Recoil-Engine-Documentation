# Примеры для юнитов

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` в части имён полей и API (сверено с `UnitDef.cpp`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`). **Примеры не запускались в движке.** Полный перечень полей — [`../definitions/unitdefs/reference.md`](../definitions/unitdefs/reference.md) и `inventory/unitdefs.json`.

Страница содержит готовые шаблоны `UnitDef`/`WeaponDef` и синхронизированных гаджетов для типовых задач: описание юнита, создание, чтение состояния, обработка урона. Для первого пошагового юнита см. [урок 02](../tutorials/02-first-unit.md) и [проект 03-first-unit](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/README.md); для полного каркаса — [`examples/templates/rts-starter`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md) и [`minimal-game`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md).

## 1. Структура файлов определений

`gamedata/unitdefs.lua` читает `units/*.fbi` и `units/*.lua` (`unitdefs.lua#L51`). Файл `units/*.lua` должен вернуть таблицу `{ [unitName] = unitDefTable }`; `units/*.fbi` — TDF-секцию `[UNITINFO]` (см. `parse_fbi.lua`). `units/*.lua` перекрывает FBI с тем же именем. Оружие описывается отдельно в `weapons/*.lua` (или `weapons/*.tdf`) и ссылается из `UnitDef.weapons` по имени ключа.

```lua
-- units/my_unit.lua — пример структуры; ключи — как в UnitDef.cpp
return {
    my_unit = {
        name        = "My Unit",        -- отображаемое имя (humanName), если не задан humanName
        humanName   = "My Unit",
        description = "Пример юнита",
        objectName  = "my_unit.s3o",    -- файл в objects3d/
        script      = "my_unit.lua",    -- Lua unit script в scripts/ (загружается gadget unit_script.lua)
        buildPic    = "my_unit.png",

        -- экономика/живучесть
        metalCost   = 100,
        energyCost  = 50,
        buildTime   = 10,
        health      = 500,
        mass        = 150,

        -- движение (movementClass — имя MoveDef из gamedata/moveinfo.tdf)
        movementClass = "KBot1",
        canMove     = true,
        speed       = 40,               -- elmo/s
        rSpeed      = 20,               -- elmo/s (0 = без заднего хода)
        maxAcc      = 0.25,             -- elmo/frame^2
        maxDec      = 0.25,
        turnRate    = 2500,             -- 1/65536 полного оборота в кадр
        footprintX  = 1,
        footprintZ  = 1,

        -- оружие: строка или таблица с name + опциями UnitDefWeapon
        weapons = {
            [1] = { name = "my_unit_gun", maxAngleDif = 180, mainDir = { 0, 0, 1 } },
        },

        customParams = { role = "example", tier = "1" },
    },
}
```

Модель обязательна: `gamedata/unitdefs.lua` удаляет определение, если нет `objectName`/`objectname` или файла `objects3d/<object>` (`VERIFIED_SOURCE`). Регистр ключей `LuaParser` не важен, но в примерах используется единый camelCase.

```lua
-- weapons/my_unit_gun.lua — отдельный файл оружия (иллюстративно; не запускалось)
return {
    my_unit_gun = {
        name        = "My Unit Gun",
        weaponType  = "LaserCannon",
        turret      = true,
        range       = 300,
        weaponVelocity = 500,
        reloadTime  = 1.5,
        damage      = { default = 35, heavy = 25, light = 50 },
        areaOfEffect = 8,
        rgbColor    = { 1.0, 0.3, 0.1 },
    },
}
```

Важно: в `UnitDef.weapons` элемент — либо строка `"weaponName"`, либо таблица с ключом **`name = "weaponName"`**; поля `UnitDefWeapon`: `slaveTo`, `maxAngleDif`, `mainDir`, `badTargetCategory`, `onlyTargetCategory`, `fastAutoRetargeting`, `fastQueryPointUpdate`, `accurateLeading`, `weaponAimAdjustPriority`, `burstControlWhenOutOfArc` (см. `UnitDef.cpp#L26-L59`, [`UnitDef.cpp#L756`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L756)). Категории в `badTargetCategory`/`onlyTargetCategory` — строка имён, разделённых пробелами (`CCategoryHandler::GetCategories`). `turret` — тег **WeaponDef**, а не `UnitDefWeapon`. В Lua `UnitDefs[id].weapons[i]` возвращает уже готовую таблицу с `weaponDef, slavedTo, maxAngleDif, mainDirX/Y/Z, badTargets, onlyTargets` — эти `badTargets`/`onlyTargets` не являются входными ключами.

## 2. Создание и приказ из синхронизированного гаджета

API: `Spring.CreateUnit(unitDef, x, y, z, facing, teamID?, build?, flattenGround?, unitID?, builderID?)`, `Spring.GiveOrderToUnit(unitID, cmd, params?, options?, timeout?)`, `Spring.DestroyUnit(unitID, ...)`.

```lua
-- gadgets/spawner.lua (иллюстративно, не запускалось)
function gadget:GameStart()
    local unitID = Spring.CreateUnit("my_unit", 1000, 100, 1000, 0, 0, false, true)
    if unitID then
        -- Move: params = {x, y, z, radius?}
        Spring.GiveOrderToUnit(unitID, CMD.MOVE, { 1400, 100, 1200 }, CMD.OPT_SHIFT)
        -- Attack ground: params = {x, y, z}
        Spring.GiveOrderToUnit(unitID, CMD.ATTACK, { 1600, 100, 1300 }, 0)
    end
end
```

`facing`: 0 = south, 1 = east, 2 = north, 3 = west (`Spring.CreateUnit` → `UnitLoadParams.facing`; в Lua используйте числа 0..3 или строки `"south"`,`"east"`,`"north"`,`"west"` через `LuaUtils::ParseFacing`). `teamID` по умолчанию — команда контекста (`CtrlTeam`). `Spring.CreateUnit` доступна только в synced-контексте (`LuaRules`/`LuaGaia` synced).

## 3. Чтение состояния и безопасная работа с ID

```lua
-- Иллюстративно; проверяйте валидность unitID после DestroyUnit/UnitDestroyed.
function gadget:UnitCreated(unitID, unitDefID, teamID, builderID)
    local ud = UnitDefs[unitDefID]
    Spring.Echo("created", unitID, ud.name, "by", builderID)
end

function gadget:UnitDamaged(unitID, unitDefID, team, damage, paralyzer, weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
    local health, maxHealth, paralyze, capture, build = Spring.GetUnitHealth(unitID)
    if health and health / maxHealth < 0.25 then
        -- пример: ускорить перезарядку на 20% (weaponNum 1..n!)
        Spring.SetUnitWeaponState(unitID, 1, "reloadTime", 1.0)
    end
end
```

Помните: `weaponNum` в Lua API 1-based (`LUA_WEAPON_BASE_INDEX = 1`, `LuaConfig.h`); индексы юнитов могут переиспользоваться, поэтому не храните `unitID` дольше, чем живёт юнит, без подписки на `UnitDestroyed`.

## 4. Гаджет-обработчик `UnitPreDamaged`

```lua
-- Возвращает newDamage, impulseMult (оба числа).
function gadget:UnitPreDamaged(unitID, unitDefID, unitTeam, damage, paralyzer,
                                weaponDefID, projectileID, attackerID, attackerDefID, attackerTeam)
    if paralyzer then
        return damage * 1.25, 1.0   -- усиление парализации на 25%
    end
    if weaponDefID < 0 then         -- урон не от оружия (коллизии/скрипт)
        return damage, 1.0
    end
    local wd = WeaponDefs[weaponDefID]
    if wd and wd.customParams then
        -- пример: тег `antiShieldBonus` не движковый, а custom
        local bonus = tonumber(wd.customParams.antiShieldBonus) or 1.0
        return damage * bonus, 1.0
    end
    return damage, 1.0
end
```

## 5. Мини-сценарий: выбрать созданного юнита и добавить в группу (UI)

`Spring.CreateUnit` недоступна в unsynced-контексте (LuaUI), поэтому создание делаем в synced-гаджете (пример из раздела 2 или `Spring.CreateUnit` на старте), а выбор и группу — в unsynced-виджете по уже существующему юниту.

```lua
-- Unsynced-виджет: находит первый юнит my_unit и добавляет его в группу 3.
function widget:Initialize()
    for _, uid in ipairs(Spring.GetAllUnits()) do
        local defID = Spring.GetUnitDefID(uid)
        if defID and UnitDefs[defID].name == "my_unit" then
            Spring.SelectUnit(uid)          -- unsynced selection API
            Spring.SetUnitGroup(uid, 3)     -- группа должна существовать в вашей команде
            break
        end
    end
end
```

Проверка: в интерфейсе выделен созданный юнит; клавиша группы 3 выделяет его повторно. Если группа не назначается, проверьте, что группа существует в `uiGroupHandlers[myTeam]` и юнит принадлежит вашей команде. Для обмена событиями synced → unsynced см. [../lua/synced-vs-unsynced.md](../lua/synced-vs-unsynced.md).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Spring.CreateUnit` вызывается из LuaUI/виджета | Функция только synced | Перенесите создание в `LuaRules/Gadgets`; передайте `unitID` в UI через `SendToUnsynced` |
| `UnitDefs[id].weapons[i].turret` не работает | `turret` — тег `WeaponDef`, а не `UnitDefWeapon` | Перенесите `turret = true` в `weapons/<name>.lua` |
| `badTargetCategory`/`onlyTargetCategory` не фильтруют | Указаны как таблица или с запятыми вместо строки | Используйте строку имён через пробел; в Lua-прокси это `onlyTargets`/`badTargets` |
| `weaponNum = 0` не действует | Индексация оружий в Lua 1-based | Передавайте `1..n` |
| Ошибка Lua при `WeaponDefs[weaponDefID]` | Отрицательный `weaponDefID` для не-оружийного урона | Проверяйте `weaponDefID < 0` или используйте `if WeaponDefs[weaponDefID] then` |
| Пример «my_unit» не найден в игре | Нет модели `objects3d/my_unit.s3o` или не создан `weapons/my_unit_gun.lua` | Замените имена на существующие из `rts-starter` (например, `starter_tank.s3o`, `aurora_cannon`) |
| Сохранённый `unitID` указывает на другой юнит | Слот ID переиспользован после смерти | Удаляйте ID из своих таблиц по `UnitDestroyed` |

## Технические подробности

??? info "Источники и проверка достоверности"
    - [Определения UnitDef](../definitions/unitdefs/index.md) · [Справочник полей](../definitions/unitdefs/reference.md) · [Загрузчик `unitdefs.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L51)
    - [Оружие: примеры](../weapons/examples.md) · [Анимации: примеры](../animations/examples.md) · [Фичи: примеры](../features/examples.md)
    - [Lua: synced vs unsynced](../lua/synced-vs-unsynced.md) · [Создать юнит (cookbook)](../cookbook/create-unit.md)
    - Учебные проекты: [03-first-unit](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/03-first-unit/README.md) (headless `VERIFIED_RUNTIME` для загрузки и спавна), [`examples/templates/rts-starter`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md) (headless `VERIFIED_RUNTIME` для загрузки/спавна билдера), [`examples/templates/minimal-game`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/README.md).
    - Примеры на этой странице иллюстративные и отдельным runtime-логом не проверялись; исправлен пример 5: ранее в unsynced-виджете вызывался synced-only `Spring.CreateUnit`, теперь виджет выбирает уже существующий юнит через `Spring.GetAllUnits`/`Spring.SelectUnit`/`Spring.SetUnitGroup`.

## Связанные материалы

- [Юниты: индекс раздела](index.md) · [Что такое юнит](what-is-unit.md) · [Жизненный цикл](lifecycle.md)
- [Определения UnitDef](../definitions/unitdefs/index.md) · [Оружие](../weapons/index.md) · [Анимации](../animations/index.md)
- [Урок 02. Первый юнит](../tutorials/02-first-unit.md) · [Урок 03. Первое оружие](../tutorials/03-first-weapon.md)

## Следующий шаг

Попробуйте добавить оружие по [уроку 03](../tutorials/03-first-weapon.md) или изучите [типовые классы юнитов](unit-types-infantry.md).
