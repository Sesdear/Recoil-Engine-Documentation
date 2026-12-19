# Переход со Spring 105 на Recoil Engine 2026.11.11

Страница собирает изменения, которые нужно учесть при переходе со Spring 105
на Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Основа — официальное руководство
[`migrating-from-spring.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/migrating-from-spring.md)
(`DOCUMENTED`) и последующие changelog-файлы (`VERIFIED_SOURCE` для описанных
изменений). Каждый пункт помечен статусом: `REMOVED`, `DEPRECATED`, `PARTIAL`
(нужна проверка в вашей игре) или `DOCUMENTED`.

## Изменения из официального руководства по миграции

### Шрифты (`DOCUMENTED`)

Рендер шрифтов теперь подчиняется GL color state. Если текст стал другого
цвета, добавьте `gl.Color(...)` перед `gl.Text(...)` или используйте
inline-коды цвета (`\255\rrr\ggg\bbb`).

### `Spring.Marker*` (`DOCUMENTED`)

`MarkerAddPoint`/`MarkerAddLine`/`MarkerErasePosition` больше не считают
числовой `0` значением `false` для `onlyLocal` (действуют обычные правила
Lua: `0` — истина). Замените `0` на `false`.

### `Spring.GetConfig*` (`DOCUMENTED`)

`GetConfigInt/Float/String` принимают `nil` как второй аргумент (значение по
умолчанию); ранее `nil` трактовался как `0`/`""`. Если нужен старый возврат:

```lua
local originalGetConfigInt = Spring.GetConfigInt
Spring.GetConfigInt = function(key, def)
    return originalGetConfigInt(key, def) or 0
end
```

### `Spring.GetSelectedUnitsSorted`/`Counts` (`DOCUMENTED`)

Таблицы больше не содержат ключ `n`; количество unitDef'ов возвращается
вторым возвращаемым значением:

```lua
local counts, unitDefsCount = Spring.GetSelectedUnitsCounts()
```

### Ручной шаринг юнитов (`DOCUMENTED`)

При ручной передаче (`Share`) юнит больше не получает `CMD.STOP`.
Воспроизвести старое поведение можно через `UnitGiven`:

```lua
function wupget:UnitGiven(unitID, unitDefID, newTeam)
    if newTeam == Spring.GetMyTeamID() then
        Spring.GiveOrderToUnit(unitID, CMD.STOP, 0, 0)
    end
end
```

### Defs (`DOCUMENTED`)

- Hovercraft/ships, вытащенные из воды, больше не принудительно
  выравниваются вертикально: добавьте `upright = true` в unit defs с
  hover/ship movedef.
- Юниты с `useFootPrintCollisionVolume` без `collisionVolumeScales` теперь
  используют footprint volume (ранее — сферу модели); чтобы сохранить старый
  hitvolume, установите `useFootPrintCollisionVolume = false`.
- Tree feature defs `treetype0`..`treetype16` теперь поставляются
  basecontent, а не движком.
- `firestarter` weapon tag больше не ограничен 10000 в defs (в Lua
  `WeaponDefs` — 100 после rescale).
- Рекомендуется заменить `acceleration`/`brakeRate` на `maxAcc`/`maxDec`:
  старые имена пока работают как раньше, но в будущем могут изменить
  единицы с elmo/frame на elmo/second (`DEPRECATED`).

### Камера (`DOCUMENTED`)

Модификаторы камеры (ALT+MMB вращение, ALT+wheel сброс, CTRL+wheel tilt)
убраны из жёстко заданных. Чтобы вернуть, добавьте биндинги:

```text
bind Any+ctrl movetilt
bind Any+alt  movereset
bind Any+alt  moverotate
```

### Воскрешение юнитов (`DOCUMENTED`)

Воскрешённые юниты больше не получают 5% здоровья автоматически. Вернуть:

```lua
function gadget:UnitCreated(unitID, unitDefID, teamID, builderID)
    if builderID and Spring.GetUnitWorkerTask(builderID) == CMD.RESURRECT then
        Spring.SetUnitHealth(unitID, Spring.GetUnitHealth(unitID) * 0.05)
    end
end
```

### VFS (`REMOVED`)

`Spring.MapArchive`/`Spring.UnmapArchive` временно удалены из-за
sync-небезопасности (в исходнике `LuaVFS` они закомментированы в
`PushUnsynced`); используйте `VFS.UseArchive` (unsynced, временно). См.
[../file-formats/vfs.md](../file-formats/vfs.md).

### Synced proxy tables (`REMOVED`)

`snext`, `spairs`, `sipairs` удалены; используйте обычные `next`, `pairs`,
`ipairs` для synced proxy-таблиц (`SYNCED.foo`).

### Общие изменения (`REMOVED`/`DOCUMENTED`)

- Палитровые изображения больше не принимаются (см. примечание о расхождении
  с `Bitmap.cpp` в [../file-formats/textures.md](../file-formats/textures.md)).
- Возврат `UnitUnitCollision` игнорируется; событие одно на коллизию.
- Удалены константы `Platform.glSupport16bitDepthBuffer`,
  `glSupport24bitDepthBuffer`, `glSupport32bitDepthBuffer` — используйте
  `Platform.glSupportDepthBufferBitDepth >= 16/24/32`.
- Удалён LOD рендер (2D-биллборды при отдалении), команда `/distdraw`,
  настройка `UnitLodDist`.
- Удалены `AdvSky` и `/dynamicsky` (движущиеся облака).
- Удалён `Game.allowTeamColors` (всегда было true; логика инвертируется).
- Формат скриншотов по умолчанию — PNG; имена скриншотов и реплеев теперь с
  UTC timestamp (проверьте автоматическую обработку файлов).

## Дополнительные breaking changes 2025–2026 (по changelogs)

### 2025.01 (`changelog-2025-01-6.markdown`)

- `REMOVED`: `tdfID` из weapon defs (включая `WeaponDefs`); интерфейсы
  получают `weaponDefID`.
- `PARTIAL`: `GroundDecals` springsetting стал boolean; длительность декалей
  управляется `scarTTL` weapon def (явно заданный `scarTTL` теперь реальный
  TTL, без умножения на старый уровень декалей).
- `PARTIAL`: live mobile units получили footprint своего movedef.
- `PARTIAL`: `UnitDestroyed` получает 7-й аргумент `weaponDefID`; добавлены
  типы урона `Game.envDamageTypes`; `UnitConstructionDecayed` callin.
- `PARTIAL`: файлы в корне архива, начинающиеся с точки, игнорируются при
  checksum (как `^\\..*$` в `springignore.txt`, нельзя переопределить).
- `PARTIAL`: глобальная `SendToUnsynced` и `RecvFromSynced` поддерживают таблицы
  (unsynced получает копию).
- `DEPRECATED`: `Spring.UnitIconSetDraw` → `Spring.SetUnitIconDraw`;
  `Spring.GetUnitCommands(unitID, 0)` → `Spring.GetUnitCommandCount(unitID)`
  (и `GetFactoryCommands(0)` → `GetFactoryCommandCount`).
- `PARTIAL`: `pairs()` учитывает метаметод `__pairs` (как Lua 5.2).
- `PARTIAL`: `loadstring`/`load` — см. 2025.04 (байткод).
- `PARTIAL`: новые `math.normalize`, `table.new`, variadic
  `MultiTurn/Move/Spin/...`.

### 2025.04 (`changelog-2025-04.markdown`)

- `PARTIAL` (протокол): `NETMSG_MAPDRAW` (ID 31) переименован в
  `NETMSG_MAPDRAW_OLD`; новый `NETMSG_MAPDRAW` — ID 32, координаты `uint32`
  вместо `int16` (несовместимость сетевого протокола со старыми версиями).
- `PARTIAL` (шейдеры): uniform location 5 для моделей расширен с `uvec2`
  (boneID, weight) до `uvec3` (boneID low byte, weight, boneID high byte).
- `REMOVED`: `loadstring` больше не принимает байткод по умолчанию (работает
  в devmode).
- `PARTIAL`: `math.clamp` теперь ошибка, если нижняя граница больше верхней.
- `PARTIAL`: `gl.GetAtmosphere("skyDir")` возвращает `nil`;
  `atmosphere.skyDir` удалён из `mapinfo`.
- `PARTIAL`: `UnitGhostIconsDimming` default 0.8; `server` больше не делает
  автофорсстарт через 30 с; юниты не сбрасывают Guard при выходе цели за
  карту > 5 с (смотреть `control_guard.lua` в basecontent).
- `PARTIAL`: `SendToUnsynced` может передавать таблицы (см. выше).
- `PARTIAL`: часть NaN/Infinity из Lua теперь отклоняется.
- `PARTIAL`: `allowHoverUnitStrafing` default `false` (раньше зависело от
  PFS).
- `PARTIAL`: добавлены `allowDeferred*`/`gl` изменения,
  `AllowCombinedMapRendering` — скорее новое, не breaking.
- `PARTIAL`: добавлены больше pieces (65534) — старые модели совместимы.

### 2025.06 (`changelog-2025-06.markdown`)

- `PARTIAL`: unit-шейдеры получают **TRS-трансформы** вместо матриц — ломает
  GL4-шейдеры, использовавшие матрицы трансформации; добавлен
  `Engine.FeatureSupport.transformsInGL4`.
- `PARTIAL`: изменена аэродинамика (air drag) для подброшенных ground-юнитов;
  non-turreted юниты теперь поворачиваются к цели.
- `REMOVED`: `^123`-ссылки на иконки в `gl.Texture` и подобных; вместо них
  `icontypes.lua` с UV-координатами/атласами и новые icon callouts.
- `REMOVED`: Python bindings для AI.
- `REMOVED`: `UpdateWeaponVectorsMT`, `UpdateBoundingVolumeMT`, `AnimationMT`
  springsettings; `/AdvModelShading`, `AdvUnitShading`; `gl.UnitGL4`,
  `gl.FeatureGL4`, `gl.FeatureShapeGL4`, `gl.UnitShapeGL4`.
- `REMOVED`: поддержка 32-битных сборок.
- `DEPRECATED`: `wupget:DrawUnit/DrawFeature/DrawShield/DrawMaterial`;
  `Spring.GetUnitCommands(unitID, 0)`, `GetFactoryCommands(0)`,
  `Spring.GetCommandQueue`; `ghostedBuildings` engineoption.
- `PARTIAL`: handicap больше не применяется к reclaim; `/group add N` не
  выделяет всю группу; `BeamLaser`/`LightningCannon` передают реальный
  projectileID и соблюдают target volumes/`targetBorder`.
- `PARTIAL`: guard modrules (`guard.guard*`) с изменёнными дефолтами.
- `PARTIAL`: имена реплеев содержат полное имя карты (не обрезаются по
  точке); inline color codes `0x11`/`0x12`; `LogRepeatLimit` default
  10 → 0; GroundDecals-шейдеры загружаются через
  `shaders/GLSL/groundDecals.lua` (старые прямые пути больше не грузятся).
- `PARTIAL`: glTF/GLB support с `s3ocompat` (экспериментально); ограничения
  материалов/текстур.
- `PARTIAL`: `AllowColorFonts`, новые CEG-теги, base64 `Encoding` и др.

### 2026.06 (`changelog-2026-06.markdown`)

- `PARTIAL`: UTF-8 пути поддерживаются; **некоторые файловые обращения стали
  регистрозависимыми** — проверьте имена файлов/скриптов.
- `PARTIAL`: `script:AimWeapon` получает unit-relative heading/pitch вместо
  world-space; `heading` в radians теперь `[-pi; pi)` вместо `[0; tau)`.
- `PARTIAL`: `/aicontrol` заблокирован по умолчанию (`/aiCtrl PlayerName` или
  `/aiCtrlByNum 123` для включения).
- `REMOVED`: `CSphereParticleSpawner` (идентичен `CSimpleParticleSystem`).
- `PARTIAL`: RmlUi 6.0 → 6.2; всегда вывод логов в stdout; archive cache 20 → 21;
  ARM64 nominal support; Lua env sandboxing changes.

### 2026.07 (`changelog-2026-07.markdown`)

- `REMOVED`: Java bindings для Skirmish AI.
- `PARTIAL`: Lua environment sandboxing: LuaSocket больше не инициализируется
  до sandboxing; unsynced LuaRules/LuaGaia получили `io`/`os` и `debug` по
  умолчанию (без devmode).
- `PARTIAL`: ошибки загрузки `modrules.lua` теперь показывают ошибку/попап;
  builders делают дополнительную проверку блокировки при достижении очереди;
  sonar jamming больше не блокирует обычный radar для надводных кораблей;
  mouse4/mouse5 игнорируют mouse ownership.
- `PARTIAL`: новые callouts (`Spring.GetPrevFrameSyncChecksum`,
  `Platform.hasSyncChecksums`, `Platform.architecture`,
  `Spring.GetClosestEnemyUnit`, `wupget:GameLoaded`, `debug.emulate*`,
  `ResourceExcess` и др.).

### 2026.09 (`changelog-2026-09.markdown`)

- `PARTIAL` (смена загрузки LuaGaia): `LuaGaia/main.lua`/`draw.lua` теперь
  загружаются движком с режимом `VFS.GAME .. VFS.MAP` (из `VFS.MAP`); файлы
  LuaGaia в архиве игры начнут загружаться и могут конфликтовать с картой.
- `PARTIAL` (модели): для GLTF/GLB с `s3ocompat = true` изменены оси анимаций
  (Y/Z swapped) — настройте скрипты или `s3ocompat = false`.
- `PARTIAL`: элемент `VBO:ModelsVBO()` теперь **80 байт** вместо 76 (Lua-код,
  хардкодящий stride, нужно обновить).
- `DEPRECATED`: `LuaHandler/Utilities/keysym.lua` и
  `LuaUI/Headers/keysym.h.lua` (работают с предупреждениями).
- `PARTIAL`: новый формат DDS DX10 BC4/BC5/BC7, glTF `COLOR_0`,
  `forcedMapGravityStrength` modrule, `AllowQuit` callin, `NanoParticlesGL4`
  и др.

## Что проверить в первую очередь

1. Поиск в Lua/конфигах удалённых API: `MapArchive/UnmapArchive`, `snext`/
   `spairs`/`sipairs`, `Platform.glSupport*DepthBuffer*`, `^123`-текстуры,
   `gl.UnitGL4/FeatureGL4/...`, `GetAtmosphere("skyDir")`, `tdfID`,
   `Game.allowTeamColors`, `UnitLodDist`, `AdvSky`, `/distdraw`.
2. Shaders: обновить GL4-шейдеры под TRS-трансформы (2025.06) и текущий
   uniform/VBO layout (2026.09, 80 байт); `ModelsVBO`/uniform location 5.
3. Defs: `upright`, `useFootPrintCollisionVolume`, `maxAcc`/`maxDec`,
   `GroundDecals`/`scarTTL`, `firestarter`, `s3ocompat`, `COLOR_0`.
4. LuaGaia: проверить наличие/конфликты `LuaGaia/main.lua`/`draw.lua` в
   игре/карте.
5. Скрипты: `AimWeapon` relative-углы, `BeamLaser`/`LightningCannon`
   projectileID, `UnitDestroyed` 7-й аргумент, `SendToUnsynced` таблицы.
6. Проверить `Engine.FeatureSupport` (см. `LuaConstEngine.cpp`) для
   совместимости между версиями.

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| `attempt to call a nil value` в старом коде | API/константа удалены (`MapArchive`, `snext`, `gl.*GL4`, `Platform.glSupport*DepthBuffer*`) | Замените по списку выше; проверьте `LOG.DEPRECATED` |
| Текст/иконки стали другого цвета | Шрифты зависят от GL color state | Добавьте `gl.Color(...)` перед `gl.Text(...)` или inline-коды |
| `GetConfigInt` вернул не то при `nil` | `nil` теперь означает default, а не `0`/`""` | Передавайте явное значение или используйте обёртку из руководства |
| `GetSelectedUnitsCounts` сломал подсчёт | Ключ `n` удалён из таблицы | Берите второе возвращаемое значение |
| GL4-шейдер ломает модель | TRS-трансформы, uniform location 5, stride 80 байт | Обновите шейдер под 2025.06+ и 2026.09 |
| Модель glTF/GLB повёрнута не так | `s3ocompat=true` меняет оси анимаций в 2026.09 | Проверьте `s3ocompat=false` или адаптируйте анимации |
| Иконки `^123` пропали | Удалены в 2025.06 | Перейдите на `icontypes.lua` (UV/атласы) |
| `SendToUnsynced` с таблицей падает/не передаётся | Функция поддерживает таблицы с 2025.01, но нужно обновление на обеих сторонах | Проверьте версию и типы; см. [../debugging/lua-errors.md](../debugging/lua-errors.md) |
| `LuaGaia` конфликтует с картой после 2026.09 | Файлы `LuaGaia` из архива игры тоже загружаются | Уберите дубли или перенесите логику; см. [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md) |

## Связанные разделы

- [changes-2025-2026.md](changes-2025-2026.md), [checklist.md](checklist.md)
- [../configuration/modoptions.md](../configuration/modoptions.md),
  [../configuration/modrules.md](../configuration/modrules.md)
- [../file-formats/vfs.md](../file-formats/vfs.md)
- [../file-formats/models.md](../file-formats/models.md)
- [index.md](index.md)

??? info "Источники и проверка достоверности"
    - [`doc/site/content/docs/guides/migrating-from-spring.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/migrating-from-spring.md).
    - [`doc/site/content/changelogs/changelog-2025-01-6.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-01-6.markdown),
      [`changelog-2025-04.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-04.markdown),
      [`changelog-2025-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown),
      [`changelog-2026-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown),
      [`changelog-2026-07.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-07.markdown),
      [`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown).
    - Фактическое изменение `AimWeapon` (unit-relative heading/pitch) указано в
      `changelog-2026-06.markdown`; в changelog 2025.06 его нет
      (`VERIFIED_SOURCE`).
    - Руководство по миграции — `DOCUMENTED`; пункты changelog — `VERIFIED_SOURCE`;
      применимость к конкретной игре проверяйте вручную (`PARTIAL`).

## Следующий шаг

Сверьте свою игру с полным списком шагов: [checklist.md](checklist.md).
