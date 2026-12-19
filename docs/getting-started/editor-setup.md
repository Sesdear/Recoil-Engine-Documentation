# Настройка редактора и отладка

Цель — автодополнение/проверка Lua для игры и C++ для движка, а также
запуск под отладчиком. Материал разделён на Lua-разработку (VS Code +
языковой сервер) и разработку движка (clangd, GDB/LLDB).

## 1. Lua: VS Code + языковой сервер

### Официальная библиотека `recoil-lua-library`

В репозитории движка есть сгенерированная Lua-библиотека
`rts/Lua/library/` (`Types.lua`, `Spring.lua`, `Script.lua`,
`RulesSyncedCallins.lua`, `RulesUnsyncedCallins.lua`, `tracy.lua` и
`generated/`). Она генерируется из C++ doc-комментариев
(`lua-doc-extractor`) и проверяется в CI через
`lua-language-server --check`.

Официальная документация движка (`working-with-lua.md`) говорит, что
библиотека типов `recoil-lua-library` написана для **EmmyLua**
(`emmylua-analyzer-rust`) и рекомендует EmmyLua language server для VS Code,
Neovim и IntelliJ; библиотеку предлагается добавить как submodule.
При этом README репозитория `recoil-lua-library` описывает использование с
**Lua Language Server (LuaLS)** и файлом `.luarc.json`:

```bash
git submodule add https://github.com/beyond-all-reason/recoil-lua-library
```

Пример `.luarc.json` из README библиотеки (внешний источник,
`DOCUMENTED`):

```json
{
  "$schema": "https://raw.githubusercontent.com/sumneko/vscode-lua/master/setting/schema.json",
  "runtime.version": "Lua 5.1",
  "completion.requireSeparator": "/",
  "runtime.path": ["?", "?.lua"],
  "workspace.library": ["recoil-lua-library"],
  "runtime.special": {
    "VFS.Include": "require",
    "include": "require",
    "shard_include": "require"
  }
}
```

Версия Lua в движке — `Lua 5.1 with Recoil-specific changes`
(`LUA_VERSION_NUM 501`), поэтому в настройках языкового сервера
указывайте Lua 5.1. В самом репозитории движка CI использует
`lua-language-server` 3.15.0 и `lua-doc-extractor` 4.2.1
(`doc/site/mise.toml`, `.github/workflows/check-lua.yml`,
`generate-lua-library.yml`).

> Источники: `rts/lib/lua/include/lua.h` L19-L21;
> `doc/site/content/docs/guides/getting-started/working-with-lua.md` L8-L17;
> `doc/site/mise.toml` (env `LUA_LANGUAGE_SERVER_VERSION`, задачи
> `lua_library`/`lua_check`); `.github/workflows/check-lua.yml` L1-L50;
> `.github/workflows/generate-lua-library.yml` L1-L60;
> `rts/Lua/library/` (список файлов);
> README `recoil-lua-library` (<https://github.com/beyond-all-reason/recoil-lua-library>).
> `VERIFIED_SOURCE` / `DOCUMENTED` (внешний README — `DOCUMENTED`, не
> проверялся установкой расширения).

### Рекомендуемые расширения VS Code

| Расширение | Назначение | Примечание |
|---|---|---|
| **Lua Language Server** (`sumneko.lua`) | Проверка/автодополнение Lua по `.luarc.json` | Официальный README библиотеки ориентирован на LuaLS |
| **EmmyLua** (`emmyLua` / `emmyLua-analyzer-rust` LSP) | Альтернативный сервер, рекомендованный `working-with-lua.md` | Настройка подключения библиотеки — по инструкции EmmyLua; в pinned-репозитории точный конфиг не приведён (`PARTIAL`) |
| **clangd** (`llvm-vs-code-extensions.vscode-clangd`) | C++ автодополнение/переходы | Нужен `compile_commands.json`; см. ниже |

Проверка библиотеки через CLI:

```bash
# Проверка сгенерированной библиотеки движка (аналог CI)
lua-language-server --check rts/Lua/library \
  --configpath doc/site/luals-check.json \
  --check_out_path /tmp/lua-check.json
```

> Источники: `doc/site/mise.toml` (задача `lua_check`);
> `.github/workflows/check-lua.yml`;
> `doc/site/content/docs/guides/getting-started/working-with-lua.md`.
> `DOCUMENTED` / `VERIFIED_SOURCE`.

### Полезные правила для проекта игры

- Храните `.luarc.json` в корне игры; указывайте `runtime.version: "Lua 5.1"`.
- Если библиотека подключена как submodule, добавьте её каталог в
  `workspace.library` (LuaLS) или в настройки библиотек EmmyLua.
- Помните о различии окружений (`synced`/`unsynced`): типы call-ins
  смотрите в `RulesSyncedCallins.lua`, `RulesUnsyncedCallins.lua`,
  `Callins`-разделах справочника [../lua-api/index.md](../lua-api/index.md).
- Сгенерированные doc-комментарии иногда содержат неточности аннотаций;
  сверяйтесь с C++ при сомнениях (`ENGINE_VERSION.md`).

## 2. C++: clangd и compile_commands.json

Документация `building-without-docker.md` рекомендует **clangd** и
`compile_commands.json`:

```bash
cmake --fresh ... -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -G Ninja ..
# после конфигурации (из корня репозитория):
compdb -p builddir-clang/ list > compile_commands.json
```

CMake генерирует `compile_commands.json` для `.cpp`, но не для заголовков;
`compdb` добавляет команды для заголовков. Для VS Code используется
расширение `clangd`. При разработке в distrobox/WSL можно пробрасывать
LSP через `socat` (примеры в `building-without-docker.md`).

> Источники: `doc/site/content/development/building-without-docker.md`
> L112-L220; `CMakeLists.txt` L354-L390 (опции сборки). `DOCUMENTED`.

## 3. Отладка GDB/LLDB

> Примечание: в репозитории движка не найдено официального скрипта/гайда
> по GDB/LLDB (поиск по `doc/site` и `tools` не выявил отдельной
> инструкции). Ниже — стандартная процедура, не проверенная запуском в этом
> окружении (`PARTIAL` / `UNVERIFIED` для конкретных команд отладки).

### Подготовка символов

1. Соберите движок в `Debug` или `RelWithDebInfo` (по умолчанию CMake
   использует `RelWithDebInfo`; см. `CMakeLists.txt` L63-L67). Для
   подробных символов:
   ```bash
   cmake --fresh -S . -B build-dbg -G Ninja \
     -DCMAKE_BUILD_TYPE=Debug -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
   cmake --build build-dbg --target spring
   ```
2. В официальных релизах `2026.11.11` символы вынесены в отдельный ассет
   `<package>-dbgsym.tar.zst` (см. `docker-build-v2/scripts/package.sh`).
   Для анализа креша можно использовать его вместе с бинарником, но
   порядок загрузки `.dbg` в GDB/LLDB здесь не проверялся.

### Запуск под отладчиком

```bash
# Linux, GDB
gdb --args ./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/wd \
      --game "RTS Starter 0.1.0" --map "Some Map 1.0"

# Linux, LLDB
lldb -- ./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/wd \
      --game "RTS Starter 0.1.0" --map "Some Map 1.0"
```

Полезные точки остановки (имена классов/функций из исходников):
`CGame::Load`, `CGame::LoadLua`, `CModInfo::Init`, `CLuaHandle::LoadCode`,
`CLuaRules::LoadHandler`, `CArchiveScanner::ScanArchive`.

- Задавайте `--write-dir` во временный каталог, чтобы не засорять
  установку и легко находить `infolog.txt`.
- Для запуска без окна/рендера используйте `spring-headless` (отладка
  симуляции) — но помните, что рендер/UI в нём не работают.
- `--safemode` использует безопасные значения конфигурации
  (`SafemodeConfigSource`), может помочь при проблемах с драйверами, но не
  заменяет отладку.
- Исключения движка (`content_error`) логируются и показываются в
  error-диалоге/консоли; смотрите `infolog.txt` и последние строки вывода
  в отладчике.

> Источники: `CMakeLists.txt` L63-L75, L284-L300; `rts/System/SpringApp.cpp`
> L488-L500, L591; `docker-build-v2/scripts/package.sh` L8-L26;
> `rts/Lua/LuaHandle.cpp` L526-L620 (имена функций/точек);
> `rts/Game/Game.cpp` L356-L480; `rts/System/FileSystem/ArchiveScanner.cpp`
> L697-L760. `PARTIAL` / `UNVERIFIED` (процедура отладки).

## 4. Отладка Lua-кода

- **Dev mode**: в start-script можно указать `LuaDevMode=1` в
  `[MODOPTIONS]` (`GameSetup.cpp` L635; `CGame::LoadLua` вызывает
  `CLuaHandle::SetDevMode`). В devmode Lua получает доступ к `VFS.RAW`
  первым (`RAW_FIRST`), а `loadstring` снова принимает байткод (см.
  changelog `2025.04`); проверять наличие можно через
  `Spring.IsDevLuaEnabled()`.
- **Логи**: `Spring.Echo(...)`, `Spring.Log(section, level, ...)` пишут в
  `infolog.txt` и консоль; уровни — `LOG.DEBUG/INFO/WARNING/ERROR` и
  т. д. (`rts/Lua/LuaUtils.cpp`).
- **Перезагрузка без выхода**: консольные команды `/luaui reload`,
  `/luarules reload` (LuaRules требует cheat + не pre-simframe; см.
  `SyncedGameCommands.cpp`). `/luaui disable|enable` и
  `/luaui <message>` также поддерживаются.
- **Песочница**: в synced-коде недоступны `io`/`os`/`debug` и случайность
  вне synced RNG; не используйте их для игровой логики.

> Источники: `rts/Game/GameSetup.cpp` L630-L640;
> `rts/Game/Game.cpp` L864-L875; `rts/Lua/LuaHandleSynced.cpp` L70-L115;
> `rts/Lua/LuaSyncedRead.cpp` L807-L817; `rts/Game/UnsyncedGameCommands.cpp`
> L2945-L2975; `rts/Game/SyncedGameCommands.cpp` L321-L400;
> `doc/site/content/changelogs/changelog-2025-04.markdown` L28-L31.
> `VERIFIED_SOURCE`.

## 5. Проверка результата

- `luac -p` для Lua-файлов (синтаксис; помните про различие версий 5.1/5.4).
- `python3 -m unittest discover -s tests -v` и `python3 scripts/check_examples.py`
  в репозитории документации (если применимо).
- Для C++: сборка целевых executable/тестов (`BUILD_TESTING=ON`).

См. также: [workflow.md](workflow.md),
[../installation/ide-vscode-luals.md](../installation/ide-vscode-luals.md),
[../lua/index.md](../lua/index.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`doc/site/mise.toml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/mise.toml)
- [`.github/workflows/check-lua.yml L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml#L1)
- [`rts/lib/lua/include/lua.h L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19)
- [`.github/workflows/generate-lua-library.yml L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/generate-lua-library.yml#L1)
- [`doc/site/luals-check.json`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/luals-check.json)
- [`doc/site/content/development/building-without-docker.md L112`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L112)
- [`CMakeLists.txt L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L354)
- [`rts/System/SpringApp.cpp L488`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L488)
- [`rts/Lua/LuaHandle.cpp L526`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L526)
- [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)
- [`rts/System/FileSystem/ArchiveScanner.cpp L697`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L697)
- [`rts/Lua/LuaUtils.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUtils.cpp)
- [`rts/Game/GameSetup.cpp L630`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameSetup.cpp#L630)
- [`rts/Lua/LuaHandleSynced.cpp L70`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L70)
- [`rts/Lua/LuaSyncedRead.cpp L807`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L807)
- [`rts/Game/UnsyncedGameCommands.cpp L2945`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L2945)
- [`rts/Game/SyncedGameCommands.cpp L321`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L321)
- [`doc/site/content/changelogs/changelog-2025-04.markdown L28`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown#L28)
