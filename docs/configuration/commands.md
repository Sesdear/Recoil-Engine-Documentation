<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Команды движка (synced и unsynced)

Данные получены запуском официального бинарника 2026.11.11: `spring --list-synced-commands` и `spring --list-unsynced-commands`. Synced-команд: **20**, unsynced-команд: **195**.

| Набор | Описание | Страница |
|---|---|---|
| Synced commands | Выполняются в симуляции (требуют синхронизации/соответствующих прав) | [commands-synced.md](commands-synced.md) |
| Unsynced commands | Клиентские/чатовые команды UI и управления | [commands-unsynced.md](commands-unsynced.md) |

В исходниках команды регистрируются через `SyncedActionExecutor`/`UnsyncedActionExecutor` (`rts/Game/SyncedGameCommands.cpp`, `UnsyncedGameCommands.cpp`). См. [Разработка движка → добавление команд](../engine-development/adding-game-command.md).

## Связанные материалы

- [Конфигурация: общая модель](index.md)
- [Synced и unsynced](../lua/synced-vs-unsynced.md)
- [Отладка и логирование](../debugging/index.md)
