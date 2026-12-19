# Песочница, файлы, сеть и доверие к Lua

## Модель доверия

- **Synced Lua (`LuaRules`/`LuaGaia` synced)** — часть детерминированной симуляции; все клиенты должны исполнять один и тот же код и получать одинаковые результаты. Поэтому доступ к локальной файловой системе, сети, времени и небезопасным функциям здесь ограничен. [VERIFIED_SOURCE] ([LuaREADME.txt:17-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L17), [LuaHandleSynced.cpp:439-458](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L439))
- **Unsynced Lua** (`LuaUI`, `LuaMenu`, `LuaIntro`, unsynced `draw.lua`) — код на машине клиента. Он не является античит-границей: клиент может менять свои файлы, локальный Lua и отправлять поддельные сообщения. Движок не считает unsynced-код доверенным для изменения симуляции: изменяющие функции симуляции (`LuaSyncedCtrl`) в unsynced отсутствуют, а `SendLuaRulesMsg`/`SendLuaUIMsg` проходят через сеть/проверки. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:117-146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L117), [LuaUI.cpp:128-131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128))
- Мод/карта (synced-контент) считаются доверенными источником игровых правил; локальные raw-файлы в synced не читаются (кроме dev mode). [VERIFIED_SOURCE] ([LuaVFS.cpp:99-103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L99), [LuaVFS.cpp:253-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253))

## Отключённые/удалённые функции по контекстам

| Функция/библиотека | Synced Rules/Gaia | Unsynced Rules/Gaia | LuaUI | LuaMenu | LuaIntro |
|---|---|---|---|---|---|
| `dofile`, `loadfile` | удалены | удалены | есть (stdlib) | есть (stdlib) | есть (stdlib) |
| `loadlib`, `require` | удалены/не открыты | удалены | нет (`package` не открыт) | нет | нет |
| `loadstring` | обёртка `LoadStringData` | обёртка `LoadStringData` | обёртка `LoadStringData` | стандартная | стандартная |
| `rawget/rawset/rawequal` | удалены | есть | есть | есть | есть |
| `newproxy` | удалён | есть | есть | есть | есть |
| `collectgarbage`, `gcinfo` | удалены | есть | есть | есть | есть |
| `io`, `os` | нет (nil) | есть (с ограничениями) | есть (с ограничениями) | есть (с ограничениями) | есть (с ограничениями) |
| `io.popen`, `os.execute/exit/tmpname/getenv` | нет | удалены из таблиц | удалены | удалены | удалены |
| `debug` | пустая таблица (полная в dev) | полная + `emulate*` | полная + `emulate*` | полная | полная без `emulate*` |
| `RmlUi` | нет | нет | есть | нет | нет |
| `LuaSocket` (`socket`) | нет | нет | есть при `LuaSocketEnabled` | есть при `LuaSocketEnabled` | нет |

Источники: [LuaHandleSynced.cpp:96-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaHandleSynced.cpp:447-474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L447), [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaUI.cpp:104-152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104), [LuaMenu.cpp:70-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaIntro.cpp:69-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L69). [VERIFIED_SOURCE]

> Runtime probe (`reports/runtime/probe-lua-facts.log`) подтвердил для `LuaRules` synced/unsynced и `LuaUI`: `require == nil`; `dofile`/`loadfile` удалены в split-`LuaRules` и доступны в `LuaUI`; `io`/`os` отсутствуют в synced и доступны в unsynced LuaRules; `SYNCED` отсутствует в synced и доступна в unsynced LuaRules; `debug.traceback` отсутствует в synced и доступен в unsynced LuaRules и `LuaUI`; `debug.emulateKeyPress` доступен в `LuaUI`. `LuaIntro`/`LuaMenu` и `package`/`loadlib`/`collectgarbage`/`rawget`/`newproxy` в probe не проверялись — они подтверждены исходниками (`VERIFIED_SOURCE`). [VERIFIED_RUNTIME] [VERIFIED_SOURCE]

## `LuaIO`: ограничения `io`/`os`

`LuaLibs::OpenUnsynced` заменяет системные вызовы Lua на хуки `LuaIO`:

- `lua_set_fopen(L, LuaIO::fopen)`;
- `lua_set_system(L, LuaIO::system)`;
- `lua_set_remove(L, LuaIO::remove)`;
- `lua_set_rename(L, LuaIO::rename)`.

[VERIFIED_SOURCE] ([LuaLibs.cpp:38-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38))

### `LuaIO::fopen`

- Проверяет строку режима: допускает только символы `rwabt+`; иначе `EINVAL`. [VERIFIED_SOURCE] ([LuaIO.cpp:94-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L94))
- `IsSafePath`: запрещает абсолютные пути (`/`, `\`, `C:`), `..`, и имена, содержащие `springsettings.cfg`, `.springrc`, `springrc`; иначе `EPERM`. [VERIFIED_SOURCE] ([LuaIO.cpp:30-47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L30))
- Затем вызывает `nowide::fopen(path, mode)` — т.е. относительный путь внутри рабочей директории Spring разрешён для чтения/записи (с учётом прав ОС), но без выхода вверх/абсолютных путей. [VERIFIED_SOURCE] ([LuaIO.cpp:103-107](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L103))

### `LuaIO::system`

Всегда вызывает `luaL_error(L, "the system() call is not available")`; `os.execute` также удалена из таблицы `os` в `OpenUnsynced`. `os.exit` удалена (чтобы Lua не завершила процесс), `os.tmpname`/`os.getenv` удалены. [VERIFIED_SOURCE] ([LuaIO.cpp:133-138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L133), [LuaLibs.cpp:50-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L50))

### `LuaIO::popen` / `pclose`

`LuaIO::popen` всегда возвращает `nullptr` (устанавливая `errno = EINVAL`), `pclose` — `-1` (`ECHILD`); кроме того, `io.popen` удаляется из таблицы `io` в `OpenUnsynced`. [VERIFIED_SOURCE] ([LuaIO.cpp:111-130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L111), [LuaLibs.cpp:50-52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L50))

### `LuaIO::remove` / `rename`

- `remove`: требует `SafeWritePath` и `IsSafePath`; `SafeWritePath` запрещает расширения `exe/dll/so/bat/com` и проверяет `dataDirsAccess.InWriteDir(path)`; иначе `EPERM`. [VERIFIED_SOURCE] ([LuaIO.cpp:78-88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L78), [LuaIO.cpp:141-149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L141))
- `rename`: та же проверка для обоих путей. [VERIFIED_SOURCE] ([LuaIO.cpp:153-162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L153))

### `os.clock`, `os.time`, `os.date`

- `os.clock` в Recoil заменён на `spring_time::getelapsedtime().toSecsf()` (а не `clock()`), чтобы время было стабильным. [VERIFIED_SOURCE] ([loslib.cpp:90-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/loslib.cpp#L90))
- `os.time`, `os.date` доступны в unsynced (не синхронизированы с симуляцией); в synced их нет. [VERIFIED_SOURCE] ([loslib.cpp:115-190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/loslib.cpp#L115))
- `io.tmpfile` в стандартной `liolib` вызывает `tmpfile()`, но `os.tmpname` удалён; файлы `io.open`/`io.lines`/`io.input`/`io.output` проходят через `LuaIO::fopen` при открытии файлов. [VERIFIED_SOURCE] ([liolib.cpp:173-199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/liolib.cpp#L173), [liolib.cpp:260-275](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/liolib.cpp#L260), [LuaLibs.cpp:53-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L53))

### Важное исключение: `dofile`/`loadfile` в LuaUI/LuaMenu/LuaIntro

`luaL_loadfile` в `lauxlib.cpp` использует **обычный `fopen`**, а не `LuaIO::fopen`, и не проверяет `IsSafePath`. Поэтому в контекстах, где `dofile`/`loadfile` не удалены (LuaUI, LuaMenu, LuaIntro), Lua-код может читать файлы по пути, доступному процессу (включая абсолютные/`..`), несмотря на ограничения `io.open`. Наличие `dofile`/`loadfile` в `LuaUI` подтверждено runtime; `LuaIntro`/`LuaMenu` — по исходникам. [VERIFIED_SOURCE] ([lauxlib.cpp:574-612](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lauxlib.cpp#L574), [LuaHandleSynced.cpp:96-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaUI.cpp:104-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104)) [VERIFIED_RUNTIME]

Это не угроза целостности симуляции сама по себе (unsynced-код локален), но важно учитывать при установке сторонних виджетов/меню: локальный Lua-контекст не является полноценной песочницей файловой системы.

## VFS vs raw filesystem

- **VFS** (`VFS.Include`, `VFS.LoadFile`, `VFS.FileExists`, `VFS.DirList`, `VFS.SubDirs`) — виртуальное дерево архивов game/map/menu/base; в synced без dev mode доступны только архивные режимы (`ZIP`: `M m e b`), `RAW`/`MENU` отбрасываются (`ForbidModes`). [VERIFIED_SOURCE] ([LuaVFS.cpp:253-261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253), [VFSModes.h:6-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6))
- `VFS` сам по себе только читает/архивирует; запись выполняется `io`/`os` или `Spring.CreateDir`/`VFS.CompressFolder` (unsynced). [VERIFIED_SOURCE] ([LuaVFS.cpp:30-46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L30), [LuaVFS.cpp:771-804](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L771))
- `VFS.Include`/`VFS.LoadFile` **не проверяют** `LuaIO::IsSimplePath` (соответствующие вызовы закомментированы в исходнике), но работают только в пределах VFS-архивов и указанных режимов; выход за пределы VFS через `..` не является обычным способом доступа к файлам. [VERIFIED_SOURCE] ([LuaVFS.cpp:318-319](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L318), [LuaVFS.cpp:409-410](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L409))
- `LuaParser` (парсинг defs/modrules/mapinfo) использует `LuaIO::IsSimplePath` для `VFS.Include` внутри парсера. [VERIFIED_SOURCE] ([LuaParser.cpp:592-640](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaParser.cpp#L592))

Подробности VFS — в [modules-errors.md](modules-errors.md) и исходном руководстве движка [`vfs-basics.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/vfs-basics.md).

## LuaSocket

- `LuaSocketEnabled` (`bool`, default `true`, readOnly) включает LuaSocket в `LuaUI` и `LuaMenu`; в `LuaRules`/`LuaGaia`/`LuaIntro` он не подключается. [VERIFIED_SOURCE] ([LuaUI.cpp:47-51](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L47), [LuaUI.cpp:90-108](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90), [LuaMenu.cpp:58-73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L58))
- Сетевые операции LuaSocket проверяют `CLuaSocketRestrictions` по правилам `TCPAllowConnect` (default `*`), `TCPAllowListen` (default `*`), `UDPAllowConnect` (default `""` — запрещено), `UDPAllowListen` (default `*`); правила задаются в конфиге и разбираются при старте. [VERIFIED_SOURCE] ([restrictions.cpp:25-49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/luasocket/src/restrictions.cpp#L25))
- Движок дополнительно добавляет deny-правила для UDP-подключения к серверу/клиентскому адресу в `GameServer`/`PreGame`, чтобы LuaSocket не конфликтовал с игровым сетевым кодом. [VERIFIED_SOURCE] ([GameServer.cpp:409-409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L409), [PreGame.cpp:89-89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L89))
- Это ограничение клиентского соединения, а не античит-мера для synced-симуляции; LuaSocket доступен только в unsynced.

## Права `CallAsTeam` и границы доступа

- `CallAsTeam` временно меняет права **чтения/управления/выбора** текущего handle и восстанавливает их после callback'а даже при ошибке. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:2563-2653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2563))
- В synced `LuaRules` полный доступ (`ALL`), поэтому `CallAsTeam` там может только сузить видимость на время вызова; в unsynced `LuaRules`/`LuaGaia` и `LuaUI` это способ выполнить read-only API от лица команды. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:2462-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462), [LuaUI.cpp:247-261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L247))
- Права проверяются в C++ (`GetHandleFullRead`, `GetHandleReadAllyTeam`, `GetHandleCtrlTeam`, `CanControlUnit` и т.д.), а не только Lua-обёртками; подделать `Script.Get*` из Lua нельзя — это C-функции, читающие `luaContextData`. [VERIFIED_SOURCE] ([LuaUtils.h:465-498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L465), [LuaHandle.cpp:4582-4644](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4582))
- `CallAsTeam` в `LuaRules` synced не даёт synced-коду читать unsynced-состояние: это по-прежнему два разных `lua_State`. [VERIFIED_SOURCE] ([LuaREADME.txt:17-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L17))

## Что синхронизировано и что можно подделать

- **Синхронизировано**: synced `LuaRules`/`LuaGaia` — детерминированный код + состояние симуляции; движок отправляет `SendToUnsynced` только локально из synced-кода; команды из unsynced в synced (`Spring.SendLuaRulesMsg`, `Spring.GiveOrder*`) проходят сетевой протокол/обработчики команд, а не прямой вызов synced-функции. [VERIFIED_SOURCE] ([LuaHandleSynced.cpp:2035-2060](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [LuaUnsyncedCtrl.cpp:3878-3895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878), [LuaHandle.cpp:2517-2564](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517))
- **Может быть изменено клиентом**: unsynced LuaUI/меню/интро, локальные файлы, отправляемые unsynced-сообщения (проверяется только синтаксис/тип/права отправителя в сетевом протоколе; не доверяйте данным виджетов в игровой логике без валидации), LuaSocket-клиенты, настройки конфигурации, визуальные данные. [PARTIAL] ([LuaUnsyncedCtrl.cpp:3834-3895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834), [LuaHandle.cpp:2525-2551](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2525))
- **Античит**: движок не предоставляет полноценной античит-системы для Lua; он лишь архитектурно отделяет synced-симуляцию от unsynced-кода и не даёт unsynced-контексту прямых `LuaSyncedCtrl` API. Если игра принимает решения по данным из `RecvLuaMsg`/RulesParam, она сама отвечает за валидацию. [PARTIAL] ([LuaHandleSynced.cpp:117-146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L117), [LuaSyncedRead.cpp:1081-1105](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1081))

## Dev mode как послабление

`LuaDevMode=1` (modoption) включает `CLuaHandle::SetDevMode(true)`: synced получает `VFS.RAW`/`VFS.MENU`, `debug`, bytecode в `loadstring`, `Script.GetGlobal/GetRegistry`, а базовые обработчики переключают `gadgets.lua`/`unit_script.lua` на `RAW_ONLY`. Это режим разработки, не для соревновательных игр. [VERIFIED_SOURCE] ([GameSetup.cpp:634-635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L634), [LuaHandle.cpp:2462-2475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2462), [LuaVFS.cpp:253-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253))

## См. также

- [modules-errors.md](modules-errors.md) — VFS/loadstring/ошибки.
- [implementation.md](implementation.md) — библиотеки и dev mode.
- [synced-vs-unsynced.md](synced-vs-unsynced.md) — права и изоляция.
