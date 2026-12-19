# `modinfo.lua`: метаданные игрового архива

`modinfo.lua` лежит в **корне** игрового архива (`.sd7`/`.sdz`/`.sdd`) и
читается `CArchiveScanner::ScanArchiveLua` при сканировании архивов. Он
описывает архив для движка, лобби и `unitsync`, а не игровые правила (правила
движка — `gamedata/modrules.lua`, см. [modrules.md](modrules.md)).

## Реальные поля

`knownTags` в [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L71-L85):

| Поле (регистронезависимо) | Тип | Обязательно (в `IsValid`) | Смысл / примечание |
|---|---|---|---|
| `name` | string | да | Человекочитаемое имя (например, `My Game`). Если `version` не входит в `name`, движок добавляет `" " .. version` к `name`, оригинал сохраняется в `name_pure` |
| `shortname` | string | нет | Короткое имя (например, `MG`), используется для разрешения имён (`ArchiveNameResolver::GetGameByShortName`) |
| `version` | string | нет | Версия (например, `v1.0`); участвует в `name=<name> <version>` |
| `mutator` | string | нет | Строка мутатора (доступна в `Game.gameMutator`/`Game.modMutator`) |
| `game` | string | нет | Дополнительное имя игры (информационное) |
| `shortgame` | string | нет | Короткое имя игры (информационное) |
| `description` | string | нет | Описание |
| `mapfile` | string | нет | Для карт: путь к `.smf` внутри архива; ускоряет сканирование (если нет — сканер ищет `.smf`) |
| `modtype` | integer | да | `0` hidden, `1` primary, `3` map, `4` base, `5` menu (`2` не используется); для карт выставляется автоматически `3` |
| `depend` | table (array строк) | нет | Зависимые архивы (имена/версии/архивы/rapid tags); зарезервированное ключевое слово |
| `replace` | table (array строк) | нет | Архивы, которые этот архив заменяет; зарезервировано |
| `onlyLocal` | bool | нет | Если true — движок не слушает входящие соединения (`CGameSetup::Init` читает `onlyLocal`) |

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

Источник: [`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L129-L280),
[`LuaArchive.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L112-L205).

## Валидация и `modtype`

- `ArchiveData::IsValid` требует наличия `name` и `modtype`; иначе
  возвращает `false` и текст `Missing required tag "..."`.
- В `ScanArchive` вызов `ScanArchiveLua` не прерывает сканирование при
  `IsValid == false` (строка ошибки не приводит к исключению в этом месте),
  однако `modtype` по умолчанию равен `0` (`hidden`), а `GetPrimaryMods()`
  отдаёт только `modtype == primary (1)`; `ArchiveNameResolver::GetGameByExactName`
  требует `IsValid`.
- `IsGame()` = `modtype` hidden или primary; `IsBase()` = 4; `IsMenu()` = 5;
  `IsMap()` = 3. Для карт (`mapinfo.lua` или найденный `.smf`) сканер
  принудительно ставит `modType = 3`.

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
  [../file-formats/archives.md](../file-formats/archives.md#зависимости-и-замены).
- Для игр/меню движок автоматически добавляет зависимость `Spring content v1`
  (`springcontent.sdz`), для карт — `Map Helper v1` (`maphelper.sdz`)
  ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L785-L806)).

## Пример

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

Пример basecontent — [`cont/base/springcontent/modinfo.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/modinfo.lua):

```lua
local modinfo = {
    name        = "Spring content v1",
    description = "Mods can depend on this archive to get all the spring content",
    modtype     = 4, -- base
    depend      = { 'Spring Bitmaps' },
}
return modinfo
```

## Где ещё используется

- `CModInfo::Init` берёт из `ArchiveData` `humanName`, `shortName`, `version`,
  `mutator`, `description` для `Game.gameName`/`gameVersion`/`modName` и т.п.
  ([`ModInfo.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L159-L175)).
- `VFS.GetArchiveInfo(archiveName)` возвращает таблицу info-полей
  (`name`, `shortname`, `version`, `mutator`, `game`, `shortgame`,
  `description`, `mapfile`, `modtype` и custom-ключи).
- `lobby`/`unitsync` используют `GetPrimaryMods()`, `GetArchiveData`,
  `GetModOptionCount()` (см. [modoptions.md](modoptions.md)).

## Ограничения и ошибки

- Файл должен называться `modinfo.lua` (поиск в `ScanArchive` идёт по
  `ar->FileExists("modinfo.lua")`) и лежать в корне архива.
- Если в архиве нет ни `modinfo.lua`, ни `mapinfo.lua`, ни `.smf` — сканер
  логирует `missing modinfo.lua/mapinfo.lua`, архив не станет игрой/картой.
- Ошибка исполнения Lua или невалидная таблица → архив попадает в
  `brokenArchives`/`failed to scan`; включайте
  `LogSections=ArchiveScanner:30,VFS:30`.
- Не используйте ключ `modType` в другом регистре? Он читается
  регистронезависимо (`StringToLower`), но в примерах используется `modtype`.
- `modinfo.tdf` в комментарии `LuaVFS.cpp` упоминается как возможный, но
  `ScanArchive` в pinned commit проверяет только `modinfo.lua` — legacy TDF
  `modinfo` не поддерживается этим путём (`VERIFIED_SOURCE`).

## Связанные разделы

- [modoptions.md](modoptions.md), [modrules.md](modrules.md),
  [start-scripts.md](start-scripts.md)
- [../file-formats/archives.md](../file-formats/archives.md)
- [../tools/game-archives.md](../tools/game-archives.md)

## Источники

`rts/System/FileSystem/ArchiveScanner.cpp`, `ArchiveNameResolver.cpp`,
`rts/Sim/Misc/ModInfo.cpp`, `rts/Lua/LuaArchive.cpp`,
`cont/base/springcontent/modinfo.lua`,
`doc/site/content/articles/modrules-and-others.markdown`.
