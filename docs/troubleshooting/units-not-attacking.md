# Юниты не атакуют

Симптомы: юнит не выбирает цель, не подходит к врагу, не стреляет по приказу
`ATTACK`/`FIGHT` или не реагирует на врага в радиусе. Страница разбирает
причины в Recoil Engine **2026.11.11** (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) и даёт проверенные способы
диагностики. Проверки сверены с pinned-исходниками (`VERIFIED_SOURCE`);
реальные бои в этом окружении не запускались (`PARTIAL`).

## Возможные причины

### 1. Нет оружия / подходящего weaponDef

- У unitDef должны быть `weapons` (массив имён weaponDef) и корректные
  `WeaponDefs`; ошибки загрузки defs/weapondefs прерывают загрузку игры (см.
  [game-wont-load.md](game-wont-load.md)).
- Если у оружия нет цели из-за `targetable`/категорий (`onlyTargetCategory`
  в weaponDef, `category`/`badTargetCategory` и т.п.), юнит не будет
  атаковать неподходящие цели; проверьте def-ы.

### 2. Состояние приказа и fire state

- `fireState` (Hold Fire / Return Fire / Fire at Will) и `moveState`
  (Hold Position/Roam/Repeat) — при `HOLD_FIRE` юнит не стреляет
  автоматически; проверьте `Spring.GetUnitStates` или команды
  `CMD.FIRE_STATE` (см. [weapon-not-firing.md](weapon-not-firing.md)).
- `manualfire`/`commandFire`/`noAutoTarget` у weaponDef: такое оружие не
  стреляет автоматически без явной команды (`Spring.GiveOrderToUnit(...,
  CMD.MANUALFIRE, ...)`/`CMD.ATTACK`).
- Приказы могут блокироваться `AllowCommand`/перехватываться
  `CommandFallback` в synced-гаджетах; проверьте логи/гаджеты.
- Юнит в `MoveCtrl`/скриптовом удержании или оглушён (см.
  [units-not-moving.md](units-not-moving.md)).

### 3. Видимость и цель

- Автоатака требует видимой/радарной цели (LOS/radar); для юнитов под
  туманом войны цель может быть не видна. Проверьте `useLOS`/радар,
  `Spring.GetUnitWeaponTarget`, `Spring.GetUnitWeaponHaveFreeLineOfFire`.
- Для приказов `ATTACK` по земле/области проверьте допустимость цели
  (некоторые приказы не принимают наземные/нейтральные цели).
- Нейтральные/союзные цели не атакуются без принудительного приказа.
- `modrules.fireAtDead.fireAtKilled`/`fireAtCrashing` (default `false`) —
  влияют на стрельбу по умирающим/падающим целям; если игра ожидает старое
  поведение, проверьте modrule ([../configuration/modrules.md](../configuration/modrules.md)).

### 4. Линия огня и геометрия

- `CWeapon::HaveFreeLineOfFire`, `TraceRay`/`LineGroundCol`: в 2026.09
  исправлены случаи, когда луч из-под земли/внутри клифа ошибочно считался
  свободным (оружие переставало стрелять/подходить). Если вы на более старой
  версии — проверьте обновление
  ([`changelog-2026-09.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-09.markdown#L139-L147)).
- Арка/углы наведения: `AimWeapon`/`AimFromWeapon` в unit script должны
  возвращать корректные углы и сигнализировать готовность; non-turreted
  юниты с 2025.06 пытаются поворачиваться к цели (см. changelog 2025.06).
- `minRange`/`weaponRange`/`highTrajectory`: цель может быть слишком близко
  или вне дальности; проверьте `Spring.GetUnitWeaponState`.

### 5. Скрипт юнита и Lua-логика

- Unit script (COB/LUS) не реализует/ломает `AimWeapon`/`FireWeapon`/
  `QueryWeapon`; ошибки Lua в unit script видны в `infolog.txt`.
- `Spring.UnitWeaponFire`/`HoldFire` или Lua-гаджет могут удерживать оружие.
- `UnitDamaged`/`AllowWeaponTargetCheck`/`AllowWeaponTarget` гаджеты могут
  отменять выбор цели (см. Callins в [../lua-api/index.md](../lua-api/index.md)).

## Диагностика

```lua
-- Unsynced Lua (LuaUI/виджет или unsynced-консоль): проверка выбранного юнита
local u = Spring.GetSelectedUnits()[1]
if u and Spring.ValidUnitID(u) then
    local st = Spring.GetUnitStates(u)
    Spring.Echo("firestate:", st.firestate, "movestate:", st.movestate)
    Spring.Echo("cmds:", Spring.GetUnitCommandCount(u),
        "current:", Spring.GetUnitCurrentCommand(u))

    local angleGood, reloadReady, reloadFrame, salvoLeft, stockpiled =
        Spring.GetUnitWeaponState(u, 1)
    Spring.Echo("weapon1 angleGood:", angleGood, "ready:", reloadReady,
        "reloadFrame:", reloadFrame, "salvoLeft:", salvoLeft,
        "stockpiled:", stockpiled,
        "canFire:", Spring.GetUnitWeaponCanFire(u, 1))

    local targetType, isUserTarget, targetID = Spring.GetUnitWeaponTarget(u, 1)
    Spring.Echo("targetType:", targetType, "isUserTarget:", isUserTarget,
        "target:", targetID)
    if targetType == 1 and targetID then -- 1 = Target_Unit
        Spring.Echo("freeLineOfFire:",
            Spring.GetUnitWeaponHaveFreeLineOfFire(u, 1, targetID))
    end
end
```

- Проверьте `infolog.txt` на ошибки загрузки weaponDef/unit script и
  Lua-ошибки.
- Проверьте, что юнит действительно имеет приказ (`GetUnitCommands`/
  `GetUnitCurrentCommand`) и видит цель (LOS/радар).
- Включите `/debug` и посмотрите `Sim::Weapon::*`/`Sim::Unit::UpdateWeaponVectors`
  (не для отладки логики, а чтобы убедиться, что оружие обновляется).
- Сравните с простым юнитом на чистой карте: если он стреляет — проблема в
  def/скрипте/гаджете вашей игры.

## Типичные ошибки

| Симптом | Причина | Решение |
|---|---|---|
| Юнит не реагирует на врага в радиусе | `firestate = HOLD_FIRE` или `manualfire`/`commandFire` | Смените fire state командой `CMD.FIRE_STATE`; выдайте ручную команду/`UnitWeaponFire` |
| Цель не выбирается | `onlyTargetCategory`/`badTargetCategory`/`targetBorder`, цель нейтральна или не в LOS/радаре | Проверьте категории/видимость; выдайте принудительный `CMD.ATTACK` |
| `ATTACK` не работает по земле/области | Приказ не принимает такую цель | Проверьте допустимость цели и тип приказа |
| Оружие не наводится/не стреляет после обновления | `AimWeapon` с 2026.06 получает unit-relative углы | Адаптируйте unit script |
| Цель слишком близко/далеко | `minRange`/`weaponRange`/`highTrajectory` | Проверьте `GetUnitWeaponState("range")` и параметры def |
| `GetUnitWeaponHaveFreeLineOfFire` вернул nil | Вызов без `targetID`/координат | Передайте `targetID` (тип цели 1) или координаты |
| Приказ отменяется | `AllowCommand`/`CommandFallback`/`AllowWeaponTarget` гаджеты | Проверьте synced-гаджеты и логи |
| Нет видимых выстрелов, но урон идёт | Нет `projectile`/`model`/`cegTag` или неверный `weaponType` | См. [weapon-not-firing.md](weapon-not-firing.md) |

??? note "Внутреннее устройство движка (C++)"
    - Выбор цели/`CWeapon::HaveFreeLineOfFire`:
      `rts/Sim/Weapons/*`, `rts/Sim/Units/CommandAI/*`,
      `rts/Game/TraceRay.cpp`.
    - Чтение состояния оружия:
      [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5191-L5305),
      [`GetUnitWeaponCanFire`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5750-L5775),
      [`LuaSyncedRead.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L4246-L4262).
    - Lua unit scripts:
      `rts/Sim/Units/Scripts/LuaUnitScript.cpp`; ошибки LOF/QTPFS —
      `doc/site/content/changelogs/changelog-2026-09.markdown`.

## Ограничения

- Часть причин — гипотезы для проверки на конкретной игре (`PARTIAL`).
- В этом окружении бой не запускался (`PARTIAL`).

## Связанные разделы

- [weapon-not-firing.md](weapon-not-firing.md),
  [units-not-moving.md](units-not-moving.md)
- [../configuration/modrules.md](../configuration/modrules.md)
- [../weapons/index.md](../weapons/index.md),
  [../lua-api/index.md](../lua-api/index.md)
- [../file-formats/models.md](../file-formats/models.md) (piece-имена и
  анимации оружия)

??? info "Источники и проверка достоверности"
    - `rts/Sim/Weapons/*`, `rts/Sim/Units/CommandAI/*`, `rts/Game/TraceRay.cpp`,
      `rts/Lua/LuaSyncedRead.cpp`, `rts/Sim/Units/Scripts/LuaUnitScript.cpp`,
      `doc/site/content/changelogs/changelog-2025-06.markdown`,
      `doc/site/content/changelogs/changelog-2026-09.markdown`.
    - API/сообщения подтверждены по pinned-исходникам (`VERIFIED_SOURCE`);
      запуски боя не выполнялись (`PARTIAL`).

## Следующий шаг

Если цель выбрана и линия огня свободна, но выстрелов нет, смотрите
[weapon-not-firing.md](weapon-not-firing.md).
