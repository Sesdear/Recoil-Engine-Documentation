# Desync в мультиплеере

Симптомы: сервер/клиенты сообщают о расхождении sync checksum, игроки
выходят из синхронизации, реплей расходится. Страница даёт быстрый чек-лист
для Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`); подробная теория и инструменты
— в [../networking/desync.md](../networking/desync.md) и
[../debugging/desync-debugging.md](../debugging/desync-debugging.md). В этом
окружении многоклиентские запуски не выполнялись (`PARTIAL`).

## Быстрый чек-лист

1. **Одинаковая версия:** `--sync-version` у всех должен совпадать; в
   2026.11.11 это `SpringVersion::GetSync()`. Разные сборки/архитектуры/флаги
   компилятора могут дать desync (CMake предупреждает о кастомных флагах).
2. **Одинаковый контент:** игра, зависимости, карта, `modrules`, `modoptions`,
   start script. Проверьте checksums (`--calc-checksum`) и что у всех нет
   лишних архивов/подмен в data-dir. `ArchiveScanner::CheckArchive` сверяет
   SHA-512 архива с сервером при подключении.
3. **Одинаковая sync-версия Lua/данных:** синхронизируемые defs/скрипты
   должны быть в архивах, а не в локальных файлах; `VFS.RAW` недоступен
   synced-коду.
4. **Проверьте Lua-гаджеты/виджеты:** многие desync возникают из-за
   несинхронизированных действий:
   - чтение wall-clock/мыши/камеры/файлов в synced-логике;
   - зависимость от порядка `pairs` по таблицам с недетерминированным
     порядком (сортируйте ключи/используйте массивы);
   - `math.random` вне synced-реализации (в synced `math.random` заменён на
     `SyncedRandom`, но не используйте другие источники случайности);
   - виджеты/unsynced-код, отдающие приказы в симуляцию в зависимости от
     wall-clock (пример из `test/synctest/README.md`: виджеты, отдающие
     приказы, ломают детерминизм; для тестов LuaUI отключают);
   - `SendToUnsynced` — только synced→unsynced; обратное влияние на
     симуляцию через `Spring.SendLuaRulesMsg`/приказы должно быть детерминированным.
5. **Проверьте исправления 2025–2026:**
   - 2025.04: исправлен desync от unsynced Lua-запросов путей;
   - 2025.01: отсутствующие модели теперь фатальны при загрузке, чтобы не
     допускать desync;
   - 2026.09: исправлена гонка QTPFS (внешние запросы во внешнем реестре до
     sync-safe переноса), исправлены path cleanup и др.
     ([`changelog-2025-01-6.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L5-L9),
     [`changelog-2025-04.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L205-L207),
     [`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L150-L160)).
6. **Платформы/FP:** x86-64 vs arm64, SIMD/streflop; проверяйте
   `tools/sync-test` и `test/synctest` в вашей сборке.

## Инструменты

- `Spring.GetPrevFrameSyncChecksum()` (unsynced; строка, только при
  `Platform.hasSyncChecksums` = true) — сравнение checksum кадров.
- `DumpGameStateOnDesync` (default true) — дампы `ClientGameState-...txt` /
  `ServerGameState-...txt` при desync (`DumpState`).
- `/DumpState`, `/fakedesync` (cheat/synced; для тестирования) — см.
  [../debugging/desync-debugging.md](../debugging/desync-debugging.md).
- `SYNCCHECK` (включён по умолчанию, обязателен для онлайн-игры);
  `SYNC_HISTORY` обеспечивает историю checksum в `CSyncChecker`.

## Порядок действий

1. Соберите `--sync-version`, checksums, `infolog.txt` всех участников,
   список архивов и настроек.
2. Воспроизведите с минимальным набором гаджетов/виджетов; отключайте
   подозрительные (особенно те, что отдают приказы из unsynced).
3. Сравните дампы состояния/checksum на кадрах до и после расхождения.
4. Проверьте synced-Lua на детерминизм, затем ищите C++/SIMD/потоки.
5. Проверьте исправление повторными прогонами и synctest.

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Desync у части игроков | Разные версии/архивы/`modrules`/`modoptions`/start script | Сравните `--sync-version` и checksums; выровняйте контент |
| Desync только в мультиплеере, не в одиночке | Несинхронизированные действия Lua (время, random, порядок `pairs`, приказы из виджетов) | Проверьте synced-код и виджеты; см. [../debugging/desync-debugging.md](../debugging/desync-debugging.md) |
| `GetPrevFrameSyncChecksum()` возвращает dummy/пустое | `Platform.hasSyncChecksums == false` или кадров ещё не было | Проверьте `Platform.hasSyncChecksums`; читайте как строку |
| `/DumpState` не работает | Не включены cheats (или вызвано не из unsynced) | Включите cheats/запросите у сервера |
| Разные результаты на x86-64 и arm64 | FP/SIMD/streflop или кастомные флаги | Используйте `tools/sync-test`/`test/synctest`; не меняйте FP-флаги |
| Реплей другой версии открывается с ошибкой/desync | Реплей привязан к версии движка/контенту | Используйте нужную версию; `DisableDemoVersionCheck` не для мультиплеера |
| Отсутствующая модель/файл у одного клиента | С 2025.01 отсутствие модели — ошибка загрузки | Убедитесь, что контент одинаков и полон у всех |

??? note "Внутреннее устройство движка (C++)"
    - Sync checksum и история: `rts/System/Sync/SyncChecker.*`,
      `DumpState.cpp`, `rts/Net/GameServer.cpp`.
    - `Spring.GetPrevFrameSyncChecksum()` и `Platform.hasSyncChecksums`:
      `rts/Lua/LuaUnsyncedRead.cpp`, `rts/Lua/LuaConstPlatform.cpp`.
    - Проверка архива: `rts/System/FileSystem/ArchiveScanner.cpp`
      (`CheckArchive`, SHA-512).
    - Синхронные тесты: `test/synctest/README.md`, `tools/sync-test/`.

## Ограничения

- Многоклиентские запуски и дампы в этом окружении не выполнялись
  (`PARTIAL`); конкретный виновник desync определяется только на вашей
  конфигурации.
- `Spring.GetPrevFrameSyncChecksum()` возвращает строку; не преобразуйте её
  в число (потеря точности 24-битной мантиссой).

## Связанные разделы

- [../networking/desync.md](../networking/desync.md)
- [../debugging/desync-debugging.md](../debugging/desync-debugging.md)
- [../multiplayer/index.md](../multiplayer/index.md),
  [../multiplayer/replays.md](../multiplayer/replays.md)
- [../performance/techniques-simd-ecs-dod.md](../performance/techniques-simd-ecs-dod.md)

??? info "Источники и проверка достоверности"
    - `rts/System/Sync/SyncChecker.*`, `DumpState.cpp`, `rts/Net/GameServer.cpp`,
      `rts/Lua/LuaUnsyncedRead.cpp`, `test/synctest/README.md`,
      `doc/site/content/articles/netcode-overview.markdown`,
      `doc/site/content/changelogs/changelog-2025-01-6.markdown`,
      `changelog-2025-04.markdown`, `changelog-2026-09.markdown`.
    - Механизм и команды подтверждены по pinned-исходникам (`VERIFIED_SOURCE`);
      многоклиентские проверки — `PARTIAL`.

## Следующий шаг

Для подробной методики дампов, истории и SyncDebugger переходите к
[../debugging/desync-debugging.md](../debugging/desync-debugging.md).
