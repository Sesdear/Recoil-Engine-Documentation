# menu — пример главного меню LuaMenu

??? info "Источники и проверка достоверности"

    **Статус:** статическая проверка (`luac -p`); **в движке не запускался** (`PARTIAL`).

## Назначение

Демонстрирует `LuaMenu/main.lua` на Lua + OpenGL: три кнопки — запуск игры (`Spring.Start` с содержимым start script), переключение `Language` в конфиге (`Spring.GetConfigString`/`SetConfigString`), выход (`Spring.Quit`). RmlUi в `LuaMenu` недоступен ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)); `gl.DrawMiniMap`, `gl.Unit`, `gl.Feature` и часть других функций в меню удалены ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)).

## Запуск

Поместите `main.lua` как `LuaMenu/main.lua` в архив меню (VFS-режим `MENU .. MOD .. BASE`) и запустите:

```bash
./spring --menu path/to/menu-archive
```

Либо укажите `DefaultLuaMenu` в `springsettings.cfg` и запустите `./spring` без `--game/--map`. Кнопка `Play` берёт первую доступную игру и карту из `VFS.GetGames()`/`VFS.GetMaps()` и формирует минимальный `script.txt` (если в вашей установке несколько игр/карт, выберите нужные или замените `StartGame`). Пример стартового скрипта — в [../../../configuration/start-scripts.md](../../../configuration/start-scripts.md).

## API и ограничения

- `ActivateMenu(msg)` — вызывается при активации меню ([`LuaMenu.cpp#L333`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L333)); `ActivateGame()` — при загрузке игры ([`LuaMenu.cpp#L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L354)); `AllowDraw()` разрешает отрисовку ([`LuaMenu.cpp#L378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L378)).
- `Spring.Start(commandline_args, startScript)` в `2026.11.11` **игнорирует `commandline_args`** (блок `#if 0` в `ReloadOrRestart`): рабочий способ — передать непустое содержимое `script.txt` вторым аргументом; движок запишет его в `script.txt` в каталоге записи и передаст новому процессу ([`LuaUnsyncedCtrl.cpp#L3409`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3409)).
- `Spring.SetConfigString("Language", value)` сохраняет значение в конфиг (по умолчанию `useOverlay=false`), но это не встроенная настройка движка — её использует, например, `cont/LuaUI/layout.lua` ([`layout.lua#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L29)).
- Мышь: `GetMouseState` и `MousePress` в LuaMenu уже приходят в GL-координатах (начало в левом нижнем углу), как и в LuaUI; пересчёт `vsy - y` не нужен ([`LuaHandle.cpp#L3608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3608)).
- Не вызывайте `gl.DrawMiniMap`/`gl.Unit*`/`gl.Feature*` в меню — они равны `nil`.
- `DrawScreen` в меню вызывается только когда `AllowDraw()` истинно (и `globalRendering->active`) или прошло 30 секунд с прошлого кадра ([`LuaMenuController.cpp#L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L110)).

## Типичные ошибки

| Симптом | Причина | Как исправить |
|---|---|---|
| `Play` не запускает матч | Переданы `--game/--map` в `commandline_args` (игнорируются) или пустой `startScript` | Передайте содержимое `script.txt` вторым аргументом |
| Кнопки нажимаются зеркально | Координаты мыши пересчитаны как `vsy - y` | В LuaMenu координаты мыши уже GL-координаты |
| `VFS.GetGames()`/`GetMaps()` пусты | Нет установленных игр/карт в VFS | Установите игру/карту или сформируйте `script.txt` вручную |
| Меню не отрисовывается | `AllowDraw` вернул `false` или окно неактивно | Возвращайте `true` из `AllowDraw` |
