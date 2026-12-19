# Чек-лист миграции

Пошаговый список для перевода игры/мода со Spring 105 или раннего Recoil
2025–2026 на **Recoil Engine 2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Отмечайте пункты после
фактической проверки в вашем контенте; команды выполняйте на копии данных.

## 0. Подготовка

- [ ] Зафиксировать текущую версию движка/архивов и сделать резервную копию
      (`games/`, `maps/`, `springsettings.cfg`).
- [ ] Проверить версию: `./spring --sync-version` → `2026.11.11`.
- [ ] Проверить, что платформа входит в официальную матрицу (x86-64 Linux,
      arm64 Linux, x86-64 Windows) или готова к самостоятельной сборке
      (`ENGINE_VERSION.md`).
- [ ] Проверить, что все архивы — `.sd7`/`.sdz`/`.sdd` с `modinfo.lua`/
      `mapinfo.lua` в корне; для `.sd7` — не-солидное сжатие (`-ms=off`).

## 1. Конфигурация и запуск

- [ ] Просмотреть `springsettings.cfg`: убрать `deprecated`-ключи
      (`UnitLodDist`, `UseVBO`, `UsePBO`, `AdvSky`, `AdvUnitShading` и др. —
      см. [../configuration/engine-config.md](../configuration/engine-config.md)).
- [ ] Проверить `LogSections`/`LogFlushLevel`; при миграции включить уровень
      `LOG.DEPRECATED` (37), чтобы увидеть устаревшие вызовы.
- [ ] Проверить start script: `FixedRNGSeed`, `RecordDemo`, `StartPosType`,
      `[MODOPTIONS]`/`[MAPOPTIONS]` (значения — строки; используйте
      `tonumber`), `[TEAMn]`/`[ALLYTEAMn]`/`[PLAYERn]` ([../configuration/start-scripts.md](../configuration/start-scripts.md)).
- [ ] Проверить `modinfo.lua`: `name`, `modtype` (1 для primary), `version`,
      `depend`/`replace`; убедиться, что зависимости находятся
      (`LogSections=ArchiveScanner:30,VFS:30`, `--calc-checksum`).
- [ ] Проверить `modrules.lua`: валидный Lua, `return`-таблица, нет
      удалённых/неизвестных ключей; ошибки теперь приводят к попапу
      ([../configuration/modrules.md](../configuration/modrules.md)).

## 2. Удалённые/изменённые Lua API (из `migrating-from-spring.md`)

- [ ] `Spring.MapArchive`/`UnmapArchive` → `VFS.UseArchive` (unsynced).
- [ ] `snext`/`spairs`/`sipairs` → `next`/`pairs`/`ipairs`.
- [ ] `Spring.Marker*` `0` → `false` для `onlyLocal`.
- [ ] `GetConfig*`: учесть `nil` как default (или добавьте обёртку как в
      руководстве).
- [ ] `GetSelectedUnitsSorted`/`Counts` → второе возвращаемое значение вместо
      `n`.
- [ ] Удалённые константы `Platform.glSupport*DepthBuffer*` →
      `Platform.glSupportDepthBufferBitDepth`.
- [ ] `UnitUnitCollision` возврат игнорируется; одно событие на коллизию.
- [ ] Замена шрифтового цвета: `gl.Color` перед `gl.Text` или inline-коды.
- [ ] `^123`-текстуры иконок → `icontypes.lua` UV/атласы + icon API.
- [ ] `tdfID` удалён; `Game.allowTeamColors` удалён; `gl.UnitGL4/
      FeatureGL4/FeatureShapeGL4/UnitShapeGL4` удалены;
      `GetAtmosphere("skyDir")` = nil.
- [ ] Проверить `Engine.FeatureSupport` и `Engine.version*` для условной
      совместимости.

## 3. Defs и модели

- [ ] `upright = true` для hover/ship юнитов, если нужно старое выравнивание.
- [ ] `useFootPrintCollisionVolume` + `collisionVolumeScales` (иначе
      footprint volume вместо сферы).
- [ ] `acceleration`/`brakeRate` → `maxAcc`/`maxDec` (рекомендуется).
- [ ] `GroundDecals` (bool) + `scarTTL` вместо старой семантики; `firestarter`
      без ограничения 10000; `windup`/салво-теги — проверить.
- [ ] Модели: S3O/3DO/glTF/GLB/Assimp-whitelist; `MAX_PIECES_PER_MODEL=65534`
      (но избегать сотен pieces); `MAX_MODEL_OBJECTS=3840`.
- [ ] glTF/GLB: `s3ocompat` (2026.09 — оси анимаций Y/Z swapped), `COLOR_0`;
      материалы/текстуры через метаданные `tex1`/`tex2`/`unittextures/`.
- [ ] Шейдеры: TRS-трансформы вместо матриц (2025.06); uniform location 5
      `uvec3` (2025.04); `VBO:ModelsVBO()` stride 80 байт (2026.09);
      удалённые `groundDecals.lua`/`gl.*GL4` API.
- [ ] Текстуры: DDS/BC, без палитровых изображений; S3O `tex1` (RGB+teamcolor
      alpha), `tex2` (glow/reflectivity/alpha); проверить переворот DDS.

## 4. Lua-скрипты и контексты

- [ ] Проверить `AimWeapon`: unit-relative heading/pitch; heading radians
      `[-pi; pi)`; `BeamLaser`/`LightningCannon` projectileID.
- [ ] Проверить `UnitDestroyed` (7-й аргумент `weaponDefID`), типы урона
      `Game.envDamageTypes`, `UnitConstructionDecayed`.
- [ ] Synced-код: нет `io/os/debug`, `collectgarbage`, `dofile/loadfile/
      require`; `math.random` — synced; `pairs`/`next` — synced-версии.
- [ ] Unsynced LuaRules/LuaGaia (2026.07): доступны `io/os/debug` — проверить,
      что это не ломает sandbox-ожидания игры.
- [ ] `SendToUnsynced` таблицы (2025.01); допустимые типы; не слать большие
      таблицы каждый кадр.
- [ ] `loadstring` без байткода (2025.04; devmode — можно).
- [ ] Проверить виджеты/гаджеты на ошибки загрузки (`GetInfo`, `Initialize`,
      `Failed to load`, `Removed gadget`), см.
      [../troubleshooting/widget-not-shown.md](../troubleshooting/widget-not-shown.md),
      [../troubleshooting/gadget-not-loaded.md](../troubleshooting/gadget-not-loaded.md).
- [ ] LuaGaia: `LuaGaia/main.lua`/`draw.lua` теперь грузятся с
      `VFS.GAME .. VFS.MAP`; проверить конфликты игра/карта.
- [ ] Проверить новые ограничения/ошибки: `math.clamp` (lower > upper),
      NaN/Infinity из Lua, `Spring.SetProjectileTarget` ошибки на неверных
      аргументах, `stockpileTime` negatives запрещены.
- [ ] `LuaRules/main.lua`/виджеты: проверить `GetInfo`/`GetName` и
      `GetUnitCommands`/`CommandCount`.

## 5. Сеть, реплеи, сохранения

- [ ] Проверить sync-совместимость: `--sync-version` и checksum архивов у
      всех участников; протокол 2025.04 `NETMSG_MAPDRAW` несовместим со
      старыми клиентами.
- [ ] Проверить desync-риски в synced-Lua (порядок, random, wall-clock,
      unsynced-приказы); см. [../debugging/desync-debugging.md](../debugging/desync-debugging.md).
- [ ] Формат реплеев/имена файлов: UTC timestamp, полное имя карты (2025.06);
      `DemoFileExtension` (default `sdfz`); старые реплеи требуют
      соответствующую версию движка/контента.
- [ ] Сохранения `.ssf`/`.slsf`: не гарантируют точного продолжения; проверить
      загрузку после миграции.

## 6. Проверка и релиз

- [ ] Запустить игру в `spring-headless` (симуляция) и в `spring` (рендер);
      проверить `infolog.txt` на `ERROR`/`DEPRECATED`/`Failed`.
- [ ] Проверить ключевые сценарии (спавн, движение, бой, строительство,
      UI-виджеты, LuaGaia, реплеи).
- [ ] Проверить, что нет `content_error`, падений и расхождений checksum.
- [ ] При изменении производительности — использовать
      `../../benchmarks/README.md` (результаты не
      выдумывать; фиксировать конфигурацию и сырые логи).
- [ ] Проверить совместимость с `tools/sync-test`/`test/synctest` при
      изменении C++/Lua-симуляции (если применимо).

## Связанные разделы

- [from-spring.md](from-spring.md), [changes-2025-2026.md](changes-2025-2026.md)
- [../troubleshooting/index.md](../troubleshooting/index.md)
- [../configuration/index.md](../configuration/index.md)
- [../file-formats/index.md](../file-formats/index.md)

## Источники

`doc/site/content/docs/guides/migrating-from-spring.md`,
`doc/site/content/changelogs/*.markdown`, `doc/pr-changelogs/*.md`,
`reading` исходников pinned commit.
