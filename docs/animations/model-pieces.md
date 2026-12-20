# Части модели (`piece`) и трансформации

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` (`rts/Rendering/Models/LocalModel.hpp/.cpp`, `LocalModelPiece.hpp/.cpp`, `3DModelPiece.*`, `rts/Sim/Units/Scripts/UnitScript.h/.cpp`, `LuaUnitScript.cpp`, `LuaSyncedRead.cpp`).

Страница объясняет, как устроены части модели во время игры (runtime), какие трансформации им задаёт скрипт, как читать/менять части из Lua и как избежать путаницы с индексацией. Для формата файлов и collision volumes см. [models/model-pieces.md](../models/model-pieces.md).

## Как это работает

В Recoil Engine модель юнита (S3D/3DO/Assimp) состоит из иерархии **частей** (`pieces`). Скрипт юнита (COB или Lua) не деформирует вершины напрямую, а задаёт локальные трансформации частей: смещение, поворот и равномерный масштаб. Из этих трансформаций движок строит матрицы для рендера и расчёта emit-точек (`EmitSfx`, позиция дула, флаги дыма).

## Структура данных

| Сущность | Файл | Содержимое |
| --- | --- | --- |
| `S3DModelPiece` (`original`) | `rts/Rendering/Models/3DModelPiece.hpp` | Исходная геометрия/иерархия из файла модели: `name`, `parent`, `children`, `offset`, `mins`/`maxs`, `GetEmitPos()/GetEmitDir()`, `HasGeometryData()` |
| `LocalModel` | `rts/Rendering/Models/LocalModel.hpp/.cpp` | Контейнер экземпляра модели: `std::vector<LocalModelPiece> pieces`, `GetRoot()`, `UpdateBoundingVolume()` |
| `LocalModelPiece` | `rts/Rendering/Models/LocalModelPiece.hpp` | Изменяемое состояние части: `original`, `parent`, `children`, `pos`, `rot`, `scale`, `collisionVolume`, `lodDispLists`, `scriptSetVisible`, `dirty`, индексы `lModelPieceIndex`/`scriptPieceIndex` |
| `CUnitScript` | `rts/Sim/Units/Scripts/UnitScript.h` | `rootPiece`, `std::vector<LocalModelPiece*> pieces`, `SafeGetPiece(scriptIndex)`, анимации `anims` |

`LocalModel::CreateLocalModelPieces` обходит дерево `S3DModelPiece` рекурсивно, создавая `LocalModelPiece` в том порядке, в котором их возвращает обход дерева (корень первым), и выставляет `lModelPieceIndex = scriptPieceIndex = pieces.size() - 1`.

Для Lua-скриптов соответствие 1:1; COB-скрипт может переназначить индексы по именам (см. [cob-bos.md](cob-bos.md)).

### Что хранит `LocalModelPiece`

- `pos` — смещение относительно родителя; **изначально равно `original->offset`**. Значения `Move` в скрипте отсчитываются от rest-позиции: движок хранит `pos[axis] = original->offset[axis] + destination`.
- `rot` — локальный поворот в радианах (не COB-единицах). В `CUnitScript` углы нормализуются `ClampRad` в диапазон вокруг нуля (`-π..π`).
- `scale` — равномерный масштаб (`1.0` — исходный). `ScaleNow`/`Scale` меняют его; `blockScriptAnims == true` отключает применение скриптовых трансформаций к части.
- `dirty` — флаг изменения; `UpdatePieceSpaceTransform()` пересчитывает `pieceSpaceTra` из `pos/rot/scale`, `UpdateModelSpaceTransform(parentTra)` — мировую (model-space) матрицу с учётом родителя. В конце каждого тика `CUnitScript::TickAllAnims` делает BFS-проход от `rootPiece` и обновляет только «грязные» части и их потомков.

## Индексация (важно не путать)

| Контекст | База | Примечание |
| --- | --- | --- |
| C++ `CUnitScript::pieces` / `SafeGetPiece` | 0 | Внутренний индекс скрипта; у COB может быть `nullptr` для отсутствующих в модели частей |
| Lua Unit Script (`piece()`, `Spring.UnitScript.*`, `Move/Turn/Spin/Scale`, `Hide/Show`, `EmitSfx`, `Explode`, `AttachUnit`, `Query*` call-in'ы) | **1** | `piece("turret")` возвращает 1-based номер из `Spring.GetUnitPieceMap` |
| `Spring.GetUnitPieceMap(unitID)` | значение — 1-based | `{ ["turret"] = 1, ["barrel"] = 2, ... }` |
| `Spring.GetUnitPieceList(unitID)` | массив `[1]..[N]` | Имена частей в порядке `LocalModel::pieces` |
| COB-скрипт | 0 | Номера частей — индексы в таблице `pieceNames` COB-файла |
| `Spring.GetUnitScriptNames(unitID)` | ключи — имена, значения — **0-based** индекс скрипта | Код `lua_pushnumber(L, sp)` без `+1` |
| `Spring.GetUnitScriptPiece(unitID)` | без аргумента: ключи `[0..]` → model piece index+1; с 2-м аргументом — script index (0-based) → model index (1-based) | |

Для Lua-скрипта индексация `GetUnitPieceMap` (1-based) совпадает с `Spring.UnitScript` и `piece()`. Для COB используется 0-based COB-индекс, который `MapScriptToModelPieces` переводит в `LocalModelPiece`.

## Точка испускания (`EmitPos`/`EmitDir`)

`LocalModelPiece::GetEmitDirPos(pos, dir)` вычисляет позицию/направление из `modelSpaceTra` и параметров `original->GetEmitPos()/GetEmitDir()`, с учётом `WORLD_TO_OBJECT_SPACE = {-1, 1, 1}`. Это **пространство модели (относительно корня/юнита)**, а не мировые координаты.

- `Spring.UnitScript.GetPiecePosDir(piece)` (доступно только внутри активного Lua-скрипта) возвращает результат `GetEmitDirPos` **в пространстве модели** (6 чисел: `posX,posY,posZ,dirX,dirY,dirZ`), несмотря на комментарий «world-space» в `LuaUnitScript.cpp`; преобразование в мир делает `CUnitScript::EmitSfx` через `unit->GetObjectSpacePos/Vec`.
- `Spring.GetUnitPiecePosDir(unitID, piece)` возвращает уже **мировые** позицию и направление: `GetSolidObjectPiecePosDir` вызывает `o->GetObjectSpacePos(pos)` и `o->GetObjectSpaceVec(dir)`.
- `Spring.GetUnitPiecePosition` возвращает `LocalModelPiece::GetAbsolutePos()` — позицию в пространстве модели (относительно юнита), не мировую.
- `Spring.GetUnitPieceDirection` возвращает локальное направление `dir` части (кэш `original->GetEmitDir()`), не мировое.
- `Spring.GetUnitPieceMatrix` возвращает 16 элементов `CMatrix44f` (model-space матрица части, column-major порядок элементов `mat.m`).

## Lua-справочник по частям

- `Spring.GetUnitPieceMap(unitID)` — таблица `имя → 1-based индекс`.
- `Spring.GetUnitPieceList(unitID)` — массив имён.
- `Spring.GetUnitPieceInfo(unitID, pieceIndex)` — таблица:
  - `name` (string), `parent` (string, для корня `"[null]"`), `children` (массив имён);
  - `isEmpty` (boolean) — `true`, если у `S3DModelPiece` нет геометрии;
  - `min` / `max` — `{x,y,z}` габаритов исходной части;
  - `offset` — `{x,y,z}` rest-смещения относительно родителя.
  > В doc-комментарии `LuaSyncedRead.cpp` поле названо `empty`, но фактически в таблицу кладётся ключ `isEmpty`.
- `Spring.GetUnitPiecePosDir(unitID, pieceIndex)` → 6 чисел (мировая позиция и направление).
- `Spring.GetUnitPiecePosition`, `GetUnitPieceDirection`, `GetUnitPieceMatrix`.
- `Spring.UnitScript.GetPieceTranslation(piece) -> x,y,z` — `piece->GetPosition() - piece->original->offset`, то есть текущее **относительное смещение от rest-позиции** (не абсолютная координата).
- `Spring.UnitScript.GetPieceRotation(piece) -> rx,ry,rz` — локальный поворот в радианах.
- `Spring.UnitScript.GetPieceScale(piece) -> scale` — текущий масштаб.
- `Spring.UnitScript.GetPiecePosDir(piece) -> px,py,pz,dx,dy,dz` — emit-позиция/направление в пространстве модели.
- `Spring.GetUnitRootPiece(unitID)` — индекс корневой части (1-based); `Spring.GetModelRootPiece(modelID?)`/`GetModelPieceMap` — для моделей.

## Анимации и иерархия

`CUnitScript` хранит массив активных анимаций `anims` (`AnimInfo`: `animType`, `axis`, `piece`, `speed`, `dest`, `accel`, `done`, `hasWaiting`). `Spin`/`Turn`/`Move`/`Scale` добавляют или перезаписывают анимацию; `Turn` перекрывает `Spin` по той же части/оси, а `Move`/`Scale` не перекрываются другими типами. Когда активных анимаций нет, скрипт удаляется из списка анимируемых `CUnitScriptEngine` через `RemoveInstance`; при появлении первой — добавляется (`AddInstance`).

Порядок тика (`CUnitScriptEngine::Tick`):

1. `CCobEngine::Tick` — потоки COB.
2. MT-фаза `for_mt`: `TickAllAnims(deltaTime)` для каждого анимируемого скрипта — обновляет значения `pos/rot/scale` частей.
3. ST-фаза: `TickAnimFinished()` — для завершённых анимаций вызывает `AnimFinished(type, piece, axis)` (`CCobThread::AnimFinished` возобновляет ожидающие потоки; `CLuaUnitScript::AnimFinished` вызывает `MoveFinished`/`TurnFinished`/`ScaleFinished`), удаляет пустые скрипты из `animating`.

## Ограничения и практические замечания

- Части в `LocalModelPiece` задаются иерархией; перемещение родителя влияет на потомков при пересчёте `modelSpaceTra`. Для анимации ствола/башни используйте отдельные части с корректным pivot в модели: вращение происходит вокруг локального начала части (`original->offset`/pivot), а не вокруг произвольной точки.
- `Spring.UnitScript.Move/Turn` с `speed=0` или без него выполняют мгновенное действие (`MoveNow`/`TurnNow`), не создают анимацию и не блокируют `WaitFor*`. Для плавного ожидания указывайте ненулевые `speed`/`accel`.
- Один и тот же `piece` можно анимировать по разным осям одновременно (разные `axis`), но нельзя вести две конкурирующие анимации одного типа на одной оси: новая перезаписывает старую.
- `EmitSfx` в Lua принимает либо числовой код SFX, либо строку — имя CEG (тогда к коду добавляется `SFX_GLOBAL`).
- Индексы частей в Lua-примерах берите из `piece(...)`, а не из порядка `objects3d/*.s3o` в файле вручную.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
| --- | --- | --- |
| Путаница индексов 0/1-based | COB и `GetUnitScriptNames` используют 0-based; Lua Unit Script — 1-based | Всегда использовать `piece()`/`GetUnitPieceMap` в Lua-скриптах |
| `GetPiecePosDir` вернул координаты не мира | Это пространство модели | Для мира использовать `Spring.GetUnitPiecePosDir(unitID, piece)` |
| `GetUnitPieceInfo().empty` = nil | Поле называется `isEmpty` | Использовать `isEmpty` |
| Часть вращается «по орбите» | Вершины смещены от origin/pivot части | Вынести pivot в отдельную часть/установить геометрию относительно origin |
| WaitFor* не ждёт | `speed=0` или отсутствует анимация | Указать ненулевой `speed`/`accel` |
| Две анимации конфликтуют | `Turn` перекрыл `Spin` на той же оси | Использовать разные оси/части или один тип анимации |

## Связанные разделы

- [Анимации: обзор](index.md)
- [Lua Unit Scripts](lua-unit-scripts.md)
- [COB](cob-bos.md)
- [Потоки и сигналы](signals-threads.md)
- [Модели и pieces](../models/model-pieces.md)
- [Модели и S3O](../models/index.md)

## Следующий шаг

Настройте потоки и сигналы: [Потоки, ожидания и сигналы](signals-threads.md).

??? note "Внутреннее устройство движка (C++)"
    - `LocalModel::CreateLocalModelPieces` (`LocalModel.cpp:93-117`), `LocalModel::UpdateBoundingVolume` (`LocalModel.cpp:110-160`), `LocalModelPiece::UpdatePieceSpaceTransform`/`UpdateModelSpaceTransform` (`LocalModelPiece.cpp:180-256`).
    - `CUnitScript::TickAllAnims` (`UnitScript.cpp:300-420`), `CUnitScript::Move` (`UnitScript.cpp:392`, `#L519-L541`).
    - `LocalModelPiece::GetEmitDirPos` (`LocalModelPiece.cpp:65-80`), `GetSolidObjectPiecePosDir` (`LuaSyncedRead.cpp:8927-8952`).
    - `Spring.GetUnitPieceInfo`/`GetUnitPieceMap` (`LuaSyncedRead.cpp:8783-8975`), `GetUnitScriptNames`/`GetUnitScriptPiece` (`LuaSyncedRead.cpp:9250-9307`).
    - `Spring.UnitScript.GetPiece*` (`LuaUnitScript.cpp:1892-2015`).

??? info "Источники и проверка достоверности"
    - [`rts/Rendering/Models/LocalModelPiece.hpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModelPiece.hpp#L20)
    - [`rts/Rendering/Models/LocalModel.cpp#L93-L117`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModel.cpp#L93)
    - [`rts/Rendering/Models/LocalModelPiece.cpp#L180-L256`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/LocalModelPiece.cpp#L180)
    - [`rts/Sim/Units/Scripts/UnitScript.cpp#L300-L420`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L300)
    - [`rts/Lua/LuaSyncedRead.cpp#L8783-L8975`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8783), [`LuaSyncedRead.cpp#L9250-L9307`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9250)
    - [`rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1892-L2015`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1892)
    - Статус `VERIFIED_SOURCE`.

    - Дополнительные ссылки на исходники (pinned):
      - [rts/Lua/LuaSyncedRead.cpp#L8836](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8836)
      - [rts/Lua/LuaSyncedRead.cpp#L8927](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L8927)
      - [rts/Lua/LuaSyncedRead.cpp#L9289](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L9289)
      - [rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1415](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1415)
      - [rts/Sim/Units/Scripts/UnitScript.cpp#L318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L318)
      - [rts/Sim/Units/Scripts/UnitScript.cpp#L392](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L392)
