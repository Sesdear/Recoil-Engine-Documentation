# Добавление функции Lua API

Эта страница описывает, как добавить новую функцию в Lua API Recoil Engine (`Spring.*`) и зарегистрировать её в нужном контексте выполнения. Она нужна C++-разработчику движка или автору крупного мода, который хочет расширить Lua-интерфейс без изменения существующих функций.

Перед началом полезно понимать разделение synced/unsynced Lua и принципы регистрации биндингов — см. [../engine-internals/lua-bindings.md](../engine-internals/lua-bindings.md). Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Выбор таблицы и контекста

| Контекст/таблица | Класс/файл | Доступность | Пример |
|---|---|---|---|
| `Spring.*` только чтение (без побочных эффектов) | `LuaUnsyncedRead` (`rts/Lua/LuaUnsyncedRead.{h,cpp}`) | Регистрируется в synced и unsynced `CLuaHandle`, LuaUI; **но** реализация должна учитывать контекст (`GetHandleSynced`, `FullRead`) и не делать недетерминированных действий в synced | `Spring.GetReplayFilePath` ([LuaUnsyncedRead.cpp:547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L547)) |
| `Spring.*` изменение мира | `LuaSyncedCtrl` (`rts/Lua/LuaSyncedCtrl.{h,cpp}`) | Только synced-контекст (в `CSyncedLuaHandle::Init`); проверяйте `LUA_CALL_IN_CHECK`/права | `Spring.SetGlobalLos` ([LuaSyncedCtrl.cpp:1037](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1037)) |
| `Spring.*` unsynced-управление (камера, UI, звук, локальные настройки) | `LuaUnsyncedCtrl` (`rts/Lua/LuaUnsyncedCtrl.{h,cpp}`) | Unsynced-хэндлы; часть функций есть и в synced для совместимости, проверяйте `GetHandleSynced` | `Spring.SendLuaRulesMsg`, `Spring.SetConfigInt` |
| Константы/таблицы (`Engine`, `Platform`, `Game`, `CMD`, `GL`, ...) | `LuaConst*.{h,cpp}` | Зависит от контекста | `LuaConstEngine::PushEntries` |
| Определения (`UnitDefs`, `WeaponDefs`, `FeatureDefs`) | `LuaUnitDefs`, `LuaWeaponDefs`, `LuaFeatureDefs` | Прокси-таблицы через `ParamMap`/`DataElement` | `LuaWeaponDefs.cpp:430` |

Полный список таблиц и контекстов — в [../engine-internals/lua-bindings.md](../engine-internals/lua-bindings.md).

## 2. Пошаговая инструкция

### Шаг 1. Объявить C-функцию

В заголовке соответствующего класса (например `rts/Lua/LuaUnsyncedRead.h`):

```cpp
class LuaUnsyncedRead {
public:
    static bool PushEntries(lua_State* L);
    // ...
    static int GetExampleValue(lua_State* L); // новая функция
};
```

Подпись всегда `static int Func(lua_State* L)`; функция возвращает количество значений, оставленных на стеке Lua.

### Шаг 2. Зарегистрировать в `PushEntries`

В `.cpp` внутри `bool LuaUnsyncedRead::PushEntries(lua_State* L)` добавьте `REGISTER_LUA_CFUNC(...)`
(макрос из `rts/Lua/LuaUtils.h:372` — `LuaPushRawNamedCFunc(L, #func, func)`):

```cpp
REGISTER_LUA_CFUNC(GetExampleValue);
```

Для регистрации под другим именем используйте `REGISTER_NAMED_LUA_CFUNC("Name", func)`; для функции-члена
другого класса — `REGISTER_SCOPED_LUA_CFUNC(Class, func)`.

### Шаг 3. Реализовать функцию и doc-комментарий

```cpp
/***
 * Returns an example value.
 *
 * @function Spring.GetExampleValue
 *
 * @return number exampleValue Always 42.
 */
int LuaUnsyncedRead::GetExampleValue(lua_State* L) {
    lua_pushnumber(L, 42);
    return 1;
}
```

Doc-комментарий в формате `/*** @function Spring.Name ... */` (JSDoc-подобный) обязателен для публичного API:
его извлекает `lua-doc-extractor-rs` в `.github/workflows/check-lua.yml` и `doc/site/mise.toml`
([check-lua.yml:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml#L1) — `DOCUMENTED`).
Указывайте `@param`, `@return`, при необходимости `@see`, `@deprecated`.

### Шаг 4. Проверить контекст/безопасность/детерминизм

- Проверяйте аргументы: `luaL_checkint/number/bool/string`, `luaL_opt*`, для unitID/featureID/defID —
  `LuaUtils::GetUnit/GetFeature/GetUnitDef` (они проверяют существование и возвращают ошибку через `luaL_error`).
- Если функция доступна в synced-контексте, но должна работать только unsynced, добавьте проверку:

  ```cpp
  if (CLuaHandle::GetHandleSynced(L))
      return 0; // или luaL_error(L, "...");
  ```

- Для synced-изменений убедитесь, что вы вызываете детерминированные API и не используете unsynced-состояние/время/
  неупорядоченные контейнеры; при необходимости проверьте `FullCtrl`/`CtrlTeam` и вызовите `LUA_CALL_IN_CHECK`.
- Не позволяйте C++-исключениям выходить через границу Lua: обрабатывайте `std::exception`/`UnpackPacketException`
  и превращайте в `luaL_error`/лог. Для функций, возвращающих несколько значений, проверьте порядок и количество.
- Не используйте `lua_pushstring` без нуль-терминации для бинарных данных — используйте `lua_pushlstring`.

### Шаг 5. Добавить тесты и документацию

- Проверьте синтаксис Lua-обёрток/типов через `lua-language-server --check` (workflow `check-lua.yml`), если
  добавляете определения в `rts/Lua/library`/аннотации.
- Проверьте вызов из LuaUI/гаджета вручную или добавьте unit-тест Lua-функции, если для неё есть изолируемый
  C++-слой (см. [adding-tests.md](adding-tests.md)).
- Если функция меняет публичный контракт, отразите это в `doc/site/content/changelogs/`/документации и при
  необходимости в `Engine.FeatureSupport` (см. [backward-compatibility.md](backward-compatibility.md)).

## 3. Демонстрационный патч

См. [patches/example-add-lua-api.patch](patches/example-add-lua-api.patch) — иллюстративный unified diff для
`LuaUnsyncedRead.{h,cpp}`. **Патч не применялся к движку и не собирался** (`EXPERIMENTAL`); используйте его как
шаблон, а не как готовое изменение.

## 4. Типичные ошибки

| Ошибка | Последствие | Решение |
|---|---|---|
| Функция не появилась в Lua | Не добавлена в `PushEntries` / добавлена не в тот контекст (например, только в `LuaSyncedCtrl`, а вызывается из LuaUI) | Проверить `PushEntries` нужного класса/контекста и таблицу (`AddEntriesToTable(L, "Spring", ...)`) |
| Doc-extractor/`lua_check` падает | Некорректный doc-комментарий/аннотация | Следовать формату `/*** @function ... */`, проверить `mise run lua_check` в `doc/site` |
| Неверное число возвращаемых значений | Стек Lua повреждён/мусор в результатах | Вернуть точное количество значений; проверить `CheckStack` в логах |
| Desync после добавления функции | Функция читает/меняет unsynced-данные в synced-контексте или использует недетерминированный источник | Проверить `GetHandleSynced`, использовать `gsRNG`/synced-API, не читать время/ввод |
| Крэш при неверных аргументах | Нет проверок `luaL_check*`/`LuaUtils::Get*` | Добавить проверки; для несуществующих ID — `luaL_error` |
| Имя функции конфликтует | Дубль в `Spring`/таблице | Проверить существующие имена (см. `docs/lua-api`/inventory); выбрать уникальное имя |

## 5. Ограничения

- Публичный Lua API — долгосрочный контракт; не меняйте семантику/сигнатуры существующих функций без
  веской причины и согласования (см. `coding-agents/BACKWARDS_COMPATIBILITY.md` и
  [backward-compatibility.md](backward-compatibility.md)).
- В synced Lua многие глобальные функции удалены/заменены (см.
  [../engine-internals/lua-bindings.md](../engine-internals/lua-bindings.md)); добавление функции не делает её
  автоматически безопасной для synced-кода.
- Сборка/проверка примера патча не выполнялась (`EXPERIMENTAL`).

## Связанные материалы

- [../engine-internals/lua-bindings.md](../engine-internals/lua-bindings.md) — контексты Lua, `PushEntries`, права и synced/unsynced-разделение.
- [../lua/index.md](../lua/index.md) — практическое руководство по Lua для модов.
- [../lua-api/index.md](../lua-api/index.md) — справочник существующих функций Lua API.
- [adding-tests.md](adding-tests.md) — как добавить unit-тест для изолируемой части реализации.
- [backward-compatibility.md](backward-compatibility.md) — версионирование API и `Engine.FeatureSupport`.
- [adding-game-command.md](adding-game-command.md) — соседний механизм расширения: чат-команды.

## Следующий шаг

[Добавить чат-команду `/...` →](adding-game-command.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Lua/LuaUtils.h`, `LuaDefs.h`, `LuaHandleSynced.cpp`, `LuaUI.cpp`, `LuaMenu.cpp`, `LuaIntro.cpp`, `LuaUnsyncedRead.{h,cpp}`, `LuaSyncedCtrl.{h,cpp}`, `LuaUnsyncedCtrl.{h,cpp}`, `.github/workflows/check-lua.yml`, `doc/site/mise.toml`.

    Ключевые ссылки: [LuaUnsyncedRead.cpp:547](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L547), [LuaSyncedCtrl.cpp:1037](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1037), [LuaWeaponDefs.cpp:430](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaWeaponDefs.cpp#L430), [check-lua.yml:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml#L1).

    Статус: расположение API/контексты/макросы — `VERIFIED_SOURCE`; формат doc-комментариев и CI-проверка — `DOCUMENTED`; пример патча — `EXPERIMENTAL` (не применялся/не собирался).
