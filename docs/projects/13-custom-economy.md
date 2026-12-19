<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# 13-custom-economy — пользовательская экономика (Research Points)

**Каталог проекта:** [`examples/projects/13-custom-economy/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/examples/projects/13-custom-economy/) · **Статус:** headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись

**Файлы проекта:** [`custom_economy.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaRules/Gadgets/custom_economy.lua), [`draw.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaRules/draw.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaRules/main.lua), [`custom_economy_hud.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaUI/Widgets/custom_economy_hud.lua), [`main.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/LuaUI/main.lua), [`README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/README.md), [`modrules.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/gamedata/modrules.lua), [`modinfo.lua`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/modinfo.lua), [`pack.sh`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/projects/13-custom-economy/pack.sh)

## Назначение

Пример дополнительного ресурса **Research Points (RP)**, реализованного
целиком в Lua поверх нативных `metal`/`energy`:

- synced-гаджет `LuaRules/Gadgets/custom_economy.lua` хранит на команду
  `rp`, `rp_rate`, `research_level` через `Spring.SetTeamRulesParam(...,
  { public = true })` и читает обратно `Spring.GetTeamRulesParam`;
- глобальные параметры `rp_cost` и `rp_base_rate` публикуются через
  `Spring.SetGameRulesParam` (все GameRulesParam доступны для чтения);
- каждый 30-й кадр (1 с симуляции) гаджет начисляет
  `rp_rate = 2 + floor(max(0, energyIncome) / 100)`;
- чат-команда `/research` тратит 100 RP и увеличивает `research_level`;
- unsynced HUD-виджет `custom_economy_hud.lua` показывает RP, скорость,
  уровень, цену и нативные ресурсы.

## Требования

- Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
- Карта в `maps/` (для GameStart/GameFrame и ресурсов команды).
- Никаких моделей/звуков не требуется; ассеты отсутствуют.
- `zip`/`7z` для `pack.sh`.

## Структура

```text
13-custom-economy/
├── modinfo.lua
├── pack.sh
├── gamedata/
│   └── modrules.lua
├── LuaRules/
│   ├── main.lua                      # synced entry
│   ├── draw.lua                      # unsynced entry
│   └── Gadgets/
│       └── custom_economy.lua        # RP в TeamRulesParam/GameRulesParam, /research
├── LuaUI/
│   ├── main.lua
│   └── Widgets/
│       └── custom_economy_hud.lua    # HUD: RP/level/rate + metal/energy
└── README.md
```

## Необходимые исходники и ресурсы

Собственных ассетов нет. Используются только исходники движка и
документация:

- `rts/Lua/LuaSyncedCtrl.cpp` — `SetTeamRulesParam`, `SetGameRulesParam`
  (`SetRulesParam`, losAccess);
- `rts/Lua/LuaSyncedRead.cpp` — `GetTeamRulesParam`, `GetGameRulesParam`,
  `GetTeamResources`;
- `rts/Lua/LuaRulesParams.h` — маски `RULESPARAMLOS_*` (public/allied/...);
- `rts/Sim/Misc/Resource.h` — `SResourcePack` только с `metal`/`energy`
  (нативных дополнительных ресурсов нет).

## Запуск и упаковка

```bash
cp -r examples/projects/13-custom-economy /path/to/engine/games/13-custom-economy.sdd

cd examples/projects/13-custom-economy
./pack.sh sdz
./pack.sh sd7

cd /path/to/engine
./spring --isolation --isolation-dir "$PWD" --write-dir /tmp/recoil-wd \
         --game "Custom Economy Project 0.1.0" --map "<имя карты>"
```

В матче откройте чат и введите `/research` (кнопкой/командой чата; нужны
100 накопленных RP). `/research` зарегистрирован через
`gadgetHandler:AddChatAction("research", ...)` и
`Script.AddActionFallback("research ", ...)` — без второго вызова движок не
передаст команду в synced-гаджет.

## Что нативно в движке, а что в Lua

- **Нативно**: ровно два ресурса — `metal` и `energy` (`SResourcePack`,
  `MAX_RESOURCES = 2`). Хранилище, доход (`energyMake`, `extractsMetal`,
  `windGenerator`, `tidalGenerator`), расход (`upkeep`, стоимости) и Lua API
  `Spring.GetTeamResources` / `Spring.SetTeamResource` /
  `Spring.AddTeamResource` работают только с ними. Полей под «третий ресурс»
  в `UnitDef`/`CTeam` нет (а `Spring.GetUnitFuel`/`SetUnitFuel` — заглушки).
- **В Lua (этот проект)**:
  - RP хранится как число в `TeamRulesParam` каждой команды:
    `rp`, `rp_rate`, `research_level`;
  - цена и базовая скорость — в `GameRulesParam`: `rp_cost`,
    `rp_base_rate`;
  - losAccess `{ public = true }` у TeamRulesParam обязателен, чтобы
    unsynced `LuaUI` мог читать значения своей/чужой команды
    (`SetRulesParam` в `LuaSyncedCtrl.cpp` принимает таблицу с ключами
    `public`, `allied`, `inlos`, `inradar`, `typed`);
  - начисление идёт в `GameFrame` раз в 30 кадров (1 с) с учётом дохода
    энергии команды (`Spring.GetTeamResources(teamID, "energy")`, 4-й
    возврат — `income`);
  - трата и изменение уровня — в обработчике чат-команды `/research`
    (synced): проверка `rp >= rp_cost`, списание, `SetTeamRulesParam`.
- Гаджет синхронизирован: все изменения выполняются в `LuaRules` synced;
  HUD читает только `RulesParam` и `GetTeamResources` (доступно в `LuaUI`).

## Ожидаемый результат

- В логе: `[13-custom-economy] gadget initialized; chat action: /research`,
  `rules params initialized: rp_cost=100 rp_base_rate=2`.
- В HUD: `Research Points: X / 100 (+2/s) research_level: Y` и нативные
  metal/energy; счётчик RP растёт на ~2 в секунду (плюс бонус от дохода
  энергии).
- Ввод `/research` при `RP >= 100` уменьшает RP на 100, увеличивает
  `research_level` и печатает подтверждение в чат; иначе — сообщение о
  нехватке RP.

## Статус тестирования

- **Headless runtime smoke (`VERIFIED_RUNTIME`, Recoil Engine 2026.11.11)**: проект проверен запуском в движке `spring-headless` со встроенной blank-map (`InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджет и `LuaUI` и дошёл до `finished loading and is now ingame` без ошибок загрузки (лог: `reports/runtime/examples/13-custom-economy.log`). Headless-режим не проверяет OpenGL-рендер, отображение HUD на экране и баланс на реальной карте — эта часть остаётся `PARTIAL`.

- **Проверен статически**: синтаксис Lua (`luac -p`, Lua 5.4), API и
  losAccess сверены с `inventory/lua-api.json`, `rts/Lua/LuaSyncedCtrl.cpp`,
  `rts/Lua/LuaSyncedRead.cpp`, `rts/Lua/LuaRulesParams.h`,
  `cont/base/springcontent/LuaGadgets/actions.lua`, `gadgets.lua`.
- **Упаковка проверена** (`./pack.sh sdz`, листинг архива); архив удалён.
- **Полный матч с реальной картой и рендерингом не проверялся**: начисление RP, чтение TeamRulesParam из
  LuaUI и работа `/research` не проверены (`PARTIAL`).

## Проверка

```bash
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
./pack.sh sdz
7z l dist/13-custom-economy.sdz | head -30
```

## Источники и связанные разделы

- [Экономика](../economy/index.md), [пользовательские ресурсы (custom-resources)](../economy/custom-resources.md)
- [`Spring.SetTeamRulesParam`](../lua-api/synced-control/spring-02.md), [`Spring.GetTeamRulesParam`](../lua-api/synced-read/spring-02.md)
- [LuaRules и Gadgets](../lua/luarules.md), [LuaUI и виджеты](../lua/luaui.md)
- [Synced vs unsynced](../lua/synced-vs-unsynced.md), [LuaRules: действия и чат](../lua/luarules.md)
- [`rts/Lua/LuaRulesParams.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRulesParams.h), [`rts/Sim/Misc/Resource.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/Resource.h)

<div class="lesson-nav" markdown>

[← 12-resource-extractor — ресурсодобывающие объекты и генераторы](12-resource-extractor.md){ .md-button }

[Далее: 14-production-chain — производственная цепочка →](14-production-chain.md){ .md-button .md-button--primary .lesson-next }

</div>
