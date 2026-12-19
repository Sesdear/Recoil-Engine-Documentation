# Демонстрационные патчи (не применены)

> **Важно:** файлы в этом каталоге — иллюстративные unified diff-патчи для документации. Они **не применялись** к
> исходникам движка в `/tmp/opencode/RecoilEngine` и **не проверялись сборкой/компилятором**. Контекст строк взят
> из pinned-коммита `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, но номера строк/контекст могут отличаться в вашем
> checkout; перед реальным использованием адаптируйте патч и выполните сборку/тесты.

| Файл | Демонстрирует | Основная страница |
|---|---|---|
| [example-add-lua-api.patch](example-add-lua-api.patch) | Добавление `Spring.GetExampleValue()` в `LuaUnsyncedRead` с doc-комментарием и регистрацией | [../adding-lua-api.md](../adding-lua-api.md) |
| [example-add-config-variable.patch](example-add-config-variable.patch) | Объявление `CONFIG(bool, EnableExampleFeature)` и чтение в `SpringApp::Init` | [../adding-config-variable.md](../adding-config-variable.md) |
| [example-add-game-command.patch](example-add-game-command.patch) | Synced-команда `/Example` через `ISyncedActionExecutor` и `AllocActionExecutor` | [../adding-game-command.md](../adding-game-command.md) |
| [example-add-definition-tag.patch](example-add-definition-tag.patch) | `WEAPONTAG` для нового поля `WeaponDef` + экспорт в `LuaWeaponDefs` | [../adding-definition-tag.md](../adding-definition-tag.md) |

Все патчи имеют статус **`EXPERIMENTAL`** (не применены/не собраны). Синтаксическая применимость проверена
`patch -p1 --dry-run` на временных копиях файлов pinned-коммита; сборка/компиляция не выполнялись. Для реального
вклада в upstream следуйте [../preparing-upstream.md](../preparing-upstream.md) и `AI_POLICY.md`.
