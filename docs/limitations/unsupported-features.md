# Неподдерживаемые возможности

Список форматов, API и механизмов, которые **не поддерживаются** Recoil Engine
2026.11.11 (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) либо не входят
в его объём. Основано на исходниках pinned commit (`VERIFIED_SOURCE`), где не
указано иное.

## Графика и рендер

| Возможность | Статус | Пояснение / источник |
|---|---|---|
| Vulkan, Direct3D 11/12, Metal | `UNSUPPORTED` | Рендер только на OpenGL; иных бэкендов в `rts/Rendering/` нет |
| Импорт PBR-материалов glTF (metallic-roughness, normal maps, KHR-расширения материалов) | `UNSUPPORTED` | glTF/GLB загружаются через fastgltf, но материалы/встроенные текстуры не используются: текстуры задаются `tex1`/`tex2` в метафайле/`extras` ([`GLTFParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L292-L370), [../file-formats/models.md](../file-formats/models.md)) |
| FBX, STL, USD, другие форматы вне whitelist | `UNSUPPORTED` | `CheckAssimpWhitelist` допускает только `3ds`, `dae`, `lwo`, `obj`, `blend` (плюс S3O/3DO/glTF/GLB) ([`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp)) |
| LOD-рендер моделей (2D-биллборды), `/distdraw`, `UnitLodDist` | `REMOVED` | Удалено в 2025.01 (`migrating-from-spring.md`) |
| `AdvSky`, `/dynamicsky` | `REMOVED` | Удалено; см. [../migration/from-spring.md](../migration/from-spring.md) |
| `gl.UnitGL4`, `gl.FeatureGL4`, `gl.FeatureShapeGL4`, `gl.UnitShapeGL4` | `REMOVED` | Удалены в 2025.06 ([`changelog-2025-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown)) |

## Форматы файлов

| Формат/возможность | Статус | Пояснение |
|---|---|---|
| Игровые/картовые архивы `.7z`/`.zip` с «сырым» расширением | `UNSUPPORTED` | Сканер видит только `.sd7` (7z), `.sdz` (zip), `.sdd`, `.sdp`, `.sva` ([`ArchiveLoader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L17-L31)) |
| Солидные `.sd7` | `PARTIAL` | Может быть отклонён с ошибкой/предупреждением `reading primary meta-file ... too expensive`; упаковывать с `-ms=off` ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L570-L597)) |
| Палитровые (indexed) изображения | `PARTIAL` | Официальное руководство по миграции утверждает, что не принимаются; код `Bitmap.cpp` содержит ветку обработки 8-bit палитры — возможны различия по путям загрузки. Проверяйте свои файлы; используйте RGBA/DDS ([../file-formats/textures.md](../file-formats/textures.md)) |
| `FLAC`, `Opus` | `UNSUPPORTED` (`PARTIAL`) | В `rts/System/Sound/OpenAL/` есть декодеры Ogg/Vorbis, WAV, MP3 (`dr_mp3`); отдельных декодеров FLAC/Opus не найдено ([../file-formats/audio.md](../file-formats/audio.md)) |
| Нативные для движка `.s3o` с collision-данными (`collisionData != 0`) | `UNSUPPORTED` | `S3OHeader.collisionData` должен быть `0`; collision-данные не поддерживаются ([../models/s3o-spec.md](../models/s3o-spec.md)) |
| PNG-сжатие для `.smf`? | — | SMF/SMT — собственные бинарные форматы; подробнее [../file-formats/maps.md](../file-formats/maps.md) |

## Сеть, Lua и API

| Возможность | Статус | Пояснение |
|---|---|---|
| Встроенный lobby/матчмейкинг/аккаунты | `UNSUPPORTED` | Вне движка; движок — игровой сервер/клиент |
| `Spring.MapArchive`/`Spring.UnmapArchive` | `REMOVED` | Удалены из Lua-API (закомментированы в `LuaVFS.cpp`); использовать `VFS.UseArchive` (unsynced) |
| `snext`, `spairs`, `sipairs` | `REMOVED` | Удалены; используйте `next`/`pairs`/`ipairs` |
| Python bindings для Skirmish AI | `REMOVED` | Удалены в 2025.06 |
| Java bindings для Skirmish AI | `REMOVED` | Удалены в 2026.07 |
| 32-битные сборки | `REMOVED` | Удалены в 2025.06; `CMakeLists.txt` требует 64-bit |
| `tdfID` в weapon defs | `REMOVED` | Удалён в 2025.01; использовать `weaponDefID` |
| `Platform.glSupport16/24/32bitDepthBuffer` | `REMOVED` | Используйте `Platform.glSupportDepthBufferBitDepth` |
| `Game.allowTeamColors` | `REMOVED` | Всегда `true`; не настраивается |
| `^123`-ссылки на иконки в `gl.Texture` | `REMOVED` | Заменено на `icontypes.lua` UV/атласы и icon API (2025.06) |
| Синтаксис `tdf`-файлов (`.tdf`) для Lua defs | `REMOVED` | Lua defs заменили старый TDF-формат в Recoil; исторические `.tdf`-парсеры удалены (`PARTIAL` — проверяйте конкретные файлы) |
| `CSphereParticleSpawner` | `REMOVED` | Идентичен `CSimpleParticleSystem`; удалён в 2026.06 |
| `loadstring` с байткодом в обычном режиме | `UNSUPPORTED` | Отклоняется вне devmode (2025.04) |
| `Spring.GetUnitCommands(id, 0)` / `GetFactoryCommands(id, 0)` | `DEPRECATED` | Используйте `GetUnitCommandCount`/`GetFactoryCommandCount` |
| `gl.UnitShape`/`gl.FeatureShape`? | `PARTIAL` | Проверяйте актуальный список в [../lua-api/index.md](../lua-api/index.md) |
| `SendToUnsynced` с типами кроме `nil/boolean/number/string/table` | `UNSUPPORTED` | Вызывает ошибку `Incorrect data type for SendToUnsynced()` |

## Отладка и инструментарий

- Встроенного графического отладчика Lua/C++ нет; используются `infolog.txt`,
  GDB/LLDB, Tracy, `perf` (см. [../debugging/index.md](../debugging/index.md)).
- `--list-ceg-classes` в 2026.11.11 **не работает** (segfault, exit 139) —
  это известный дефект, а не возможность (`VERIFIED_RUNTIME`).
- В репозитории нет готового CLI-валидатора S3O и нет собранного по умолчанию
  `demotool` (таргет `EXCLUDE_FROM_ALL`).

## Связанные разделы

- [index.md](index.md), [engine-limitations.md](engine-limitations.md),
  [experimental.md](experimental.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../migration/from-spring.md](../migration/from-spring.md)
- [../tools/index.md](../tools/index.md)

## Источники

`rts/Rendering/Models/*`, `rts/System/FileSystem/ArchiveLoader.cpp`,
`rts/System/FileSystem/ArchiveScanner.cpp`, `rts/System/Sound/OpenAL/*`,
`rts/Lua/LuaVFS.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `CMakeLists.txt`,
`doc/site/content/docs/guides/migrating-from-spring.md`,
`doc/site/content/changelogs/*.markdown`, `inventory/runtime/help.txt`.
