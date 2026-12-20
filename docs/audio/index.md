# Звук в Recoil Engine

Проверьте звук в два шага: сначала воспроизведите один заведомо доступный файл, затем добавьте привязку к игровому событию. Так можно отличить неверный путь к файлу от ошибки в Lua-коде.

В этом разделе объясняется, как устроен звук Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): каналы, громкость, 3D-позиционирование, EFX-реверберация и воспроизведение из Lua. Вы добавите собственный звук в `gamedata/sounds.lua`, проиграете его из виджета, проверите результат и узнаете типичные ограничения.

## Что это такое

Звуковая подсистема Recoil Engine построена на **OpenAL Soft** (`rts/System/Sound/*`, реализация в `OpenAL/`). Она принимает запросы от игровой логики (оружие, юниты, интерфейс, Lua) и воспроизводит WAV/OGG/MP3-файлы через источники (`CSoundSource`), сгруппированные по пяти каналам с независимой громкостью и лимитами.

Основные понятия:

- **`SoundItem`** — описание звука из `gamedata/sounds.lua`: файл, громкость, pitch, приоритет, 3D/2D, максимальная дистанция, `looptime`, `preload`.
- **Канал (`Channels::`)** — `BGMusic`, `General`, `Battle`, `UnitReply`, `UserInterface`.
- **`CEFX`** — глобальный эффект EAX reverb + lowpass filter (если устройство и сборка поддерживают EFX).
- **`MusicStream`** — потоковое воспроизведение OGG/MP3 на канале `BGMusic`.
- **`NullSound`** — заглушка при `Sound=false`, headless/`NO_SOUND` сборках.

## Зачем это нужно

Звук сообщает игроку, что происходит в матче, не требуя смотреть на экран:

- выстрел и попадание (`WeaponDef.soundStart`, `soundHitDry`/`soundHitWet`) — канал `Battle`;
- подтверждение приказа и выбор юнита (`UnitDef.sounds.ok/select`) — `UnitReply`; `arrived`/`activate`/`deactivate`/`build` — `General`;
- клики и уведомления интерфейса — `UserInterface`;
- фоновая музыка — `BGMusic`;
- в `mapinfo.lua` можно задать EFX-пресет карты (`sound.preset`, `sound.passfilter`).

## Как это работает

```mermaid
flowchart LR
    subgraph Game["Игровая логика"]
        U[UnitDef.sounds]
        W[WeaponDef soundStart/soundHitDry/Wet]
        C[COB PLAY_SOUND / UnitReply]
        L[Lua unsynced API]
        M[mapinfo.sound EFX]
    end
    subgraph Core["rts/System/Sound"]
        S[ISound / CSound<br/>OpenAL-soft]
        SD[SoundItem / SoundBuffer<br/>WAV, OGG, MP3]
        MS[MusicStream<br/>OGG/MP3]
        CH[5 каналов<br/>BGMusic, General, Battle,<br/>UnitReply, UserInterface]
        SR[CSoundSource<br/>3D / 2D / streams]
        EFX[CEFX<br/>EAX reverb + lowpass]
        SDL[SDL2 audio output<br/>UseSDLAudio=true]
    end
    U --> CH
    W --> CH
    C --> CH
    L --> CH
    M --> EFX
    CH --> SR
    SR --> S
    S --> EFX
    S --> SDL
    SR --> MS
    S --> SD
```

- **`ISound` / `CSound`** — фасад звука; `CSound` использует OpenAL Soft (при необходимости выводит через SDL2 loopback, `UseSDLAudio=true` по умолчанию).
- **`SoundItem` / `SoundBuffer`** — описание звука (gain/pitch/priority/rolloff/...) и декодированный PCM-буфер OpenAL; один буфер может использоваться несколькими `SoundItem`.
- **5 каналов** с независимой громкостью/лимитами: `BGMusic`, `General`, `Battle` (синоним `sfx`), `UnitReply` (синоним `voice`), `UserInterface` (синоним `ui`).
- **`CEFX`** — EAX reverb + lowpass filter через OpenAL EFX (если поддерживается; `UseEFX=true` по умолчанию).
- **`MusicStream`** — потоковое декодирование OGG/MP3 в 2 OpenAL-буфера на канале `BGMusic`.
- **NULL-реализация** (`NullSound`, `NullAudioChannel`) используется при `Sound=false` и в headless/`NO_SOUND` сборках.

### Конфигурация (`springsettings.cfg`)

| Ключ | Тип | Default | Диапазон/значения | Смысл |
|---|---|---|---|---|
| `Sound` | bool | `true` | — | Включён ли звук; `false` → null-аудио |
| `UseEFX` | bool | `true` | safemode `false` | Использовать EFX (reverb/filter), если устройство поддерживает |
| `UseSDLAudio` | bool | `true` | safemode `false`, headless `0` | OpenAL-soft рендерит в SDL-буфер, SDL отвечает за устройство |
| `MaxSounds` | int | `128` | ≥1; headless `1` | Максимум одновременно воспроизводимых источников |
| `PitchAdjust` | int | `0` | 0/1/2 | Подстройка pitch от скорости игры: 0 — выкл, 1 — `sqrt(speed)`, 2 — линейно |
| `snd_volmaster` | int | `60` | 0..200 | Общая громкость (проценты, `AL_GAIN` слушателя) |
| `snd_volgeneral` | int | `100` | 0..200 | Громкость канала `General` |
| `snd_volunitreply` | int | `100` | 0..200 | Громкость `UnitReply` |
| `snd_volbattle` | int | `100` | 0..200 | Громкость `Battle` |
| `snd_volui` | int | `100` | 0..200 | Громкость `UserInterface` |
| `snd_volmusic` | int | `100` | 0..200 | Громкость `BGMusic` |
| `snd_airAbsorption` | float | `0.1` | — | `AL_AIR_ABSORPTION_FACTOR` для EFX-источников |
| `snd_device` | string | `""` | — | Имя выходного устройства; пустое = default |

Дополнительно `CSound` подписан на изменения `snd_eaxpreset` и `snd_filter` (пресет EFX и строка `"gainlf gainhf"` для lowpass) через `ConfigNotify`; `snd_device` меняет SDL-устройство на лету при `UseSDLAudio=true`, без SDL требует перезапуска. Список устройств доступен в Lua: `Spring.GetSoundDevices()`.

### Источники звуков в движке

| Источник | Канал | Механика | Источник кода |
|---|---|---|---|
| `UnitDef.sounds.{ok,select,arrived,build,activate,deactivate,cant,underattack}` | `UnitReply` (select/ok), `General` (arrived/activate/deactivate/build) | `GuiSoundSet`, случайный выбор варианта | `UnitDefHandler.cpp`, `Unit.cpp` |
| `WeaponDef.soundStart` | `Battle` | `CWeapon::Fire` → `PlayRandomSample(weaponDef->fireSound, owner)` (с учётом `soundTrigger`) | `WeaponDef.cpp`, `Weapon.cpp` |
| `WeaponDef.soundHitDry` / `soundHitWet` | `Battle` | `CGameHelper::Explosion`; выбор по флагам высоты (`CEG_SPWF_WATER\|UNDERWATER`) | `GameHelper.cpp` |
| `COB` `PLAY_SOUND` | `General` | Видимость `p3` (0 ALOS, 1 LOS, 2 ALOS\|radar, 3 LOS\|radar, 4 all, 5 allies, 6 team, 7 enemies), громкость `p2/COBSCALE`, `p4` — 3D/2D | `UnitScript.cpp` |
| `CCobInstance::PlayUnitSound` | `UnitReply` | Вызов из скриптов/движка (например, `ok`/`select` через Lua-скрипты) | `CobInstance.cpp` |
| `Spring.PlaySoundFile` | любой из 5, default `General` | `SoundItem` по имени из `sounds.lua` или сырой файл | `LuaUnsyncedCtrl.cpp` |
| `Spring.PlaySoundStream` | `BGMusic` | Поток OGG/MP3 | `LuaUnsyncedCtrl.cpp` |

> `VERIFIED_SOURCE`: `UnitDef.sounds.repair` и `sounds.working` присутствуют в `UnitDef::SoundStruct` и возвращаются `UnitDefs` в Lua, но `UnitDefLoadSounds` их не читает — они всегда пустые (`PARTIAL`/недоделанная функциональность).

## Практическая реализация

Добавим собственный звук выстрела и UI-клик, проиграем их из Lua и проверим.

### Шаг 1. Подготовьте аудиофайлы

Положите файлы в VFS вашего мода, например:

```text
LuaUI/sounds/ui_click.wav      # WAV PCM 8/16-bit, 1-2 канала
sounds/weapons/my_shot.ogg     # OGG Vorbis, 1-2 канала
```

Формат определяется **по расширению** (первая буква: `w` — WAV, `o` — OGG, `m` — MP3). Поддерживаются только WAV PCM (не float/ADPCM/24-bit), OGG Vorbis (1-2 канала) и MP3 (1-2 канала); FLAC/Opus/AAC/5.1 не поддерживаются. Для 3D-звука используйте моно-файлы (OpenAL позиционирует только моно). Подробности — в [formats.md](formats.md).

### Шаг 2. Опишите звуки в `gamedata/sounds.lua`

Создайте или дополните `gamedata/sounds.lua`:

```lua
return {
    SoundItems = {
        UiClick = {
            file = "LuaUI/sounds/ui_click.wav",
            gain = 0.8,
            in3d = false,
            priority = 5,
            maxconcurrent = 4,
        },
        MyShot = {
            file = "sounds/weapons/my_shot.ogg",
            gain = 1.0,
            gainmod = 0.05,
            pitch = 1.0,
            pitchmod = 0.08,
            maxdist = 20000,
            rolloff = 1.0,
            priority = 1,
            maxconcurrent = 12,
            in3d = true,
        },
        -- профиль для сырых файлов, которых нет в SoundItems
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

- Ключ `default` не подмешивается к остальным записям — он используется только для сырых файлов, переданных по пути (`GetSoundId` не нашёл имя и трактует строку как путь).
- Ключ `preload` (любое значение) загружает буфер сразу при разборе файла; без него загрузка ленивая при первом воспроизведении.
- `looptime` — конечная длительность в миллисекундах: звук играет с `AL_LOOPING` и останавливается по истечении времени; бесконечного цикла средствами одного `SoundItem` нет.

### Шаг 3. Проиграйте звук из Lua

Звуковые функции предназначены для unsynced-контекста (LuaUI/виджеты/unsynced-гаджеты):

```lua
-- LuaUI/Widgets/sound_test.lua (иллюстрация, PARTIAL)
function widget:Initialize()
    -- 2D UI-звук: канал "ui" — третий аргумент
    local ok1 = Spring.PlaySoundFile("UiClick", 0.9, "ui")

    -- 3D-звук в точке (1000, 50, 800) со скоростью (0,0,0): канал "battle" — 9-й аргумент
    local ok2 = Spring.PlaySoundFile("MyShot", 1.0, 1000, 50, 800, 0, 0, 0, "battle")

    Spring.Echo("UiClick:", ok1, "MyShot:", ok2)
end

function widget:KeyPress(key)
    if key == 32 then -- пример: Space
        Spring.StopSoundByFilename("MyShot")
    end
end
```

Аргументы `PlaySoundFile(soundfile, volume, x, y, z, vx, vy, vz, channel)`: без позиции канал передаётся третьим аргументом (`SoundItem, volume, "ui"`); с позицией без скорости — шестым (`..., x, y, z, "battle"`); с позицией и скоростью — девятым (`..., x, y, z, vx, vy, vz, "battle"`). Неизвестный канал в `PlaySoundFile` не ошибка — используется `General`; в `StopSoundByFilename` неизвестный канал вызывает Lua error.

### Шаг 4. Проверьте результат

1. Запустите игру с вашим модом. При старте `sounds.lua` должен загрузиться без ошибок; при отсутствии файла в логе будет `[Sound::GetSoundId] could not find sound "<name>"` или предупреждение декодера.
2. В LuaUI-виджете `Initialize` должны проиграться UI-клик и 3D-выстрел; `Spring.Echo` покажет `true` для обоих, если звук нашёлся.
3. Проверьте каналы: установите `snd_volui=0` в `springsettings.cfg` — клик должен замолчать, а выстрел на `Battle` остаться слышен. `Spring.PauseSoundStream()`/`StopSoundStream()` проверяются на потоке (см. [examples.md](examples.md)).
4. Если звука нет вообще, проверьте `Sound=true`, устройство (`Spring.GetSoundDevices()` и `snd_device`), громкость `snd_volmaster` и наличие файла в VFS (расширение и путь).

## Пример кода

Полные примеры (`sounds.lua`, UI/3D-звук, остановка, поток, EFX, звуки `UnitDef`/`WeaponDef`, `mapinfo.lua`, передача из synced-гаджета через `SendToUnsynced`) собраны в [examples.md](examples.md). Пример 3D-звука и потока:

```lua
-- 3D-выстрел на канале Battle
Spring.PlaySoundFile("GenericShot", 1.0, 1000, 50, 800, 0, 0, 0, "battle")

-- Поток музыки (только .ogg/.mp3), enqueue=true добавит в очередь
Spring.PlaySoundStream("music/track1.ogg", 0.6, false)
local playTime, totalTime = Spring.GetSoundStreamTime()
Spring.Echo(("stream: %.1f / %.1f s"):format(playTime, totalTime))
```

> `PlaySoundStream` возвращает `true` в unsynced-коде даже при отсутствии файла — ошибка будет только в логе `[MusicStream::Play] File doesn't exist`. Поток читает файл в память целиком и декодирует частями; одновременно играет один поток, остальные при `enqueue=true` ждут в очереди (до 10).

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `file` | `SoundItem` | string | обязателен | Путь к WAV/OGG/MP3 (VFS `SPRING_VFS_RAW_FIRST`); без него запись отбрасывается | `file = "sounds/shot.ogg"` |
| `gain` | `SoundItem` | float | `1.0` | Множитель громкости | `gain = 0.8` |
| `gainmod` | `SoundItem` | float | `0.0` | Случайный разброс громкости `±gainmod` (clamp `[0,1]`) | `gainmod = 0.05` |
| `pitch` | `SoundItem` | float | `1.0` | Множитель высоты тона | `pitch = 1.0` |
| `pitchmod` | `SoundItem` | float | `0.0` | Случайный разброс pitch (clamp `[0,1]`) | `pitchmod = 0.08` |
| `dopplerscale` | `SoundItem` | float | `1.0` | Множитель доплеровской скорости; `0` отключает доплер | `dopplerscale = 1.0` |
| `priority` | `SoundItem` | int | `0` | Приоритет при нехватке источников (больше = труднее вытеснить) | `priority = 2` |
| `maxconcurrent` | `SoundItem` | unsigned | `16` | Максимум одновременных проигрываний этого звука | `maxconcurrent = 12` |
| `maxdist` | `SoundItem` | float | `FLT_MAX` | Отсечка по расстоянию до слушателя (эльмы); 2D/relative не отсекается | `maxdist = 20000` |
| `rolloff` | `SoundItem` | float | `1.0` | Множитель `AL_ROLLOFF_FACTOR` (`5.0 * rolloff * heightRolloffModifier`) | `rolloff = 1.0` |
| `in3d` | `SoundItem` | bool | `true` | `true` — 3D-позиция; `false` — относительный (2D, без EFX) | `in3d = false` |
| `looptime` | `SoundItem` | unsigned мс | `0` | Если `>0`: играть с `AL_LOOPING` и остановить через `looptime` мс | `looptime = 3000` |
| `preload` | `SoundItem` | любой | нет | Наличие ключа сразу загружает буфер при разборе `sounds.lua` | `preload = true` |
| `channel` | `PlaySoundFile` | string | `"general"` | Канал: `general`, `battle`/`sfx`, `unitreply`/`voice`, `userinterface`/`ui` | `"battle"` |
| `volume` | `PlaySoundFile` | number | `1.0` | Громкость вызова (умножается на gain и громкость канала) | `0.9` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `PlaySoundFile` возвращает `false` | Имя не найдено в `SoundItems`, путь к файлу не существует, файл не декодировался или вызов из synced-контекста | Проверьте `infolog.txt` (`could not find sound`), расширение и путь в VFS; вызывайте из unsynced-виджета/гаджета |
| `PlaySoundFile` вернул `true`, но тишина | Звук отброшен лимитами канала/`maxconcurrent`/`maxdist`, `volume <= 0`, канал отключён, `Sound=false` или звук на другом канале с нулевой громкостью | Проверьте `snd_vol*`, `Sound=true`, `maxdist`, приоритет и `maxconcurrent`; временно поднимите `MaxSounds` |
| Звук играет не на том канале | Канал передан не тем по счёту аргументом | Без позиции канал — 3-й аргумент; с позицией — 6-й; с позицией и скоростью — 9-й |
| 3D-звук «плоский» или с предупреждением `Can not play non-mono` | Файл стерео (2 канала), а OpenAL позиционирует только моно | Используйте моно-файлы для `in3d=true` |
| `UnitDef.sounds.repair`/`working` не звучат | Эти поля не загружаются движком (`PARTIAL`) | Используйте другие поля или собственную логику `PlaySoundFile` |
| MP3 в `soundStart`/`soundHitDry` не играет | `CommonDefHandler::LoadSoundFile` ищет только `wav`/`ogg`; без расширения подставляет `.wav` | Опишите MP3 как `SoundItem` в `sounds.lua` и укажите его имя в теге |
| `StopSoundByFilename` не останавливает звук | Звук ещё не был загружен в `soundMap` (не вызывался `GetSoundId`) или неизвестный канал | Сначала воспроизведите/загрузите звук; канал должен быть допустимым |
| `PlaySoundStream` возвращает `true`, но музыки нет | Файл отсутствует/не OGG и не MP3 (WAV-поток не поддержан), или играет другой поток | Проверьте лог `[MusicStream::Play] File doesn't exist`; формат только `.ogg`/`.mp3` |
| `SetSoundEffectParams` ничего не меняет | Headless/`NO_SOUND` или устройство без EFX; неизвестный пресет игнорируется молча | Проверьте `Spring.GetSoundEffectParams() ~= nil`; используйте существующие имена пресетов и параметров |
| Попытка вызвать звук напрямую из synced-гаджета | Звуковые функции спроектированы как unsynced; в synced они возвращают `false`, а часть побочных эффектов не подавляется | Передавайте событие через глобальную `SendToUnsynced(...)` из synced-части в unsynced-гаджет/виджет |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Инициализация и каналы.** `CSound::Init` задаёт громкости каналов из конфига (`config * 0.01f`) и для `UnitReply` — `SetMaxConcurrent(1)`, `SetMaxEmits(1)`. Начальные лимиты `IAudioChannel`: `emitsPerFrame = 1000`, `maxConcurrentSources = 1024`, `volume = 1.0`. `CSound::NewFrame()` вызывает `UpdateFrame()` (сброс `emitsThisFrame = 0`) для `General`, `Battle`, `UnitReply`, `UserInterface`; `BGMusic` не сбрасывается. `MaxSounds` определяет размер пула `CSoundSource`.

    **Запуск звука (`AudioChannel::FindSourceAndPlay`):** `id == 0`/`volume <= 0`/канал `!enabled` → выход; `GetSoundItem(id)` null → счётчик пустых запросов; проверка `maxdist` (`pos.distance(listenerPos) > MaxDistance`) — для `relative` игнорируется с логом; лимит `emitsPerFrame`; при `curSources.size() >= maxConcurrentSources` вытесняется активный источник с минимальным `GetCurrentPriority()` (если новый приоритет выше); `GetNextBestSource()` ищет свободный источник или с минимальным приоритетом; `PlayAsync` кладёт запрос в очередь, фактический `Play` выполняет звуковой поток (`CSoundSource::Update`, ~30 Гц); `Play` останавливает старый источник и проверяет `SoundItem::PlayNow()` (`currentlyPlaying < maxconcurrent`). `GetCurrentPriority()`: стрим → `INT_MAX`; отложенный `asyncPlayItem` → его priority; активный `curPlayingItem` → его priority; свободен → `INT_MIN`.

    **3D и 2D (`CSoundSource::Play`).** `ELMOS_TO_METERS = 1/SQUARE_SIZE = 1/8`. `REFERENCE_DIST = 200` эльмов, `ROLLOFF_FACTOR = 5.0`. `AL_GAIN = volume * item->GetGain() * channel->volume`; `AL_PITCH = item->GetPitch() * globalPitch` (`PitchAdjust`: 0 → 1, 1 → `sqrt(speed)`, 2 → линейно); `AL_VELOCITY = velocity * dopplerscale * ELMOS_TO_METERS`. `looptime > 0`: `AL_LOOPING = TRUE`, `loopStop = now + msecs(looptime)`, остановка в `Update()`. Для `relative || !in3D`: `AL_SOURCE_RELATIVE = TRUE`, `AL_ROLLOFF_FACTOR = 0`, позиция перед слушателем, EFX-фильтры отключены. Для 3D: стерео-буфер вызывает предупреждение `Can not play non-mono`, `AL_POSITION = pos * ELMOS_TO_METERS`, `AL_REFERENCE_DISTANCE = 200 * ELMOS_TO_METERS = 25` м, `AL_ROLLOFF_FACTOR = 5.0 * rolloff * heightRolloffModifier`, EFX air absorption/auxiliary send/direct filter.

    **Слушатель (камера).** `myPos * ELMOS_TO_METERS` → `AL_POSITION`; `camHeight = max(1, myPos.y - GetHeightAboveWater(myPos.x, myPos.z))`, `rolloffMod = min(600 / camHeight, 1)`; `AL_ORIENTATION = {camDir, camUp}`; скорость слушателя не обновляется (код закомментирован, чтобы избежать доплер-артефактов при зуме/движении камеры); `AL_GAIN = snd_volmaster * 0.01f` (mute/iconified → 0).

    **Потоки.** `PlaySoundStream` вызывает `Channels::BGMusic->StreamPlay(file, volume, enqueue)`. Если уже есть `curStreamSrc` и `enqueue=true`, элемент `(path, volume)` кладётся в `streamQueue` (`MAX_STREAM_QUEUESIZE = 10`; при переполнении `resize(10); pop_back()` — «broken queue»); иначе берётся `GetNextBestSource()` и вызывается `CSoundSource::PlayStream`. `PlayStream` создаёт `MusicStream`, ставит `in3D=false`, `AL_GAIN=volume` без `channel->volume` на момент запуска (после `SetVolume` канала — `volume * channel->volume`), `AL_PITCH=globalPitch`, `AL_VELOCITY=0`, `AL_ROLLOFF_FACTOR=0`, `AL_SOURCE_RELATIVE=TRUE`; `MusicStream::Play` выбирает `Mp3Decoder` для `"mp3"`, иначе `OggDecoder` (assert для `"ogg"`; WAV не поддержан), читает файл целиком в память и декодирует в 2 OpenAL-буфера (`DECODE_BUFFER_SIZE = 512*1024`).

    **EFX.** `CEFX::Init(device)` проверяет `ALC_EXT_EFX`, наличие `AL_EFFECT_EAXREVERB`/`AL_FILTER_LOWPASS`, `maxSlots >= 1`, `maxSlotsPerSource >= 1`; создаёт `sfxSlot`, `sfxReverb`, `sfxFilter`; default-пресет — `outdoors_valley` (`efxPresets["default"] = eaxPresets["default"]`), `enabled = config.UseEFX`; `CommitEffects()` рассылает свойства в OpenAL и инкрементирует `updates` (`roomrollofffactor` учитывает `heightRolloffModifier`). `AL_AIR_ABSORPTION_FACTOR = snd_airAbsorption` (default 0.1, clamp в диапазон OpenAL). `EFXPresets.cpp` регистрирует ~100 пресетов в `eaxPresets` (`generic`, `room`, `cave`, `hangar`, `forest`, `mountains`, `underwater`, семейства `castle_*`, `factory_*`, `icepalace_*`, `spacestation_*`, `wooden_*`, `sport_*`, `prefab_*`, `dome_*`, `pipe_*`, `outdoors_*`, `mood_*`, `driving_*`, `city_*`, `dustyroom`, `chapel`, `smallwaterroom` и др.).

    **`mapinfo.lua` и баг `sound.reverb`.** `CMapInfo::ReadSound` читает `sound.preset` (имя в `eaxPresets`, default `"default"`) и `sound.passfilter` (`gainlf`, `gainhf`); строка `soundTable.SubTable("reverb");` просто отбрасывает результат, и следующий цикл снова читает `filterTable` — поэтому `sound.reverb` в pinned commit фактически не читается (`PARTIAL`). Реверб задаётся только пресетом/`SetSoundEffectParams`/`/tset snd_eaxpreset`.

    **Synced/unsynced-контекст.** `LuaUnsyncedCtrl` (включая `LoadSoundDef`, `PlaySoundFile`, `StopSoundByFilename`, `PlaySoundStream`, `StopSoundStream`, `PauseSoundStream`, `SetSoundStreamVolume`, `PreloadSoundItem`, `SetSoundEffectParams`) добавляется и в synced-, и в unsynced-обработчики Lua (`LuaHandleSynced.cpp`), т.е. технически функции зарегистрированы в обоих. Но они спроектированы как unsynced: возвращают `false` при `GetHandleSynced(L) == true`, а некоторые побочные действия (например, `PlaySoundFile` → `PlaySample`, `LoadSoundDef` → `LoadSoundDefs`, `StopSoundByFilename` → `StopSoundItem`) выполняются до проверки. `LuaUnsyncedRead` (`GetSoundDevices`, `GetSoundStreamTime`, `GetSoundEffectParams`) в synced-обработчик не добавляется вовсе. Штатный способ связать synced-событие со звуком — глобальная `SendToUnsynced(...)` (не `Spring.SendToUnsynced`).

    **Ограничения.** Нет 3D-позиционирования стерео; `looptime` — конечная длительность (мс), а не бесконечный цикл; `UnitReply` пропускает не более 1 звука за кадр и держит 1 источник; EFX глобальный, не позиционный; на headless/`NO_SOUND` EFX и Lua EFX-функции недоступны (`GetSoundEffectParams` → `nil`, `SetSoundEffectParams` — no-op); нет Lua API для изменения параметров `SoundItem` после загрузки и для событий «звук доиграл».

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [ISound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L24-L152), [ISoundChannels.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISoundChannels.h#L10-L16), [IAudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/IAudioChannel.cpp#L5-L11) — фасад, каналы, лимиты.
    - [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L95-L129), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L914-L1114) — OpenAL, слушатель, потоки, конфиг.
    - [SoundItem.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.h#L13-L69), [SoundItem.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.cpp#L13-L94), [SoundBuffer.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.h#L15-L84) — параметры и буферы.
    - [AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L21-L198), [SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L79-L408) — запуск, приоритеты, 3D/2D, стрим.
    - [MusicStream.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L32-L89) — потоковое чтение.
    - [EFX.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L17-L262), [EFXPresets.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFXPresets.cpp#L14-L220) — EFX и пресеты.
    - [UnitDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L154-L203), [WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L578-L608), [GameHelper.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L336-L354) — звуки юнитов/оружия.
    - [UnitScript.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1319), [CobInstance.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L759-L763) — COB `PLAY_SOUND`/`UnitReply`.
    - [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L777-L1073), [LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3686-L3802), [LuaHandleSynced.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L132-L134), [LuaHandleSynced.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L508-L511) — Lua API и регистрация в synced/unsynced.
    - [MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L482-L543) — чтение `mapinfo.sound`.

    Статус: архитектура, параметры и баги — `VERIFIED_SOURCE` по коду pinned commit; примеры и Lua-фрагменты — `PARTIAL` (иллюстрация API, не запускались в движке в рамках документации).

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaUnitDefs.cpp#L418-L434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L418-L434)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L824-L884`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L824-L884)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L908-L929`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L908-L929)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L3686-L3704`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3686-L3704)
    - [`rts/Sim/Units/Unit.cpp#L2395-L2420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2395-L2420)
    - [`rts/Sim/Units/UnitDef.h#L369-L381`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L369-L381)
    - [`rts/Sim/Units/UnitDefHandler.cpp#L154-L167`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L154-L167)
    - [`rts/Sim/Weapons/Weapon.cpp#L1290-L1295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1290-L1295)
    - [`rts/System/Sound/ISound.cpp#L24-L41`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L24-L41)
    - [`rts/System/Sound/ISound.cpp#L45-L64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L45-L64)
    - [`rts/System/Sound/ISound.cpp#L55-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L55-L103)
    - [`rts/System/Sound/OpenAL/EFX.cpp#L49-L171`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L49-L171)
    - [`rts/System/Sound/OpenAL/MusicStream.h#L20-L75`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.h#L20-L75)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1172-L1199`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1172-L1199)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L122)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L325-L398`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L325-L398)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L570-L675`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L570-L675)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L63-L66`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L63-L66)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L826-L850`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L826-L850)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L95-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L95-L103)

## Связанные материалы

- [formats.md](formats.md) — поддерживаемые форматы файлов (WAV/OGG/MP3), ограничения декодеров, потоковое воспроизведение.
- [sounddefs.md](sounddefs.md) — `gamedata/sounds.lua` / `Spring.LoadSoundDef`, поля `SoundItem`, `default`, `preload`, разрешение имён и путей, UnitDef/WeaponDef звуки.
- [spatial-and-channels.md](spatial-and-channels.md) — каналы, лимиты, приоритеты, 3D-позиция/скорость/доплер/rolloff, `looptime`, EFX и слушатель.
- [lua-audio.md](lua-audio.md) — полный Lua API звука, каналы, `SetSoundEffectParams`, пресеты EFX.
- [examples.md](examples.md) — практические примеры: `sounds.lua`, воспроизведение, музыкальный поток, EFX, звуки UnitDef/WeaponDef, `mapinfo.lua`.
- [maps/mapinfo.md](../maps/mapinfo.md#звук-карты-sound) — `sound.preset` / `sound.passfilter` в `mapinfo.lua`.

## Следующий шаг

[Перейти к разделу «Мультиплеер» →](../multiplayer/index.md)

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Шейдеры](../shaders/index.md){ .md-button }

[Далее: Мультиплеер →](../multiplayer/index.md){ .md-button .md-button--primary .lesson-next }

</div>
