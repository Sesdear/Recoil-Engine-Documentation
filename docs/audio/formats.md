# Форматы звуковых файлов

Страница описывает, какие звуковые форматы поддерживает Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), как выбирается декодер, какие ограничения есть у WAV/OGG/MP3 и потокового воспроизведения. Сначала — сводная таблица и практическая проверка, затем — детали декодеров и путей VFS.

## Что это такое

Движок поддерживает три формата: **WAV (PCM)**, **Ogg Vorbis** и **MP3**. Формат определяется **только по расширению файла** (первой букве расширения), содержимое до вызова декодера не проверяется. Потоковое воспроизведение (`PlaySoundStream`) поддерживает только `.ogg` и `.mp3`.

## Зачем это нужно

Если файл не играет, чаще всего причина — неподдерживаемый формат/битность/каналы или расширение, не совпадающее с реальным содержимым. Для 3D-звуков важны моно-файлы (OpenAL позиционирует только моно), а для `UnitDef`/`WeaponDef`-тегов — только `wav`/`ogg` (MP3 напрямую не подхватывается).

## Практическая проверка

1. Убедитесь, что расширение файла совпадает с реальным форматом: `.wav` — PCM (format tag 1, 8/16 бит, 1–2 канала), `.ogg` — Vorbis 1–2 канала, `.mp3` — MPEG 1–2 канала.
2. В Lua unsynced вызовите `Spring.PlaySoundFile("sounds/test.ogg", 1.0)` (или через `SoundItem` из `gamedata/sounds.lua`). При ошибке смотрите `infolog.txt`: `unknown audio format`, `invalid format tag`, `invalid number of channels`, `[Sound::GetSoundId] could not find sound`.
3. Для потока: `Spring.PlaySoundStream("music/test.ogg", 0.6, false)`; при отсутствии файла в логе `[MusicStream::Play] File doesn't exist`, хотя функция вернёт `true` в unsynced-коде.
4. Если 3D-звук не позиционируется — проверьте, что файл моно (1 канал); для стерео в логе будет `Can not play non-mono "<file>" in 3d.`.

## Сводка

| Формат | Обычный звук (`SoundItem` / `PlaySoundFile`) | Поток (`PlaySoundStream`) | Статус |
|---|---|---|---|
| WAV (PCM) | Да, `LoadWAV` | Нет (стрим только `mp3`/`ogg`) | `VERIFIED_SOURCE` |
| Ogg Vorbis | Да, `LoadVorbis` | Да | `VERIFIED_SOURCE` |
| MP3 | Да, `LoadMp3` (dr_mp3) | Да | `VERIFIED_SOURCE` |
| FLAC, Opus, AAC, AIFF, WMA и т.п. | Нет | Нет | `UNSUPPORTED` |
| WAV float/ADPCM/μ-law/24-bit | Нет | Нет | `UNSUPPORTED` |

## Выбор декодера по расширению

`CSound::LoadSoundBuffer(path)`:

1. Проверяет кэш `SoundBuffer::GetId(path)` — если буфер уже загружен, возвращает его; если путь в `failureSet` — сразу `0`.
2. Открывает файл `CFileHandler::Open(path, SPRING_VFS_RAW_FIRST)`; если файла нет — ошибка в лог, путь добавляется в `failureSet`, возврат `0`.
3. Если файл не был закэширован в памяти VFS, читает его целиком в `loadBuffer`.
4. Берёт расширение `file.GetFileExt()` (`FileSystem::GetExtensionLowerCase(fileName)` — всегда в нижнем регистре) и смотрит **первую букву**:
   - `'w'` → `LoadWAV(path, buffer)` (WAV);
   - `'o'` → `LoadVorbis(path, buffer)` (Ogg Vorbis);
   - `'m'` → `LoadMp3(path, buffer)` (MP3);
   - иначе — `LOG_L(L_WARNING, "unknown audio format ...")`, буфер не создаётся.
5. Если `soundBuf.GetLength() <= 0.0f` — ошибка/`failureSet`/`0`. Иначе `SoundBuffer::Insert`.

Следствие: формат определяется **только по расширению**, содержимое не проверяется до вызова декодера; файл с расширением `.ogg`, но WAV-содержимым не загрузится. Расширения, начинающиеся на `w`/`o`/`m` (например, `.wav`, `.ogg`, `.mp3`; также `.wave` попадёт в WAV-декодер), обрабатываются соответствующим декодером.

## WAV (`LoadWAV`)

- Ожидается фиксированный заголовок `WAVHeader`: `"RIFF"`, `totalLength`, `"WAVEfmt "`, `length`, `format_tag`, `channels`, `SamplesPerSec`, `AvgBytesPerSec`, `BlockAlign`, `BitsPerSample`, `"data"`, `datalen` (packed, 44 байта). Проверка: `memcmp(header->riff, "RIFF", 4)` и `memcmp(header->wavefmt, "WAVEfmt", 7)`.
- `format_tag` должен быть `1` (Microsoft PCM). Иначе — ошибка «invalid format tag».
- Поддерживаются:
  - `channels == 1`: 8 бит → `AL_FORMAT_MONO8`, 16 бит → `AL_FORMAT_MONO16`;
  - `channels == 2`: 8 бит → `AL_FORMAT_STEREO8`, 16 бит → `AL_FORMAT_STEREO16`;
  - другие каналы/битность → ошибка.
- Если `datalen` в заголовке больше фактического размера буфера, он обрезается до `buffer.size() - sizeof(WAVHeader)` с выравниванием по размеру сэмпла; в лог пишется ошибка.
- `length = float(datalen) / (channels * SamplesPerSec * BitsPerSample)`: `BitsPerSample` не делится на 8, поэтому значение получается в 8 раз меньше истинной длительности в секундах и для 8-, и для 16-bit. В коде `GetLength()` используется только в проверке `soundBuf.GetLength() <= 0.0f` при загрузке; на воспроизведение это не влияет (OpenAL получает формат/частоту напрямую). Отмечено как `PARTIAL`/неточность метаданных.
- Нет поддержки `WAVE_FORMAT_EXTENSIBLE`, дополнительных chunks (LIST/fact) перед `data` — только стандартный 44-байтный PCM-заголовок (`UNSUPPORTED` для нестандартных WAV).
- `SoundBuffer::LoadWAV` всегда возвращает `true`, даже если `AlGenBuffer` не удался (ошибка логируется, но `id` может быть 0; `GetLength()` при этом положительный, если `datalen > 0`) — `PARTIAL`/особенность обработки ошибок.

## Ogg Vorbis (`LoadVorbis`)

- Декодер `OggDecoder` (libvorbisfile, `ov_open_callbacks` над буфером памяти; см. `OggDecoder.cpp`).
- Поддерживаются только 1 или 2 канала (`AL_FORMAT_MONO16`/`AL_FORMAT_STEREO16`); многоканальный Ogg (5.1 и т.п.) отклоняется (`invalid number of channels`).
- Декодирование в PCM 16-bit signed little-endian через `ov_read(..., 2, 1, ...)`, частота — из потока (`decoder.GetRate()`).
- `OV_HOLE` — предупреждение, чтение продолжается; `OV_EBADLINK`/`OV_EINVAL` — ошибка/провал загрузки.
- `length = decoder.GetTotalTime()`.

## MP3 (`LoadMp3`)

- Используется `dr_mp3` (`drmp3_init_memory`, `drmp3_read_pcm_frames_s16`), т.е. MP3 декодируется в 16-bit PCM.
- Поддерживаются 1–2 канала (`AL_FORMAT_MONO16`/`AL_FORMAT_STEREO16`); иное — ошибка.
- Читает все фреймы в память (`while (read > 0)`), затем `AlGenBuffer`.
- `length = decoder.GetTotalTime()` (в `Mp3Decoder::GetTotalTime` — `drmp3_get_pcm_frame_count / sampleRate`; комментарий «linear complexity, but is cached in MusicStream» — обратите внимание, для `SoundBuffer::LoadMp3` это может быть дорого при каждом `LoadMp3`; `PARTIAL` по производительности).

## Потоковое воспроизведение (`MusicStream`)

- `MusicStream::Play(path, volume, src)`:
  - открывает `CFileHandler` по пути; если файла нет — ошибка `[MusicStream::Play] File doesn't exist` и выход.
  - Если расширение (в нижнем регистре) равно `"mp3"` → `Mp3Decoder`; **иначе** `assert(fileBuffer.GetFileExt() == "ogg")` и `OggDecoder`. Т.е. для потока поддерживаются только `.mp3` и `.ogg`; `.wav` приведёт к assert в debug-сборке (в release — попытается `OggDecoder` и, вероятно, не загрузит) — `UNSUPPORTED` для WAV-стрима.
  - **Файл читается целиком в память** (`if (!fileBuffer.IsBuffered()) { resize(FileSize); Read(...) }`), затем из него потоково декодируется в два OpenAL-буфера (`NUM_BUFFERS = 2`, `DECODE_BUFFER_SIZE = 512*1024`).
  - Формат OpenAL: mono16 для 1 канала, stereo16 для 2 (многоканальный поток не поддерживается декодером так же, как в `LoadVorbis`/`LoadMp3`: формат выбирается `channels == 1 ? MONO16 : STEREO16`, без проверки >2 — `PARTIAL`).
  - `totalTime = decoder.GetTotalTime()`; при простое `Update` переливает буферы (`UpdateBuffers`) и считает `msecsPlayed`.
- `PlaySoundStream` (Lua) использует канал `BGMusic`; одновременно может играть один поток, остальные при `enqueue=true` попадают в очередь `streamQueue` (максимум `MAX_STREAM_QUEUESIZE = 10`; в коде есть комментарий об ошибке очереди (`broken queue`)).
- `PlaySoundStream` возвращает `true` в unsynced независимо от того, удалось ли открыть файл (ошибка будет только в логе) — `PARTIAL`.

## UnitDef / WeaponDef звуки: особенности путей

`CommonDefHandler::LoadSoundFile(fileName)`:

- `soundExts = {"wav", "ogg"}`. Если у имени есть расширение `wav`/`ogg` и файл существует в `SPRING_VFS_RAW_FIRST` — используется путь как есть.
- Иначе, если `sound->HasSoundItem(fileName)` — берётся `SoundItem` с этим именем (т.е. можно сослаться на запись из `sounds.lua`).
- Иначе пробуется `"sounds/" + fileName + (расширение пустое ? ".wav" : "")`; если файл есть — используется он.
- Иначе предупреждение `could not load sound "<name>" from {Unit,Weapon}Def` и `0`.
- **MP3 в UnitDef/WeaponDef-тегах напрямую не подхватывается** (`soundExts` не содержит `mp3`; без расширения подставляется `.wav`); чтобы использовать mp3, нужно сослаться на имя `SoundItem` из `sounds.lua` (с `file = "....mp3"`), либо использовать `Spring.PlaySoundFile("sounds/file.mp3", ...)`. `VERIFIED_SOURCE`.
- 2D/не-3D файл с числом каналов >1 при `in3d = true` вызывает предупреждение `Can not play non-mono "<file>" in 3d.`, но воспроизведение продолжается (OpenAL может не пространственно размещать стерео); для 3D-звуков используйте моно-файлы.

## Итоговые ограничения

- Формат определяется расширением; переименование файла меняет декодер/исход.
- Нет FLAC/Opus/AAC/многоканальных (5.1) и «нестандартных» WAV (float/ADPCM/24-bit/EXTENSIBLE) (`UNSUPPORTED`).
- Поток — только `.ogg` и `.mp3`; WAV-поток не поддерживается (`UNSUPPORTED`).
- Файл для потока читается в память целиком, но декодируется частями; это не «бесконечный» стрим с диска (`VERIFIED_SOURCE`).
- Пути ищутся через VFS (`SPRING_VFS_RAW_FIRST` для буферов и UnitDef/WeaponDef; `SPRING_VFS_MOD_BASE` для `gamedata/sounds.lua`); регистр имени записи `SoundItem` ищется сначала как есть, затем в нижнем регистре. `PARTIAL` — поведение VFS для регистра пути файла на разных ФС не проверялось.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `unknown audio format` | Расширение не начинается на `w`/`o`/`m` | Используйте `.wav`/`.ogg`/`.mp3`; проверьте реальное расширение |
| `invalid format tag` / файл WAV не играет | WAV не PCM (float/ADPCM/μ-law) или 24-bit | Перекодируйте в PCM 8/16-bit, 1–2 канала |
| WAV с дополнительными chunks не играет | Ожидается строго 44-байтный `WAVHeader` (`RIFF`/`WAVEfmt `/`data`) | Уберите `LIST`/`fact`/`WAVE_FORMAT_EXTENSIBLE` перекодированием |
| OGG/MP3 отклонён `invalid number of channels` | Более 2 каналов | Перекодируйте в моно/стерео |
| 3D-звук «плоский» + `Can not play non-mono` | Стерео-файл в 3D | Используйте моно |
| MP3 в `soundStart`/`soundHitDry` не играет | `LoadSoundFile` ищет только `wav`/`ogg` | Опишите как `SoundItem` в `sounds.lua` или используйте `PlaySoundFile` |
| `PlaySoundStream` вернул `true`, но тишина | Файл отсутствует/не `.ogg`/`.mp3` (WAV не поддержан) | Проверьте `infolog.txt` и расширение |
| Поток «заикается»/долго стартует | Файл читается в память целиком | Учитывайте при больших файлах; это не поток с диска |
| Длительность WAV в 8 раз меньше | Ошибка формулы `length` в `LoadWAV` (не делится на 8) | На воспроизведение не влияет; не используйте `GetLength()` для WAV-тайминга |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Выбор декодера:** `CSound::LoadSoundBuffer` (`Sound.cpp#L1050-L1106`): `SoundBuffer::GetId`, `failureSet`, `CFileHandler::Open(SPRING_VFS_RAW_FIRST)`, чтение в память, `GetFileExt()` (нижний регистр), переключатель по первой букве (`w`/`o`/`m`), проверка `GetLength() <= 0`, `SoundBuffer::Insert`.
    - **WAV:** `SoundBuffer::LoadWAV` (`SoundBuffer.cpp#L25-L124`): фиксированный 44-байтный `WAVHeader`, `format_tag == 1`, 8/16-bit, 1–2 канала, обрезка `datalen` по размеру буфера, `length = datalen / (channels * SamplesPerSec * BitsPerSample)` (баг: без `/8`), нет `WAVE_FORMAT_EXTENSIBLE`/LIST/fact, всегда возвращает `true`.
    - **OGG:** `SoundBuffer::LoadVorbis` (`SoundBuffer.cpp#L126-L179`): `OggDecoder`/libvorbisfile, 1–2 канала, `ov_read(..., 2, 1, ...)`, `OV_HOLE` предупреждение, `OV_EBADLINK`/`OV_EINVAL` ошибка, `length = GetTotalTime()`.
    - **MP3:** `SoundBuffer::LoadMp3` (`SoundBuffer.cpp#L181-L224`), `Mp3Decoder.cpp#L1-L42`: `dr_mp3`, 1–2 канала, чтение всех фреймов в память, `GetTotalTime` — `drmp3_get_pcm_frame_count / sampleRate`.
    - **Поток:** `MusicStream.cpp#L32-L89`, `#L210-L265`: `mp3` → `Mp3Decoder`, иначе assert `ogg` → `OggDecoder`; файл читается целиком в память; 2 буфера `512*1024`; `UpdateBuffers`/`msecsPlayed`; `PlaySoundStream` (`LuaUnsyncedCtrl.cpp#L908-L929`); очередь `streamQueue` (`AudioChannel.cpp#L172-L198`, `AudioChannel.h#L58-L62`, `MAX_STREAM_QUEUESIZE = 10`).
    - **UnitDef/WeaponDef:** `CommonDefHandler::LoadSoundFile` (`CommonDefHandler.cpp#L16-L83`): `soundExts = {"wav","ogg"}`, проверка существования пути `SPRING_VFS_RAW_FIRST`, `HasSoundItem`, fallback `sounds/<name>.wav`; `SoundSource.cpp#L262-L263` (предупреждение о стерео в 3D).
    - **VFS:** `CFileHandler` (`FileHandler.cpp#L195-L211`, `#L270-L273`); `sounds.lua` загружается с `SPRING_VFS_MOD_BASE`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/System/Sound/OpenAL/Sound.cpp`, `SoundBuffer.cpp`, `MusicStream.cpp`, `OggDecoder.cpp`, `Mp3Decoder.cpp`, `SoundSource.cpp`, `AudioChannel.cpp`, `rts/System/FileSystem/FileHandler.cpp`, `rts/Sim/Misc/CommonDefHandler.cpp`, `rts/Lua/LuaUnsyncedCtrl.cpp`; ссылки на строки — в C++-блоке выше.

    Статус: поддержка форматов, детали декодеров и ограничения — `VERIFIED_SOURCE`; оценка производительности `GetTotalTime` и поведение VFS по регистру — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Sim/Misc/CommonDefHandler.cpp#L16-L83`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CommonDefHandler.cpp#L16-L83)
    - [`rts/System/FileSystem/FileHandler.cpp#L270-L273`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/FileHandler.cpp#L270-L273)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L172-L198`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L172-L198)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L49-L64`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L49-L64)
    - [`rts/System/Sound/OpenAL/AudioChannel.h#L58-L62`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.h#L58-L62)
    - [`rts/System/Sound/OpenAL/Mp3Decoder.cpp#L1-L42`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Mp3Decoder.cpp#L1-L42)
    - [`rts/System/Sound/OpenAL/MusicStream.cpp#L210-L265`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L210-L265)
    - [`rts/System/Sound/OpenAL/MusicStream.cpp#L32-L89`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/MusicStream.cpp#L32-L89)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1050-L1106`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1050-L1106)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1099-L1103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1099-L1103)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L199-L218`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L199-L218)
    - [`rts/System/Sound/OpenAL/SoundBuffer.cpp#L116-L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L116-L123)
    - [`rts/System/Sound/OpenAL/SoundBuffer.cpp#L119-L123`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L119-L123)
    - [`rts/System/Sound/OpenAL/SoundBuffer.cpp#L126-L179`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L126-L179)
    - [`rts/System/Sound/OpenAL/SoundBuffer.cpp#L181-L224`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L181-L224)
    - [`rts/System/Sound/OpenAL/SoundBuffer.cpp#L25-L124`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundBuffer.cpp#L25-L124)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L262-L263`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L262-L263)

## Связанные материалы

- [audio/index.md](index.md) — обзор звука и конфигурация.
- [sounddefs.md](sounddefs.md) — `gamedata/sounds.lua` и `SoundItem`.
- [spatial-and-channels.md](spatial-and-channels.md) — каналы, 3D-звук, EFX, потоки.
- [lua-audio.md](lua-audio.md) — Lua API звука.
- [examples.md](examples.md) — практические примеры.

## Следующий шаг

[Определения звуков: `sounds.lua` и `SoundItem` →](sounddefs.md)
