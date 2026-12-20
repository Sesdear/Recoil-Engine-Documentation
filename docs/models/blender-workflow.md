# Blender → Recoil: рабочий процесс

??? info "Источники и проверка достоверности"

    **Статус:** `DOCUMENTED` на основе `VERIFIED_SOURCE` парсеров glTF/Assimp и официального guide движка; сам экспорт из Blender в этом окружении не выполнялся (`PARTIAL`).

Страница описывает практический маршрут создания моделей в Blender для Recoil: какой формат выбрать, как подготовить сцену, как экспортировать glTF/GLB и как перенести старую S3O-модель. Начните с выбора формата и раздела «Экспорт glTF из Blender», а детали парсеров смотрите в [gltf.md](gltf.md) и [supported-formats.md](supported-formats.md).

## Выбор формата

| Задача | Рекомендуемый путь | Ограничения |
| --- | --- | --- |
| Новая модель, нужны TRS-иерархия, skinning, vertex color, современный экспорт | **glTF 2.0 binary (`.glb`)** | Анимации не проигрываются; материалы/PBR игнорируются; текстуры только через `tex1/tex2` в `unittextures/` (scene extras или `.lua`); только TRIANGLES |
| Импорт существующей S3O-модели в Blender и обратно | Внешний **S3O Kit** (не входит в движок, ссылка в официальном guide) + glTF-экспорт с `s3ocompat = true` (или собственный экспорт в S3O) | После S3O Kit удалите служебные пустые/атрибутные ноды; S3O не хранит повороты/масштабы/анимации/skinning/материалы |
| Старые ассеты Collada/OBJ/3DS/LWO/Blend | Assimp whitelist (`dae`, `obj`, `3ds`, `lwo`, `blend`) | Только эти расширения включены; текстуры ищутся эвристиками; материалы игнорируются; предпочтительнее glTF для новых моделей |
| «Экспорт S3O из Blender» | Встроенного экспортёра S3O в движке/репозитории **нет** | Используйте внешний S3O Kit (статус `UNVERIFIED` в этом окружении), собственный скрипт/конвертер (`examples/s3o/convert_example.py` — только простые OBJ/JSON) или glTF |

Официальный guide движка: [blender-gltf-import](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/blender-gltf-import/_index.md).

## Подготовка сцены в Blender

1. **Модель в Z-up.** Guide требует располагать модель Z-up в Blender; парсер сам конвертирует Z-up в Y-up движка.
2. **Единицы и масштаб.** 1 единица Blender обычно трактуется как 1 elmo; проверьте размеры (`radius`, `height`, `midpos` и `model`-прокси) через `UnitDefs[Spring.GetUnitDefID(unitID)]` (в LuaUI/гаджетах) или `python3 tools/s3o/s3o_tool.py info` (для S3O).
3. **Origin/оси.** Origin юнита — на земле (Y=0 в движке); центральная точка/`midpos` задаётся метаданными (в координатах движка!). Вращения/смещения частей делайте через иерархию объектов/empties.
4. **Иерархия pieces.** Каждый объект/empty с именем становится piece:
   - имя ноды — имя piece (используйте понятные уникальные имена, например `base`, `turret`, `barrel`);
   - пустые (Empty) узлы допустимы как pivot/attachment pieces;
   - уберите лишние служебные узлы, созданные S3O Kit (атрибуты S3O импортируются как отдельные ноды и превратятся в лишние pieces);
   - импортер glTF создаёт синтетический пустой корневой piece сцены с identity-трансформом; экспортированные пустые ноды остаются обычными pieces ([gltf.md](gltf.md)).
5. **Геометрия.**
   - Только треугольники (экспортёр может триангулировать; в движке `PrimitiveType::Triangles` обязателен, иначе fatal error).
   - Уберите неиспользуемые/скрытые объекты, если не хотите лишние pieces.
   - Нормали: включите экспорт Normals; при отсутствии движок посчитает сглаженные нормали.
   - UV: нужен `TEXCOORD_0`; `TEXCOORD_1` опционален (если нет — оба канала UV будут равны `TEXCOORD_0`).
   - Тангенсы: желательно экспортировать Tangents; иначе движок сгенерирует их из UV и напишет предупреждение (нормал-маппинг может отличаться от запечённого).
   - Вершинные цвета: `COLOR_0` экспортируется и загружается; проверяйте `model.vertexColor`.
   - Обратите внимание: V-координата glTF инвертируется парсером (`1 - v`); текстуры должны соответствовать ожиданиям шейдера/экспортёра.
6. **Материалы.** Не тратьте время на PBR-настройки: движок их игнорирует. Текстуры подключаются через `tex1`/`tex2` (см. ниже).
7. **Skinning/арматура.** Поддерживается экспериментально: ноды с skin обрабатываются отдельно, кости → pieces; если мешей ≥ костей, меши распределяются целиком, иначе по треугольникам. В официальном guide указано, что skinning «supposed to be supported, but was never tested after initial implementation» — проверяйте.
8. **Анимации.** Встроенные glTF-анимации не применяются; не рассчитывайте на них. Анимации частей — BOS/LUS и Lua ObjectScript.

## Экспорт glTF из Blender

По официальному guide (кратко, с проверкой по коду):

1. `File → Export → glTF 2.0`.
2. Формат: **glTF Binary (`.glb`)**. `.gltf` (текст) движок тоже пытается читать, но внешние `.bin`/изображения не гарантируются (см. [gltf.md](gltf.md)); `.glb` надёжнее.
3. **Снимите галочку `+Y Up`** (модель должна остаться Z-up, как в источнике).
4. Включите `UVs`, `Normals`, `Tangents`; при необходимости `Vertex Colors`/`COLOR_0`.
5. Включите `Custom Properties` (если задаёте метаданные в Scene) — экспортируются в scene extras.
6. Уберите камеры/света/лишние пустые объекты, если не хотите мусорных pieces.
7. Экспортируйте `.glb` в `objects3d/` вашей игры/мода.

### Метаданные модели

Можно задать двумя способами:

- **Custom Properties сцены** в Blender (Scene → Custom Properties), экспортируемые в extras сцены glTF;
- **Lua-файл** рядом с моделью: `objects3d/<name>.glb.lua` или `objects3d/<name>.lua`, возвращающий таблицу.

Lua-файл имеет приоритет над scene extras (значения из Lua перезаписывают соответствующие ключи). Поддерживаемые ключи:

| Ключ | Тип | Описание |
| --- | --- | --- |
| `tex1` | string | имя файла в `unittextures/` (диффуз + team-color маска в alpha) |
| `tex2` | string | имя файла в `unittextures/` (R glow, G reflectivity, A opacity) |
| `midpos` | float[3] | середина модели в координатах движка; по умолчанию `(mins+maxs)/2` |
| `mins`, `maxs` | float[3] | bounds в model space (координаты движка) |
| `radius`, `height` | float | размеры; по умолчанию вычисляются из bounds |
| `fliptextures` | bool | перевернуть текстуру по Y при загрузке (default false для glTF) |
| `invertteamcolor` | bool | инвертировать alpha-маску team color в `tex1` (default false для glTF) |
| `s3ocompat` | bool | выбор конвенции осей: `false` → `(x,z,-y)`, `true` → `(-x,z,y)` (см. ниже) |

> Важно: `tex1`/`tex2` для glTF ищутся только как `unittextures/<имя>`. Имена `midpos/mins/maxs/radius/height` задаются уже в координатах движка и не конвертируются парсером.

Пример метафайла `objects3d/myunit.lua`:

```lua
return {
    tex1 = "myunit_1.dds",
    tex2 = "myunit_2.dds",
    s3ocompat = false,
    invertteamcolor = false,
    fliptextures = false,
    -- необязательные переопределения в координатах движка:
    -- midpos = {0, 10, 0},
    -- radius = 12,
    -- height = 20,
}
```

### `s3ocompat` при переносе S3O → Blender → glTF

Если вы импортировали существующий S3O в Blender (например, через S3O Kit) и экспортируете как glTF, установите **`s3ocompat = true`**:

- Blender `(x, y, z)` → engine `(-x, z, y)` — та же facing-конвенция, что у S3O-инструментов;
- конверсия запекается в вершины, нормали, тангенты, смещения/rest-повороты узлов;
- получившаяся иерархия — в координатах движка; оси анимаций BOS/LUS такие же, как для S3O — не переопределяйте оси в скриптах;
- default (`false`) сохраняет историческую glTF-конвенцию `(x, z, -y)`;
- в changelog 2026-09 предупреждение: у существующих скриптов/моделей с `s3ocompat=true` поменялись оси Y/Z анимаций.

## Работа с существующим S3O через Blender

В движке нет Blender-экспортёра/импортёра S3O. Внешний инструмент **S3O Kit** (`https://github.com/ChrisFloofyKitsune/s3o-blender-tools`) упомянут в официальном guide; его поведение и актуальность в этом окружении не проверялись (`UNVERIFIED`). Типичный цикл:

```mermaid
flowchart LR
    A["model.s3o"] -->|S3O Kit / импорт| B["Blender (Z-up)"]
    B --> C["Правка геометрии/иерархии"]
    C --> D["Очистка служебных нод S3O"]
    D --> E["Экспорт GLB (без +Y Up, Normals/UV/Tangents)"]
    E --> F["objects3d/model.glb + model.lua (s3ocompat=true, tex1/tex2)"]
    F --> G["Recoil: CGLTFParser (проверка pieces/осей)"]
```

Если нужен обратно именно `.s3o`:

- Можно экспортировать из Blender в OBJ (только геометрия/UV/нормали, без иерархии pieces/метаданных) и использовать `examples/s3o/convert_example.py` — он создаёт один/несколько pieces по группам, но **не переносит** повороты/масштабы/skinning/материалы.
- Либо написать собственный экспортёр S3O по [s3o-spec.md](s3o-spec.md) / использовать `tools/s3o/s3o.py` (bake всех трансформов, дерево pieces из иерархии объектов, triangles, два имени текстур). Готового такого экспортёра в репозитории нет.

## Проверка результата

1. Проверьте `.glb`/`.s3o` структурно: для S3O — `python3 tools/s3o/s3o_tool.py validate file.s3o --strict`; для glTF — обычный валидатор glTF/просмотр в Blender + запуск игры.
2. В игре проверьте:
   - модель загрузилась без `[FATAL ERROR]: could not load model ...` в логе;
   - ориентация (facing) и масштаб совпадают с ожидаемыми;
   - имена pieces соответствуют скриптам BOS/LUS (`Spring.GetUnitPieceList(unitID)` / `unitDef`);
   - `tex1`/`tex2` найдены (нет предупреждений `could not load primary texture`), team color и glow/reflectivity выглядят правильно;
   - `COLOR_0` при необходимости (`def.model.vertexColor` = `all`/`partial`).
3. Типичные ошибки:
   - забыт `+Y Up` при экспорте → модель повёрнута/не совпадают оси анимаций;
   - лишние ноды/empties → лишние pieces и смещённые скриптовые оси;
   - текстура указана путём, а не именем в `unittextures/` → пустая текстура/dummy;
   - `s3ocompat` не выставлен для конвертированной S3O → зеркальный facing;
   - модель не триангулирована или содержит points/lines → fatal error парсера glTF.

## Типичные ошибки

| Симптом | Причина | Как исправить |
| --- | --- | --- |
| `A GLTF model has invalid primitive type` | В файле есть points/lines/strips/fans | Переэкспортировать только треугольники |
| Модель повёрнута/оси анимации не совпадают | Оставлена галочка `+Y Up` или неверный `s3ocompat` | Экспортировать Z-up без `+Y Up`; для конвертированной S3O — `s3ocompat = true` |
| Текстура не найдена (dummy) | Указан путь/имя не из `unittextures/` | Положить текстуру в `unittextures/` и указать только имя |
| Модель «зеркальная» | Неверный `s3ocompat` | См. таблицу осей в [gltf.md](gltf.md) |
| Лишние pieces | Служебные ноды S3O Kit, камеры, свет | Удалить лишние объекты перед экспортом |
| Предупреждение о генерации тангентов | Не экспортированы Tangents | Включить экспорт Tangents |
| Анимации не работают | glTF-анимации не проигрываются движком | Использовать BOS/LUS ([animations/index.md](../animations/index.md)) |

## Связанные разделы

- [glTF/GLB](gltf.md)
- [Форматы моделей](supported-formats.md)
- [Pieces](model-pieces.md)
- [S3O-инструменты](s3o-tools.md)
- [Team color](../textures/team-color.md)

## Следующий шаг

Изучите, как части модели индексируются и анимируются: [Pieces и иерархия](model-pieces.md).

??? info "Источники и проверка достоверности"
    - [ModelUtils.cpp:301-326](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp#L301-L326), [GLTFParser.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp), [GLTFModelAxisConversion.hpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFModelAxisConversion.hpp) — метаданные и оси.
    - Официальный guide: [blender-gltf-import](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/blender-gltf-import/_index.md).
    - Статус `DOCUMENTED`/`PARTIAL`: экспорт из Blender в этом окружении не выполнялся; S3O Kit — `UNVERIFIED`.
