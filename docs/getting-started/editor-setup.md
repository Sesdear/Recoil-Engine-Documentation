# Настройка редактора и отладка

Страница помогает настроить автодополнение и проверку кода для Lua-игры и C++-движка, а также запустить игру под отладчиком. Материал разделён на Lua-разработку (VS Code + языковой сервер) и разработку движка (clangd, GDB/LLDB).

Если вы делаете только игру на Lua, начните с раздела [«Lua: VS Code + языковой сервер»](#1-lua-vs-code--языковой-сервер). Разделы про C++ и отладчик понадобятся, если вы меняете сам движок.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` / `DOCUMENTED` для настроек и исходников; `PARTIAL` / `UNVERIFIED` для процедуры GDB/LLDB и точной настройки EmmyLua.

## 1. Lua: VS Code + языковой сервер

### Официальная библиотека `recoil-lua-library`

В репозитории движка есть сгенерированная Lua-библиотека `rts/Lua/library/` (`Types.lua`, `Spring.lua`, `Script.lua`, `RulesSyncedCallins.lua`, `RulesUnsyncedCallins.lua`, `tracy.lua` и `generated/`). Она генерируется из C++ doc-комментариев (`lua-doc-extractor`) и проверяется в CI через `lua-language-server --check`.

Официальная документация движка (`working-with-lua.md`) говорит, что библиотека типов `recoil-lua-library` написана для **EmmyLua** (`emmylua-analyzer-rust`) и рекомендует EmmyLua language server для VS Code, Neovim и IntelliJ; библиотеку предлагается добавить как submodule.

При этом README репозитория `recoil-lua-library` описывает использование с **Lua Language Server (LuaLS)** и файлом `.luarc.json`:

```bash
git submodule add https://github.com/beyond-all-reason/recoil-lua-library
```

Пример `.luarc.json` из README библиотеки (внешний источник, `DOCUMENTED`):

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

Версия Lua в движке — `Lua 5.1 with Recoil-specific changes` (`LUA_VERSION_NUM 501`), поэтому в настройках языкового сервера указывайте **Lua 5.1**. В самом репозитории движка CI использует `lua-language-server` 3.15.0 и `lua-doc-extractor` 4.2.1 (`doc/site/mise.toml`, `.github/workflows/check-lua.yml`, `generate-lua-library.yml`).

### Рекомендуемые расширения VS Code

| Расширение | Назначение | Примечание |
|---|---|---|
| **Lua Language Server** (`sumneko.lua`) | Проверка/автодополнение Lua по `.luarc.json` | Официальный README библиотеки ориентирован на LuaLS |
| **EmmyLua** (`emmyLua` / `emmyLua-analyzer-rust` LSP) | Альтернативный сервер, рекомендованный `working-with-lua.md` | Настройка подключения библиотеки — по инструкции EmmyLua; в pinned-репозитории точный конфиг не приведён (`PARTIAL`) |
| **clangd** (`llvm-vs-code-extensions.vscode-clangd`) | C++ автодополнение/переходы | Нужен `compile_commands.json`; см. ниже |

Проверка библиотеки через CLI (аналог CI):

```bash
# Проверка сгенерированной библиотеки движка (аналог CI)
lua-language-server --check rts/Lua/library \
  --configpath doc/site/luals-check.json \
  --check_out_path /tmp/lua-check.json
```

### Полезные правила для проекта игры

- Храните `.luarc.json` в корне игры; указывайте `runtime.version: "Lua 5.1"`.
- Если библиотека подключена как submodule, добавьте её каталог в `workspace.library` (LuaLS) или в настройки библиотек EmmyLua.
- Помните о различии окружений (`synced`/`unsynced`): типы call-ins смотрите в `RulesSyncedCallins.lua`, `RulesUnsyncedCallins.lua`, `Callins`-разделах справочника [Lua API](../lua-api/index.md).
- Сгенерированные doc-комментарии иногда содержат неточности аннотаций; сверяйтесь с C++ при сомнениях (`ENGINE_VERSION.md`).

## 2. C++: clangd и compile_commands.json

Документация `building-without-docker.md` рекомендует **clangd** и `compile_commands.json`:

```bash
cmake --fresh ... -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -G Ninja ..
# после конфигурации (из корня репозитория):
compdb -p builddir-clang/ list > compile_commands.json
```

CMake генерирует `compile_commands.json` для `.cpp`, но не для заголовков; `compdb` добавляет команды для заголовков. Для VS Code используется расширение `clangd`. При разработке в distrobox/WSL можно пробрасывать LSP через `socat` (примеры в `building-without-docker.md`).

??? note "Внутреннее устройство движка (C++)"
    - `doc/site/content/development/building-without-docker.md` L112–L220 — рекомендации по clangd, `compdb` и LSP в distrobox/WSL.
    - `CMakeLists.txt` L354–L390 — опции сборки, связанные с `compile_commands.json`.

## 3. Отладка GDB/LLDB

!!! warning "Не проверено запуском"
    В репозитории движка не найдено официального скрипта/гайда по GDB/LLDB (поиск по `doc/site` и `tools` не выявил отдельной инструкции). Ниже — стандартная процедура, не проверенная запуском в этом окружении (`PARTIAL` / `UNVERIFIED` для конкретных команд отладки).

### Подготовка символов

1. Соберите движок в `Debug` или `RelWithDebInfo` (по умолчанию CMake использует `RelWithDebInfo`; см. `CMakeLists.txt` L63–L67). Для подробных символов:

    ```bash
    cmake --fresh -S . -B build-dbg -G Ninja \
      -DCMAKE_BUILD_TYPE=Debug -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
    cmake --build build-dbg --target spring
    ```

2. В официальных релизах `2026.11.11` символы вынесены в отдельный ассет `<package>-dbgsym.tar.zst` (см. `docker-build-v2/scripts/package.sh`). Для анализа креша можно использовать его вместе с бинарником, но порядок загрузки `.dbg` в GDB/LLDB здесь не проверялся.

### Запуск под отладчиком

```bash
# Linux, GDB
gdb --args ./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/wd \
      --game "RTS Starter 0.1.0" --map "Some Map 1.0"

# Linux, LLDB
lldb -- ./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/wd \
      --game "RTS Starter 0.1.0" --map "Some Map 1.0"
```

Полезные точки остановки (имена классов/функций из исходников): `CGame::Load`, `CGame::LoadLua`, `CModInfo::Init`, `CLuaHandle::LoadCode`, `CLuaRules::LoadHandler`, `CArchiveScanner::ScanArchive`.

- Задавайте `--write-dir` во временный каталог, чтобы не засорять установку и легко находить `infolog.txt`.
- Для запуска без окна/рендера используйте `spring-headless` (отладка симуляции) — но помните, что рендер/UI в нём не работают.
- `--safemode` использует безопасные значения конфигурации (`SafemodeConfigSource`), может помочь при проблемах с драйверами, но не заменяет отладку.
- Исключения движка (`content_error`) логируются и показываются в error-диалоге/консоли; смотрите `infolog.txt` и последние строки вывода в отладчике.

## 4. Отладка Lua-кода

- **Dev mode**: в start-script можно указать `LuaDevMode=1` в `[MODOPTIONS]` (`GameSetup.cpp` L635; `CGame::LoadLua` вызывает `CLuaHandle::SetDevMode`). В devmode Lua получает доступ к `VFS.RAW` первым (`RAW_FIRST`), а `loadstring` снова принимает байткод (см. changelog `2025.04`); проверять наличие можно через `Spring.IsDevLuaEnabled()`.
- **Логи**: `Spring.Echo(...)`, `Spring.Log(section, level, ...)` пишут в `infolog.txt` и консоль; уровни — `LOG.DEBUG/INFO/WARNING/ERROR` и т. д. (`rts/Lua/LuaUtils.cpp`).
- **Перезагрузка без выхода**: консольные команды `/luaui reload`, `/luarules reload` (LuaRules требует cheat + не pre-simframe; см. `SyncedGameCommands.cpp`). `/luaui disable|enable` и `/luaui <message>` также поддерживаются.
- **Песочница**: в synced-коде недоступны `io`/`os`/`debug` и случайность вне synced RNG; не используйте их для игровой логики.

??? note "Внутреннее устройство движка (C++)"
    - `rts/Game/GameSetup.cpp` L630–L640 — чтение `LuaDevMode` из `[MODOPTIONS]`.
    - `rts/Game/Game.cpp` L864–L875 — вызов `CLuaHandle::SetDevMode` при загрузке Lua.
    - `rts/Lua/LuaHandleSynced.cpp` L70–L115 — ограничения песочницы synced-окружения.
    - `rts/Lua/LuaSyncedRead.cpp` L807–L817 — `Spring.IsDevLuaEnabled()`.
    - `rts/Game/UnsyncedGameCommands.cpp` L2945–L2975 — команды `/luaui`.
    - `rts/Game/SyncedGameCommands.cpp` L321–L400 — команды `/luarules`, включая reload.
    - `doc/site/content/changelogs/changelog-2025-04.markdown` L28–L31 — возвращение приёма байткода `loadstring` в devmode.
    - `rts/Lua/LuaUtils.cpp` — `Spring.Log` и уровни логирования.

## 5. Проверка результата

- `luac -p` для Lua-файлов (синтаксис; помните про различие версий 5.1/5.4).
- `python3 -m unittest discover -s tests -v` и `python3 scripts/check_examples.py` в репозитории документации (если применимо).
- Для C++: сборка целевых executable/тестов (`BUILD_TESTING=ON`).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Языковой сервер ругается на синтаксис Lua 5.4 | в `.luarc.json` указана неверная версия | установите `"runtime.version": "Lua 5.1"` |
| Нет автодополнения `Spring.*` | библиотека не подключена или путь неверный | добавьте `recoil-lua-library` в `workspace.library` (LuaLS) или настройки EmmyLua |
| clangd не находит заголовки | нет `compile_commands.json` для заголовков | соберите с `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` и выполните `compdb` |
| В отладчике нет символов | сборка без отладочной информации | соберите `Debug`/`RelWithDebInfo` или используйте `-dbgsym` ассет |
| `/luarules reload` не работает | не включён cheat или команда ранее первого кадра | включите `/cheat`, запускайте после старта симуляции |
| Dev-mode меняет поведение Lua | включён `LuaDevMode=1` | проверяйте `Spring.IsDevLuaEnabled()`; не используйте devmode в сетевых тестах |

## Технические подробности

??? info "Источники и проверка достоверности"
    - `VERIFIED_SOURCE` / `DOCUMENTED` для библиотеки и настроек редактора; `PARTIAL` / `UNVERIFIED` для процедуры отладки GDB/LLDB.
    - Источники: `rts/lib/lua/include/lua.h` L19–L21; `doc/site/content/docs/guides/getting-started/working-with-lua.md` L8–L17; `doc/site/mise.toml` (env `LUA_LANGUAGE_SERVER_VERSION`, задачи `lua_library`/`lua_check`); `.github/workflows/check-lua.yml` L1–L50; `.github/workflows/generate-lua-library.yml` L1–L60; `rts/Lua/library/`; README `recoil-lua-library` (<https://github.com/beyond-all-reason/recoil-lua-library>); `CMakeLists.txt` L63–L75, L284–L300; `rts/System/SpringApp.cpp` L488–L500, L591; `docker-build-v2/scripts/package.sh` L8–L26; `rts/Lua/LuaHandle.cpp` L526–L620; `rts/Game/Game.cpp` L356–L480; `rts/System/FileSystem/ArchiveScanner.cpp` L697–L760.
    - Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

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

## Связанные материалы

- [Рабочий цикл и отладка](workflow.md)
- [IDE: VS Code, LuaLS/EmmyLua и clangd](../installation/ide-vscode-luals.md)
- [Lua и контексты выполнения](../lua/index.md)
- [Справочник Lua API](../lua-api/index.md)
- [Отладка и диагностика](../debugging/index.md)
- [Сборка из исходников](../installation/build-from-source.md)

## Следующий шаг

Разберитесь, где движок ищет данные и журналы при первом запуске: переходите к [справочнику первого запуска](launch-reference.md).

<div class="lesson-nav" markdown>

[← Командная строка движка](cli.md){ .md-button }

[Далее: Справочник первого запуска →](launch-reference.md){ .md-button .md-button--primary .lesson-next }

</div>
