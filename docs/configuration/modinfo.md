# `modinfo.lua`: метаданные игрового архива

`modinfo.lua` лежит в корне игрового архива (`.sd7`/`.sdz`/`.sdd`) и
описывает архив для движка, лобби и `unitsync`: название, версию, тип
архива, зависимости и произвольные метаданные. Это **не** файл правил игры:
правила движка задаёт `gamedata/modrules.lua` ([modrules.md](modrules.md)),
а опции матча — start script ([modoptions.md](modoptions.md)).

## Что это такое

При сканировании архивов `CArchiveScanner::ScanArchiveLua` исполняет
`modinfo.lua` и получает Lua-таблицу. Поля таблицы (`name`, `version`,
`modtype`, `depend`, `replace` и др.) попадают в `ArchiveInfo::archiveData` и
используются:

- движком — чтобы отличить игру от базы, карты или меню, найти зависимости
  и показать название игры;
- лобби/`unitsync` — чтобы перечислить игры и их опции;
- Lua-кодом — через `VFS.GetArchiveInfo` и родственные функции.

`modinfo.lua` читается без учёта регистра ключей, но в примерах и
документации используется нижний регистр (`modtype`, `shortname`).

## Зачем это нужно

Без `modinfo.lua` папка или архив с юнитами, Lua-скриптами и `gamedata/` не
будет распознан как игра: сканер либо решит, что это карта (если найдёт
`.smf`), либо залогирует `missing modinfo.lua/mapinfo.lua`. Даже если указать
только `name`, без `modtype = 1` игра не попадёт в список primary-игр,
который отдаёт `GetPrimaryMods()` для лобби и `VFS.GetGames()`.

Типичный пример: игра `My Test Game` версии `v1.0` с зависимостью на базовый
архив. В `modinfo.lua` достаточно указать `name`, `version`, `modtype = 1` и
список `depend`; движок сам добавит зависимость `Spring content v1`
(`springcontent.sdz`), а для карты — `Map Helper v1` (`maphelper.sdz`).

## Поля таблицы

`knownTags` в
[`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L71-L85):

| Поле (регистронезависимо) | Тип | По умолчанию | Обязательно (в `IsValid`) | Назначение / примечание | Пример |
|---|---|---|---|---|---|
| `name` | string | — | да | Человекочитаемое имя (например, `My Game`). Если `version` не входит в `name`, движок добавляет `" " .. version` к `name`, оригинал сохраняется в `name_pure` | `"My Test Game"` |
| `shortname` | string | — | нет | Короткое имя (например, `MG`), используется для разрешения имён (`ArchiveNameResolver::GetGameByShortName`) | `"MTG"` |
| `version` | string | — | нет | Версия (например, `v1.0`); участвует в `name=<name> <version>` | `"v1.0"` |
| `mutator` | string | — | нет | Строка мутатора (доступна в `Game.gameMutator`/`Game.modMutator`) | `""` |
| `game` | string | — | нет | Дополнительное имя игры (информационное) | — |
| `shortgame` | string | — | нет | Короткое имя игры (информационное) | — |
| `description` | string | — | нет | Описание | `"Test game for Recoil Engine"` |
| `mapfile` | string | — | нет | Для карт: путь к `.smf` внутри архива; ускоряет сканирование (если нет — сканер ищет `.smf`) | — |
| `modtype` | integer | `0` (`hidden`), если ключ отсутствует | да | `0` hidden, `1` primary, `3` map, `4` base, `5` menu (`2` не используется); для карт выставляется автоматически `3` | `1` |
| `depend` | table (array строк) | пустой список | нет | Зависимые архивы (имена/версии/архивы/rapid tags); зарезервированное ключевое слово | `{ "Base Game v2.0" }` |
| `replace` | table (array строк) | пустой список | нет | Архивы, которые этот архив заменяет; зарезервировано | `{ "Old Game v0.9" }` |
| `onlyLocal` | bool | `false` | нет | Если true — движок не слушает входящие соединения (`CGameSetup::Init` читает `onlyLocal`) | `false` |

Дополнительно:

- **Произвольные скалярные ключи** (string/number/bool) сохраняются в
  `ArchiveData` и доступны через `VFS.GetArchiveInfo`/`GetArchiveInfo`
  (`GetKeyDescription` для неизвестных ключей возвращает `<custom property>`).
  Таблицы, кроме `depend`/`replace`, игнорируются.
- Поля `url`, `author`, `license`/`licence` **не входят** в `knownTags` и не
  имеют специальной обработки движком — это обычные custom-метаданные (если
  игра/лобби их читает через `GetInfoItems`/`VFS.GetArchiveInfo`). Не
  ожидайте, что движок их валидирует или использует.
- Ключи `depend`/`replace` нельзя задать как обычные info-поля
  (`IsReservedKey`).

## Валидация и `modtype`

- `ArchiveData::IsValid` требует наличия `name` и `modtype`; иначе
  возвращает `false` и текст `Missing required tag "..."`.
- В `ScanArchive` вызов `ScanArchiveLua` не прерывает сканирование при
  `IsValid == false` (строка ошибки не приводит к исключению в этом месте),
  однако `modtype` по умолчанию равен `0` (`hidden`), а `GetPrimaryMods()`
  отдаёт только `modtype == primary (1)` (и непустое `name`);
  `ArchiveNameResolver::GetGameByExactName` требует `IsValid`.
- `IsGame()` = `modtype` hidden или primary; `IsBase()` = 4; `IsMenu()` = 5;
  `IsMap()` = 3. Для карт (`mapinfo.lua` или найденный `.smf`) сканер
  принудительно ставит `modType = 3`.
- Если `ScanArchiveLua` не смог прочитать/исполнить `modinfo.lua` или таблица
  не прошла `IsValid`, функция возвращает `false` и заполняет строку ошибки,
  но `ScanArchive` в pinned commit **не проверяет** этот результат и не
  помечает архив как broken из-за ошибки Lua. В `brokenArchives` архив
  попадает при неоткрытии архива или провале `CheckCompression`, а не из-за
  ошибки `modinfo.lua` (`VERIFIED_SOURCE`).

**Практический вывод:** для обычной игры указывайте `modtype = 1` (primary),
для базового контента — `4`, для меню — `5`; `name` — обязательно.

## Зависимости и замены

- `depend = { "Name 1", "Name 2" }` — архивы, которые должны быть загружены
  вместе с игрой. `GetAllArchivesUsedBy` добавляет корневой архив, затем
  рекурсивно зависимости в глубину (порядок обхода сохраняется, дубликаты
  удаляются), разрешая имена через `ArchiveNameResolver::GetGame` (точное имя,
  shortname, rapid tag, `random`, `last`). Отсутствующая зависимость — ошибка
  `Dependent archive "..." not found`.
- `replace = { "Old Name" }` — после сканирования `ScanDirs` создаёт/меняет
  запись `Old Name` так, чтобы она указывала на заменяющий архив
  (`ArchiveInfo::replaced`). См.
  [архивы: зависимости и замены](../file-formats/archives.md#зависимости-и-замены).
- Для игр/меню движок автоматически добавляет зависимость `Spring content v1`
  (`springcontent.sdz`), для карт — `Map Helper v1` (`maphelper.sdz`)
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L785-L806)).

## Практическая реализация

### Минимальная игра

Поместите `modinfo.lua` в корень архива игры (рядом с `gamedata/`,
`LuaRules/`, `LuaUI/`). Если файл лежит во вложенной папке, сканер его не
увидит.

```lua
-- modinfo.lua в корне архива игры
return {
    name        = "My Test Game",
    shortname   = "MTG",
    version     = "v1.0",
    mutator     = "",
    description = "Test game for Recoil Engine",
    modtype     = 1, -- primary (0 hidden, 1 primary, 3 map, 4 base, 5 menu)
    depend      = {
        -- "Some Base Game v2.0",
    },
    replace     = {
        -- "Old Test Game v0.9",
    },
    onlyLocal   = false,

    -- Произвольные метаданные (не обрабатываются движком):
    author      = "Example",
    license     = "GPL-2.0-or-later",
    url         = "https://example.invalid/",
}
```

Имя, которое увидит лобби и команда `--game`, — `My Test Game v1.0`
(`name` + пробел + `version`).

### Пример basecontent

Пример basecontent —
[`cont/base/springcontent/modinfo.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/modinfo.lua):

```lua
local modinfo = {
    name        = "Spring content v1",
    description = "Mods can depend on this archive to get all the spring content",
    modtype     = 4, -- base
    depend      = { 'Spring Bitmaps' },
}
return modinfo
```

### Как проверить

1. Запустите игру с `LogSections = ArchiveScanner:30,VFS:30` в
   `springsettings.cfg` и найдите в `infolog.txt` строку
   `Found new game: ...`.
2. Проверьте, что игра доступна в лобби/`unitsync` (список primary-игр).
3. При необходимости прочитайте метаданные из Lua (unsynced):
   `VFS.GetArchiveInfo("My Test Game v1.0")` вернёт таблицу info-полей
   (`name`, `shortname`, `version`, `mutator`, `game`, `shortgame`,
   `description`, `mapfile`, `modtype` и custom-ключи).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Сканер пишет `missing modinfo.lua/mapinfo.lua`, архив не становится игрой | `modinfo.lua` лежит не в корне архива или называется иначе | Поиск идёт по `ar->FileExists("modinfo.lua")`; перенесите файл в корень архива |
| Игра не появляется в списке игр | Нет `name` или `modtype = 1` (по умолчанию `0` hidden); либо ошибка Lua в `modinfo.lua` | Исправьте таблицу; проверьте `modtype` и синтаксис Lua. Помните: ошибки `modinfo.lua` не попадают в `brokenArchives` и могут не логироваться как `failed to scan` |
| Правила игры из `modinfo.lua` не действуют | `modinfo.lua` — только метаданные архива | Перенесите правила в `gamedata/modrules.lua` ([modrules.md](modrules.md)) |
| Предупреждение `version "v1.0" included in name "..."` | Версия уже входит в `name` | Уберите дублирование версии в `name` или не задавайте `version` повторно |
| `depend`/`replace` не работают как info-поля | Эти ключи зарезервированы (`IsReservedKey`) и читаются отдельно | Оформляйте их как Lua-массивы строк, а не как произвольные значения |
| Ожидание, что `url`/`author`/`license` валидируются движком | Это custom-метаданные вне `knownTags` | Читайте их через `VFS.GetArchiveInfo` в своём лобби/игре |
| `modinfo.tdf` не подхватывается | В pinned commit `ScanArchive` проверяет только `modinfo.lua` | Используйте `modinfo.lua`; legacy TDF этим путём не поддерживается (`VERIFIED_SOURCE`) |

## Где ещё используется

- `CModInfo::Init` берёт из `ArchiveData` `humanName`, `shortName`, `version`,
  `mutator`, `description` для `Game.gameName`/`gameVersion`/`modName` и т.п.
  ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L159-L175)).
- `VFS.GetArchiveInfo(archiveName)` возвращает таблицу info-полей.
- `lobby`/`unitsync` используют `GetPrimaryMods()`, `GetArchiveData`,
  `GetModOptionCount()` (см. [modoptions.md](modoptions.md)).

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    `ArchiveData` строится из Lua-таблицы в
    [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L129-L280):
    ключи приводятся к нижнему регистру, скалярные значения сохраняются с
    типом (string/number/bool), `modtype` читается как integer, `depend` и
    `replace` — как массивы строк. Ключ `name_pure` заполняется исходным
    `name`, если движок добавил к `name` суффикс версии.

    `ScanArchiveLua` (`ArchiveScanner.cpp`) возвращает `false` при ошибке
    чтения/исполнения/валидации и пишет текст в `err`; вызывающий
    `ScanArchive` в этом commit не проверяет возврат и не использует `err`.
    Именно поэтому ошибки `modinfo.lua` не помечают архив как
    `brokenArchives`, а игра с `modtype = 0` просто не попадает в
    `GetPrimaryMods()` и не находится через
    `ArchiveNameResolver::GetGameByExactName` (требует `IsValid`).

    `VFS.GetArchiveInfo` реализован в
    [`LuaArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L112-L205)
    и возвращает только info-items архива; `GetKeyDescription` для
    неизвестных ключей даёт `<custom property>`.

??? info "Источники и проверка достоверности"
    - [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L129-L280), [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L71-L85), [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L785-L806)
    - [`LuaArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L112-L205), [`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L159-L175)
    - `rts/System/FileSystem/ArchiveNameResolver.cpp`,
      `cont/base/springcontent/modinfo.lua`,
      `doc/site/content/articles/modrules-and-others.markdown`
    - Статусы: `VERIFIED_SOURCE` для поведения сканера и полей; факт
      отсутствия обработки ошибок `ScanArchiveLua` в `ScanArchive` проверен по
      исходникам pinned commit.

## Связанные материалы

- [modoptions.md](modoptions.md), [modrules.md](modrules.md),
  [start-scripts.md](start-scripts.md), [customparams.md](customparams.md)
- [../file-formats/archives.md](../file-formats/archives.md)
- [../file-formats/vfs.md](../file-formats/vfs.md)
- [../tools/game-archives.md](../tools/game-archives.md)
