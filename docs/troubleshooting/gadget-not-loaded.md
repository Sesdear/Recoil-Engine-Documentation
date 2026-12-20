# Гаджет не загружается

Симптомы: гаджета нет среди `Loaded ... gadget`, его callin'ы не вызываются, в
логе `Failed to load` или ошибка Lua. Страница explains загрузку
LuaRules/LuaGaia и типичные причины в Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Факты подтверждены по
pinned-исходникам (`VERIFIED_SOURCE`); гаджеты в этом окружении не
запускались (`PARTIAL`).

## Как загружаются LuaRules/LuaGaia

- **LuaRules:** `LuaRulesSyncedFilename = "LuaRules/main.lua"`,
  `LuaRulesUnsyncedFilename = "LuaRules/draw.lua"`; режим загрузки входа —
  `SPRING_VFS_MOD_BASE` (`Mb` — игра/зависимости, затем base).
- **LuaGaia:** `LuaGaia/main.lua` и `LuaGaia/draw.lua`; `GetInitFileModes()` —
  `SPRING_VFS_MOD SPRING_VFS_MAP_BASE` (`Mmb` — игра, карта, base).
  `CanLoadHandler()` требует `gs->useLuaGaia` и наличия одного из файлов в
  секции **Map** (т.е. LuaGaia загружается, только если карта содержит
  `LuaGaia/main.lua` или `LuaGaia/draw.lua`); `useLuaGaia` задаётся
  `GAME\ModOptions\LuaGaia` (default `1`).
- **Смена 2026.09:** в changelog указано, что entry points LuaGaia теперь
  загружаются движком с режимом `VFS.GAME .. VFS.MAP` (из `VFS.MAP`); файлы
  `LuaGaia` из архива игры тоже начнут загружаться. Фактическая строка режима
  в исходнике — `SPRING_VFS_MOD SPRING_VFS_MAP_BASE` (`Mmb`).
- **Стандартный загрузчик гаджетов** (basecontent `LuaGadgets/gadgets.lua`)
  ищет файлы в `Script.GetName().."/Gadgets/"` (`LuaRules/Gadgets/` или
  `LuaGaia/Gadgets/`) через `VFS.DirList(GADGETS_DIR, "*.lua", VFSMODE)`, где
  `VFSMODE = VFS.ZIP_ONLY` (или `VFS.RAW_ONLY` в devmode). Для каждого файла
  вызывается `gadget:GetInfo()` (если есть; при отсутствии используются
  значения по умолчанию: имя = basename, layer = 0, enabled = false) и
  `gadget:Initialize`; при успехе пишется
  `Loaded SYNCED gadget:  <name>  <basename>` (или `Loaded UNSYNCED gadget`)
  в лог. Ошибки: `Failed to load: <basename> (<err>)`.
- **Важно про `enabled`:** `enabled` из `GetInfo()` читается как
  `info.enabled or false` — если гаджет полагается на `GetInfo().enabled`, он
  должен вернуть `true` (общий список загружается независимо; отключение
  описывается `layer`/`Enabled` в handler).
- **`LuaRules/main.lua`** в большинстве игр — это загрузчик
  `LuaGadgets/gadgets.lua` (или собственный загрузчик). Если игра использует
  свой `main.lua`, он может не сканировать `LuaRules/Gadgets/`.

## Типичные причины

| Симптом | Причина | Решение |
|---|---|---|
| Файл гаджета не найден загрузчиком | Гаджет должен лежать в `LuaRules/Gadgets/*.lua` (synced/unsynced — один и тот же файл загружается в оба контекста, если используется стандартный загрузчик) **в архиве игры** или в `LuaRules/main.lua`-загрузчике; карта не влияет на LuaRules | Положите файл в `LuaRules/Gadgets/` архива игры; проверьте VFS и регистр |
| Гаджет не загружается, хотя файл есть | Игра не использует `LuaGadgets`: собственный `LuaRules/main.lua` не подключает ваш файл | Подключите файл в `main.lua`/загрузчике игры |
| Ошибка синтаксиса/загрузки `Failed to load: <file> (...)` | Ошибка Lua при загрузке | См. [lua-script-errors.md](lua-script-errors.md); проверьте синтаксис и traceback |
| Ошибка в `Initialize`/callin | Ошибка выполнения; при включённом `SAFEWRAP` гаджет удаляется (`Removed gadget: <name>`) | Исправьте ошибку по traceback; проверьте доступность API в synced/unsynced |
| LuaGaia не загружается | Нет `LuaGaia/main.lua`/`draw.lua` в архиве **карты**, либо `LuaGaia=0` в `[MODOPTIONS]` | Добавьте файлы в карту или включите `LuaGaia=1` |
| Ошибка `attempt to call a nil value` в гаджете | Synced-часть не может использовать `io`/`os` и некоторые функции; unsynced-часть должна обрабатывать `gadget:RecvFromSynced` для `SendToUnsynced` | Проверьте контекст (`Script.GetName()`), перенесите файловые операции в unsynced-часть |

## Диагностика

- Проверьте `infolog.txt`: `LuaRules Entry Point`, `Loaded SYNCED gadget`,
  `Loaded UNSYNCED gadget`, `Failed to load`, `Removed gadget`, ошибки
  `LuaVFS::Include`.
- Убедитесь, что файл есть в VFS: создайте временный виджет или проверьте
  `VFS.FileExists("LuaRules/Gadgets/my_gadget.lua", VFS.GAME)`.
- Выведите `Script.GetName()` и `Spring.GetModOptions().LuaGaia` из
  подозреваемого файла.
- Для LuaGaia проверьте, что карта содержит `LuaGaia/main.lua` (и что
  `[MODOPTIONS] LuaGaia=1`).
- Смотрите секции логов `LuaVFS`/`VFS`; для ошибок загрузки включайте
  `LogFlushLevel=40`.

```ini
# springsettings.cfg
LogSections = LuaVFS:20,VFS:30,ArchiveScanner:30
LogFlushLevel = 40
```

## Типичные ошибки диагностики

| Ошибка | Почему мешает | Как правильно |
|---|---|---|
| Класть гаджет в архив карты для LuaRules | LuaRules загружается из `MOD_BASE` (игра/base), не из карты | Для LuaRules используйте архив игры; для LuaGaia — файлы в карте |
| Ожидать загрузку `LuaGaia` без файлов в карте | `CanLoadHandler` требует файл в секции Map | Положите `LuaGaia/main.lua`/`draw.lua` в карту |
| Полагаться на `GetInfo().enabled` без `return true` | `enabled` читается как `info.enabled or false` | Явно возвращайте `enabled = true`, если рассчитываете на него |
| Использовать собственный `main.lua` без загрузчика Gadgets | Файлы из `LuaRules/Gadgets/` не сканируются | Подключите `gadgets.lua`/свой загрузчик в `main.lua` |
| Искать ошибку без секций `LuaVFS`/`VFS` | Сообщения о файлах могут быть скрыты | Включите `LogSections` и смотрите `infolog.txt` |

??? note "Внутреннее устройство движка (C++)"
    - Загрузка LuaRules/LuaGaia и режимы:
      [`LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22-L69),
      [`LuaGaia.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18-L70),
      [`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L634).
    - Стандартный загрузчик:
      [`gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L143-L280),
      [`gadgets.lua:345-405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L345-L405).
    - Загрузка файлов входа в split-handle:
      `rts/Lua/LuaHandleSynced.cpp` (`GetInitFileModes`, `LoadFile`).
    - `LuaVFS::Include`: `rts/Lua/LuaVFS.cpp`.

## Ограничения

- Поведение конкретного загрузчика игры может отличаться от basecontent
  (`LuaRules/main.lua` может быть переопределён игрой). В этом окружении
  гаджеты не запускались (`PARTIAL`).

## Связанные разделы

- [../debugging/lua-errors.md](../debugging/lua-errors.md),
  [../debugging/logging.md](../debugging/logging.md)
- [../configuration/modoptions.md](../configuration/modoptions.md),
  [../configuration/start-scripts.md](../configuration/start-scripts.md)
- [widget-not-shown.md](widget-not-shown.md), [lua-script-errors.md](lua-script-errors.md)
- [../glossary/index.md](../glossary/index.md)

??? info "Источники и проверка достоверности"
    - `rts/Lua/LuaRules.cpp`, `rts/Lua/LuaGaia.cpp`,
      `cont/base/springcontent/LuaGadgets/gadgets.lua`, `rts/Game/GameSetup.cpp`,
      `rts/Lua/LuaVFS.cpp`.
    - Режимы/сообщения подтверждены по pinned-исходникам (`VERIFIED_SOURCE`);
      реальная загрузка гаджетов не проверялась (`PARTIAL`).

## Следующий шаг

Если гаджеты загружаются, но юниты не двигаются, смотрите
[units-not-moving.md](units-not-moving.md).
