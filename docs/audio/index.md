# Звук в Recoil Engine

Обзор звуковой подсистемы Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Исходники: `rts/System/Sound/*` (OpenAL-реализация в `OpenAL/`), `rts/Lua/LuaUnsyncedCtrl.cpp`, `LuaUnsyncedRead.cpp`, `rts/Sim/Units/UnitDefHandler.cpp`, `rts/Sim/Weapons/WeaponDef.cpp`, `rts/Sim/Misc/CommonDefHandler.cpp`, `rts/Map/MapInfo.cpp`, `cont/base/springcontent/gamedata/sounds.lua`.

## Архитектура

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

- **`ISound` / `CSound`** — фасад звука; `CSound` использует OpenAL Soft (при необходимости выводит через SDL2 loopback, `UseSDLAudio=true` по умолчанию) ([ISound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L24-L41), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L570-L675)).
- **`SoundItem` / `SoundBuffer`** — описание звука (gain/pitch/priority/rolloff/...) и декодированный PCM-буфер OpenAL; один буфер может использоваться несколькими `SoundItem` ([SoundItem.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.h#L13-L69), [SoundBuffer.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.h#L15-L84)).
- **5 каналов** с независимой громкостью/лимитами: `BGMusic`, `General`, `Battle` (синоним `sfx`), `UnitReply` (синоним `voice`), `UserInterface` (синоним `ui`) ([ISoundChannels.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISoundChannels.h#L10-L16), [ISound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L45-L64)).
- **`CEFX`** — EAX reverb + lowpass filter через OpenAL EFX (если поддерживается; `UseEFX=true` по умолчанию) ([EFX.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/EFX.cpp#L49-L171)).
- **`MusicStream`** — потоковое декодирование OGG/MP3 в 2 OpenAL-буфера на канале `BGMusic` ([MusicStream.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L32-L89), [MusicStream.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.h#L20-L75)).
- **NULL-реализация** (`NullSound`, `NullAudioChannel`) используется при `Sound=false` и в headless/`NO_SOUND` сборках ([ISound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L55-L103)).

## Конфигурация (`springsettings.cfg`)

`CONFIG`-ключи из `ISound.cpp` ([ISound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L24-L41)):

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

Дополнительно `CSound` подписан на изменения `snd_eaxpreset` и `snd_filter` (пресет EFX и строка `"gainlf gainhf"` для lowpass) через `ConfigNotify` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L63-L66), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L325-L398)). `snd_device` меняет SDL-устройство на лету, если `UseSDLAudio=true`; без SDL — требует перезапуска. Список устройств доступен в Lua: `Spring.GetSoundDevices()` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1172-L1199), [LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3686-L3704)).

- Каналы: начальные лимиты `emitsPerFrame=1000`, `maxConcurrentSources=1024`, `volume=1.0` ([IAudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/IAudioChannel.cpp#L5-L11)); для `UnitReply` при инициализации ставятся `maxConcurrent=1`, `maxEmits=1` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L95-L103)).
- `MaxSounds` определяет число голосов `CSoundSource` (OpenAL source pool), которые затем распределяются между каналами/стримом ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L122), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L826-L850)).

## Источники звуков в движке

| Источник | Канал | Механика | Источник кода |
|---|---|---|---|
| `UnitDef.sounds.{ok,select,arrived,build,activate,deactivate,cant,underattack}` | `UnitReply` (select/ok), `General` (arrived/activate/deactivate/build) | `GuiSoundSet`, случайный выбор варианта | [UnitDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L154-L203), [Unit.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2395-L2420) |
| `WeaponDef.soundStart` | `Battle` | `CWeapon::Fire` → `PlayRandomSample(weaponDef->fireSound, owner)` (с учётом `soundTrigger`) | [WeaponDef.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L578-L608), [Weapon.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1290-L1295) |
| `WeaponDef.soundHitDry` / `soundHitWet` | `Battle` | `CGameHelper::Explosion`; выбор по флагам высоты (`CEG_SPWF_WATER\|UNDERWATER`) | [GameHelper.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L336-L354) |
| `COB` `PLAY_SOUND` | `General` | Видимость `p3` (0 ALOS, 1 LOS, 2 ALOS\|radar, 3 LOS\|radar, 4 all, 5 allies, 6 team, 7 enemies), громкость `p2/COBSCALE`, `p4` — 3D/2D | [UnitScript.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1319) |
| `CCobInstance::PlayUnitSound` | `UnitReply` | Вызов из скриптов/движка (например, `ok`/`select` через Lua-скрипты) | [CobInstance.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L759-L763) |
| `Spring.PlaySoundFile` | любой из 5, default `General` | `SoundItem` по имени из `sounds.lua` или сырой файл | [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L824-L884) |
| `Spring.PlaySoundStream` | `BGMusic` | Поток OGG/MP3 | [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L908-L929) |

> `VERIFIED_SOURCE`: `UnitDef.sounds.repair` и `sounds.working` присутствуют в `UnitDef::SoundStruct` и возвращаются `UnitDefs` в Lua, но `UnitDefLoadSounds` их не читает — они всегда пустые (`PARTIAL`/недоделанная функциональность) ([UnitDef.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L369-L381), [UnitDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L154-L167), [LuaUnitDefs.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L418-L434)).

## Разделы

- [formats.md](formats.md) — поддерживаемые форматы файлов (WAV/OGG/MP3), ограничения декодеров, потоковое воспроизведение.
- [sounddefs.md](sounddefs.md) — `gamedata/sounds.lua` / `Spring.LoadSoundDef`, поля `SoundItem`, `default`, `preload`, разрешение имён и путей, UnitDef/WeaponDef звуки.
- [spatial-and-channels.md](spatial-and-channels.md) — каналы, лимиты, приоритеты, 3D-позиция/скорость/доплер/rolloff, `looptime`, EFX и слушатель.
- [lua-audio.md](lua-audio.md) — полный Lua API звука (unsynced), каналы, `SetSoundEffectParams`, пресеты EFX.
- [examples.md](examples.md) — практические примеры: `sounds.lua`, воспроизведение, музыкальный поток, EFX, звуки UnitDef/WeaponDef, `mapinfo.lua`.
- [maps/mapinfo.md](../maps/mapinfo.md) — `sound.preset` / `sound.passfilter` в `mapinfo.lua`.
