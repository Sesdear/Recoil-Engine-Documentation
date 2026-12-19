# Технические ограничения движка

Страница перечисляет подтверждённые по исходникам Recoil Engine **2026.11.11**
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) лимиты и архитектурные
ограничения: симуляция, модели/рендер, Lua/память, платформа, отсутствующие
подсистемы. Числа приведены из кода pinned commit (`VERIFIED_SOURCE`);
реальное достижение пределов не тестировалось (`PARTIAL` по
производительности/стабильности на пределе).

## Жёсткие лимиты симуляции

| Константа | Значение | Комментарий |
|---|---:|---|
| `GAME_SPEED` | 30 | База симуляции — 30 sim-кадров в секунду (при game speed = 1) |
| `UNIT_SLOWUPDATE_RATE` | 15 | `SlowUpdate` юнита вызывается каждые 15 sim-кадров |
| `TEAM_SLOWUPDATE_RATE` | 30 | `SlowUpdate` команды — каждые 30 sim-кадров |
| `MAX_TEAMS` | 255 | 8-bit teamID; включает GAIA-команду (254 обычных + GAIA) |
| `MAX_PLAYERS` | 251 | Ограничено 1-байтовым player-ID в сетевых сообщениях (252–255 зарезервированы) |
| `MAX_AIS` | 255 | Ограничено 1-байтовым ai-ID |
| `MAX_UNITS` | 32000 | Глобальный максимум юнитов; эффективный лимит `UnitHandler::maxUnits` всегда ≤ этого значения |
| `MAX_FEATURES` | 32000 | Глобальный максимум features |
| `MAX_PROJECTILES` | 128000 | Глобальный максимум снарядов |
| `MAX_WEAPONS_PER_UNIT` | 32 | Максимум `UnitDefWeapon` у одного `UnitDef` ([`UnitDef.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.h#L236)) |

Дополнительно: `static_assert` требует `MAX_UNITS + MAX_FEATURES < 65535`,
поскольку сетевой протокол упаковывает оба типа идентификаторов в 16 бит
([`GlobalConstants.h:118-119`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L118-L119)).

> Практические пределы производительности значительно ниже максимумов: число
> юнитов/снарядов, Lua-callin'ы, pathfinding и коллизии определяют реальную
> нагрузку. См. [../performance/bottlenecks.md](../performance/bottlenecks.md).

## Модели и рендер

| Ограничение | Значение | Поведение при превышении |
|---|---|---|
| `MAX_MODEL_OBJECTS` | 3840 | `Model pool of size 3840 is exhausted` — загрузка модели не удаётся |
| `MAX_PIECES_PER_MODEL` | 65534 (`uint16_t` max − 1) | `A model has too many pieces (>65534)` — `content_error` |
| OpenGL | Только OpenGL (контекст 2.0+ с расширениями; 3.3 для части профайлера/шейдеров) | `unsupported_error` при отсутствии GL/расширений |
| Обязательные GL-возможности | GLSL/vertex+fragment shader, multitexture, texture_env_combine, texture_compression, texture_float, NPOT, FBO | Фатальная ошибка запуска на старых драйверах/GPU |

- 3D-форматы ограничены парсерами движка: S3O, 3DO, glTF/GLB, Assimp-whitelist
  (`3ds`, `dae`, `lwo`, `obj`, `blend`); подробнее —
  [../file-formats/models.md](../file-formats/models.md).
- Кастомные GL4-шейдеры зависят от внутреннего layout движка (`ModelsVBO` 80
  байт в 2026.09, TRS-трансформы с 2025.06) — не являются стабильным публичным
  API ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown)).

## Lua и память

- **`LuaAllocLimit`** (modrule) по умолчанию ограничивает Lua-аллокации
  значением `1536 * 1024 * 1024` байт на состояние; при исчерпании возможны
  `[OOM]`/ошибки Lua. См. [../debugging/memory-leaks.md](../debugging/memory-leaks.md).
- **Synced sandbox:** в синхронизируемом Lua недоступны `io`, `os`,
  `collectgarbage`, `dofile`/`loadfile`/`require` и др. (см.
  [../debugging/lua-errors.md](../debugging/lua-errors.md)); `loadstring` не
  принимает байткод (кроме devmode).
- **Unsynced LuaRules/LuaGaia** с 2026.07 получают `io`/`os`/`debug` по
  умолчанию (см. [../migration/from-spring.md](../migration/from-spring.md)) —
  это ослабляет sandbox, но не даёт синхронизации.
- **Тики Lua:** synced-вызовы привязаны к sim-кадрам (30 Гц); unsynced — к
  draw/update и не должны влиять на симуляцию.

## Платформа и архитектура

- **Только 64-bit:** `CMakeLists.txt` завершает конфигурацию с
  `RecoilEngine requires a 64-bit build environment`; поддержка 32-bit удалена
  в 2025.06.
- **Релизная матрица 2026.11.11:** x86-64 Linux, arm64 Linux, x86-64 Windows
  (`ENGINE_VERSION.md`); macOS не входит в официальную матрицу (`PARTIAL` для
  самостоятельных сборок).
- **Только OpenGL:** Vulkan/Direct3D/Metal-бэкенды не реализованы; в коде
  нет соответствующих рендер-путей (`VERIFIED_SOURCE`).
- **Звук:** OpenAL (`rts/System/Sound/OpenAL`); при отсутствии/отключении звука
  используется `Null`-бэкенд; поддержка форматов ограничена декодерами
  (`Ogg`, `WAV`, `MP3`; `FLAC`/`Opus` не входят — см.
  [unsupported-features.md](unsupported-features.md)).
- **Сеть:** движок реализует игровой сервер (хост) и клиентов, но **не является
  lobby/матчмейкинг-сервисом**; `spring-dedicated` — сервер-ретранслятор без
  симуляции. Учётные записи/чат/лобби обеспечиваются внешними приложениями
  (например, SpringLobby и др.) — `PARTIAL` (вне движка).

## Отсутствующие в движке подсистемы

- **Нет встроенного физического движка общего назначения** (RigidBody/PhysX/
  Bullet и т.п.): движение, коллизии, трассировка лучей и снаряды реализованы
  собственным кодом симуляции (`rts/Sim/*`, `rts/Game/TraceRay.cpp`).
- **Нет встроенного редактора карт/моделей/UI** — только внешние инструменты
  (см. [../tools/model-and-map-editors.md](../tools/model-and-map-editors.md)).
- **Нет редактора кода/отладчика Lua в движке** — используется внешний
  редактор + `infolog.txt`/профайлеры (см. [../debugging/index.md](../debugging/index.md)).
- **Нет сохранения/загрузки как снапшота с гарантией идентичной симуляции:**
  `.ssf`/`.slsf` сохраняют состояние, но продолжение не гарантируется
  ([../file-formats/configuration.md](../file-formats/configuration.md)).
- **Нет поддержки горячей замены C++-кода/плагинов** (только пересборка
  движка).

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Сборка останавливается с `requires a 64-bit build environment` | 32-bit окружение/флаги | Используйте x86-64 или arm64 |
| `unsupported_error` при старте | Нет обязательных GL-расширений/драйвера | Обновите драйвер/проверьте OpenGL; для симуляции — `spring-headless` |
| `Model pool of size 3840 is exhausted` | Слишком много уникальных моделей | Сократите число уникальных моделей |
| `A model has too many pieces (>65534)` | Превышен лимит pieces | Уменьшите число pieces, упростите иерархию |
| `content_error` из-за формата модели | Формат вне S3O/3DO/glTF/GLB/Assimp-whitelist | Пересохраните в поддерживаемый формат |
| `[OOM]` / `not enough memory` в Lua | Достигнут `LuaAllocLimit` (1536 MiB) или утечка | См. [../debugging/memory-leaks.md](../debugging/memory-leaks.md) |
| `attempt to call a nil value` для `io`/`os`/`collectgarbage` | Synced sandbox | Перенесите код в unsynced-часть/используйте `Spring.Log` |
| Ожидали Vulkan/Direct3D/macOS-релиз или встроенный редактор | Эти возможности не поддерживаются/не входят в матрицу | Используйте OpenGL-сборку, внешние редакторы и самостоятельную сборку (`PARTIAL`) |

??? note "Внутреннее устройство движка (C++)"
    - Лимиты симуляции:
      [`rts/Sim/Misc/GlobalConstants.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L59-L127)
      (`static_assert` про `MAX_UNITS + MAX_FEATURES < 65535` — строки 118–119).
    - Модели и рендер:
      [`3DModelDefs.hpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/3DModelDefs.hpp#L6-L9),
      [`IModelParser.cpp:348-349`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L348-L349),
      [`GlobalRendering.cpp:880-925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/GlobalRendering.cpp#L880-L925).
    - Lua-лимит:
      [`LuaAllocState.h:8-9`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaAllocState.h#L8-L9).
    - 64-bit требование:
      [`CMakeLists.txt:103-121`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L103-L121),
      [`changelog-2025-06.markdown:39`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L39).

## Связанные разделы

- [index.md](index.md), [unsupported-features.md](unsupported-features.md),
  [experimental.md](experimental.md)
- [../performance/index.md](../performance/index.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../configuration/modrules.md](../configuration/modrules.md)

??? info "Источники и проверка достоверности"
    - `rts/Sim/Misc/GlobalConstants.h`, `rts/Rendering/Models/3DModelDefs.hpp`,
      `rts/Rendering/Models/IModelParser.cpp`, `rts/Rendering/GlobalRendering.cpp`,
      `rts/Lua/LuaAllocState.h`, `CMakeLists.txt`, `rts/System/Sound/OpenAL/*`,
      `doc/site/content/changelogs/changelog-2025-06.markdown`, `ENGINE_VERSION.md`.
    - Числа и требования подтверждены по pinned-исходникам (`VERIFIED_SOURCE`);
      нагрузочные проверки не выполнялись (`PARTIAL`).

## Следующий шаг

Полный список неподдерживаемых форматов и API — в
[unsupported-features.md](unsupported-features.md).
