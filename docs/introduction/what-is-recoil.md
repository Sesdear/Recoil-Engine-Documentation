---
hide:
  - footer
---

# Что такое Recoil Engine

Recoil — игровой движок для **стратегий в реальном времени (RTS)**. Это игры, в которых игрок одновременно управляет войсками, строит здания, добывает ресурсы и сражается с противниками.

Движок делает большую часть технической работы за вас. Вам не нужно с нуля программировать перемещение танков, поиск маршрутов или сетевой обмен между игроками.

## Назначение и архитектурный подход

Представьте, что хотите создать игру с танками. Вы задаёте параметры танка, его модель и правила поведения. Recoil использует эти данные, чтобы запустить игру.

Например, когда игрок приказывает танку двигаться, движок ищет маршрут. Когда танк получает урон, движок обрабатывает изменение здоровья. А решение о том, сколько у танка здоровья и в каких условиях он может быть построен, остаётся за вами.

??? note "Для опытных разработчиков: как устроен движок"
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

- Выделение юнитов, команды и поиск пути.
- Перемещение, стрельба, урон и столкновения.
- Видимость, ресурсы, сетевые матчи и повторы.

### Что нужно разработать самостоятельно

- Юниты: танки, пехоту, здания и их характеристики.
- Игровые правила: фракции, баланс и условия победы.
- Внешний вид: модели, текстуры, карты и интерфейс.

!!! tip "Пример"
    Чтобы изменить здоровье танка, достаточно поменять его характеристику в текстовом файле игры. Переписывать движок при этом не нужно.

## Типы игр, для которых подходит движок

Recoil прежде всего предназначен для RTS. На нём можно создавать собственные стратегии, модификации совместимых игр и экспериментальные режимы.

Для других жанров, например платформеров, он может быть менее удобен: многие готовые возможности ориентированы на стратегии.

??? note "Технические режимы запуска: обычный, headless и dedicated"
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

Recoil — это не готовая игра и не универсальный визуальный редактор. Для первого запуска вам понадобятся игра и карта. Модели можно создавать отдельно, например в Blender. На первых уроках мы используем готовые учебные файлы.

### Версия Lua

Lua — язык, на котором мы будем описывать и программировать игру. Recoil использует изменённую версию Lua 5.1.5. Для начала вам хватит простых переменных, таблиц и функций; разберём их на примерах.

### Платформы

Для этой версии документации существуют готовые сборки для Windows и Linux. Подробнее — [поддерживаемые платформы](platforms.md).

### Лицензия

Recoil — открытый движок. Перед распространением собственной игры ознакомьтесь с условиями [лицензии движка](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/LICENSE).

??? note "Технические ограничения и лицензия"
    **Контент и инструменты**

    Для полноценного матча требуются игра и карта. Метаданные игрового архива должны содержать обязательные поля `name` и `modtype`.

    Официальный перечень инструментов предлагает внешние редакторы: Blender с S3O Kit, Upspring, PyMapConv и SpringBoard. Не следует рассчитывать на встроенный универсальный визуальный редактор уровня Godot или Unity.

    **Версия Lua**

    Recoil использует модифицированный Lua 5.1.5, а не Lua 5.4. Перед подключением сторонней библиотеки проверьте совместимость с этой версией и ограничения конкретного Lua-окружения.

    **Платформы**

    Матрица сборки закреплённого коммита содержит Linux amd64, Linux arm64 и Windows amd64. macOS и 32-битные платформы в этой матрице отсутствуют; это не доказывает невозможность сторонней сборки.

    Подробнее: [поддерживаемые платформы](platforms.md).

    **Лицензия**

    Движок распространяется по GPL версии 2 или более поздней. Официальное руководство отдельно отмечает возможность закрытого распространения контента, например моделей и карт. Применимость требований GPL к конкретному игровому коду зависит от способа его использования и распространения; сверяйтесь с лицензией.

## Роль сообщества и экосистемы

Recoil вырос из Spring Engine 105.0. Многие старые материалы Spring могут помочь, но их нужно сверять с текущей версией. См. [историю движка](history-and-spring.md).

## См. также

- [Дорожная карта обучения](learning-roadmap.md) — следующий шаг для новичка.
- [Архитектурный обзор](architecture-overview.md) — если интересует устройство движка.
- [Возможности и ограничения](capabilities-and-limitations.md) — технические подробности.

## Ссылки на источники (pinned commit)

??? note "Версия 2026.11.11 — первичные источники и статус проверки"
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
    - [Сборка basecontent](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L1-L49)
    - [Типы оружия (WeaponDef.cpp)](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29-L40)
    - [Changelog, июнь 2025](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L10-L12)
    - [Changelog, январь 2025](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L6-L10)

    **Статус проверки:** `VERIFIED_SOURCE` для проверенных объявлений и настроек; `DOCUMENTED` для поведения, описанного в официальных руководствах. Исполняемые файлы в рамках этой редакторской проверки не запускались.


<div class="lesson-nav" markdown>

[← Введение](index.md){ .md-button }

[Дорожная карта обучения →](learning-roadmap.md){ .md-button .md-button--primary .lesson-next }

</div>
