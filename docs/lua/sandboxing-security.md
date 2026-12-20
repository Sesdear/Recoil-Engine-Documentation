# Песочница, файлы, сеть и доверие к Lua

Страница объясняет, что именно разрешено Lua-коду в разных контекстах Recoil, какие ограничения наложены на файловую систему, сеть и системные вызовы и почему unsynced-код нельзя считать античит-песочницей. Она полезна разработчикам аддонов, моддеров и тем, кто оценивает безопасность сторонних виджетов.

## Что это такое

**Песочница** — набор ограничений, который не даёт Lua-коду в synced-симуляции обращаться к локальным файлам, времени, случайности и системным функциям, из-за которых клиенты могли бы разойтись (desync). Для unsynced-кода ограничения мягче: он выполняется на компьютере игрока и не влияет напрямую на симуляцию.

## Зачем это нужно

- **Synced Lua (`LuaRules`/`LuaGaia` synced)** — часть детерминированной симуляции; все клиенты должны исполнять один и тот же код и получать одинаковые результаты. Поэтому доступ к локальной файловой системе, сети, времени и небезопасным функциям здесь ограничен. [VERIFIED_SOURCE]
- **Unsynced Lua** (`LuaUI`, `LuaMenu`, `LuaIntro`, unsynced `draw.lua`) — код на машине клиента. Он не является античит-границей: клиент может менять свои файлы, локальный Lua и отправлять поддельные сообщения. Движок не считает unsynced-код доверенным для изменения симуляции: изменяющие функции симуляции (`LuaSyncedCtrl`) в unsynced отсутствуют, а `SendLuaRulesMsg`/`SendLuaUIMsg` проходят через сеть/проверки. [VERIFIED_SOURCE]
- Мод/карта (synced-контент) считаются доверенным источником игровых правил; локальные raw-файлы в synced не читаются (кроме dev mode). [VERIFIED_SOURCE]

## Отключённые и удалённые функции по контекстам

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

[VERIFIED_SOURCE]

> Runtime probe (`reports/runtime/probe-lua-facts.log`) подтвердил для `LuaRules` synced/unsynced и `LuaUI`: `require == nil`; `dofile`/`loadfile` удалены в split-`LuaRules` и доступны в `LuaUI`; `io`/`os` отсутствуют в synced и доступны в unsynced LuaRules; `SYNCED` отсутствует в synced и доступна в unsynced LuaRules; `debug.traceback` отсутствует в synced и доступен в unsynced LuaRules и `LuaUI`; `debug.emulateKeyPress` доступен в `LuaUI`. `LuaIntro`/`LuaMenu` и `package`/`loadlib`/`collectgarbage`/`rawget`/`newproxy` в probe не проверялись — они подтверждены исходниками (`VERIFIED_SOURCE`). [VERIFIED_RUNTIME] [VERIFIED_SOURCE]

## Файловая система: `io`/`os` и VFS

### `LuaIO`: ограничения `io`/`os`

`LuaLibs::OpenUnsynced` заменяет системные вызовы Lua на хуки `LuaIO`:

- `lua_set_fopen(L, LuaIO::fopen)`;
- `lua_set_system(L, LuaIO::system)`;
- `lua_set_remove(L, LuaIO::remove)`;
- `lua_set_rename(L, LuaIO::rename)`.

[VERIFIED_SOURCE]

#### `LuaIO::fopen`

- Проверяет строку режима: допускает только символы `rwabt+`; иначе `EINVAL`. [VERIFIED_SOURCE]
- `IsSafePath`: запрещает абсолютные пути (`/`, `\`, `C:`), `..`, и имена, содержащие `springsettings.cfg`, `.springrc`, `springrc`; иначе `EPERM`. [VERIFIED_SOURCE]
- Затем вызывает `nowide::fopen(path, mode)` — т.е. относительный путь внутри рабочей директории Spring разрешён для чтения/записи (с учётом прав ОС), но без выхода вверх/абсолютных путей. [VERIFIED_SOURCE]

#### `LuaIO::system`

Всегда вызывает `luaL_error(L, "the system() call is not available")`; `os.execute` также удалена из таблицы `os` в `OpenUnsynced`. `os.exit` удалена (чтобы Lua не завершила процесс), `os.tmpname`/`os.getenv` удалены. [VERIFIED_SOURCE]

#### `LuaIO::popen` / `pclose`

`LuaIO::popen` всегда возвращает `nullptr` (устанавливая `errno = EINVAL`), `pclose` — `-1` (`ECHILD`); кроме того, `io.popen` удаляется из таблицы `io` в `OpenUnsynced`. [VERIFIED_SOURCE]

#### `LuaIO::remove` / `rename`

- `remove`: требует `SafeWritePath` и `IsSafePath`; `SafeWritePath` запрещает расширения `exe/dll/so/bat/com` и проверяет `dataDirsAccess.InWriteDir(path)`; иначе `EPERM`. [VERIFIED_SOURCE]
- `rename`: та же проверка для обоих путей. [VERIFIED_SOURCE]

#### `os.clock`, `os.time`, `os.date`

- `os.clock` в Recoil заменён на `spring_time::getelapsedtime().toSecsf()` (а не `clock()`), чтобы время было стабильным. [VERIFIED_SOURCE]
- `os.time`, `os.date` доступны в unsynced (не синхронизированы с симуляцией); в synced их нет. [VERIFIED_SOURCE]
- `io.tmpfile` в стандартной `liolib` вызывает `tmpfile()`, но `os.tmpname` удалён; файлы `io.open`/`io.lines`/`io.input`/`io.output` проходят через `LuaIO::fopen` при открытии файлов. [VERIFIED_SOURCE]

### Важное исключение: `dofile`/`loadfile` в LuaUI/LuaMenu/LuaIntro

`luaL_loadfile` в `lauxlib.cpp` использует **обычный `fopen`**, а не `LuaIO::fopen`, и не проверяет `IsSafePath`. Поэтому в контекстах, где `dofile`/`loadfile` не удалены (LuaUI, LuaMenu, LuaIntro), Lua-код может читать файлы по пути, доступному процессу (включая абсолютные/`..`), несмотря на ограничения `io.open`. Наличие `dofile`/`loadfile` в `LuaUI` подтверждено runtime; `LuaIntro`/`LuaMenu` — по исходникам. [VERIFIED_SOURCE] [VERIFIED_RUNTIME]

Это не угроза целостности симуляции сама по себе (unsynced-код локален), но важно учитывать при установке сторонних виджетов/меню: локальный Lua-контекст не является полноценной песочницей файловой системы.

### VFS vs raw filesystem

- **VFS** (`VFS.Include`, `VFS.LoadFile`, `VFS.FileExists`, `VFS.DirList`, `VFS.SubDirs`) — виртуальное дерево архивов game/map/menu/base; в synced без dev mode доступны только архивные режимы (`ZIP`: `M m e b`), `RAW`/`MENU` отбрасываются (`ForbidModes`). [VERIFIED_SOURCE]
- `VFS` сам по себе только читает/архивирует; запись выполняется `io`/`os` или `Spring.CreateDir`/`VFS.CompressFolder` (unsynced). [VERIFIED_SOURCE]
- `VFS.Include`/`VFS.LoadFile` **не проверяют** `LuaIO::IsSimplePath` (соответствующие вызовы закомментированы в исходнике), но работают только в пределах VFS-архивов и указанных режимов; выход за пределы VFS через `..` не является обычным способом доступа к файлам. [VERIFIED_SOURCE]
- `LuaParser` (парсинг defs/modrules/mapinfo) использует `LuaIO::IsSimplePath` для `VFS.Include` внутри парсера. [VERIFIED_SOURCE]

Подробности VFS — в [modules-errors.md](modules-errors.md) и исходном руководстве движка [`vfs-basics.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/vfs-basics.md).

## Сеть: LuaSocket

- `LuaSocketEnabled` (`bool`, default `true`, readOnly) включает LuaSocket в `LuaUI` и `LuaMenu`; в `LuaRules`/`LuaGaia`/`LuaIntro` он не подключается. [VERIFIED_SOURCE]
- Сетевые операции LuaSocket проверяют `CLuaSocketRestrictions` по правилам `TCPAllowConnect` (default `*`), `TCPAllowListen` (default `*`), `UDPAllowConnect` (default `""` — запрещено), `UDPAllowListen` (default `*`); правила задаются в конфиге и разбираются при старте. [VERIFIED_SOURCE]
- Движок дополнительно добавляет deny-правила для UDP-подключения к серверу/клиентскому адресу в `GameServer`/`PreGame`, чтобы LuaSocket не конфликтовал с игровым сетевым кодом. [VERIFIED_SOURCE]
- Это ограничение клиентского соединения, а не античит-мера для synced-симуляции; LuaSocket доступен только в unsynced.

## Права `CallAsTeam` и границы доступа

- `CallAsTeam` временно меняет права **чтения/управления/выбора** текущего handle и восстанавливает их после callback'а даже при ошибке. [VERIFIED_SOURCE]
- В synced `LuaRules` полный доступ (`ALL`), поэтому `CallAsTeam` там может только сузить видимость на время вызова; в unsynced `LuaRules`/`LuaGaia` и `LuaUI` это способ выполнить read-only API от лица команды. [VERIFIED_SOURCE] (В `LuaUI` самой `CallAsTeam` нет — см. [limitations.md](limitations.md) и [synced-vs-unsynced.md](synced-vs-unsynced.md).)
- Права проверяются в C++ (`GetHandleFullRead`, `GetHandleReadAllyTeam`, `GetHandleCtrlTeam`, `CanControlUnit` и т.д.), а не только Lua-обёртками; подделать `Script.Get*` из Lua нельзя — это C-функции, читающие `luaContextData`. [VERIFIED_SOURCE]
- `CallAsTeam` в `LuaRules` synced не даёт synced-коду читать unsynced-состояние: это по-прежнему два разных `lua_State`. [VERIFIED_SOURCE]

## Что синхронизировано и что можно подделать

- **Синхронизировано**: synced `LuaRules`/`LuaGaia` — детерминированный код + состояние симуляции; движок отправляет `SendToUnsynced` только локально из synced-кода; команды из unsynced в synced (`Spring.SendLuaRulesMsg`, `Spring.GiveOrder*`) проходят сетевой протокол/обработчики команд, а не прямой вызов synced-функции. [VERIFIED_SOURCE]
- **Может быть изменено клиентом**: unsynced LuaUI/меню/интро, локальные файлы, отправляемые unsynced-сообщения (проверяется только синтаксис/тип/права отправителя в сетевом протоколе; не доверяйте данным виджетов в игровой логике без валидации), LuaSocket-клиенты, настройки конфигурации, визуальные данные. [PARTIAL]
- **Античит**: движок не предоставляет полноценной античит-системы для Lua; он лишь архитектурно отделяет synced-симуляцию от unsynced-кода и не даёт unsynced-контексту прямых `LuaSyncedCtrl` API. Если игра принимает решения по данным из `RecvLuaMsg`/RulesParam, она сама отвечает за валидацию. [PARTIAL]

## Dev mode как послабление

`LuaDevMode=1` (modoption) включает `CLuaHandle::SetDevMode(true)`: synced получает `VFS.RAW`/`VFS.MENU`, `debug`, bytecode в `loadstring`, `Script.GetGlobal/GetRegistry`, а базовые обработчики переключают `gadgets.lua`/`unit_script.lua` на `RAW_ONLY`. Это режим разработки, не для соревновательных игр. [VERIFIED_SOURCE]

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `io.open("/abs/path")` возвращает `EPERM`/ошибку | `LuaIO::IsSafePath` запрещает абсолютные пути и `..`. | Используйте относительный путь внутри рабочей директории или VFS. |
| `io.open("../secret")` не работает | `..` запрещён в `LuaIO::IsSafePath`. | Не выходите за пределы рабочей директории; для контента используйте VFS. |
| `os.execute`/`io.popen` отсутствуют | Удалены из таблиц `os`/`io`, `LuaIO::system`/`popen` заблокированы. | Перепроектируйте логику без запуска процессов. |
| `os.exit` отсутствует | Удалён, чтобы Lua не завершила процесс. | Не завершайте процесс из Lua; используйте игровые команды. |
| `dofile("/abs/path")` читает файл в LuaUI | `luaL_loadfile` использует обычный `fopen`, не `LuaIO::fopen`. | Помните, что unsynced-контекст не является полноценной ФС-песочницей; ограничивайте сторонние виджеты. |
| LuaSocket не работает в `LuaRules` | Он подключается только в `LuaUI`/`LuaMenu` при `LuaSocketEnabled`. | Используйте доступный контекст. |
| UDP-соединение через LuaSocket отклонено | `UDPAllowConnect` по умолчанию `""`. | Настройте правило в конфиге осознанно. |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    **`LuaLibs::OpenUnsynced` и `LuaIO`.** После `luaopen_io`/`luaopen_os` движок вызывает `lua_set_fopen`, `lua_set_system`, `lua_set_popen` (в `LuaIO.cpp`), `lua_set_remove`, `lua_set_rename` и удаляет `io.popen`, `os.execute`, `os.exit`, `os.tmpname`, `os.getenv` из таблиц. `LuaIO::fopen` проверяет режим (`rwabt+`), путь через `IsSafePath` (запрет `/`, `\`, `C:`, `..`, имён `springsettings.cfg`/`.springrc`/`springrc`), затем вызывает `nowide::fopen`. `LuaIO::remove`/`rename` дополнительно требуют `SafeWritePath` (запрет `exe/dll/so/bat/com` и проверка `dataDirsAccess.InWriteDir`). `LuaIO::system` всегда `luaL_error`; `popen` — `nullptr`/`EINVAL`, `pclose` — `-1`/`ECHILD`.

    **`os.clock`.** `loslib.cpp` заменяет `clock()` на `spring_time::getelapsedtime().toSecsf()`; `os.time`/`os.date` остаются в unsynced.

    **`luaL_loadfile`.** Реализация в `lauxlib.cpp` использует `fopen` напрямую, без `LuaIO::fopen`/`IsSafePath`; `dofile`/`loadfile` в `LuaUI`/`LuaMenu`/`LuaIntro` не удаляются (`LuaHandleSynced.cpp` удаляет их только в split-контекстах).

    **VFS.** `LuaVFS::GetModes`/`ForbidModes` отбрасывает `RAW`/`MENU` в synced без dev mode; `VFS.Include`/`LoadFile` не вызывают `LuaIO::IsSimplePath` (строки закомментированы), но работают через `VFSHandler`/архивы; `LuaParser::Include` вызывает `LuaIO::IsSimplePath`.

    **LuaSocket.** `CLuaSocketRestrictions` (`restrictions.cpp`) читает `TCPAllowConnect`, `TCPAllowListen`, `UDPAllowConnect`, `UDPAllowListen` при старте; `GameServer.cpp`/`PreGame.cpp` добавляют deny-правила для UDP к серверу/клиенту. `InitLuaSocket` читает `LuaSocket/socket.lua` из `VFS.BASE`.

    **Права.** `luaContextData` хранит `fullCtrl`, `fullRead`, `ctrlTeam`, `readTeam`, `readAllyTeam`, `selectTeam`; `LuaUtils.h` (`GetHandle*`, `CanControlUnit`) и `LuaSyncedRead`/`LuaSyncedCtrl` проверяют их на каждом вызове. `CallAsTeam` сохраняет/восстанавливает права через `lua_pcall` даже при ошибке.

??? info "Источники и проверка достоверности"
    Все ссылки ведут на commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

    - Модель доверия: [LuaREADME.txt:17-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L17), [LuaHandleSynced.cpp:439-458](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L439), [LuaHandleSynced.cpp:117-146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L117), [LuaUI.cpp:128-131](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L128), [LuaVFS.cpp:99-103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L99), [LuaVFS.cpp:253-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253).
    - Таблица функций: [LuaHandleSynced.cpp:96-112](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L96), [LuaHandleSynced.cpp:447-474](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L447), [LuaLibs.cpp:23-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L23), [LuaUI.cpp:104-152](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104), [LuaMenu.cpp:70-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L70), [LuaIntro.cpp:69-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIntro.cpp#L69).
    - `LuaIO`: [LuaLibs.cpp:38-59](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L38), [LuaIO.cpp:30-47](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L30), [LuaIO.cpp:78-88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L78), [LuaIO.cpp:94-102](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L94), [LuaIO.cpp:103-107](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L103), [LuaIO.cpp:111-130](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L111), [LuaIO.cpp:133-138](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L133), [LuaIO.cpp:141-149](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L141), [LuaIO.cpp:153-162](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaIO.cpp#L153), [LuaLibs.cpp:50-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L50), [LuaLibs.cpp:50-52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L50), [LuaLibs.cpp:53-58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaLibs.cpp#L53), [loslib.cpp:90-101](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/loslib.cpp#L90), [loslib.cpp:95-103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/loslib.cpp#L95), [loslib.cpp:115-190](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/loslib.cpp#L115), [liolib.cpp:173-199](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/liolib.cpp#L173), [liolib.cpp:260-275](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/liolib.cpp#L260), [lauxlib.cpp:574-612](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/src/lauxlib.cpp#L574), [LuaUI.cpp:104-114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L104).
    - VFS: [LuaVFS.cpp:253-261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253), [VFSModes.h:6-19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6), [LuaVFS.cpp:30-46](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L30), [LuaVFS.cpp:771-804](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L771), [LuaVFS.cpp:318-319](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L318), [LuaVFS.cpp:409-410](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L409), [LuaParser.cpp:592-640](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaParser.cpp#L592).
    - LuaSocket: [LuaUI.cpp:47-51](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L47), [LuaUI.cpp:90-108](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90), [LuaMenu.cpp:58-73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaMenu.cpp#L58), [restrictions.cpp:25-49](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/luasocket/src/restrictions.cpp#L25), [GameServer.cpp:409-409](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L409), [PreGame.cpp:89-89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L89).
    - Права и `CallAsTeam`: [LuaHandleSynced.cpp:2563-2653](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2563), [LuaHandleSynced.cpp:2462-2473](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2462), [LuaUI.cpp:247-261](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L247), [LuaUtils.h:465-498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.h#L465), [LuaHandle.cpp:4582-4644](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4582), [LuaREADME.txt:17-24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L17).
    - Что можно подделать: [LuaHandleSynced.cpp:2035-2060](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2035), [LuaUnsyncedCtrl.cpp:3878-3895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3878), [LuaUnsyncedCtrl.cpp:3834-3895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3834), [LuaHandle.cpp:2517-2564](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517), [LuaHandle.cpp:2525-2551](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2525), [LuaSyncedRead.cpp:1081-1105](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1081).
    - Dev mode: [GameSetup.cpp:634-635](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L634), [LuaHandle.cpp:2462-2475](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2462), [LuaVFS.cpp:253-260](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L253).
    - Runtime-факты: `reports/runtime/probe-lua-facts.log`.

## Связанные материалы

- [modules-errors.md](modules-errors.md) — VFS/loadstring/ошибки.
- [implementation.md](implementation.md) — библиотеки и dev mode.
- [synced-vs-unsynced.md](synced-vs-unsynced.md) — права и изоляция.
- [limitations.md](limitations.md) — сводка ограничений.

## Следующий шаг

Перейдите к [отладке и профилированию Lua](debugging-performance.md).
