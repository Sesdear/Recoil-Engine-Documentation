# Стиль кода и правила разработки

Страница кратко фиксирует стиль C++/CMake/Lua и правила разработки Recoil Engine из `AGENTS.md`, `contributing.md`, `.editorconfig` и наблюдаемого кода. Она нужна разработчику движка перед первым патчем и как чек-лист перед PR.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Правила сообщества и политика ИИ — в [preparing-upstream.md](preparing-upstream.md).

## 1. Общие принципы

- **C++23**, 64-битные платформы (x86-64 и ARM64; CMake отклоняет другие архитектуры,
  `CMakeLists.txt:100`–`:118`) ([AGENTS.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AGENTS.md) — `DOCUMENTED`).
- **Минимальный дифф**: не рефакторьте несвязанный код, не добавляйте абстракции/зависимости без необходимости
  (`AGENTS.md`, `contributing.md` — `DOCUMENTED`).
- **GPL-заголовок** в начале каждого `.cpp`/`.h`: `/* This file is part of the Spring engine (GPL v2 or later), see
  LICENSE.html */` (`AGENTS.md` — `DOCUMENTED`; фактически во всех просмотренных файлах — `VERIFIED_SOURCE`).
- **Не добавляйте игровой дизайн** (BAR-специфику) в движок: Recoil — общий движок, игры приходят со своими
  модами (`contributing.md` — `DOCUMENTED`).
- **Совместимость**: см. [backward-compatibility.md](backward-compatibility.md) и
  `coding-agents/BACKWARDS_COMPATIBILITY.md`.

## 2. Форматирование

- **Отступы — табы** (`.editorconfig`: `indent_style = tab` для `*.cpp,*.h,*.lua`;
  [.editorconfig](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.editorconfig) — `VERIFIED_SOURCE`).
- **Фигурные скобки функций** — на новой строке; у `if/for/while/switch` — на той же строке; `else` на той же
  строке, что и закрывающая `}`; `case` с отступом внутри `switch` (`AGENTS.md` — `DOCUMENTED`).
- **Порядок `#include`**: соответствующий заголовок, затем системные/STL (`<...>`), библиотечные (`<...>`),
  проектные (`"..."`); пути включаются относительно `rts/` (`#include "System/float3.h"`).
- Имена: классы/структуры — `PascalCase`, публичные методы — `PascalCase`, поля/локальные — `camelCase`/`snake_case`
  (в коде встречаются оба варианта), константы — `UPPER_CASE`/`PascalCase`, макросы — `UPPER_CASE`; пространства имён
  в lowercase (`spring`, `agui`, `springversion`).
- Строки — `std::string`/`fmt`/`spring::format`; логирование — `LOG`, `LOG_L(L_*, ...)`, секции через
  `LOG_SECTION_*`/`LOG_REGISTER_SECTION_GLOBAL`; проверки — `assert(...)` (в отладочных/инвариантных местах) и
  исключения (`content_error`, `user_error`, `netcode::UnpackPacketException`, `spring::...`).
- Код C++ использует `nullptr`, `constexpr`, range-based for, `auto`, `std::scoped_lock`/`std::lock_guard`,
  `std::atomic`, `fmt::format` (примеры в `rts/**` — `VERIFIED_SOURCE`).

## 3. Специфические правила движка

### 3.1 Synced-код и детерминизм

- Всё, что влияет на состояние симуляции, должно быть детерминированным и одинаковым на всех клиентах.
  Используйте `gsRNG` (synced RNG), а не `guRNG`/`std::random_device`/`rand()`; не используйте время/wall-clock,
  адреса/`typeid`, неупорядоченные контейнеры в synced-итерациях, несинхронизированные внешние данные.
- Секции synced-кода оборачивайте `ENTER_SYNCED_CODE()`/`LEAVE_SYNCED_CODE()` (как в `CGame::Load`,
  `CGame::SimFrame`, `SimFrame`-вызовах); для synced-полей используйте `SyncedPrimitive`/`SyncedFloat`/
  `SyncedFloat3`/`gs->frameNum` и т.п. — см. [modifying-simulation.md](modifying-simulation.md).
- Не используйте `double`/`long double` и математические функции вне streflop в synced-коде; проверяйте FPU
  (`good_fpu_control_registers`) и `SYNCCHECK`/`SYNCTEST` (см. [../networking/desync.md](../networking/desync.md)).
- Пометки в комментариях о проблемных/недоделанных местах — не руководство к действию без анализа; многие
  экспериментальные пути (`LoadingMT`, `glThreadSupport`, `StartSkip`) помечены как нестабильные.

### 3.2 Потоки и память

- Не вызывайте Lua/GL из рабочих потоков; для параллельных циклов используйте `for_mt`/`for_mt_chunk`/
  `ThreadPool::Enqueue` и соблюдайте правила из [../multithreading/index.md](../multithreading/index.md).
- Не создавайте `new` для объектов, для которых есть пул (`MAX_UNITS`/`MAX_FEATURES`/`MAX_PROJECTILES`/
  `WeaponMemPool`); при добавлении класса в пул учитывайте `LargestDerivedFromCUnit`/`static_assert` размеров.
- Не добавляйте `std::*`-глобальные объекты, требующие сложной инициализации/порядка разрушения, без необходимости;
  в коде движка широко используются статические `extern`-синглтоны/менеджеры (`unitHandler`, `eventHandler`,
  `configHandler`, `globalRendering`, `sound`, `pathManager`, ...).

### 3.3 Lua API

- Функции Lua следуют C-соглашению `int Func(lua_State* L)`; проверяйте аргументы `luaL_check*`/`luaL_opt*`,
  возвращайте число значений на стеке, не позволяйте C++-исключениям пересекать Lua-границу.
- Doc-комментарии `/*** @function Spring.X ... */` обязательны для публичного API: их парсит
  `lua-doc-extractor` в CI (`.github/workflows/check-lua.yml`).
- Регистрируйте функцию в правильном контексте (synced/unsynced/UI/Menu/Intro) и в правильной таблице
  (`Spring`, `Engine`, `Script`, ...); для synced-функций проверяйте права/контекст (`LUA_CALL_IN_CHECK`,
  `FullCtrl`, `GetHandleSynced`).
- Удалённые/небезопасные глобалы в synced Lua не возвращайте без крайней необходимости; изменения API — через
  новые функции/поля и `Engine.FeatureSupport` (см. [backward-compatibility.md](backward-compatibility.md)).

### 3.4 Конфиги и определения

- Config-переменные объявляйте через `CONFIG(type, Name)` с `.defaultValue(...)`, `.minimumValue/.maximumValue`,
  `.description(...)`, при необходимости `.safemodeValue/.headlessValue/.dedicatedValue/.readOnly/.deprecated`;
  читайте через `configHandler->Get*` (не парсьте строки вручную); для live-reload — `NotifyOnChange`/`ConfigNotify`.
- Определения `WeaponDef` используют `WEAPONTAG`/`DEFTAG` (`rts/Sim/Weapons/WeaponDef.cpp`), а `UnitDef`/
  `FeatureDef`/`MoveDef` в этом дереве читают `LuaTable` вручную (`Get*`) — не предполагайте, что `DEFTAG` уже
  применён ко всем типам (см. [adding-definition-tag.md](adding-definition-tag.md)).

### 3.5 CMake и тесты

- Опции CMake документируйте в `CMakeLists.txt`; новые файлы добавляйте в соответствующий `CMakeLists.txt`
  (`rts/System/CMakeLists.txt`, `rts/Sim/CMakeLists.txt`, `rts/Game/CMakeLists.txt`, `test/CMakeLists.txt` и т.д.).
- Отступы в CMake — табы (`.cmakelintrc`/AGENTS.md соглашение). Не добавляйте новый внешний код без необходимости
  (предпочтительно использовать существующие в `rts/lib/` библиотеки).
- Для C++ изменений добавляйте/обновляйте тесты в `test/engine/**` или `test/other/**`, если это возможно;
  для Lua — тестовый widget/сценарий или ручной сценарий с описанием (см. [adding-tests.md](adding-tests.md)).

## 4. Что проверить перед PR

1. Код компилируется (нужные цели), нет новых предупреждений (если проект собирается с `-Werror`/предупреждениями —
   следуйте принятому уровню).
2. Пройдены релевантные unit-тесты (`ctest`), для симуляции — `synctest`/`streflop-float-test` (если возможно).
3. Обновлены doc-комментарии Lua/сайт при изменении API; соблюдён `Engine.FeatureSupport`.
4. Нет секретов/паролей/отладочных файлов, нет несвязанного рефакторинга.
5. Описан ручной сценарий проверки; раскрыто использование AI по `AI_POLICY.md` (см. [preparing-upstream.md](preparing-upstream.md)).

## 5. Ограничения

- `contributing.md` прямо указывает, что «настоящих тестов не так много», и для изменений Lua/движка часто
  требуется ручная проверка; автоматические тесты приветствуются, но не всегда просты (`DOCUMENTED`).
- Стиль в проекте не полностью единообразен (разные соглашения об именах полей, `snake_case`/`camelCase`), поэтому
  следуйте локальному стилю файла/подсистемы (`VERIFIED_SOURCE`).
- В этом разделе документации сборка/линт не запускались; описание стиля — компиляция требований из `AGENTS.md`,
  `.editorconfig` и наблюдаемого кода (`VERIFIED_SOURCE`/`DOCUMENTED`).

## 6. Типичные ошибки

| Ошибка | Где проявляется | Как исправить |
|---|---|---|
| Пробелы вместо табов в C++/CMake | Расхождение с `.editorconfig`, шум в диффе | Используйте табы; проверьте настройки редактора по `.editorconfig` |
| Пропущен GPL-заголовок в новом файле | Нарушение лицензионного соглашения проекта | Добавьте `/* This file is part of the Spring engine (GPL v2 or later), see LICENSE.html */` |
| Неверный порядок `#include`/абсолютные пути | Ломает локальный стиль и изоляцию заголовков | Соответствующий заголовок → системные/библиотечные → проектные; пути относительно `rts/` |
| `guRNG`/время/`unordered_map` в synced-коде | Потенциальный desync | `gsRNG`, `gs->frameNum`, `std::vector` + детерминированная сортировка |
| Вызов Lua/GL из рабочего потока | Падение/гонка/повреждение GL-контекста | Только главный поток или предусмотренные блокировки (`CLoadLock`, `CModelsLock`) |
| `new` для объектов, у которых есть пул | Лишние аллокации/отклонение от архитектуры памяти | Используйте `UnitMemPool`/`FeatureMemPool`/`ProjMemPool`/`WeaponMemPool` |
| Публичная Lua-функция без doc-комментария `/*** @function ... */` | Падает/ругается `lua-doc-extractor` в CI | Добавьте doc-комментарий и проверьте `check-lua` |
| Изменение существующего Lua API без плана совместимости | Ломает моды | Аддитивное изменение + `Engine.FeatureSupport`/`Script.IsEngineMinVersion`, см. [backward-compatibility.md](backward-compatibility.md) |

## 7. Связанные материалы

- [build-and-test.md](build-and-test.md) — сборка и проверки, включая линтеры/CI.
- [modifying-simulation.md](modifying-simulation.md) — детерминизм и synced-правила.
- [adding-definition-tag.md](adding-definition-tag.md) — `DEFTAG`/ручной разбор определений.
- [backward-compatibility.md](backward-compatibility.md) — совместимость API и тегов.
- [preparing-upstream.md](preparing-upstream.md) — политика ИИ и оформление PR.
- [../engine-internals/index.md](../engine-internals/index.md) — архитектурные контракты движка.

## Следующий шаг

[Подготовить изменение к отправке в upstream →](preparing-upstream.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `AGENTS.md` (корень движка), `contributing.md`, `.editorconfig`, `coding-agents/BACKWARDS_COMPATIBILITY.md`, `AI_POLICY.md`, фактический код `rts/**`; [AGENTS.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AGENTS.md) и [.editorconfig](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.editorconfig) — `DOCUMENTED`/`VERIFIED_SOURCE`.

    Статус: требования из `AGENTS.md`/`.editorconfig` — `DOCUMENTED`, примеры из кода — `VERIFIED_SOURCE`; сборка/линт не запускались.
