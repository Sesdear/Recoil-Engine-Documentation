# Troubleshooting: каталог проблем

Начните с симптома: движок не запускается, игра не появляется в списке, юнит не грузится или матч рассинхронизируется. Для каждого случая ниже указан первый файл или строка лога, которую стоит проверить.

Этот раздел помогает быстро найти страницу с решением типовой проблемы Recoil
Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): от «движок не стартует» до
«оружие не стреляет» и desync. Решения основаны на исходниках и документации
движка; где причина неочевидна, она помечена как гипотеза (`PARTIAL`). Реальные
запуски проблемных сценариев не выполнялись (нет игровых карт/контента).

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

## Быстрый каталог: симптом → раздел

| Симптом | Раздел | Что проверить первым |
|---|---|---|
| Движок не запускается / падает при старте | [engine-wont-start.md](engine-wont-start.md) | Writable data-dir, OpenGL-расширения, `LoadingMT=0` |
| Игра или карта не загружаются | [game-wont-load.md](game-wont-load.md) | `modinfo.lua`/`mapinfo.lua` в корне, зависимости, `modrules.lua` |
| Модель не загружается / ошибка загрузки | [model-not-loading.md](model-not-loading.md) | Путь `objects3d/`, расширение, секции `Model`/`Piece` |
| Ошибка «invalid/corrupted S3O» | [invalid-s3o.md](invalid-s3o.md) | Смещения/размер S3O, полнота файла |
| Чёрные/невидимые/неправильные текстуры | [black-textures.md](black-textures.md) | `tex1`/`tex2`, путь `unittextures/`, формат DDS |
| Отсутствуют части модели (pieces) | [missing-model-pieces.md](missing-model-pieces.md) | Имена pieces в модели и скрипте |
| Анимации не работают | [animations-not-working.md](animations-not-working.md) | `UnitDefs[id].scriptName`, COB/LUS-загрузчик |
| Неправильные pivots/центры/ориентация | [wrong-pivots.md](wrong-pivots.md) | `midpos`/`mins`/`maxs`, оси экспорта, collision volume |
| Ошибки Lua-скриптов | [lua-script-errors.md](lua-script-errors.md) | `infolog.txt`, контекст synced/unsynced, VFS |
| Виджет не отображается/не работает | [widget-not-shown.md](widget-not-shown.md) | `LuaUI Entry Point`, `GetInfo()`, `enabled`, секции VFS |
| Гаджет не загружается | [gadget-not-loaded.md](gadget-not-loaded.md) | `LuaRules/Gadgets/`, `LuaRules/main.lua`, `LuaGaia` |
| Юниты не двигаются | [units-not-moving.md](units-not-moving.md) | `MoveDef`, `MoveCtrl`, `GetUnitIsStunned`, pathfinding |
| Юниты не атакуют | [units-not-attacking.md](units-not-attacking.md) | `fireState`, категории целей, LOS/радар, unit script |
| Оружие не стреляет | [weapon-not-firing.md](weapon-not-firing.md) | `CMD.FIRE_STATE`, `weaponDef`, `AimWeapon`/`FireWeapon`, цель |
| Низкий FPS / лаги | [low-fps.md](low-fps.md) | Headless-сравнение, `/debug`, настройки рендера/Lua |
| Зависания и падения | [freezes-and-crashes.md](freezes-and-crashes.md) | Watchdog/CrashHandler, `LoadingMT=0`, `infolog.txt` |
| Desync в мультиплеере | [desync.md](desync.md) | `--sync-version`, checksums, synced Lua, дампы |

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

## Практический пример: ошибка загрузки модели

1. Включите логи в `springsettings.cfg`:

   ```ini
   LogSections = ArchiveScanner:30,VFS:30,Model:20,Piece:20
   LogFlushLevel = 40
   ```

2. Запустите игру в изолированном каталоге:

   ```bash
   ./spring --isolation --isolation-dir /path/to/data \
     --write-dir /tmp/opencode/out startscript.txt
   ```

3. Найдите в `/tmp/opencode/out/infolog.txt` первое сообщение `[FATAL ERROR]`
   или `could not load model`. Если указано `could not find a parser`, проверьте
   расширение ([model-not-loading.md](model-not-loading.md)); если
   `corrupted header/piece` — [invalid-s3o.md](invalid-s3o.md); если модель
   загрузилась, но не видна — [missing-model-pieces.md](missing-model-pieces.md)
   и [black-textures.md](black-textures.md).

## Типичные ошибки диагностики

| Симптом | Причина | Решение |
|---|---|---|
| В логе нет подробностей о модели/текстуре | Не включены нужные `LogSections` или лог смотрится не там | Добавьте секции `Model`/`Piece`/`VFS`/`ArchiveScanner`, проверьте `--write-dir` |
| Ошибка воспроизводится только с вашим конфигом | Проблема в `springsettings.cfg`/виджетах, а не в движке | Повторите с `--isolation --isolation-dir` и `--safemode` |
| `content_error` без понятного файла | Ошибка возникает на стадии `LoadDefs`/`LoadMap` | Ищите `[Game::Load][N] forced quit` и стадию в [game-wont-load.md](game-wont-load.md) |
| Модель «сломана», хотя файл на диске корректный | В VFS попал другой архив/файл с тем же именем или неверный регистр | Проверьте VFS-режим, дубликаты имён и `VFS.FileExists` |
| `Headless` показывает чёрные текстуры/DDS-ошибки | Headless не декодирует DDS и не рендерит | Проверяйте визуал в обычном `spring` |
| `attempt to call a nil value` в Lua | Функция недоступна в этом контексте (synced/unsynced) или удалена | Сверьтесь с [lua-script-errors.md](lua-script-errors.md) и [../debugging/lua-errors.md](../debugging/lua-errors.md) |
| Значения из `[MODOPTIONS]` ведут себя как строки | Start script передаёт значения строками | Приводите через `tonumber(...)`/`tobool`-логику |
| `--list-ceg-classes` падает | Известный дефект бинарника 2026.11.11 | Не используйте команду |

## Связанные разделы

- [../debugging/index.md](../debugging/index.md)
- [../performance/level3-engine-settings.md](../performance/level3-engine-settings.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../configuration/index.md](../configuration/index.md)
- [../tools/index.md](../tools/index.md)

??? info "Источники и проверка достоверности"
    - Общие источники проблем и сообщения об ошибках: `rts/System/DataDirLocater.cpp`,
      `rts/Rendering/GlobalRendering.cpp`, `rts/Game/Game.cpp`,
      `rts/System/Platform/errorhandler.cpp`, `rts/Lua/LuaHandle.cpp`
      (`VERIFIED_SOURCE`).
    - Каталог страниц и их содержимое проверены по pinned-исходникам
      `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`; конкретные запуски проблемных
      сценариев не выполнялись (`PARTIAL`).
    - Дефект `--list-ceg-classes`: запуск официального бинарника 2026.11.11 и
      пустой `inventory/runtime/ceg-classes.json` (`VERIFIED_RUNTIME`).

## Следующий шаг

Если проблема решена и хочется понимать устройство глубже, переходите к
[../engine-internals/index.md](../engine-internals/index.md); для проверки
гипотез по коду используйте [../debugging/index.md](../debugging/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Отладка и диагностика](../debugging/index.md){ .md-button }

[Далее: внутреннее устройство →](../engine-internals/index.md){ .md-button .md-button--primary .lesson-next }

</div>
