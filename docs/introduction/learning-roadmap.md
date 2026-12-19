---
hide:
  - footer
---

# Дорожная карта обучения

Не пытайтесь прочитать всю документацию до того, как начнёте делать игру. Сначала получите маленький работающий результат, затем постепенно добавляйте новые возможности.

## Маршрут A: новичок в Recoil / Lua-разработчик игр

Это основной маршрут курса. Предварительные знания C++ не нужны.

| Шаг | Что получится |
|---|---|
| [Установка](../getting-started/first-steps.md) | Готовый движок и карта для тестов |
| [Первая игра](../tutorials/01-first-game.md) | Проект открывается и запускается |
| [Разбор первого проекта](../getting-started/hello-world.md) | Понимание папок и первая правка Lua |
| [Первый юнит](../tutorials/02-first-unit.md) | Свой объект на карте |
| [Следующие уроки](../tutorials/index.md) | Движение, интерфейс, экономика и другие механики |

**Как учиться:** прочитайте один небольшой урок, выполните действия на своём компьютере, проверьте результат. Только после этого идите дальше.

## Маршрут B: опытный программист (C++/другие движки)

??? note "Подробный маршрут для опытных разработчиков"
    Цель — быстро понять архитектуру, API и точки расширения, не тратя время
    на базовые понятия.

    1. **Архитектура**
       - [Архитектурный обзор](architecture-overview.md),
         [что такое Recoil](what-is-recoil.md),
         [возможности и ограничения](capabilities-and-limitations.md).
       - [Порядок загрузки](../project-structure/load-order.md) и
         [VFS/архивы](../project-structure/archives.md).
    2. **Конфигурация и сборка**
       - [Сборка из исходников](../installation/build-from-source.md),
         [Docker build v2](../installation/docker-build-v2.md),
         [IDE/VS Code](../installation/ide-vscode-luals.md).
       - [Конфигурация движка](../configuration/engine-config.md).
    3. **Игровая логика**
       - [Определения](../definitions/index.md): `UnitDef`, `WeaponDef`,
         `MoveDef`, `FeatureDef`, `modrules.lua`.
       - [Lua API](../lua-api/index.md) и [Lua-руководства](../lua/index.md):
         synced/unsynced, call-ins, `Script.*`, `Spring.*`.
       - [Шаблон `rts-starter`](../project-structure/templates.md) как компактный
         референс формата defs и гаджетов (исходники — в
         `examples/templates/rts-starter`).
    4. **Отладка и проверка**
       - [CLI и `--list-*`](../getting-started/cli.md),
         [настройка отладки](../getting-started/editor-setup.md),
         [типичные ошибки сборки](../installation/troubleshooting-build.md).
       - Headless-сценарии: [headless/dedicated](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/headless-and-dedicated.md).
    5. **Углубление**
       - Исходники `rts/Sim/`, `rts/Lua/`, `rts/Game/`, `rts/System/FileSystem/`.
       - Changelog и `Engine.FeatureSupport` для контроля совместимости
         ([history-and-spring.md](history-and-spring.md)).

## Маршрут C: разработчик движка (C++)

??? note "Подробный маршрут для опытных разработчиков"
    Цель — собирать, отлаживать и изменять C++-код Recoil, не ломая
    синхронизацию и совместимость.

    1. **Окружение сборки**
       - [Сборка из исходников](../installation/build-from-source.md):
         CMake ≥ 3.27, C++23, submodules, опции CMake, `Debug`/`Release`/
         `RelWithDebInfo`.
       - [Linux: Debian/Ubuntu](../installation/linux-debian-ubuntu.md),
         [другие дистрибутивы](../installation/linux-other.md),
         [Fedora](../installation/linux-fedora.md),
         [Windows](../installation/windows.md),
         [macOS (не поддерживается)](../installation/macos.md).
       - [Docker build v2](../installation/docker-build-v2.md) — основной
         воспроизводимый путь CI.
       - [IDE/VS Code и clangd/lua-language-server](../installation/ide-vscode-luals.md).
    2. **Правила проекта**
       - Прочитайте `AGENTS.md`, `AI_POLICY.md`, `contributing.md` в корне
         исходников (вне этой зоны документации; ссылки на pinned commit).
       - Соблюдайте детерминизм: изменения в synced-коде проверяйте на
         `SyncCheck`/`streflop`, тесты `BUILD_TESTING=ON`.
    3. **Изучение кода**
       - `rts/System/SpringApp.cpp`, `rts/Game/Game.cpp`,
         `rts/System/FileSystem/`, `rts/Sim/`, `rts/Lua/`,
         `rts/Rendering/`.
       - [Архитектурный обзор](architecture-overview.md) как карта.
    4. **Сборка и проверка**
       - `docker-build-v2/build.sh linux`, `--configure`/`--compile`,
         `-t tests`, `-DBUILD_TESTING=ON`, `-DCMAKE_BUILD_TYPE=DEBUG`.
       - Просмотр `infolog.txt`, `--list-*`, `--calc-checksum`,
         `spring-headless`.
       - [Troubleshooting сборки](../installation/troubleshooting-build.md).

## Что учить по ходу (минимум)

| Тема | Зачем | Где смотреть |
|---|---|---|
| Lua 5.1 | Вся игровая логика и UI; отличия от 5.4 | `rts/lib/lua/include/lua.h`; [../lua/index.md](../lua/index.md) |
| VFS и форматы архивов | Загрузка контента, зависимости, `.sdd` для разработки | [../project-structure/archives.md](../project-structure/archives.md) |
| Defs (`unitdefs`, `weapondefs`, ...) | Описание юнитов/оружия/фич | [../definitions/index.md](../definitions/index.md) |
| Call-ins и окружения | Гаджеты/виджеты и обмен между ними | [../lua/index.md](../lua/index.md), [../lua-api/index.md](../lua-api/index.md) |
| Git/CMake/Docker (для движка) | Сборка и воспроизводимость | [../installation/build-from-source.md](../installation/build-from-source.md) |
| Английский технический | Исходники, changelog, Wiki | — |

## Практические задания

1. **Hello world**: запустить `minimal-game` и найти в `infolog.txt`
   сообщения гаджета/виджета.
2. **Свой юнит**: добавить в `rts-starter` новый unitdef с существующей
   моделью/оружием и проверить его в игре.
3. **Гаджет экономики**: изменить стартовые ресурсы или периодическую
   выдачу через `GameFrame`.
4. **HUD**: вывести в `starter_hud.lua` количество юнитов/выбранных unit
   (через `Spring.GetSelectedUnits`/`GetAllUnits` с учётом прав доступа).
5. **Сборка движка**: собрать `spring-headless` через
   `docker-build-v2/build.sh` и запустить тесты.

> Технические источники перечислены ниже; DOCUMENTED / VERIFIED_SOURCE.

## Ссылки на источники (pinned commit)

??? note "Первичные источники для углублённого изучения"
    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`AI_POLICY.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/AI_POLICY.md)
    - [`contributing.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/contributing.md)
    - [`rts/System/SpringApp.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp)
    - [`rts/Game/Game.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp)
    - [`docker-build-v2/build.sh`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/docker-build-v2/build.sh)
    - [`rts/lib/lua/include/lua.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h)
    - [`doc/site/content/development/building-without-docker.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-without-docker.md)
    - [`doc/site/content/development/building-with-docker.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/development/building-with-docker.md)
    - [`README.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown)
    - [`CMakeLists.txt`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt)

<div class="lesson-nav" markdown>

[← Что такое Recoil](what-is-recoil.md){ .md-button }

[Начать установку →](../getting-started/first-steps.md){ .md-button .md-button--primary .lesson-next }

</div>
