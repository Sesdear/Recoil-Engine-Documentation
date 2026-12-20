# Каналы, приоритеты, 3D-пространство и EFX

Страница описывает, как в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) работают каналы звука, лимиты и приоритеты источников, 3D-позиционирование, доплер, потоковое аудио и EFX. Сначала — практическая проверка и таблицы, затем — правила запуска, формулы и внутреннее устройство.

## Что это такое

Каждый звук запускается на одном из **пяти каналов** (`BGMusic`, `General`, `Battle`, `UnitReply`, `UserInterface`), у каждого своя громкость и лимиты. Канал выделяет источник (`CSoundSource`) из пула (`MaxSounds`), применяет громкость/приоритет/`maxdist`/`maxconcurrent`, а для 3D-звуков настраивает OpenAL-позицию, скорость, rolloff и EFX-фильтры. Слушатель — камера.

## Зачем это нужно

- `Battle` не должен «съедаться» одновременными выстрелами и взрывами сильнее, чем нужно.
- `UnitReply` (голос юнита) жёстко ограничен (1 звук за кадр/1 источник), чтобы подтверждения приказов не превращались в кашу.
- 3D-звуки затухают с расстоянием и учитывают скорость (доплер), а 2D/UI-звуки играют в центре без затухания.
- EFX задаёт глобальную реверберацию/фильтр (пещера, под водой, лес).

## Практическая проверка

```lua
-- Проверить звук на канале Battle и громкость/3D (иллюстрация, PARTIAL)
Spring.PlaySoundFile("GenericShot", 1.0, 1000, 50, 800, 0, 0, 0, "battle")
-- 2D-звук на канале UnitReply (голос)
Spring.PlaySoundFile("AckSound", 0.8, "unitreply")
-- EFX: получить параметры и сменить пресет
local params = Spring.GetSoundEffectParams()
Spring.Echo("EFX available:", params ~= nil)
Spring.SetSoundEffectParams("cave")
```

Что проверить в игре:

1. Громкость канала: установите `snd_volbattle = 0` в `springsettings.cfg` (или через настройки) — выстрелы на `Battle` замолкнут, UI/ответы останутся.
2. `maxdist`: запустите 3D-звук далеко от камеры — при превышении `maxdist` он не заиграет; 2D-звук (`relative`) не отсекается.
3. `looptime`: звук с `looptime = 3000` играет ~3 с и останавливается (не бесконечный цикл).
4. EFX: `Spring.GetSoundEffectParams()` вернёт `nil` на headless/`NO_SOUND` или при отсутствии EFX; иначе — таблицу `passfilter`/`reverb`.

## Каналы

| Канал (`Channels::`) | Строки Lua (`ParseSoundChannel`) | Громкость (`CONFIG`) | Лимиты (init) | Где используется |
|---|---|---|---|---|
| `BGMusic` | **нет** (только стрим через `PlaySoundStream`) | `snd_volmusic = 100` | `maxConcurrentSources = 1024`, `emitsPerFrame = 1000` (default) | `MusicStream` (OGG/MP3) |
| `General` | `"general"` | `snd_volgeneral = 100` | default | ответы юнитов (`arrived/activate/deactivate/build`), COB `PLAY_SOUND` |
| `Battle` | `"battle"`, `"sfx"` | `snd_volbattle = 100` | default | выстрелы/взрывы оружия |
| `UnitReply` | `"unitreply"`, `"voice"` | `snd_volunitreply = 100` | `maxConcurrent = 1`, `maxEmits = 1` | `select`/`ok`, `CCobInstance::PlayUnitSound` |
| `UserInterface` | `"userinterface"`, `"ui"` | `snd_volui = 100` | default | звуки интерфейса |

- Default-лимиты: `volume = 1.0`, `enabled = true`, `maxConcurrentSources = 1024`, `emitsPerFrame = 1000`.
- При инициализации `CSound::Init` выставляет громкости каналов из конфига (`config * 0.01f`) и для `UnitReply` — `SetMaxConcurrent(1)`, `SetMaxEmits(1)`.
- `CSound::NewFrame()` вызывает `UpdateFrame()` (сброс `emitsThisFrame = 0`) для `General`, `Battle`, `UnitReply`, `UserInterface`; **`BGMusic` не сбрасывается** (не критично, т.к. стрим не использует `emitsThisFrame`).
- `SetVolume` обновляет громкость всех активных источников канала (`src->UpdateVolume()`).
- `Enable(false)` устанавливает громкость 0 и блокирует новые `FindSourceAndPlay`; `Enable(true)` возвращает `enabled = true`, но **не восстанавливает** громкость (`SetVolume` вызвать отдельно).

## Правила запуска (`AudioChannel::FindSourceAndPlay`)

1. `id == 0` или `volume <= 0` → не играть.
2. Канал `!enabled` → не играть.
3. `sound->GetSoundItem(id)` null → `sound->numEmptyPlayRequests++` и выход.
4. **Максимальная дистанция**: `pos.distance(sound->GetListenerPos()) > sndItem->MaxDistance()`:
   - если `relative == false` → звук не запускается;
   - если `relative == true` → пишется лог `maximum distance ignored for relative playback of sound-item "<name>"` и звук всё равно играет.
   `MaxDistance()` = `maxdist` из `SoundItem` (default `FLT_MAX`); расстояние считается в эльмах.
5. **Лимит эмиссий за кадр**: `emitsThisFrame >= emitsPerFrame` → выход; иначе `emitsThisFrame++`. (`NewFrame` вызывается раз в игровой кадр; для `UnitReply` лимит 1.)
6. **Лимит одновременных источников канала**: если `curSources.size() >= maxConcurrentSources`, ищется активный источник с минимальным `GetCurrentPriority()`:
   - если источник не найден или его приоритет `> newPriority` — выход (новый звук отбрасывается);
   - иначе самый низкоприоритетный источник останавливается (`src->Stop()`).
7. `GetNextBestSource()`: ищет свободный источник (`!IsPlaying(false)`), иначе — источник с наименьшим `GetCurrentPriority()`.
   Если источника нет или `sndSource->GetCurrentPriority() >= sndItem->GetPriority()` — выход.
8. `PlayAsync(channel, id, pos, velocity, volume, priority, relative)` — кладёт запрос в `asyncPlayItem`; фактический `Play` выполняет звуковой поток в `CSoundSource::Update()` (обновление ~30 Гц).
9. `GetCurrentPriority()`:
   - стрим (`curStream`) → `INT_MAX` (никогда не вытесняется обычными звуками);
   - есть отложенный `asyncPlayItem` → его `priority`;
   - активный `curPlayingItem` → его `priority`;
   - свободен → `INT_MIN`.
10. При `Play` источник сначала останавливается (`Stop()` → `StopPlay()` уменьшает `currentlyPlaying` старого `SoundItem`), затем проверяется `item->PlayNow()` (лимит `maxconcurrent`); если лимит достигнут — звук не играет.

`PlaySample`-перегрузки:

- `PlaySample(id, volume)` → `relative = true`, позиция `-FwdVector` (фактически 2D/центр);
- `PlaySample(id, pos, volume)` → `relative = false`, скорость `ZeroVector`;
- `PlaySample(id, pos, velocity, volume)` → 3D с доплером;
- `PlaySample(id, obj, volume)` → позиция/скорость `CWorldObject`.

`PlayRandomSample(GuiSoundSet, obj/pos/vel)`:

- 0 звуков — выход; 1 — индекс 0; иначе `guRNG.NextInt(NumSounds)` (unsynced RNG).
- Громкость берётся из `soundSet.getVolume(idx)` (переданная в `UnitDef.sounds.*.volume`), затем умножается на `volume * gain * channel.volume` в `CSoundSource::Play`.

## 3D-пространство и параметры источника

`ELMOS_TO_METERS = 1/SQUARE_SIZE = 1/8` — мир переводится в метры (1 клетка heightmap = 8 эльмов = 1 метр).

`CONST` в `SoundSource.cpp`: `REFERENCE_DIST = 200.0f` эльмов, `ROLLOFF_FACTOR = 5.0f`.

В `CSoundSource::Play(channel, item, pos, velocity, volume, relative)`:

- **Громкость**: `AL_GAIN = volume * item->GetGain() * channel->volume`; `item->GetGain()` уже включает случайный `gainmod`.
- **Pitch**: `AL_PITCH = item->GetPitch() * globalPitch`; `globalPitch` меняется `PitchAdjust` в зависимости от конфига (0 — 1, 1 — `sqrt(speed)`, 2 — линейно).
- **Доплер**: `AL_VELOCITY = velocity * dopplerscale * ELMOS_TO_METERS`. Если `dopplerscale = 0`, вклад скорости нулевой.
- **Зацикливание**: `AL_LOOPING = (looptime > 0)`. При `looptime > 0` запоминается `loopStop = now + msecs(looptime)`; в `Update()` источник останавливается, когда `spring_gettime() > loopStop` (`|| !IsPlaying`). Т.е. звук играет не дольше `looptime` мс и затем останавливается (а не бесконечно).
- **2D / relative** (`relative || !item->in3D`):
  - `AL_SOURCE_RELATIVE = TRUE`;
  - `AL_ROLLOFF_FACTOR = 0`;
  - `AL_POSITION = (0, 0, -1 * ELMOS_TO_METERS)` (перед слушателем);
  - EFX-фильтры отключены (`AL_AUXILIARY_SEND_FILTER = NULL`, `AL_DIRECT_FILTER = NULL`);
  - для не-3D `SoundItem` (`in3d = false`) `maxdist`-проверка игнорируется при `relative = true`.
- **3D**:
  - если у буфера `channels > 1` — предупреждение `Can not play non-mono "<file>" in 3d.` (OpenAL позиционирует только моно; воспроизведение не блокируется);
  - `AL_SOURCE_RELATIVE = FALSE`, `AL_POSITION = pos * ELMOS_TO_METERS`;
  - `AL_REFERENCE_DISTANCE = 200 * ELMOS_TO_METERS = 25` м (задаётся в конструкторе `CSoundSource` и на части платформ переустанавливается в `Play`);
  - `AL_ROLLOFF_FACTOR = 5.0 * item->rolloff * heightRolloffModifier`; `heightRolloffModifier = curHeightRolloffModifier` на момент запуска и обновляется в `Update()`, когда слушатель меняет высоту;
  - EFX: `AL_AIR_ABSORPTION_FACTOR = efx.GetAirAbsorptionFactor()`, `AL_AUXILIARY_SEND_FILTER = efx.sfxSlot`, `AL_DIRECT_FILTER = efx.sfxFilter`.

### Слушатель (камера)

`CSound::UpdateListenerReal()`:

- `myPos * ELMOS_TO_METERS` → `alListener3f(AL_POSITION)`.
- `camHeight = max(1, myPos.y - CGround::GetHeightAboveWater(myPos.x, myPos.z))` (эльмы); `rolloffMod = min(600 / camHeight, 1)` — чем выше камера, тем меньше rolloff (слышно дальше); передаётся в `CSoundSource::SetHeightRolloffModifier` и `efx.SetHeightRolloffModifer`.
- `alListenerfv(AL_ORIENTATION, {camDir, camUp})`.
- **Скорость слушателя не обновляется** — код вычисления `AL_VELOCITY` для слушателя закомментирован, чтобы избежать доплер-артефактов при движении/зуме камеры; при этом скорость источников всё равно учитывается OpenAL.
- `AL_GAIN` слушателя = `snd_volmaster * 0.01f` (кроме mute/iconified → 0); `Mute()` переключает между 0 и `masterVolume`.

## Потоковое аудио (`AudioChannel::StreamPlay`, `MusicStream`)

- `StreamPlay(path, volume, enqueue)`:
  - если канал `!enabled` — выход;
  - если уже есть `curStreamSrc` и `enqueue = true`: элемент `(path, volume)` кладётся в `streamQueue`; при размере `> MAX_STREAM_QUEUESIZE = 10` очередь обрезается (`resize(10); pop_back()` — в коде помечено как `broken queue`, фактически может теряться новый или последний элемент);
  - иначе берётся `curStreamSrc = sound->GetNextBestSource()` (может быть `nullptr`, если нет свободных/подходящих источников — тогда стрим не играет), добавляется в `curSources`, вызывается `CSoundSource::PlayStream`.
- `SoundSourceFinished(sndSource)`: если завершился стрим-источник и очередь не пуста — запускает следующий (`StreamPlay(front, false)`), иначе `curStreamSrc = nullptr`; удаляет источник из `curSources`.
- `PlayStream`:
  - останавливает текущий источник (`Stop()`), создаёт `MusicStream` при необходимости;
  - `in3D = false`, отключает EFX-фильтры;
  - `AL_POSITION = 0`, `AL_GAIN = volume` (**без** `channel->volume` на момент запуска; см. ниже), `AL_PITCH = globalPitch`, `AL_VELOCITY = 0`, `AL_ROLLOFF_FACTOR = 0`, `AL_SOURCE_RELATIVE = TRUE`;
  - `AL_BUFFER = AL_NONE`; `curStream->Play(file, volume, id)`; `curStream->Update()`.
- `SetVolume` канала `BGMusic` вызывает `UpdateVolume()` у активных источников; для `curStream` он ставит `AL_GAIN = curVolume * curChannel->volume`. Т.е. до изменения громкости канала/мастера начальный gain стрима равен переданному `volume`; после `SetSoundStreamVolume`/изменения `snd_volmusic` — `volume * channel.volume`. `VERIFIED_SOURCE` (нюанс/`PARTIAL` по ожиданиям).
- `StreamPause()` переключает паузу (`TogglePause`, `alSourcePause`/`alSourcePlay`); `StreamStop()` вызывает `Stop()` у `curStreamSrc`; `StreamGetTime()`/`StreamGetPlayTime()` возвращают общую длительность и проигранное время (`totalTime`/`msecsPlayed`).
- Один поток — один OpenAL source; несколько одновременных потоков возможны только если использовать разные каналы/источники, но публичный Lua API `PlaySoundStream` использует только `BGMusic` (один текущий + очередь до 10).

## EFX (reverb + lowpass filter)

`CEFX::Init(device)`:

- проверяет `alcIsExtensionPresent(device, "ALC_EXT_EFX")`;
- проверяет доступность `AL_EFFECT_REVERB/EAXREVERB`, фильтров (`LOWPASS/HIGHPASS/BANDPASS`), число aux-slots (`maxSlots`) и `ALC_MAX_AUXILIARY_SENDS` (`maxSlotsPerSource`);
- требует `AL_EFFECT_EAXREVERB`, `AL_FILTER_LOWPASS`, `maxSlots >= 1`, `maxSlotsPerSource >= 1`; иначе `supported = false`;
- создаёт глобальный `sfxSlot` (AuxiliaryEffectSlot), `sfxReverb` (`AL_EFFECT_EAXREVERB`) и `sfxFilter` (`AL_FILTER_LOWPASS`);
- default preset — `outdoors_valley` (`efxPresets["default"] = eaxPresets[default_preset]`), `enabled = config.UseEFX` (default `true`); `CommitEffects()` применяет свойства к эффекту/фильтру;
- `AL_AIR_ABSORPTION_FACTOR = snd_airAbsorption` (default `0.1`), clamp в диапазон OpenAL (`AL_MIN..AL_MAX_AIR_ABSORPTION_FACTOR`).
- `SetPreset(name, verbose, commit)` ищет имя в `eaxPresets`; если не найдено — молча игнорирует; `CommitEffects()` рассылает `reverb_props_f/i/v` в OpenAL effect, учитывает `heightRolloffModifier` в `roomrollofffactor`, и `filter_props_f` — в filter; инкрементирует `updates`, чтобы источники обновили EFX-параметры при следующем `Update()`.

### Пресеты EFX

`EFXPresets.cpp` регистрирует ~100 пресетов (имена в `eaxPresets`):

- стандартные: `generic`, `paddedcell`, `room`, `bathroom`, `livingroom`, `stoneroom`, `auditorium`, `concerthall`, `cave`, `arena`, `hangar`, `carpettedhallway`, `hallway`, `stonecorridor`, `alley`, `forest`, `city`, `mountains`, `quarry`, `plain`, `parkinglot`, `sewerpipe`, `underwater`, `drugged`, `dizzy`, `psychotic`;
- семейства: `castle_*` (smallroom, shortpassage, mediumroom, longpassage, largeroom, hall, cupboard, courtyard, alcove), `factory_*`, `icepalace_*`, `spacestation_*`, `wooden_*`, `sport_*`, `prefab_*`, `dome_*`, `pipe_*`, `outdoors_*` (backyard, rollingplains, deepcanyon, creek, valley), `mood_*` (heaven, hell, memory), `driving_*`, `city_*` (streets, subway, museum, library, underpass, abandoned), плюс `dustyroom`, `chapel`, `smallwaterroom`.

Полный список — перебор ключей `eaxPresets` в `EFXPresets.cpp`; неизвестное имя пресета молча игнорируется `SetPreset`. `eaxPresets["default"]` указывает на `outdoors_valley`.

### Параметры EFX (имена для Lua)

`InitConversionTables` задаёт имена параметров для Lua/таблиц:

- `passfilter` (float): `gainlf`, `gainhf` (соответствуют `AL_LOWPASS_GAIN`, `AL_LOWPASS_GAINHF`).
- `reverb`:
  - float: `density`, `diffusion`, `gain`, `gainhf`, `gainlf`, `decaytime`, `decayhfratio`, `decaylfratio`, `reflectionsgain`, `reflectionsdelay`, `latereverbgain`, `latereverbdelay`, `echotime`, `echodepth`, `modtime`, `moddepth`, `airabsorptiongainhf`, `hfreference`, `lfreference`, `roomrollofffactor`;
  - bool: `decayhflimit`;
  - vector (три float): `reflectionspan`, `latereverbpan`.

## `mapinfo.lua`: `sound.preset` и `sound.passfilter`

`CMapInfo::ReadSound`:

- ищет `sound.preset` в `eaxPresets`; если найден — копирует его в `efxprops` (default `"default"`); если имя не найдено — оставляет `EAXSfxProps()` (нулевые/дефолтные значения).
- `sound.passfilter` — таблица; для каждого имени из `nameToALFilterParam` (`gainlf`, `gainhf`), если тип значения `NUMBER`, пишет `filterTable.GetFloat(name)` в `filter_props_f`.
- **Баг pinned commit (`PARTIAL`)**: строка `soundTable.SubTable("reverb");` просто вызывает `SubTable` и **отбрасывает результат**; следующий цикл снова читает `filterTable` (тот же `passfilter`), но уже для параметров reverb (`nameToALFilterParam`), поэтому `sound.reverb` из `mapinfo.lua` фактически **не читается**. Реверб в игре задаётся только `sound.preset` (и может быть изменён Lua `SetSoundEffectParams`).
- `efxprops` затем применяется при инициализации игры; проверка — `VERIFIED_SOURCE` по коду чтения.

## Пример кода

```lua
-- Установить пресет и переопределить фильтр (иллюстрация, PARTIAL)
Spring.SetSoundEffectParams({
    preset = "cave",
    passfilter = { gainlf = 1.0, gainhf = 0.6 },
    reverb = { decaytime = 2.5, reflectionsgain = 0.4, decayhflimit = true },
})
```

## Описание параметров

| Параметр | Где | Тип | По умолчанию | Назначение | Пример |
|---|---|---|---|---|---|
| `snd_volmaster` | `springsettings.cfg` | int | `60` | Общая громкость (0..200) | `snd_volmaster = 80` |
| `snd_volgeneral/battle/unitreply/ui/music` | `springsettings.cfg` | int | `100` | Громкость канала (0..200) | `snd_volbattle = 80` |
| `MaxSounds` | `springsettings.cfg` | int | `128` | Размер пула источников | `MaxSounds = 128` |
| `PitchAdjust` | `springsettings.cfg` | int | `0` | Подстройка pitch (0/1/2) | `PitchAdjust = 1` |
| `UseEFX` | `springsettings.cfg` | bool | `true` | Включить EFX | `UseEFX = true` |
| `snd_airAbsorption` | `springsettings.cfg` | float | `0.1` | `AL_AIR_ABSORPTION_FACTOR` | `snd_airAbsorption = 0.1` |
| `SoundItem.rolloff` | `sounds.lua` | float | `1.0` | Множитель rolloff (`5.0 * rolloff * heightRolloffModifier`) | `rolloff = 1.2` |
| `SoundItem.maxdist` | `sounds.lua` | float | `FLT_MAX` | Отсечка по дистанции (эльмы) | `maxdist = 20000` |
| `SoundItem.priority` | `sounds.lua` | int | `0` | Приоритет при нехватке источников | `priority = 2` |
| `SoundItem.maxconcurrent` | `sounds.lua` | unsigned | `16` | Максимум одновременных копий | `maxconcurrent = 12` |
| `SoundItem.in3d` | `sounds.lua` | bool | `true` | 3D или 2D | `in3d = false` |
| `SoundItem.looptime` | `sounds.lua` | unsigned мс | `0` | Длительность цикла до остановки | `looptime = 3000` |
| `SoundItem.dopplerscale` | `sounds.lua` | float | `1.0` | Множитель доплера | `dopplerscale = 0` |
| `sound.preset` | `mapinfo.lua` | string | `"default"` | EFX-пресет карты | `preset = "forest"` |
| `sound.passfilter.gainlf/gainhf` | `mapinfo.lua` | float | — | Параметры lowpass | `gainhf = 0.7` |

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Звук не играет при `PlaySoundFile(...) == true` | Лимит канала/`emitsPerFrame`/`maxconcurrent`, `maxdist`, `volume <= 0`, канал выключен, звук отброшен по приоритету | Проверьте `snd_vol*`, `MaxSounds`, `maxdist`, приоритет; временно отключите другие звуки |
| 3D-звук слышен одинаково на любой дистанции | `in3d = false` или `relative` (2D), либо `rolloff = 0`; `maxdist` для relative игнорируется | Используйте 3D-вызов с позицией и `in3d = true`; проверьте `rolloff`/`maxdist` |
| `maxdist` не отсекает 2D-звук | Для `relative` проверка расстояния игнорируется (в лог пишется `maximum distance ignored...`) | Используйте 3D-позицию, если нужна отсечка |
| Звук на `UnitReply` часто пропадает | Лимит `UnitReply`: 1 источник и 1 эмиссия за кадр | Не используйте `UnitReply` для частых звуков; выберите `Battle`/`General` |
| `looptime` не «бесконечный цикл» | `looptime` — конечная длительность в мс | Для бесконечного повтора перезапускайте звук из Lua |
| Стерео-файл в 3D не позиционируется | OpenAL позиционирует только моно; в логе `Can not play non-mono` | Используйте моно-файлы |
| EFX-параметры не применяются | Headless/`NO_SOUND`, устройство без EFX, или неизвестный пресет/ключ (игнорируется молча) | Проверьте `GetSoundEffectParams() ~= nil`; используйте корректные имена |
| `sound.reverb` в `mapinfo.lua` не работает | Баг pinned commit: `sound.reverb` не читается | Используйте `sound.preset`/`passfilter`, `SetSoundEffectParams` или `/tset` |
| Поток музыки сначала громкий/тихий, потом меняется | Начальный `AL_GAIN` стрима = переданному `volume` без `channel->volume`; после `SetVolume` — `volume * channel.volume` | Учитывайте при старте; задайте громкость после запуска |
| Очередь потоков теряет треки | `MAX_STREAM_QUEUESIZE = 10`, при переполнении `resize(10); pop_back()` («broken queue») | Не ставьте в очередь больше 10 треков; запускайте следующий вручную |
| Звук пропадает при движении камеры (доплер) | Скорость слушателя не обновляется (код закомментирован); скорость источников учитывается | Учитывайте; для стабильности задайте `dopplerscale = 0` |
| Пресет EFX не меняется | Неизвестное имя пресета игнорируется `SetPreset`; `UseEFX=false` | Проверьте список пресетов и настройку `UseEFX` |

## Ограничения

- Нет 3D-звука для стерео-буферов: OpenAL пространственно позиционирует только моно; для `in3d = true` движок лишь предупреждает о `channels > 1`.
- `looptime` — конечная длительность (мс), а не «loop forever»; для бесконечного цикла средствами движка без Lua-перезапуска нет (`UNSUPPORTED` для `looptime = -1` и т.п.; параметр беззнаковый).
- Приоритеты и лимиты каналов действуют на уровне `CSoundSource`; `UnitReply` пропускает не более 1 звука за кадр и держит не более 1 одновременного источника — частые `select`/`ok` будут отбрасываться/заменяться.
- `PlaySoundFile` с `relative` (без позиции) игнорирует `maxdist`; для 2D-звуков `in3d = false` также не позиционируются.
- EFX глобальный (один эффект/фильтр на весь мир), не позиционный; переключение пресета влияет на все 3D-источники.
- На headless/`NO_SOUND` EFX и Lua EFX-функции недоступны (`GetSoundEffectParams` → `nil`, `SetSoundEffectParams` — no-op).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Каналы/лимиты:** `IAudioChannel.cpp#L5-L11`, `IAudioChannel.h`; `Sound.cpp#L95-L103` (Init: громкости, UnitReply `1/1`), `#L1108-L1114` (`NewFrame`), `AudioChannel.cpp#L21-L46` (`SetVolume`/`Enable`).
    - **Запуск (`AudioChannel.cpp#L67-L133`):** проверки id/volume/enabled/empty; `pos.distance(listenerPos) > MaxDistance` (кроме relative, лог); `emitsThisFrame`; вытеснение при `maxConcurrentSources`; `GetNextBestSource` (`Sound.cpp#L262-L295`); `PlayAsync`; `GetCurrentPriority` (`SoundSource.cpp#L135-L147`: stream `INT_MAX`, async/active, free `INT_MIN`); `Play` → `StopPlay`/`PlayNow`.
    - **Перегрузки (`AudioChannel.cpp#L136-L154`):** `PlaySample(id, volume)` (relative, `-FwdVector`), `(id,pos,volume)` (ZeroVector), `(id,pos,vel,volume)`, `(id,obj,volume)`; `PlayRandomSample` (`#L157-L169`, `guRNG`).
    - **3D/2D (`SoundSource.cpp#L222-L308`):** `ELMOS_TO_METERS = 1/8`, `REFERENCE_DIST = 200`, `ROLLOFF_FACTOR = 5.0`; `AL_GAIN`/`AL_PITCH` (`Sound.cpp#L314-L323`); `AL_VELOCITY = velocity * dopplerscale * ELMOS_TO_METERS`; `AL_LOOPING`/`loopStop`; relative: `AL_SOURCE_RELATIVE=TRUE`, rolloff 0, позиция перед слушателем, EFX off; 3D: `AL_POSITION = pos*ELMOS_TO_METERS`, `AL_REFERENCE_DISTANCE = 25`, `AL_ROLLOFF_FACTOR = 5.0 * rolloff * heightRolloffModifier`, EFX send/filter.
    - **Слушатель (`Sound.cpp#L914-L952`):** `AL_POSITION = myPos*ELMOS_TO_METERS`; `camHeight = max(1, y - GetHeightAboveWater)`, `rolloffMod = min(600/camHeight, 1)`; `AL_ORIENTATION`; скорость слушателя не обновляется (код закомментирован); `AL_GAIN = snd_volmaster*0.01f` (mute → 0).
    - **Потоки (`AudioChannel.cpp#L172-L198`, `#L49-L64`; `SoundSource.cpp#L326-L408`):** `StreamPlay` (enabled, enqueue, `MAX_STREAM_QUEUESIZE = 10`, `GetNextBestSource`, `PlayStream`), `SoundSourceFinished`; `PlayStream` (`in3D=false`, EFX off, `AL_GAIN=volume` без channel volume, `AL_BUFFER=NONE`, `curStream->Play`); `SetVolume`/`UpdateVolume` (для стрима `curVolume * channel->volume`); `TogglePause`, `StreamStop`, `StreamGetTime`/`StreamGetPlayTime`.
    - **EFX (`EFX.cpp#L17-L262`, `EFXPresets.cpp#L14-L220`):** проверки расширений/слотов/фильтров, `sfxSlot`/`sfxReverb`/`sfxFilter`, default `outdoors_valley`, `enabled = UseEFX`, `AL_AIR_ABSORPTION_FACTOR`, `SetPreset` (неизвестное имя игнорируется), `CommitEffects` (`roomrollofffactor` с `heightRolloffModifier`, `updates++`), таблицы имён `filter/reverb` (`passfilter`: `gainlf`, `gainhf`; `reverb`: float/bool/vector).
    - **`mapinfo` (`MapInfo.cpp#L482-L543`):** `sound.preset` в `eaxPresets` (неизвестное → нулевые `EAXSfxProps`), `sound.passfilter` (`gainlf`/`gainhf` → `filter_props_f`), баг `SubTable("reverb")` отбрасывается.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/System/Sound/IAudioChannel.*`, `OpenAL/AudioChannel.*`, `SoundSource.*`, `Sound.cpp`, `SoundItem.*`, `MusicStream.*`, `EFX.*`, `EFXPresets.*`, `rts/Map/MapInfo.cpp`, `rts/Lua/LuaUnsyncedCtrl.cpp`, `LuaUnsyncedRead.cpp`; ссылки на строки — в C++-блоке выше.

    Статус: лимиты, формулы, EFX и баги — `VERIFIED_SOURCE`; пример и ожидания по громкости стрима — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L969-L975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L969-L975)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L3720-L3731`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3720-L3731)
    - [`rts/Map/MapInfo.cpp#L482-L542`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L482-L542)
    - [`rts/Sim/Misc/GlobalConstants.h#L42-L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L42-L45)
    - [`rts/System/Sound/IAudioChannel.cpp#L5-L11`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/IAudioChannel.cpp#L5-L11)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L136-L154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L136-L154)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L157-L169`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L157-L169)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L172-L198`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L172-L198)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L21-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L21-L35)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L38-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L38-L46)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L49-L64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L49-L64)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L67-L133`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L67-L133)
    - [`rts/System/Sound/OpenAL/EFX.cpp#L17`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L17)
    - [`rts/System/Sound/OpenAL/EFX.cpp#L206-L257`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L206-L257)
    - [`rts/System/Sound/OpenAL/EFX.cpp#L259-L262`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L259-L262)
    - [`rts/System/Sound/OpenAL/EFX.cpp#L49-L171`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L49-L171)
    - [`rts/System/Sound/OpenAL/EFX.cpp#L54-L56`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L54-L56)
    - [`rts/System/Sound/OpenAL/EFXPresets.cpp#L14-L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFXPresets.cpp#L14-L158)
    - [`rts/System/Sound/OpenAL/EFXPresets.cpp#L160-L220`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFXPresets.cpp#L160-L220)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1108-L1114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1108-L1114)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L262-L295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L262-L295)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L314-L323`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L314-L323)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L330-L335`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L330-L335)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L400-L410`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L400-L410)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L843-L849`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L843-L849)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L914-L952`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L914-L952)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L95-L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L95-L103)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L101-L102`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L101-L102)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L135-L147`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L135-L147)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L222-L308`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L222-L308)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L24-L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L24-L25)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L244-L246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L244-L246)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L265-L279`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L265-L279)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L326-L358`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L326-L358)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L395-L408`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L395-L408)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L79-L120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L79-L120)

## Связанные материалы

- [audio/index.md](index.md) — обзор звука и конфигурация.
- [formats.md](formats.md) — форматы и потоковое воспроизведение.
- [sounddefs.md](sounddefs.md) — `sounds.lua` и `SoundItem`.
- [lua-audio.md](lua-audio.md) — Lua API звука.
- [examples.md](examples.md) — примеры EFX и потока.

## Следующий шаг

[Lua API звука →](lua-audio.md)
