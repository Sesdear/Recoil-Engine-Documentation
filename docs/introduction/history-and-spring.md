# История Recoil и связь со Spring

Recoil Engine — **форк и продолжение Spring Engine версии 105.0**, а не полностью новый движок. В `README.markdown` прямо указано: «Recoil is a fork and continuation of an RTS engine version 105.0», а сайт проекта называет его «recent hard fork of Spring from the 105 tree» (`doc/site/content/_index.md` L29).

Страница объясняет происхождение Recoil, переход на датированные версии, ключевые релизы и отличия от Spring, которые важно учитывать при миграции.

## Происхождение и позиционирование

Практическое следствие форка: большая часть API и документации Spring 105 применима к Recoil, но накопились и несовместимости, описанные в `doc/site/content/docs/guides/migrating-from-spring.md`.

| Аспект | Recoil Engine | Spring Engine (исторический) |
|---|---|---|
| Статус | Активно развиваемый форк (beyond-all-reason) | Upstream-проект, от которого ответвился Recoil; документация Recoil называет Spring «largely unmaintained» и предупреждает о нестабильности его Rapid-инфраструктуры |
| База | Ветка/релиз 105.x | Spring 105.0.1 |
| Позиционирование | Платформа для RTS, активные мейнтейнеры, современные улучшения (RmlUi, ARM64, датированные релизы) | Историческая база игр и модов |
| Совместимость | Высокая обратная совместимость с Spring 105, но с задокументированными breaking changes | — |
| API | Lua 5.1 с правками Recoil + C++23 | C++ и Lua 5.1 |

## Версионирование: от 105 к датам

До релиза `2025.01.6` движок использовал нумерацию 105.x; начиная с релиза `2025.01.6` введена **датированная схема** версий вида `YYYY.MM.PATCH`. В changelog релиза `2025.01.6` указано: «the engine now uses a date-based versioning scheme. This means we skip from 105 to 2025».

- Имя версии формируется из частей `major.minor.patch` в `rts/Game/GameVersion.cpp` (`GetMajor`, `GetMinor`, `GetPatchSet`).
- Имя бинарника/движка в help остаётся `spring` (историческое имя), заголовок окна — `Recoil <version>`.
- Для Lua доступны `Engine.versionMajor`, `Engine.versionMinor`, `Engine.versionPatchSet`, `Engine.commitsNumber`, а также `Engine.versionFull` (добавлены в `2025.01`).

## Хронология релизов и ключевые изменения

| Релиз | Дата в changelog | Ключевые изменения, важные для разработчика |
|---|---|---|
| `2025.01.6` | 2025-01-08 | Датированное версионирование; добавлен **RmlUi** в LuaUI; `Engine.FeatureSupport`; новые call-ins урона/смерти; удалён `tdfID` у weapon defs; игнорирование dot-файлов в корне архива; archive cache v17. |
| `2025.04.11` | 2025-08-16 | Переход на Lua Language Server-совместимые аннотации и библиотеку `recoil-lua-library`; новый CLI `--calc-checksum`; `--only-local`; `loadstring` больше не принимает байткод по умолчанию (доступно в devmode). |
| `2025.06.21` | 2026-04-02 | Полностью удалены 32-битные сборки; изменения unit/weapon defs, CEG/шейдеров, `Spring.SetProjectileTarget`; RmlUi и GUI-улучшения. |
| `2026.06.12` | 2026-07-14 | Поддержка UTF-8 путей; часть файловых обращений стала регистрозависимой; ARM64 nominal support; `Spring.SetCheatingEnabled`, `SetGodMode`, `Platform.isHeadless`; archive cache v21; удалён `CSphereParticleSpawner`. |
| `2026.07.04` | 2026-08-04 | Удалены Java-биндинги Skirmish AI; изменения песочницы Lua (unsynced LuaRules получает `io`/`os`/`debug`); `Spring.TraceRay*`; новые build-hooks. |
| `2026.09.02` | 2026-11-11 | LuaGaia entry points загружаются в режиме `VFS.GAME .. VFS.MAP`; новый HUD/иконки/нано-частицы; `BUILD_TESTING` опция CMake; glTF `COLOR_0`; исправления. |
| `2026.11.11` | runtime и GitHub Release `2026.11.11` (published 2026-12-16) | Текущая закреплённая версия документации; в changelogs сайта описан предрелизный цикл `2026.11` (отмена очереди строительства, yardmap для очереди, `Spring.TestBuildOrderOverlap`, DX10 DDS и др.). |

!!! note "Примечание о датах"
    В changelog `2026.09.02` указана дата 2026-11-11, а GitHub Release `2026.11.11` опубликован 2026-12-16. Это данные артефактов, а не вывод из исходников; для воспроизведения ориентируйтесь на тег/коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Важные отличия от Spring, которые стоит учесть при миграции

1. **Совместимость API в основном есть, но не полная.** Гайд `migrating-from-spring.md` перечисляет breaking changes: поведение `Spring.Marker*`, `Spring.GetConfig*`, возвращаемые таблицы `GetSelectedUnits*`, изменения defs (например, `upright`, коллизии, `firestarter`, `acceleration`/`brakeRate`), камера-модификаторы, VFS `MapArchive`/`UnmapArchive` временно удалены, удалены `snext`/`spairs`/`sipairs`, удалён LOD-рендеринг и `AdvSky`/`dynamicsky`, изменён формат скриншотов/реплеев.
2. **RmlUi** появился в `2025.01` как встроенный UI-фреймворк для LuaUI (`RmlUi` global), с версией API (`Engine.FeatureSupport.rmlUiApiVersion`).
3. **Дата-версии и archive cache**: сканер архивов имеет внутреннюю версию (в `2026.06` — 21); при её смене кэш пересобирается. Смена версии движка сама по себе больше не обязана вызывать полный rescan (см. `2025.01.6`).
4. **Удаление устаревшего**: 32-bit сборки, Java AI bindings, некоторые Lua-функции и настройки удаляются поэтапно; проверяйте `Engine.FeatureSupport` и текущий changelog.

## Как использовать историческое наследие Spring

- Большинство старых руководств и Wiki Spring 105 всё ещё применимы к базовым концепциям (юниты, defs, VFS, gadget/widget), но сверяйтесь с исходниками Recoil и разделом [миграции со Spring](../migration/from-spring.md).
- Имена бинарников и часть путей/переменных остались «spring»-совместимыми (`spring`, `~/.spring`, `SPRING_*`), чтобы не ломать лобби и скрипты.
- Актуальная документация проекта и changelog находятся в репозитории `doc/site/content`.

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - **Происхождение** — `README.markdown` L1–L10; `doc/site/content/_index.md` L29; `doc/site/content/docs/guides/migrating-from-spring.md` L1–L14; `doc/site/content/articles/choose-recoil.md` L36–L44; `doc/site/content/docs/guides/getting-started/first-steps-with-the-engine.md` L248–L270 (предупреждение о Rapid/`repos.springrts.com`).
    - **Версионирование** — `doc/site/content/changelogs/changelog-2025-01-6.markdown` L6–L10, L56–L60; `rts/Game/GameVersion.cpp` L25–L70; `rts/Lua/LuaConstEngine.cpp` L45–L65; `rts/System/SpringApp.cpp` L283–L286 (заголовок окна); runtime `./spring --version` и `./spring-headless --version` (`spring version 2026.11.11`, `spring-headless version 2026.11.11 (Headless)`). `VERIFIED_SOURCE` / `VERIFIED_RUNTIME`.
    - **Хронология** — changelogs в `doc/site/content/changelogs/`: `changelog-2025-01-6.markdown` L6–L60, L191–L193; `changelog-2025-04.markdown` L6, L37–L45; `changelog-2025-06.markdown` L6–L20; `changelog-2026-06.markdown` L6–L22, L48–L58; `changelog-2026-07.markdown` L6–L24, L101; `changelog-2026-09.markdown` L6–L12, L98; `doc/site/content/changelogs/_index.markdown` L1–L20; runtime `inventory/runtime/version.txt`; GitHub API релиза `2026.11.11` (assets `recoil_2026.11.11_amd64-linux.7z` и др.). `DOCUMENTED` (GitHub API) / `VERIFIED_RUNTIME` (версия установленного runtime-бинарника по `inventory/runtime/version.txt`).
    - **Миграция** — `doc/site/content/docs/guides/migrating-from-spring.md` L13–L225; `doc/site/content/changelogs/changelog-2025-01-6.markdown` L56–L100, L191–L193; `doc/site/content/changelogs/changelog-2026-06.markdown` L6–L22; `doc/site/content/changelogs/changelog-2026-07.markdown` L8–L24.
    - **Наследие Spring** — `doc/site/content/docs/guides/migrating-from-spring.md` L1–L14; `doc/site/content/_index.md` L29–L40; `rts/System/FileSystem/DataDirLocater.cpp` L391–L444 (`~/.spring`, `SPRING_*`). `DOCUMENTED` / `VERIFIED_SOURCE`.

??? info "Источники и проверка достоверности"
    Статусы: `VERIFIED_SOURCE` / `DOCUMENTED` / `VERIFIED_RUNTIME` для указанных мест.

    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`README.markdown L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L1)
    - [`doc/site/content/_index.md L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/_index.md#L29)
    - [`doc/site/content/articles/choose-recoil.md L36`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/choose-recoil.md#L36)
    - [`rts/Game/GameVersion.cpp L25`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameVersion.cpp#L25)
    - [`doc/site/content/changelogs/changelog-2025-01-6.markdown L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown#L6)
    - [`rts/Lua/LuaConstEngine.cpp L45`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstEngine.cpp#L45)
    - [`rts/System/SpringApp.cpp L283`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L283)
    - [`doc/site/content/changelogs/_index.markdown L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/_index.markdown#L1)
    - [`doc/site/content/changelogs/changelog-2026-06.markdown L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown#L6)
    - [`doc/site/content/changelogs/changelog-2026-07.markdown L8`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-07.markdown#L8)
    - [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)

## Связанные материалы

- [Поддерживаемые платформы](platforms.md)
- [Архитектурный обзор Recoil Engine](architecture-overview.md)
- [Начало работы](../getting-started/index.md)
- [Переход со Spring 105 на Recoil Engine 2026.11.11](../migration/from-spring.md)
- [Изменения 2025–2026](../migration/changes-2025-2026.md)
- [Lua и контексты выполнения](../lua/index.md)

## Следующий шаг

Проверьте, на каких платформах и архитектурах работает Recoil: переходите к [поддерживаемым платформам](platforms.md).

<div class="lesson-nav" markdown>

[← Процесс разработки игры](development-process.md){ .md-button }

[Далее: Поддерживаемые платформы →](platforms.md){ .md-button .md-button--primary .lesson-next }

</div>
