# Ограничения

Раздел описывает подтверждённые ограничения Recoil Engine **2026.11.11**
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), неподдерживаемые
возможности и экспериментальные функции. Здесь же объясняется, как читать
статусы достоверности, чтобы отличать проверенный факт от предположения.
Ограничения перечислены по исходникам pinned commit; реальные нагрузочные
проверки лимитов не выполнялись (`PARTIAL` по поведению на пределе).

## Как читать статусы

| Статус | Что означает |
|---|---|
| `VERIFIED_SOURCE` | Утверждение проверено по исходникам движка на pinned commit |
| `VERIFIED_RUNTIME` | Проверено запуском официального бинарника 2026.11.11 (флаги, версии) |
| `VERIFIED_TEST` | Подтверждено воспроизводимым тестом/логом из репозитория |
| `DOCUMENTED` | Так написано в официальной документации движка на том же commit; исполнением не обязательно проверялось |
| `PARTIAL` | Проверена только часть цепочки (например, статически или без запуска движка/игровой карты) |
| `UNVERIFIED` | Не проверялось; используйте как гипотезу |
| `EXPERIMENTAL` | Функция помечена движком/документацией как экспериментальная; поведение/API может меняться |
| `DEPRECATED` | Устаревшее API/настройка; пока работает, но может быть удалено |
| `REMOVED` | Возможность/API удалены в указанной версии |
| `UNSUPPORTED` | Не поддерживается движком (нет соответствующего кода/бэкенда) |

В таблицах ниже статус относится к утверждению об ограничении; ссылки на
подробности ведут в профильные разделы.

## Что ограничено (кратко)

| Область | Ограничение | Статус | Подробнее |
|---|---|---|---|
| Платформа | Только 64-bit сборки (32-bit удалены в 2025.06) | `VERIFIED_SOURCE` | [engine-limitations.md](engine-limitations.md) |
| Графика | Только OpenGL; Vulkan/D3D/Metal не поддерживаются | `VERIFIED_SOURCE` | [engine-limitations.md](engine-limitations.md), [unsupported-features.md](unsupported-features.md) |
| Симуляция | Детерминированная lockstep-модель (`GAME_SPEED=30`, `SYNCCHECK` по умолчанию) — нет встроенной клиент-серверной физики | `VERIFIED_SOURCE` | [engine-limitations.md](engine-limitations.md) |
| Объекты | `MAX_UNITS=32000`, `MAX_FEATURES=32000`, `MAX_PROJECTILES=128000` | `VERIFIED_SOURCE` | [engine-limitations.md](engine-limitations.md) |
| Модели | `MAX_PIECES_PER_MODEL=65534`, `MAX_MODEL_OBJECTS=3840` | `VERIFIED_SOURCE` | [engine-limitations.md](engine-limitations.md) |
| Lua | `LuaAllocLimit` по умолчанию 1536 MiB на состояние; synced sandbox без `io/os/debug` | `VERIFIED_SOURCE` | [engine-limitations.md](engine-limitations.md), [../debugging/lua-errors.md](../debugging/lua-errors.md) |
| Сохранения | `.ssf`/`.slsf` не гарантируют точного продолжения симуляции | `DOCUMENTED` | [engine-limitations.md](engine-limitations.md) |
| Сеть | В движке нет lobby-сервера/матчмейкинга; `spring-dedicated` только ретранслирует трафик | `VERIFIED_SOURCE` | [engine-limitations.md](engine-limitations.md) |

## Что не поддерживается

| Область | Не поддерживается | Статус | Подробнее |
|---|---|---|---|
| Графика | Vulkan, Direct3D 11/12, Metal | `UNSUPPORTED` | [unsupported-features.md](unsupported-features.md) |
| Модели | PBR-материалы glTF (metallic-roughness, normal maps, KHR-расширения), FBX/STL/USD вне whitelist Assimp | `UNSUPPORTED` | [unsupported-features.md](unsupported-features.md), [../file-formats/models.md](../file-formats/models.md) |
| Архивы | «Сырые» `.7z`/`.zip` с другим расширением; солидные `.sd7` — отклоняются/предупреждают | `UNSUPPORTED`/`PARTIAL` | [unsupported-features.md](unsupported-features.md), [../tools/game-archives.md](../tools/game-archives.md) |
| Звук | `FLAC`, `Opus` (есть Ogg/Vorbis, WAV, MP3) | `UNSUPPORTED` (`PARTIAL`) | [unsupported-features.md](unsupported-features.md) |
| Форматы | S3O с collision-данными (`collisionData != 0`); палитровые изображения (по migration guide; в коде есть нюанс) | `UNSUPPORTED`/`PARTIAL` | [unsupported-features.md](unsupported-features.md) |
| Сеть | Встроенный lobby/матчмейкинг/аккаунты | `UNSUPPORTED` | [unsupported-features.md](unsupported-features.md) |
| Lua/API | `MapArchive`/`UnmapArchive`, `snext`/`spairs`/`sipairs`, `tdfID`, `Platform.glSupport*DepthBuffer*`, `Game.allowTeamColors`, `^123`-иконки, `gl.UnitGL4`/`gl.FeatureGL4`/`gl.FeatureShapeGL4`/`gl.UnitShapeGL4`, `loadstring` с байткодом вне devmode (при этом `gl.UnitShape`/`gl.FeatureShape` существуют) | `REMOVED`/`UNSUPPORTED` | [unsupported-features.md](unsupported-features.md) |
| Инструменты | Встроенного графического отладчика Lua/C++ нет; `--list-ceg-classes` не работает (segfault) | `UNSUPPORTED`/`VERIFIED_RUNTIME` | [unsupported-features.md](unsupported-features.md), [../debugging/index.md](../debugging/index.md) |

## Что экспериментально и какие есть дефекты

| Возможность/дефект | Статус | Кратко | Подробнее |
|---|---|---|---|
| `LoadingMT=1` | `EXPERIMENTAL` | Загрузка в отдельном потоке; возможны deadlock/crash/memory corruption | [experimental.md](experimental.md) |
| `AllowColorFonts` | `EXPERIMENTAL` | Цветные шрифты (эмодзи); по умолчанию `false` | [experimental.md](experimental.md) |
| `s3ocompat` (glTF/GLB) | `EXPERIMENTAL` | Совместимая смена осей; в 2026.09 изменены оси анимаций (Y/Z swapped) | [experimental.md](experimental.md) |
| `AllowDeferred*`/`AllowCombinedMapRendering` | `EXPERIMENTAL` | Deferred-путь рендера карты с trade-offs | [experimental.md](experimental.md) |
| Tracy GPU-зоны/VRAM | `EXPERIMENTAL`/`PARTIAL` | Требуют GL 3.3/`ARB_timer_query`, имена метрик могут меняться | [experimental.md](experimental.md) |
| `SceneTarget`/`Display*` (PR 3764) | `EXPERIMENTAL` | Новый display-пайплайн, не стабильный публичный API | [experimental.md](experimental.md) |
| `forcedMapGravityStrength` | `PARTIAL` | Modrule 2026.09; проверяйте баланс симуляции | [experimental.md](experimental.md) |
| `NanoParticlesGL4` | `PARTIAL` | Нативные GL4 nano-частицы (2026.09) | [experimental.md](experimental.md) |
| `--background-window` | `PARTIAL` | Фоновый режим окна; не проверялся в этом окружении | [experimental.md](experimental.md) |
| `--list-ceg-classes` segfault | `VERIFIED_RUNTIME` | Официальный бинарник 2026.11.11: exit 139, stdout пуст | [experimental.md](experimental.md), [../debugging/index.md](../debugging/index.md) |
| `demotool` неполный | `PARTIAL` | Не собирается по умолчанию; часть `NETMSG` не реализована | [experimental.md](experimental.md) |
| `tools/benchmark/*` | `PARTIAL` | Используют отсутствующие флаги `--benchmark`/`--benchmarkstart` | [experimental.md](experimental.md) |

## Страницы раздела

| Страница | Содержание |
|---|---|
| [engine-limitations.md](engine-limitations.md) | Жёсткие лимиты симуляции/рендера, требования к платформе и архитектуре, отсутствующие подсистемы |
| [unsupported-features.md](unsupported-features.md) | Форматы, API и возможности, которые движок не поддерживает |
| [experimental.md](experimental.md) | Экспериментальные и рискованные настройки/функции и известные дефекты |

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Сборка падает с `requires a 64-bit build environment` | 32-bit сборки удалены в 2025.06 | Используйте x86-64/arm64 окружение |
| Запуск падает с `unsupported_error` | Нет обязательных GL-расширений (NPOT, float textures, FBO, multitexture и др.) | Обновите драйвер/проверьте OpenGL 2.0+ или запустите `spring-headless` |
| Модель `.fbx`/`.stl` не загружается | Формат вне whitelist Assimp | Пересохраните в `.s3o`, `.gltf/.glb` или `3ds`/`dae`/`lwo`/`obj`/`blend` |
| Игра отклоняет солидный `.sd7` | Солидная упаковка читает метафайл слишком дорого | Перепакуйте с `-ms=off` |
| Модель отображается без PBR-материалов | glTF/GLB материалы не используются | Задавайте `tex1`/`tex2` в метафайле/`extras` |
| `[OOM]`/нехватка памяти в Lua | Превышен `LuaAllocLimit` (1536 MiB) или утечка | См. [../debugging/memory-leaks.md](../debugging/memory-leaks.md) |
| В synced Lua недоступны `io`/`os`/`collectgarbage` | Synced sandbox | Используйте `Spring.Log`/`SendToUnsynced` в unsynced-часть |
| `--list-ceg-classes` падает | Известный дефект pinned-бинарника | Не используйте команду |
| `LoadingMT=1` даёт зависания/падения | Экспериментальная многопоточная загрузка | Установите `LoadingMT=0` |

## Связанные разделы

- [../migration/from-spring.md](../migration/from-spring.md)
- [../configuration/engine-config.md](../configuration/engine-config.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../debugging/index.md](../debugging/index.md)
- [../troubleshooting/freezes-and-crashes.md](../troubleshooting/freezes-and-crashes.md)
- [../tools/index.md](../tools/index.md)

??? info "Источники и проверка достоверности"
    - Лимиты и платформа: `rts/Sim/Misc/GlobalConstants.h`,
      `rts/Rendering/Models/3DModelDefs.hpp`,
      `rts/Rendering/Models/IModelParser.cpp`,
      `rts/Rendering/GlobalRendering.cpp`, `rts/Lua/LuaAllocState.h`,
      `CMakeLists.txt` — `VERIFIED_SOURCE`.
    - Неподдерживаемые форматы/архивы: `rts/System/FileSystem/ArchiveLoader.cpp`,
      `rts/System/FileSystem/ArchiveScanner.cpp`,
      `rts/Rendering/Models/GLTFParser.cpp`, `rts/System/Sound/OpenAL/*` —
      `VERIFIED_SOURCE`.
    - Дефект `--list-ceg-classes`: `inventory/runtime/ceg-classes.json` (0 байт)
      и запуск официального бинарника 2026.11.11 — `VERIFIED_RUNTIME`.
    - Нагрузочные проверки лимитов и экспериментальных функций в этом
      окружении не выполнялись (`PARTIAL`).

## Следующий шаг

Чтобы быстро расшифровать встретившийся термин или идентификатор, откройте
[../glossary/index.md](../glossary/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Миграция](../migration/index.md){ .md-button }

[Далее: глоссарий →](../glossary/index.md){ .md-button .md-button--primary .lesson-next }

</div>
