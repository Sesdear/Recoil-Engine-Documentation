# Что такое Recoil Engine

**Recoil Engine** — открытый игровой движок для масштабных RTS (real-time
strategy), форк и продолжение Spring Engine версии 105.0
(`README.markdown` L1-L9). Движок написан на C++23 и предоставляет игровую
логику через встроенный Lua 5.1 с изменениями Recoil; игры обычно
распространяются как архивы `.sd7`, `.sdz` или каталоги `.sdd`.

> Источники: `README.markdown` L1-L9; `CMakeLists.txt` L1-L5 (C++23);
> `rts/lib/lua/include/lua.h` L19-L21 (`Lua 5.1 with Recoil-specific changes`,
> `LUA_VERSION_NUM 501`); `doc/site/content/_index.md` L29 (hard fork from
> 105 tree). `VERIFIED_SOURCE` / `DOCUMENTED`.

## Назначение и архитектурный подход

Recoil концентрируется на **управлении юнитами, симуляции и рендеринге**, а
не на предоставлении готовой игры «из коробки». Официальный гайд прямо
говорит: «Recoil's focus as an engine is unit management and rendering.
Pretty much everything else is up to you» (`basecontent.md`).

Движок построен вокруг детерминированной симуляции (`synced`) и отдельного
клиентского окружения (`unsynced`):

- **Synced-симуляция** выполняется всеми участниками матча и должна давать
  одинаковый результат; для этого включены `SYNCCHECK` и `streflop`
  (программная/контролируемая арифметика), а сетевой протокол и команды
  синхронизируются.
- **Unsynced-окружение** отвечает за интерфейс, ввод, отрисовку и локальные
  эффекты. Wiджеты LuaUI видят только доступные игроку данные (LoS/радар), а
  synced-гаджеты LuaRules имеют полный доступ к симуляции.
- **Basecontent** (`springcontent.sdz` и др.) поставляется вместе с движком и
  подключается автоматически к играм; он содержит базовые обработчики
  Lua-аддонов и определения по умолчанию, которые игра может переопределить
  через VFS.

> Источники: `doc/site/content/docs/guides/getting-started/basecontent.md` L10-L14;
> `doc/site/content/docs/guides/getting-started/widgets-and-gadgets.md` L9-L14;
> `CMakeLists.txt` L250-L254, L440-L446; `rts/Lua/LuaREADME.txt` L14-L35;
> `rts/System/FileSystem/ArchiveScanner.cpp` L795-L805 (автозависимость
> `Spring content v1`). `DOCUMENTED` / `VERIFIED_SOURCE`.

## Что реализует движок, а что — игра

| Область | Движок Recoil | Разработчик игры |
|---|---|---|
| Симуляция | Единицы, оружие, снаряды, физика/коллизии, движение, ресурсная модель, команды, pathfinding, LoS/радар, synced-сеть, реплеи | Баланс, правила (modrules), типы юнитов/оружия, игровые режимы, победы/поражения, стартовые условия |
| Расширение логики | Загрузчик Lua-окружений (`LuaRules`, `LuaUI`, `LuaGaia`, `LuaIntro`, `LuaMenu`), C++ API и Lua API | `LuaRules/main.lua`, `LuaRules/draw.lua`, гаджеты, виджеты, `gamedata/*`, скрипты юнитов |
| Контент | Загрузка и рендеринг моделей (S3O/3DO/glTF/Assimp), текстур, шейдеров, карт, звуков; basecontent | Модели, текстуры, иконки, карты/предоставление карт, звуки, описание фракций, баланс |
| Интерфейс | Базовые консоль/миникарта/ресурсная панель, OpenGL-биндинги, встроенный RmlUi | Собственный HUD/меню, виджеты, RML/RCSS-документы |
| Сеть | Клиент/сервер, хост, dedicated, синхронизация, реплеи | Лобби/стартовые скрипты, правила мод-опций, распространение контента |
| Инструменты | `unitsync`, `pr-downloader`, сборка движка, `spring-headless`/`spring-dedicated` | Сборка контента, упаковка `.sd7/.sdz`, локализация, лаунчер/лобби |

> Источники: `doc/site/content/docs/guides/getting-started/basecontent.md` L10-L14;
> `doc/site/content/_index.md` L29 (RTS-движок с Lua API);
> `doc/site/content/articles/choose-recoil.md` L11-L20 (встроенные RTS-подсистемы
> и GPL);
> `rts/Game/Game.cpp` L356-L480 (этапы загрузки карты, defs, интерфейса, Lua);
> `rts/System/SpringApp.cpp` L704-L750 (выбор игры/карты и запуск);
> `cont/base/CMakeLists.txt` L1-L50 (сборка basecontent-архивов). `VERIFIED_SOURCE` / `DOCUMENTED`.

## Типы игр, для которых подходит движок

- **Классические Total Annihilation-подобные RTS**: большой масштаб,
  потоки юнитов, экономика металла/энергии, фабрики, апгрейды, артиллерия,
  щиты, транспорт — движок уже содержит соответствующие сущности и API.
- **Total conversion / самостоятельные игры**: движок используется как
  платформа, а весь контент и правила задаются игрой (примеры сообщества:
  Beyond All Reason, Zero-K и др. — `_index.md` L16-L30).
- **Моды и расширения существующих игр**: механика описывается
  гаджетами/виджетами, контент переопределяется через VFS и зависимости
  архивов.
- **Сценарии, симуляции и автоматизация**: `spring-headless` и
  `spring-dedicated` позволяют прогонять симуляцию без рендера, собирать
  данные из реплеев и проводить AI-vs-AI матчи.
- **Менее подходящие жанры**: шутеры от первого лица, MMO с единым
  серверным миром, 2D-платформеры и т. п. — движок не предоставляет для них
  специализированных подсистем; это не запрещено технически, но выходит за
  рамки его назначения.

> Источники: `doc/site/content/docs/guides/getting-started/headless-and-dedicated.md`
> L7-L36; `doc/site/content/docs/guides/getting-started/unit-types-basics.md` L1-L40;
> `doc/site/content/_index.md` L16-L30; `rts/Sim/Weapons/WeaponDef.cpp` L29-L40
> (типы оружия). `DOCUMENTED` / `VERIFIED_SOURCE`.

## Ограничения, которые важно знать сразу

- **Лицензия GPL**: движок распространяется под GPL v2 или новее
  (заголовки исходников; `README.markdown` L59-L61); контент игры может
  оставаться проприетарным, но код игры, связанный с GPL-движком, обычно
  должен быть открыт. Движок не является «безлицензионной песочницей».
- **Нет встроенного визуального редактора уровней/юнитов**: карты и модели
  готовятся внешними инструментами (Blender/S3O Kit, PyMapConv,
  SpringBoard и др.); в репозитории есть лишь отдельные утилиты и
  генератор пустых карт.
- **Нужна карта и контент**: пустой игры без определений/карты недостаточно
  для полноценного матча; `modinfo.lua` должен иметь обязательные поля
  `name` и `modtype`, а движок ищет игру и карту в каталогах данных.
- **Lua 5.1, а не современный Lua 5.4**: доступны специфичные для 5.1
  `setfenv`, `loadstring`, `unpack`; часть библиотек удалена/ограничена в
  целях синхронизации и безопасности.
- **Официально поддерживаются только 64-битные Linux (amd64/arm64) и
  Windows (amd64)**; 32-битные сборки удалены, macOS официально не
  собирается в CI.

> Источники: `README.markdown` L59-L61; `doc/site/content/docs/guides/tools.md`
> L1-L25; `rts/System/FileSystem/ArchiveScanner.cpp` L74-L87, L221-L247;
> `rts/lib/lua/include/lua.h` L19-L21; `CMakeLists.txt` L105-L118;
> `.github/workflows/engine-build.yml` (матрица платформ);
> `doc/site/content/changelogs/changelog-2025-06.markdown` L10-L12
> (удаление 32-битных сборок). `VERIFIED_SOURCE`.

## Роль сообщества и экосистемы

Движок развивается сообществом beyond-all-reason; вокруг него существует
экосистема лобби, карт и игр. Документация подчёркивает, что Recoil — это
платформа с активными мейнтейнерами и что большинство крупных игр Spring
перешли на него; при этом сохраняется высокая обратная совместимость с
Spring 105. См. также [history-and-spring.md](history-and-spring.md) и
[comparison.md](comparison.md).

> Источники: `doc/site/content/articles/choose-recoil.md` L11-L44;
> `doc/site/content/changelogs/changelog-2025-01-6.markdown` L6-L10;
> `README.markdown` L1-L17. `DOCUMENTED`.

## См. также

- [Архитектурный обзор](architecture-overview.md)
- [Возможности и ограничения](capabilities-and-limitations.md)
- [Первый запуск](../getting-started/first-steps.md)
- [Структура проекта](../project-structure/directory-layout.md)

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`README.markdown L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L1)
- [`CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1)
- [`rts/lib/lua/include/lua.h L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19)
- [`doc/site/content/_index.md L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/_index.md#L29)
- [`rts/Lua/LuaREADME.txt L14`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaREADME.txt#L14)
- [`rts/System/FileSystem/ArchiveScanner.cpp L795`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L795)
- [`doc/site/content/articles/choose-recoil.md L11`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/choose-recoil.md#L11)
- [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)
- [`rts/System/SpringApp.cpp L704`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L704)
- [`cont/base/CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/CMakeLists.txt#L1)
- [`rts/Sim/Weapons/WeaponDef.cpp L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L29)
- [`.github/workflows/engine-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml)
- [`doc/site/content/changelogs/changelog-2025-06.markdown L10`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L10)
- [`doc/site/content/changelogs/changelog-2025-01-6.markdown L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L6)
