# Распад конструкций (construction decay)

**Статус:** `VERIFIED_SOURCE` (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Механизм описан по `ModInfo.cpp`, `Unit.cpp` и `LuaConstGame.cpp`.

## Настройка в `gamedata/modrules.lua`

Секция `construction` читается в `CModInfo::Init` ([`rts/Sim/Misc/ModInfo.cpp#L254-L262`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L254-L262), `VERIFIED_SOURCE`):

| Ключ `modrules.lua` | Поле `ModInfo` | Значение по умолчанию (`ResetState`) | Примечание |
|---|---|---|---|
| `constructionDecay` | `bool constructionDecay` | `true` | Включает распад недостроенных объектов |
| `constructionDecayTime` | `int constructionDecayTime` | `int(6.66 * GAME_SPEED)` = `199` (в кадрах) | В файле задаётся в **секундах**, парсер умножает на `GAME_SPEED = 30` |
| `constructionDecaySpeed` | `float constructionDecaySpeed` | `0.03` | Влияет на скорость распада (см. формулу) |
| `insertBuiltUnitMoveCommand` | `bool` | `true` | Выдавать ли движение с площадки фабрики |
| `useYardmapsForQueuedBuildOverlap` | `bool` | `false` | Проверка пересечения очередей по yardmap |

Значения по умолчанию: [`ModInfo.cpp#L62-L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L62-L72); парсинг `constructionDecayTime` как секунд: [`ModInfo.cpp#L258`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L258) (`VERIFIED_SOURCE`).

В Lua эти параметры доступны только для чтения через `Game.constructionDecay`, `Game.constructionDecayTime` (в кадрах), `Game.constructionDecaySpeed`, `Game.useYardmapsForQueuedBuildOverlap` ([`LuaConstGame.cpp#L142-L149`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L142-L149), `VERIFIED_SOURCE`). Сеттеров в Lua нет: изменить правила в рантайме можно только правкой C++ или перезагрузкой игры с другим `modrules.lua` (`UNSUPPORTED` для Lua API).

```lua
-- gamedata/modrules.lua (иллюстративный фрагмент)
return {
    construction = {
        constructionDecay = true,
        constructionDecayTime = 6.66,   -- секунд; внутри станет ~199 кадров
        constructionDecaySpeed = 0.03,
        insertBuiltUnitMoveCommand = true,
        useYardmapsForQueuedBuildOverlap = false,
    },
}
```

## Формула распада

Код находится в `CUnit::SlowUpdate` ([`Unit.cpp#L1113-L1138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1113-L1138), `VERIFIED_SOURCE`). `SlowUpdate` вызывается раз в `UNIT_SLOWUPDATE_RATE = 15` кадров (0.5 с при `GAME_SPEED = 30`) ([`GlobalConstants.h#L52-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L60), `VERIFIED_SOURCE`). Для юнита в состоянии `beingBuilt`:

```text
framesSinceLastNanoAdd = gs.frameNum - lastNanoAdd
если constructionDecay && framesSinceLastNanoAdd > constructionDecayTime:
    buildDecay = buildTime * constructionDecaySpeed
    buildDecay = 1 / max(0.001, buildDecay)
    buildDecay = min(buildProgress, buildDecay)

    health         = max(0, health - maxHealth * buildDecay)
    buildProgress -= buildDecay
    AddResources({ cost.metal * buildDecay, 0 }, /*useIncomeMultiplier=*/ false)

    UnitConstructionDecayed(this,
        framesSinceLastNanoAdd / GAME_SPEED,      -- время с последнего build power
        UNIT_SLOWUPDATE_RATE / GAME_SPEED,        -- период итерации (0.5 с)
        buildDecay)                               -- доля распада

    если health <= 0 или buildProgress <= 0:
        KillUnit(nullptr, false, true, -DAMAGE_CONSTRUCTION_DECAY)
```

Ключевые детали (`VERIFIED_SOURCE`):

- `lastNanoAdd` обновляется в самом начале `CUnit::AddBuildPower` — даже при `amount == 0` ([`Unit.cpp#L2071-L2076`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2076)). Поэтому `CMD.WAIT` у строителя/фабрики, вызывающий `AddBuildPower(this, 0)` ([`Builder.cpp#L307-L316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L307-L316), [`Factory.cpp#L262-L267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L262-L267)), защищает нанофрейм от распада.
- Распад проверяется только для `beingBuilt` и не применяется к оглушённым юнитам: ветка `if (IsStunned()) { ... return; }` стоит выше ([`Unit.cpp#L1097-L1113`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1097-L1113)). При этом оглушённый недострой не получает и урона от decay.
- Возвращается **только металл** (`cost.metal * buildDecay`), с `useIncomeMultiplier=false`; энергия не возвращается.
- Смерть от распада приходит с кодом урона `-DAMAGE_CONSTRUCTION_DECAY`; в Lua он экспортируется как `Game.envDamageTypes.ConstructionDecay` ([`LuaConstGame.cpp#L313-L316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L313-L316), `VERIFIED_SOURCE`).
- `UnitConstructionDecayed` вызывается на каждом шаге распада с параметрами `unitID, unitDefID, unitTeam, timeSinceLastBuild, iterationPeriod, part` ([`LuaHandle.cpp#L1220-L1250`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1220-L1250), `VERIFIED_SOURCE`).

### Пример расчёта

При `buildTime = 100`, `constructionDecaySpeed = 0.03`:

- `buildDecay = 1 / (100 * 0.03) = 0.3333` доли `buildProgress` за один `SlowUpdate` (0.5 с), с ограничением `min(buildProgress, 0.3333)`;
- каждый такой тик здоровье уменьшается на `maxHealth * 0.3333` и возвращается `metalCost * 0.3333` металла;
- на полный распад с `buildProgress = 1` уходит 3 тика `SlowUpdate` (≈1.5 с) при условии, что `health` не обнулится раньше (обычно здоровье и прогресс связаны).

Это арифметическое следствие формулы, а не результат запуска; поведение зависит от `buildTime`, `health/maxHealth` и частоты обновлений. Если `constructionDecaySpeed <= 0`, делитель `max(0.001, ...)` даёт `buildDecay = 1000`, который зажимается к `buildProgress`: объект уничтожается за один тик. Если нужен «медленный» распад — задавайте положительное маленькое значение и/или увеличивайте `constructionDecayTime`; полностью отключить распад — `constructionDecay = false`.

## Отмена у фабрики и распад у строителя

| Ситуация | Что происходит | Источник | Статус |
|---|---|---|---|
| Строитель прекратил стройку (`CMD_STOP`/новая команда) | `CBuilder::StopBuild` отпускает цель, нанофрейм остаётся; через `constructionDecayTime` он начнёт распадаться (если никто не ассистит) | [`Builder.cpp#L714-L746`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L714-L746), [`Unit.cpp#L1113-L1138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1113-L1138) | `VERIFIED_SOURCE` |
| Фабрика отменила производство (`CMD_STOP`) | `CFactory::StopBuild` сразу возвращает metal (`cost.metal * buildProgress`) и уничтожает нанофрейм; до распада дело не доходит | [`Factory.cpp#L337-L353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L337-L353) | `VERIFIED_SOURCE` |
| Нанофрейм получил `AddBuildPower(0)` (WAIT) | `lastNanoAdd` обновлён, распад откладывается | [`Unit.cpp#L2071-L2076`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2076) | `VERIFIED_SOURCE` |

## Иллюстративный пример: контроль распада

```lua
-- Не запускалось в движке; LuaRules (synced).
-- Наблюдаем за распадом и публикуем прогресс в UnitRulesParam для UI.
-- Прямого Lua API AddBuildPower нет; остановить распад можно только
-- строителем/фабрикой или CMD_WAIT на активной стройке.
function UnitConstructionDecayed(unitID, unitDefID, unitTeam,
                                 timeSinceLastBuild, iterationPeriod, part)
    -- Можно уведомить UI через RulesParam, не вмешиваясь в симуляцию.
    Spring.SetUnitRulesParam(unitID, "decayPart", part)
    local since = (Spring.GetUnitRulesParam(unitID, "decaySince") or 0) + part
    Spring.SetUnitRulesParam(unitID, "decaySince", since)
end

function UnitFinished(unitID)
    Spring.SetUnitRulesParam(unitID, "decayPart", nil)
    Spring.SetUnitRulesParam(unitID, "decaySince", nil)
end
```

> В примере намеренно нет попытки «подлечить» нанофрейм: в Lua API нет функции прямого добавления build power (`AddBuildPower` не экспортирован), а `Spring.SetUnitHealth` меняет здоровье, но не `buildProgress` (см. [repair-reclaim-assist.md](repair-reclaim-assist.md)). Чтобы остановить распад, нужно назначить строителя/фабрику или `CMD_WAIT` на активную стройку.

## Связанные разделы

- [index.md](index.md) — общий пайплайн строительства.
- [../economy/construction-costs.md](../economy/construction-costs.md) — `buildTime` и стоимость.
- [../economy/storage-and-income.md](../economy/storage-and-income.md) — возврат металла и статистика.
