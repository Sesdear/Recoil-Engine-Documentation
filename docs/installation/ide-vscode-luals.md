# IDE: VS Code, LuaLS/EmmyLua и clangd

Краткая инструкция для двух сценариев: (1) разработка игры на Lua,
(2) разработка самого движка на C++ (и Lua-API). Базовая версия
инструкции по редактору — [../getting-started/editor-setup.md](../getting-started/editor-setup.md).

## 1. VS Code для Lua-игры

### Расширения

- **Lua Language Server** (`sumneko.lua`) — соответствует README
  официальной библиотеки `recoil-lua-library` (`.luarc.json`).
- **EmmyLua** — альтернатива, которую рекомендует
  `doc/site/content/docs/guides/getting-started/working-with-lua.md`
  (библиотека аннотаций написана для EmmyLua; `emmylua-analyzer-rust`).
- Дополнительно: `EditorConfig`, `Markdown All in One`, GitLens и т. п.

Точной официальной конфигурации EmmyLua для `recoil-lua-library` в
pinned-репозитории нет (`PARTIAL`); для LuaLS конфигурация приведена в
README библиотеки.

### `.luarc.json` (LuaLS)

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

Указывайте `runtime.version: "Lua 5.1"`, поскольку движок использует
Lua 5.1 с правками Recoil (`LUA_VERSION_NUM 501`). Для файлов игры
полезно указать `workspace.library` также на локальную копию
`rts/Lua/library` из репозитория движка (если вы её имеете) — она
содержит `Types.lua`, `Spring.lua`, `Script.lua`,
`RulesSyncedCallins.lua`, `RulesUnsyncedCallins.lua`, `tracy.lua`.

> Источники: `doc/site/content/docs/guides/getting-started/working-with-lua.md`
> L8-L17; `rts/lib/lua/include/lua.h` L19-L21;
> `rts/Lua/library/`; README `recoil-lua-library`
> (<https://github.com/beyond-all-reason/recoil-lua-library>);
> `doc/site/mise.toml` (LuaLS 3.15.0, lua-doc-extractor 4.2.1).
> `DOCUMENTED` (внешний README) / `VERIFIED_SOURCE`.

### Проверка библиотеки как в CI

```bash
lua-language-server --check rts/Lua/library \
  --configpath doc/site/luals-check.json \
  --check_out_path /tmp/lua-check.json
```

CI-workflow `check-lua.yml` и `generate-lua-library.yml` генерируют
библиотеку из C++ и проверяют её LuaLS. Если ваша версия LuaLS/аннотаций
ведёт себя иначе, проверяйте версии из `doc/site/mise.toml`.

> Источники: `.github/workflows/check-lua.yml`;
> `.github/workflows/generate-lua-library.yml`;
> `doc/site/mise.toml`. `VERIFIED_SOURCE`.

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
2. Сгенерируйте базу для заголовков:
   ```bash
   pipx install compdb
   compdb -p builddir-clang/ list > compile_commands.json
   ```
   (CMake-база не содержит записей для `.h`, `compdb` добавляет их.)
3. Установите расширение **clangd** (`llvm-vs-code-extensions.vscode-clangd`)
   и откройте корень репозитория; `compile_commands.json` в корне будет
   найден.
4. Для удалённой/distrobox/WSL-среды можно проксировать `clangd` через
   `socat` (примеры в `building-without-docker.md`).

> Источники: `doc/site/content/development/building-without-docker.md`
> L141-L220; `CMakeLists.txt` L354-L390, L421-L430.
> `DOCUMENTED` / `VERIFIED_SOURCE`.

### Отладка (пример `.vscode/launch.json`)

В репозитории движка официального `.vscode`-шаблона нет (`PARTIAL`:
пример ниже — стандартная конфигурация, не взятая из репозитория и не
проверенная запуском):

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

Для macOS/Linux с LLDB замените `"MIMode": "lldb"` и тип отладчика на
`cppdbg`/`lldb-dap` по возможностям установленного расширения; путь к
бинарнику укажите фактический (при `.sdd`/CMake-сборке — `build-dbg/spring`
или `build-dbg/spring-headless`). Символы должны быть в сборке
(`Debug`/`RelWithDebInfo`). Подробнее об отладке — в
[../getting-started/editor-setup.md](../getting-started/editor-setup.md).

## 3. Полезные настройки VS Code

- Исключите из поиска/индексации большие каталоги сборки (`.cache`,
  `build-*`, `site/`) через `files.exclude`/`search.exclude`.
- Для Markdown-документации этого репозитория проверки запускаются
  командами из `AGENTS.md` (например, `python3 scripts/check_docs.py`,
  `mkdocs build`).
- Отступы: в исходниках движка используется табуляция в C++/CMake;
  в Lua-файлах шаблонов — табы (как в примерах движка), но стиль не
  является требованием движка.

> Источники: `CMakeLists.txt` L1-L5; `README.markdown`;
> `AGENTS.md`; `doc/site/content/development/building-without-docker.md`
> L178-L220. `VERIFIED_SOURCE` / `DOCUMENTED`.

См. также: [build-from-source.md](build-from-source.md),
[docker-build-v2.md](docker-build-v2.md),
[../getting-started/editor-setup.md](../getting-started/editor-setup.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/lib/lua/include/lua.h L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19)
- [`doc/site/mise.toml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/mise.toml)
- [`doc/site/luals-check.json`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/luals-check.json)
- [`.github/workflows/check-lua.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml)
- [`.github/workflows/generate-lua-library.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/generate-lua-library.yml)
- [`doc/site/content/development/building-without-docker.md L141`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md#L141)
- [`CMakeLists.txt L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L354)
- [`README.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown)
