# Гаджет не загружается

Симптомы: гаджета нет среди `Loaded ... gadget`, его callin'ы не вызываются,
в логе `Failed to load` или ошибка Lua.

## Как загружаются LuaRules/LuaGaia

- **LuaRules**: `LuaRulesSyncedFilename = "LuaRules/main.lua"`,
  `LuaRulesUnsyncedFilename = "LuaRules/draw.lua"`; режим загрузки входа —
  `SPRING_VFS_MOD_BASE` (`Mb` — игра/зависимости, затем base)
  ([`LuaRules.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22-L69)).
- **LuaGaia**: `LuaGaia/main.lua` и `LuaGaia/draw.lua`; `GetInitFileModes()` —
  `SPRING_VFS_MOD SPRING_VFS_MAP_BASE` (`Mmb` — игра, карта, base).
  `CanLoadHandler()` требует `gs->useLuaGaia` и наличия одного из файлов в
  секции **Map** (т.е. LuaGaia загружается, только если карта содержит
  `LuaGaia/main.lua` или `LuaGaia/draw.lua`); `useLuaGaia` задаётся
  `GAME\ModOptions\LuaGaia` (default `1`)
  ([`LuaGaia.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaGaia.cpp#L18-L70),
  [`GameSetup.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L634)).
- **Стандартный загрузчик гаджетов** (basecontent
  `LuaGadgets/gadgets.lua`) ищет файлы в `Script.GetName().."/Gadgets/"`
  (`LuaRules/Gadgets/` или `LuaGaia/Gadgets/`) через
  `VFS.DirList(GADGETS_DIR, "*.lua", VFSMODE)`, где `VFSMODE = VFS.ZIP_ONLY`
  (или `VFS.RAW_ONLY` в devmode). Для каждого файла вызывается
  `gadget:GetInfo()` (если есть; при отсутствии используются значения по
  умолчанию: имя = basename, layer = 0, enabled = false) и
  `gadget:Initialize`; при успехе пишется
  `Loaded SYNCED gadget:  <name>  <basename>` (или `Loaded UNSYNCED gadget`)
  в лог. Ошибки: `Failed to load: <basename> (<err>)`.
  ([`gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L143-L280),
  [`gadgets.lua:345-405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L345-L405)).
  Важно: `enabled` из `GetInfo()` читается как `info.enabled or false` — если
  гаджет полагается на `GetInfo().enabled`, он должен вернуть `true` (однако
  общий список загружается независимо; отключение описывается
  `layer/Enabled` в handler).
- `LuaRules/main.lua` в большинстве игр — это загрузчик `LuaGadgets/gadgets.lua`
  (или собственный загрузчик). Если игра использует свой `main.lua`, он может
  не сканировать `LuaRules/Gadgets/`.

## Типичные причины

1. **Файл не там:** гаджет должен лежать в `LuaRules/Gadgets/*.lua`
   (synced/unsynced — один и тот же файл загружается в оба контекста, если
   используется стандартный загрузчик) **в архиве игры** или в
   `LuaRules/main.lua`-загрузчике; карта не влияет на LuaRules.
2. **Игра не использует `LuaGadgets`:** собственный `LuaRules/main.lua` не
   подключает ваш файл.
3. **Ошибка синтаксиса/загрузки:** `Failed to load: <file> (...)` — см.
   [lua-script-errors.md](lua-script-errors.md).
4. **Ошибка в `Initialize`/callin:** при включённом `SAFEWRAP` гаджет
   удаляется (`Removed gadget: <name>`), ошибка пишется в лог.
5. **LuaGaia не загружается:** нет `LuaGaia/main.lua`/`draw.lua` в архиве
   **карты**, либо `LuaGaia=0` в `[MODOPTIONS]`.
6. **Синхронизация:** synced-часть гаджета не может использовать `io/os` и
   некоторые функции; unsynced-часть должна обрабатывать
   `gadget:RecvFromSynced` для сообщений `SendToUnsynced`.

## Диагностика

- Проверьте `infolog.txt`: `LuaRules Entry Point`, `Loaded SYNCED gadget`,
  `Loaded UNSYNCED gadget`, `Failed to load`, `Removed gadget`, ошибки
  `LuaVFS::Include`.
- Убедитесь, что файл есть в VFS: создайте временный виджет или
  проверьте `VFS.FileExists("LuaRules/Gadgets/my_gadget.lua", VFS.GAME)`.
- Выведите `Script.GetName()` и `Spring.GetModOptions().LuaGaia` из
  подозреваемого файла.
- Для LuaGaia проверьте, что карта содержит `LuaGaia/main.lua` (и что
  `[MODOPTIONS] LuaGaia=1`).
- Смотрите секции логов `LuaVFS`/`VFS`; для ошибок загрузки включайте
  `LogFlushLevel=40`.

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

## Источники

`rts/Lua/LuaRules.cpp`, `rts/Lua/LuaGaia.cpp`,
`cont/base/springcontent/LuaGadgets/gadgets.lua`, `rts/Game/GameSetup.cpp`,
`rts/Lua/LuaVFS.cpp`.
