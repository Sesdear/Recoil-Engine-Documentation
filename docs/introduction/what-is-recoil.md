# Что такое Recoil Engine

**Recoil Engine** — свободный игровой движок для стратегий в реальном времени (RTS). Он основан на Spring Engine 105.0 и предоставляет готовые системы управления юнитами, симуляции, рендеринга и сетевой игры.

Вам не нужно писать собственный RTS-движок с нуля. Вместо этого вы определяете юнитов, оружие, карты, правила игры и интерфейс.

| Характеристика | Значение |
|---|---|
| Язык ядра | C++23 |
| Скриптовый язык | Lua 5.1.5 с изменениями Recoil |
| Форматы игровых архивов | `.sd7`, `.sdz`, каталог `.sdd` |
| Лицензия движка | GPL-2.0-or-later |

Документация относится к версии **2026.11.11**. Технические источники закреплены за одним коммитом; список приведён в конце статьи.

## Назначение и архитектурный подход

Recoil разделяет игровой мир на два окружения выполнения кода.

| Окружение | Для чего используется | Пример |
|---|---|---|
| **Synced** (синхронизированное) | Изменение состояния симуляции | Начисление ресурсов, команды юнитам |
| **Unsynced** (локальное) | Интерфейс, ввод, визуальные эффекты | Отображение HUD, управление камерой |

В сетевом матче участники выполняют одну и ту же синхронизированную симуляцию. При одинаковых исходных данных и командах результат должен совпадать. В настройках сборки по умолчанию включены `SYNCCHECK` и `ENABLE_STREFLOP` для контроля синхронизации и воспроизводимой арифметики.

!!! note "Доступ к игровым данным"
    LuaUI обычного игрока получает ограниченный обзор мира. Наблюдатель с полным обзором может получать больше данных. LuaRules и LuaGaia имеют более широкие права; нельзя считать весь unsynced-код одинаково ограниченным.

Движок также поставляет **basecontent** — общие ресурсы и Lua-скрипты. В частности, обработчики гаджетов и виджетов реализованы на Lua, а не являются отдельной встроенной системой C++. Игра может заменять эти скрипты через виртуальную файловую систему (VFS).

Подробнее: [архитектурный обзор](architecture-overview.md) и [Lua и контексты выполнения](../lua/index.md).

## Что реализует движок, а что — игра

### Что уже реализовано

- Управление юнитами, командами и поиском пути.
- Оружие, снаряды, коллизии, видимость и радар.
- Ресурсная система, сетевая синхронизация и реплеи.
- Загрузка игрового контента и рендеринг.
- Lua API и окружения для игровой логики, интерфейса и меню.

### Что нужно разработать самостоятельно

- Юниты, вооружение, характеристики и баланс.
- Правила игры, фракции, стартовые условия и условия победы.
- Модели, текстуры, карты, звуки и анимации.
- Собственный HUD, меню и обработчики игровой логики.
- Упаковку и распространение игры, при необходимости — лобби и лаунчер.

Например, для создания нового танка не требуется реализовывать базовое перемещение и наведение с нуля. Разработчик описывает его характеристики, модель и вооружение, а дополнительные правила реализует через Lua.

Для работы с контентом см. [структуру проекта](../project-structure/directory-layout.md), [определения](../definitions/index.md) и [модели](../models/index.md). Для интерфейса — [пользовательский интерфейс](../user-interface/index.md); для сетевой части — [мультиплеер](../multiplayer/index.md).

## Типы игр, для которых подходит движок

Recoil прежде всего ориентирован на RTS в традиции Total Annihilation. На его основе можно разрабатывать самостоятельные стратегии, модификации существующих игр и экспериментальные сценарии.

Для автоматизированных задач доступны разные исполняемые файлы:

| Файл | Симуляция | Назначение |
|---|---|---|
| `spring` | Да | Обычная игра с графикой |
| `spring-headless` | Да | Запуск без рендеринга, тестирование, анализ реплеев, AI-vs-AI |
| `spring-dedicated` | Нет | Ретрансляция сетевого трафика и хостинг матчей |

!!! important "Headless и dedicated — не одно и то же"
    Dedicated не выполняет игровую симуляцию. Для проверки результатов матча, расчёта состояния игры или анализа реплея используйте симулирующий клиент, например headless.

Для шутеров, платформеров и других жанров Recoil может оказаться менее удобным: его основные подсистемы ориентированы на RTS. Это оценка пригодности, а не технический запрет.

## Ограничения, которые важно знать сразу

### Контент и инструменты

Для полноценного матча требуются игра и карта. Метаданные игрового архива должны содержать обязательные поля `name` и `modtype`.

Официальный перечень инструментов предлагает внешние редакторы: Blender с S3O Kit, Upspring, PyMapConv и SpringBoard. Не следует рассчитывать на встроенный универсальный визуальный редактор уровня Godot или Unity.

### Версия Lua

Recoil использует модифицированный Lua 5.1.5, а не Lua 5.4. Перед подключением сторонней библиотеки проверьте совместимость с этой версией и ограничения конкретного Lua-окружения.

### Платформы

Матрица сборки закреплённого коммита содержит Linux amd64, Linux arm64 и Windows amd64. macOS и 32-битные платформы в этой матрице отсутствуют; это не доказывает невозможность сторонней сборки.

Подробнее: [поддерживаемые платформы](platforms.md).

### Лицензия

Движок распространяется по GPL версии 2 или более поздней. Официальное руководство отдельно отмечает возможность закрытого распространения контента, например моделей и карт. Применимость требований GPL к конкретному игровому коду зависит от способа его использования и распространения; сверяйтесь с лицензией.

## Роль сообщества и экосистемы

Recoil развивается в экосистеме Spring и Beyond All Reason. Многие материалы Spring 105 применимы и к Recoil, но совместимость конкретных функций необходимо проверять по текущей версии движка.

См. [историю Recoil и Spring](history-and-spring.md) и [сравнение движков](comparison.md).

## См. также

Если вы только начинаете, переходите к [первому запуску](../getting-started/first-steps.md) и затем к [минимальному проекту](../getting-started/hello-world.md).

Для более глубокого изучения:

- [Архитектурный обзор](architecture-overview.md)
- [Возможности и ограничения](capabilities-and-limitations.md)
- [Структура проекта](../project-structure/directory-layout.md)
- [Дорожная карта обучения](learning-roadmap.md)

## Ссылки на источники (pinned commit)

Коммит: `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

| Что проверено | Первичный источник |
|---|---|
| Происхождение движка | [README](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L1-L9), [официальный сайт](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/_index.md#L25-L33) |
| C++23 | [CMakeLists.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1-L5) |
| Lua 5.1.5 | [lua.h](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19-L23) |
| Синхронизация и арифметика | [SYNCCHECK](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L250-L254), [streflop](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L440-L446) |
| Lua-окружения и доступ наблюдателей | [LuaREADME.txt](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L14-L35), [Widgets and Gadgets](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md) |
| Готовые RTS-подсистемы и basecontent | [Choose Recoil](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/choose-recoil.md), [Basecontent](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/basecontent.md), [ArchiveScanner.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L795-L805) |
| Headless и dedicated | [Headless and Dedicated](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/getting-started/headless-and-dedicated.md) |
| Метаданные архивов | [ArchiveScanner.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L74-L87), [валидация](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L221-L247) |
| Внешние редакторы | [Tools](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/tools.md) |
| Платформы сборки | [engine-build.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml) |
| Лицензия | [LICENSE](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/LICENSE) |

Дополнительные источники для углублённого изучения реализации:

- [Загрузка игры (Game.cpp)](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356-L480)
- [Запуск приложения (SpringApp.cpp)](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L704-L750)
- [Сборка basecontent](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L1-L50)
- [Типы оружия (WeaponDef.cpp)](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29-L40)
- [Changelog, июнь 2025](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L10-L12)
- [Changelog, январь 2025](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L6-L10)

**Статус проверки:** `VERIFIED_SOURCE` для проверенных объявлений и настроек; `DOCUMENTED` для поведения, описанного в официальных руководствах. Исполняемые файлы в рамках этой редакторской проверки не запускались.
