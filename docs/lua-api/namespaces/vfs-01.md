<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# VFS — AbortDownload — PackS16

Файловый API VFS. См. [VFS и файловые форматы](../../file-formats/vfs.md).

Страниц в группе: 2; функций на странице: 25.

Другие страницы группы: [PackS16 — ZlibDecompress](vfs-02.md)

---

### `VFS.AbortDownload` {#fn-vfs-abortdownload}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.AbortDownload(id: integer) -> boolean removed
```

Abort a queued or active archive download.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `id` | `integer` | да | — | Download queue identifier. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `removed` | Whether a matching queued or active download was removed. |

**Контексты:** LuaMenu, LuaUI

**Источник:** [rts/Lua/LuaVFSDownload.cpp:346](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFSDownload.cpp#L346)

**Регистрация в C++:** `AbortDownload` — [rts/Lua/LuaVFSDownload.cpp:310](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFSDownload.cpp#L310)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.CalculateHash` {#fn-vfs-calculatehash}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.CalculateHash(input: string, hashType: HashType) -> string? hash
```

Calculates hash of a given string.

- MD5 gets base64 encoded.
- SHA512 gets hex encoded.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `input` | `string` | да | — |  |
| 2 | `hashType` | `HashType` | да | — | Hash type. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `hash` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:862](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L862)

**Регистрация в C++:** `CalculateHash` — [rts/Lua/LuaVFS.cpp:205](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L205)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.CompressFolder` {#fn-vfs-compressfolder}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.CompressFolder(folderPath: string, archiveType: string?, compressedFilePath: string?, includeFolder: boolean?, mode: string?) -> nil
```

Compresses the specified folder.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `folderPath` | `string` | да | — |  |
| 2 | `archiveType` | `string?` | нет | `"zip"` | (Default: `"zip"`) The compression type (can currently be only `"zip"`). |
| 3 | `compressedFilePath` | `string?` | нет | `(folderPath + ".sdz").c_str()` | (Default: `folderPath .. ".sdz"`) |
| 4 | `includeFolder` | `boolean?` | нет | `false` | (Default: `false`) Whether the archive should have the specified folder as root. |
| 5 | `mode` | `string?` | нет | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:771](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L771)

**Регистрация в C++:** `CompressFolder` — [rts/Lua/LuaVFS.cpp:240](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L240)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.DirList` {#fn-vfs-dirlist}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.DirList(directory: string, pattern: string?, mode: string?, recursive: boolean?) -> string[] filenames
```

List files in a directory.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `directory` | `string` | да | — | Path to directory, lowercase only. Use linux style path separators, e.g. `"foo/bar/"`. |
| 2 | `pattern` | `string?` | нет | `"*"` | (Default: `"*"`) |
| 3 | `mode` | `string?` | нет | — | VFS modes are single char strings and can be concatenated; doing specifies an order of preference for the mode (i.e. location) from which to include files. |
| 4 | `recursive` | `boolean?` | нет | `false` | (Default: `false`) |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `filenames` |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L475)

**Регистрация в C++:** `SyncDirList` — [rts/Lua/LuaVFS.cpp:219](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L219); `UnsyncDirList` — [rts/Lua/LuaVFS.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L233)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.DownloadArchive` {#fn-vfs-downloadarchive}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.DownloadArchive(filename: string, category: string) -> nil
```

Queue an archive download through pr-downloader.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `filename` | `string` | да | — | Archive or rapid package name. |
| 2 | `category` | `string` | да | — | One of `map`, `game`, or `engine`. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Контексты:** LuaMenu, LuaUI

**Источник:** [rts/Lua/LuaVFSDownload.cpp:315](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFSDownload.cpp#L315)

**Регистрация в C++:** `DownloadArchive` — [rts/Lua/LuaVFSDownload.cpp:309](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFSDownload.cpp#L309)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.FileExists` {#fn-vfs-fileexists}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.FileExists(filename: string, mode: string?) -> boolean exists
```

Check if file exists in VFS.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `filename` | `string` | да | — | Path to file, lowercase only. Use linux style path separators, e.g. `"foo/bar.txt"`. |
| 2 | `mode` | `string?` | нет | — | VFS modes are single char strings and can be concatenated; doing specifies an order of preference for the mode (i.e. location) from which to include files. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `exists` | `true` if the file exists, otherwise `false`. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:436](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L436)

**Регистрация в C++:** `SyncFileExists` — [rts/Lua/LuaVFS.cpp:218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L218); `UnsyncFileExists` — [rts/Lua/LuaVFS.cpp:232](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L232)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetAllArchives` {#fn-vfs-getallarchives}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetAllArchives() -> string[] archiveNames
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `archiveNames` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:82](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L82)

**Регистрация в C++:** `GetAllArchives` — [rts/Lua/LuaArchive.cpp:29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L29)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetArchiveChecksum` {#fn-vfs-getarchivechecksum}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetArchiveChecksum(archiveName: string) -> string singleArchiveChecksum, string completeArchiveChecksum
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `archiveName` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `singleArchiveChecksum` |  |
| `string` | `completeArchiveChecksum` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:255](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L255)

**Регистрация в C++:** `GetArchiveChecksum` — [rts/Lua/LuaArchive.cpp:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L38)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetArchiveContainingFile` {#fn-vfs-getarchivecontainingfile}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetArchiveContainingFile(filename: string, mode: string?) -> string? archiveName
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `filename` | `string` | да | — | Path to file, lowercase only. Use linux style path separators, e.g. `"foo/bar.txt"`. |
| 2 | `mode` | `string?` | нет | — | VFS modes are single char strings and can be concatenated; doing specifies an order of preference for the mode (i.e. location) from which to include files. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `archiveName` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:610](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L610)

**Регистрация в C++:** `GetArchiveContainingFile` — [rts/Lua/LuaVFS.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L237)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetArchiveDependencies` {#fn-vfs-getarchivedependencies}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetArchiveDependencies(archiveName: string) -> string[] archiveNames
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `archiveName` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `archiveNames` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:215](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L215)

**Регистрация в C++:** `GetArchiveDependencies` — [rts/Lua/LuaArchive.cpp:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L35)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetArchiveInfo` {#fn-vfs-getarchiveinfo}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetArchiveInfo(archiveName: string) -> ArchiveInfo? archiveInfo
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `archiveName` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `ArchiveInfo?` | `archiveInfo` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:170](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L170)

**Регистрация в C++:** `GetArchiveInfo` — [rts/Lua/LuaArchive.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L34)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetArchivePath` {#fn-vfs-getarchivepath}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetArchivePath(archiveName: string) -> string? archivePath
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `archiveName` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `archivePath` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L129)

**Регистрация в C++:** `GetArchivePath` — [rts/Lua/LuaArchive.cpp:33](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L33)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetArchiveReplaces` {#fn-vfs-getarchivereplaces}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetArchiveReplaces(archiveName: string) -> string[] archiveNames
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `archiveName` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `archiveNames` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:233](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L233)

**Регистрация в C++:** `GetArchiveReplaces` — [rts/Lua/LuaArchive.cpp:36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L36)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetAvailableAIs` {#fn-vfs-getavailableais}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetAvailableAIs(gameArchiveName: string?, mapArichiveName: string?) -> AIInfo[] ais
```

Get a list of all Spring AIs.

The optional gameName and mapName parameters can be used to include game/map
specific LuaAIs in the list.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `gameArchiveName` | `string?` | нет | `""` |  |
| 2 | `mapArichiveName` | `string?` | нет | `""` |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `AIInfo[]` | `ais` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:308](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L308)

**Регистрация в C++:** `GetAvailableAIs` — [rts/Lua/LuaArchive.cpp:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L42)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetFileAbsolutePath` {#fn-vfs-getfileabsolutepath}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetFileAbsolutePath(filename: string, mode: string?) -> string? absolutePath
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `filename` | `string` | да | — | Path to file, lowercase only. Use linux style path separators, e.g. `"foo/bar.txt"`. |
| 2 | `mode` | `string?` | нет | — | VFS modes are single char strings and can be concatenated; doing specifies an order of preference for the mode (i.e. location) from which to include files. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `absolutePath` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:578](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L578)

**Регистрация в C++:** `GetFileAbsolutePath` — [rts/Lua/LuaVFS.cpp:236](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L236)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetGames` {#fn-vfs-getgames}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetGames() -> string[] gameNames
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `gameNames` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:63](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L63)

**Регистрация в C++:** `GetGames` — [rts/Lua/LuaArchive.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L28)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetLoadedArchives` {#fn-vfs-getloadedarchives}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetLoadedArchives() -> string[] archiveNames
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `archiveNames` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:115](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L115)

**Регистрация в C++:** `GetLoadedArchives` — [rts/Lua/LuaArchive.cpp:31](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L31)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetMaps` {#fn-vfs-getmaps}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetMaps() -> string[] mapNames
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string[]` | `mapNames` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L52)

**Регистрация в C++:** `GetMaps` — [rts/Lua/LuaArchive.cpp:27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L27)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.GetNameFromRapidTag` {#fn-vfs-getnamefromrapidtag}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.GetNameFromRapidTag(rapidTag: string) -> string archiveName
```

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `rapidTag` | `string` | да | — |  |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | `archiveName` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:280](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L280)

**Регистрация в C++:** `GetNameFromRapidTag` — [rts/Lua/LuaArchive.cpp:40](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L40)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.HasArchive` {#fn-vfs-hasarchive}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.HasArchive() -> boolean hasArchive
```

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `boolean` | `hasArchive` |  |

**Контексты:** LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaArchive.cpp:101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L101)

**Регистрация в C++:** `HasArchive` — [rts/Lua/LuaArchive.cpp:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaArchive.cpp#L30)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.Include` {#fn-vfs-include}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.Include(filename: string, environment: table?, mode: string?) -> any module
```

Loads and runs lua code from a file in the VFS.

The path is relative to the main Spring directory, e.g.

```lua
VFS.Include('LuaUI/includes/filename.lua', nil, vfsmode)
```

The environment arg sets the global environment (see generic lua refs). In
almost all cases, this should be left `nil` to preserve the current env.

If the provided, any non-local variables and functions defined in
`filename.lua` are then accessable via env. Vise-versa, any variables
defined in env prior to passing to `VFS.Include` are available to code in the
included file. Code running in `filename.lua` will see the contents of env in
place of the normal global environment.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `filename` | `string` | да | — | Path to file, lowercase only. Use linux style path separators, e.g. `"foo/bar.txt"`. |
| 2 | `environment` | `table?` | нет | — | (Default: the current function environment) The global environment for the included file. |
| 3 | `mode` | `string?` | нет | — | VFS modes are single char strings and can be concatenated; doing specifies an order of preference for the mode (i.e. location) from which to include files. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `any` | `module` | The return value of the included file. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:281](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L281)

**Регистрация в C++:** `SyncInclude` — [rts/Lua/LuaVFS.cpp:216](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L216); `UnsyncInclude` — [rts/Lua/LuaVFS.cpp:230](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L230)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.LoadFile` {#fn-vfs-loadfile}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.LoadFile(filename: string, mode: string?) -> string? data
```

Load raw text data from the VFS.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `filename` | `string` | да | — | Path to file, lowercase only. Use linux style path separators, e.g. `"foo/bar.txt"`. |
| 2 | `mode` | `string?` | нет | — | VFS modes are single char strings and can be concatenated; doing specifies an order of preference for the mode (i.e. location) from which to include files. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | `data` | The contents of the file. |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L392)

**Регистрация в C++:** `SyncLoadFile` — [rts/Lua/LuaVFS.cpp:217](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L217); `UnsyncLoadFile` — [rts/Lua/LuaVFS.cpp:231](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L231)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.PackF32` {#fn-vfs-packf32}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.PackF32(...: number) -> string?
```

Convert signed 32-bit float(s) to binary string.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `...` | `number` | нет | — | Numbers to pack. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:1071](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L1071)

**Регистрация в C++:** `PackF32` — [rts/Lua/LuaVFS.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L193)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.PackF32` {#fn-vfs-packf32-2}

**call-out** · **VERIFIED_SOURCE** · **перегрузка 2**

```lua
VFS.PackF32(numbers: number[]) -> string?
```

Convert signed 32-bit float(s) to binary string.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `numbers` | `number[]` | да | — | Numbers to pack. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string?` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:1077](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L1077)

**Регистрация в C++:** `PackF32` — [rts/Lua/LuaVFS.cpp:193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L193)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---

### `VFS.PackS16` {#fn-vfs-packs16}

**call-out** · **VERIFIED_SOURCE**

```lua
VFS.PackS16(...: integer) -> string
```

Convert signed 16-bit integer(s) to binary string.

**Параметры**

| № | Имя | Тип | Обязательный | По умолчанию | Описание |
|---:|---|---|:---:|---|---|
| 1 | `...` | `integer` | нет | — | Numbers to pack. |

*Обязательность и значения по умолчанию по doc-аннотациям и вызовам `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации.*

**Возвращаемые значения**

| Тип | Имя | Описание |
|---|---|---|
| `string` | — |  |

**Контексты:** LuaGaia (synced), LuaGaia (unsynced), LuaIntro, LuaMenu, LuaRules (synced), LuaRules (unsynced), LuaUI

**Источник:** [rts/Lua/LuaVFS.cpp:1043](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L1043)

**Регистрация в C++:** `PackS16` — [rts/Lua/LuaVFS.cpp:191](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L191)

*Совместимость: Verified at 2026.11.11 (bf703434be). Статус: VERIFIED_SOURCE.*

---
