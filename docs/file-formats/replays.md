# Реплеи и сохранения

Страница описывает формат демо/реплеев Recoil Engine `2026.11.11`
(`CDemoReader`/`CDemoRecorder`) и сохранений игры (`.ssf`/`.slsf`), а также
правила выбора расширений и проверки совместимости. Руководство по
просмотру/записи — в [../multiplayer/replays.md](../multiplayer/replays.md).

## Что это такое

Реплей (демо) — запись сетевого потока матча в gzip-контейнере с заголовком
`spring demofile`. При просмотре движок воспроизводит матч с начала до конца
без перемотки/пропуска. Сохранение — «несовершенный снапшот» игры, не
предназначенный для mid-game join или перемотки.

## Расширения и выбор файла

- По умолчанию расширение реплея — `.sdfz`; `DemoFileExtension` (config,
  default `"sdfz"`) задаёт **comma-separated** список расширений: первое
  используется при записи, все — при загрузке. Например, `barreplay,sdfz`.
  Расширения очищаются от пробелов; не допускаются `/`, `\`, `.`; при пустом
  списке используется `sdfz`
  ([`DemoFileExtension.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp#L16-L52)).
- `IsDemoExtension` проверяет расширение (в сборке `TOOLS` — всегда true);
  `SpringApp::IsReplay` дополнительно проверяет `ContentsLookLikeAReplay(path)`
  — читает первые 16 байт через `gzopen` и сравнивает с magic
  [`DemoFileExtension.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoFileExtension.cpp#L52-L61),
  [`SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L700-L740).
- `CDemoReader` отдельно проверяет расширение через `IsDemoExtension` и бросает
  `content_error("Unsupported demo extension: ...")`, если оно не в списке
  (при стандартном `sdfz` файл с другим расширением нужно либо переименовать,
  либо добавить расширение в `DemoFileExtension`).

## Формат `.sdfz`

Файл — **gzip-контейнер** (`CGZFileHandler`/`gzopen`), внутри — little-endian
бинарный поток (`swabDWordInPlace`/`swabFloatInPlace` на little-endian
платформах ничего не меняют
[`byteorder.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Platform/byteorder.h#L20-L80)).

### `DemoFileHeader` (352 байта, `#pragma pack(1)`)

| Смещение | Размер | Поле | Смысл |
|---:|---:|---|---|
| 0 | 16 | `magic` | `"spring demofile"` (`DEMOFILE_MAGIC`) |
| 16 | 4 | `version` | `DEMOFILE_VERSION = 5` |
| 20 | 4 | `headerSize` | `sizeof(DemoFileHeader)` |
| 24 | 256 | `versionString` | sync-версия движка (сравнивается в release-сборках) |
| 280 | 16 | `gameID` | уникальный ID игры |
| 296 | 8 | `unixTime` | время старта |
| 304 | 4 | `scriptSize` | размер start script в байтах |
| 308 | 4 | `demoStreamSize` | размер demo stream; `0`, если запись оборвалась (crash) |
| 312 | 4 | `gameTime` | общее игровое время (сек) |
| 316 | 4 | `wallclockTime` | общее реальное время (сек) |
| 320 | 4 | `numPlayers` | число игроков (включая поздних спектаторов) |
| 324 | 4 | `playerStatSize` | размер блока статистики игроков |
| 328 | 4 | `playerStatElemSize` | `sizeof(PlayerStatistics)` |
| 332 | 4 | `numTeams` | число команд |
| 336 | 4 | `teamStatSize` | размер блока статистики команд |
| 340 | 4 | `teamStatElemSize` | `sizeof(TeamStatistics)` |
| 344 | 4 | `teamStatPeriod` | период записи статистики команд (сек) |
| 348 | 4 | `winningAllyTeamsSize` | размер вектора победивших allyteam (число байт = число allyteam, по одному байту на запись) |

Структура и layout —
[`demofile.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h#L11-L120).

После заголовка:

1. **Start script** (`scriptSize` байт) — исходный текст скрипта.
2. **Demo stream** — последовательность чанков:
   `DemoStreamChunkHeader { float modGameTime; uint32 length; }` + `length` байт
   сетевых данных.
3. **Статистика** (если `demoStreamSize != 0`): список победивших allyteam
   (`winningAllyTeamsSize` байт), `numPlayers` структур `PlayerStatistics`,
   затем `numTeams` байт количеств статистик по командам и сами
   `TeamStatistics`
   ([`DemoReader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L139-L190)).

## Запись и проверка

- `CDemoRecorder` создаёт файл `gzopen(path, "wb9")` в `demos/` (клиент) или
  `demos-server/` (сервер) в writable data-dir; имя —
  `<UTC timestamp>_<mapName>_<engineVersion>.<firstExt>` (при совпадении
  добавляется `_0.._98`); каталог создаётся при необходимости
  ([`DemoRecorder.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L36-L165)).
  В 2025.01 формат имён скриншотов/реплеев изменён на UTC timestamp, а в
  2025.06 имя карты в реплее больше не обрезается по первой точке.
- `CDemoRecorder` буферизует `demoStreams[2]` (клиент/сервер), в деструкторе
  дописывает победителей/статистику/заголовок и сбрасывает gzip-поток в
  отдельном ext-job; при crash `demoStreamSize` может остаться 0 — тогда
  `CDemoReader` читает до EOF
  ([`DemoReader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L65-L135)).
- `CheckDemoHeader` проверяет magic, `version == 5`, `headerSize`,
  `playerStatElemSize`, `teamStatElemSize` и (в не-debug) `versionString`
  против `SpringVersion::GetSync()` у release-сборок. При несовпадении
  `CDemoReader` бросает `runtime_error`, если не включён
  `DisableDemoVersionCheck` (default false; описание предупреждает о возможных
  крашах/undefined behaviour)
  ([`DemoReader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L28-L63)).
- `RecordDemo=0` в `[GAME]` отключает запись; `--only-local`/`OnlyLocal`
  отключает сетевые сокеты (полезно для параллельного просмотра реплеев);
  `--list-ceg-classes` к реплеям отношения не имеет (дефект).
- Реплей — это запись сетевого потока; при просмотре симуляция идёт с начала
  до конца без перемотки/пропуска (см.
  [`netcode-overview.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown)).

### Пример разбора заголовка и первого чанка (Python)

```python
import gzip, struct, sys

HDR = struct.Struct("<16s2i256s16sQ12i")
CH  = struct.Struct("<fI")  # modGameTime, length

with gzip.open(sys.argv[1], "rb") as f:
    raw = f.read(HDR.size)
    (magic, version, header_size, verstr, game_id, unix_time,
     script_size, stream_size, game_time, wallclock, num_players,
     player_stat_size, player_stat_elem, num_teams, team_stat_size,
     team_stat_elem, team_stat_period, winning_size) = HDR.unpack(raw)
    print("magic:", magic.split(b"\0")[0].decode(), "version:", version,
          "headerSize:", header_size, "syncVersion:", verstr.split(b"\0")[0].decode(),
          "scriptSize:", script_size, "streamSize:", stream_size)
    f.seek(header_size + script_size)
    chunk = f.read(CH.size)
    if len(chunk) == CH.size:
        mod_time, length = CH.unpack(chunk)
        print("first chunk: t=%.3f len=%d" % (mod_time, length))
```

Статус примера: статический шаблон Python 3; на реальном `.sdfz` не
запускался (`PARTIAL`). Ожидаемые смещения/размеры подтверждены по
`demofile.h` (`VERIFIED_SOURCE`); gzip-обёртка учтена.

## Сохранения (`.ssf`, `.slsf`)

- `ILoadSaveHandler::CreateHandler`: расширение `ssf` →
  `CCregLoadSaveHandler` (нативный Creg-снапшот), `slsf` →
  `CLuaLoadSaveHandler` (Lua save); неизвестное расширение — warning и
  `DummyLoadSaveHandler`
  ([`LoadSaveHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LoadSaveHandler.cpp#L13-L25)).
- Сохранения создаются в каталоге `Saves/` (команда `/save <file>`; `-y`
  перезаписывает). `spring <file.ssf|.slsf>` или `SaveFile=` в start script
  загружает сохранение
  ([`LoadSaveHandler.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/LoadSaveHandler.cpp#L27-L54),
  [`ClientSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ClientSetup.cpp#L78-L79)).
- Сохранение — «несовершенный снапшот»: не гарантирует точного продолжения и
  не используется для mid-game join/перемотки (см.
  [`netcode-overview.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/netcode-overview.markdown)).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `Unsupported demo extension: ...` | Расширение не входит в `DemoFileExtension` (по умолчанию только `sdfz`) | Переименуйте файл в `.sdfz` или добавьте расширение в `DemoFileExtension` |
| `demo-file ... corrupt or created by a different Spring version` | Несовпадение magic/версии/`versionString`/размеров структур | Используйте реплей той же sync-версии; не включайте `DisableDemoVersionCheck` без необходимости |
| Файл не распознан как реплей | Расширение не `sdfz` и magic не совпал (при неуказанном расширении) | Проверьте gzip-заголовок и первые 16 байт `spring demofile` |
| Реплей не открывается параллельно с другим | Конфликт сетевых портов при просмотре | Используйте `--only-local` / `OnlyLocal=1` |
| `SaveFile` не загружается | Неизвестное расширение сохранения | Используйте `.ssf` или `.slsf`; иначе будет `DummyLoadSaveHandler` |
| Реплей «застрял» на месте после crash-записи | `demoStreamSize = 0`; статистика не записана | `CDemoReader` читает поток до EOF; это ожидаемо для оборванной записи |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    `DemoFileHeader` упакован `#pragma pack(1)` и имеет размер 352 байта;
    при чтении вызывается `swab()` (на little-endian платформах no-op;
    `unixTime` в `swab()` не свапается). `CDemoReader` открывает
    `CGZFileHandler(filename, SPRING_VFS_PWD_ALL)`, проверяет расширение,
    читает заголовок и start script, затем в `GetDemoPacket` читает
    `DemoStreamChunkHeader` и `RawPacket` из потока. `LoadStats` (если
    `demoStreamSize != 0`) читает победителей (по одному байту), статистику
    игроков и команд. `CDemoRecorder` пишет заголовок/скрипт/чанки в
    `demoStreams[]`, дописывает статистику в деструкторе и сохраняет файл в
    `demos/` или `demos-server/`.

??? info "Источники и проверка достоверности"
    Исходники pinned commit: `rts/System/LoadSave/demofile.h`,
    `DemoReader.cpp`, `DemoRecorder.cpp`, `DemoFileExtension.cpp`,
    `LoadSaveHandler.cpp`, `rts/System/SpringApp.cpp`,
    `rts/System/Platform/byteorder.h`,
    `doc/site/content/articles/netcode-overview.markdown`.
    Статусы: `VERIFIED_SOURCE` для формата и проверок; пример Python —
    `PARTIAL`.

## Связанные материалы

- [../multiplayer/replays.md](../multiplayer/replays.md)
- [../debugging/desync-debugging.md](../debugging/desync-debugging.md),
  [../networking/desync.md](../networking/desync.md)
- [../tools/index.md](../tools/index.md) (`DemoTool`)
- [archives.md](archives.md), [vfs.md](vfs.md)
