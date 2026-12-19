<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Call-outs (вызовы движка из Lua)

**Call-out** — функция движка, которую вызывает Lua-код (в противоположность **call-in**, который вызывает движок). В Recoil Engine большинство call-out'ов сгруппированы в таблицы `Spring`, `VFS`, `gl`, `RmlUi`, `Script`, `Encoding`, `math` и др. Ниже — навигация по категориям и отдельная страница для глобальных функций, не входящих в таблицы.

| Раздел | Описание |
|---|---|
| [Synced Read API](../synced-read/index.md) | Функции чтения синхронизированного состояния (LuaRules/Gaia synced, а также доступные в других контекстах через общие модули). |
| [Synced Control API](../synced-control/index.md) | Функции изменения синхронизированного состояния симуляции. |
| [Unsynced Read API](../unsynced-read/index.md) | Функции чтения несинхронизированного/клиентского состояния. |
| [Unsynced Control API](../unsynced-control/index.md) | Функции управления клиентской частью: звук, ввод, UI, конфигурация. |
| [Пространства имён](../namespaces/index.md) | `Spring.MoveCtrl`, `Spring.UnitScript`, `Spring.UnitRendering`, `VFS`, `gl`, `RmlUi`, `Script`, `Encoding`, `math`, `debug`, ... |
| [Глобальные call-outs](globals.md) | `CallAsTeam`, `SendToUnsynced` и другие функции глобального пространства имён. |
| [Алфавитный указатель API](../api-index/index.md) | Все функции по алфавиту. |

## Глобальные функции

Список: [3 глобальных функций](globals.md).

| Функция | Контексты |
|---|---|
| [`CallAsTeam`](globals.md#fn-callasteam) | LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced) |
| [`CallAsTeam`](globals.md#fn-callasteam-2) | LuaGaia (synced), LuaGaia (unsynced), LuaRules (synced), LuaRules (unsynced) |
| [`SendToUnsynced`](globals.md#fn-sendtounsynced) | LuaGaia (synced), LuaRules (synced) |

Примечание: в исходных doc-комментариях `CallAsTeam` и `SendToUnsynced` подписаны как `Spring.CallAsTeam` / `SyncedCallins.SendToUnsynced`, однако фактическая регистрация в `CSyncedLuaHandle::Init` / `CUnsyncedLuaHandle::Init` добавляет их в глобальную таблицу (`_G`). См. [Lua API: контексты и расхождения](../../lua/sandboxing-security.md).

## Связанные материалы

- [Курс Lua и контексты выполнения](../../lua/index.md)
- [Synced и unsynced](../../lua/synced-vs-unsynced.md)
- [Gadgets](../../gadgets/index.md) · [Widgets](../../widgets/index.md)
