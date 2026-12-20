# Распад конструкций (construction decay)

Страница объясняет, что происходит с недостроенным нанофреймом, если строитель перестал вливать в него build power: как настроить `constructionDecay` в `gamedata/modrules.lua`, как считается распад, чем он отличается от отмены на фабрике и какие Lua-call-in'ы его отслеживают. Практические настройки и пример идут первыми, C++-подробности и источники — в закрытых блоках.

??? info "Источники и проверка достоверности"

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

## Описание параметров

| Параметр | Тип | По умолчанию | Назначение | Пример использования |
|---|---|---|---|---|
| `construction.constructionDecay` | bool | `true` | Включает распад недостроенных объектов | `constructionDecay = true` |
| `construction.constructionDecayTime` | number (секунды в `modrules.lua`) | `6.66` с (`199` кадров) | Задержка перед началом распада после последнего build power | `constructionDecayTime = 10` |
| `construction.constructionDecaySpeed` | number | `0.03` | Скорость распада (`buildDecay = 1 / (buildTime * speed)`) | `constructionDecaySpeed = 0.01` |
| `construction.insertBuiltUnitMoveCommand` | bool | `true` | Добавлять `CMD_MOVE` при выпуске наземного юнита | `false` |
| `construction.useYardmapsForQueuedBuildOverlap` | bool | `false` | Проверять пересечение очередей по yardmap | `true` |
| `Game.constructionDecay` | bool | — | Lua-чтение настройки (только чтение) | `if Game.constructionDecay then ... end` |
| `Game.constructionDecayTime` | int (кадры) | `199` | Lua-чтение времени в кадрах | `frame > Game.constructionDecayTime` |
| `Game.constructionDecaySpeed` | number | `0.03` | Lua-чтение скорости | `Game.constructionDecaySpeed` |
| `Game.envDamageTypes.ConstructionDecay` | int | — | Код урона при смерти от распада | `-Game.envDamageTypes.ConstructionDecay` |

## Проверка в игре

1. Поставьте строителем здание с заметным `buildTime` (например, `buildTime = 300`) и дайте ему немного построить.
2. Отведите строителя (`CMD_MOVE` или `CMD_STOP`) и ждите: в течение `constructionDecayTime` (около 6.66 с по умолчанию) нанофрейм стоит, затем начинает терять здоровье/прогресс и исчезает.
3. В `infolog.txt`/UI проверьте, что вызывается `UnitConstructionDecayed`, а `UnitRulesParam` `decaySince`/`decayPart` обновляются; при исчезновении нанофрейма металл частично возвращается команде.
4. Для проверки `CMD.WAIT`: во время стройки отправьте `CMD.WAIT` (или `SHIFT`-очередь фабрики с `WAIT`) и убедитесь, что нанофрейм не распадается дольше `constructionDecayTime`, пока стоит в очереди.
5. Попробуйте отключить распад через `constructionDecay = false` в `modrules.lua` и перезапустить игру: нанофрейм должен оставаться без изменений неограниченно долго.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Нанофрейм распадается мгновенно | В `modrules.lua` задано `constructionDecaySpeed <= 0` или очень большое `buildTime`/маленькое время | Проверьте `Game.constructionDecaySpeed`; при `<= 0` делитель зажимается к `0.001` и `buildDecay` становится огромным |
| Нанофрейм не распадается после отмены `CMD_STOP` у фабрики | Фабрика не оставляет нанофрейм: `CFactory::StopBuild` сразу убивает его и возвращает металл | Это штатное поведение; распад актуален для строителя |
| Нанофрейм стоит дольше ожидаемого | Строитель/фабрика в `CMD.WAIT` продолжают вызывать `AddBuildPower(0)` и обновлять `lastNanoAdd` | Уберите `WAIT`/уведите строителя; `lastNanoAdd` обновляется даже при `amount == 0` |
| Оглушённый недострой не распадается | Ветка `IsStunned()` выходит из `SlowUpdate` раньше проверки decay | Учитывайте при балансе EMP; после оглушения отсчёт продолжается |
| Ожидается возврат энергии при распаде | Распад возвращает только металл `cost.metal * buildDecay` с `useIncomeMultiplier=false` | Учитывайте в экономике; энергия не возвращается |
| Попытка изменить `constructionDecay` из Lua | Значения `Game.*` только для чтения, сеттеров нет | Меняйте `gamedata/modrules.lua` и перезапускайте матч |
| `Spring.SetUnitHealth` не останавливает распад | Функция меняет здоровье, но не `buildProgress` и не обновляет `lastNanoAdd` | Используйте строителя/фабрику/`CMD.WAIT`, а не Lua-подмену прогресса |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Условие и вычисление.** В `CUnit::SlowUpdate` сначала проверяется `IsStunned()` (`if (IsStunned()) { ... return; }` выше ветки `beingBuilt`). Для `beingBuilt`: `framesSinceLastNanoAdd = gs.frameNum - lastNanoAdd`; если `constructionDecay && framesSinceLastNanoAdd > constructionDecayTime`: `buildDecay = 1 / max(0.001, buildTime * constructionDecaySpeed)`, затем `min(buildProgress, buildDecay)`. Здоровье уменьшается на `maxHealth * buildDecay`, `buildProgress -= buildDecay`, возвращается `AddResources({cost.metal * buildDecay, 0}, false)`, вызывается `UnitConstructionDecayed(unitID, unitDefID, team, framesSinceLastNanoAdd / GAME_SPEED, UNIT_SLOWUPDATE_RATE / GAME_SPEED, buildDecay)`, и при `health <= 0 || buildProgress <= 0` вызывается `KillUnit(nullptr, false, true, -DAMAGE_CONSTRUCTION_DECAY)` ([`Unit.cpp#L1097-L1138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1097-L1138), `VERIFIED_SOURCE`).

    **Парсинг `modrules.lua`.** `constructionDecayTime` читается как float в секундах и приводится к кадрам через `GAME_SPEED`: `int(6.66 * GAME_SPEED) = 199` по умолчанию ([`ModInfo.cpp#L254-L262`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L254-L262), [`ModInfo.cpp#L62-L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L62-L72), `VERIFIED_SOURCE`). В Lua экспортируются `Game.constructionDecay`, `Game.constructionDecayTime`, `Game.constructionDecaySpeed`, `Game.useYardmapsForQueuedBuildOverlap` ([`LuaConstGame.cpp#L142-L149`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L142-L149), `VERIFIED_SOURCE`). `DAMAGE_CONSTRUCTION_DECAY` экспортируется как `Game.envDamageTypes.ConstructionDecay` ([`LuaConstGame.cpp#L313-L316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L313-L316), `VERIFIED_SOURCE`).

    **Связь с `CMD_STOP` фабрики.** `CFactory::StopBuild` возвращает `cost.metal * buildProgress` и вызывает `KillUnit(..., DAMAGE_FACTORY_CANCEL)` сразу, поэтому decay к нанофреймам, отменённым на фабрике, не применяется ([`Factory.cpp#L337-L353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L337-L353), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - Механика распада: [`Unit.cpp#L1097-L1138`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1097-L1138), [`Unit.cpp#L2071-L2076`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2076), [`Builder.cpp#L307-L316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Builder.cpp#L307-L316), [`Factory.cpp#L262-L267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L262-L267), [`Factory.cpp#L337-L353`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/Factory.cpp#L337-L353).
    - Настройки и Lua: [`ModInfo.cpp#L62-L72`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L62-L72), [`ModInfo.cpp#L254-L262`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/ModInfo.cpp#L254-L262), [`LuaConstGame.cpp#L142-L149`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L142-L149), [`LuaConstGame.cpp#L313-L316`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaConstGame.cpp#L313-L316), [`LuaHandle.cpp#L1220-L1250`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1220-L1250).
    - `VERIFIED_SOURCE`: формула, условия и значения по умолчанию подтверждены по pinned-исходникам; `PARTIAL`: пример `UnitConstructionDecayed` и пример расчёта иллюстративные, не запускались в движке.

## Связанные материалы

- [index.md](index.md) — создание строителя и фабрики.
- [../economy/construction-costs.md](../economy/construction-costs.md) — `buildTime` и стоимость.
- [../economy/storage-and-income.md](../economy/storage-and-income.md) — возврат металла и статистика.
- [buildpower-assist.md](buildpower-assist.md) — assist и `CMD.WAIT`.
- [repair-reclaim-assist.md](repair-reclaim-assist.md) — ремонт/реклейм/ресёррект.
- [../configuration/modrules.md](../configuration/modrules.md) — секция `construction`.

## Следующий шаг

[Ремонт, реклейм, ресёррект и assist →](repair-reclaim-assist.md)
