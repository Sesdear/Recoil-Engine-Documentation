# Agent 26–28/38: Multiplayer, сеть, внутренности C++, потоки, память, разработка

**Статус:** completed (2026-12-19)

## Созданные файлы

- `docs/multiplayer/**` (8), `docs/networking/**` (2),
  `docs/engine-internals/**` (19), `docs/multithreading/**` (3),
  `docs/memory-management/**` (5), `docs/engine-development/**` (16).
- Демонстрационные патчи `docs/engine-development/patches/*.patch` (4,
  `EXPERIMENTAL`).

## Проверки

- Собственный проверщик по 51 `.md` зоны: 1557 ссылок, 1307 pinned-ссылок;
  файлы/строки существуют в pinned-клоне; 0 проблем.
- `python3 scripts/check_docs.py` в зонах — 0 ошибок и предупреждений.
- Патчи проверены `patch -p1 --dry-run` на временных копиях файлов pinned
  коммита (сборка не выполнялась).

## Ключевые уточнения

- `handlepanic` в Lua-биндингах бросает `content_error`, а не вызывает `exit`.
- Уточнены потоки `STARTPLAYING`/готовности, `allowSpecJoin` (строка 282),
  диапазоны строк в `Game.cpp`/`GameServer.cpp`/`IGameCommands.h`.

## Ограничения

- Патчи не собирались и не применялись к движку (`EXPERIMENTAL`).
- Сборка движка, `ctest`, `synctest` и сетевые матчи не выполнялись.
