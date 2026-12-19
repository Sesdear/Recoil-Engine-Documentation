# Diagrams

Исходники ключевых Mermaid-диаграмм, используемых в документации. Страницы
сайта содержат диаграммы inline (Mermaid); этот каталог хранит отдельные
`.mmd`-файлы для повторного использования/экспорта.

| Файл | Назначение | Связанные страницы |
|---|---|---|
| `architecture-overview.mmd` | Обзор подсистем Recoil Engine | `docs/introduction/architecture-overview.md`, `docs/engine-internals/index.md` |
| `lua-contexts.mmd` | Контексты Lua и связи synced/unsynced | `docs/lua/contexts-overview.md` |
| `game-loop.mmd` | Основной цикл приложения и симуляции | `docs/engine-internals/game-loop.md` |
| `network-architecture.mmd` | Сетевая топология и sync checks | `docs/multiplayer/architecture.md`, `docs/networking/index.md` |
| `s3o-pipeline.mmd` | Загрузка и подготовка S3O-модели | `docs/models/s3o-spec.md`, `docs/models/index.md` |

Диаграммы не являются самостоятельным источником истины: технические детали
сверяются с исходниками pinned commit, указанными на соответствующих страницах.
