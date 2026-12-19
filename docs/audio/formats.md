# Форматы звуковых файлов

Источники: `rts/System/Sound/OpenAL/Sound.cpp`, `SoundBuffer.cpp`, `MusicStream.cpp`, `OggDecoder.cpp`, `Mp3Decoder.cpp`, `rts/System/FileSystem/FileHandler.cpp`, `rts/Sim/Misc/CommonDefHandler.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Сводка

| Формат | Обычный звук (`SoundItem` / `PlaySoundFile`) | Поток (`PlaySoundStream`) | Статус |
|---|---|---|---|
| WAV (PCM) | Да, `LoadWAV` | Нет (стрим только `mp3`/`ogg`) | `VERIFIED_SOURCE` |
| Ogg Vorbis | Да, `LoadVorbis` | Да | `VERIFIED_SOURCE` |
| MP3 | Да, `LoadMp3` (dr_mp3) | Да | `VERIFIED_SOURCE` |
| FLAC, Opus, AAC, AIFF, WMA и т.п. | Нет | Нет | `UNSUPPORTED` |
| WAV float/ADPCM/μ-law/24-bit | Нет | Нет | `UNSUPPORTED` |

## Выбор декодера по расширению

`CSound::LoadSoundBuffer(path)` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1050-L1106)):

1. Проверяет кэш `SoundBuffer::GetId(path)` — если буфер уже загружен, возвращает его; если путь в `failureSet` — сразу `0`.
2. Открывает файл `CFileHandler::Open(path, SPRING_VFS_RAW_FIRST)`; если файла нет — ошибка в лог, путь добавляется в `failureSet`, возврат `0`.
3. Если файл не был закэширован в памяти VFS, читает его целиком в `loadBuffer`.
4. Берёт расширение `file.GetFileExt()` (возвращает `FileSystem::GetExtensionLowerCase(fileName)` — всегда в нижнем регистре, [FileHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileHandler.cpp#L270-L273)) и смотрит **первую букву**:
   - `'w'` → `LoadWAV(path, buffer)` (WAV);
   - `'o'` → `LoadVorbis(path, buffer)` (Ogg Vorbis);
   - `'m'` → `LoadMp3(path, buffer)` (MP3);
   - иначе — `LOG_L(L_WARNING, "unknown audio format ...")`, буфер не создаётся.
5. Если `soundBuf.GetLength() <= 0.0f` — ошибка/`failureSet`/`0`. Иначе `SoundBuffer::Insert`.

Следствие: формат определяется **только по расширению**, содержимое не проверяется до вызова декодера; файл с расширением `.ogg`, но WAV-содержимым не загрузится. Расширения, начинающиеся на `w`/`o`/`m` (например `.wav`, `.ogg`, `.mp3`; также `.wave` попадёт в WAV-декодер), обрабатываются соответствующим декодером.

## WAV (`LoadWAV`)

([SoundBuffer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L25-L124))

- Ожидается фиксированный заголовок `WAVHeader`: `"RIFF"`, `totalLength`, `"WAVEfmt "`, `length`, `format_tag`, `channels`, `SamplesPerSec`, `AvgBytesPerSec`, `BlockAlign`, `BitsPerSample`, `"data"`, `datalen` (packed, 44 байта). Проверка: `memcmp(header->riff, "RIFF", 4)` и `memcmp(header->wavefmt, "WAVEfmt", 7)`.
- `format_tag` должен быть `1` (Microsoft PCM). Иначе — ошибка «invalid format tag».
- Поддерживаются:
  - `channels == 1`: 8 бит → `AL_FORMAT_MONO8`, 16 бит → `AL_FORMAT_MONO16`;
  - `channels == 2`: 8 бит → `AL_FORMAT_STEREO8`, 16 бит → `AL_FORMAT_STEREO16`;
  - другие каналы/битность → ошибка.
- Если `datalen` в заголовке больше фактического размера буфера, он обрезается до `buffer.size() - sizeof(WAVHeader)` с выравниванием по размеру сэмпла; в лог пишется ошибка.
- `length = float(datalen) / (channels * SamplesPerSec * BitsPerSample)`: `BitsPerSample` не делится на 8, поэтому значение получается в 8 раз меньше истинной длительности в секундах и для 8-, и для 16-bit. В коде `GetLength()` используется только в проверке `soundBuf.GetLength() <= 0.0f` при загрузке (`Sound.cpp:1099`); на воспроизведение это не влияет (OpenAL получает формат/частоту напрямую). Отмечено как `PARTIAL`/неточность метаданных ([SoundBuffer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L119-L123), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1099-L1103)).
- Нет поддержки `WAVE_FORMAT_EXTENSIBLE`, дополнительных chunks (LIST/fact) перед `data` — только стандартный 44-байтный PCM-заголовок (`UNSUPPORTED` для нестандартных WAV).
- `SoundBuffer::LoadWAV` всегда возвращает `true`, даже если `AlGenBuffer` не удался (ошибка логируется, но `id` может быть 0; `GetLength()` при этом положительный, если `datalen > 0`) — `PARTIAL`/особенность обработки ошибок ([SoundBuffer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L116-L123)).

## Ogg Vorbis (`LoadVorbis`)

([SoundBuffer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L126-L179))

- Декодер `OggDecoder` (libvorbisfile, `ov_open_callbacks` над буфером памяти; см. `OggDecoder.cpp`).
- Поддерживаются только 1 или 2 канала (`AL_FORMAT_MONO16`/`AL_FORMAT_STEREO16`); многоканальный Ogg (5.1 и т.п.) отклоняется (`invalid number of channels`).
- Декодирование в PCM 16-bit signed little-endian через `ov_read(..., 2, 1, ...)`, частота — из потока (`decoder.GetRate()`).
- `OV_HOLE` — предупреждение, чтение продолжается; `OV_EBADLINK`/`OV_EINVAL` — ошибка/провал загрузки.
- `length = decoder.GetTotalTime()`.

## MP3 (`LoadMp3`)

([SoundBuffer.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L181-L224), [Mp3Decoder.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Mp3Decoder.cpp#L1-L42))

- Используется `dr_mp3` (`drmp3_init_memory`, `drmp3_read_pcm_frames_s16`), т.е. MP3 декодируется в 16-bit PCM.
- Поддерживаются 1–2 канала (`AL_FORMAT_MONO16`/`AL_FORMAT_STEREO16`); иное — ошибка.
- Читает все фреймы в память (`while (read > 0)`), затем `AlGenBuffer`.
- `length = decoder.GetTotalTime()` (в `Mp3Decoder::GetTotalTime` — `drmp3_get_pcm_frame_count / sampleRate`; комментарий «linear complexity, but is cached in MusicStream» — обратите внимание, для `SoundBuffer::LoadMp3` это может быть дорого при каждом `LoadMp3`; `PARTIAL` по производительности).

## Потоковое воспроизведение (`MusicStream`)

([MusicStream.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L32-L89), [MusicStream.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L210-L265))

- `MusicStream::Play(path, volume, src)`:
  - открывает `CFileHandler` по пути; если файла нет — ошибка `[MusicStream::Play] File doesn't exist` и выход.
  - Если расширение (в нижнем регистре) равно `"mp3"` → `Mp3Decoder`; **иначе** `assert(fileBuffer.GetFileExt() == "ogg")` и `OggDecoder`. Т.е. для потока поддерживаются только `.mp3` и `.ogg`; `.wav` приведёт к assert в debug-сборке (в release — попытается OggDecoder и, вероятно, не загрузит) — `UNSUPPORTED` для WAV-стрима.
  - **Файл читается целиком в память** (`if (!fileBuffer.IsBuffered()) { resize(FileSize); Read(...) }`), затем из него потоково декодируется в два OpenAL-буфера (`NUM_BUFFERS=2`, `DECODE_BUFFER_SIZE=512*1024`).
  - Формат OpenAL: mono16 для 1 канала, stereo16 для 2 (многоканальный поток не поддерживается декодером так же, как в `LoadVorbis`/`LoadMp3`: формат выбирается `channels == 1 ? MONO16 : STEREO16`, без проверки >2 — `PARTIAL`).
  - `totalTime = decoder.GetTotalTime()`; при простое `Update` переливает буферы (`UpdateBuffers`) и считает `msecsPlayed`.
- `PlaySoundStream` (Lua) использует канал `BGMusic`; одновременно может играть один поток, остальные при `enqueue=true` попадают в очередь `streamQueue` (максимум `MAX_STREAM_QUEUESIZE=10`; в коде есть комментарий об ошибке очереди (`broken queue`)) ([AudioChannel.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.h#L58-L62), [AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L172-L198), [AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L49-L64)).
- `PlaySoundStream` возвращает `true` в unsynced независимо от того, удалось ли открыть файл (ошибка будет только в логе) — `PARTIAL`.

## UnitDef / WeaponDef звуки: особенности путей

- `CommonDefHandler::LoadSoundFile(fileName)` ([CommonDefHandler.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CommonDefHandler.cpp#L16-L83)):
  - `soundExts = {"wav", "ogg"}`. Если у имени есть расширение `wav`/`ogg` и файл существует в `SPRING_VFS_RAW_FIRST` — используется путь как есть.
  - Иначе, если `sound->HasSoundItem(fileName)` — берётся `SoundItem` с этим именем (т.е. можно сослаться на запись из `sounds.lua`).
  - Иначе пробуется `"sounds/" + fileName + (расширение пустое ? ".wav" : "")`; если файл есть — используется он.
  - Иначе предупреждение `could not load sound "<name>" from {Unit,Weapon}Def` и `0`.
  - **MP3 в UnitDef/WeaponDef-тегах напрямую не подхватывается** (`soundExts` не содержит `mp3`; без расширения подставляется `.wav`); чтобы использовать mp3, нужно сослаться на имя `SoundItem` из `sounds.lua` (с `file = "....mp3"`), либо использовать `Spring.PlaySoundFile("sounds/file.mp3", ...)`. `VERIFIED_SOURCE`.
- 2D/не-3D файл с числом каналов >1 при `in3d=true` вызывает предупреждение `Can not play non-mono "<file>" in 3d.`, но воспроизведение продолжается (OpenAL может не пространственно размещать стерео); для 3D-звуков используйте моно-файлы ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L262-L263)).

## Итоговые ограничения

- Формат определяется расширением; переименование файла меняет декодер/исход.
- Нет FLAC/Opus/AAC/многоканальных (5.1) и «нестандартных» WAV (float/ADPCM/24-bit/EXTENSIBLE) (`UNSUPPORTED`).
- Поток — только `.ogg` и `.mp3`; WAV-поток не поддерживается (`UNSUPPORTED`).
- Файл для потока читается в память целиком, но декодируется частями; это не «бесконечный» стрим с диска (`VERIFIED_SOURCE`).
- Пути ищутся через VFS (`SPRING_VFS_RAW_FIRST` для буферов и UnitDef/WeaponDef; `SPRING_VFS_MOD_BASE` для `gamedata/sounds.lua`); регистр имени записи `SoundItem` ищется сначала как есть, затем в нижнем регистре ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L199-L218)). `PARTIAL` — поведение VFS для регистра пути файла на разных ФС не проверялось.
