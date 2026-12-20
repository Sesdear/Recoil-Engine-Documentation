# Обратная совместимость и версионирование

Страница объясняет политику совместимости Recoil Engine, правила версионирования сети/демо и практические способы развивать Lua API, определения и конфиги, не ломая существующие игры. Она нужна разработчику движка при добавлении/изменении публичного API, формата сети, сохранений или тегов определений.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Политика проекта и процесс PR — в `coding-agents/BACKWARDS_COMPATIBILITY.md`, `AI_POLICY.md`, `contributing.md` (движок) и [preparing-upstream.md](preparing-upstream.md).

## 1. Политика проекта

`coding-agents/BACKWARDS_COMPATIBILITY.md` (в репозитории движка) прямо формулирует подход: Recoil не обязан
сохранять совместимость на 100%, но ломающие изменения должны быть взвешены — «совместимость — это ограничение,
а не вето» (`DOCUMENTED`). Основные тезисы:

- игры Recoil — долгоживущие проекты; зрелые игры нуждаются в стабильности, активные — в гибкости, но имеют мало
  ресурсов на массовые переделки;
- при оценке изменения нужно количественно показать выгоду (производительность/корректность/поддерживаемость) и
  понять, какие игры и насколько механически придётся править;
- предпочтительны изменения с локализованным радиусом поражения/механической адаптацией;
- пример положительного изменения — многопоточное движение/коллизии юнитов с большим выигрышем и минимальным
  влиянием на игры; пример нежелательного — многопоточность `Unit::Update`/`Unit::SlowUpdate`/снарядов;
- для performance-изменений смотрите также `coding-agents/ENGINE_PERFORMANCE.md` (цель ~10k юнитов, один главный
  поток sim/draw, гомогенный `for_mt`, QTPFS как исключение с `for_mt_background`).

## 2. Версии движка и сети

- `SpringVersion` (`rts/Game/GameVersion.h`) предоставляет `GetMajor()`, `GetMinor()`, `GetPatchSet()`,
  `GetCommits()`, `GetHash()`, `GetBranch()`, `GetAdditional()`, `GetFull()`, `GetSync()`, `IsRelease()`,
  `IsHeadless()`, `IsUnitsync()`.
  - `GetSync()` — sync-релевантная строка: для релиза `Major.Minor.PatchSet`, для dev-сборки
    `Major.Minor.PatchSet-Commits-gHash branch`; используется для проверки версий в сети/демо
    ([GameVersion.h:105](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameVersion.h#L105), [GameVersion.cpp:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameVersion.cpp#L1) — `VERIFIED_SOURCE`).
  - `GetFull()`/`GetAdditional()` включают build-флаги (`Debug`, `Profile`, `Sync-Trace`, `Sync-Debug`,
    `Sync-Check-Disabled`, `Signal-NaNs`, `Headless`, `Dedicated`, `Unitsync`).
  - `--sync-version` печатает `GetSync()` (в `SpringApp::ParseCmdLine`/`dedicated/main.cpp`).
- `NETWORK_VERSION = atoi(SpringVersion::GetMajor())` — номер версии сетевого протокола; сервер дополнительно
  требует совпадения полной строки `clientVersion` всех клиентов с первым подключившимся
  ([BaseNetProtocol.h:29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.h#L29), [GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959) — `VERIFIED_SOURCE`).
- Демо-файлы содержат `versionString` (sync-версию) и `DEMOFILE_VERSION = 5`; `CDemoReader::CheckDemoHeader`
  сверяет их с текущей версией (для release), иначе отказ/предупреждение (при `DisableDemoVersionCheck`)
  ([DemoReader.cpp:12](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L12), [DemoReader.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L28) — `VERIFIED_SOURCE`).
- Репозиторий документации фиксирует версию в `ENGINE_VERSION.md` (тег `2026.11.11`, commit
  `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, ветка `rel2611`); изменения из `master` (5 коммитов вперёд на дату
  анализа) не смешиваются с документацией этой версии — `DOCUMENTED` (см. `ENGINE_VERSION.md` репозитория
  документации).

## 3. Lua API: контракт и способы эволюции

| Механизм | Где | Как использовать | Источник |
|---|---|---|---|
| `Engine.version*` | `LuaConstEngine::PushEntries` | Строки `version` (= sync), `versionFull`, `versionMajor/Minor/PatchSet`, `commitsNumber`, `buildFlags` | [LuaConstEngine.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L59) — `VERIFIED_SOURCE` |
| `Engine.FeatureSupport` | `LuaConstEngine::PushEntries` | Таблица булевых/числовых флагов новых возможностей; рекомендация в коде: значения должны быть `false` в старой версии (где ключа нет — `nil`, тоже false) и `true` в новой, чтобы `if Engine.FeatureSupport.Foo then` работал на старых движках | [LuaConstEngine.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L71) — `VERIFIED_SOURCE` |
| `Script.IsEngineMinVersion` | `CLuaHandle::CallOutIsEngineMinVersion` → `LuaUtils::IsEngineMinVersion` | Проверка минимальной версии движка из Lua | [LuaHandle.cpp:4676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4676) — `VERIFIED_SOURCE` |
| Deprecated LuaDef-поля | `LuaDefs.h` | `ADD_DEPRECATED_FUNCTION(...)` (warning при обращении), `ADD_DEPRECATED_LUADEF_KEY(...)` (ERROR_TYPE warning), `DataElement.deprecated` | [LuaDefs.h:60](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDefs.h#L60) — `VERIFIED_SOURCE` |
| Deprecated config/def-теги | `ConfigVariableBuilder::deprecated`, `DefTagBuilder::deprecated`? (см. `ConfigVariable.h:74`, `DefinitionTag.h`) | Помечать устаревшие настройки/теги, сохраняя чтение для совместимости; `ConfigHandler::IsDeprecated` | [ConfigVariable.h:74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L74) — `VERIFIED_SOURCE` |
| Новые поля/функции вместо изменения старых | Lua API | Добавляйте новую функцию/поле/опцию; не меняйте семантику/сигнатуру существующей без крайней необходимости | `DOCUMENTED` (`BACKWARDS_COMPATIBILITY.md`) |
| Changelog/документация | `doc/site/content/changelogs/` | Фиксируйте изменения API/поведения, упоминайте deprecated/новые поля | `VERIFIED_SOURCE` (наличие changelog-файлов) |

**Практика для Lua-модов:**
- Проверяйте возможности через `Engine.FeatureSupport.<Flag>` (nil на старом движке = false) и/или
  `Script.IsEngineMinVersion(...)`; не полагайтесь на наличие новых полей без проверки.
- Не используйте `deprecated`-поля в новом коде; при чтении старых данных допускайте оба варианта.
- Для synced-кода помните, что `Engine.FeatureSupport` должен давать одинаковый результат на всех клиентах
  (одинаковая версия движка/мода), иначе возможен desync.

## 4. Определения и конфиги

- **DEFTAG/WEAPONTAG**: `DefTagBuilder` в `rts/Sim/Misc/DefinitionTag.h` поддерживает `externalName`, `fallbackName`, `description`, `defaultValue`, `minimumValue`, `maximumValue`, `scaleValue`, `scaleValueStr`, `tagFunctionPtr/Str`, но **не имеет fluent-метода `.deprecated`** в pinned commit. Для переименований используйте `.externalName()`/`.fallbackName()`: старый тег остаётся fallback, новый — основной. Устаревшее Lua-поле помечайте в `Lua*Defs.cpp` через `DataElement.deprecated`/`ADD_DEPRECATED_FUNCTION`/`ADD_DEPRECATED_LUADEF_KEY`; при удалении/ручном чтении тега оставляйте `DUMMYTAG` или обработку для диагностики unknown tags.
- **`UnitDef`/`FeatureDef`/`MoveDef`** читаются вручную (`LuaTable::Get*`); при переименовании тега сохраните
  чтение старого имени как fallback (`GetFloat("newName", GetFloat("oldName", default))`), а в Lua-представлении
  (`Lua*Defs.cpp`) можно оставить deprecated-поле с warning (`ADD_DEPRECATED_FUNCTION`).
- **Config variables**: `.deprecated(true)` и `.readOnly(true)` — метаданные; `ConfigHandler::IsDeprecated/IsReadOnly`
  и `RemoveDeprecated` в `FinalizeLoad` управляют записью/предупреждениями. Не удаляйте ключи резко: старые
  `springsettings.cfg`/скрипты могут их содержать; лучше пометить deprecated и игнорировать/мапить на новое имя.
  ([ConfigHandler.cpp:160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L160), [ConfigHandler.cpp:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L15) — `VERIFIED_SOURCE`).

## 5. Симуляция, сеть и сохранения

- Любое изменение, влияющее на synced-поведение, должно быть согласовано с `SYNCCHECK`/`synctest` и версией
  движка: клиенты с разными билдами не смогут играть вместе (проверка `NETWORK_VERSION` + `refClientVersion`),
  старые реплеи могут не совпасть по checksum/версии ([../multiplayer/architecture.md](../multiplayer/architecture.md),
  [../networking/desync.md](../networking/desync.md)).
- Формат сети и демо: `NETMSG_*` enum и `ProtocolDef` длины; изменение формата сообщения/добавление `NETMSG`
  требует обновления `NetMessageTypes.h`, `BaseNetProtocol`, `ProtocolDef`, сервера/клиента, демо-совместимости
  и версии (`NETWORK_VERSION`/демо-версия). Не переиспользуйте старые ID под другое значение без необходимости.
- Сохранения (`ssf`/`slsf`) зависят от `creg`-метаданных и Lua-состояния; при изменении сохраняемых классов
  обновляйте `CR_REG_METADATA` (`CR_IGNORED`/`CR_MEMBER`) и проверяйте `--test-creg`/`LoadBadSaves`.
  `LoadBadSaves` позволяет загрузить несовместимое сохранение (осторожно, возможны ошибки/краши).
- `demoStreamSize`/`Header` и `DisableDemoVersionCheck` — инструменты совместимости/диагностики, но не гарантия
  корректности старых реплеев.

## 6. Практический чек-лист изменения API

1. Можно ли сделать изменение **аддитивным** (новая функция/поле/опция/тег) вместо изменения существующего
   поведения?
2. Если меняется поведение существующего API — обосновано ли это (`BACKWARDS_COMPATIBILITY.md`), какие игры
   затронуты, есть ли механическая миграция/fallback?
3. Добавлен ли `Engine.FeatureSupport.<Flag>` (boolean/число) и/или `Script.IsEngineMinVersion`-проверка для
   модов?
4. Обновлены ли doc-комментарии и changelog; для deprecated — предупреждение/пометка?
5. Проходят ли `check-lua`, `synctest` (если затронута симуляция), unit-тесты и ручные сценарии?
6. Не смешаны ли версии/коммиты (документация привязана к `2026.11.11`)?

> **Статус:** политика — `DOCUMENTED` (`coding-agents/BACKWARDS_COMPATIBILITY.md`, `contributing.md`);
> конкретные механизмы/строки — `VERIFIED_SOURCE` по pinned-коммиту; проверки совместимости на реальных старых
> модах/реплеях не выполнялись.

## 7. Типичные ошибки

| Ошибка | Последствие | Как исправить |
|---|---|---|
| Изменить существующую Lua-функцию/поле «на месте» | Ломает существующие моды | Сделать изменение аддитивным (новая функция/поле), добавить `Engine.FeatureSupport`/`Script.IsEngineMinVersion` |
| Забыть про совместимость реплеев/сети после изменения симуляции | Старые реплеи не совпадают по checksum/версии | Согласуйте изменение с `synctest`/версией движка, см. [../networking/desync.md](../networking/desync.md) |
| Переиспользовать старый `NETMSG_*` ID под другое значение | Несовместимость клиентов/демо | Добавьте новое сообщение/обновите `NetMessageTypes.h`, `BaseNetProtocol`, `ProtocolDef`, версию |
| Не обновить `creg`-метаданные при изменении сохраняемых классов | Повреждённые/нечитаемые сохранения | Обновляйте `CR_REG_METADATA`, проверяйте `--test-creg`/`LoadBadSaves` |
| Пытаться пометить `DefTagBuilder` через `.deprecated(true)` | Метода нет в pinned commit | Используйте `externalName`/`fallbackName` и deprecated-механизмы LuaDefs/Config |

## 8. Связанные материалы

- [adding-lua-api.md](adding-lua-api.md) — добавление новых функций Lua API с doc-комментариями.
- [adding-definition-tag.md](adding-definition-tag.md) — теги определений и их совместимость.
- [adding-config-variable.md](adding-config-variable.md) — `deprecated`/`readOnly` для config variables.
- [architecture-decisions.md](architecture-decisions.md) — почему версии сети/реплеев жёстко связаны.
- [preparing-upstream.md](preparing-upstream.md) — как описать влияние на совместимость в PR.
- [../multiplayer/architecture.md](../multiplayer/architecture.md), [../networking/desync.md](../networking/desync.md) — сетевые версии и синхронность.
- [../lua-api/index.md](../lua-api/index.md) — публичный Lua API как контракт.

## Следующий шаг

[Понять ключевые архитектурные компромиссы →](architecture-decisions.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `coding-agents/BACKWARDS_COMPATIBILITY.md`, `rts/Game/GameVersion.{h,cpp}`, `rts/Lua/LuaConstEngine.cpp`, `rts/Lua/LuaHandle.cpp`, `rts/Lua/LuaUtils.h`, `rts/Lua/Lua*Defs.cpp`, `rts/System/LoadSave/DemoReader.cpp`, `rts/Net/Protocol/BaseNetProtocol.h`, `rts/System/Config/ConfigVariable.h`, `rts/Sim/Misc/DefinitionTag.h`, `doc/site/content/changelogs/*`, `test/synctest/README.md`, `AI_POLICY.md`, `contributing.md`.

    Ключевые ссылки: [GameVersion.h:105](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameVersion.h#L105), [GameVersion.cpp:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameVersion.cpp#L1), [BaseNetProtocol.h:29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.h#L29), [GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959), [DemoReader.cpp:12](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L12), [DemoReader.cpp:28](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoReader.cpp#L28), [LuaConstEngine.cpp:59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L59), [LuaConstEngine.cpp:71](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L71), [LuaHandle.cpp:4676](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4676), [LuaDefs.h:60](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaDefs.h#L60), [ConfigVariable.h:74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L74), [ConfigVariable.h:171](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L171), [ConfigHandler.cpp:160](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L160), [ConfigHandler.cpp:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L15), [DefinitionTag.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/DefinitionTag.h#L130-L230).

    Статус: политика — `DOCUMENTED`; конкретные механизмы и ссылки — `VERIFIED_SOURCE`; проверки на старых модах/реплеях не выполнялись. Уточнено: в `DefTagBuilder` нет `.deprecated`; `.deprecated(bool)` есть у `ConfigVariableBuilder` (`ConfigVariable.h:171`).
