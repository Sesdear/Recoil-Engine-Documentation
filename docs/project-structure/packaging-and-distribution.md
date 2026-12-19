# Упаковка и распространение

Раздел описывает, как собрать игру в архив, проверить его и передать
пользователям. Все команды проверяются на примерах шаблонов; запуск в
движке не выполнялся (`PARTIAL`).

## 1. Выбор формата

| Формат | Когда использовать | Плюсы/минусы |
|---|---|---|
| `.sdd` (каталог) | Только разработка/локальные тесты | Мгновенные правки без перепаковки; не рекомендуется для релиза (производительность, лишние файлы) |
| `.sdz` (ZIP/Deflate) | Релиз, совместимость с zip-утилитами | Быстрая распаковка; метафайлы читаются из ZIP |
| `.sd7` (7z/LZMA) | Релиз с максимальным сжатием | Лучший размер; **обязательно не-solid** (`-ms=off`), иначе сканер может отклонить архив из-за дорогого чтения `modinfo.lua`/`mapinfo.lua` |
| Rapid (`pool/`+`packages/*.sdp`+`rapid/`) | Если используете `pr-downloader`/Rapid | Инкрементальные обновления; сложнее в поддержке, старая инфраструктура нестабильна |

> Источники: `rts/System/FileSystem/Archives/ArchiveTypes.h`;
> `rts/System/FileSystem/ArchiveLoader.cpp`;
> `rts/System/FileSystem/ArchiveScanner.cpp` L571-L599;
> `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md`
> L133-L166, L219-L270. `VERIFIED_SOURCE` / `DOCUMENTED`.

## 2. Что должно быть в архиве

1. `modinfo.lua` в **корне** архива (не во вложенной папке!); обязательные
   поля — `name`, `modtype`. Обычно также `version`, `shortname`,
   `description`, `depend`.
2. `gamedata/` (или `units/`+`weapons/`+`features/` + `gamedata/movedefs.lua`
   и т. д.), Lua-окружения (`LuaRules/main.lua` + `draw.lua`,
   `LuaUI/main.lua` при необходимости), ассеты (`objects3d/`,
   `unittextures/`, `unitpics/`, ...).
3. Не включайте `.git/`, `dist/`, `.cache/`, IDE-файлы, `infolog.txt`,
   `springsettings.cfg` (если это не намеренно), временные файлы.
4. Для карты — `mapinfo.lua` в корне и `.smf` по пути из `mapfile`/поиска.

> Источники: `rts/System/FileSystem/ArchiveScanner.cpp` L74-L87,
> L221-L247, L745-L805; `rts/System/FileSystem/ArchiveLoader.cpp`
> L45-L90; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md`
> L133-L218. `VERIFIED_SOURCE` / `DOCUMENTED`.

## 3. Упаковка вручную и скриптами

### ZIP → `.sdz`

```bash
cd my-game
rm -f ../my-game.sdz
zip -r -9 ../my-game.sdz .
```

### 7z → `.sd7` (не-solid!)

```bash
cd my-game
rm -f ../my-game.sd7
7z a -t7z -m0=lzma -mx=9 -mfb=64 -md=32m -ms=off ../my-game.sd7 .
```

`-ms=off` отключает solid-сжатие. В `ArchiveScanner::CheckCompression`
solid-архивы с «дорогим» чтением `modinfo.lua`/`mapinfo.lua` помечаются
как повреждённые с сообщением `please repack this archive with non-solid
compression`.

### Готовые скрипты шаблонов

В обоих шаблонах есть `pack.sh`:

```bash
cd examples/templates/minimal-game
./pack.sh sdz   # dist/minimal-game.sdz
./pack.sh sd7   # dist/minimal-game.sd7

cd ../rts-starter
./pack.sh sdz   # при необходимости запустит tools/generate_assets.py
./pack.sh sd7
```

Скрипты проверены запуском: архивы создаются, в корне лежат `modinfo.lua`
и каталоги игры; `dist/` и `pack.sh` исключены. `rts-starter/pack.sh`
исключает также `tools/` (генератор не нужен в релизе). Проверка листинга:

```bash
7z l dist/rts-starter.sdz | head -30
```

> Источники: `examples/templates/minimal-game/pack.sh`;
> `examples/templates/rts-starter/pack.sh`;
> `rts/System/FileSystem/ArchiveScanner.cpp` L571-L599;
> `rts/System/FileSystem/ArchiveLoader.cpp`. `VERIFIED_SOURCE` /
> `VERIFIED_TEST` (создание архивов).

## 4. Проверка перед публикацией

1. **Синтаксис Lua**: `find . -name '*.lua' -print0 | xargs -0 -n1 luac -p`
   (системный `luac` может быть Lua 5.4; движок — Lua 5.1 с правками;
   проверяйте совместимость синтаксиса).
2. **Корень архива**: `modinfo.lua`/`mapinfo.lua` в корне, без лишней
   обёрточной папки; пути разделителей `/`; имена в VFS-стиле (нижний
   регистр для новых файлов).
3. **Запуск с картой**: хотя бы один матч с `--game`/`--map` и анализ
   `infolog.txt` на ошибки/предупреждения (модели, defs, Lua, звук).
4. **Зависимости**: все архивы из `depend` доступны; проверьте, что
   `GetAllArchivesUsedBy` не бросает `Dependent archive "..." not found`.
5. **Контрольная сумма** (опционально): `./spring --calc-checksum
   "<имя архива>"` — **последовательно**, не параллельно (описание help);
   результат пишется в кэш. Это не заменяет проверку файлов архива.
6. **Проверка архива**: `7z t archive.sdz|.sd7`, распаковка в чистый
   каталог и повторный листинг.
7. **Версия**: увеличьте `version` в `modinfo.lua`; помните, что реплеи
   привязаны к версии движка, а archive cache может требовать
   пересборки при изменении формата.

> Источники: `rts/System/SpringApp.cpp` L158-L164, L565-L575;
> `rts/System/FileSystem/ArchiveScanner.cpp` L571-L599, L697-L810,
> L1533-L1635; `rts/lib/lua/include/lua.h` L19-L21;
> `doc/site/content/changelogs/changelog-2025-01-6.markdown` L191-L193
> и `doc/site/content/changelogs/changelog-2026-06.markdown` L20.
> `VERIFIED_SOURCE` / `VERIFIED_RUNTIME` (справка `--calc-checksum`).

## 5. Зависимости и переопределения

```lua
-- modinfo.lua
local modinfo = {
    name = "My Expansion",
    version = "1.0",
    modtype = 1,
    depend = {
        "Base Game 1.0",
    },
    replace = {
        "Old Game 1.0",
    },
}
return modinfo
```

- `depend` — массив имён архивов (отображаемые `name`/`name version`);
  зависимости загружаются вместе с игрой (см. [load-order.md](load-order.md)).
- `replace` — массив заменяемых архивов; при сканировании `ArchiveScanner`
  перенаправляет старый архив на новый (`ScanDirs` обрабатывает `replaces`).
- Базовая игра `modtype = 1` автоматически получает зависимость
  `Spring content v1`; карта — `Map Helper v1`.
- Файлы зависимостей и игры попадают в разные/одну секции; не строите
  механику на переопределении файлов одной секции без проверки (см.
  [load-order.md](load-order.md) и [archives.md](archives.md)).
- Имейте в виду ограничение из `vfs-basics.md`: файлы зависимостей могут
  быть не видны/перекрыты с точки зрения VFS; для надёжности используйте
  уникальные имена и явные подключения.

> Источники: `rts/System/FileSystem/ArchiveScanner.cpp` L74-L87,
> L166-L180, L511-L530, L795-L805; `rts/Game/PreGame.cpp` L248-L275;
> `doc/site/content/docs/guides/getting-started/vfs-basics.md` L12-L20.
> `VERIFIED_SOURCE` / `DOCUMENTED`.

## 6. Способы распространения

| Способ | Особенности |
|---|---|
| **GitHub Releases** | Бесплатный хостинг архивов и версионирования; пользователь/лобби скачивает вручную или лаунчером. Рекомендуется документацией как альтернатива Rapid. |
| **Свой CDN/сайт** | Полный контроль, но нужна инфраструктура. |
| **Лаунчер/лобби** | Автоматическая загрузка и обновления; требует интеграции с unitsync/загрузчиком. |
| **Rapid (`pr-downloader`)** | Инкрементальные обновления через `pool/`+`packages/`+`rapid/`; исторически использовался Spring; в документации отмечены проблемы инфраструктуры `repos.springrts.com` (нестабильность, отсутствие CDN, сложность). Для новых проектов рекомендуется не завязываться на Rapid. |
| **Git-репозиторий как `.sdd`** | Удобно для разработки/тестирования, не для продакшена. |

> Источники: `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md`
> L219-L270; `README.markdown` L13-L17;
> `rts/System/FileSystem/Archives/PoolArchive.h` L34-L62;
> `rts/System/FileSystem/ArchiveScanner.cpp` L441-L470 (корень `packages`).
> `DOCUMENTED` / `VERIFIED_SOURCE`.

## 7. Совместимость и поддержка версий

- **Версия движка**: указывайте в README/описании минимальную версию
  Recoil; проверяйте API через `Engine.FeatureSupport`
  (`Engine.FeatureSupport.rmlUiApiVersion`, `reliableLuaMapShaders` и т. п.
  появляются в changelogs).
- **Lua API**: новые функции могут отсутствовать в старых движках;
  используйте проверки на `nil`/`Engine.FeatureSupport` (см.
  [../lua-api/index.md](../lua-api/index.md)).
- **Archive cache**: внутренняя версия сканера меняется между релизами
  (например, 20→21 в `2026.06`); при обновлении движка возможен rescan
  архивов.
- **Форматы**: палитровые изображения, 32-bit сборки, Java AI bindings,
  ряд старых тегов/API удалены — сверяйтесь с
  `migrating-from-spring.md` и changelog.
- **Реплеи**: обычно открываются только в совместимой версии движка.

> Источники: `doc/site/content/changelogs/changelog-2026-06.markdown` L20;
> `doc/site/content/changelogs/changelog-2025-06.markdown` L10-L12;
> `doc/site/content/changelogs/changelog-2026-07.markdown` L9-L10;
> `doc/site/content/docs/guides/migrating-from-spring.md`;
> `rts/Lua/LuaConstEngine.cpp` L20-L42. `VERIFIED_SOURCE` / `DOCUMENTED`.

## 8. Лицензирование

- Движок распространяется под GPL v2-or-later; при распространении игры
  с движком учитывайте требования GPL (исходный код движка/производных,
  лицензионные уведомления). Контент и ассеты могут иметь отдельную
  лицензию — указывайте её в README/`Docs/`.
- Не включайте в архив сторонние ассеты без права на распространение.

> Источники: `README.markdown` L59-L61; заголовки исходников
> (`GPL v2 or later`); `doc/site/content/articles/choose-recoil.md`
> L11-L20. `VERIFIED_SOURCE` / `DOCUMENTED`.

См. также: [archives.md](archives.md), [templates.md](templates.md),
[../installation/prebuilt.md](../installation/prebuilt.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/System/FileSystem/Archives/ArchiveTypes.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/ArchiveTypes.h)
- [`rts/System/FileSystem/ArchiveLoader.cpp L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L45)
- [`rts/System/FileSystem/ArchiveScanner.cpp L571`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L571)
- [`rts/System/SpringApp.cpp L158`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L158)
- [`rts/lib/lua/include/lua.h L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19)
- [`doc/site/content/changelogs/changelog-2025-01-6.markdown L191`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L191)
- [`doc/site/content/changelogs/changelog-2026-06.markdown L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown#L20)
- [`rts/Game/PreGame.cpp L248`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L248)
- [`README.markdown L13`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L13)
- [`rts/System/FileSystem/Archives/PoolArchive.h L34`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/PoolArchive.h#L34)
- [`doc/site/content/changelogs/changelog-2025-06.markdown L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L10)
- [`doc/site/content/changelogs/changelog-2026-07.markdown L9`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-07.markdown#L9)
- [`rts/Lua/LuaConstEngine.cpp L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L20)
- [`doc/site/content/articles/choose-recoil.md L11`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/choose-recoil.md#L11)
