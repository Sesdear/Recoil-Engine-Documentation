# Troubleshooting: каталог проблем

Диагностика типовых проблем Recoil Engine 2026.11.11 (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Решения основаны на исходниках и
документации движка; где причина неочевидна, она помечена как гипотеза
(`PARTIAL`). Реальные запуски проблемных сценариев не выполнялись (нет
игровых карт/контента).

## Первые действия при любой проблеме

1. **Найдите `infolog.txt`** в writable data-dir (`--write-dir`/
   `SPRING_WRITEDIR`; обычно `~/.spring` или каталог рядом с бинарником).
2. **Зафиксируйте версию:** `./spring --sync-version` (ожидается
   `2026.11.11`).
3. **Включите логи:** `LogSections` в `springsettings.cfg` (см.
   [../debugging/logging.md](../debugging/logging.md)).
4. **Проверьте чистый запуск:** `--isolation --isolation-dir <dir>` с
   отдельным `--write-dir`, без пользовательских модов/виджетов.
5. **Проверьте `--safemode`:** отключает часть рискованных настроек
   (safemodeValue), помогает отделить конфиг/GPU.
6. **Проверьте start script и архивы:** `modinfo.lua`/`mapinfo.lua`,
   зависимости, checksum (`--calc-checksum`).

## Каталог

| Проблема | Страница |
|---|---|
| Движок не запускается / падает при старте | [engine-wont-start.md](engine-wont-start.md) |
| Игра или карта не загружаются | [game-wont-load.md](game-wont-load.md) |
| Модель не загружается / ошибка загрузки | [model-not-loading.md](model-not-loading.md) |
| Ошибка «invalid/corrupted S3O» | [invalid-s3o.md](invalid-s3o.md) |
| Чёрные/невидимые/неправильные текстуры | [black-textures.md](black-textures.md) |
| Отсутствуют части модели (pieces) | [missing-model-pieces.md](missing-model-pieces.md) |
| Анимации не работают | [animations-not-working.md](animations-not-working.md) |
| Неправильные pivots/центры/ориентация | [wrong-pivots.md](wrong-pivots.md) |
| Ошибки Lua-скриптов | [lua-script-errors.md](lua-script-errors.md) |
| Виджет не отображается/не работает | [widget-not-shown.md](widget-not-shown.md) |
| Гаджет не загружается | [gadget-not-loaded.md](gadget-not-loaded.md) |
| Юниты не двигаются | [units-not-moving.md](units-not-moving.md) |
| Юниты не атакуют | [units-not-attacking.md](units-not-attacking.md) |
| Оружие не стреляет | [weapon-not-firing.md](weapon-not-firing.md) |
| Низкий FPS / лаги | [low-fps.md](low-fps.md) |
| Зависания и падения | [freezes-and-crashes.md](freezes-and-crashes.md) |
| Desync в мультиплеере | [desync.md](desync.md) |

## Общие источники проблем (по исходникам)

- **Нет writable data-dir** → `Not a single writable data directory found!`
  (`DataDirLocater::Check`).
- **Нет обязательных расширений/шейдеров OpenGL** → `unsupported_error`
  (`OpenGL extension(s) GL_ARB_{...} not found...` или `OpenGL shaders not
  supported`).
- **Ошибки контента** → `content_error` (модели, карты, defs, `modrules.lua`,
  `modinfo.lua`, `mapinfo.lua`) с показом ошибки/попапа (в headless/dedicated
  — лог).
- **Ошибки Lua** → traceback в `infolog.txt`, см.
  [../debugging/lua-errors.md](../debugging/lua-errors.md).
- **Desync** → см. [../debugging/desync-debugging.md](../debugging/desync-debugging.md)
  и [../networking/desync.md](../networking/desync.md).
- **Известный дефект 2026.11.11:** `--list-ceg-classes` падает с segfault
  (`VERIFIED_RUNTIME`).

## Связанные разделы

- [../debugging/index.md](../debugging/index.md)
- [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../configuration/index.md](../configuration/index.md)
