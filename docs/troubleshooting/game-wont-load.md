# Игра или карта не загружаются

Симптомы: после выбора игры/карты или запуска start script появляется ошибка
(`caught content_error(s)` / диалог / запись в логе), игра возвращается в меню
или завершается.

## Стадии загрузки, на которых возникает ошибка

`CGame::Load` последовательно выполняет `LoadMap` → `LoadDefs` →
`PreLoadSimulation` → `PreLoadRendering` → `PostLoadSimulation` →
`PostLoadRendering` → `LoadInterface` → `LoadFinalize` → `LoadLua` → `LoadSkirmishAIs`;
каждая стадия ловит `content_error` и пишет
`[Game::Load][N] forced quit with exception "..."` в `infolog.txt`, затем
показывает `"Recoil: caught content_error(s)"`
([`Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L365-L545)).
По номеру стадии можно локализовать проблему:

| Стадия | Что загружается | Типичные ошибки |
|---|---|---|
| `LoadMap` | `mapinfo.lua`, SMF/SMT | `MapInfo: info-parser ... invalid`, `[SMFMapFile] could not open/corrupt header`, отсутствие `.smt` (warning), ошибки `MapInfo` |
| `LoadDefs` | `gamedata/defs.lua` → `UnitDefs/WeaponDefs/FeatureDefs/MoveDefs/ArmorDefs` | `Defs-Parser: ...`, `Error loading gamedata definitions`, `Error loading UnitDefs/...`, ошибки Lua в `gamedata/*.lua` |
| `PreLoadSimulation`/`PostLoadSimulation` | модели, `CModInfo`, LuaRules/LuaGaia, скрипты | `Failed to load gamedata/modrules.lua`, `[FATAL ERROR]: could not load model`, ошибки Lua |
| `PreLoadRendering`/`PostLoadRendering` | текстуры, шейдеры, рендер-ресурсы | ошибки `invalid bitmap`, шейдеров, OpenGL |
| `LoadLua` | `LuaRules`, `LuaGaia`, `LuaUI` | исключения из Lua-файлов |
| `LoadSkirmishAIs` | Skirmish AI | ошибки загрузки AI-библиотек |

## Проверка архивов и `modinfo.lua`/`mapinfo.lua`

- Архив должен быть `.sd7`/`.sdz`/`.sdd` (сырые `.7z`/`.zip` сканер не видит),
  с `modinfo.lua` или `mapinfo.lua` в корне.
- В `infolog.txt` ищите:
  - `Scanning: ...` — какие каталоги сканируются;
  - `Found new game/map: ...` — архив распознан;
  - `missing modinfo.lua/mapinfo.lua` — нет метаданных;
  - `unable to open archive`/`failed to scan` — битый архив/сжатие;
  - `reading primary meta-file ... too expensive; please repack this archive
    with non-solid compression` — `.sd7` с солидным сжатием;
  - `Dependent archive "..." not found` — отсутствует зависимость из
    `depend`.
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L741-L825),
  [`ArchiveScanner.cpp:1533-1620`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L1533-L1620)).
- `modinfo.lua`: `name` и `modtype` должны быть заданы; для primary-игры
  `modtype = 1` (иначе она hidden/не попадает в primary-список); для карты
  `mapinfo.lua`/`.smf` определяется автоматически (`modType=3`). См.
  [../configuration/modinfo.md](../configuration/modinfo.md).
- `mapinfo.lua` должен возвращать таблицу; при `SetMapFile`/`mapfile`
  проверьте правильность пути к `.smf`. `MapParser` использует
  `maphelper/mapinfo.lua` как fallback, если файла карты нет.

## Ошибки `modrules.lua` и defs

- `modrules.lua` обязателен для успешной загрузки: ошибка исполнения или
  невалидная таблица → `Failed to load gamedata/modrules.lua: <error>` и
  попап (changelog 2026.07). Проверьте синтаксис Lua (`luac -p`), наличие
  `return`-таблицы, правильные секции (`system`, `movement`, ...); см.
  [../configuration/modrules.md](../configuration/modrules.md).
- `gamedata/defs.lua` (basecontent) загружает `gamedata/unitDefs.lua`,
  `weaponDefs.lua`, `featureDefs.lua`, `armorDefs.lua`, `moveDefs.lua`,
  `defs_post.lua`; ошибка любого файла приводит к `Error loading ...`.
  Включайте `LogSections` и проверяйте конкретную строку Lua в traceback.
- В `defs.lua` есть `Spring.TimeCheck('[defs.lua] loading all *Defs tables:', ...)`
  — в `infolog.txt` видно время загрузки каждого этапа.

## Ошибки проверки синхронизации/версии

- При подключении к хосту сервер сравнивает checksum архива
  (`ArchiveScanner::CheckArchive`) и sync-версию; несовпадение → отказ/ошибка
  подключения. У всех должны быть одинаковые `--sync-version` и архивы
  (`--calc-checksum`).
- `DisableDemoVersionCheck` относится только к просмотру реплеев, не к
  загрузке игры.

## Быстрая диагностика

```ini
# springsettings.cfg
LogSections = ArchiveScanner:30,VFS:30,Model:30,Piece:30,Texture:30,Shader:30
LogFlushLevel = 40
```

```bash
./spring --isolation --isolation-dir /path/to/data \
  --write-dir /tmp/opencode/out startscript.txt
# затем смотрите /tmp/opencode/out/infolog.txt
```

Проверьте `_script.txt` (хост сохраняет последний полученный start script) —
удобно сверить `MapName`, `Gametype`, `IsHost`, игроков/команды. Для ручного
запуска см. [../configuration/start-scripts.md](../configuration/start-scripts.md).

## Гипотезы и ограничения

- Некоторые ошибки (несовместимость версии игры/карты, отсутствие Lua-файлов)
  зависят от конкретной игры; проверяйте `infolog.txt` и требования игры.
- Реальные запуски с битыми архивами в этом окружении не выполнялись
  (`PARTIAL`).

## Связанные разделы

- [../file-formats/archives.md](../file-formats/archives.md),
  [../file-formats/vfs.md](../file-formats/vfs.md)
- [model-not-loading.md](model-not-loading.md), [lua-script-errors.md](lua-script-errors.md)
- [../configuration/modinfo.md](../configuration/modinfo.md),
  [../configuration/modrules.md](../configuration/modrules.md)
- [../tools/game-archives.md](../tools/game-archives.md)
