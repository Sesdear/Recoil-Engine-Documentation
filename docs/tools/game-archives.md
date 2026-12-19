# Упаковка игровых архивов, `unitsync` и `pr-downloader`

Практическое руководство по сборке и проверке архивов для Recoil Engine
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): форматы
`.sd7`/`.sdz`/`.sdd`, требования к корню архива, проверка сканером и
`unitsync`, скачивание контента через `pr-downloader`. Команды в этом
окружении не выполнялись (нет тестовых игр/карт); помечены `PARTIAL`, если не
указано иное.

## Форматы архивов

Движок сканирует только зарегистрированные расширения: `.sd7` (7z/LZMA),
`.sdz` (ZIP), `.sdd` (каталог), `.sdp` (Rapid pool), `.sva` (виртуальный).
Сырые `.7z`/`.zip` с другим расширением сканер не увидит — переименуйте или
упакуйте сразу в `.sd7`/`.sdz`.

## Сборка `.sdz` (ZIP)

```bash
# Внутри каталога игры/карты (modinfo.lua или mapinfo.lua — в корне архива!)
cd MyTestGame.sdd
zip -r -9 ../MyTestGame.sdz .
# Проверить содержимое (modinfo.lua должен быть в корне, без лишней папки):
unzip -l ../MyTestGame.sdz | head
```

Требования:

- `modinfo.lua` (для игры) или `mapinfo.lua` + `.smf` (для карты) — в корне
  архива; см. [../configuration/modinfo.md](../configuration/modinfo.md),
  [../file-formats/maps.md](../file-formats/maps.md).
- `.sdz` читается minizip/zlib; имена файлов внутри — с `/`.
- Имя архива глобально уникально среди data-dir'ов (дубликаты игнорируются,
  дубликаты basecontent — фатальная ошибка).

## Сборка `.sd7` (7z, не-солидный)

```bash
cd MyTestGame.sdd
7z a -t7z -ms=off ../MyTestGame.sd7 .
# или p7zip: 7z a -t7z -ms=off ...
```

**Почему `-ms=off`:** `ArchiveScanner::CheckCompression` проверяет
solid-архивы; если мета-файл класса 1 (`mapinfo.lua`/`modinfo.lua`) читается
слишком дорого (солидный блок), архив отклоняется с сообщением
`"reading primary meta-file ... too expensive; please repack this archive with
non-solid compression"`; для secondary meta-файлов — warning. `-ms=off`
отключает solid-сжатие в 7-Zip.

## Каталог `.sdd` (для разработки)

- Просто каталог с именем, оканчивающимся на `.sdd` (например,
  `MyTestGame.sdd/`); внутри — `modinfo.lua` и файлы в обычной файловой
  структуре. Собирать/распаковывать ничего не нужно; движок читает файлы
  напрямую.
- Не рекомендуется для релиза (медленнее и зависит от ФС), но удобно для
  отладки и бенчмарков.
- Внутри `.sdd` не должны лежать вложенные `.sd7`/`.sdz` (сканер исключает
  файлы в пути с `.sdd`, чтобы не сканировать вложенные архивы).

## Проверка архива

1. **Запуск с логами сканера:**

   ```bash
   # springsettings.cfg: LogSections = ArchiveScanner:30,VFS:30
   ./spring --isolation --isolation-dir /path/to/data --write-dir /tmp/opencode/out
   ```

   В `infolog.txt` ищите `Scanning: ...`, `Found new game/map`, `missing
   modinfo.lua/mapinfo.lua`, `failed to scan`, `brokenArchives`.

2. **Checksum/кэш:**

   ```bash
   ./spring --calc-checksum "MyTestGame v1.0"
   ```

   Печатает `Archive "MyTestGame v1.0", checksum = "<sha512 hex>"` и обновляет
   `cache/ArchiveCache22.lua` (см. [../file-formats/archives.md](../file-formats/archives.md)).

3. **`unitsync`** (для лобби/CI): используйте C API через `libunitsync`:
   `Init(false, 0)` → `GetPrimaryModCount()`/`GetPrimaryModName(i)` или
   `GetMapCount()`/`GetMapName(i)` → `GetNextError()` для ошибок → `UnInit()`.
   Опции: `GetModOptionCount()`, `GetMapOptionCount(mapName)`.
   См. [`unitsync_api.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/tools/unitsync/unitsync_api.h)
   и пример `tools/unitsync/test/test.cpp` (вручную компилируется с
   `libunitsync`). Статус: не запускалось (`PARTIAL`).

4. **`DemoTool`** для `.sdfz` (не для игровых архивов):

   ```bash
   cmake --build build --target demotool
   ./demotool --header --stats path/to/demo.sdfz
   ```

## Скачивание контента через `pr-downloader`

Бинарник `pr-downloader` входит в релиз; источник — submodule
[`tools/pr-downloader`](https://github.com/beyond-all-reason/pr-downloader).
Опции (проверены запуском `--help` официального бинарника Linux 2026.11.11,
`VERIFIED_RUNTIME`):

```text
--filesystem-writepath <dir>   каталог данных (по умолчанию текущий)
--download-game <name>         игра по имени/rapid tag (напр. 'GG 1.2', 'rapid://gg:test')
--rapid-download <name>        алиас --download-game
--download-map <name>          карта
--download-engine <version>    движок
--rapid-validate [--delete]    проверка rapid pool (и удаление невалидных)
--validate-sdp <path>          проверка .sdp
--dump-sdp <path>              вывод содержимого .sdp
--disable-logging
--disable-fetch-depends        не скачивать зависимые архивы
```

Примеры (не запускались; требуют сети):

```bash
./pr-downloader --filesystem-writepath ./test-data \
  --download-game "rapid://mygame:test" \
  --download-map "My Test Map"
```

Переменные окружения: `PRD_RAPID_USE_STREAMER`, `PRD_RAPID_REPO_MASTER`,
`PRD_MAX_HTTP_REQS_PER_SEC`, `PRD_HTTP_SEARCH_URL`,
`PRD_DISABLE_CERT_CHECK` (см. `--help`).

> **О Rapid:** в
> [`first-steps-with-the-engine.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md#content-delivery-with-rapid)
> отмечены проблемы инфраструктуры `repos.springrts.com` (нестабильность,
> отсутствие CDN). Для новых проектов рекомендуется прямая раздача
> `.sd7/.sdz` (GitHub Releases/CDN/launcher), а не Rapid. Структура Rapid:
> `packages/*.sdp`, `pool/<xx>/<hash>.gz`, `rapid/<host>/.../versions.gz`.

## Чек-лист перед публикацией

- [ ] `modinfo.lua`/`mapinfo.lua` в корне архива, `modtype` корректен
      (`1` для игры, `3` для карты автоматически, `4` для base, `5` для menu).
- [ ] Нет дубликатов имён архивов в data-dir'ах; basecontent не дублируется.
- [ ] `.sd7` не-солидный (`-ms=off`), `.sdz` — валидный ZIP.
- [ ] Нет лишней внешней папки в корне архива (иначе `modinfo.lua` не найден).
- [ ] Проверены `infolog.txt` (`LogSections=ArchiveScanner,VFS`), checksum
      (`--calc-checksum`) и, при необходимости, `unitsync`.
- [ ] Для разработки предпочтителен `.sdd`; для релиза — `.sd7`/`.sdz`.

## Типичные ошибки

| Симптом в логе/при проверке | Причина | Решение |
|---|---|---|
| Архив не найден сканером | Расширение не `.sd7`/`.sdz`/`.sdd`/`.sdp`/`.sva` (например, `.zip`/`.7z`) | Переименуйте или упакуйте в `.sd7`/`.sdz` |
| `missing modinfo.lua/mapinfo.lua` | Метафайл не в корне (лишняя внешняя папка при упаковке) | Упакуйте содержимое каталога, а не сам каталог |
| `reading primary meta-file ... too expensive...` | Солидный `.sd7` | Перепакуйте с `-ms=off` |
| `Dependent archive "..." not found` | Нет архива из `depend` или неверное имя/версия | Добавьте зависимость в data-dir, проверьте имя |
| Дубликат basecontent / архива | Одинаковое имя архива в нескольких data-dir'ах | Уберите дубликат; для basecontent это фатальная ошибка |
| `modinfo.lua` есть, но игра не появляется в списке | `modtype` не `1` для primary-игры или ошибка в Lua | Проверьте `modname`/`modtype`; включите `LogSections=ArchiveScanner:30,VFS:30` |
| `--calc-checksum` не находит игру | Имя указано неточно или архив не просканирован | Укажите точное имя/версию из `modinfo.lua`; проверьте кэш `ArchiveCache22.lua` |
| `pr-downloader` не качает | Сеть/недоступность Rapid-инфраструктуры | Проверьте сеть/URL; распространяйте архивы напрямую |
| В `.sdd` не видны вложенные архивы | Вложенные `.sd7`/`.sdz` игнорируются сканером | Не храните вложенные архивы в `.sdd` |

??? note "Внутреннее устройство движка (C++)"
    - Список расширений сканера:
      [`ArchiveLoader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L17-L31).
    - Проверка solid-сжатия:
      [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L570-L597).
    - Чтение `.sdd` напрямую:
      [`DirArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/DirArchive.cpp#L16-L50).
    - Сообщения сканера о зависимостях/метафайлах:
      [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L741-L825).

## Связанные разделы

- [index.md](index.md)
- [../file-formats/archives.md](../file-formats/archives.md),
  [../file-formats/vfs.md](../file-formats/vfs.md)
- [../configuration/modinfo.md](../configuration/modinfo.md)
- [../file-formats/replays.md](../file-formats/replays.md) (`DemoTool`)
- [../tools/index.md](../tools/index.md) (`unitsync`, `pr-downloader`)

??? info "Источники и проверка достоверности"
    - `rts/System/FileSystem/ArchiveLoader.cpp`, `ArchiveScanner.cpp`,
      `rts/System/FileSystem/Archives/*`, `tools/unitsync/unitsync_api.h`,
      `tools/CMakeLists.txt`,
      `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md`,
      `--help` бинарника `pr-downloader` 2026.11.11.
    - Опции `pr-downloader` подтверждены запуском `--help` официального
      Linux-бинарника (`VERIFIED_RUNTIME`); остальные команды упаковки/проверки
      не запускались (`PARTIAL`).

## Следующий шаг

Если архивы готовы, переходите к созданию моделей и карт:
[model-and-map-editors.md](model-and-map-editors.md).
