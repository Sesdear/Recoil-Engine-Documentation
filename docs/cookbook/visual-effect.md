# Визуальные эффекты: CEG, звук, маркер, декаль

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для `Spring.SpawnCEG`, `Spring.PlaySoundFile`, `Spring.MarkerAddPoint`, `Spring.CreateGroundDecal`; примеры проверены статически (`luac -p`), **в движке не запускались** (`PARTIAL`).

## Задача

Показать эффект взрыва/вспышки, проиграть звук, поставить метку на карте или создать декаль из Lua.

## Контекст

| Что | API | Контекст |
|---|---|---|
| CEG-эффект | `Spring.SpawnCEG(name, x,y,z, dx,dy,dz, radius?, damage?)` | **synced** (`LuaRules`/`LuaGaia`) |
| Звук | `Spring.PlaySoundFile(file, volume?, x,y,z, vx,vy,vz, channel?)` | **unsynced** (`LuaUI`/`LuaRules` unsynced); вызов из synced возвращает `false` |
| Метка на карте | `Spring.MarkerAddPoint(x,y,z, text?, localOnly?)` | **unsynced** |
| Отрисовка в мире | `gl.*` в `DrawWorld`/`DrawScreen` | **LuaUI** |
| Декаль | `Spring.CreateGroundDecal()` + setters | **unsynced** |

## Минимальный пример

Ниже — примеры для каждого типа визуального эффекта.

### 1. CEG-эффект (synced)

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
                color         = "0.9",   -- для CSmokeProjectile color — число (яркость)
                size          = "8",
                startSize     = "4",
                sizeExpansion = "0.3",
                ageSpeed      = "0.05",  -- 1/ttl: время жизни ~20 кадров
            },
        },
    },
}
```

Формат CEG подробно описан в [../rendering/particles-decals.md](../rendering/particles-decals.md) и [../projectiles/visuals.md](../projectiles/visuals.md); в примере показан минимальный спавн `CSmokeProjectile` с полями, проверенными по `CSmokeProjectile::GetMemberInfo` (`color`, `size`, `startSize`, `sizeExpansion`, `ageSpeed`). `gamedata/explosions.lua` загружает `*.lua` из `gamedata/explosions/` и `effects/`; `ed.filename` движок проставляет сам ([`explosions.lua#L98`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/explosions.lua#L98)). Точные имена полей и классов проверяйте по `explosion_alias.lua`/`ExpGenSpawnable` и документации CEG; неизвестное поле в `properties` пишется предупреждением в лог и игнорируется.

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

Сигнатура: `Spring.SpawnCEG(cegname, posX?, posY?, posZ?, dirX?, dirY?, dirZ?, radius?, damage?, dmgMod?) -> success, cegID`. Аргументы позиции/направления/радиуса/урона необязательны (по умолчанию 0; `dmgMod` = 1) ([`LuaSyncedCtrl.cpp#L7760`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L7760)). `success` — результат `GenExplosion`; `cegID` — ID генератора (`4294967295` = `EXPGEN_ID_INVALID`, если имя не найдено).

**Важно:**

- Если CEG-таблицы `my_spark` нет в `gamedata/explosions/`/`effects/`, движок запишет предупреждение `table for CEG ... invalid`/«invalid» и не создаст эффектов. При этом `LoadCustomGeneratorID` может вернуть числовой ID, а `success` не гарантирует наличие непустой таблицы — проверяйте `infolog.txt` и визуальный результат.
- `SpawnCEG` — synced-функция; в LuaUI её нет. Для эффекта из UI отправьте сообщение в synced-гаджет.
- Визуал эффекта локальный/рендерный, но сам вызов синхронизируемый; не вызывайте его каждый кадр без необходимости.

### 2. Звук (unsynced)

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
        -- Файл sounds/button_click.wav должен лежать в VFS вашей игры/базы;
        -- замените путь на существующий звук или имя SoundItem из gamedata/sounds.lua.
        local played = Spring.PlaySoundFile("sounds/button_click.wav", 0.8)
        Spring.Echo("[sound] played:", played)
        return true
    end
    return false
end
```

`Spring.PlaySoundFile(soundfile, volume?, posx?, posy?, posz?, speedx?, speedy?, speedz?, channel?)` возвращает `true`, если звук найден и запущен, `false`, если `sound->GetSoundId` вернул 0 ([`LuaUnsyncedCtrl.cpp#L824`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L824)). Файл должен быть доступен в VFS (например, `sounds/...` из игры/basecontent) или использовать `SoundItem` по имени из `gamedata/sounds.lua`. Для пространственного звука передайте позицию (и при необходимости скорость); в headless/без звука функция может вернуть `false` или быть беззвучной.

### 3. Метка на карте (unsynced)

```lua
-- внутри LuaUI-виджета
local function MarkPosition(x, y, z, label, broadcast)
    Spring.MarkerAddPoint(x, y, z, label or "", not broadcast)
    -- localOnly = true (по умолчанию в C++) — только локально;
    -- false — отправить метку другим игрокам (если это разрешено игрой)
end
```

`Spring.MarkerAddPoint(x, y, z, text?, localOnly?, playerID?)`: `localOnly` в исходнике по умолчанию `true` ([`LuaUnsyncedCtrl.cpp#L4036`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4036)). Удаление — `Spring.MarkerErasePosition(x,y,z, nil, localOnly?)`. Маркеры — unsynced-функция (ориентирована на локальный UI/карту); в synced-гаджете её не используйте.

### 4. Отрисовка эффекта в мире через `gl` (LuaUI)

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

### 5. Декаль

`Spring.CreateGroundDecal()` возвращает `DecalID` или `nil` ([`LuaUnsyncedCtrl.cpp#L4980`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4980)); после создания задайте параметры через `Spring.SetGroundDecalTextureParams`, `SetGroundDecalRotation`, `SetGroundDecalAlpha` и другие сеттеры (полный список — в [../rendering/particles-decals.md](../rendering/particles-decals.md)). Декали — unsynced/визуальный слой, они не влияют на симуляцию.

## Проверка результата

1. **CEG:** загрузите гаджет и определение `my_effects.lua`; в `infolog.txt` не должно быть предупреждений `unknown field`/`table for CEG ... invalid`. Выполните `/luarules spark <x> <y> <z>` (координаты в элмо внутри карты) — в логе появится `[spark] spawned: true cegID <id>` (или `false` при ошибке), а в графическом клиенте — облако частиц `my_spark`.
2. **Звук:** положите файл `sounds/button_click.wav` в игру (или замените путь на существующий `SoundItem`/файл) и нажмите `P` — в логе `[sound] played: true` (при отсутствии файла/звука — `false` и ошибка `could not find sound` в логе; в headless/без звука возможен `false`).
3. **Метка:** в LuaUI-виджете вызовите `MarkPosition(x, y, z, "test", false)`; на карте появится метка с подписью (локально или у других игроков в зависимости от `localOnly`).
4. **gl-эффект:** в графическом клиенте выделите юнита — вокруг него появится кольцо; в `infolog.txt` нет ошибок LuaUI.
5. **Декаль:** вызовите `CreateGroundDecal()` и сеттеры; получите числовой `decalID` (если `nil` — рендерер декалей недоступен/выключен) и визуальное пятно на земле (только в графическом клиенте).

## Пояснение

- CEG-таблица: каждая подтаблица кроме `filename` и `groundflash` — один spawn; `class` (по умолчанию имя spawn-таблицы) разрешается через алиасы (`explosion_alias.lua`); `properties` содержит поля класса (для `CSmokeProjectile` — `color`, `size`, `startSize`, `sizeExpansion`, `ageSpeed`; `ttl`/`speed` не входят в этот список). Флаги `ground`/`water`/`air`/`unit`/`nounit` задают условия спавна; `SpawnCEG` не передаёт hitObject, поэтому в примере используется `nounit = true`.
- `Spring.SpawnCEG` вызывает `GenExplosion(cegID, pos, dir, damage, radius, dmgMod, nullptr, ExplosionHitObject())`; `success` — возврат `GenExplosion`, `cegID` — число (`EXPGEN_ID_INVALID = 4294967295` при невалидном ID).
- `PlaySoundFile`/`MarkerAddPoint`/`CreateGroundDecal` — функции `LuaUnsyncedCtrl`: спроектированы для unsynced/LuaUI. `LuaUnsyncedCtrl` технически добавляется и в synced-обработчик, но `PlaySoundFile` возвращает `false` при `GetHandleSynced(L) == true`; `MarkerAddPoint`/`CreateGroundDecal` опираются на локальные UI/рендер-объекты, поэтому вызывайте их из unsynced-кода.
- `gl` в synced LuaRules отсутствует; `DrawWorld`/`DrawScreen` вызываются только в LuaUI.

??? note "Внутреннее устройство движка (C++): CEG, звук и LuaUnsyncedCtrl"
    - `Spring.SpawnCEG` (`LuaSyncedCtrl.cpp` L7773–L7800): `pos = {luaL_optfloat 2..4, default 0}`, `dir = {5..7}`, `radius = luaL_optfloat 8`, `damage = luaL_optfloat 9`, `dmgMod = luaL_optfloat 10, default 1`; `cegID = lua_isstring(L,1) ? explGenHandler.LoadCustomGeneratorID(lua_tostring(L,1)) : luaL_checkint(L,1)`; вызывает `GenExplosion(cegID, pos, dir, damage, radius, dmgMod, nullptr, ExplosionHitObject())`; возвращает `success` и `cegID`.
    - `CExplosionGeneratorHandler::LoadCustomGeneratorID(tag)` (`ExplosionGenerator.h` L60) — `LoadGeneratorID(tag, CEG_PREFIX_STRING)` (префикс `custom:`). `LoadGenerator` (`ExplosionGenerator.cpp` L302–L349) создаёт `CCustomExplosionGenerator` при наличии `:` в ключе, затем вызывает `Load(this, sep + 1)`, где `sep` указывает на `:`; `Load` ищет таблицу по имени после `:` (`root->SubTable(tag)`) и логирует `table for CEG "%s" invalid`, если её нет. `Explosion` (`L1057–L1128`) при пустом списке `projectiles` возвращает `true` без спавна.
    - `CEG` поля `properties` разбираются в `CCustomExplosionGenerator::Load` (`ExplosionGenerator.cpp` L942–L1046): `spawnName` — ключ спавна; `class = spawnTable.GetString("class", spawnName)` → `ResolveAlias` → `GetSpawnableID`; `count = GetInt("count", 1)`; `properties` читается `GetMap`, ключи приводятся к нижнему регистру и сверяются с `GetSpawnableMemberInfo(className, ...)` (для неизвестного — `unknown field ...`); `CSmokeProjectile::GetMemberInfo` (`SmokeProjectile.cpp` L133–L146) содержит `color`, `size`, `startSize`, `sizeExpansion`, `ageSpeed`; общие поля `CExpGenSpawnable`/`CProjectile` — `pos`, `speed`, `useAirLos`, `alwaysVisible`, `rotParams`, `animParams1..4`, `castShadow`, `dir`, `drawOrder`.
    - `PlaySoundFile` (`LuaUnsyncedCtrl.cpp` L824–L884): `GetSoundId(luaL_checksstring(L,1))`; если `0` — push `false`; разбирает позицию (аргументы 3–5) и скорость (6–8), последний аргумент канала через `ParseSoundChannel`; при отсутствии позиции `channel->PlaySample(soundID, volume)`, иначе `PlaySample(soundID, pos, [speed,] volume)`; возвращает `!CLuaHandle::GetHandleSynced(L)`.
    - `MarkerAddPoint` (`LuaUnsyncedCtrl.cpp` L4045–L4065): если `inMapDrawer == nullptr` — возврат; `onlyLocal = luaL_optboolean(5, true)`; при `onlyLocal` вызывает `inMapDrawerModel->AddPoint(pos, text, luaL_optnumber(6, gu->myPlayerNum))`, иначе `inMapDrawer->SendPoint(pos, text, true)`.
    - `CreateGroundDecal` (`LuaUnsyncedCtrl.cpp` L4983–L4992): `groundDecals->CreateLuaDecal()`, при `id > 0` возвращает число, иначе 0 значений (`nil`).
    - `LuaUI.cpp` L152 добавляет `RmlUi` только для LuaUI; `LuaHandleSynced.cpp` не добавляет `LuaOpenGL` в synced-обработчик (таблица `gl` недоступна в synced).
    - Статус: `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| CEG не появляется | Нет таблицы `my_spark`/ошибка в имени ключа; `properties` содержит неизвестные поля; неверные флаги видимости | Проверьте `infolog.txt` (`table for CEG ... invalid`, `unknown field ...`); имя таблицы — без `custom:`; флаги `ground/water/air/nounit` |
| `[spark] spawned: true`, но эффекта нет | `cegID` валиден, но таблица пуста или все spawn'ы отфильтрованы флагами/насыщением частиц | Проверьте загрузку `gamedata/explosions/my_effects.lua`, поля `properties`, флаги условий и насыщение частиц |
| Предупреждение `unknown field ...` для CEG | Поле не входит в `GetMemberInfo` класса (например, `ttl` у `CSmokeProjectile`) | Используйте только допустимые поля класса: `color`, `size`, `startSize`, `sizeExpansion`, `ageSpeed` для `CSmokeProjectile` |
| Звук не играет, `[sound] played: false` | Файл не найден в VFS, неверное расширение/путь, headless/без звука или вызов из synced | Положите файл в `sounds/`, используйте существующий путь/`SoundItem`; вызывайте из LuaUI/unsynced; проверьте `infolog.txt` |
| `PlaySoundFile` из synced-гаджета не работает | Функция спроектирована для unsynced и возвращает `false` из synced | Отправьте событие через `SendToUnsynced` в unsynced-часть/LuaUI |
| Метка не появляется | Вызов из synced или `inMapDrawer` недоступен | Вызывайте в LuaUI/unsynced; для synced отправьте сообщение в unsynced |
| `gl` равен `nil` в LuaRules | Таблица `gl` не зарегистрирована в synced-обработчике | Рисуйте в `LuaUI` (`DrawWorld`/`DrawScreen`) |
| `CreateGroundDecal` вернул `nil` | Рендерер декалей недоступен/выключен (headless или `GroundDecals=false`) | Проверьте графический клиент и настройку `GroundDecals` |

## Ограничения

- `SpawnCEG` требует synced-контекста и определённого CEG; в LuaUI используйте `SendLuaRulesMsg` в synced-гаджет.
- `PlaySoundFile`/`MarkerAddPoint`/`gl` — unsynced; не вызывайте их из synced-гаджета (в synced `gl` отсутствует, а unsynced-функции могут быть недоступны или не иметь смысла).
- Эффекты/звуки не должны влиять на игровую логику: если эффект нужен только для отображения, не завязывайте на него симуляцию.
- CEG-таблицы и поля проверяйте по `GetMemberInfo`/`explosion_alias.lua`; неизвестные поля и классы игнорируются с предупреждением в лог.
- `MarkerAddPoint`/`CreateGroundDecal` не синхронизируются как игровое состояние; они относятся к визуальному слою конкретного клиента.

## Связанные разделы

- [../rendering/particles-decals.md](../rendering/particles-decals.md) · [../projectiles/visuals.md](../projectiles/visuals.md) · [../widgets/drawing.md](../widgets/drawing.md)
- [spawn-projectile.md](spawn-projectile.md) · [../lua-api/namespaces/gl-01.md](../lua-api/namespaces/gl-01.md) · [../audio/index.md](../audio/index.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaSyncedCtrl.cpp` L7760–L7800; `cont/base/springcontent/gamedata/explosions.lua` L98–L131; `cont/base/springcontent/gamedata/explosion_alias.lua`; `rts/Sim/Projectiles/ExplosionGenerator.cpp` L302–L349, L942–L1046, L1057–L1128; `rts/Sim/Projectiles/ExpGenSpawnable.cpp` L116–L139; `rts/Rendering/Env/Particles/Classes/SmokeProjectile.cpp` L133–L146; `rts/Lua/LuaUnsyncedCtrl.cpp` L824–L884, L4036–L4065, L4980–L4995; `rts/Lua/LuaUI.cpp` L152.
    - Статус: `VERIFIED_SOURCE`; примеры проверены статически (`luac -p`), в движке не запускались (`PARTIAL`).
