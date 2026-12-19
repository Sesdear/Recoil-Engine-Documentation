# Визуальные эффекты: CEG, звук, маркер, декаль

**Статус:** `VERIFIED_SOURCE` для `Spring.SpawnCEG`, `Spring.PlaySoundFile`, `Spring.MarkerAddPoint`, `Spring.CreateGroundDecal`; примеры проверены статически (`luac -p`), **в движке не запускались** (`PARTIAL`).

## Задача

Показать эффект взрыва/вспышки, проиграть звук, поставить метку на карте или создать декаль из Lua.

## Контекст

| Что | API | Контекст |
|---|---|---|
| CEG-эффект | `Spring.SpawnCEG(name, x,y,z, dx,dy,dz, radius?, damage?)` | **synced** (`LuaRules`/`LuaGaia`) |
| Звук | `Spring.PlaySoundFile(file, volume?, x,y,z, vx,vy,vz, channel?)` | **unsynced** (`LuaUI`/`LuaRules` unsynced) |
| Метка на карте | `Spring.MarkerAddPoint(x,y,z, text?, localOnly?)` | **unsynced** |
| Отрисовка в мире | `gl.*` в `DrawWorld`/`DrawScreen` | **LuaUI** |
| Декаль | `Spring.CreateGroundDecal()` + setters | **unsynced** |

## 1. CEG-эффект (synced)

`Spring.SpawnCEG` создаёт эффект по имени **custom CEG** без префикса `custom:`; движок сам добавляет префикс через `LoadCustomGeneratorID` ([`LuaSyncedCtrl.cpp#L7773`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7773), [`ExplosionGenerator.h#L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Projectiles/ExplosionGenerator.h#L60)).

Сначала определите CEG в игре, например `gamedata/explosions/my_effects.lua`:

```lua
-- gamedata/explosions/my_effects.lua
-- Ключ таблицы — имя CEG без префикса "custom:"; имя spawn-таблицы (smoke)
-- используется как имя класса, если не задано поле class.
return {
    my_spark = {
        smoke = {
            class  = "CSmokeProjectile", -- имя класса из explosion_alias.lua
            count  = 8,
            ground = true,
            water  = true,
            air    = true,
            unit   = false,
            nounit = true,
            properties = {
                color = "1.0 0.8 0.3",
                size  = "8",
                ttl   = "20",
                speed = "20, 60",
            },
        },
    },
}
```

Формат CEG подробно описан в [../rendering/particles-decals.md](../rendering/particles-decals.md) и [../projectiles/visuals.md](../projectiles/visuals.md); в примере выше показан минимальный спавн `CSmokeProjectile` с операторами CEG. `gamedata/explosions.lua` загружает `*.lua` из `gamedata/explosions/` и `effects/`; `ed.filename` движок проставляет сам ([`explosions.lua#L98`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/explosions.lua#L98)). Точные имена полей и классов проверяйте по `explosion_alias.lua`/`ExpGenSpawnable` и документации CEG.

Гаджет:

```lua
-- LuaRules/Gadgets/ceg_example.lua
function gadget:GetInfo()
    return {
        name    = "CEG Example",
        desc    = "Спавнит CEG my_spark по команде /luarules spark x y z",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

if not gadgetHandler:IsSyncedCode() then
    return false
end

function gadget:Initialize()
    gadgetHandler:AddChatAction("spark", function(cmd, line, words, playerID)
        local x, y, z = tonumber(words[1]), tonumber(words[2]), tonumber(words[3])
        if not (x and y and z) then
            Spring.Echo("[spark] usage: /luarules spark <x> <y> <z>")
            return true
        end
        local success, cegID = Spring.SpawnCEG("my_spark", x, y, z, 0, 1, 0, 24, 0)
        Spring.Echo("[spark] spawned:", success, "cegID", cegID)
        return true
    end, " <x> <y> <z>: CEG my_spark")
end
```

Сигнатура: `Spring.SpawnCEG(cegname, posX?, posY?, posZ?, dirX?, dirY?, dirZ?, radius?, damage?, dmgMod?) -> success, cegID`. Аргументы позиции/направления/радиуса/урона необязательны (по умолчанию 0; `dmgMod` = 1) ([`LuaSyncedCtrl.cpp#L7760`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7760)). `success` — результат `GenExplosion`; `cegID` — ID генератора (`-1`, если имя не найдено).

**Важно:**

- Без определения CEG `my_spark` в `gamedata/explosions/`/`effects/` `LoadCustomGeneratorID` вернёт недействительный ID, и эффект не появится.
- `SpawnCEG` — synced-функция; в LuaUI её нет. Для эффекта из UI отправьте сообщение в synced-гаджет.
- Визуал эффекта локальный/рендерный, но сам вызов синхронизируемый; не вызывайте его каждый кадр без необходимости.

## 2. Звук (unsynced)

```lua
-- LuaUI/Widgets/sound_example.lua
function widget:GetInfo()
    return {
        name    = "Sound Example",
        desc    = "Проигрывает звук по нажатию клавиши P",
        author  = "Me",
        license = "GPL-3.0-or-later",
        layer   = 0,
        enabled = true,
    }
end

function widget:KeyPress(key)
    if key == Spring.GetKeyCode("p") then
        local played = Spring.PlaySoundFile("sounds/button_click.wav", 0.8)
        Spring.Echo("[sound] played:", played)
        return true
    end
    return false
end
```

`Spring.PlaySoundFile(soundfile, volume?, posx?, posy?, posz?, speedx?, speedy?, speedz?, channel?)` возвращает `true`, если звук найден и запущен, `false`, если `sound->GetSoundId` вернул 0 ([`LuaUnsyncedCtrl.cpp#L824`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L824)). Файл должен быть доступен в VFS (например, `sounds/...` из игры/basecontent). Для пространственного звука передайте позицию (и при необходимости скорость); в headless/без звука функция может вернуть `false` или быть беззвучной.

## 3. Метка на карте (unsynced)

```lua
-- внутри LuaUI-виджета
local function MarkPosition(x, y, z, label, broadcast)
    Spring.MarkerAddPoint(x, y, z, label or "", not broadcast)
    -- localOnly = true (по умолчанию в C++) — только локально;
    -- false — отправить метку другим игрокам (если это разрешено игрой)
end
```

`Spring.MarkerAddPoint(x, y, z, text?, localOnly?, playerID?)`: `localOnly` в исходнике по умолчанию `true` ([`LuaUnsyncedCtrl.cpp#L4036`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4036)). Удаление — `Spring.MarkerErasePosition(x,y,z, nil, localOnly?)`. Маркеры — unsynced-функция; в synced-гаджете её нет.

## 4. Отрисовка эффекта в мире через `gl` (LuaUI)

Если нужен простой геометрический эффект без CEG, рисуйте его в `DrawWorld` или `DrawWorldPreUnit`:

```lua
-- LuaUI/Widgets/flash_ring.lua
function widget:GetInfo()
    return { name = "Flash Ring", desc = "Кольцо вокруг выбранных юнитов",
             author = "Me", license = "GPL-3.0-or-later", layer = 0, enabled = true }
end

function widget:DrawWorld()
    local selected = Spring.GetSelectedUnits()
    for _, unitID in ipairs(selected) do
        local x, y, z = Spring.GetUnitPosition(unitID)
        if x then
            gl.Color(0.3, 0.9, 1.0, 0.7)
            gl.DrawGroundCircle(x, y, z, UnitDefs[Spring.GetUnitDefID(unitID)].radius or 20, 24)
        end
    end
end
```

`gl` доступен только в LuaUI/unsynced; в synced LuaRules таблица `gl` не зарегистрирована. Подробнее — [../widgets/drawing.md](../widgets/drawing.md), [../user-interface/hud.md](../user-interface/hud.md).

## 5. Декаль

`Spring.CreateGroundDecal()` возвращает `DecalID` или `nil` ([`LuaUnsyncedCtrl.cpp#L4980`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4980)); после создания задайте параметры через `Spring.SetGroundDecalTextureParams`, `SetGroundDecalRotation`, `SetGroundDecalAlpha` и другие сеттеры (полный список — в [../rendering/particles-decals.md](../rendering/particles-decals.md)). Декали — unsynced/визуальный слой, они не влияют на симуляцию.

## Ограничения

- `SpawnCEG` требует synced-контекста и определённого CEG; в LuaUI используйте `SendLuaRulesMsg` в synced-гаджет.
- `PlaySoundFile`/`MarkerAddPoint`/`gl` — unsynced; не вызывайте их из synced-гаджета (в synced `gl` отсутствует, а unsynced-функции могут быть недоступны или не иметь смысла).
- Эффекты/звуки не должны влиять на игровую логику: если эффект нужен только для отображения, не завязывайте на него симуляцию.

## Связанные разделы

- [../rendering/particles-decals.md](../rendering/particles-decals.md) · [../projectiles/visuals.md](../projectiles/visuals.md) · [../widgets/drawing.md](../widgets/drawing.md)
- [spawn-projectile.md](spawn-projectile.md) · [../lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md)
