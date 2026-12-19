# Неподдерживаемые возможности

Список форматов, API и механизмов, которые **не поддерживаются** Recoil Engine
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) либо не
входят в его объём. Основано на исходниках pinned commit (`VERIFIED_SOURCE`),
где не указано иное. Страница помогает не тратить время на форматы и вызовы,
которые движок не обрабатывает.

## Графика и рендер

| Возможность | Статус | Пояснение / источник |
|---|---|---|
| Vulkan, Direct3D 11/12, Metal | `UNSUPPORTED` | Рендер только на OpenGL; иных бэкендов в `rts/Rendering/` нет |
| Импорт PBR-материалов glTF (metallic-roughness, normal maps, KHR-расширения материалов) | `UNSUPPORTED` | glTF/GLB загружаются через fastgltf, но материалы/встроенные текстуры не используются: текстуры задаются `tex1`/`tex2` в метафайле/`extras` ([`GLTFParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L292-L370), [../file-formats/models.md](../file-formats/models.md)) |
| FBX, STL, USD, другие форматы вне whitelist | `UNSUPPORTED` | `CheckAssimpWhitelist` допускает только `3ds`, `dae`, `lwo`, `obj`, `blend` (плюс S3O/3DO/glTF/GLB) ([`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp)) |
| LOD-рендер моделей (2D-биллборды), `/distdraw`, `UnitLodDist` | `REMOVED` | Удалено в 2025.01 (`migrating-from-spring.md`) |
| `AdvSky`, `/dynamicsky` | `REMOVED` | Удалено; см. [../migration/from-spring.md](../migration/from-spring.md) |
| `gl.UnitGL4`, `gl.FeatureGL4`, `gl.FeatureShapeGL4`, `gl.UnitShapeGL4` | `REMOVED` | Удалены в 2025.06 ([`changelog-2025-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown)) |

> **Уточнение:** `gl.UnitShape`/`gl.FeatureShape` (и `*Textures`) **не удалены**
> и зарегистрированы в `LuaOpenGL.cpp` (`VERIFIED_SOURCE`); они требуют
> включённой отрисовки (`CheckDrawingEnabled`). Не путайте их с удалёнными
> `gl.*GL4`.

## Форматы файлов

| Формат/возможность | Статус | Пояснение |
|---|---|---|
| Игровые/картовые архивы `.7z`/`.zip` с «сырым» расширением | `UNSUPPORTED` | Сканер видит только `.sd7` (7z), `.sdz` (zip), `.sdd`, `.sdp`, `.sva` ([`ArchiveLoader.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L17-L31)) |
| Солидные `.sd7` | `PARTIAL` | Может быть отклонён с ошибкой/предупреждением `reading primary meta-file ... too expensive`; упаковывать с `-ms=off` ([`ArchiveScanner.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L570-L597)) |
| Палитровые (indexed) изображения | `PARTIAL` | Официальное руководство по миграции утверждает, что не принимаются; код `Bitmap.cpp` содержит ветку обработки 8-bit палитры — возможны различия по путям загрузки. Проверяйте свои файлы; используйте RGBA/DDS ([../file-formats/textures.md](../file-formats/textures.md)) |
| `FLAC`, `Opus` | `UNSUPPORTED` (`PARTIAL`) | В `rts/System/Sound/OpenAL/` есть декодеры Ogg/Vorbis, WAV, MP3 (`dr_mp3`); отдельных декодеров FLAC/Opus не найдено ([../file-formats/audio.md](../file-formats/audio.md)) |
| Нативные для движка `.s3o` с collision-данными (`collisionData != 0`) | `UNSUPPORTED` | `S3OHeader.collisionData` должен быть `0`; collision-данные не поддерживаются ([../models/s3o-spec.md](../models/s3o-spec.md)) |
| SMF/SMT — собственные бинарные форматы (без PNG-сжатия) | `VERIFIED_SOURCE` | `.smf`/`.smt` читаются парсерами движка (`rts/Map/SMF/SMFFormat.h`, `SMFMapFile.cpp`); PNG-сжатие для SMF не предусмотрено; подробнее [../file-formats/maps.md](../file-formats/maps.md) |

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
| `SendToUnsynced` с типами кроме `nil/boolean/number/string/table` | `UNSUPPORTED` | Вызывает ошибку `Incorrect data type for SendToUnsynced()` |

## Отладка и инструментарий

- Встроенного графического отладчика Lua/C++ нет; используются `infolog.txt`,
  GDB/LLDB, Tracy, `perf` (см. [../debugging/index.md](../debugging/index.md)).
- `--list-ceg-classes` в 2026.11.11 **не работает** (segfault, exit 139) —
  это известный дефект, а не возможность (`VERIFIED_RUNTIME`).
- В репозитории нет готового CLI-валидатора S3O и нет собранного по умолчанию
  `demotool` (таргет `EXCLUDE_FROM_ALL`).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Модель `.fbx`/`.stl`/`.usd` не грузится | Формат вне whitelist Assimp | Экспортируйте в S3O/3DO/glTF/GLB или `3ds`/`dae`/`lwo`/`obj`/`blend` |
| Текстуры/материалы glTF не видны | PBR-материалы не поддерживаются | Задайте `tex1`/`tex2` через `<model>.lua`/`extras` и `unittextures/` |
| Архив `.zip`/`.7z` не найден | Расширение не из списка сканера | Переименуйте/упакуйте `.sd7`/`.sdz` |
| Солидный `.sd7` отклонён | Требуется не-солидное сжатие | Упакуйте с `-ms=off` |
| Звук `.flac`/`.opus` не играет | Нет декодеров | Конвертируйте в Ogg/Vorbis, WAV или MP3 |
| `attempt to call a nil value` для `Spring.MapArchive` | API удалён | Используйте `VFS.UseArchive` (unsynced) |
| Иконки `^123` не отображаются | Механизм удалён в 2025.06 | Перейдите на `icontypes.lua`/атласы |
| Ошибка `Incorrect data type for SendToUnsynced()` | Передан неподдерживаемый тип | Передавайте `nil/boolean/number/string/table` |
| `gl.UnitShape`/`gl.FeatureShape` якобы удалены | Их путают с удалёнными `gl.*GL4` | Эти функции существуют (`LuaOpenGL.cpp`); проверьте параметры/контекст отрисовки |

## Связанные разделы

- [index.md](index.md), [engine-limitations.md](engine-limitations.md),
  [experimental.md](experimental.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../migration/from-spring.md](../migration/from-spring.md)
- [../tools/index.md](../tools/index.md)

??? note "Внутреннее устройство движка (C++)"
    - Проверка `gl.UnitShape`/`gl.FeatureShape`:
      [`LuaOpenGL.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1884-L1903),
      [`LuaOpenGL.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L2050-L2075)
      (`REGISTER_LUA_CFUNC(UnitShape)`, `REGISTER_LUA_CFUNC(FeatureShape)`).
    - Формат SMF/SMT:
      [`SMFFormat.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Map/SMF/SMFFormat.h#L43-L70),
      `SMFMapFile.cpp`.

??? info "Источники и проверка достоверности"
    - `rts/Rendering/Models/*`, `rts/System/FileSystem/ArchiveLoader.cpp`,
      `rts/System/FileSystem/ArchiveScanner.cpp`, `rts/System/Sound/OpenAL/*`,
      `rts/Lua/LuaVFS.cpp`, `rts/Lua/LuaHandleSynced.cpp`, `CMakeLists.txt`,
      `rts/Lua/LuaOpenGL.cpp`, `rts/Map/SMF/*`,
      `doc/site/content/docs/guides/migrating-from-spring.md`,
      `doc/site/content/changelogs/*.markdown`, `inventory/runtime/help.txt`.
    - Неподдерживаемые возможности подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`), где не указано иное; `--list-ceg-classes` —
      `VERIFIED_RUNTIME`.

## Следующий шаг

Список экспериментальных функций и известных дефектов:
[experimental.md](experimental.md).
