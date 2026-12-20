# Дополнительные ресурсы, топливо, цепочки, торговля и налоги

Страница объясняет, как в Recoil Engine `2026.11.11` строить поверх двух нативных ресурсов собственные: руду, топливо, мощность, производственные цепочки, склады, торговлю, налоги и технологии. Вы получите готовый минимальный Lua-модуль для `TeamRulesParam`, таблицу ограничений `RulesParams` и разбор типичных ошибок; C++-детали расширения ядра и источники собраны в закрытых блоках.

??? info "Источники и проверка достоверности"

    **Статус:** `VERIFIED_SOURCE` для возможностей `RulesParams` и Lua API (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Сами схемы (третий ресурс, топливо, рынок, технологии) — **не нативные** механики движка, а примеры реализации на Lua (`DOCUMENTED`/иллюстративно; в движке не запускались).

## Что даёт движок, а что нужно писать самому

| Задача | Нативная поддержка в `2026.11.11` | Как делать |
|---|---|---|
| Ещё один «ресурс» (руда, нефть, влияние, мана) | `UNSUPPORTED` как отдельный `SResourcePack`; движок жёстко хранит 2 ресурса | `TeamRulesParam` (число/строка/bool) + `GameFrame`/call-in'ы; либо `UnitRulesParam` для переносимых запасов |
| Склад/лимит дополнительного ресурса | Нет для сторонних ресурсов | Хранить `current` и `cap` в `TeamRulesParam`/`UnitRulesParam`; пересчитывать `cap` по зданиям через `customParams` и события `UnitFinished`/`UnitDestroyed` |
| Топливо юнита | `UNSUPPORTED`: `Spring.GetUnitFuel` возвращает `0`, `Spring.SetUnitFuel` — пустышка (помечена в исходнике как заглушка) | `UnitRulesParam("fuel", value)` + списание в `GameFrame` или при движении/стрельбе; заправка на площадках |
| Производственные цепочки (руда → слитки → детали) | Нет | `GameFrame`-цикл по зданиям-переработчикам; вход/выход в `TeamRulesParam` или `UnitRulesParam` |
| Логистика/конвои | Есть только транспорт юнитов движком (`transportCapacity` и т. п.) | `UnitRulesParam("cargo", ...)`, команды/`CommandFallback`, проверка близости через `GetUnitsInCylinder` (не каждый кадр) |
| Торговля между командами | Есть прямой перевод `metal`/`energy` (`Spring.ShareTeamResource`) и сетевой шаринг | Для сторонних ресурсов — атомарная передача двух `TeamRulesParam` в synced-коде; цену хранить в `GameRulesParam`/`TeamRulesParam` |
| Налоги | Нет | `GameFrame`/`AllowUnitBuildStep`: `Spring.UseTeamResource` у команды и `Spring.AddTeamResource`/`TeamRulesParam` в общий фонд |
| Технологии/исследования/улучшения | Нет отдельной системы (кроме опыта/ветеранства) | `TeamRulesParam`-флаги + `AllowCommand`/`AllowUnitCreation`/`InsertUnitCmdDesc`/`RemoveUnitCmdDesc` + `UnitRulesParam` для бонусов |
| Мощность/энергосеть как отдельный ресурс | `UNSUPPORTED` как третья валюта; но есть нативный `energy` и `Spring.SetUnitResourcing` | Либо нативные `energyMake`/`energyUse`/`makesMetal`, либо отдельный `TeamRulesParam("power")` с генераторами/потребителями |

Единственный «расширяемый» контейнер состояния, доступный и Lua (`LuaRules`/`LuaUI`/`LuaGaia`), и внешним AI, — `RulesParams` ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), `VERIFIED_SOURCE`). Они бывают пяти видов: Game, Team, Player, Unit, Feature; в Lua это `Spring.Set*RulesParam`/`Get*RulesParam( s )`.

## `RulesParams`: типы, доступ и сохранение

Значение параметра — `bool`, `float` или `std::string` (`std::variant`). Установка `nil` удаляет параметр ([`LuaSyncedCtrl.cpp#L1557-L1607`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1557-L1607), [`LuaRulesParams.h#L31-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L31-L35), `VERIFIED_SOURCE`). **Не** используйте таблицы как значение параметра: они не сериализуются этим механизмом (для составных данных храните несколько скалярных параметров или JSON-строку вручную).

Маска доступа (`losAccess`) задаётся четвёртым аргументом `Set*RulesParam` (таблица или число). Биты ([`LuaRulesParams.h#L10-L29`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L29), `VERIFIED_SOURCE`):

| Ключ в таблице | Бит | Кто может читать (при прочих равных) |
|---|---:|---|
| (по умолчанию) | `RULESPARAMLOS_PRIVATE = 1` | Своя команда/союзный `AllyTeam`, FullRead-контекст (`LuaRules`), после `GameOver` |
| `allied = true` | `ALLIED = 2` | Дополнительно команды, состоящие в динамическом союзе |
| `inlos = true` | `INLOS = 4` | Для `UnitRulesParam`: если юнит в LOS читателя |
| `typed = true` | `TYPED = 8` | Если юнит «типизирован» (был в LOS и остаётся в радаре) |
| `inradar = true` | `INRADAR = 16` | Если юнит в радаре |
| `public = true` | `PUBLIC = 32` | Все, включая врагов, UI, AI |

Правила чтения (`VERIFIED_SOURCE`):

- `GameRulesParam` читаются всегда и всеми: при чтении используется маска `RULESPARAMLOS_PRIVATE_MASK` ([`LuaSyncedRead.cpp#L1007-L1013`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1007-L1013), [`LuaSyncedRead.cpp#L1171-L1174`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1171-L1174)).
- `TeamRulesParam`: своя/союзная команда и FullRead видят приватные; чужие — только `public` или `allied` при динамическом союзе ([`LuaSyncedRead.cpp#L1022-L1039`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1022-L1039), [`LuaSyncedRead.cpp#L1187-L1202`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1187-L1202)).
- `UnitRulesParam`: своя/союзная команда — все; иначе маска зависит от `losStatus` врага (`INLOS` → `INLOS_MASK`, `PREVLOS|CONTRADAR` → `TYPED_MASK`, только радар → `INRADAR_MASK`, иначе `PUBLIC_MASK`) ([`LuaSyncedRead.cpp#L1088-L1106`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1088-L1106), `VERIFIED_SOURCE`). Это удобно для скрытия топлива/статусов врагов: по умолчанию их не видно, если явно не поставить `public=true`.
- Если обновлять параметр **без** таблицы `losAccess`, его прежняя маска сохраняется (`luaL_optint(..., param.los)`) ([`LuaSyncedCtrl.cpp#L1603-L1605`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1603-L1605), `VERIFIED_SOURCE`).

Внешние AI читают `Game_getRulesParamFloat/String`, `Team_getRulesParam*`, `Unit_getRulesParam*` с теми же масками (`Cheats_isEnabled` расширяет доступ) ([`SSkirmishAICallbackImpl.cpp#L1617-L1623`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L1617-L1623), [`SSkirmishAICallbackImpl.cpp#L3330-L3346`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L3330-L3346), [`SSkirmishAICallbackImpl.cpp#L3920-L3936`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/SSkirmishAICallbackImpl.cpp#L3920-L3936), `VERIFIED_SOURCE`).

Сохранение: `modParams` входят в `creg`-метаданные `CSolidObject` (юниты/фичи), `CTeam`, `CPlayer`, а `gameParams` явно сериализуются в `CGameStateCollector` ([`SolidObject.cpp#L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L85), [`Team.cpp#L47-L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L47-L57), [`CregLoadSaveHandler.cpp#L113-L114`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/CregLoadSaveHandler.cpp#L113-L114), `VERIFIED_SOURCE`). В старом `.slsf`-сохранении (`LuaSave`) их нужно сохранять самому через callin `Save`/`Load` — см. [../game-mechanics/missions-campaigns-save.md](../game-mechanics/missions-campaigns-save.md).

> `Script.GetRegistry()` — это доступ к Lua registry, и он работает только при включённом dev-mode (`/devlua`), возвращая `nil` в обычной игре; не используйте его как хранилище игрового состояния ([`LuaHandle.cpp#L4659-L4670`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L4659-L4670), `VERIFIED_SOURCE`).

## Базовый шаблон собственного ресурса

Ниже — минимальный переиспользуемый модуль для `LuaRules/main.lua` (synced). Он хранит ресурс `ore` в `TeamRulesParam`, ограничивает складом из `customParams`, добавляет доход от зданий с тегом `oreRate` и умеет списывать ресурс. Это **иллюстрация** (`DOCUMENTED`, в движке не запускалась).

```lua
-- LuaRules/main.lua (фрагмент; не запускался в движке)
local RESOURCE = "ore"
local TICK = 15                    -- раз в 0.5 с (GAME_SPEED = 30)
local DEFAULT_CAP = 500

local capacity = {}                -- teamID -> cap
local rates = {}                   -- teamID -> { [unitID] = rate }

local function teamCap(teamID)
    return capacity[teamID] or DEFAULT_CAP
end

local function getOre(teamID)
    return Spring.GetTeamRulesParam(teamID, RESOURCE) or 0
end

local function setOre(teamID, value)
    value = math.max(0, math.min(teamCap(teamID), value))
    Spring.SetTeamRulesParam(teamID, RESOURCE, value)  -- private: видит своя команда/союзники
end

local function addRate(unitID, teamID, rate)
    rates[teamID] = rates[teamID] or {}
    rates[teamID][unitID] = rate
end

local function removeRate(unitID, teamID)
    if rates[teamID] then rates[teamID][unitID] = nil end
end

-- Регистрация зданий по customParams (строковые значения!)
local function readCustomParam(defID, key, default)
    local ud = UnitDefs[defID]
    if not ud or not ud.customParams then return default end
    local v = ud.customParams[key]
    return tonumber(v) or default
end

function UnitFinished(unitID, unitDefID, teamID)
    local rate = readCustomParam(unitDefID, "oreRate", 0)
    if rate > 0 then addRate(unitID, teamID, rate) end
    local cap = readCustomParam(unitDefID, "oreStorage", 0)
    if cap > 0 then
        capacity[teamID] = teamCap(teamID) + cap
    end
end

function UnitDestroyed(unitID, unitDefID, teamID)
    removeRate(unitID, teamID)
    local cap = readCustomParam(unitDefID, "oreStorage", 0)
    if cap > 0 then
        capacity[teamID] = math.max(0, teamCap(teamID) - cap)
        setOre(teamID, getOre(teamID))
    end
end

function GameFrame(frame)
    if frame % TICK ~= 0 then return end
    local dt = TICK / Game.gameSpeed  -- 0.5 c
    for _, teamID in ipairs(Spring.GetTeamList()) do
        local total = 0
        local tbl = rates[teamID]
        if tbl then
            for _, r in pairs(tbl) do total = total + r end
        end
        if total > 0 then
            setOre(teamID, getOre(teamID) + total * dt)
        end
    end
end

-- Публичный API для других гаджетов
GG.Ore = {
    get = getOre,
    set = setOre,
    spend = function(teamID, amount)
        local have = getOre(teamID)
        if have < amount then return false end
        setOre(teamID, have - amount)
        return true
    end,
}
```

Пояснения к API: `customParams` парсятся из UnitDef-таблицы `customParams` ([`UnitDef.cpp#L710-L720`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L710-L720)) и доступны как таблица строк в `UnitDefs[id].customParams`; `UnitFinished`/`UnitDestroyed`/`GameFrame` — глобальные call-in'ы `LuaRules` ([`LuaHandle.cpp#L869-L925`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L869-L925), [`LuaHandle.cpp#L1154-L1200`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L1154-L1200), `VERIFIED_SOURCE`). `GG` — общая таблица gadget-фреймворка базового контента (`LuaGadgets/gadgets.lua`); если вы не используете gadget-фреймворк, храните модуль в глобальной таблице своего `LuaRules/main.lua` ([`cont/base/springcontent/LuaGadgets/gadgets.lua#L60-L80`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L60-L80), `VERIFIED_SOURCE`).

> **Обратите внимание:** в примере `UnitFinished`/`UnitDestroyed`/`GameFrame` определены как глобальные функции, что корректно для `LuaRules/main.lua` без gadget-фреймворка. Если `main.lua` подключает `gadgets.lua` и вы пишете гаджет, используйте `function gadget:UnitFinished(...)` и `function gadget:GameFrame(frame)`; иначе глобальные обработчики могут не вызываться менеджером.

## Ресурсы-альтернативы и их применимость

### 1. Электричество/мощность

- **Нативный путь:** `energy` + `energyMake`/`energyUse`/`makesMetal`/`SetUnitResourcing`. Это настоящий общий пул команды: при нехватке энергии `AddBuildPower`/оружие не работают, а стройка стоит.
- **Отдельная «мощность»** (ограничение по передаче, зоны покрытия, brownout): храните `power` в `TeamRulesParam` и обновляйте в `GameFrame`; для отключения потребителей используйте `AllowUnitBuildStep` (вернуть `false`, если мощности нет) или `Spring.SetUnitResourcing` с `c*`-ключами. Не забывайте, что `Spring.SetUnitResourcing` меняет именно нативные `metal`/`energy`, а не произвольный ресурс.

### 2. Топливо

- В движке: `UnitRulesParam` (значение `fuel`, максимум в `UnitDef.customParams.maxFuel`), списание в `GameFrame` или по событию; UI и AI читают через `GetUnitRulesParam`/`Unit_getRulesParamFloat` (с учётом LOS-масок!).
- Проверка «движется ли юнит»: `Spring.GetUnitVelocity(unitID)` возвращает `vx, vy, vz, speed` (4 значения) ([`LuaSyncedRead.cpp#L508-L518`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L508-L518), `VERIFIED_SOURCE`).
- При нуле топлива: блокируйте приказы через `AllowCommand`/`AllowUnitBuildStep` и/или останавливайте юнит приказом `Spring.GiveOrderToUnit(unitID, CMD.STOP, {}, 0)`; собственное состояние храните в `UnitRulesParam` (см. [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md)).
- Нативный `Spring.GetUnitFuel` всегда возвращает `0`, `SetUnitFuel` ничего не делает — не используйте их для игры ([`LuaSyncedRead.cpp#L5890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5890), [`LuaSyncedCtrl.cpp#L3600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3600), `UNSUPPORTED`).

### 3. Производственные цепочки и склады

- Вход/выход храните в `TeamRulesParam`; здания-переработчики перебирайте по `Spring.GetTeamUnits(teamID)` (или поддерживайте свой список по `UnitFinished`/`UnitDestroyed`, что дешевле) и проверяйте `UnitDefs[defID].customParams`.
- Ограничения склада (cap) пересчитывайте при появлении/гибели складов; переполнение учитывайте в своём `TeamRulesParam` или в `GameRulesParam` для отображения.
- Для переносимых запасов используйте `UnitRulesParam("cargo", n)`; нативный `harvestStorage` подходит, если ресурс добывается через реклейм/ресёррект, но не для произвольной логистики ([`Unit.cpp#L2273-L2368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2273-L2368), `VERIFIED_SOURCE`).

### 4. Торговля

- Нативные `metal`/`energy` переводятся синхронно через `Spring.ShareTeamResource(src, dst, "m"|"e", amount)`; функция сама ограничивает `amount` доступным остатком и обновляет `sent`/`received` ([`LuaSyncedCtrl.cpp#L1455-L1527`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1455-L1527), `VERIFIED_SOURCE`). Сетевые переводы UI (`/give`, ползунок share) проходят через `AllowResourceTransfer` ([`NetCommands.cpp#L917-L943`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L917-L943), `VERIFIED_SOURCE`).
- Для собственного ресурса торгуйте через два `TeamRulesParam` в одном synced-вызове (атомарность в рамках кадра обеспечена синхронным Lua): проверьте остаток, спишите у продавца, добавьте покупателю, зафиксируйте цену/объём в `GameRulesParam` для UI. Учитывайте, что `ShareTeamResource` не вызывает `AllowResourceTransfer`, а `SetTeamRulesParam` вообще не имеет встроенного запрета на перевод.
- Цены/курс храните в `GameRulesParam` (доступны всем) или в `TeamRulesParam(..., {public=true})`, если курс командный.

### 5. Налоги/общий фонд

- Нативные ресурсы: в `GameFrame` (например, раз в секунду) списывайте у команды `Spring.UseTeamResource(teamID, "metal", amount)` и добавляйте в фонд через `Spring.AddTeamResource(fundTeam, "metal", amount)` или в `TeamRulesParam`. Помните про `incomeMultiplier` у `AddTeamResource` (он умножает доход) — для «перевода» без бонуса используйте `Spring.ShareTeamResource` или `SetTeamResource`/`TeamRulesParam` ([`Team.cpp#L130-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L146), [`LuaSyncedCtrl.cpp#L1190-L1222`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1222), `VERIFIED_SOURCE`).
- Учитывайте, что сбор налога в `GameFrame` может оставить команду без ресурсов на стройку/оборону; лучше собирать процент от `income` или проверять `HaveResources` через `UseTeamResource` (он вернёт `false`, если не хватает).

### 6. Технологии, исследования, улучшения

- Исследование: команда тратит ресурсы/время, прогресс — в `TeamRulesParam("research_<id>", 0..1)`; по завершении — `TeamRulesParam("tech_<id>", true)`.
- Разблокировка кнопок: `Spring.InsertUnitCmdDesc`/`RemoveUnitCmdDesc` на конкретном строителе/фабрике (только synced FullCtrl) или запрет в `AllowUnitCreation`/`AllowCommand`.
- Улучшения юнитов: `Spring.SetUnitRulesParam(unitID, "upgrade", level)`, а эффекты — существующими API (`SetUnitMaxHealth`, `SetUnitWeaponState`, `SetUnitWeaponDamages`, `SetUnitBuildSpeed`, `SetUnitSensorRadius`, `SetUnitResourcing` и т. п.).
- Подробно и с примером — [../game-mechanics/tech-tree-research-upgrades.md](../game-mechanics/tech-tree-research-upgrades.md).

## Проверка в игре

1. Добавьте модуль `ore` в synced-часть `LuaRules` вашей игры (глобальные `UnitFinished`/`UnitDestroyed`/`GameFrame` или обработчики гаджета).
2. Дайте юниту в `units/*.lua` параметры `customParams = { oreRate = "2", oreStorage = "500" }` и создайте его через `/cheat` + `/give <имя>`.
3. Проверьте в `infolog.txt`/UI через `Spring.GetTeamRulesParam(teamID, "ore")`, что значение растёт на `2 * dt = 1` раз в 0.5 с и не превышает `DEFAULT_CAP + 500`.
4. Уничтожьте здание: `UnitDestroyed` должен снять `oreRate` и `oreStorage`; значение `ore` зажмётся новым лимитом.
5. Откройте `infolog.txt` или добавьте виджет LuaUI, читающий `GetTeamRulesParam(myTeamID, "ore")`: при `public`-параметрах враг увидит значение, без `public` — нет.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| Третий ресурс не отображается в стандартном resource bar | Движок знает только `metal`/`energy` | Рисуйте свой HUD-виджет через LuaUI или добавляйте информацию в `GameRulesParam`/`TeamRulesParam` |
| `SetTeamRulesParam` с таблицей не сохраняется/не читается | `RulesParams` поддерживает только `bool`, число и строку | Храните составные данные несколькими ключами или сериализуйте строку вручную |
| Враг видит топливо/технологии | Параметр установлен с `{public=true}` или унаследовал старую публичную маску | Не указывайте `public` для секретов; помните, что обновление без таблицы сохраняет прежнюю маску |
| `UnitRulesParam` внезапно пропадает у врага | Маска зависит от `losStatus` (`INLOS`/`TYPED`/`INRADAR`), а не только от `public` | Используйте `{public=true}` только для информации, которую можно показывать всем; для видимых врагов проверяйте LOS |
| `customParams` содержит не число | В `UnitDefs[id].customParams` все значения — строки | Извлекайте числа через `tonumber(v)`, задавайте значение по умолчанию |
| `GameFrame` запускает тяжёлый цикл каждый кадр | `GameFrame` вызывается 30 раз в секунду | Проверяйте `frame % 30 == 0` (или 15), кэшируйте списки юнитов и `UnitDefs` |
| `GetUnitFuel` всегда возвращает `0` | Нативного топлива нет, функция — заглушка | Реализуйте топливо через `UnitRulesParam` и `AllowCommand`/`GameFrame` |
| `Script.GetRegistry` возвращает `nil` в обычной игре | Работает только в dev-mode (`/devlua`) | Не используйте registry для состояния игры |
| Desync в synced-коде | Использование `os.time`/`os.clock`, unsynced-данных или недетерминированного порядка | Используйте `GameFrame(frame)`, `Spring.GetGameFrame()` (помните, что он возвращает два значения: остаток и частное от деления на число кадров в сутках — [`LuaSyncedRead.cpp#L913-L940`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L913-L940)), детерминированные операции; `math.random` в synced Lua подменяется движком на детерминированный генератор `gsRNG` |
| Налог/торговля списывают больше, чем есть | `UseTeamResource` вызывается без проверки результата | Проверяйте `if not Spring.UseTeamResource(...) then return end`; для двух ресурсов используйте табличную форму |
| `TeamRulesParam` у союзника не виден | Доступ зависит от `AllyTeam`/динамического союза | Проверьте `allied`/`public` маску и состав альянсов; см. `RulesParams` выше |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    **Почему нельзя добавить третий нативный ресурс средствами Lua.** `SResourcePack` хранит `float res[2]` с полями `metal` и `energy`; `MAX_RESOURCES = 2` зафиксирован в [`Resource.h#L11-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L24). Расширение числа нативных ресурсов требует правки C++:

    - `SResourcePack::MAX_RESOURCES` и массив/поля `res[]` ([`Resource.h#L11-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L24));
    - все места, где ресурс выбирается по первому символу `'m'`/`'e'`: `LuaSyncedCtrl::AddTeamResource`/`UseTeamResource`/`SetTeamResource`, `LuaSyncedRead::GetTeamResources`, `Unit::SlowUpdate`, `LuaUnitDefs`, UI (`TooltipConsole`), `TeamStatistics` (жёстко металл/энергия), `SSkirmishAICallback`;
    - синхронизацию: изменение раскладки `SResourcePack` меняет сетевой протокол/сохранения, версию sync; мод должен требовать тот же движок.

    Для большинства игр проще и безопаснее оставить нативные `metal`/`energy` и построить над ними слой `RulesParams`.

    **`RulesParams`.** Тип значения — `std::variant` (`bool`/`float`/`std::string`); `losAccess` — битовая маска (`PRIVATE=1`, `ALLIED=2`, `INLOS=4`, `TYPED=8`, `INRADAR=16`, `PUBLIC=32`); `Game`/`Team`/`Player`/`Unit`/`Feature` хранятся в соответствующих объектах и сериализуются в `.ssf` через `creg` ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), [`SolidObject.cpp#L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Objects/SolidObject.cpp#L85), [`Team.cpp#L47-L57`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L47-L57), `VERIFIED_SOURCE`).

??? info "Источники и проверка достоверности"

    - `RulesParams`: [`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), [`LuaSyncedCtrl.cpp#L1557-L1607`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1557-L1607), [`LuaSyncedRead.cpp#L1007-L1202`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1007-L1202).
    - API ресурсов/шаринга: [`LuaSyncedCtrl.cpp#L1190-L1527`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L1190-L1527), [`LuaSyncedCtrl.cpp#L2144-L2267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L2144-L2267), [`LuaSyncedRead.cpp#L1833-L1890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1890).
    - Нативные ресурсы: [`Resource.h#L11-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L24), [`Team.cpp#L130-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L146), [`Unit.cpp#L2273-L2368`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2273-L2368).
    - `VERIFIED_SOURCE`: свойства `RulesParams`, маски доступа, возвраты Lua API и ограничения подтверждены по pinned-исходникам; `DOCUMENTED`/`EXPERIMENTAL`: схемы и примеры (третий ресурс, топливо, торговля, налоги, технологии) — Lua-надстройки, в движке отдельно не запускались.

## Связанные материалы

- [examples.md](examples.md) — готовые иллюстративные сценарии: энергосеть, топливо, цепочка, склад, торговля, налоги, tech tree.
- [index.md](index.md) — учебный пример нативной экономики.
- [storage-and-income.md](storage-and-income.md) — нативные склады, шаринг и статистика.
- [../game-mechanics/tech-tree-research-upgrades.md](../game-mechanics/tech-tree-research-upgrades.md) — исследования и `InsertUnitCmdDesc`.
- [../game-mechanics/teams-allies-diplomacy.md](../game-mechanics/teams-allies-diplomacy.md) — `TeamRulesParam` и дипломатия.
- [../game-mechanics/custom-commands-and-events.md](../game-mechanics/custom-commands-and-events.md) — кнопки и команды для торговли/исследований.
- [../game-mechanics/missions-campaigns-save.md](../game-mechanics/missions-campaigns-save.md) — сохранение пользовательского состояния.

## Следующий шаг

[Практические примеры экономики: энергосеть, топливо, цепочки, склады, торговля, налоги, tech tree →](examples.md)
