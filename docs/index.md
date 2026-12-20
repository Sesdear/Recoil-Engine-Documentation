---
title: Документация Recoil Engine
hide:
  - navigation
  - toc
---

# Recoil Engine — техническая документация

Хотите сделать свою RTS? Начните с [первых шагов](getting-started/first-steps.md): установите движок, откройте тестовую карту и запустите учебную игру. Затем добавьте [первый юнит](tutorials/02-first-unit.md). C++ для этого не нужен.

Добро пожаловать в документацию игрового движка **Recoil Engine**. Материал привязан к релизу **2026.11.11** ([commit `bf703434...`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00), ветка `rel2611`). Документация универсальна: она описывает возможности самого движка и публичный API, а не конкретную RTS-игру.

## Выберите маршрут

<div class="grid cards" markdown>

- :material-account-outline: **Я новичок**

    C++ не нужен. Начните с [первых шагов и установки](getting-started/first-steps.md), пройдите [курс для начинающих](getting-started/index.md) и [пошаговые уроки](tutorials/index.md) до первого юнита и собственной игры.

- :material-language-lua: **Я Lua-разработчик**

    [Lua и контексты выполнения](lua/index.md) (synced/unsynced, `LuaRules`, `LuaUI`, RmlUi), [справочник Lua API](lua-api/index.md), [определения](definitions/index.md), [готовые рецепты](cookbook/index.md) и [проекты](projects/index.md).

- :material-code-braces: **Я C++-разработчик**

    [Архитектурный обзор](introduction/architecture-overview.md), [сборка из исходников](installation/index.md), [внутренняя архитектура](engine-internals/index.md), [разработка движка](engine-development/index.md), [отладка](debugging/index.md) и [производительность](performance/index.md).

</div>

## С чего начать по задачам

- **Создать первую игру:** [Первые шаги](getting-started/first-steps.md) → [Урок 01](tutorials/01-first-game.md) → [Hello World](getting-started/hello-world.md) → [Урок 02](tutorials/02-first-unit.md).
- **Разобраться в архитектуре:** [Что такое Recoil](introduction/what-is-recoil.md) → [Архитектурный обзор](introduction/architecture-overview.md) → [Engine Internals](engine-internals/index.md).
- **Работать с контентом:** [Модели](models/index.md), [Текстуры](textures/index.md), [Анимации](animations/index.md), [Карты](maps/index.md).
- **Решить конкретную задачу:** [Cookbook](cookbook/index.md), [Troubleshooting](troubleshooting/index.md), [Глоссарий](glossary/index.md).

## Быстрый доступ по темам

<div class="grid cards" markdown>

- :material-play-circle-outline: **[Начать изучение](getting-started/index.md)**

    Пошаговый маршрут для новичка: установка, первая игра, первый юнит и игровые механики.

- :material-rocket-launch-outline: **[Создать первую игру](getting-started/first-steps.md)**

    Готовая сборка, карта, редактор и учебный проект. C++ не требуется.

- :material-code-braces: **[Изучить Lua API](lua-api/index.md)**

    Полный справочник: 1674 записи (call-outs, методы, call-in'ы), контексты выполнения, параметры, возвраты, значения по умолчанию, алфавитный указатель.

- :material-language-lua: **[Курс Lua и контексты](lua/index.md)**

    Синтаксис Lua в Recoil, `LuaRules`, `LuaUI`, `LuaGaia`, `LuaMenu`, `LuaIntro`, Unit Scripts, synced/unsynced, `SYNCED`, RmlUi, ограничения.

- :material-cube-outline: **[Работать с моделями](models/index.md)**

    Форматы S3O/3DO/glTF/Assimp, полная бинарная спецификация S3O, Python/C++ инструменты, Blender-пайплайн, текстуры и материалы.

- :material-palette-outline: **[Создать интерфейс](user-interface/index.md)**

    Widgets, Gadgets, HUD, меню, мини-карта, RmlUi (RML/RCSS + Lua), OpenGL API, ввод и камера.

- :material-account-group-outline: **[Multiplayer](multiplayer/index.md)**

    Архитектура сети, протокол, dedicated/headless, replays, desync, безопасность и построение инфраструктуры RTS.

- :material-speedometer: **[Оптимизировать игру](performance/index.md)**

    Производительность на уровнях контента, Lua, настроек движка, архитектуры игры и C++, Tracy, методика бенчмарков.

- :material-sitemap-outline: **[Изучить архитектуру движка](engine-internals/index.md)**

    Точка входа, жизненный цикл, game/simulation/render loop, события, команды, Lua bindings, VFS, память, потоки, точки расширения.

- :material-folder-open-outline: **[Готовые примеры](projects/index.md)**

    26 практических проектов от Hello World до минимальной RTS с двумя фракциями (все прошли headless runtime smoke в 2026.11.11), шаблоны проектов, cookbook и tutorials.

- :material-lifebuoy: **[Решить техническую проблему](troubleshooting/index.md)**

    Отладка, infolog, ошибки Lua/C++, падения, чёрные текстуры, проблемы моделей/анимаций/оружия/desync и каталог ограничений.

</div>

## Ключевые разделы

| Раздел | Содержимое |
|---|---|
| [Введение](introduction/index.md) | Назначение, история, платформы, архитектура, сравнение, ограничения, дорожная карта |
| [Установка и сборка](installation/index.md) | Linux (Fedora, Debian/Ubuntu), Windows, Docker, CMake, Debug/Release, IDE |
| [Структура проекта](project-structure/index.md) | Директории, точки входа, VFS, загрузка, упаковка, шаблоны |
| [Lua и контексты](lua/index.md) | Учебный курс, контексты, synced/unsynced, Lua↔C++, песочница |
| [Справочник Lua API](lua-api/index.md) | Call-outs, call-in'ы, константы, пространства имён, алфавитный указатель |
| [Определения](definitions/unitdefs/index.md) | `UnitDefs`, `WeaponDefs`, `FeatureDefs`, `MoveDefs` |
| [Юниты](units/index.md), [Оружие](weapons/index.md), [Снаряды](projectiles/index.md), [Features](features/index.md) | Игровые объекты, оружие, урон, снаряды, обломки |
| [Модели](models/index.md), [Текстуры](textures/index.md), [Материалы](materials/index.md) | Форматы, S3O, Blender, атласы, team color |
| [Рендеринг](rendering/index.md), [Шейдеры](shaders/index.md) | Pipeline, OpenGL, Lua `gl`, GLSL, UBO, примеры |
| [Анимации](animations/index.md) | Unit Scripts, Lua/COB, pieces, call-in'ы, примеры |
| [Коллизии](collision/index.md), [Физика](physics/index.md), [Передвижение](movement/index.md), [Pathfinding](pathfinding/index.md) | MoveDefs, QTPFS, столкновения, MoveCtrl |
| [Карты](maps/index.md), [Ландшафт](terrain/index.md) | SMF, MapInfo, деформация, создание карт |
| [Экономика](economy/index.md), [Строительство](construction/index.md), [Механики](game-mechanics/index.md), [AI](artificial-intelligence/index.md) | Ресурсы, заводы, режимы, боты |
| [UI](user-interface/index.md), [Widgets](widgets/index.md), [Gadgets](gadgets/index.md) | HUD, RmlUi, события, ввод |
| [Звук](audio/index.md) | Форматы, SoundDefs, каналы, Lua API |
| [Multiplayer](multiplayer/index.md), [Сеть](networking/index.md) | Протокол, dedicated, replays, desync, безопасность |
| [Engine Internals](engine-internals/index.md), [Многопоточность](multithreading/index.md), [Память](memory-management/index.md) | C++ архитектура, потоки, аллокаторы, GC |
| [Производительность](performance/index.md), [Бенчмарки](benchmarks/index.md) | Оптимизация, профилирование, воспроизводимые сценарии |
| [Файловые форматы](file-formats/index.md), [Конфигурация](configuration/index.md) | VFS, архивы, SMF, `springsettings.cfg`, команды |
| [Инструменты](tools/index.md), [Отладка](debugging/index.md), [Troubleshooting](troubleshooting/index.md) | Каталог инструментов, логи, ошибки, решения |
| [Разработка движка](engine-development/index.md) | Сборка, стиль, добавление API/параметров/команд, тесты, upstream |
| [Tutorials](tutorials/index.md), [Cookbook](cookbook/index.md), [Проекты](projects/index.md) | Пошаговые уроки, рецепты, 26 проектов |
| [Миграция](migration/index.md), [Ограничения](limitations/index.md), [Глоссарий](glossary/index.md) | Spring→Recoil, 2025→2026, лимиты, термины |

## Статус и достоверность

Документация разделяет подтверждённые факты и непроверенные предположения. Используются статусы `VERIFIED_RUNTIME`, `VERIFIED_SOURCE`, `VERIFIED_TEST`, `DOCUMENTED`, `PARTIAL`, `UNVERIFIED`, `EXPERIMENTAL`, `DEPRECATED`, `REMOVED`, `UNSUPPORTED`. Расшифровка — в [разделе «Введение»](introduction/index.md#как-читать-статусы-источников).

Полные метрики покрытия и известные пробелы — в [COVERAGE.md](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/COVERAGE.md) (локально: `COVERAGE.md`, `inventory/coverage.json`, `reports/KNOWN_GAPS.md`).

**Версия движка:** 2026.11.11 · **Commit:** `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` · **Исходники:** [beyond-all-reason/RecoilEngine](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00)
