# Демонстрационные патчи (не применены)

В этом каталоге лежат иллюстративные unified diff-патчи для руководств раздела [Разработка движка](../index.md). Они показывают, как выглядит изменение движка в коде, но **не являются готовыми исправлениями** и требуют адаптации под ваш checkout.

> **Важно:** файлы в этом каталоге — иллюстративные unified diff-патчи для документации. Они **не применялись** к
> исходникам движка в `/tmp/opencode/RecoilEngine` и **не проверялись сборкой/компилятором**. Контекст строк взят
> из pinned-коммита `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, но номера строк/контекст могут отличаться в вашем
> checkout; перед реальным использованием адаптируйте патч и выполните сборку/тесты.

## Что демонстрирует каждый патч

| Файл | Демонстрирует | Основная страница |
|---|---|---|
| [example-add-lua-api.patch](example-add-lua-api.patch) | Добавление `Spring.GetExampleValue()` в `LuaUnsyncedRead` с doc-комментарием и регистрацией | [../adding-lua-api.md](../adding-lua-api.md) |
| [example-add-config-variable.patch](example-add-config-variable.patch) | Объявление `CONFIG(bool, EnableExampleFeature)` и чтение в `SpringApp::Init` | [../adding-config-variable.md](../adding-config-variable.md) |
| [example-add-game-command.patch](example-add-game-command.patch) | Synced-команда `/Example` через `ISyncedActionExecutor` и `AllocActionExecutor` | [../adding-game-command.md](../adding-game-command.md) |
| [example-add-definition-tag.patch](example-add-definition-tag.patch) | `WEAPONTAG` для нового поля `WeaponDef` + экспорт в `LuaWeaponDefs` | [../adding-definition-tag.md](../adding-definition-tag.md) |

Все патчи имеют статус **`EXPERIMENTAL`** (не применены/не собраны). Синтаксическая применимость проверена
`patch -p1 --dry-run` на временных копиях файлов pinned-коммита; сборка/компиляция не выполнялись. Для реального
вклада в upstream следуйте [../preparing-upstream.md](../preparing-upstream.md) и `AI_POLICY.md`.

## Как использовать патч как шаблон

1. **Прочитайте страницу-руководство** из таблицы выше и соответствующий патч целиком: в нём видны включаемые заголовки, точка регистрации и контекст.
2. **Проверьте применимость на копии** (не на рабочем дереве движка):
   ```bash
   cd /path/to/RecoilEngine
   git apply --check /path/to/docs/engine-development/patches/example-add-lua-api.patch 2>/dev/null || \
       patch -p1 --dry-run < /path/to/example-add-lua-api.patch
   ```
   Если контекст не совпал — адаптируйте фрагмент вручную по соседним строкам.
3. **Перенесите изменение в актуальный код** выбранным способом (ручное редактирование или `git apply` с предварительным просмотром diff), соблюдая стиль файла.
4. **Соберите и проверьте** по [../build-and-test.md](../build-and-test.md): нужные цели, `ctest`, а для симуляции — `synctest`/`streflop-float-test`; для Lua API — `check-lua`.

## Типичные ошибки

| Ошибка | Причина | Решение |
|---|---|---|
| `patch` не применяется | Контекст строк/номера строк в вашем checkout отличаются от pinned commit | Сверьте diff вручную и перенесите изменение по смыслу; не применяйте патч вслепую |
| Код после патча не компилируется | Забыты включаемые заголовки или зависимости (`ILog.h`, `PlayerHandler`, ...), либо это демо-шаблон | Проверьте includes и объявления по соседнему коду; соберите целевую цель |
| Изменение «работает» только у вас | Патч не проверялся сборкой и запуском; нет тестов/ручного сценария | Соберите движок, выполните unit-тесты и релевантный ручной сценарий, опишите проверки в PR |
| Демо-код попал в upstream как есть | `EnableExampleFeature`/`/Example` — иллюстрации без игрового смысла | Реализуйте реальную функциональность и обоснуйте её в issue/PR |

## Связанные материалы

- [../index.md](../index.md) — входная страница раздела «Разработка движка».
- [../adding-lua-api.md](../adding-lua-api.md), [../adding-config-variable.md](../adding-config-variable.md), [../adding-game-command.md](../adding-game-command.md), [../adding-definition-tag.md](../adding-definition-tag.md).
- [../build-and-test.md](../build-and-test.md), [../preparing-upstream.md](../preparing-upstream.md).

## Следующий шаг

[Открыть руководство по добавлению Lua API →](../adding-lua-api.md)

??? info "Источники и проверка достоверности"
    Патчи подготовлены по исходникам движка на pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`): `rts/Lua/LuaUnsyncedRead.{h,cpp}`, `rts/System/SpringApp.cpp`, `rts/Game/SyncedGameCommands.cpp`, `rts/Sim/Weapons/WeaponDef.{h,cpp}`, `rts/Lua/LuaWeaponDefs.cpp`.

    Статус патчей: `EXPERIMENTAL` — не применялись к движку, не собирались; синтаксическая применимость проверялась `patch -p1 --dry-run` на временных копиях файлов pinned-коммита. Политика вклада — `AI_POLICY.md` (`DOCUMENTED`).
