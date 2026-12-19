---
title: Документация Recoil Engine
hide:
  - navigation
  - toc
---

# Recoil Engine — техническая документация

Добро пожаловать в документацию игрового движка **Recoil Engine**. Материал
привязан к релизу **2026.11.11** ([commit `bf703434...`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00),
ветка `rel2611`). Документация универсальна: она описывает возможности самого
движка и публичный API, а не конкретную RTS-игру.

## С чего начать

Выберите маршрут в зависимости от задачи:

<div class="grid cards" markdown>

- :material-play-circle-outline: **[Начать изучение](introduction/learning-roadmap.md)**

    Что такое Recoil Engine, история и связь со Spring Engine, архитектура,
    платформы, отличия от других движков и дорожная карта.

- :material-rocket-launch-outline: **[Создать первую игру](getting-started/first-steps.md)**

    Установка готовой сборки или сборка из исходников, первый запуск, CLI,
    VS Code + LuaLS, структура проекта и шаблоны.

- :material-code-braces: **[Изучить Lua API](lua-api/index.md)**

    Полный справочник: 1674 записи (call-outs, методы, call-in'ы), контексты
    выполнения, параметры, возвраты, значения по умолчанию, алфавитный указатель.

- :material-language-lua: **[Курс Lua и контексты](lua/index.md)**

    Синтаксис Lua в Recoil, `LuaRules`, `LuaUI`, `LuaGaia`, `LuaMenu`,
    `LuaIntro`, Unit Scripts, synced/unsynced, `SYNCED`, RmlUi, ограничения.

- :material-cube-outline: **[Работать с моделями](models/index.md)**

    Форматы S3O/3DO/glTF/Assimp, полная бинарная спецификация S3O,
    Python/C++ инструменты, Blender-пайплайн, текстуры и материалы.

- :material-palette-outline: **[Создать интерфейс](user-interface/index.md)**

    Widgets, Gadgets, HUD, меню, мини-карта, RmlUi (RML/RCSS + Lua),
    OpenGL API, ввод и камера.

- :material-account-group-outline: **[Multiplayer](multiplayer/index.md)**

    Архитектура сети, протокол, dedicated/headless, replays, desync,
    безопасность и построение инфраструктуры RTS.

- :material-speedometer: **[Оптимизировать игру](performance/index.md)**

    Производительность на уровнях контента, Lua, настроек движка, архитектуры
    игры и C++, Tracy, методика бенчмарков.

- :material-sitemap-outline: **[Изучить архитектуру движка](engine-internals/index.md)**

    Точка входа, жизненный цикл, game/simulation/render loop, события,
    команды, Lua bindings, VFS, память, потоки, точки расширения.

- :material-folder-open-outline: **[Готовые примеры](projects/index.md)**

    26 практических проектов от Hello World до минимальной RTS с двумя
    фракциями (все прошли headless runtime smoke в 2026.11.11), шаблоны
    проектов, cookbook и tutorials.

- :material-lifebuoy: **[Решить техническую проблему](troubleshooting/index.md)**

    Отладка, infolog, ошибки Lua/C++, падения, чёрные текстуры, проблемы
    моделей/анимаций/оружия/desync и каталог ограничений.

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

Документация разделяет подтверждённые факты и непроверенные предположения.
Используются статусы `VERIFIED_RUNTIME`, `VERIFIED_SOURCE`, `VERIFIED_TEST`,
`DOCUMENTED`, `PARTIAL`, `UNVERIFIED`, `EXPERIMENTAL`, `DEPRECATED`, `REMOVED`,
`UNSUPPORTED`. Полные метрики покрытия и известные пробелы — в
[COVERAGE.md](https://github.com/Sesdear/Recoil-Engine-Documentation-/blob/main/COVERAGE.md)
(локально: `COVERAGE.md`, `inventory/coverage.json`,
`reports/KNOWN_GAPS.md`).

**Версия движка:** 2026.11.11 · **Commit:** `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` ·
**Исходники:** [beyond-all-reason/RecoilEngine](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00)
