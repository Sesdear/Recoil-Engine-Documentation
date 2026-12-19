# Анимации и Unit Scripts

**Статус:** `VERIFIED_SOURCE` (`rts/Sim/Units/Scripts/*`, `cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`, `LuaSyncedCtrl.cpp`, `LuaSyncedRead.cpp`). Описание относится к Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

Unit Script (скрипт юнита) — программа, управляющая анимацией частей модели (`piece`) и реакции юнита на события симуляции: движение, повороты, выстрелы, постройку, транспорт, смерть. В Recoil Engine одновременно поддерживаются два вида скриптов:

1. **COB (TA-совместимый бинарный байткод)** — интерпретируется `CCobEngine`/`CCobThread`; загружается только для `UnitDef.scriptName`, расширение которого `.cob`. Исходники BOS в движке не компилируются: нужен готовый `.cob`.
2. **Lua Unit Scripts (LUS)** — Lua-функции, зарегистрированные через `Spring.UnitScript.CreateScript(unitID, callIns)` в synced-контексте (`LuaRules`/`LuaGaia`). Штатный путь — гаджет `unit_script.lua`, который загружает `scripts/*.lua`, создаёт окружение юнита, оборачивает call-in'ы в корутины и предоставляет `piece()`, `WaitForTurn`, `Sleep`, `StartThread` и т. д.

Оба вида реализуют общий интерфейс `CUnitScript` (`rts/Sim/Units/Scripts/UnitScript.h`). Анимации частей обоих видов тикает `CUnitScriptEngine` (`UnitScriptEngine.cpp#L130-L170`): многопоточная фаза `TickAllAnims` двигает `anims`, затем в одном потоке `TickAnimFinished` снимает завершённые анимации и вызывает `AnimFinished` (для Lua — `MoveFinished`/`TurnFinished`/`ScaleFinished`).

```mermaid
flowchart TD
  UD[UnitDef.scriptName] --> F[CUnitScriptFactory.CreateScript]
  F -->|extension .cob и файл найден| COB[CCobInstance]
  F -->|иначе| N[CNullUnitScript]
  G[gadget unit_script.lua] -->|UnitCreated, scripts/*.lua| LUS[CLuaUnitScript]
  G -->|Spring.UnitScript.CreateScript| LCE[CUnitScriptFactory.CreateLuaScript]
  LCE --> LUS
  COB --> E[CUnitScriptEngine / CCobEngine]
  LUS --> E
```

## Карта раздела

| Страница | Содержание |
|---|---|
| [cob-bos.md](cob-bos.md) | Формат COB, BOS, opcodes, Recoil-расширения, отличия от Lua |
| [lua-unit-scripts.md](lua-unit-scripts.md) | `Spring.UnitScript`, низкоуровневый API и штатный framework `unit_script.lua` |
| [model-pieces.md](model-pieces.md) | `LocalModelPiece`, иерархия частей, индексация, трансформации, API |
| [signals-threads.md](signals-threads.md) | Потоки COB (`START`, `SLEEP`, `WAIT_*`, `SIGNAL`) и корутины Lua |
| [events-callins.md](events-callins.md) | Все 40 call-in'ов Lua Unit Scripts: аргументы, возвраты, моменты вызова |
| [examples.md](examples.md) | Примеры Lua-скриптов: турель, шасси, пехота, двери, транспорт, смерть |
| [performance.md](performance.md) | Архитектурные факторы производительности и рекомендации |

## Ключевые исходники

- [`rts/Sim/Units/Scripts/UnitScript.h`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.h#L15) — интерфейс и типы анимаций.
- [`rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28-L53`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L28) — выбор COB/Lua/Null.
- [`rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L130-L170`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L130) — тик анимаций.
- [`rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1033-L1090`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/LuaUnitScript.cpp#L1033) — таблица `Spring.UnitScript`.
- [`cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/Gadgets/unit_script.lua#L25) — Lua unit-script framework.

## Связанные разделы

- [Сгенерированный справочник `Spring.UnitScript`](../lua-api/namespaces/spring-unitscript.md) · [Таблица call-in'ов](../lua-api/call-ins/unit-script-callins.md)
- [Оружие: скриптовая логика](../weapons/custom-logic.md) · [Юниты: движение](../units/movement-basics.md) · [Транспорт](../units/transports.md) · [Смерть и обломки](../units/wrecks-and-death.md)
- [Определения `UnitDef`: `script`, `scriptName`](../definitions/unitdefs/index.md)
