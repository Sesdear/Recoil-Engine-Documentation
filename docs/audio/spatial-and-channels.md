# Каналы, приоритеты, 3D-пространство и EFX

Источники: `rts/System/Sound/IAudioChannel.*`, `IAudioChannel.h`, `OpenAL/AudioChannel.*`, `SoundSource.*`, `Sound.cpp`, `SoundItem.*`, `MusicStream.*`, `EFX.*`, `EFXPresets.*`, `rts/Map/MapInfo.cpp`, `rts/Lua/LuaUnsyncedCtrl.cpp`, `LuaUnsyncedRead.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Каналы

| Канал (`Channels::`) | Строки Lua (`ParseSoundChannel`) | Громкость (`CONFIG`) | Лимиты (init) | Где используется |
|---|---|---|---|---|
| `BGMusic` | **нет** (только стрим через `PlaySoundStream`) | `snd_volmusic=100` | `maxConcurrentSources=1024`, `emitsPerFrame=1000` (default) | `MusicStream` (OGG/MP3) |
| `General` | `"general"` | `snd_volgeneral=100` | default | ответы юнитов (`arrived/activate/deactivate/build`), COB `PLAY_SOUND` |
| `Battle` | `"battle"`, `"sfx"` | `snd_volbattle=100` | default | выстрелы/взрывы оружия |
| `UnitReply` | `"unitreply"`, `"voice"` | `snd_volunitreply=100` | `maxConcurrent=1`, `maxEmits=1` | `select`/`ok`, `CCobInstance::PlayUnitSound` |
| `UserInterface` | `"userinterface"`, `"ui"` | `snd_volui=100` | default | звуки интерфейса |

- Default-лимиты: `volume=1.0`, `enabled=true`, `maxConcurrentSources=1024`, `emitsPerFrame=1000` ([IAudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/IAudioChannel.cpp#L5-L11)).
- При инициализации `CSound::Init` выставляет громкости каналов из конфига (`config * 0.01f`) и для `UnitReply` — `SetMaxConcurrent(1)`, `SetMaxEmits(1)` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L95-L103)).
- `CSound::NewFrame()` вызывает `UpdateFrame()` (сброс `emitsThisFrame=0`) для `General`, `Battle`, `UnitReply`, `UserInterface`; **`BGMusic` не сбрасывается** (не критично, т.к. стрим не использует `emitsThisFrame`) ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1108-L1114)).
- `SetVolume` обновляет громкость всех активных источников канала (`src->UpdateVolume()`) ([AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L21-L35), [SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L395-L408)).
- `Enable(false)` устанавливает громкость 0 и блокирует новые `FindSourceAndPlay`; `Enable(true)` возвращает `enabled=true`, но **не восстанавливает** громкость (`SetVolume` вызвать отдельно) ([AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L38-L46)).

## Правила запуска (`AudioChannel::FindSourceAndPlay`)

([AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L67-L133))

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
7. `GetNextBestSource()`: ищет свободный источник (`!IsPlaying(false)`), иначе — источник с наименьшим `GetCurrentPriority()` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L262-L295)).
   Если источника нет или `sndSource->GetCurrentPriority() >= sndItem->GetPriority()` — выход.
8. `PlayAsync(channel, id, pos, velocity, volume, priority, relative)` — кладёт запрос в `asyncPlayItem`; фактический `Play` выполняет звуковой поток в `CSoundSource::Update()` (обновление ~30 Гц, [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L843-L849), [SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L79-L120)).
9. `GetCurrentPriority()` ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L135-L147)):
   - стрим (`curStream`) → `INT_MAX` (никогда не вытесняется обычными звуками);
   - есть отложенный `asyncPlayItem` → его `priority`;
   - активный `curPlayingItem` → его `priority`;
   - свободен → `INT_MIN`.
10. При `Play` источник сначала останавливается (`Stop()` → `StopPlay()` уменьшает `currentlyPlaying` старого `SoundItem`), затем проверяется `item->PlayNow()` (лимит `maxconcurrent`); если лимит достигнут — звук не играет.

`PlaySample`-перегрузки ([AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L136-L154)):

- `PlaySample(id, volume)` → `relative=true`, позиция `-FwdVector` (фактически 2D/центр);
- `PlaySample(id, pos, volume)` → `relative=false`, скорость `ZeroVector`;
- `PlaySample(id, pos, velocity, volume)` → 3D с доплером;
- `PlaySample(id, obj, volume)` → позиция/скорость `CWorldObject`.

`PlayRandomSample(GuiSoundSet, obj/pos/vel)` ([AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L157-L169)):

- 0 звуков — выход; 1 — индекс 0; иначе `guRNG.NextInt(NumSounds)` (unsynced RNG).
- Громкость берётся из `soundSet.getVolume(idx)` (переданная в `UnitDef.sounds.*.volume`), затем умножается на `volume * gain * channel.volume` в `CSoundSource::Play`.

## 3D-пространство и параметры источника

`ELMOS_TO_METERS = 1/SQUARE_SIZE = 1/8` — мир переводится в метры (1 клетка heightmap = 8 эльмов = 1 метр) ([GlobalConstants.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L42-L45)).

`CONST` в `SoundSource.cpp`: `REFERENCE_DIST = 200.0f` эльмов, `ROLLOFF_FACTOR = 5.0f` ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L24-L25)).

В `CSoundSource::Play(channel, item, pos, velocity, volume, relative)` ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L222-L308)):

- **Громкость**: `AL_GAIN = volume * item->GetGain() * channel->volume`; `item->GetGain()` уже включает случайный `gainmod`.
- **Pitch**: `AL_PITCH = item->GetPitch() * globalPitch`; `globalPitch` меняется `PitchAdjust` в зависимости от `PitchAdjust` конфига (0 — 1, 1 — `sqrt(speed)`, 2 — линейно) ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L314-L323)).
- **Доплер**: `AL_VELOCITY = velocity * dopplerscale * ELMOS_TO_METERS`. Если `dopplerscale=0`, вклад скорости нулевой.
- **Зацикливание**: `AL_LOOPING = (looptime > 0)`. При `looptime > 0` запоминается `loopStop = now + msecs(looptime)`; в `Update()` источник останавливается, когда `spring_gettime() > loopStop` (`|| !IsPlaying`). Т.е. звук играет не дольше `looptime` мс и затем останавливается (а не бесконечно) ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L101-L102), [SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L244-L246)).
- **2D / relative** (`relative || !item->in3D`):
  - `AL_SOURCE_RELATIVE = TRUE`;
  - `AL_ROLLOFF_FACTOR = 0`;
  - `AL_POSITION = (0, 0, -1 * ELMOS_TO_METERS)` (перед слушателем);
  - EFX-фильтры отключены (`AL_AUXILIARY_SEND_FILTER = NULL`, `AL_DIRECT_FILTER = NULL`);
  - для не-3D `SoundItem` (`in3d=false`) `maxdist`-проверка игнорируется при `relative=true`.
- **3D**:
  - если у буфера `channels > 1` — предупреждение `Can not play non-mono "<file>" in 3d.` (OpenAL позиционирует только моно; воспроизведение не блокируется);
  - `AL_SOURCE_RELATIVE = FALSE`, `AL_POSITION = pos * ELMOS_TO_METERS`;
  - `AL_REFERENCE_DISTANCE = 200 * ELMOS_TO_METERS = 25` м (задаётся в конструкторе `CSoundSource` и на части платформ переустанавливается в `Play`);
  - `AL_ROLLOFF_FACTOR = 5.0 * item->rolloff * heightRolloffModifier`; `heightRolloffModifier = curHeightRolloffModifier` на момент запуска и обновляется в `Update()`, когда слушатель меняет высоту;
  - EFX: `AL_AIR_ABSORPTION_FACTOR = efx.GetAirAbsorptionFactor()`, `AL_AUXILIARY_SEND_FILTER = efx.sfxSlot`, `AL_DIRECT_FILTER = efx.sfxFilter` ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L265-L279)).

### Слушатель (камера)

`CSound::UpdateListenerReal()` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L914-L952)):

- `myPos * ELMOS_TO_METERS` → `alListener3f(AL_POSITION)`.
- `camHeight = max(1, myPos.y - CGround::GetHeightAboveWater(myPos.x, myPos.z))` (эльмы); `rolloffMod = min(600 / camHeight, 1)` — чем выше камера, тем меньше rolloff (слышно дальше); передаётся в `CSoundSource::SetHeightRolloffModifier` и `efx.SetHeightRolloffModifer`.
- `alListenerfv(AL_ORIENTATION, {camDir, camUp})`.
- **Скорость слушателя не обновляется** — код вычисления `AL_VELOCITY` для слушателя закомментирован (`/* ... */`), чтобы избежать доплер-артефактов при движении/зуме камеры; при этом скорость источников всё равно учитывается OpenAL.
- `AL_GAIN` слушателя = `snd_volmaster * 0.01f` (кроме mute/iconified → 0); `Mute()` переключает между 0 и `masterVolume` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L330-L335), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L400-L410)).

## Потоковое аудио (`AudioChannel::StreamPlay`, `MusicStream`)

- `StreamPlay(path, volume, enqueue)` ([AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L172-L198)):
  - если канал `!enabled` — выход;
  - если уже есть `curStreamSrc` и `enqueue=true`: элемент `(path, volume)` кладётся в `streamQueue`; при размере `> MAX_STREAM_QUEUESIZE=10` очередь обрезается (`resize(10); pop_back()` — в коде помечено как `broken queue`, фактически может теряться новый или последний элемент);
  - иначе берётся `curStreamSrc = sound->GetNextBestSource()` (может быть `nullptr`, если нет свободных/подходящих источников — тогда стрим не играет), добавляется в `curSources`, вызывается `CSoundSource::PlayStream`.
- `SoundSourceFinished(sndSource)` ([AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L49-L64)): если завершился стрим-источник и очередь не пуста — запускает следующий (`StreamPlay(front, false)`), иначе `curStreamSrc=nullptr`; удаляет источник из `curSources`.
- `PlayStream` ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L326-L358)):
  - останавливает текущий источник (`Stop()`), создаёт `MusicStream` при необходимости;
  - `in3D=false`, отключает EFX-фильтры;
  - `AL_POSITION=0`, `AL_GAIN=volume` (**без** `channel->volume` на момент запуска; см. ниже), `AL_PITCH=globalPitch`, `AL_VELOCITY=0`, `AL_ROLLOFF_FACTOR=0`, `AL_SOURCE_RELATIVE=TRUE`;
  - `AL_BUFFER=AL_NONE`; `curStream->Play(file, volume, id)`; `curStream->Update()`.
- `SetVolume` канала `BGMusic` вызывает `UpdateVolume()` у активных источников; для `curStream` он ставит `AL_GAIN = curVolume * curChannel->volume` ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L395-L408)). Т.е. до изменения громкости канала/мастера начальный gain стрима равен переданному `volume`; после `SetSoundStreamVolume`/изменения `snd_volmusic` — `volume * channel.volume`. `VERIFIED_SOURCE` (нюанс/`PARTIAL` по ожиданиям).
- `StreamPause()` переключает паузу (`TogglePause`, `alSourcePause`/`alSourcePlay`); `StreamStop()` вызывает `Stop()` у `curStreamSrc`; `StreamGetTime()`/`StreamGetPlayTime()` возвращают общую длительность и проигранное время (`totalTime`/`msecsPlayed`).
- Один поток — один OpenAL source; несколько одновременных потоков возможны только если использовать разные каналы/источники, но публичный Lua API `PlaySoundStream` использует только `BGMusic` (один текущий + очередь до 10).

## EFX (reverb + lowpass filter)

`CEFX::Init(device)` ([EFX.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L49-L171)):

- проверяет `alcIsExtensionPresent(device, "ALC_EXT_EFX")`;
- проверяет доступность `AL_EFFECT_REVERB/EAXREVERB`, фильтров (`LOWPASS/HIGHPASS/BANDPASS`), число aux-slots (`maxSlots`) и `ALC_MAX_AUXILIARY_SENDS` (`maxSlotsPerSource`);
- требует `AL_EFFECT_EAXREVERB`, `AL_FILTER_LOWPASS`, `maxSlots >= 1`, `maxSlotsPerSource >= 1`; иначе `supported=false`;
- создаёт глобальный `sfxSlot` (AuxiliaryEffectSlot), `sfxReverb` (`AL_EFFECT_EAXREVERB`) и `sfxFilter` (`AL_FILTER_LOWPASS`);
- default preset — `outdoors_valley` (`efxPresets["default"] = eaxPresets[default_preset]`), `enabled = config.UseEFX` (default true); `CommitEffects()` применяет свойства к эффекту/фильтру;
- `AL_AIR_ABSORPTION_FACTOR` = `snd_airAbsorption` (default 0.1), clamp в диапазон OpenAL (`AL_MIN..AL_MAX_AIR_ABSORPTION_FACTOR`) ([EFX.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L259-L262)).
- `SetPreset(name, verbose, commit)` ищет имя в `eaxPresets`; если не найдено — молча игнорирует; `CommitEffects()` рассылает `reverb_props_f/i/v` в OpenAL effect, учитывает `heightRolloffModifier` в `roomrollofffactor`, и `filter_props_f` — в filter; инкрементирует `updates`, чтобы источники обновили EFX-параметры при следующем `Update()` ([EFX.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L206-L257)).

### Пресеты EFX

`EFXPresets.cpp` регистрирует ~100 пресетов (имена в `eaxPresets`) ([EFXPresets.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFXPresets.cpp#L14-L158)):

- стандартные: `generic`, `paddedcell`, `room`, `bathroom`, `livingroom`, `stoneroom`, `auditorium`, `concerthall`, `cave`, `arena`, `hangar`, `carpettedhallway`, `hallway`, `stonecorridor`, `alley`, `forest`, `city`, `mountains`, `quarry`, `plain`, `parkinglot`, `sewerpipe`, `underwater`, `drugged`, `dizzy`, `psychotic`;
- семейства: `castle_*` (smallroom, shortpassage, mediumroom, longpassage, largeroom, hall, cupboard, courtyard, alcove), `factory_*`, `icepalace_*`, `spacestation_*`, `wooden_*`, `sport_*`, `prefab_*`, `dome_*`, `pipe_*`, `outdoors_*` (backyard, rollingplains, deepcanyon, creek, valley), `mood_*` (heaven, hell, memory), `driving_*`, `city_*` (streets, subway, museum, library, underpass, abandoned), плюс `dustyroom`, `chapel`, `smallwaterroom`.

Полный список — перебор ключей `eaxPresets` в `EFXPresets.cpp`; неизвестное имя пресета молча игнорируется `SetPreset`. `eaxPresets["default"]` указывает на `outdoors_valley` ([EFX.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L17), [EFX.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L54-L56)).

### Параметры EFX (имена для Lua)

`InitConversionTables` задаёт имена параметров для Lua/tables ([EFXPresets.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFXPresets.cpp#L160-L220)):

- `passfilter` (float): `gainlf`, `gainhf` (соответствуют `AL_LOWPASS_GAIN`, `AL_LOWPASS_GAINHF`).
- `reverb`:
  - float: `density`, `diffusion`, `gain`, `gainhf`, `gainlf`, `decaytime`, `decayhfratio`, `decaylfratio`, `reflectionsgain`, `reflectionsdelay`, `latereverbgain`, `latereverbdelay`, `echotime`, `echodepth`, `modtime`, `moddepth`, `airabsorptiongainhf`, `hfreference`, `lfreference`, `roomrollofffactor`;
  - bool: `decayhflimit`;
  - vector (три float): `reflectionspan`, `latereverbpan`.

### `mapinfo.lua`: `sound.preset` и `sound.passfilter`

`CMapInfo::ReadSound` ([MapInfo.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/MapInfo.cpp#L482-L542)):

- ищет `sound.preset` в `eaxPresets`; если найден — копирует его в `efxprops` (default `"default"`); если имя не найдено — оставляет `EAXSfxProps()` (нулевые/дефолтные значения).
- `sound.passfilter` — таблица; для каждого имени из `nameToALFilterParam` (`gainlf`, `gainhf`), если тип значения `NUMBER`, пишет `filterTable.GetFloat(name)` в `filter_props_f`.
- **Баг pinned commit (`PARTIAL`)**: строка `soundTable.SubTable("reverb");` (line 515) просто вызывает `SubTable` и **отбрасывает результат**; следующий цикл снова читает `filterTable` (тот же `passfilter`), но уже для параметров reverb (`nameToALFilterParam`), поэтому `sound.reverb` из `mapinfo.lua` фактически **не читается**. Реверб в игре задаётся только `sound.preset` (и может быть изменён Lua `SetSoundEffectParams`). Подробнее — [maps/mapinfo.md](../maps/mapinfo.md).
- `efxprops` затем применяется при инициализации игры (см. `MapInfo`/`Game`); проверка — `VERIFIED_SOURCE` по коду чтения.

## Ограничения

- Нет 3D-звука для стерео-буферов: OpenAL пространственно позиционирует только моно; для `in3d=true` движок лишь предупреждает о `channels > 1`.
- `looptime` — конечная длительность (мс), а не «loop forever»; для бесконечного цикла средствами движка без Lua-перезапуска нет (`UNSUPPORTED` для `looptime=-1` и т.п.; параметр беззнаковый).
- Приоритеты и лимиты каналов действуют на уровне `CSoundSource`; `UnitReply` пропускает не более 1 звука за кадр и держит не более 1 одновременного источника — частые `select`/`ok` будут отбрасываться/заменяться.
- `PlaySoundFile` с `relative` (без позиции) игнорирует `maxdist` (`maxdist` не отсекает 2D-звук); для 2D-звуков `in3d=false` также не позиционируются.
- EFX глобальный (один эффект/фильтр на весь мир), не позиционный; переключение пресета влияет на все 3D-источники.
- На headless/`NO_SOUND` EFX и Lua EFX-функции недоступны (`GetSoundEffectParams` → `nil`, `SetSoundEffectParams` — no-op) ([LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3720-L3731), [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L969-L975)).
