# Начало работы

Раздел поможет установить движок, впервые его запустить, разобрать
командную строку, создать минимальный проект и организовать рабочий цикл.
Все примеры относятся к Recoil Engine **2026.11.11**
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

## Содержание

| Страница | Что вы получите |
|---|---|
| [first-steps.md](first-steps.md) | Понимание структуры установки, каталогов данных, `infolog.txt`, режимов изоляции/записи и первого запуска. |
| [cli.md](cli.md) | Справочник аргументов командной строки `spring` (по `--help` и `SpringApp.cpp`). |
| [hello-world.md](hello-world.md) | Минимальный проект и запуск шаблона `minimal-game`. |
| [editor-setup.md](editor-setup.md) | VS Code, языковые серверы Lua/EmmyLua, `recoil-lua-library`, clangd и отладка GDB/LLDB. |
| [workflow.md](workflow.md) | Цикл разработки: `.sdd`, перезагрузка Lua, логи, упаковка, проверка. |

## Предварительные знания

- Базовый Lua (таблицы, функции, `require`/`include`); движок использует
  Lua 5.1 с правками Recoil (`rts/lib/lua/include/lua.h` L19-L21).
- Представление о RTS: юнит, команда, ресурс, карта, фракция.
- Термины `synced`/`unsynced` (синхронизированная симуляция и локальное
  клиентское окружение) — см. [../introduction/what-is-recoil.md](../introduction/what-is-recoil.md).
- Для сборки движка — CMake, Git и компилятор C++23; см.
  [../installation/index.md](../installation/index.md).

## Типичный первый сценарий

1. Скачайте готовый архив `recoil_2026.11.11_amd64-linux.7z` (или свою
   платформу) и распакуйте его в отдельный каталог — см.
   [../installation/prebuilt.md](../installation/prebuilt.md).
2. Положите карту в `maps/` и игру (например, скопируйте
   `examples/templates/minimal-game` как `games/minimal-game.sdd`).
3. Запустите:

   ```bash
   ./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
            --game "Minimal Recoil Game 0.1.0" --map "<имя карты>"
   ```

4. Проверьте `infolog.txt` в `/tmp/recoil-wd` и сообщения в консоли.
5. Переходите к [workflow.md](workflow.md) и
   [../project-structure/directory-layout.md](../project-structure/directory-layout.md).

> Источники: `rts/System/SpringApp.cpp` L128-L164, L480-L592, L704-L750;
> `rts/System/FileSystem/DataDirLocater.cpp` L391-L444;
> `rts/System/LogOutput.cpp` L122-L127;
> `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md`
> L13-L105. `VERIFIED_SOURCE` / `DOCUMENTED`.

См. также: [../installation/index.md](../installation/index.md),
[../introduction/index.md](../introduction/index.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/lib/lua/include/lua.h L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19)
- [`rts/System/SpringApp.cpp L128`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L128)
- [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
- [`rts/System/LogOutput.cpp L122`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LogOutput.cpp#L122)
