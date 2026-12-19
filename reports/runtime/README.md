# Runtime smoke tests (2026.11.11)

Логи воспроизводимых проверок запуском официального релиза
`recoil_2026.11.11_amd64-linux.7z` (`spring-headless --version` →
`spring-headless version 2026.11.11 (Headless)`).

Все проверки выполнены скриптом `scripts/run_runtime_smoke.py`, который
копирует headless-бинарник и данные релиза во временный каталог, монтирует
проект как `games/<name>.sdd` и запускает локальный матч со встроенным
генератором пустой карты (`InitBlank=1`, `MapName=BlankTest`, start script в
скрипте). Полный лог = stdout движка + `infolog.txt` (из-за принудительного
завершения по таймауту `infolog.txt` может не содержать последних строк).

| Проверка | Команда (сокращённо) | Маркеры | Результат | Лог |
|---|---|---|---|---|
| `examples/templates/minimal-game` | `run_runtime_smoke.py --project-dir examples/templates/minimal-game --game-type "Minimal Recoil Game 0.1.0"` | `[minimal-game] synced gadget initialized`, `GameStart`, `LuaUI widget initialized`, `frame=0` | `VERIFIED_RUNTIME` (4/4 маркеров) | `minimal-game-headless.log` |
| `examples/templates/rts-starter` | `run_runtime_smoke.py --project-dir examples/templates/rts-starter --game-type "RTS Starter 0.1.0"` | `gadget initialized`, `HUD widget initialized`, `spawned` | `VERIFIED_RUNTIME` (3/3 маркеров; `aurora_builder` unitID=10432) | `rts-starter-headless.log` |

## Что именно подтверждено

- **minimal-game:** загрузка игры через `ArchiveScanner`/VFS, запуск
  `LuaRules/main.lua` + `draw.lua` через basecontent `luagadgets/gadgets.lua`,
  инициализация `Hello World`, `GameStart` (`teams=1, units=0`),
  `LuaUI/main.lua` через basecontent `LuaHandler`, загрузка виджета
  `Hello HUD`, первый симуляционный кадр (`GameFrame(0)`).
- **rts-starter:** загрузка `gamedata/{unitdefs,weapondefs,movedefs,featuredefs,modrules}.lua`,
  инициализация `Starter Gameplay` и `Starter HUD`, `GameStart` (спавн
  `aurora_builder`, `unitID=10432`, team 0, фракция aurora), `GameFrame(0)`,
  отсутствие ошибок парсинга S3O/defs в логе.

## Наблюдавшиеся нефатальные сообщения

- `[LuaUI] Error: Failed to load: BlockUserWidgets.lua` — basecontent
  `LuaHandler/config.lua` пытается загрузить
  `LuaUI/SystemWidgets/BlockUserWidgets.lua`, отсутствующий в релизном
  архиве 2026.11.11; обработчик продолжает работу, виджеты загружаются.
- `Error: Could not finalize groundFX texture atlas. Use fewer/smaller
  textures.` — возникает в headless-режиме при инициализации текстурных
  атласов без GL-контекста; матч продолжает работу.
- `Warning: [IsPathOnSpinningDisk] Error 'No such file or directory' getting
  readlink() ...` — безвредное предупреждение при копировании данных во
  временный каталог.
- `Warning: [UDPListener::TryBindSocket] opening socket on loopback address,
  other users will not be able to connect!` — smoke-запуск слушает локальный
  loopback-порт; для локального headless smoke это ожидаемо (пример:
  `reports/runtime/examples/01-hello-world.log:194`).
- `Warning: [RmlUi] No font face defined. Missing 'font-family' property.` —
  в проекте `15-game-hud` элементы `.rml` без явного `font-family` вызывают
  это предупреждение в headless-режиме (70 вхождений в объединённом логе,
  14 уникальных элементов, начиная со строки 493 `15-game-hud.log`). Виджет
  загружается и матч продолжается; для графического HUD рекомендуется явно
  задать `font-family` в RCSS.

## Практические проекты 01–26

Команда (последовательный запуск; параллельный запуск нескольких headless-
инстансов конкурирует за CPU и может не успеть за окно старта матча):

```bash
python3 scripts/smoke_all_examples.py \
  --engine-dir /tmp/opencode/engine-bin \
  --workers 1 --timeout 35 \
  --out-dir reports/runtime/examples \
  --json-out reports/runtime/examples-smoke.json
```

Результат: **26/26 проектов прошли** (`reports/runtime/examples-smoke.json`,
логи — `reports/runtime/examples/<project>.log`, суммарно 256.9 с). Для
каждого проекта подтверждено:

- `ArchiveScanner`/VFS нашли и смонтировали `modinfo.lua` и `gamedata/`;
- загружены synced-гаджеты (`Loaded SYNCED gadget: ...`) и `LuaUI`-виджет;
- движок дошёл до `finished loading and is now ingame`;
- в логах нет ошибок загрузки Lua/ассетов (кроме общих нефатальных
  сообщений, перечисленных выше).

Статусы `examples/projects/*/README.md` и сгенерированные
`docs/projects/*.md` обновлены: `VERIFIED_RUNTIME` для headless-загрузки и
инициализации Lua, `PARTIAL` для OpenGL-рендера, HUD на экране, сетевого
матча и игрового баланса на реальной карте. Попутно исправлен лишний
`yardmap` у зданий 2×2 (`"oooo oooo"` → `"oooo"`), после чего повторный
прогон затронутых проектов прошёл без предупреждений `CreateYardMap`.

## Границы проверки

Headless-режим не выполняет OpenGL-рендеринг: `DrawScreen`, `gl.*`-отрисовка
HUD, текстуры на GPU, звук и длительный бой не проверялись. Для визуальных
проверок требуется графический запуск с картой/экраном.
