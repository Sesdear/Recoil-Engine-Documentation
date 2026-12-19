# Добавление конфигурационной переменной (`CONFIG`)

> Источники: `rts/System/Config/ConfigVariable.{h,cpp}`, `ConfigHandler.{h,cpp}`, `ConfigLocater.cpp`,
> `ConfigSource.cpp`, `rts/System/GlobalConfig.{h,cpp}`, `rts/System/SpringApp.cpp`,
> `rts/System/Threading/ThreadPool.cpp`, `rts/System/Config/ConfigHandler.cpp`. Pinned commit
> `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Как устроены config vars

- `CONFIG(type, Name)` — макрос (`ConfigVariable.h:218`), который создаёт статический
  `ConfigVariableTypedMetaData<type> cfgdataName` и `ConfigVariable cfgName`, инициализируемый
  `ConfigVariableBuilder<type>(cfgdataName).declarationFile(__FILE__).declarationLine(__LINE__)`. Регистрация
  метаданных происходит статически при загрузке объектного файла (через конструктор `ConfigVariable` →
  `AddMetaData`).
  ([ConfigVariable.h:218](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L218), [ConfigVariable.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L114) — `VERIFIED_SOURCE`).
- Fluent-цепочка `.defaultValue(...)`, `.minimumValue(...)`, `.maximumValue(...)`, `.safemodeValue(...)`,
  `.headlessValue(...)`, `.dedicatedValue(...)`, `.description(...)`, `.readOnly(true)`, `.deprecated(true)`.
  Метаданные используются для:
  - значения по умолчанию (`DefaultConfigSource`), специальных значений для `--safemode` (`SafemodeConfigSource`),
    `HEADLESS` (`HeadlessConfigSource`), `DEDICATED` (`DedicatedConfigSource`);
  - `Clamp()` значения при чтении (`GetString`/`GetInt`/...);
  - `--list-config-vars` (`OutputMetaDataMap`), фильтрации deprecated/readOnly и документации.
  ([ConfigVariable.h:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.h#L42), [ConfigHandler.cpp:78](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L78), [ConfigVariable.cpp:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigVariable.cpp#L137) — `VERIFIED_SOURCE`).
- Чтение: `configHandler->GetBool/GetInt/GetUnsigned/GetFloat/GetString` (бросают, если ключ не объявлен) или
  `Get*Safe`; запись: `configHandler->Set(key, value, useOverlay, notify)`, `SetString`; `--list-config-vars`
  печатает метаданные и выходит ([SpringApp.cpp:523](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L523)).
- Файлы: `springsettings.cfg` в write-dir (writable), `springsettings-<version>.cfg`, read-only копии из data-dir,
  на Unix `springrc`/`.springrc` с меньшим приоритетом; `--config <file>` задаёт эксклюзивный конфиг; `storeDefaultSettings`
  управляет сохранением значений, равных дефолту ([ConfigLocater.cpp:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigLocater.cpp#L35), [ConfigHandler.cpp:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L15) — `VERIFIED_SOURCE`).

## 2. Пошаговое добавление

### Шаг 1. Объявить переменную в подходящем `.cpp`

Обычно объявление размещают в `.cpp` рядом с кодом, который её использует (как `CONFIG(bool, UDPConnectionLogDebugMessages)`
в `UDPConnection.cpp:20` или `CONFIG(int, WorkerThreadCount)` в `ThreadPool.cpp:44`). Пример:

```cpp
CONFIG(bool, EnableExampleFeature)
    .defaultValue(false)
    .safemodeValue(false)
    .headlessValue(false)
    .description("Enable the example feature (demonstration only).");
```

Правила:
- `type` — один из `bool`, `int`, `unsigned`, `float`, `double`, `std::string` (тип должен поддерживаться
  `TypedStringConvertibleOptionalValue`/потоковым вводом-выводом);
- указывайте `minimumValue`/`maximumValue` для числовых значений и `description` (обязательно для UX/документации);
- если переменная должна иметь другое значение в `safemode`/`headless`/`dedicated`, задайте
  `.safemodeValue(...)`/`.headlessValue(...)`/`.dedicatedValue(...)` (пример: `HostIPDefault` — `dedicatedValue("")`,
  `ServerRecordDemos` — `dedicatedValue(true)`, `AllowSpectatorJoin` — `dedicatedValue(false)`);
- если переменная устарела — `.deprecated(true)` (останется доступной с предупреждением/для совместимости);
- не дублируйте имя; `GetMetaDataMap()` — глобальная карта по имени.

### Шаг 2. Прочитать значение

```cpp
const bool enabled = configHandler->GetBool("EnableExampleFeature");
```

Читайте значение в точке инициализации/использования, а не в статическом инициализаторе (`configHandler` может быть
ещё не создан до `SpringApp::Init`/`FileSystemInitializer::PreInitializeConfigHandler`). Для часто используемых
настроек удобно кэшировать в `GlobalConfig` (`GlobalConfig::Init`/`ReadLinkLimits`) или в подсистеме
(`WorkerThreadCount` → `GetConfigNumWorkers()`).

### Шаг 3. (Опционально) поддержать live-reload

Если переменная должна применяться без перезапуска, подпишитесь на изменения:

- либо через `configHandler->NotifyOnChange(this, {"Key1", "Key2"})` и метод `void ConfigNotify(const
  std::string& key, const std::string& value)` в классе-наблюдателе (как `GlobalConfig::InitConfigNotify` и
  `CSound`/`CGlobalRendering`), с `RemoveObserver` в деструкторе;
- либо вручную в `ConfigNotify`/`ConfigHandlerImpl::Update()` (вызывается каждый `SpringApp::Update()`).

`Set(key, value, useOverlay=true)` меняет только overlay (не пишется в файл), `useOverlay=false` пишет в writable
config (с файловой блокировкой read-modify-write), `notify=false` откладывает уведомление наблюдателей до
`Update()`; `configHandler->Update()` вызывает callbacks для `changedValues`.
([ConfigHandler.h:44](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.h#L44), [ConfigHandler.cpp:298](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Config/ConfigHandler.cpp#L298), [GlobalConfig.cpp:125](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L125) — `VERIFIED_SOURCE`).

### Шаг 4. Проверить

1. `spring --list-config-vars` (или `spring-dedicated --list-config-vars`) — новая переменная должна появиться с
   типом/default/min/max/description/файлом/строкой (см. `OutputMetaDataMap`).
2. `spring --sync-version`/обычный запуск — значение читается/применяется; проверить `safemode`/headless/dedicated
   поведение при необходимости.
3. Обновить документацию/`doc/site` (если переменная публичная; в этом репозитории документации — соответствующий
   раздел `docs/configuration/*`, но его ведёт другой агент/генератор).
4. Для live-reload — проверить изменение `springsettings.cfg` во время работы (если поддерживается) или
   `/set`/`Spring.SetConfig*` (локальный overlay).

## 3. Пример демонстрационного патча

[patches/example-add-config-variable.patch](patches/example-add-config-variable.patch) добавляет
`EnableExampleFeature` в `rts/System/SpringApp.cpp` и читает её в `SpringApp::Init()`. Патч **не применялся и не
собирался** (`EXPERIMENTAL`), приведён как шаблон; реальное изменение должно размещать переменную рядом с
использующей подсистемой и иметь осмысленный эффект.

## 4. Типичные ошибки

| Ошибка | Симптом | Решение |
|---|---|---|
| `ConfigHandler: Error: Key does not exist` | `Get*` вызван для незарегистрированного ключа | Добавить `CONFIG(type, Name)` в скомпилированный `.cpp`; проверить имя (регистрозависимо) |
| Значение не применяется | Кэшировано в статике/прочитано до `Init`/не подписан observer | Читать в рантайме или в `GlobalConfig::Init` + `NotifyOnChange` |
| `minimumValue`/`maximumValue` не работают | Забыта цепочка/тип не числовой | Проверить builder-цепочку; `Clamp` работает только по метаданным |
| Значение записывается в конфиг, хотя равно дефолту | `StoreDefaultSettings=false` удаляет дефолтные ключи | Это ожидаемое поведение (`RemoveDefaults`/`SetString`) |
| Переменная не видна в dedicated/headless | Значение перекрыто `HeadlessConfigSource`/`DedicatedConfigSource` | Задать `.headlessValue`/`.dedicatedValue` или читать с учётом сборки |
| Файл конфига не найден/не пишется | Запуск из неожиданного write-dir/нет прав | `--config`, `--write-dir`, `--isolation-dir`; проверить `ConfigLocater` |

## 5. Ограничения

- `--list-config-vars` использует статическую регистрацию: если `.cpp` не слинкован с бинарником (например,
  `engine-dedicated` не содержит игровых модулей), переменная там не появится.
- Readonly/deprecated переменные нельзя менять обычным `Set` (зависит от `IsReadOnly`/`IsDeprecated` в
  `ConfigHandlerImpl`); они всё ещё читаются для совместимости.
- Изменение значения во время матча может повлиять на детерминизм, если переменная используется в симуляции;
  synced-настройки должны меняться только синхронно (команда/сеть) или не влиять на разные клиенты по-разному.
- Сборка/проверка патча не выполнялась (`EXPERIMENTAL`).
