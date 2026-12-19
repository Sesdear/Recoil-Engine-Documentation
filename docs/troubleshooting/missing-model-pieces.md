# Отсутствуют части модели (pieces)

Симптомы: часть модели не анимируется/не появляется, в логе предупреждение о
ненайденном piece, скрипт ссылается на несуществующую часть. Страница
объясняет, как Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) связывает pieces модели со
скриптом и как найти расхождение. Факты подтверждены по pinned-исходникам
(`VERIFIED_SOURCE`); реальные модели в этом окружении не проверялись
(`PARTIAL`).

## Как движок связывает pieces со скриптом

- При загрузке COB-скрипта `CCobInstance` сопоставляет имена pieces из
  скрипта (`cobFile->pieceNames`, уже в нижнем регистре) с pieces модели:
  сначала точное сравнение `name`, затем сравнение нижнего регистра. Если
  piece не найден — в массив `pieces` кладётся `nullptr` и пишется warning:

  `[CCobInstance::Init] could not find piece named "<piece>" (referenced by COB script "<script>" used by unit "<unit>")`

- В Lua unit scripts (LUS) поиск piece идёт через `CUnitScript::SafeGetPiece`
  / `UnitScriptTable`; при неверном имени/номере piece операции с ним не
  выполняются или завершаются ошибкой Lua.
- Для glTF/GLB парсер создаёт дополнительные пустые root/sub-root pieces для
  иерархии; Assimp может переопределять иерархию по Lua-метафайлу (`Found
  metadata for piece`, `invalid pieces hierarchy`, см. `AssParser.cpp`).
  Неверная иерархия или переименование при экспорте — частая причина.

## Диагностика

1. Включите секции:

   ```ini
   LogSections = Model:20,Piece:20,VFS:30
   LogFlushLevel = 40
   ```

2. В `infolog.txt` найдите `could not find piece named` — там указаны имя
   piece, имя скрипта и unitDef.
3. Сравните имена pieces в модели (в редакторе/экспортере) с именами в
   скрипте:
   - S3O: имена pieces — строки по смещению `Piece.name`;
   - 3DO: имена объектов;
   - glTF/GLB: имена узлов/мешей (плюс пустые root/sub-root);
   - Assimp: имена узлов/мешей или переопределения из метафайла.
4. Проверьте, что модель — та, которую вы редактируете (кэш моделей по имени
   без расширения: `GetCachedModel` ищет также по имени без расширения, поэтому
   файлы `foo.s3o` и `foo.gltf` могут конфликтовать).
5. Убедитесь, что piece не является «пустым» после `Trianglize` S3O (неверные
   индексы → пустая геометрия, но piece существует).

## Решения (по ситуации)

- Переименуйте pieces в модели под имена, ожидаемые скриптом (или наоборот,
  обновите скрипт/def `script`), сохранив иерархию родитель-потомок.
- Для glTF/GLB/Assimp проверьте/исправьте метафайл `*.lua` и иерархию; см.
  [../models/model-pieces.md](../models/model-pieces.md),
  [../file-formats/models.md](../file-formats/models.md).
- Проверьте, что `unitDef` указывает на правильную модель (`model`/`objectname`)
  и скрипт (`script`).
- Для LUS убедитесь, что piece существует до вызова `Move/Turn/Spin` (можно
  логировать `Spring.UnitScript.GetPiecePosDir`/проверять nil).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| `could not find piece named "..."` | Имя piece в скрипте не совпадает с именем в модели (регистр/переименование) | Сверьте имена; для COB совпадение без учёта регистра, но проверьте точные имена |
| Анимация «работает», но часть модели не видна | `SetPieceVisibility`/`Hide` в скрипте скрывает piece, либо piece пуст после `Trianglize` | Проверьте видимость в скрипте и геометрию piece |
| В редакторе модель верная, в игре старая/другая | Кэш моделей по имени без расширения (`foo.s3o` vs `foo.gltf`) | Оставьте одно имя/формат или переименуйте модель |
| LUS падает на piece | Piece не найден/неверный индекс | Проверьте `SafeGetPiece`/имя piece до `Move/Turn/Spin`, логируйте nil |
| У glTF/GLB лишние/пустые pieces или неверная иерархия | Парсер создаёт root/sub-root, метафайл переопределяет иерархию | Проверьте метафайл `*.lua` и иерархию узлов |
| Предупреждение о piece есть, но игра работает | Отсутствие piece не всегда фатально | Исправьте имена для корректной анимации; см. [../models/model-pieces.md](../models/model-pieces.md) |

??? note "Внутреннее устройство движка (C++)"
    - Сопоставление имён COB:
      [`CobInstance.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L145-L195).
    - LUS piece-таблица:
      `rts/Sim/Units/Scripts/LuaUnitScript.cpp`, `UnitScript.cpp`.
    - Иерархия glTF/Assimp:
      [`GLTFParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L480-L520),
      `AssParser.cpp`.
    - Кэш моделей по имени без расширения:
      [`IModelParser.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L300-L360).

## Ограничения

- Предупреждение о piece не всегда фатально: unit продолжит работать без
  анимации этой части; визуально «отсутствие» может быть также вызвано
  `SetPieceVisibility` или `Hide` в скрипте (`VERIFIED_SOURCE`: скрипты
  управляют видимостью).
- Реальные модели в этом окружении не проверялись (`PARTIAL`).

## Связанные разделы

- [animations-not-working.md](animations-not-working.md),
  [wrong-pivots.md](wrong-pivots.md)
- [../models/model-pieces.md](../models/model-pieces.md),
  [../file-formats/models.md](../file-formats/models.md)
- [../debugging/logging.md](../debugging/logging.md)

??? info "Источники и проверка достоверности"
    - `rts/Sim/Units/Scripts/CobInstance.cpp`, `LuaUnitScript.cpp`,
      `UnitScript.cpp`, `rts/Rendering/Models/IModelParser.cpp`,
      `GLTFParser.cpp`, `AssParser.cpp`, `3DOParser.cpp`, `S3OParser.cpp`.
    - Сопоставление имён и сообщения подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); запуски не выполнялись (`PARTIAL`).

## Следующий шаг

Если piece на месте, но модель смещена или вращается вокруг неверной точки,
смотрите [wrong-pivots.md](wrong-pivots.md).
