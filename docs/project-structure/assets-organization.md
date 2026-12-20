# Организация ассетов

Движок ищет ресурсы по фиксированным VFS-путям и через поля определений. Страница сводит воедино, куда класть модели, текстуры, иконки, звуки, скрипты и шрифты, и какие ограничения форматов подтверждены исходниками.

## Сводная таблица каталогов

| Каталог | Что содержит | Как ссылаются из defs/Lua |
|---|---|---|
| `objects3d/` | 3D-модели: `.s3o`, `.3do`, `.gltf`, `.glb`, а также форматы Assimp из whitelist (`.dae`, `.obj`, `.lwo`, `.blend` и др.) | `objectName`, `object`, `model` — имя файла в `objects3d/` |
| `unittextures/` | Текстуры моделей (`.tga`, `.dds`, `.png`, `.bmp` и др. через DevIL), `tatex/` для 3DO | имя текстуры внутри S3O/3DO; fallback `unittextures/<name>` |
| `unitpics/` | Buildpic (иконка юнита в меню постройки): `.dds`, `.png`, `.pcx`, `.bmp` | `buildPic` / `<unitName>.{dds,png,pcx,bmp}` |
| `sidepics/` | Картинки сторон для лобби/метаданных | мета-каталог сканера `sidepics/` |
| `icons/` | Иконки/картинки UI (в т. ч. кастомные иконки, если используются API) | через Lua API/`UnitDefs` `iconType`; проверяйте пути в Lua API |
| `bitmaps/` | Общие текстуры UI/эффектов | `VFS`/`gl.Texture`/внутренние пути |
| `anims/` | Анимации курсоров (PNG/BMP + `.txt`) | `cursors` / UI |
| `shaders/` | GLSL/ARB-шейдеры | `shaders/GLSL/*.glsl`, `shaders/GLSL/*.lua`, `shaders/ARB/*` |
| `scripts/` | Скрипты юнитов: `.cob` (COB) или `.lua` (LUS) | `script = "foo.lua"` → `scripts/foo.lua` |
| `sounds/` | Звуки: `.wav`, `.ogg` | `soundStart`, `sounds.*`, `SoundItems.file`; имя ищется в `sounds/` |
| `fonts/` | Шрифты (`.ttf`/`.otf`), если игра переопределяет шрифты | настройки/UI |
| `Lua*/` | Код и данные Lua-окружений | см. [lua-code-organization.md](lua-code-organization.md) |

??? note "Внутреннее устройство движка (C++): кто читает каталоги"
    - `objects3d/`: `rts/Rendering/Models/IModelParser.cpp` L44–L70, L214, L325 (whitelist парсеров и Assimp-импортёров — `rts/lib/CMakeLists.txt` L86–L133).
    - `unittextures/`: `rts/Rendering/Textures/S3OTextureHandler.cpp` L78–L82, L159–L165; `3DOTextureHandler.cpp` L197–L212.
    - `unitpics/`: `rts/Rendering/Units/UnitDrawerData.cpp` L526–L536.
    - `sidepics/`: `rts/System/FileSystem/ArchiveScanner.cpp` L114–L120.
    - `bitmaps/`, `anims/`, `shaders/`: basecontent `cont/base/springcontent/CMakeLists.txt` L1–L13, L52–L101.
    - `scripts/`: `rts/Sim/Units/UnitDef.cpp` L649–L650.
    - `sounds/`: `rts/Sim/Misc/CommonDefHandler.cpp` L58–L80; base `gamedata/sounds.lua`.
    - `Lua*/`: `rts/Lua/LuaRules.cpp`, `LuaUI.cpp`, `LuaGaia.cpp`, `LuaIntro.cpp`, `LuaMenu.cpp`.
    - Статус: `VERIFIED_SOURCE`.

## Модели

### Поддерживаемые форматы

`IModelParser.cpp` регистрирует парсеры по расширениям: `3do` (`C3DOParser`), `s3o` (`CS3OParser`), `gltf`/`glb` (`CGLTFParser`); Assimp (`CAssParser`) поддерживает ограниченный whitelist форматов (в `rts/lib/CMakeLists.txt` включены импортёры `3DS`, `COLLADA`, `LWO`, `OBJ`, `BLEND`; многие остальные отключены). Для glTF доступен флаг `s3ocompat` для совместимости осей/анимаций с S3O-воркфлоу; в `2026.09` добавлена поддержка `COLOR_0` (vertex color) для glTF.


### S3O: минимальная структура

S3O — бинарный формат Recoil/Spring, описанный в `rts/Rendering/Models/s3o.h`:

- `S3OHeader` (52 байта): `magic[12]` (`"Spring unit\0"`), `version`, `radius`, `height`, `midx/midy/midz`, `rootPiece`, `collisionData`, `texture1`, `texture2`. Нулевые `radius`/`height` парсер вычисляет сам; `midx/midy/midz` задают смещение центра.
- `Piece` (52 байта): `name`, `numchildren`, `children`, `numVertices`, `vertices`, `vertexType`, `primitiveType` (`0` triangles, `1` tri-strip, `2` quads), `vertexTableSize`, `vertexTable`, `collisionData`, `xoffset/yoffset/zoffset`.
- `Vertex` (32 байта): `x,y,z`, `nx,ny,nz`, `u,v` (8 float32, little-endian на x86/ARM).
- Индексы — 32-битные int; для `primitiveType=0` это список вершин треугольников (кратно 3).

Процедурная генерация кубов S3O показана в `examples/templates/rts-starter/tools/generate_assets.py` (размеры, смещения, вершины и индексы). Модель хранит имена текстур строками; движок ищет текстуру сначала по имени в VFS, затем как `unittextures/<name>`.

??? note "Внутреннее устройство движка (C++): S3O и загрузчики моделей"
    - Структуры и парсер: `rts/Rendering/Models/s3o.h` L8–L97; `S3OParser.cpp` L39–L185, L187–L255; `S3OTextureHandler.cpp` L78–L82.
    - `IModelParser.cpp` L44–L70; `rts/lib/CMakeLists.txt` L86–L133; glTF-гайд — `doc/site/content/docs/guides/getting-started/blender-gltf-import/_index.md` L10–L40, L68; changelog `2026-09` L103.
    - `examples/templates/rts-starter/tools/generate_assets.py` проверен генерацией файлов (`VERIFIED_TEST`); парсинг сгенерированных S3O в движке косвенно подтверждён headless-запуском `rts-starter` (`VERIFIED_RUNTIME`, без OpenGL-текстур; см. [templates.md](templates.md)).
    - Статус: `VERIFIED_SOURCE` / `DOCUMENTED` / `VERIFIED_TEST` / `VERIFIED_RUNTIME`.

### Ограничения и рекомендации

- **Модель обязательна** для unitdef в базовом загрузчике: без `objectName`/существующего файла в `objects3d/` unitdef удаляется (`cont/base/springcontent/gamedata/unitdefs.lua` L130–L150); с релиза `2025.01` отсутствие моделей в игре (в рантайме) упоминается как причина аварийного завершения в целях избежания рассинхронов.
- **S3O** не поддерживает скиннинг; анимация — по пивотам/кускам (piece), скрипты COB/LUS. **glTF** поддерживает скиннинг; встроенные анимации пока не поддерживаются (см. гайд Blender/glTF).
- Имена файлов моделей и текстур: предпочтительно без пробелов; в `UnitDef.cpp`/`weapondefs.lua` проверяется точное существование `objects3d/<name>` или `<name>.s3o`/`.3do`.
- Модели и текстуры не встраивайте в Lua; они должны быть в VFS-архиве игры/карты/base.

## Текстуры и изображения

- Загрузка растровых изображений идёт через DevIL (`CBitmap`), поддержка форматов определяется сборкой DevIL (TGA, PNG, JPEG, BMP, DDS и др.).
- Палитровые изображения **не принимаются** (см. `migrating-from-spring.md`).
- DDS: поддерживаются сжатые форматы; в `2026.09` добавлена поддержка DX10 DDS (BC4/BC5/BC7).
- S3O-текстура 1: RGB — цвет, A — маска teamcolor; текстура 2 — свечение (R), отражательность (G), 1-bit alpha (A). Это описано в комментарии `S3OTextureHandler.cpp`.
- 3DO использует атлас `unittextures/tatex/` (`PALETTE.PAL`, `teamtex.txt`); basecontent поставляет часть файлов.
- Изображения-иконки (`buildPic`): движок сначала пытается загрузить `buildPic` и затем fallback `unitpics/<unit>.{dds,png,pcx,bmp}` (`UnitDrawerData.cpp` L526–L536). Убедитесь, что файл лежит в `unitpics/` и имеет одно из расширений.

??? info "Источники и проверка достоверности (текстуры)"
    - `rts/Rendering/Textures/S3OTextureHandler.cpp` L27–L37, L78–L82; `3DOTextureHandler.cpp` L197–L212; `rts/Rendering/Units/UnitDrawerData.cpp` L526–L536; `doc/site/content/docs/guides/migrating-from-spring.md` (General); changelog `2026-09` (Efficient rendering). Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## Скрипты юнитов

- COB: `script = "unit.cob"` → `scripts/unit.cob` (по умолчанию `scripts/<unitName>.cob`). Загружается `CUnitScriptFactory`.
- Lua unit scripts (LUS): `script = "unit.lua"`; сам файл не загружается движком напрямую при создании юнита — его подхватывает `unit_script.lua`-гаджет (есть в basecontent `LuaGadgets/Gadgets/unit_script.lua`) или ваш LUS-фреймворк через `Spring.UnitScript.CreateScript`.
- Если `script` имеет не-`.cob` расширение и LUS-фреймворк не установлен, используется `NullUnitScript` (юнит без анимаций, но работоспособный). В шаблонах используется `script = "none.lua"` именно по этой причине.
- Не забывайте: `unit_script.lua` из basecontent лежит в `LuaGadgets/Gadgets/`, а ваш handler сканирует только `LuaRules/Gadgets/`. Чтобы подключить его, скопируйте/включите файл или подключите `LuaGadgets/gadgets.lua` (см. [lua-code-organization.md](lua-code-organization.md)).

??? info "Источники и проверка достоверности (скрипты юнитов)"
    - `rts/Sim/Units/UnitDef.cpp` L649–L650; `rts/Sim/Units/Scripts/UnitScriptFactory.cpp` L28–L48; `rts/Sim/Units/Scripts/LuaUnitScript.cpp` L1161–L1190; `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`. Статус: `VERIFIED_SOURCE`.

## Звуки

- `gamedata/sounds.lua` описывает `SoundItems` (имя, `file`, `gain`, `pitch`, `priority`, `maxdist`, `rolloff`, `in3d`, `looptime` и т. д.). Basecontent предоставляет пример/заглушку; игра может переопределить файл.
- Файлы звуков обычно лежат в `sounds/` и указываются как `sounds/<path>` в `file`/`soundStart`. `CommonDefHandler::LoadSoundFile` добавляет префикс `sounds/`, если имя не является путём, и расширение `.wav` при отсутствии расширения (см. L58–L80). Для ogg указывайте путь явно (например, `sounds/my.ogg`).
- Поддерживаемые кодеки: WAV и Ogg/Vorbis (зависит от сборки; при `NO_SOUND`/headless звук отсутствует).
- В шаблонах звуки не используются, чтобы не требовались бинарные wav/ogg; ссылки на `soundStart`/`soundHit` можно добавить позже.

??? info "Источники и проверка достоверности (звук)"
    - `cont/base/springcontent/gamedata/sounds.lua`; `rts/Sim/Misc/CommonDefHandler.cpp` L58–L80; `rts/System/Sound/OpenAL/VorbisShared.cpp`, `Sound.cpp`; `rts/System/Sound/CMakeLists.txt` L43–L50. Статус: `VERIFIED_SOURCE`.

## Шейдеры, UI и курсоры

- Шейдеры: `shaders/GLSL/*.glsl` и `shaders/ARB/*` (basecontent компилирует/упаковывает свои); игры могут переопределять/добавлять шейдеры через VFS. Учтите смену форматов между версиями (см. changelog `2025.06`, `2026.09`).
- Курсоры: `anims/` содержит PNG/BMP и `.txt`-описания кадров (basecontent `cursors.sdz`/`springcontent.sdz`).
- UI-графика: `bitmaps/`, `icons/`, `fonts/`, а также RML/RCSS-ресурсы для RmlUi (см. [../lua-api/index.md](../lua-api/index.md) и примеры).
- Не рассчитывайте на фиксированные размеры/форматы без проверки документации по рендерингу/текстурам; проверяйте `infolog.txt` на предупреждения загрузчика текстур.

??? info "Источники и проверка достоверности (шейдеры и UI)"
    - `cont/base/springcontent/CMakeLists.txt` L1–L13, L52–L101; `doc/site/content/docs/guides/rendering/making-shaders.md`; changelogs `2025-06` L6–L12, `2026-09` L10–L14. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

## Практические рекомендации по ассетам

1. **Держите исходники отдельно от архива** (Blender-файлы, `.psd`, скрипты генерации), в игру кладите только итоговые `.s3o/.gltf`, текстуры, buildpics.
2. **Генерируйте/проверяйте модели автоматически**, если они простые: пример `rts-starter/tools/generate_assets.py` создаёт S3O и TGA без бинарных зависимостей.
3. **Проверяйте пути и регистр** (см. [naming-rules.md](naming-rules.md)): `objectName` → `objects3d/...`, текстура → `unittextures/...`.
4. **Избегайте тяжёлых неиспользуемых ассетов**: VFS и сканер архива обрабатывают весь архив; большие `.sdz`/`.sd7` замедляют загрузку.
5. **Соблюдайте лицензии** на модели/текстуры/звуки; Recoil-движок под GPL, но сторонние ассеты могут иметь свои лицензии; фиксируйте авторство в README/`Docs/`.

??? info "Источники и проверка достоверности (рекомендации)"
    - `doc/site/content/docs/guides/tools.md`; `README.markdown` L59–L61; `examples/templates/rts-starter/README.md`. Статус: `DOCUMENTED` / `VERIFIED_SOURCE`.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `removed ... unitDef, missing model file` | В `objectname` указано имя, которого нет в `objects3d/`, или неверное расширение | Сверьте имя файла в `objects3d/` и поле `objectname`; используйте точный регистр |
| `Could not load model ...` / юнит без модели | Модель повреждена или формат не поддержан | Проверьте `infolog.txt`, формат (S3O/3DO/glTF/Assimp whitelist) и структуру файла |
| Текстура не найдена или неверные цвета | Текстура не лежит в `unittextures/`/не совпадает имя в модели; палитровый формат не принимается | Проверьте имя в S3O/3DO, путь в VFS, формат (TGA/PNG/DDS/BMP) и лог загрузки текстур |
| Buildpic не отображается | Нет файла в `unitpics/` с нужным именем/расширением или не задан `buildPic` | Добавьте `unitpics/<unitName>.png`/`.dds`/`.bmp`/`.pcx` или укажите `buildPic` |
| LUS-скрипт не выполняется | Нет подключённого `unit_script.lua`-фреймворка или неверное имя `script` | Проверьте `scripts/<name>.lua` и гаджет, подключающий `unit_script.lua`; см. [../animations/lua-unit-scripts.md](../animations/lua-unit-scripts.md) |
| Звук не играет | Файл не в `sounds/`, указан путь без расширения для OGG, звук выключен (`NO_SOUND`/headless) | Укажите полный путь `sounds/name.ogg`, проверьте формат и настройки звука; см. [../audio/index.md](../audio/index.md) |

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/Rendering/Models/IModelParser.cpp L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L44)
    - [`rts/Rendering/Textures/S3OTextureHandler.cpp L78`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L78)
    - [`rts/Rendering/Units/UnitDrawerData.cpp L526`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Units/UnitDrawerData.cpp#L526)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L114)
    - [`cont/base/springcontent/CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/CMakeLists.txt#L1)
    - [`rts/Sim/Units/UnitDef.cpp L650`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L650)
    - [`rts/Sim/Misc/CommonDefHandler.cpp L58`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CommonDefHandler.cpp#L58)
    - [`rts/lib/CMakeLists.txt L86`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/CMakeLists.txt#L86)
    - [`doc/site/content/changelogs/changelog-2026-09.markdown L103`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L103)
    - [`rts/Rendering/Models/s3o.h L8`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/s3o.h#L8)
    - [`rts/Rendering/Models/S3OParser.cpp L39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L39)
    - [`cont/base/springcontent/gamedata/unitdefs.lua L130`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua#L130)
    - [`doc/site/content/changelogs/changelog-2025-01-6.markdown L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L10)
    - [`rts/Rendering/Textures/3DOTextureHandler.cpp L197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/3DOTextureHandler.cpp#L197)
    - [`rts/Sim/Units/Scripts/UnitScriptFactory.cpp L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28)
    - [`rts/Sim/Units/Scripts/LuaUnitScript.cpp L1161`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1161)
    - [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua)
    - [`cont/base/springcontent/gamedata/sounds.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/sounds.lua)
    - [`rts/System/Sound/OpenAL/VorbisShared.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/VorbisShared.cpp)
    - [`rts/System/Sound/CMakeLists.txt L43`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/CMakeLists.txt#L43)
    - [`doc/site/content/changelogs/changelog-2025-06.markdown L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L6)
    - [`README.markdown L59`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L59)

## Связанные материалы

- [directory-layout.md](directory-layout.md) — раскладка каталогов игры.
- [packaging-and-distribution.md](packaging-and-distribution.md) — упаковка и распространение.
- [naming-rules.md](naming-rules.md) — имена файлов и ссылки из defs.
- [../models/index.md](../models/index.md) — модели и S3O.
- [../textures/index.md](../textures/index.md) — текстуры и изображения.
- [../introduction/capabilities-and-limitations.md](../introduction/capabilities-and-limitations.md) — ограничения движка.
