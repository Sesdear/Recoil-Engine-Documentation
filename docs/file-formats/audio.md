# Аудиоформаты

Страница описывает загрузчики звука Recoil Engine `2026.11.11`
(`rts/System/Sound/OpenAL`): какие форматы поддерживаются, как устроены
определения `Sounds` в `gamedata/sounds.lua`, где искать причины ошибок
загрузки. Практическое руководство и SoundDefs — в
[../audio/index.md](../audio/index.md).

## Форматы

`CSound::LoadSoundBuffer` выбирает загрузчик по первому символу расширения
файла (`GetFileExt()`):

| Расширение | Загрузчик | Поддержка | Статус |
|---|---|---|---|
| `.wav` | `SoundBuffer::LoadWAV` | Microsoft PCM (`format_tag == 1`), моно/стерео, 8 или 16 бит; заголовок `RIFF/WAVEfmt` | `VERIFIED_SOURCE` |
| `.ogg` | `SoundBuffer::LoadVorbis` (`OggDecoder`, libvorbis) | Ogg Vorbis, 1–2 канала; потоковое декодирование в PCM16 | `VERIFIED_SOURCE` |
| `.mp3` | `SoundBuffer::LoadMp3` (`Mp3Decoder`, `dr_mp3`) | MP3, 1–2 канала; также `MusicStream` поддерживает `.ogg` и `.mp3` | `VERIFIED_SOURCE` |

Источник:
[`Sound.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1050-L1100),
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

Источник:
[`sounds.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sounds.lua).
Звуковые файлы могут также указываться по имени файла напрямую (`file`).

### Практическая реализация

1. Положите аудиофайл в VFS игры (например, в `.sdd` или архив) по пути,
   указанному в `file`.
2. Опишите `SoundItems` в `gamedata/sounds.lua` (можно переопределить
   basecontent-файл своим).
3. Убедитесь, что формат соответствует таблице выше (WAV — только PCM
   8/16 бит, OGG/MP3 — 1–2 канала).
4. Запустите матч и проверьте `infolog.txt`; для диагностики путей включайте
   `LogSections=VFS,Sound`.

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

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `unable to open audio file "<path>"` | Файл отсутствует в VFS или неверный путь | Проверьте путь в `sounds.lua` и что файл внутри архива/`.sdd`; включайте `LogSections=VFS,Sound` |
| `invalid format tag` / `invalid number of bits per sample` | WAV не PCM (`format_tag != 1`) или не 8/16 бит | Конвертируйте WAV в PCM 8/16 бит, моно/стерео |
| `invalid number of channels` | В OGG/MP3 больше 2 каналов | Используйте стерео или моно |
| `corrupted stream`/`failed to load file` | Битый OGG/MP3 или неподдерживаемый профиль | Перекодируйте файл заново |
| Звук не играет в headless/сборке без звука | `HEADLESS`/`NO_SOUND`/NullSound | Это ожидаемо; проверяйте на звуковой сборке |
| Музыка не запускается с расширением не `.ogg`/`.mp3` | `MusicStream` поддерживает только `.ogg` и `.mp3` (`assert(ext == "ogg")` для не-mp3) | Перекодируйте музыку в OGG или MP3 |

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

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    `CSound::LoadSoundBuffer` ищет буфер по пути (`SoundBuffer::GetId`),
    проверяет `failureSet`, читает файл через `CFileHandler` с
    `SPRING_VFS_RAW_FIRST` и выбирает декодер по `soundExt[0]`: `'w'` →
    `LoadWAV`, `'o'` → `LoadVorbis`, `'m'` → `LoadMp3` (иначе warning
    `unknown audio format`). После декодирования проверяется длина буфера;
    неудача добавляет путь в `failureSet`. `SoundBuffer::LoadWAV` разбирает
    `WAVHeader` (little-endian swab), проверяет `format_tag == 1`, каналы
    1/2 и биты 8/16; `LoadVorbis`/`LoadMp3` декодируют поток в PCM16 через
    AL-буферы. `MusicStream::Play` выбирает `Mp3Decoder` только для `mp3`,
    для остальных ассертит `ogg`.

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/System/Sound/OpenAL/Sound.cpp`,
    `SoundBuffer.cpp`, `OggDecoder.cpp`, `Mp3Decoder.cpp`,
    `MusicStream.cpp`, `cont/base/springcontent/gamedata/sounds.lua`.
    Статусы форматов — `VERIFIED_SOURCE`.

## Связанные материалы

- [index.md](index.md), [vfs.md](vfs.md)
- [../audio/index.md](../audio/index.md)
- [../performance/level1-content.md](../performance/level1-content.md)
- [../troubleshooting/index.md](../troubleshooting/index.md)
