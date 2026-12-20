# Примеры: звук

Все примеры ниже — **иллюстративные** (`PARTIAL`): они показывают синтаксис и API Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), но не запускались в движке в рамках этой документации. Проверяйте пути к файлам и наличие звуковых файлов в вашем VFS/архиве. Общее описание API — в [lua-audio.md](lua-audio.md), форматов — в [formats.md](formats.md), `SoundItem` — в [sounddefs.md](sounddefs.md).

## 1. `gamedata/sounds.lua`

Положите в `gamedata/sounds.lua` (VFS `SPRING_VFS_MOD_BASE`):

```lua
local options = Spring.GetModOptions() or {}

return {
    SoundItems = {
        -- 2D UI-клик (не 3D)
        UiClick = {
            file = "sounds/ui/click.wav",
            gain = 0.8,
            in3d = false,
            priority = 5,
            maxconcurrent = 4,
        },

        -- 3D-выстрел с небольшим случайным разбросом pitch
        GenericShot = {
            file = "sounds/weapons/shot.ogg",
            gain = 1.0,
            gainmod = 0.05,
            pitch = 1.0,
            pitchmod = 0.08,
            dopplerscale = 1.0,
            priority = 1,
            maxconcurrent = 12,
            maxdist = 20000,
            rolloff = 1.0,
            in3d = true,
            looptime = 0,
        },

        -- Звук, который должен циклически играть 3 секунды и остановиться
        AlarmLoop = {
            file = "sounds/ui/alarm.ogg",
            gain = 0.7,
            in3d = false,
            looptime = 3000,
            maxconcurrent = 1,
        },

        -- Предзагрузка при старте
        BigExplosion = {
            file = "sounds/weapons/big_explosion.ogg",
            gain = 1.0,
            maxdist = 40000,
            rolloff = 1.2,
            priority = 3,
            maxconcurrent = 6,
            preload = true,
        },

        -- Fallback-профиль для сырых файлов, не описанных выше:
        -- применяется в GetSoundId, когда имя не найдено в SoundItems и
        -- трактуется как путь к файлу.
        default = {
            gain = 1.0,
            gainmod = 0.35,
            pitch = 0.7,
            pitchmod = 0.3,
            in3d = true,
        },
    },
}
```

Примечания (`VERIFIED_SOURCE`):

- `default` не подмешивается в остальные записи `SoundItems`; он используется для сырых файлов.
- `preload = true` вызывает загрузку буфера сразу при разборе; значение ключа не анализируется (важен сам факт наличия ключа).
- `looptime` — миллисекунды; после истечения звук останавливается.
- `options` можно использовать для условной подмены файлов через `Spring.GetModOptions()`, т.к. `Game.cpp` добавляет `Spring.GetModOptions`/`Spring.GetMapOptions` в парсер `sounds.lua`.

## 2. Виджет: UI-звук, 3D-звук, остановка

```lua
function widget:Initialize()
    -- 2D UI-клик (имя из SoundItems; канал "ui" = UserInterface)
    Spring.PlaySoundFile("UiClick", 0.9, "ui")

    -- 3D-выстрел в точке (1000, 50, 800) со скоростью (0, 0, 0)
    -- канал по умолчанию — General; укажем "battle"
    local ok = Spring.PlaySoundFile("GenericShot", 1.0, 1000, 50, 800, 0, 0, 0, "battle")
    if not ok then
        Spring.Echo("GenericShot не найден")
    end

    -- Сырой файл без записи в SoundItems (формат определяется расширением)
    Spring.PlaySoundFile("sounds/custom/beep.wav", 0.7, "ui")

    -- Предзагрузка заранее (асинхронно, в фоновом потоке звука)
    Spring.PreloadSoundItem("BigExplosion")
end

function widget:KeyPress(key)
    if key == 32 then -- пример: код клавиши Space; в вашем виджете используйте актуальный код
        -- Остановить все экземпляры звука GenericShot на всех каналах
        Spring.StopSoundByFilename("GenericShot")
    end
end
```

Примечания:

- Для 2D-звука канал передаётся **3-м** аргументом: `PlaySoundFile(name, volume, "ui")`, поскольку позиция отсутствует.
- Если канал с позицией: `PlaySoundFile(name, volume, x, y, z, "battle")` (6-й аргумент); с позицией и скоростью: `(..., vx, vy, vz, "battle")` (9-й).
- Неизвестное имя канала не вызывает ошибку в `PlaySoundFile` — используется `General`; в `StopSoundByFilename` неизвестный канал вызывает Lua error.
- `PlaySoundFile` возвращает `true`, даже если звук потом отброшен лимитами канала/`maxdist`/`maxconcurrent`; `false` — если `soundID == 0` (имя/файл не найдены) или вызов из synced-контекста.

## 3. Загрузка дополнительного `sounds.lua` из виджета

```lua
-- LuaUI/sounds/custom.lua:
-- return { SoundItems = { CustomDing = { file = "sounds/ui/ding.ogg", in3d = false } } }

function widget:Initialize()
    local loaded = Spring.LoadSoundDef("LuaUI/sounds/custom.lua")
    if loaded then
        Spring.PlaySoundFile("CustomDing", 1.0, "ui")
    else
        Spring.Echo("Не удалось загрузить custom.lua (или вызвано из synced-контекста)")
    end
end
```

`LoadSoundDef` не очищает ранее определённые звуки; одноимённые записи перезаписываются с предупреждением в лог. Уже созданные `SoundItem`/буферы остаются доступны по старым ID (новый `GetSoundId` для того же имени вернёт старый `soundMap` ID).

## 4. Музыкальный поток (OGG/MP3) в виджете

```lua
local trackList = {
    "music/track1.ogg",
    "music/track2.mp3",
}
local currentTrack = 0

function widget:Initialize()
    currentTrack = 1
    Spring.PlaySoundStream(trackList[currentTrack], 0.6, false)
end

function widget:Update(dt)
    local playTime, totalTime = Spring.GetSoundStreamTime()
    if totalTime <= 0 then return end
    if playTime >= totalTime - 0.05 then
        -- поток закончился: запустить следующий (или очередь через enqueue)
        currentTrack = currentTrack % #trackList + 1
        Spring.PlaySoundStream(trackList[currentTrack], 0.6, false)
    end
end

function widget:KeyPress(key)
    if key == 0 then return end
    -- Управление из другого виджета/клавиши:
    -- Spring.PauseSoundStream()
    -- Spring.StopSoundStream()
    -- Spring.SetSoundStreamVolume(0.4)
end
```

Примечания:

- `PlaySoundStream` возвращает `true` в unsynced-коде даже при отсутствии файла; ошибка будет только в логе `[MusicStream::Play] File doesn't exist`.
- Поддерживаются только `.ogg` и `.mp3`; для потока файл читается целиком в память и декодируется частями.
- `Spring.PauseSoundStream()` переключает паузу (не отдельный `Resume`); `StopSoundStream()` останавливает текущий; `enqueue = true` добавит в очередь при уже играющем потоке (до 10).
- `GetSoundStreamTime` доступен только в unsynced (`LuaUnsyncedRead`).

## 5. EFX-пресет и параметры из виджета

```lua
local function setAmbience()
    local params = Spring.GetSoundEffectParams()
    if params == nil then
        Spring.Echo("EFX недоступен (headless/no-sound или устройство не поддерживает EFX)")
        return
    end

    -- Вариант 1: готовый пресет
    Spring.SetSoundEffectParams("underwater")

    -- Вариант 2: пресет + точечные изменения
    Spring.SetSoundEffectParams({
        preset = "cave",
        passfilter = {
            gainlf = 1.0,
            gainhf = 0.6,
        },
        reverb = {
            decaytime = 2.5,
            reflectionsgain = 0.4,
            decayhflimit = true,
            lateReverbPan = nil, -- векторы передаются как {x,y,z}; см. ниже
        },
    })
end

function widget:Initialize()
    setAmbience()
end
```

- В таблице `reverb` векторные параметры (`reflectionspan`, `latereverbpan`) передаются таблицей из 3 чисел (`{x,y,z}`); `decayhflimit` — boolean; остальные — числа. Имена параметров см. в [spatial-and-channels.md](spatial-and-channels.md#параметры-efx-имена-для-lua) и `EFXPresets.cpp`.
- В примере выше `lateReverbPan = nil` — просто демонстрация, что ключ можно опустить; в реальном коде не задавайте `nil`-значения (они игнорируются).
- `Spring.SetSoundEffectParams` меняет **глобальные** EFX-свойства; `CommitEffects()` применяется сразу. Неизвестный пресет/ключи игнорируются молча.
- `GetSoundEffectParams()` возвращает `nil` на headless/no-sound/без EFX; проверяйте результат перед изменением.

## 6. Звуки в `UnitDef` и `WeaponDef`

```lua
-- unitDefs/myunit.lua (фрагмент)
local unitDef = {
    -- ...
    sounds = {
        select = "sounds/units/ack.wav", -- один файл
        ok = { -- массив вариантов (строк)
            "sounds/units/ack1.wav",
            "sounds/units/ack2.wav",
        },
        arrived = { -- массив с индивидуальной громкостью
            { file = "sounds/units/arrived1.ogg", volume = 0.8 },
            { file = "sounds/units/arrived2.ogg", volume = 1.0 },
        },
        build = "sounds/units/build.wav",
        activate = "sounds/units/activate.wav",
        deactivate = "sounds/units/deactivate.wav",
        cant = "sounds/units/cant.wav",
        underattack = "sounds/units/underattack.wav",
    },
}
```

```lua
-- weaponDefs/myweapon.lua (фрагмент)
local weaponDef = {
    -- ...
    soundStart = "sounds/weapons/myfire.ogg",
    soundStartVolume = 0.9,
    soundHitDry = "sounds/weapons/myhit_dry.wav",
    soundHitWet = "sounds/weapons/myhit_wet.wav",
    soundHitVolume = 1.0,
    soundTrigger = true, -- один звук выстрела на очередь
}
```

Примечания:

- `UnitDef.sounds.*` принимает строку, массив строк или массив `{file=..., volume=...}`; `WeaponDef.soundStart/soundHitDry/soundHitWet` — только строку (один звук на тег), причём `soundHitDry`/`soundHitWet` пишутся в `hitSound[0]`/`hitSound[1]`, fallback — `soundHit`.
- Пути к файлам в `UnitDef`/`WeaponDef`: если расширение `wav`/`ogg` и файл существует — используется путь; если имя совпадает с записью `SoundItems` — используется она; иначе пробуется `sounds/<name>.wav`. MP3 напрямую в этих тегах не ищется — определите `SoundItem` в `sounds.lua` и укажите его имя.
- `sounds.repair` и `sounds.working` не загружаются движком (`PARTIAL`).
- Для Lua-скриптов юнитов (не COB) опкод `PLAY_SOUND` не работает; используйте `Spring.PlaySoundFile` из unsynced-части.

## 7. EFX в `mapinfo.lua`

```lua
return {
    -- ...
    sound = {
        preset = "forest",
        passfilter = {
            gainlf = 1.0,
            gainhf = 0.7,
        },
        -- ВНИМАНИЕ: sound.reverb в 2026.11.11 НЕ читается из-за бага в CMapInfo::ReadSound
    },
}
```

- `sound.preset` ищется в `eaxPresets` (см. список в [spatial-and-channels.md](spatial-and-channels.md#пресеты-efx)); неизвестное имя оставляет нулевые/дефолтные свойства.
- `sound.passfilter.{gainlf,gainhf}` читается; `sound.reverb` фактически игнорируется в pinned commit (`PARTIAL`/баг: `soundTable.SubTable("reverb")` отбрасывается, и reverb-параметры читаются из `filterTable`). См. [maps/mapinfo.md](../maps/mapinfo.md#звук-карты-sound).

## 8. Воспроизведение из synced-гаджета через unsynced

```lua
-- Synced gadget:
function Gadget:UnitDestroyed(unitID, unitDefID, unitTeam)
    if unitTeam == Spring.GetMyTeamID() then
        local x, y, z = Spring.GetUnitPosition(unitID)
        SendToUnsynced("PlaySoundAt", "sounds/units/unit_lost.ogg", 1.0, x or 0, y or 0, z or 0)
    end
end

-- Unsynced gadget/widget:
function gadget:PlaySoundAt(soundFile, volume, x, y, z)
    Spring.PlaySoundFile(soundFile, volume, x, y, z, 0, 0, 0, "ui")
end
```

> Пример условный (`PARTIAL`): глобальная `SendToUnsynced` (не `Spring.SendToUnsynced`) принимает имя сообщения и аргументы; вызывайте его из synced-кода, а обработчик (`function gadget:PlaySoundAt(...)` в unsynced-гаджете или виджете) вызывает `Spring.PlaySoundFile`. В synced-гаджетах функции звука технически зарегистрированы (`LuaUnsyncedCtrl`), но возвращают `false`, а часть побочных эффектов не подавляется; штатный способ связать симуляцию и звук — `SendToUnsynced`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| UI-клик не замолкает при `snd_volui = 0` | Звук запущен не на канале `ui`/`userinterface` (канал не передан — используется `General`) | Передайте канал 3-м аргументом для 2D |
| 3D-выстрел без позиции | Передан только канал/громкость; 3D требует `x,y,z` | Используйте `PlaySoundFile(name, vol, x, y, z, vx, vy, vz, channel)` |
| `CustomDing` не играет после `LoadSoundDef` | Файл `LuaUI/sounds/custom.lua` не найден/синтаксическая ошибка; или `LoadSoundDef` из synced | Проверьте лог; вызывайте из unsynced |
| Поток не переключает треки | `GetSoundStreamTime` вызван в synced (функция отсутствует), либо `totalTime == 0` при ошибке файла | Вызывайте из `widget:Update` (LuaUI) |
| EFX не применяется | `GetSoundEffectParams() == nil` (headless/no-sound/без EFX) или неизвестный пресет | Проверьте доступность и имена из `EFXPresets.cpp` |
| `sound.reverb` в `mapinfo.lua` игнорируется | Баг `ReadSound` | Используйте `sound.preset`/`passfilter` или `SetSoundEffectParams` |
| `UnitDef.sounds` MP3 не играет | `LoadSoundFile` не поддерживает mp3 напрямую | Укажите имя `SoundItem` из `sounds.lua` |
| Звук из synced-гаджета не слышен/ведёт себя странно | Прямой вызов звуковых функций из synced | Используйте `SendToUnsynced` (раздел 8) |
| Звук «лагает» при первом воспроизведении | Ленивая загрузка буфера | Добавьте `preload = true` или `Spring.PreloadSoundItem` заранее |

## Технические подробности

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - `SoundItems`/`default`/`preload`/`looptime`: [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L970-L1047), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L240-L246), [Game.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L639-L651), [SoundItem.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.h#L37-L69), [SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L244-L246).
    - `PlaySoundFile`/`StopSoundByFilename`/`LoadSoundDef`/потоки/EFX: [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L777-L1073), [LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3686-L3802), [AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L136-L198), [MusicStream.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L32-L89).
    - `UnitDef`/`WeaponDef` звуки: [UnitDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L154-L203), [WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L578-L608), [CommonDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CommonDefHandler.cpp#L16-L83), [UnitScript.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1319).
    - `mapinfo.sound`: [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L482-L543), [EFXPresets.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFXPresets.cpp#L14-L220).

    Статус: API, параметры и ограничения — `VERIFIED_SOURCE`; примеры — `PARTIAL` (иллюстрация, не запускались в движке в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Game/Game.cpp#L643-L649`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L643-L649)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L836-L884`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L836-L884)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L863-L867`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L863-L867)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L894-L905`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L894-L905)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L920-L929`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L920-L929)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L969-L1073`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L969-L1073)
    - [`rts/Map/MapInfo.cpp#L482-L542`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L482-L542)
    - [`rts/Sim/Misc/CommonDefHandler.cpp#L58-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CommonDefHandler.cpp#L58-L83)
    - [`rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1259)
    - [`rts/Sim/Units/UnitDefHandler.cpp#L170-L203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L170-L203)
    - [`rts/System/Sound/OpenAL/EFXPresets.cpp#L160-L220`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFXPresets.cpp#L160-L220)
    - [`rts/System/Sound/OpenAL/MusicStream.cpp#L38-L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L38-L44)
    - [`rts/System/Sound/OpenAL/MusicStream.cpp#L38-L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L38-L59)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1004-L1008`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1004-L1008)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1011-L1025`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1011-L1025)

## Связанные материалы

- [audio/index.md](index.md) — обзор звука и конфигурация.
- [formats.md](formats.md) — форматы WAV/OGG/MP3 и потоки.
- [sounddefs.md](sounddefs.md) — `sounds.lua` и поля `SoundItem`.
- [spatial-and-channels.md](spatial-and-channels.md) — каналы, 3D, EFX, лимиты.
- [lua-audio.md](lua-audio.md) — полный Lua API звука.
- [maps/mapinfo.md](../maps/mapinfo.md#звук-карты-sound) — `sound.preset`/`passfilter`.

## Следующий шаг

[Вернуться к разделу «Звук» →](index.md)
