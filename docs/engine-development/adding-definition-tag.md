# Добавление поля в определения (`DEFTAG`, `WEAPONTAG`, `UnitDef` и др.)

Страница объясняет, как добавить новое поле/тег в определения юнитов, оружия, фич и `MoveDef`, и как сделать его доступным из C++ и Lua. Она пригодится, если мод или подсистема движка должны получить новый параметр определения; перед началом важно понять, где в pinned commit уже работает `DEFTAG`, а где поля читаются вручную.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Где реально используется `DEFTAG`

В версии `2026.11.11` инфраструктура `DEFTAG` (`rts/Sim/Misc/DefinitionTag.{h,cpp}`) подключена **к `WeaponDef`**:
в `rts/Sim/Weapons/WeaponDef.cpp` объявлены `static DefType WeaponDefs("WeaponDefs");`, макросы
`WEAPONTAG(T, name, ...) = DEFTAG(WeaponDefs, WeaponDef, T, name, ...)` и
`WEAPONDUMMYTAG(T, name) = DUMMYTAG(WeaponDefs, T, name)`, затем сотни тегов и вызовы
`WeaponDefs.Load(this, wdTable)` / `ReportUnknownTags(...)` ([WeaponDef.cpp:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L22), [WeaponDef.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L314), [WeaponDef.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L329) — `VERIFIED_SOURCE`).

При этом **`UnitDef`, `FeatureDef`, `MoveDef` в этом дереве не используют `DEFTAG`**: `UnitDef::UnitDef(const
LuaTable&, ...)` читает теги вручную через `udTable.GetFloat/GetInt/GetBool/GetString/SubTable/...`
([UnitDef.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L274), [UnitDef.cpp:291](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L291) — см. точную ссылку ниже); `grep` по `rts/**` на `DEFTAG(`/`DUMMYTAG(` находит только `WeaponDef.cpp`. Не копируйте `WEAPONTAG`-пример в `UnitDef` без проверки: для `UnitDef`/`FeatureDef`/`MoveDef` нужно либо добавлять поле и ручной разбор `LuaTable`, либо отдельно интегрировать `DefType` для этого типа (большое изменение, требующее согласования).

> Точная ссылка на `UnitDef.cpp`: [UnitDef.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L274), [UnitDef.cpp:291](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L291).

## 2. Как работает `DEFTAG`/`WEAPONTAG`

- `DefType` (`rts/Sim/Misc/DefinitionTag.h:258`) хранит зарегистрированные `DefTagMetaData`, список
  initializer-функций (до 1024) и статическую память под метаданные (`metaDataMem`, 4 МБ);
  `Load(void* instance, const LuaTable&)` вызывает все `defInitFuncs`, каждый из которых присваивает поле
  объекта из `GetTag<T>("#name")`, читающего значение из текущей `luaTable` с учётом default/fallback/scale/
  minimum/maximum/tagFunction.
- `DEFTAG(Defs, DefClass, T, name, [varname])` (`DefinitionTag.h:390`) создаёт статический объект
  `do_once_<name>`, регистрирующий initializer (присваивает `static_cast<DefClass*>(instance)->varname =
  Defs.GetTag<T>("#name")`), и `BuiltDefTag` с метаданными; `varname` по умолчанию совпадает с `name` и может
  быть путём к полю/элементу массива (`subclass.field`, `damages.areaOfEffect`).
- Fluent-цепочка `DefTagBuilder<T>`: `.defaultValue()`, `.minimumValue()`, `.maximumValue()`, `.scaleValue()`,
  `.scaleValueStr()` (сохраняет строку для метаданных), `.fallbackName()`, `.externalName()` (имя тега в
  `weapondefs.lua`), `.description()`, `.tagFunction(...)` (через `TAGFUNCTION`/`tagFunction`), `.declarationFile()`,
  `.declarationLine()`. `AddTag()` вызывается автоматически при разрушении временного builder'а (см. код).
- `DUMMYTAG(Defs, T, name)` — запись метаданных **без** initializer-присваивания (для полей, которые читаются
  вручную/вычисляются, но должны быть видны в `--list-def-tags` и проверке unknown tags); пример —
  `WEAPONDUMMYTAG(table, damage)` / `WEAPONDUMMYTAG(bool, collideEnemy)` в `WeaponDef.cpp`.
- `DefType::ReportUnknownTags` рекурсивно предупреждает о неизвестных ключах в таблице (`Unknown tag "..." in
  "..."`), сверяясь с `externalName`/ключами.
- `DefType::OutputTagMap()` вызывается для `spring --list-def-tags` (`SpringApp.cpp:527`), выводит список типов/тегов
  и их метаданные.
- Ограничения: `defInitFuncs`/`tagMetaData` — фиксированные массивы на 1024 элемента, `metaDataMem` — 4 МБ;
  превышение — `assert`/`std::bad_alloc`. `externalName`, повторяющийся в разных translation units, может дать
  неопределённое поведение/ошибки sync (комментарий в `DefTagBuilder::externalName`).

([DefinitionTag.h:258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.h#L258), [DefinitionTag.h:366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.h#L366), [DefinitionTag.h:390](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.h#L390), [DefinitionTag.cpp:199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.cpp#L199), [DefinitionTag.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.cpp#L227) — `VERIFIED_SOURCE`.)

## 3. Добавление тега к `WeaponDef` (пошагово)

1. **Поле в `WeaponDef`** (`rts/Sim/Weapons/WeaponDef.h`): например `bool myFlag = false;` с разумным
   значением по умолчанию (инициализируйте в определении/конструкторе).
2. **Тег в `WeaponDef.cpp`** рядом с другими `WEAPONTAG(...)`:

   ```cpp
   WEAPONTAG(bool, myFlag)
       .defaultValue(false)
       .description("Demonstration flag for WeaponDefs.");
   ```

   Если поле должно читаться под другим именем в Lua-таблице: `.externalName("myFlagFromLua")`; если нужна
   совместимость со старым именем: `.fallbackName("oldFlagName")`; если значение масштабируется (например,
   секунды ↔ кадры): `.scaleValue(INV_GAME_SPEED)`/`.scaleValueStr(...)`; для ограничения — `.minimumValue(...)`/
   `.maximumValue(...)`; для преобразования — `TAGFUNCTION`/`.tagFunction(...)`.
3. **Если поле не должно присваиваться автоматически**, но должно быть известно движку/`--list-def-tags`,
   используйте `WEAPONDUMMYTAG(bool, myFlag).description(...)` и читайте/вычисляйте вручную в `WeaponDef`.
4. **Проверка загрузки**: `WeaponDefHandler::Init` парсит `gamedata/weapondefs.lua` и создаёт `WeaponDef` из
   `LuaTable`; `WeaponDefs.Load(this, wdTable)` присвоит поле; `ReportUnknownTags` предупредит, если в игре
   остался неизвестный тег (опечатка/незарегистрированный тег).
5. **Lua-доступ**: если поле должно быть видно в `WeaponDefs[id].myFlag`, добавьте его в `LuaWeaponDefs.cpp`
   (`InitParamMap`: `ADD_BOOL("myFlag", wd.myFlag);` или `ADD_FLOAT`/`ADD_INT`/`ADD_FUNCTION` из `LuaDefs.h`).
   `ParamMap` строится по адресам полей (`ADDRESS(wd)` + offset) и `Add` макросами; для вычисляемых полей —
   `ADD_FUNCTION` со своей функцией. `LuaWeaponDefs::WeaponDefs` — прокси-таблица, доступная в `Spring`/Lua через
   `WeaponDefs`.
6. **Синхронизация/совместимость**: поле, влияющее на симуляцию, должно быть одинаковым у всех клиентов (мод/архив
   одинаковый); изменение семантики существующего тега ломает реплеи/совместимость — предпочтительнее новый тег +
   `.deprecated(true)`/`FeatureSupport`.

## 4. Добавление поля к `UnitDef`/`FeatureDef`/`MoveDef` (ручной разбор)

Для типов без `DEFTAG`:

1. Добавьте поле в структуру (`UnitDef.h`, `FeatureDef.h`, `MoveDef.h`) с инициализацией по умолчанию.
2. В конструкторе/загрузчике прочитайте его из `LuaTable` с дефолтом и валидацией:
   - `UnitDef::UnitDef(const LuaTable& udTable, ...)` — `udTable.GetFloat("tag", default)`, `GetInt`, `GetBool`,
     `GetString`, `SubTable` (примеры в `UnitDef.cpp:291`–`:340`);
   - `FeatureDef`/`MoveDefHandler` — аналогично через свои `Get*`.
3. Если поле должно быть доступно Lua — добавьте в `LuaUnitDefs.cpp`/`LuaFeatureDefs.cpp` параметр в
   `InitParamMap()` (`ADD_FLOAT("tag", ud.field);` и т.д.).
4. Для полей, влияющих на симуляцию, обновите `creg`-сериализацию, если объект сохраняется/загружается (для
   `UnitDef`/`FeatureDef` это не всегда требуется — они пересоздаются из `gamedata/defs.lua` при загрузке, но
   проверьте сохранение/`CregLoadSaveHandler`).
5. Если хотите перевести тип на `DEFTAG` — это крупный рефакторинг: нужно создать `DefType` для типа, заменить
   ручной разбор на `DEFTAG`/`DUMMYTAG`, сохранить все существующие имена/дефолты/масштабирование и совместимость
   Lua-полей; в текущем дереве это не сделано для `UnitDef`/`FeatureDef`/`MoveDef`.

## 5. Проверка и документация

- `spring --list-def-tags` выводит зарегистрированные теги (`DefType::OutputTagMap`); проверьте новый тег.
- `spring --test-creg` (если менялись сериализуемые типы) — проверка полноты CREG.
- Запустите `synctest`/`streflop-float-test`, если тег влияет на симуляцию (см.
  [modifying-simulation.md](modifying-simulation.md), [build-and-test.md](build-and-test.md)).
- Обновите справочник определений/сайт (в этом репозитории — разделы `docs/definitions/*`, которые генерируются/
  сопровождаются отдельно; не редактируйте автогенерируемые файлы вручную).
- Пример демонстрационного патча: [patches/example-add-definition-tag.patch](patches/example-add-definition-tag.patch)
  (не применялся/не собирался — `EXPERIMENTAL`).

## 6. Типичные ошибки

| Ошибка | Симптом | Решение |
|---|---|---|
| `WEAPONTAG` без соответствующего поля/неверный `varname` | Ошибка компиляции в `staticCheckType`/`Defs.GetTag<T>` | Проверить тип и имя поля; для вложенных полей `WEAPONTAG(T, name, path.to.field)` |
| Использование `DEFTAG` для `UnitDef` | Не компилируется/не читается: в `UnitDef.cpp` нет `DefType` | Добавить ручной разбор `udTable.Get*` или отдельно интегрировать `DefType` |
| Неизвестный тег в игре | Warning `Unknown tag ... in ...` | Добавить `WEAPONTAG` (или `WEAPONDUMMYTAG`), проверить регистр/имя |
| `WeaponDefs[id].myFlag == nil` в Lua | Поле не добавлено в `LuaWeaponDefs::InitParamMap` | Добавить `ADD_BOOL/ADD_FLOAT/...` или `ADD_FUNCTION` |
| Значение масштабируется неверно | Lua/игра ожидает другие единицы | Указать `.scaleValue(...)` (например, `INV_GAME_SPEED`, `GAME_SPEED`) и проверить документацию/юниты |
| Desync/несовместимость реплеев | Новое synced-поле отсутствует/иначе у клиента | Одинаковые архивы, новая версия движка/мода; проверка `synctest` |
| Повтор `externalName` в разных TU | Неопределённое поведение/sync | Уникальные внешние имена или объединение в одном TU |

## 7. Связанные материалы

- [../definitions/unitdefs/reference.md](../definitions/unitdefs/reference.md), [../definitions/weapondefs/reference.md](../definitions/weapondefs/reference.md), [../definitions/featuredefs/reference.md](../definitions/featuredefs/reference.md), [../definitions/movedefs/reference.md](../definitions/movedefs/reference.md) — справочники полей определений (генерируются/сопровождаются отдельно).
- [../engine-internals/units-and-objects.md](../engine-internals/units-and-objects.md) — загрузка определений и объекты мира.
- [../engine-internals/extension-points.md](../engine-internals/extension-points.md) — обзор точек расширения.
- [backward-compatibility.md](backward-compatibility.md) — совместимость полей и тегов.
- [build-and-test.md](build-and-test.md) — сборка и проверки.
- [patches/example-add-definition-tag.patch](patches/example-add-definition-tag.patch) — демонстрационный патч (`EXPERIMENTAL`).

## Следующий шаг

[Настроить сборку и тесты движка →](build-and-test.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Sim/Misc/DefinitionTag.{h,cpp}`, `rts/Sim/Weapons/WeaponDef.cpp`, `rts/Sim/Units/UnitDef.cpp`, `rts/Sim/Features/FeatureDef.cpp`, `rts/Sim/MoveTypes/MoveDef.h`/`MoveDefHandler.cpp`, `rts/Lua/LuaWeaponDefs.cpp`, `rts/Lua/LuaUnitDefs.cpp`, `rts/Lua/LuaFeatureDefs.cpp`, `rts/Lua/LuaDefs.h`, `rts/Game/Game.cpp` (`--list-def-tags`).

    Ключевые ссылки: [WeaponDef.cpp:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L22), [WeaponDef.cpp:314](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L314), [WeaponDef.cpp:329](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L329), [UnitDef.cpp:274](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L274), [UnitDef.cpp:291](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L291), [DefinitionTag.h:258](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.h#L258), [DefinitionTag.h:366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.h#L366), [DefinitionTag.h:390](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.h#L390), [DefinitionTag.cpp:199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.cpp#L199), [DefinitionTag.cpp:227](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.cpp#L227).

    Статус: использование `DEFTAG` только в `WeaponDef`, ручной разбор в `UnitDef`/`FeatureDef`/`MoveDef` и API `DefType` — `VERIFIED_SOURCE`; пример патча — `EXPERIMENTAL`. Проверено также по исходникам pinned commit: `DefTagBuilder` не предоставляет fluent-метода `.deprecated`.
