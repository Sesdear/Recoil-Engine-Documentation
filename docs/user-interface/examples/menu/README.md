# menu — пример главного меню LuaMenu

**Статус:** статическая проверка (`luac -p`); **в движке не запускался** (`PARTIAL`).

## Назначение

Демонстрирует `LuaMenu/main.lua` на Lua + OpenGL: Three кнопки — запуск игры (`Spring.Start`), переключение `Language` в конфиге (`Spring.GetConfigString`/`SetConfigString`), выход (`Spring.Quit`). RmlUi в `LuaMenu` недоступен ([`LuaUI.cpp#L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L152)); `gl.DrawMiniMap`, `gl.Unit`, `gl.Feature` и часть других функций в меню удалены ([`LuaMenu.cpp#L136`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L136)).

## Запуск

Поместите `main.lua` как `LuaMenu/main.lua` в архив меню (VFS-режим `MENU .. MOD .. BASE`) и запустите:

```bash
./spring --menu path/to/menu-archive
```

Либо укажите `DefaultLuaMenu` в `springsettings.cfg` и запустите `./spring` без `--game/--map`. Для реального запуска замените `args`/`StartGame()` на корректные имена игры/карты (получите их через `VFS.GetGames()`/`VFS.GetMaps()` или сформируйте `script.txt`).

## API и ограничения

- `ActivateMenu(msg)` — вызывается при активации меню ([`LuaMenu.cpp#L333`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L333)); `ActivateGame()` — при загрузке игры ([`LuaMenu.cpp#L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L354)); `AllowDraw()` разрешает отрисовку ([`LuaMenu.cpp#L378`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L378)).
- `Spring.Start(commandline_args, startScript)` запускает новый процесс; если функция вернула управление — запуск не удался ([`LuaUnsyncedCtrl.cpp#L5502`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L5502)).
- `Spring.SetConfigString("Language", value)` сохраняет значение в конфиг (по умолчанию `useOverlay=false`), но это не встроенная настройка движка — её использует, например, `cont/LuaUI/layout.lua` ([`layout.lua#L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/LuaUI/layout.lua#L29)).
- Мышь: `GetMouseState` возвращает координаты сверху вниз, `gl` — снизу вверх; в `MousePress` выполняется `vsy - y`.
- Не вызывайте `gl.DrawMiniMap`/`gl.Unit*`/`gl.Feature*` в меню — они равны `nil`.
- `DrawScreen` в меню вызывается только когда `AllowDraw()` истинно или прошло 30 секунд с прошлого кадра ([`LuaMenuController.cpp#L110`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Menu/LuaMenuController.cpp#L110)).
