# Экономика

**Статус:** `VERIFIED_SOURCE` для нативной модели ресурсов (Recoil Engine `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Материал описывает только встроенные в движок механизмы; всё, что выходит за два нативных ресурса, явно помечено как Lua-реализация или как требующее модификации C++.

## Что нативно поддерживает движок

В ядре Recoil Engine зашиты ровно **два** ресурса — `metal` и `energy`. Это не настраиваемое соглашение игр, а структура данных движка: `SResourcePack` хранит массив `float res[2]` с полями `metal` и `energy`, а `MAX_RESOURCES = 2` зафиксирован константой ([`rts/Sim/Misc/Resource.h#L11-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L24), `VERIFIED_SOURCE`). Расширение числа нативных ресурсов требует правки C++ (см. [custom-resources.md](custom-resources.md)).

| Компонент | Назначение | Источник | Статус |
|---|---|---|---|
| `SResourcePack` | Пара `metal`/`energy`: количества, стоимости, доход, расход, лимиты | [`Resource.h#L11-L24`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L11-L24) | `VERIFIED_SOURCE` |
| `SResourceOrder` | Описание операции «списать use / добавить add» с режимами `quantum`, `overflow`, `separate`, `useIncomeMultiplier` | [`Resource.h#L120-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h#L120-L145) | `VERIFIED_SOURCE` |
| `CTeam` | Ресурсы, хранилище, доход/расход/запрос (`pull`), доля автошаринга, статистика команды | [`Team.h#L68-L99`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.h#L68-L99) | `VERIFIED_SOURCE` |
| `CTeamHandler` | Список команд/альянсов, тик ресурсов и шаринга раз в `TEAM_SLOWUPDATE_RATE = 30` кадров, обработка избытка (`excess`) каждый кадр | [`TeamHandler.cpp#L117-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L117-L155), [`GlobalConstants.h#L52-L67`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L67) | `VERIFIED_SOURCE` |
| `CUnit::SlowUpdate` | Учёт `metalMake`, `energyMake`, `upkeep`/`energyUse`, `makesMetal`, добычи металла, ветра и приливов | [`Unit.cpp#L1147-L1177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1147-L1177) | `VERIFIED_SOURCE` |
| `CExtractorBuilding` | Расчёт добычи металла из металл-карты с учётом перекрытия экстракторов | [`ExtractorBuilding.cpp#L92-L162`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitTypes/ExtractorBuilding.cpp#L92-L162) | `VERIFIED_SOURCE` |
| `EnvResourceHandler` | Текущая сила ветра и приливов; ветер меняется плавно, обновление раз в 15 секунд | [`Wind.cpp#L95-L145`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Wind.cpp#L95-L145) | `VERIFIED_SOURCE` |
| Lua API команд | `Spring.GetTeamResources`, `AddTeamResource`, `UseTeamResource`, `SetTeamResource`, `SetTeamShareLevel`, `ShareTeamResource`, `SetTeamRulesParam` и др. | [`LuaSyncedCtrl.cpp#L128-L397`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L128-L397), [`LuaSyncedRead.cpp#L118-L423`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L118-L423) | `VERIFIED_SOURCE` |

> Важно: Lua API `Spring.GetTeamResources` возвращает **девять** значений для запрошенного ресурса: текущее количество, вместимость, `pull`, `income`, `expense`, `share`, `sent`, `received`, `excess` ([`LuaSyncedRead.cpp#L1833-L1890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833-L1890), `VERIFIED_SOURCE`).

## Как это устроено

```mermaid
flowchart LR
    subgraph Sources["Источники дохода (CUnit::SlowUpdate)"]
        M1["metalMake / делает металл"]
        M2["Добыча из металл-карты (extractsMetal)"]
        M3["makesMetal (при оплате upkeep)"]
        E1["energyMake"]
        E2["windGenerator"]
        E3["tidalGenerator"]
        R["Возврат metal при отмене/реклейме/decay"]
        L["Lua AddTeamResource / UseTeamResource"]
    end

    Sources --> TR["CTeam::res (metal, energy)"]
    TR --> ST["resStorage (лимит)"]
    TR -->|"расход: cost * step, upkeep"| SP["Строительство, оружие, upkeep"]
    TR -->|"Team::SlowUpdate: раз в 1 с"| SH["Автошаринг союзникам (resShare)"]
    SH --> AL["Другие CTeam того же AllyTeam"]
    TR -->|"превышение лимита"| EX["resExcessThisFrame → ResourceExcess callin → resDelayedShare"]
    EX --> SH
    TR --> UI["Lua GetTeamResources / TeamRulesParam"]
```

Схема отражает порядок из [`Team.cpp#L130-L146`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L146), [`Team.cpp#L274-L369`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L274-L369) и [`TeamHandler.cpp#L117-L155`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamHandler.cpp#L117-L155) (`VERIFIED_SOURCE`).

Ключевые свойства нативной экономики:

1. **Два ресурса и общее хранилище команды.** Каждый `CTeam` хранит `res` и `resStorage`; стартовое значение вместимости — `1000000` по каждому ресурсу ([`Team.cpp#L62-L76`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L62-L76), `VERIFIED_SOURCE`). Склады зданий добавляются в `resStorage` при завершении постройки и снимаются при превращении в нанофрейм/смене команды ([`Unit.cpp#L452`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L452), [`Unit.cpp#L2235-L2241`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2235-L2241), `VERIFIED_SOURCE`).
2. **Юнит сам добавляет ресурсы в общий котёл команды.** `CUnit::AddResources`/`UseResources` обращаются к `teamHandler.Team(team)` и учитывают множитель дохода команды ([`Unit.cpp#L2251-L2271`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2251-L2271), [`Team.cpp#L130-L157`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L130-L157), `VERIFIED_SOURCE`).
3. **Доход и расход считаются в пересчёте на секунду.** `UNIT_SLOWUPDATE_RATE = 15` кадров при `GAME_SPEED = 30`, поэтому в `CUnit::SlowUpdate` значения `UnitDef` умножаются на `0.5`; `metalExtract` и `windGenerator` также добавляются как `* 0.5` ([`GlobalConstants.h#L52-L60`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L52-L60), [`Unit.cpp#L1147-L1177`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L1147-L1177), `VERIFIED_SOURCE`).
4. **Проверка ресурсов перед списанием.** При строительстве/стрельбе движок сначала проверяет `HaveResources` (или единый `SResourcePack`), и при неудаче увеличивает `resPull`; частичное списание без полной стоимости в `AddBuildPower` не происходит ([`Unit.cpp#L2071-L2143`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Unit.cpp#L2071-L2143), `VERIFIED_SOURCE`).
5. **Статистика.** `TeamStatistics` накапливает произведённое/использованное/излишки/переданное/полученное и юнит-счётчики; срез истории пишется каждые `statsPeriod = 15` секунд ([`TeamStatistics.h#L10-L46`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/TeamStatistics.h#L10-L46), [`Team.cpp#L274-L369`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Team.cpp#L274-L369), `VERIFIED_SOURCE`).
6. **Дополнительные ресурсы, топливо, налоги, торговля, исследования.** В движке **нет** нативной поддержки третьего ресурса, топлива, рынка или технологий; единственная штатная точка расширения — `RulesParams` (`Game`/`Team`/`Player`/`Unit`/`Feature`) и синхронизированные call-in'ы (`GameFrame`, `AllowUnitBuildStep`, `AllowCommand` и т. д.) ([`LuaRulesParams.h#L10-L35`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h#L10-L35), `VERIFIED_SOURCE`). Заглушки `Spring.GetUnitFuel`/`Spring.SetUnitFuel` возвращают `0`/ничего не делают и помечены `FIXME: DELETE ME` ([`LuaSyncedRead.cpp#L5890`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L5890), [`LuaSyncedCtrl.cpp#L3600`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedCtrl.cpp#L3600), `UNSUPPORTED` как нативная система топлива).

## Карта раздела

| Страница | Содержание |
|---|---|
| [resources-metal-energy.md](resources-metal-energy.md) | `metalMake`/`energyMake`, `upkeep`/`energyUse`, `makesMetal`, `extractsMetal`, `extractorRadius`, ветер и приливы, `energyMake`/`metalMake`, `makesMetal`, `Spring.SetTidal`/`SetWind`, `Game.tidal`, `Game.extractorRadius` |
| [storage-and-income.md](storage-and-income.md) | Склады, переполнение, `resExcessThisFrame`, `ResourceExcess`, `SetTeamResource`/`AddTeamResource`/`UseTeamResource`, автошаринг и `SetTeamShareLevel`, `GetTeamResources`, статистика |
| [construction-costs.md](construction-costs.md) | Формулы стоимости/времени (`buildTime`, `workerTime`/`buildSpeed`, `metalCost`, `energyCost`), `AddBuildPower`, `Spring.GetUnitBuildParams`, `GetTeamResources` |
| [production.md](production.md) | Очереди фабрик, `CFactoryCAI`, отмена/возврат, `stockpile`, `Spring.GetFactoryCommands` |
| [custom-resources.md](custom-resources.md) | Как делать дополнительные ресурсы, электричество, топливо, цепочки, склады, торговлю, налоги, технологии через Lua |
| [examples.md](examples.md) | Практические иллюстративные примеры: энергосеть, топливо, цепочка, склад, торговля, налоги, tech tree |

## Связанные разделы

- [Строительство](../construction/index.md) — стоимость и прогресс постройки, ремонт, захват, терраформинг.
- [Игровые механики](../game-mechanics/index.md) — команды, дипломатия, LOS, опыт, сохранения.
- [Справочник Lua API](../lua-api/index.md) — `Spring.GetTeamResources`, `Spring.AddTeamResource`, `Spring.SetTeamRulesParam`, `Spring.GetUnitResources`, `Spring.GetUnitStorage`.
- [Карты: mapinfo](../maps/mapinfo.md) — `tidalStrength`, `maxMetal`, `extractorRadius`, `minWind`/`maxWind`.
- [Юниты: статы](../units/stats-armor-categories.md) — `UnitDefs`-поля, включая ресурсные теги.
