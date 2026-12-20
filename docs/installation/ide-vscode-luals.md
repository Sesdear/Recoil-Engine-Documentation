# IDE: VS Code, LuaLS/EmmyLua и clangd

Краткая инструкция для двух сценариев: (1) разработка игры на Lua и (2) разработка самого движка на C++ (и Lua-API). Базовая версия инструкции по редактору — [../getting-started/editor-setup.md](../getting-started/editor-setup.md).

## 1. VS Code для Lua-игры

### Расширения

- **Lua Language Server** (`sumneko.lua`) — соответствует README официальной библиотеки `recoil-lua-library` (`.luarc.json`).
- **EmmyLua** — альтернатива, которую рекомендует `doc/site/content/docs/guides/getting-started/working-with-lua.md` (библиотека аннотаций написана для EmmyLua; `emmylua-analyzer-rust`).
- Дополнительно: `EditorConfig`, `Markdown All in One`, GitLens и т. п.

Точной официальной конфигурации EmmyLua для `recoil-lua-library` в pinned-репозитории нет (`PARTIAL`); для LuaLS конфигурация приведена в README библиотеки.

??? info "Источники и проверка достоверности (расширения)"
    - `doc/site/content/docs/guides/getting-started/working-with-lua.md` L8–L17; `rts/lib/lua/include/lua.h` L19–L21; `rts/Lua/library/`; README `recoil-lua-library` (<https://github.com/beyond-all-reason/recoil-lua-library>); `doc/site/mise.toml` (LuaLS 3.15.0, lua-doc-extractor 4.2.1). Статус: `DOCUMENTED` (внешний README) / `VERIFIED_SOURCE`.

### `.luarc.json` (LuaLS)

Создайте `.luarc.json` в корне проекта игры или движка:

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

Библиотека подключается как submodule:

```bash
git submodule add https://github.com/beyond-all-reason/recoil-lua-library
```

Указывайте `runtime.version: "Lua 5.1"`, поскольку движок использует Lua 5.1 с правками Recoil (`LUA_VERSION_NUM 501`). Для файлов игры полезно указать `workspace.library` также на локальную копию `rts/Lua/library` из репозитория движка (если вы её имеете) — она содержит `Types.lua`, `Spring.lua`, `Script.lua`, `RulesSyncedCallins.lua`, `RulesUnsyncedCallins.lua`, `tracy.lua`. Блок `runtime.special` учит LuaLS воспринимать `VFS.Include`, `include` и `shard_include` как подключение модулей, чтобы автодополнение работало для файлов из `runtime.path`.

### Проверка библиотеки как в CI

```bash
lua-language-server --check rts/Lua/library \
  --configpath doc/site/luals-check.json \
  --check_out_path /tmp/lua-check.json
```

CI-workflow `check-lua.yml` и `generate-lua-library.yml` генерируют библиотеку из C++ и проверяют её LuaLS. Если ваша версия LuaLS/аннотаций ведёт себя иначе, проверяйте версии из `doc/site/mise.toml`. Ожидаемый результат запуска — отсутствие ошибок проверки и JSON-отчёт в `/tmp/lua-check.json`.

??? info "Источники и проверка достоверности (CI Lua)"
    - `.github/workflows/check-lua.yml`; `.github/workflows/generate-lua-library.yml`; `doc/site/mise.toml`. Статус: `VERIFIED_SOURCE`.

## 2. VS Code для движка (C++)

### clangd

1. Соберите проект с `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`:

   ```bash
   cmake --fresh -S . -B builddir-clang -G Ninja \
     -DCMAKE_BUILD_TYPE=DEBUG \
     -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
     -DDEBUG_MAX_WARNINGS=OFF \
     -DAI_TYPES=NATIVE
   ```

   CMake создаст `builddir-clang/compile_commands.json` с командами компиляции для `.cpp`-файлов.

2. Сгенерируйте базу для заголовков:

   ```bash
   pipx install compdb
   compdb -p builddir-clang/ list > compile_commands.json
   ```

   CMake-база не содержит записей для `.h`; `compdb` добавляет их и помещает итоговый `compile_commands.json` в корень репозитория.

3. Установите расширение **clangd** (`llvm-vs-code-extensions.vscode-clangd`) и откройте корень репозитория; `compile_commands.json` в корне будет найден.
4. Для удалённой/distrobox/WSL-среды можно проксировать `clangd` через `socat` (примеры в `building-without-docker.md`).

??? note "Внутреннее устройство движка (C++): настройка compile_commands"
    - `doc/site/content/development/building-without-docker.md` L141–L220; `CMakeLists.txt` L354–L390, L421–L430.
    - `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` включает экспорт базы; `compdb` добавляет записи для заголовков, так как CMake экспортирует только единицы трансляции.
    - Статус: `DOCUMENTED` / `VERIFIED_SOURCE`.

### Отладка (пример `.vscode/launch.json`)

В репозитории движка официального `.vscode`-шаблона нет (`PARTIAL`: пример ниже — стандартная конфигурация, не взятая из репозитория и не проверенная запуском). Создайте `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Debug spring (Linux)",
      "type": "cppdbg",
      "request": "launch",
      "program": "${workspaceFolder}/build-dbg/spring",
      "args": [
        "--isolation",
        "--isolation-dir", "${workspaceFolder}/sandbox",
        "--write-dir", "/tmp/recoil-wd",
        "--game", "RTS Starter 0.1.0",
        "--map", "Some Map 1.0"
      ],
      "stopAtEntry": false,
      "cwd": "${workspaceFolder}",
      "environment": [],
      "externalConsole": false,
      "MIMode": "gdb"
    }
  ]
}
```

Для macOS/Linux с LLDB замените `"MIMode": "lldb"` и тип отладчика на `cppdbg`/`lldb-dap` по возможностям установленного расширения; путь к бинарнику укажите фактический (при `.sdd`/CMake-сборке — `build-dbg/spring` или `build-dbg/spring-headless`). Символы должны быть в сборке (`Debug`/`RelWithDebInfo`). Подробнее об отладке — в [../getting-started/editor-setup.md](../getting-started/editor-setup.md). Ожидаемый результат: запуск останавливается на точке входа, доступны брейкпоинты в C++ и просмотр переменных.

??? info "Источники и проверка достоверности (отладка)"
    - Стандартная конфигурация `cppdbg`; официального `.vscode`-шаблона в исходниках нет (`PARTIAL`). См. также `doc/site/content/development/building-without-docker.md` L141–L220. Статус: `UNVERIFIED` для примера launch.json.

## 3. Полезные настройки VS Code

- Исключите из поиска/индексации большие каталоги сборки (`.cache`, `build-*`, `site/`) через `files.exclude`/`search.exclude`.
- Для Markdown-документации этого репозитория проверки запускаются командами из `AGENTS.md` (например, `python3 scripts/check_docs.py`, `mkdocs build`).
- Отступы: в исходниках движка используется табуляция в C++/CMake; в Lua-файлах шаблонов — табы (как в примерах движка), но стиль не является требованием движка.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| LuaLS не видит `Spring.*` | Не подключена `recoil-lua-library` или неверный `runtime.version` | Проверьте `workspace.library` и `"runtime.version": "Lua 5.1"`; перезапустите language server |
| `VFS.Include` подчёркивается как ошибка | Не настроены `runtime.special`/`runtime.path` | Добавьте `VFS.Include`/`include`/`shard_include` в `runtime.special` и `?`/`?.lua` в `runtime.path` |
| clangd не находит заголовки | В `compile_commands.json` нет записей для `.h` или файл не в корне | Запустите `compdb -p builddir-clang/ list > compile_commands.json`; откройте корень репозитория |
| clangd не запускается | Нет расширения/конфликт с C/C++ IntelliSense | Установите `clangd`, отключите лишний C++-интеллисенс, проверьте `which clangd` |
| Отладчик не останавливается | Бинарник собран в `Release` без символов или неверный путь в `launch.json` | Соберите `DEBUG`/`RELWITHDEBINFO`, проверьте `program` и наличие `.dbg`/символов |

## Технические подробности

??? note "Внутреннее устройство движка (C++): Lua-библиотека и версия языка"
    - Движок использует Lua 5.1 с правками Recoil (`LUA_VERSION_NUM 501` в `rts/lib/lua/include/lua.h` L19–L21); аннотации для LuaLS/EmmyLua генерируются из C++ и лежат в `rts/Lua/library/`.
    - `doc/site/mise.toml` фиксирует версии инструментов (LuaLS 3.15.0, lua-doc-extractor 4.2.1); CI-проверка — `.github/workflows/check-lua.yml` с конфигом `doc/site/luals-check.json`.
    - Статус: `VERIFIED_SOURCE`.

??? info "Источники и проверка достоверности"
    - `doc/site/content/development/building-without-docker.md` L141–L220, L178–L220; `CMakeLists.txt` L1–L5, L354–L390; `README.markdown`; `AGENTS.md`; `rts/lib/lua/include/lua.h` L19–L21; `doc/site/mise.toml`; `doc/site/luals-check.json`; `.github/workflows/check-lua.yml`; `.github/workflows/generate-lua-library.yml`. Статус: `VERIFIED_SOURCE` / `DOCUMENTED` / `PARTIAL` (конфигурация EmmyLua и launch.json).

??? info "Источники (pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`)"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/lib/lua/include/lua.h L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19)
    - [`doc/site/mise.toml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/mise.toml)
    - [`doc/site/luals-check.json`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/luals-check.json)
    - [`.github/workflows/check-lua.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml)
    - [`.github/workflows/generate-lua-library.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/generate-lua-library.yml)
    - [`doc/site/content/development/building-without-docker.md L141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L141)
    - [`CMakeLists.txt L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L354)
    - [`README.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown)

## Связанные материалы

- [../getting-started/editor-setup.md](../getting-started/editor-setup.md) — базовая настройка редактора.
- [build-from-source.md](build-from-source.md) — сборка и `compile_commands.json`.
- [docker-build-v2.md](docker-build-v2.md) — контейнерная сборка.
- [troubleshooting-build.md](troubleshooting-build.md) — ошибки сборки и запуска.
