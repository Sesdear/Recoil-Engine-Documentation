<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 18-detection-system — система обнаружения

**Каталог проекта:** [`examples/projects/18-detection-system/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/18-detection-system/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`detection_gadget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaRules/Gadgets/detection_gadget.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaRules/main.lua), [`detection_widget.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaUI/Widgets/detection_widget.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/README.md), [`assets.json`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/assets.json), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/modrules.lua), [`movedefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/movedefs.lua), [`sidedata.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/sidedata.lua), [`unitdefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/unitdefs.lua), [`weapondefs.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/gamedata/weapondefs.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/modinfo.lua), [`det_builder.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/objects3d/det_builder.s3o), [`det_ghost.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/objects3d/det_ghost.s3o), [`det_sensor.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/objects3d/det_sensor.s3o), [`det_tank.s3o`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/objects3d/det_tank.s3o), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/pack.sh), [`generate_assets.py`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/tools/generate_assets.py), [`det_unit.tga`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/18-detection-system/unittextures/det_unit.tga)

Учебный проект для Recoil Engine `2026.11.11`
(`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): сочетание нативных механизмов
обнаружения (`sightDistance`/LOS, `radarDistance`, `sonarDistance`,
`stealth`, `sonarStealth`, `canCloak`) с Lua-надстройкой (автоматическая
маскировка Ghost, сенсорный пинг через `GetUnitsInCylinder`/`SetUnitCloak`,
ближние контакты через `GetUnitsInSphere`, чтение `GetUnitLosState` и
UI-индикация).

## Назначение

- Показать, какие свойства обнаружения задаются в UnitDef нативно, а какие
  добавляет Lua:
  - `det_sensor` — здание 2×2 с `radarDistance = 1500`,
    `sonarDistance = 1200`, `sightDistance = 650` и Lua-пингом радиусом 500;
  - `det_ghost` — мобильный юнит с `stealth = true`,
    `sonarStealth = true`, `canCloak = true`, `cloakCost = 1`,
    `cloakCostMoving = 2`, `minCloakDistance = 70`,
    `decloakOnFire = false`;
  - `det_builder` — строитель; `det_tank` — обычный боевой юнит (`det_laser`).
- Продемонстрировать корректные API `2026.11.11`: `Spring.SetUnitCloak`
  (не `SetUnitCloaked` — такого вызова в API нет), `Spring.SetUnitStealth`,
  `Spring.SetUnitSonarStealth`, `Spring.GetUnitIsCloaked`,
  `Spring.GetUnitLosState`, `Spring.GetUnitsInCylinder`,
  `Spring.GetUnitsInSphere`.
- Показать передачу телеметрии в UI через `TeamRulesParams`/`UnitRulesParams`
  и оверлей с F7, кольцами сенсора и статусом выбранного Ghost.

## Требования

- Recoil Engine `2026.11.11`, карта в `maps/`, полное имя игры —
  `Detection Demo 0.1.0`.
- Для демонстрации сенсорного пинга по вражескому Ghost желательно две
  команды (два игрока/клиента или стартовый скрипт с двумя командами и
  тестовым спавном); при одной команде логика и HUD также работают, но
  контактов с врагом не будет.
- `bash`, `zip`/`7z`, Python 3, `luac`.

## Структура

```text
18-detection-system/
├── modinfo.lua
├── assets.json
├── gamedata/
│   ├── modrules.lua
│   ├── movedefs.lua
│   ├── sidedata.lua                # DetectDemo, startUnit det_builder
│   ├── unitdefs.lua                # builder, sensor, ghost, tank
│   └── weapondefs.lua              # noweapon, det_laser
├── LuaRules/
│   ├── main.lua
│   ├── draw.lua
│   └── Gadgets/
│       └── detection_gadget.lua    # synced: cloak/stealth, скан, RulesParams
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── detection_widget.lua    # панель, LOS-биты, кольца (F7)
├── objects3d/                      # det_*.s3o
├── unittextures/det_unit.tga
├── tools/generate_assets.py
├── pack.sh
└── README.md
```

## Ресурсы и модели

Четыре S3O-модели (`det_builder.s3o`, `det_sensor.s3o`, `det_ghost.s3o`,
`det_tank.s3o`) и `det_unit.tga` генерируются процедурно из `assets.json`
скриптом `tools/generate_assets.py` (формат S3O и 32-bit TGA; сторонних
ассетов нет).

## Запуск и упаковка

```bash
./pack.sh sdz        # dist/18-detection-system.sdz
./pack.sh sd7        # dist/18-detection-system.sd7
```

```bash
cp dist/18-detection-system.sdz "$DATA_DIR/games/"
./spring --isolation --isolation-dir "$DATA_DIR" --write-dir /tmp/recoil-wd \
         --game "Detection Demo 0.1.0" --map "<имя карты>"
```

## Объяснение реализации

### Нативные механизмы Recoil

| Механизм | Где задаётся | Поведение |
|---|---|---|
| LOS (прямая видимость) | `sightDistance` в `unitDefs.lua` | Юнит виден в пределах радиуса обзора; бит `LosMask.INLOS` (`1`). |
| Радар | `radarDistance` у `det_sensor` (1500) | Даёт контакты без типа на радаре; `stealth = true` у Ghost предотвращает обнаружение радаром. |
| Сонар | `sonarDistance` у `det_sensor` (1200) | Подводное обнаружение; `sonarStealth = true` предотвращает обнаружение сонаром. |
| Маскировка (cloak) | `canCloak`, `cloakCost`, `cloakCostMoving`, `decloakOnFire` | Скрывает юнит; расходует энергию; `minCloakDistance = 70` задаёт дистанцию, ближе которой враг вызывает деклоак. |
| Биты LOS | `LosMask`: `INLOS=1`, `INRADAR=2`, `PREVLOS=4`, `CONTRADAR=8` | Читаются `Spring.GetUnitLosState(unitID, allyTeam, true)` (raw bitmask) или таблицей при `raw=false`; `Spring.SetUnitLosMask` может отключить обновление битов движком для команды, `Spring.SetUnitLosState` — выставить вручную. |

`UnitDef::UnitDef` (`rts/Sim/Units/UnitDef.cpp`) читает `radarDistance`,
`sonarDistance`, `stealth`, `sonarStealth`, `canCloak`, `cloakCost`,
`cloakCostMoving`, `decloakOnFire`; `Spring.SetUnitCloak` (документированные
режимы: `true`/`false` или число 1 — обычная маскировка, 2 — бесплатная,
3 — бесплатная без деклоака, 4 — «ультимативная»; третий аргумент меняет
`minCloakDistance`) вызывает изменение на следующем `SlowUpdate`.

### Lua-надстройка `LuaRules/Gadgets/detection_gadget.lua` (synced)

- `Initialize`: логирует запуск; `GameStart`: если мир пуст, спавнит
  `det_builder` на стартовой позиции каждой не-Gaia команды и выдаёт 900
  металла/энергии.
- `UnitFinished`: для `det_ghost` вызывает `Spring.SetUnitStealth(unitID, true)`,
  `Spring.SetUnitSonarStealth(unitID, true)`, `Spring.SetUnitCloak(unitID, true)`
  и пишет `det_role`, `det_cloaked`, `det_stealth`, `det_sonar_stealth` в
  `UnitRulesParams`; для `det_sensor` — `det_role = "sensor"` и
  `det_ping_radius = 500`.
- `UnitCloaked`/`UnitDecloaked`: обновляют `det_cloaked` (0/1).
- `GameFrame` каждые `SCAN_FRAMES = 30` кадров вызывает `ScanTeams(frame)`:
  1. Для каждого живого `det_sensor` берёт позицию
     `Spring.GetUnitPosition(sensorID)` и запрашивает
     `Spring.GetUnitsInCylinder(sx, sz, 500)` (2D-круг в плоскости XZ). Для
     каждого враждебного юнита:
     - если это Ghost (`ghostUnits[unitID]`), увеличивает
       `det_contacts` команды сенсора; если Ghost замаскирован
       (`Spring.GetUnitIsCloaked`), вызывает `Spring.SetUnitCloak(unitID, false)`
       («пинг» раскрывает маскировку). Владельцу Ghost увеличивается
       `det_ping_events`, в `UnitRulesParams` Ghost пишутся
       `det_pinged_frame`, `det_pinged_by`, `det_cloaked = 0`;
     - читает `Spring.GetUnitLosState(unitID, sensorAlly, true)` и, если
       установлен `INLOS` или `INRADAR` (проверка битов арифметикой
       `HasBit`, без оператора `&`, т. к. Lua 5.1 его не имеет), увеличивает
       `det_los_contacts`.
  2. Запрашивает `Spring.GetUnitsInSphere(sx, sy, sz, 220)` (3D-сфера) и
     считает вражеских Ghost в радиусе 220 — `det_close_contacts`.
  3. Для каждого Ghost читает `Spring.GetUnitLosState(ghostID, allyTeam, true)`
     по всем чужим allyteam, формирует строку `det_los_masks` вида
     `"allyTeam:mask,..."` и обновляет `det_cloaked`.
  4. Публикует в `TeamRulesParams` (`{ allied = true }`) поля `det_sensors`,
     `det_ghosts`, `det_cloaked`, `det_pinged`, `det_contacts`,
     `det_close_contacts`, `det_los_contacts`, `det_scan_frame`,
     `det_ping_events`; раз в 300 кадров пишет сводку в лог.

> Важно: в API `2026.11.11` нет `Spring.SetUnitCloaked` — используется
> `Spring.SetUnitCloak` (`LuaSyncedCtrl::SetUnitCloak`,
> `rts/Lua/LuaSyncedCtrl.cpp`).

### Виджет `LuaUI/Widgets/detection_widget.lua` (unsynced)

- `KeyPress` по `F7` (`Spring.GetKeyCode("f7")`) скрывает/показывает оверлей;
  состояние хранится в `Spring.SetConfigInt("detection_overlay_visible", ...)`.
- `Update` каждый кадр обновляет `cachedSelected`: имя, роль, позиция,
  `Spring.GetUnitIsCloaked`, `Spring.GetUnitLosState(unitID, allyTeam, true)`,
  `Spring.IsUnitInLos`, `Spring.IsUnitInRadar`, `det_pinged_frame`,
  `det_los_masks`, `UnitDefs[defID].radarDistance`.
- `DrawScreen` рисует панель (`gl.Rect`/`gl.Text`) со счётчиками команды и
  расшифровкой битов LOS/radar (`LOS+RADAR`, `PREVLOS`, `CONTRADAR`) через
  арифметический `HasBit`.
- `DrawWorld` (`gl.BeginEnd(GL.LINE_LOOP)`, `gl.LineWidth(2)`,
  `gl.DepthTest(false)`) рисует:
  - для выбранного `det_sensor` — голубое кольцо радиуса 500 (Lua-пинг) и
    жёлтое кольцо `UnitDefs[defID].radarDistance` (нативный радар);
  - для выбранного Ghost — малое кольцо (зелёное, если замаскирован,
    красное, если деклоакирован).

```mermaid
flowchart TB
  subgraph Native["Нативно (движок)"]
    UD["UnitDef: sightDistance, radarDistance,<br/>sonarDistance, stealth, sonarStealth, canCloak"] --> ENG["LOS / radar / sonar / cloak"]
    ENG --> L["LosMask: INLOS, INRADAR,<br/>PREVLOS, CONTRADAR"]
  end
  subgraph Lua["Lua-надстройка"]
    G["detection_gadget.lua (synced)"] -->|"SetUnitStealth/SonarStealth/Cloak"| ENG
    G -->|"GetUnitsInCylinder(500)<br/>GetUnitsInSphere(220)"| Q["Поиск контактов"]
    G -->|"GetUnitLosState(raw=true)"| L
    G -->|"TeamRulesParams / UnitRulesParams: det_*"| W["detection_widget.lua (LuaUI)"]
  end
  Q -->|"SetUnitCloak(false) при пине"| G
```

## Ожидаемый результат

- В логе: `[detection] gadget initialized`, `spawned det_builder ...`,
  `ghost configured (stealth + sonarStealth + cloak): <unitID>` после
  постройки Ghost, периодические сводки `[detection] team=... sensors=...
  ghosts=... cloaked=... contacts=... close=... los=...`.
- HUD (F7) показывает число сенсоров/Ghost/замаскированных, контакты пина,
  ближние контакты, LOS/радар-контакты, число событий пинга по Ghost и кадр
  скана; для выбранного юнита — Cloak/LOS/Radar и расшифровку
  `GetUnitLosState`, а для Ghost — строку масок по allyteam.
- В мире вокруг выбранного сенсора видны кольца 500 и `radarDistance`; вокруг
  Ghost — зелёное/красное кольцо. При приближении вражеского Ghost к сенсору
  в радиусе 500 Lua-пинг снимает маскировку (Ghost деклоакирован, у его
  команды растёт `det_ping_events`).

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/18-detection-system.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

**Статическая проверка и headless runtime smoke (`VERIFIED_RUNTIME` для загрузки; `PARTIAL` для полного матча и рендера).**

Проверено:

- синтаксис всех `.lua` через `luac -p` (Lua 5.4.8; код совместим с
  Lua 5.1 — битовые операции заменены арифметическим `HasBit`);
- `assets.json` и генератор: созданы 4 S3O и `det_unit.tga`;
- `./pack.sh sdz` создал `dist/18-detection-system.sdz` (18 файлов);
- сигнатуры и семантика API сверены с `LuaSyncedCtrl.cpp`
  (`SetUnitCloak`, `SetUnitStealth`, `SetUnitSonarStealth`),
  `LuaSyncedRead.cpp` (`GetUnitLosState`, `GetUnitsInCylinder`,
  `GetUnitsInSphere`, `GetUnitIsCloaked`), `LuaSyncedCtrl.cpp` (`@enum LosMask`)/inventory
  `LosMask`, `UnitDef.cpp` (`radarDistance`, `sonarDistance`, `stealth`,
  `sonarStealth`, `canCloak`, `cloakCost`).

Не проверялось: запуск с реальной игровой картой, реальная видимость/радар/сонар и деклоак в
рантайме, поведение `SetUnitCloak` на следующем `SlowUpdate`, отображение
колец на рельефе (кольца рисуются на постоянной высоте `y+3` и могут
пересекаться с землёй на склонах), работа с двумя клиентами.

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
python3 -m json.tool assets.json >/dev/null
./pack.sh sdz
7z l dist/18-detection-system.sdz | head -40
```

## Ограничения и риски

- Кольца в `DrawWorld` плоские (на высоте юнита), без выборки рельефа по
  окружности; на неровной карте визуально могут «уходить» под землю.
- Сенсорный пинг — искусственное игровое правило поверх нативных
  LOS/radar/sonar; он принудительно вызывает `SetUnitCloak(false)` для
  Ghost в радиусе 500, но не отменяет `stealth`/`sonarStealth` (это разные
  свойства).
- `GetUnitLosState` в UI ограничен LOS-доступом игрока; для вражеских юнитов
  вне видимости данные могут быть неполными.
- Сканы идут раз в 30 кадров и обходят юниты в цилиндре/сфере; при большом
  числе юнитов это дополнительная нагрузка на synced-поток (для демо мала).
- `AllowUnitCloak`/`AllowUnitDecloak` не переопределяются; управление
  маскировкой выполняет движок и Lua-пинг.

## Источники

- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp) — `SetUnitCloak`, `SetUnitStealth`, `SetUnitSonarStealth`, `SetUnitLosMask`, `SetUnitLosState` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp) — `GetUnitLosState`, `GetUnitsInCylinder`, `GetUnitsInSphere`, `GetUnitIsCloaked` (`VERIFIED_SOURCE`).
- [`rts/Sim/Units/UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp) — `radarDistance`, `sonarDistance`, `stealth`, `sonarStealth`, `canCloak`, `cloakCost`, `minCloakDistance`, `decloakOnFire` (`VERIFIED_SOURCE`).
- [`rts/Lua/LuaSyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2918-L2924) — биты `LosMask` (`@enum LosMask`, `VERIFIED_SOURCE`).
- [`rts/Lua/LuaHandle.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp) — call-in `UnitCloaked`/`UnitDecloaked` и др. (`VERIFIED_SOURCE`).
- [`cont/base/springcontent/LuaGadgets/gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua) — вызовы call-in гаджетов (`VERIFIED_SOURCE`).
- [`docs/lua-api/constants/losmask.md`](../lua-api/constants/losmask.md) — таблица `LosMask` в локальной документации.

См. также [CLI движка](../getting-started/cli.md) и шаблон
[rts-starter](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/README.md).

<div class="lesson-nav" markdown>

[← 17-custom-gadget — пользовательский Gadget и синхронизация состояния в UI](17-custom-gadget.md){ .md-button }

[Далее: 19-custom-command — пользовательская игровая команда →](19-custom-command.md){ .md-button .md-button--primary .lesson-next }

</div>
