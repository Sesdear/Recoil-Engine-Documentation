# Неправильные pivots, центры и ориентация

Симптомы: модель смещена/парит/утоплена в земле, вращается вокруг неверной
точки, туррели/стволы смотрят не туда, не совпадает collision volume или
выделение. Страница объясняет, откуда берутся offsets и центры в Recoil Engine
**2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) и как
найти расхождение. Факты подтверждены по pinned-исходникам
(`VERIFIED_SOURCE`); визуальная проверка в этом окружении не выполнялась
(`PARTIAL`).

## Где задаются геометрия и pivots

- **S3O** (`s3o.h`):
  - `Piece.xoffset/yoffset/zoffset` — смещение piece относительно **родителя**
    (в эльмах); при загрузке вычисляется `goffset = offset + parent->goffset`;
  - `S3OHeader.midx/midy/midz` — смещение центра модели (`relMidPos`);
  - `radius`/`height` — габариты (если `<= 0.01`, вычисляются по вершинам);
  - collision volume piece строится по `mins/maxs` piece.
- **Assimp/glTF:**
  - трансформы узлов из файла; glTF/Assimp поддерживают Lua-метафайл с
    `midpos`, `mins`, `maxs`, `radius`, `height` (переопределяют вычисленные
    значения);
  - `s3ocompat` включает смену осей S3O (right-handed ↔ left-handed); для
    GLTF/GLB с `s3ocompat = true` в 2026.09 изменена ориентация анимаций
    (Y/Z swapped) — см. changelog.
  - Assimp/GLTF могут «запекать» трансформы (`LocalModel`,
    `bposeTransform`).
- **LUS/COB координаты:**
  - `COBSCALE` — масштаб углов/координат COB (65536 единиц на полный оборот
    и т.п.);
  - в LuaUnitScript комментарий: `Move` в LUS использует мировые координаты,
    а не COB-координаты, поэтому X-ось зеркалируется по сравнению с COB.
- **Collision/selection volume:** задаются в UnitDef (`collisionVolume*`,
  `selectionVolume*`, `useFootPrintCollisionVolume`); с 2025.01 юниты с
  `useFootPrintCollisionVolume` без `collisionVolumeScales` используют
  footprint volume (ранее — сферу модели) — см.
  [../migration/from-spring.md](../migration/from-spring.md).

## Типичные ошибки

| Симптом | Причина | Что проверить / решение |
|---|---|---|
| Модель смещена относительно выделения/земли | Неверный `midpos`/`mins`/`maxs` в метафайле glTF/Assimp или `midx/midy/midz` в S3O | Сверьте метафайл `*.lua` и `S3OHeader`; метаданные переопределяют вычисленные значения |
| Piece вращается не вокруг нужной точки | Неверное смещение piece относительно родителя (забыт offset, двойное применение, перепакованная иерархия) | Проверьте `xoffset/yoffset/zoffset`/иерархию; `goffset` суммирует смещения родителей |
| Модель/туррель смотрит не туда после экспорта из Blender | Оси Y-up/Z-up, масштаб единиц или поворот при экспорте | Проверьте оси/масштаб; для glTF/Assimp — `s3ocompat` |
| Collision volume не совпадает с видимой моделью | Неверные `collisionVolumeScales/Offsets` или footprint | Проверьте UnitDef и `/debugcolvol`; при `useFootPrintCollisionVolume` без scales используется footprint volume |
| Модель «зеркальна» в LUS по сравнению с COB | `Move` в LUS в мировых координатах, X-ось зеркалируется относительно COB | Учитывайте разные системы координат; проверяйте `COBSCALE` и знаки осей |
| glTF/GLB анимация ориентирована неверно (2026.09) | `s3ocompat = true` меняет оси анимаций (Y/Z swapped) | Проверьте `s3ocompat = false` или адаптируйте анимацию/экспорт |
| Смещение появляется только с кастомным шейдером | Шейдер не учитывает TRS-трансформы/актуальный layout | Обновите шейдер под 2025.06+ (TRS) и 2026.09 (`ModelsVBO` 80 байт) |
| Модель «плывёт» при масштабировании/анимации | Запечённые трансформы Assimp/glTF (`LocalModel`) | Проверьте иерархию узлов и метафайл; пересоберите модель |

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

??? note "Внутреннее устройство движка (C++)"
    - S3O offsets/pivots:
      [`S3OParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L125-L165).
    - Метаданные glTF/Assimp:
      [`ModelUtils.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/ModelUtils.cpp#L300-L355).
    - Координаты LUS:
      [`LuaUnitScript.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L105-L120).
    - `CobInstance.cpp`, `rts/Sim/Misc/ModInfo.cpp`.

## Связанные разделы

- [missing-model-pieces.md](missing-model-pieces.md),
  [animations-not-working.md](animations-not-working.md)
- [../models/s3o-spec.md](../models/s3o-spec.md),
  [../models/gltf.md](../models/gltf.md)
- [../file-formats/models.md](../file-formats/models.md)
- [../migration/from-spring.md](../migration/from-spring.md)

??? info "Источники и проверка достоверности"
    - `rts/Rendering/Models/s3o.h`, `S3OParser.cpp`, `ModelUtils.cpp`,
      `rts/Sim/Units/Scripts/LuaUnitScript.cpp`, `CobInstance.cpp`,
      `rts/Sim/Misc/ModInfo.cpp`,
      `doc/site/content/changelogs/changelog-2025-06.markdown`,
      `doc/site/content/docs/guides/migrating-from-spring.md`.
    - Технические детали подтверждены по pinned-исходникам (`VERIFIED_SOURCE`);
      визуальные проверки не выполнялись (`PARTIAL`).

## Следующий шаг

Если проблема не в модели, а в Lua-скриптах, переходите к
[lua-script-errors.md](lua-script-errors.md).
