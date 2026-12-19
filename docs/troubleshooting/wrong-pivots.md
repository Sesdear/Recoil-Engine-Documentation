# Неправильные pivots, центры и ориентация

Симптомы: модель смещена/парит/утоплена в земле, вращается вокруг неверной
точки, туррели/стволы смотрят не туда, не совпадает collision volume или
выделение.

## Где задаются геометрия и pivots

- **S3O** (`s3o.h`):
  - `Piece.xoffset/yoffset/zoffset` — смещение piece относительно **родителя**
    (в эльмах); при загрузке вычисляется `goffset = offset + parent->goffset`;
  - `S3OHeader.midx/midy/midz` — смещение центра модели (`relMidPos`);
  - `radius`/`height` — габариты (если `<= 0.01`, вычисляются по вершинам);
  - collision volume piece строится по `mins/maxs` piece.
  ([`S3OParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L125-L165)).
- **Assimp/glTF**:
  - трансформы узлов из файла; glTF/Assimp поддерживают Lua-метафайл с
    `midpos`, `mins`, `maxs`, `radius`, `height` (переопределяют вычисленные
    значения) — [`ModelUtils.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp#L300-L355);
  - `s3ocompat` включает смену осей S3O (right-handed ↔ left-handed); для
    GLTF/GLB с `s3ocompat = true` в 2026.09 изменена ориентация анимаций
    (Y/Z swapped) — см. changelog.
  - Assimp/GLTF могут «запекать» трансформы (LocalModel, `bposeTransform`).
- **LUS/COB координаты:**
  - `COBSCALE` — масштаб углов/координат COB (65536 единиц на полный оборот
    и т.п.);
  - в LuaUnitScript комментарий: `Move` в LUS использует мировые координаты,
    а не COB-координаты, поэтому X-ось зеркалируется по сравнению с COB
    ([`LuaUnitScript.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L105-L120)).
- **Collision/selection volume:** задаются в UnitDef (`collisionVolume*`,
  `selectionVolume*`, `useFootPrintCollisionVolume`); с 2025.01 юниты с
  `useFootPrintCollisionVolume` без `collisionVolumeScales` используют
  footprint volume (ранее — сферу модели) — см.
  [../migration/from-spring.md](../migration/from-spring.md).

## Типичные причины

1. **Неверное смещение piece относительно родителя** (забыт offset,
   двойное применение смещения, переименование/перепаковка иерархии).
2. **Экспорт из Blender/3D-редактора без учёта осей/масштаба:** ось Y-up
   против Z-up, масштаб единиц, поворот модели; проверьте `s3ocompat`
   (для glTF/Assimp) и ориентацию в редакторе.
3. **Неверный `midpos`/`mins`/`maxs` в метафайле** — модель смещена
   относительно ожидаемого центра; метаданные переопределяют вычисленные
   значения.
4. **Collision volume не соответствует визуальной модели:** проверяйте
   `collisionVolumeScales/Offsets` и footprint; используйте `/debugcolvol`
   (см. [../configuration/commands-unsynced.md](../configuration/commands-unsynced.md)).
5. **Скрипт двигает piece в неверных координатах/осях** (COB vs LUS):
   проверьте знаки осей, `COBSCALE`, `Move`/`Turn` в LUS и COB.

## Диагностика

- Сравните `S3OHeader.midx/midy/midz`, `radius`, `height`, `Piece` offsets с
  ожидаемыми в редакторе; для glTF/Assimp проверьте метафайл `*.lua`.
- В Lua Unit Script можно временно вывести позицию/ориентацию piece через
  `Spring.UnitScript.GetPiecePosDir`/`GetPieceTranslation`/`GetPieceRotation`
  (см. `LuaUnitScript.cpp` и [../lua-api/index.md](../lua-api/index.md)).
- Включите `/debugcolvol` для проверки collision volume; в редакторе
  проверьте, что origin модели и parent-иерархия соответствуют ожиданиям.
- Для рендера: убедитесь, что кастомный шейдер учитывает TRS-трансформы
  (2025.06) и актуальный формат uniform/VBO (2026.09 `ModelsVBO` 80 байт).

## Ограничения

- Визуальная проверка в игре в этом окружении не выполнялась (`PARTIAL`);
  точная причина зависит от конкретной модели/скрипта.
- Некоторые особенности форматов (запекание трансформов, оси glTF/Assimp)
  описаны в [../models/gltf.md](../models/gltf.md) и
  [../models/blender-workflow.md](../models/blender-workflow.md).

## Связанные разделы

- [missing-model-pieces.md](missing-model-pieces.md),
  [animations-not-working.md](animations-not-working.md)
- [../models/s3o-spec.md](../models/s3o-spec.md),
  [../models/gltf.md](../models/gltf.md)
- [../file-formats/models.md](../file-formats/models.md)
- [../migration/from-spring.md](../migration/from-spring.md)

## Источники

`rts/Rendering/Models/s3o.h`, `S3OParser.cpp`, `ModelUtils.cpp`,
`rts/Sim/Units/Scripts/LuaUnitScript.cpp`, `CobInstance.cpp`,
`rts/Sim/Misc/ModInfo.cpp`, `doc/site/content/changelogs/changelog-2025-06.markdown`,
`doc/site/content/docs/guides/migrating-from-spring.md`.
