# Экспериментальные функции и известные дефекты

Экспериментальными считаются возможности, которые сам движок/документация
помечает как experimental/unsafe/нестабильные, а также известные дефекты
pinned-версии **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Статус `EXPERIMENTAL` означает,
что поведение/API может измениться без обратной совместимости; проверяйте на
своей игре и делайте резервные копии.

## Настройки с явной пометкой experimental

| Настройка/функция | Где | Статус | Примечание |
|---|---|---|---|
| `LoadingMT` (загрузка в отдельном потоке) | `springsettings.cfg` / `rts/Game/LoadScreen.cpp` | `EXPERIMENTAL` | Может приводить к deadlock/crash; в changelog есть исправления `memory corruption with LoadingMT=1` и `crash while reloading with LoadingMT=1`. Для стабильности — `LoadingMT=0` |
| `AllowColorFonts` | `springsettings.cfg`, default `false` | `EXPERIMENTAL` | Описание в коде: `Allow working with colored fonts (experimental)`; включает цветные шрифты (эмодзи). См. [`glFont.cpp:34`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Fonts/glFont.cpp#L34) |
| `s3ocompat` (glTF/GLB и Assimp-модели) | метаданные/`extras` модели | `EXPERIMENTAL` | В 2025.06: «This is experimental and probably very bugged»; в 2026.09 для GLTF/GLB с `s3ocompat = true` изменены оси анимаций (Y/Z swapped). Проверяйте модели |
| `AllowDeferredMapRendering`/`AllowCombinedMapRendering` и deferred-путь рендера карты | `springsettings.cfg` | `EXPERIMENTAL` | `AllowCombinedMapRendering` (PR 3326/3322) имеет trade-offs: пиксели внутренностей карты без MSAA и т.д.; может меняться. См. [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md) |
| VRAM/Tracy GPU-зоны и GL-query профайлер | debug/release с Tracy | `EXPERIMENTAL`/`PARTIAL` | Требуют GL 3.3/ARB_timer_query; интерфейс/имена метрик могут меняться (PR-заметки 3576) |
| `SceneTarget` (`direct`/`hdr`), `DisplayTransform`, `DisplayExposureEV`, `DisplayDither` и др. | PR 3764, рендер | `EXPERIMENTAL` | Новый display-пайплайн в PR-заметках pinned commit; не входит в стабильный публичный API |
| `forcedMapGravityStrength` | `modrules.lua` (`system`) | `PARTIAL` | Добавлен в 2026.09; проверяйте влияние на симуляцию/баланс |
| `NanoParticlesGL4` и связанные настройки | рендер/`springsettings.cfg` | `PARTIAL` | Новые нативные GL4 nano-частицы (2026.09); требуют GL4, возможны отличия от Lua-реализации |
| `--background-window` | CLI | `PARTIAL` | Отдельный режим фонового окна (PR 3708); не проверялся в этом окружении |

## Известные дефекты pinned-версии 2026.11.11

- **`--list-ceg-classes` падает с segfault.** `VERIFIED_RUNTIME`: при запуске
  официального Linux-бинарника 2026.11.11 команда завершается с кодом 139,
  stdout пуст, файл `inventory/runtime/ceg-classes.json` имеет размер 0 байт.
  Не используйте команду; список CEG-классов получайте из контента игры/
  документации движка.
- **Неполный `demotool`:** таргет не собирается по умолчанию
  (`EXCLUDE_FROM_ALL`); часть `NETMSG` не реализована (комментарий в
  `tools/DemoTool/DemoTool.cpp`) — возможны пропуски при разборе сложных
  реплеев (`PARTIAL`).
- **Старый `tools/benchmark/*`:** использует флаги `--benchmark`/
  `--benchmarkstart`, отсутствующие в `--help` 2026.11.11 — скрипты
  несовместимы без переписывания (`PARTIAL`).
- **`spring-headless` без start script/save/demo** завершается с сообщением о
  невозможности интерактивного режима — это ожидаемое поведение, не дефект.
- **`LuaRules` log section:** комментарий в `gadgets.lua` отмечает, что
  секция `"LuaRules"` нигде не зарегистрирована — секция логирования
  `LuaRules` может не работать как `LogSections`-фильтр (`PARTIAL`).

## Нестабильные/несовместимые места по версиям

- **Протокол сети** менялся (2025.04 `NETMSG_MAPDRAW` ID 32) — смешивать
  клиенты разных версий нельзя.
- **Шейдерный интерфейс** (uniform location 5 `uvec3` с 2025.04, TRS-трансформы
  с 2025.06, `ModelsVBO` 80 байт с 2026.09) — кастомные GL4-шейдеры требуют
  обновления при переходе между версиями.
- **Формат/загрузка LuaGaia** изменились в 2026.09 (`VFS.GAME .. VFS.MAP`) —
  возможны конфликты между `LuaGaia` игры и карты.
- **Sandbox Lua** менялся в 2026.06 и 2026.07 (unsynced LuaRules/LuaGaia
  получили `io`/`os`/`debug`) — проверяйте игры, полагавшиеся на прежние
  ограничения.
- **`SYNC_HISTORY`** принудительно включён в CMake — расход памяти на историю
  checksum; отключать не следует для онлайн-игры.

## Как безопасно пробовать экспериментальное

1. Используйте отдельный `--isolation --isolation-dir` и `--write-dir`, чтобы
   не затронуть рабочую конфигурацию/кэш.
2. Сохраняйте резервные копии конфигов/архивов.
3. Для сетевой игры настройки должны быть одинаковыми у всех участников;
   экспериментальные функции могут ломать sync/реплеи.
4. Проверяйте `infolog.txt` на `ERROR`/`WARN` и сравнивайте поведение с
   отключённой функцией.
5. Для функций из `doc/pr-changelogs/` учитывайте, что они не имеют
   отдельного релизного статуса и могут быть изменены в следующем коммите.

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Случайные зависания/падения/порча памяти при загрузке | Включён `LoadingMT=1` | Установите `LoadingMT=0` |
| Модель glTF/GLB с `s3ocompat=true` анимируется не по осям | В 2026.09 изменена ориентация анимаций (Y/Z swapped) | Проверьте `s3ocompat=false` или поправьте анимации |
| Цветные шрифты/эмодзи не работают | `AllowColorFonts` по умолчанию `false` и помечен experimental | Включайте осознанно; проверяйте рендер |
| После включения `AllowCombinedMapRendering` странные пиксели/без MSAA | Экспериментальный deferred-путь с trade-offs | Сравните с отключённой настройкой; не используйте в ответственных матчах без проверки |
| `--list-ceg-classes` падает (exit 139) | Известный дефект бинарника 2026.11.11 | Не используйте команду |
| `spring-headless` без аргументов завершается с сообщением | Ожидаемое поведение: нет интерактивного меню | Передайте start script/save/demo |
| Логи `LogSections=LuaRules` не фильтруют | Секция `LuaRules` не зарегистрирована | Используйте реальные имена секций из `<Log Sections>` |
| `tools/benchmark/*` не запускаются | Флаги `--benchmark`/`--benchmarkstart` отсутствуют | Не используйте как есть; применяйте `/debug`/Tracy |
| Desync/разные результаты у игроков с разными сборками | Несовместимые версии/флаги/шейдеры | Держите одинаковую версию и настройки у всех |

## Связанные разделы

- [index.md](index.md), [engine-limitations.md](engine-limitations.md),
  [unsupported-features.md](unsupported-features.md)
- [../configuration/engine-config.md](../configuration/engine-config.md)
- [../debugging/cpp-crash.md](../debugging/cpp-crash.md)
- [../migration/from-spring.md](../migration/from-spring.md)

??? info "Источники и проверка достоверности"
    - `rts/Rendering/Fonts/glFont.cpp`, `rts/Game/LoadScreen.cpp`,
      `rts/Rendering/Models/GLTFParser.cpp`, `AssParser.cpp`,
      `doc/site/content/changelogs/changelog-2025-06.markdown`,
      `changelog-2026-09.markdown`,
      `doc/site/content/changelogs/archive.md`,
      `doc/pr-changelogs/*.md`, `inventory/runtime/help.txt`,
      `inventory/runtime/ceg-classes.json` (0 байт),
      `tools/DemoTool/DemoTool.cpp`.
    - Экспериментальный статус и дефекты подтверждены по исходникам/
      документации pinned commit (`VERIFIED_SOURCE`), дефект
      `--list-ceg-classes` — запуском (`VERIFIED_RUNTIME`); реальные запуски
      экспериментальных настроек в этом окружении не выполнялись (`PARTIAL`).

## Следующий шаг

Если нужен справочник терминов и идентификаторов, откройте
[../glossary/index.md](../glossary/index.md).
