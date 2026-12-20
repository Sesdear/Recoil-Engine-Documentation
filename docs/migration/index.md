# Миграция

Миграция нужна, когда игра или мод переходят на Recoil Engine **2026.11.11**
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) со Spring 105 или с
более ранних версий Recoil 2025–2026. В разделе — два маршрута обновления,
краткий чек-лист и типичные ошибки, которые ломают загрузку, Lua-скрипты,
шейдеры и мультиплеер.

## Когда нужна миграция

| Ситуация | Нужна миграция? | Маршрут |
|---|---|---|
| Новая игра/мод с нуля под 2026.11.11 | Нет | Изучайте [../tutorials/index.md](../tutorials/index.md) и [../lua-api/index.md](../lua-api/index.md) |
| Мод/игра со Spring 105 | Да | [from-spring.md](from-spring.md) → [checklist.md](checklist.md) |
| Recoil 2025.01–2026.09 → 2026.11.11 | Да, если используете затронутые API/defs/шейдеры | [changes-2025-2026.md](changes-2025-2026.md) → [checklist.md](checklist.md) |
| Обновление только карты/ассетов | Обычно нет, но проверьте форматы и `mapinfo.lua` | [../file-formats/maps.md](../file-formats/maps.md), [../configuration/modinfo.md](../configuration/modinfo.md) |
| Нужно проверить совместимость без переписывания | Да (диагностика) | Включите `LOG.DEPRECATED` и пройдите [checklist.md](checklist.md) |

## Главное о версии

- Начиная с 2025.01 версия движка — **дата-based** (`2025.01`, `2025.04`,
  `2025.06`, `2026.06`, `2026.07`, `2026.09`, `2026.11.11`), а не `105.x`.
- Pinned-версия: `2026.11.11`, commit
  `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (см. `ENGINE_VERSION.md`).
- Поддерживаемые платформы релиза: x86-64 Linux, arm64 Linux, x86-64 Windows
  (`ENGINE_VERSION.md`, workflow сборки); 32-битные сборки удалены в 2025.06;
  macOS в официальную матрицу релиза не входит (`PARTIAL` для самостоятельной
  сборки).
- Часть изменений описана в `doc/pr-changelogs/*.md` — файлы присутствуют в
  pinned commit, но не все вошли в `changelog-2026-09.markdown` (это
  изменения, подготовленные после/поверх релизного changelog). В документации
  они помечаются отдельно.

## Маршрут 1: Spring 105 → Recoil 2026.11.11

Основные изменения собраны на странице [from-spring.md](from-spring.md):

| Область | Что изменилось | Где подробнее |
|---|---|---|
| Шрифты и UI | Рендер шрифтов подчиняется GL color state; добавьте `gl.Color(...)` или inline-коды | [from-spring.md](from-spring.md#изменения-из-официального-руководства-по-миграции) |
| Lua API | `Spring.Marker*` (`onlyLocal`), `Spring.GetConfig*` (`nil` как default), `GetSelectedUnitsSorted`/`Counts` без ключа `n` | [from-spring.md](from-spring.md) |
| Удалённые API | `Spring.MapArchive`/`UnmapArchive` (→ `VFS.UseArchive`), `snext`/`spairs`/`sipairs` (→ `next`/`pairs`/`ipairs`), `Platform.glSupport*DepthBuffer*`, `^123`-иконки, `gl.*GL4` | [from-spring.md](from-spring.md), [../limitations/unsupported-features.md](../limitations/unsupported-features.md) |
| Defs | `upright`, `useFootPrintCollisionVolume`, `maxAcc`/`maxDec`, `GroundDecals`/`scarTTL`, `firestarter` | [from-spring.md](from-spring.md) |
| Камера и геймплей | Камера-биндинги, воскрешение без авто-5% HP, ручной шаринг без `CMD.STOP` | [from-spring.md](from-spring.md) |
| Сборка/рендер | Только 64-bit, OpenGL, TRS-трансформы (2025.06), `ModelsVBO` 80 байт (2026.09) | [from-spring.md](from-spring.md), [changes-2025-2026.md](changes-2025-2026.md) |

## Маршрут 2: Recoil 2025–2026 → 2026.11.11

Хронология breaking changes и новых API — в
[changes-2025-2026.md](changes-2025-2026.md). Ключевые точки:

- **2025.01:** дата-based версии, RmlUi, `tdfID` удалён, отсутствие модели —
  фатальная ошибка загрузки, `GroundDecals` bool/`scarTTL`.
- **2025.04:** новый `NETMSG_MAPDRAW` (ID 32), uniform location 5 `uvec3`,
  `loadstring` без байткода, до 65534 pieces.
- **2025.06:** TRS-трансформеры в unit-шейдерах, glTF/GLB (`s3ocompat`,
  экспериментально), удаление legacy `gl.*GL4`, 32-bit, Python AI.
- **2026.06:** UTF-8 пути и регистрозависимость части обращений,
  `script:AimWeapon` получает unit-relative углы, sandboxing Lua, RmlUi 6.2,
  ARM64.
- **2026.07:** удалён Java AI, unsynced LuaRules/LuaGaia получили
  `io`/`os`/`debug`, изменения загрузки `LuaRules`/`modrules`.
- **2026.09:** LuaGaia entry points загружаются с `VFS.GAME .. VFS.MAP`,
  `ModelsVBO` 80 байт, DDS DX10 BC4/BC5/BC7, `NanoParticlesGL4`, исправления
  QTPFS/LOF, `forcedMapGravityStrength`.

## Чек-лист миграции

Краткая версия; полный пошаговый список с отметками — в
[checklist.md](checklist.md).

- [ ] Сделайте резервную копию `games/`, `maps/`, `springsettings.cfg`.
- [ ] Проверьте `./spring --sync-version` → `2026.11.11` и платформу из
      релизной матрицы.
- [ ] Уберите deprecated-ключи `springsettings.cfg`; включите
      `LOG.DEPRECATED`/`LogSections` на время миграции.
- [ ] Проверьте `modinfo.lua`/`mapinfo.lua` в корне архивов, `modtype`,
      `depend`; для `.sd7` — не-солидное сжатие (`-ms=off`).
- [ ] Проверьте `modrules.lua` (валидный Lua, `return`-таблица) и defs.
- [ ] Найдите в Lua удалённые API (`MapArchive`, `snext`, `Platform.glSupport*`,
      `gl.*GL4`, `tdfID`, `allowTeamColors`, `UnitLodDist`, `AdvSky`,
      `/distdraw`).
- [ ] Обновите GL4-шейдеры под TRS-трансформы и актуальный layout uniform/VBO.
- [ ] Проверьте `s3ocompat`, `AimWeapon` (unit-relative), `BeamLaser`/
      `LightningCannon` `projectileID`, `UnitDestroyed` (7-й аргумент),
      `SendToUnsynced` с таблицами.
- [ ] Для LuaGaia проверьте конфликты `LuaGaia/main.lua`/`draw.lua` между
      игрой и картой.
- [ ] Проверьте sync: одинаковые `--sync-version`, checksums, `modrules`,
      `modoptions`, start script; для мультиплеера — одинаковые настройки.
- [ ] Запустите проверку в `spring-headless` и `spring`; проверьте
      `infolog.txt` на `ERROR`/`DEPRECATED`/`Failed`.

## Практический пример: проверка совместимости API

Перед вызовом новых возможностей проверяйте их наличие через
`Engine.FeatureSupport` и `Platform` (доступно в Lua-контекстах с этими
таблицами):

```lua
-- Фрагмент для LuaUI / LuaRules (проверка перед использованием новых API)
local fs = Engine and Engine.FeatureSupport

if fs and fs.transformsInGL4 ~= nil then
    Spring.Echo("engine uses TRS transforms:", tostring(fs.transformsInGL4))
end

if Platform and Platform.glSupportDepthBufferBitDepth then
    Spring.Echo("depth buffer bits:", Platform.glSupportDepthBufferBitDepth)
end

-- Проверка, что удалённый API действительно отсутствует
if Spring.MapArchive == nil then
    Spring.Echo("MapArchive removed; use VFS.UseArchive (unsynced)")
end
```

Поиск устаревших вызовов в архивах/исходниках перед запуском:

```bash
grep -RInE "MapArchive|UnmapArchive|snext|spairs|sipairs|glSupport(16|24|32)bit|UnitGL4|FeatureGL4|tdfID|allowTeamColors|UnitLodDist|AdvSky|distdraw" \
  games/ maps/ 2>/dev/null | head -50
```

## Типичные ошибки миграции

| Симптом | Причина | Решение |
|---|---|---|
| Игра не загружается после обновления | Ошибка в `modinfo.lua`/`mapinfo.lua`/`modrules.lua` или defs | Смотрите `infolog.txt` и [game-wont-load.md](../troubleshooting/game-wont-load.md) |
| Модель пропала/игра падает на загрузке | С 2025.01 отсутствующая модель — фатальная ошибка (защита от desync) | Проверьте `objects3d/`, имя и расширение модели |
| `attempt to call a nil value` для старого API | Функция удалена (`MapArchive`, `snext`, `gl.*GL4` и т.п.) | Замените по [from-spring.md](from-spring.md); проверьте `LOG.DEPRECATED` |
| Шейдер компилируется, но модель неверная/чёрная | Изменены TRS-трансформы, uniform location 5, stride `ModelsVBO` | Обновите шейдер под 2025.06+ и 2026.09 (`80` байт) |
| Модель glTF/GLB ориентирована не так | `s3ocompat=true` меняет оси анимаций (2026.09, Y/Z swapped) | Проверьте `s3ocompat = false` или адаптируйте скрипты |
| Улучшенная/ухудшенная стрельба после обновления | `AimWeapon` теперь получает unit-relative углы (2026.06) | Пересчитайте углы в unit script/гаджетах |
| Архив не виден сканером | Сырой `.7z`/`.zip` или солидный `.sd7` | Переименуйте в `.sd7`/`.sdz`, для `.sd7` используйте `-ms=off` |
| Desync после обновления | Разные версии/архивы/настройки или несинхронизированные действия Lua | См. [../troubleshooting/desync.md](../troubleshooting/desync.md) и [../debugging/desync-debugging.md](../debugging/desync-debugging.md) |
| Старый реплей не открывается | Реплей привязан к версии движка/контенту | Используйте соответствующую версию; `DisableDemoVersionCheck` не для мультиплеера |
| Сохранение после миграции ведёт себя иначе | `.ssf`/`.slsf` не гарантируют точного продолжения симуляции | Проверяйте загрузку сохранений вручную |

## Связанные разделы

- [from-spring.md](from-spring.md), [changes-2025-2026.md](changes-2025-2026.md),
  [checklist.md](checklist.md)
- [../glossary/index.md](../glossary/index.md)
- [../limitations/index.md](../limitations/index.md)
- [../configuration/customparams.md](../configuration/customparams.md)
- [../file-formats/archives.md](../file-formats/archives.md)
- [../configuration/modoptions.md](../configuration/modoptions.md),
  [../configuration/modrules.md](../configuration/modrules.md)

??? info "Источники и проверка достоверности"
    - [`doc/site/content/docs/guides/migrating-from-spring.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/migrating-from-spring.md)
      — `DOCUMENTED` (официальное руководство по миграции).
    - [`doc/site/content/changelogs/`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs)
      и [`doc/pr-changelogs/`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/pr-changelogs)
      — `VERIFIED_SOURCE` для перечисленных изменений.
    - `ENGINE_VERSION.md`, `scripts/compare_versions.py` (сравнение
      инвентаризаций), `rts/Lua/LuaConstEngine.cpp`,
      `rts/Lua/LuaConstPlatform.cpp` — `VERIFIED_SOURCE`.
    - Команды миграции и запуски на реальных играх в этом окружении не
      выполнялись (`PARTIAL`).

## Следующий шаг

После обновления проверьте, не упирается ли игра в ограничения движка:
[../limitations/index.md](../limitations/index.md).

<div class="lesson-nav" markdown>

[← Предыдущий раздел: Cookbook](../cookbook/index.md){ .md-button }

[Далее: ограничения →](../limitations/index.md){ .md-button .md-button--primary .lesson-next }

</div>
