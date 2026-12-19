# Аудиоформаты

Загрузчики звука Recoil Engine 2026.11.11 (`rts/System/Sound/OpenAL`).
Практическое руководство и SoundDefs — в [../audio/index.md](../audio/index.md)
(если страница присутствует в вашей сборке документации).

## Форматы

`CSound::LoadSoundBuffer` выбирает загрузчик по первому символу расширения
файла (`GetFileExt()`):

| Расширение | Загрузчик | Поддержка | Статус |
|---|---|---|---|
| `.wav` | `SoundBuffer::LoadWAV` | Microsoft PCM (`format_tag == 1`), моно/стерео, 8 или 16 бит; заголовок `RIFF/WAVEfmt` | `VERIFIED_SOURCE` |
| `.ogg` | `SoundBuffer::LoadVorbis` (`OggDecoder`, libvorbis) | Ogg Vorbis, 1–2 канала; потоковое декодирование в PCM16 | `VERIFIED_SOURCE` |
| `.mp3` | `SoundBuffer::LoadMp3` (`Mp3Decoder`, `dr_mp3`) | MP3, 1–2 канала; также `MusicStream` поддерживает `.ogg` и `.mp3` | `VERIFIED_SOURCE` |

Источник: [`Sound.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1050-L1100),
[`SoundBuffer.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L38-L230),
[`Mp3Decoder.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Mp3Decoder.cpp),
[`MusicStream.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L40-L70).

> `sounds.lua` документация упоминает «can be either ogg or wav» и в качестве
> формата SoundItem; загрузчик `CSound::LoadSoundBuffer` в pinned commit также
> принимает `.mp3`. Это расхождение комментария и кода (`VERIFIED_SOURCE`).

## Определения звуков

Звуки описываются в `gamedata/sounds.lua` (basecontent — fallback). Таблица
`SoundItems` содержит записи вида:

```lua
ExampleSound = {
    file = "somedir/subdir/soundfile.ogg",
    gain = 1,
    pitch = 1,
    gainmod = 0.0,
    pitchmod = 0.0,
    dopplerscale = 1,
    priority = 0,
    maxconcurrent = 16,
    maxdist = 20000,
    rolloff = 1,
    in3d = true,
    looptime = 0,
}
```

Источник: [`sounds.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sounds.lua).
Звуковые файлы могут также указываться по имени файла напрямую (`file`).

## Загрузка и ошибки

- Файл открывается через `CFileHandler` в режиме `SPRING_VFS_RAW_FIRST`
  (loose-файл, затем игра/карта/base — см. [vfs.md](vfs.md)).
- При отсутствии файла: `[CSound::LoadSoundBuffer] unable to open audio file
  "<path>"`; неудачные пути кэшируются в `failureSet`, чтобы не пытаться
  загружать их снова.
- Ошибки декодирования/формата: сообщения `SoundBuffer::LoadWAV` (invalid
  header/format tag/bits per sample), `LoadVorbis`/`LoadMp3` (corrupt stream)
  и `failed to load file`.
- При сборке без звука (`HEADLESS`/`NO_SOUND`/NullSound) звук не
  воспроизводится; `NullAudioChannel` — заглушка.

## Ограничения

- Нет поддержки FLAC/Opus/AAC и многоканального (более 2 каналов) звука в
  этих загрузчиках (`VERIFIED_SOURCE` по списку switch и проверкам каналов).
- WAV поддерживает только PCM (`format_tag=1`); сжатые WAV (ADPCM и т.п.)
  отклоняются.
- MP3 в `SoundBuffer` поддержан, но для музыки `MusicStream` ожидает `.mp3`
  или `.ogg` (`assert(ext == "ogg")` для не-mp3) — не используйте другие
  расширения для музыки.
- Настройки звука/каналов см. в [../audio/index.md](../audio/index.md) и
  [../configuration/springsettings.md](../configuration/springsettings.md)
  (`snd_*`, `UseSDLAudio`).

## Связанные разделы

- [index.md](index.md), [vfs.md](vfs.md)
- [../performance/level1-content.md](../performance/level1-content.md)
- [../troubleshooting/index.md](../troubleshooting/index.md)

## Источники

`rts/System/Sound/OpenAL/Sound.cpp`, `SoundBuffer.cpp`, `OggDecoder.cpp`,
`Mp3Decoder.cpp`, `MusicStream.cpp`, `cont/base/springcontent/gamedata/sounds.lua`.
