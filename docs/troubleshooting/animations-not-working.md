# Анимации не работают

Симптомы: модель статична, piece не вращаются/не двигаются, скрипт юнита не
вызывается, ошибки COB/Lua unit script.

## Как выбирается и запускается unit script

- `UnitDef` задаёт `script` (по умолчанию `"scripts/" + unitName + ".cob"`):
  `scriptName = "scripts/" + udTable.GetString("script", unitName + ".cob")`
  ([`UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L650)).
- `CUnitScriptFactory::CreateScript`:
  - если расширение `scriptName` не `cob` — возвращает `CNullUnitScript`
    (Lua unit scripts подключаются отдельно через `CLuaUnitScript` /
    `Spring.UnitScript.CreateScript`, а не через этот путь);
  - для `.cob` загружает `cobFileHandler->GetCobFile(scriptName)`; при ошибке
    — warning `[UnitScriptFactory] could not load COB script "<script>" for
    unit "<unit>"` и пустой скрипт
    ([`UnitScriptFactory.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L30-L55)).
- `CUnitScriptEngine::Tick(deltaTime = 1000/GAME_SPEED)` вызывается каждый
  `SimFrame`; анимируются только экземпляры, зарегистрированные как
  анимирующиеся (`AddInstance`) ([`UnitScriptEngine.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L130-L165)).
- Lua unit scripts (LUS) — это скрипты в synced Lua (`LuaRules`/basecontent
  `unit_script` gadget обычно загружает `*.lua` unit scripts и вызывает
  `Spring.UnitScript.CreateScript(unitID, callins)`); ошибки в callin'ах
  логируются как Lua-ошибки. См. [../lua-api/index.md](../lua-api/index.md)
  (UnitScript callins/callouts) и документацию анимаций (если доступна:
  `../animations/`).

## Типовые причины

1. **Нет/неверный скрипт:** `unitDef.script` указывает на несуществующий
   `.cob` или расширение не `.cob` (для COB); проверьте `script` в def и
   наличие файла в VFS (`scripts/`).
2. **Ошибка загрузки COB:** битый/несовместимый COB; см. warning
   `could not load COB script`.
3. **Piece не найден:** анимация обращается к несуществующему piece — см.
   [missing-model-pieces.md](missing-model-pieces.md).
4. **LUS не подключён:** в игре нет gadget/кода, который создаёт Lua unit
   script (`Spring.UnitScript.CreateScript`), или callin'ы возвращают
   неверные значения (например, `AimWeapon`/`FireWeapon` не завершают
   действие); проверьте `Script.GetName()` и ошибки Lua.
5. **Скрипт работает, но модель не обновляется:** неверные pivots/иерархия
   pieces, скрытые pieces (`SetPieceVisibility`/`Hide`), либо проблема рендера
   шейдера модели (с 2025.06 unit-шейдеры получают TRS-трансформы вместо
   матриц — кастомные GL4-шейдеры нужно обновить, см.
   [`changelog-2025-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L116-L123)).
6. **Скорость/тайминг:** `GameFrame`/`Update` не путать; анимации скрипта
   тикают по sim frame (30 Гц при speed=1), а не по draw FPS. Если симуляция
   на паузе/скорость 0, анимации стоят.

## Диагностика

- `LogSections=Model,Piece,VFS` + поиск `could not load COB script`,
  `could not find piece named`, `Lua UnitScript error`, Lua traceback.
- Проверьте `unitDef.script` в `UnitDefs[id].script`? (поле может называться
  иначе в Lua-таблице; надёжнее проверить исходный def `script`).
- Для COB: проверьте, что файл лежит в `scripts/<name>.cob` и корректно
  читается; в `infolog` нет `unknown COB script`.
- Для LUS: добавьте отладочный `Spring.Log` в `Create`/`AimWeapon`/`Update`
  или проверьте, что `unit_script.lua` (basecontent) включён в игру и
  `LuaRules` synced работает.
- Проверьте `scripts/` в VFS игры/зависимостей/base и регистр имён.

## Гипотезы/ограничения

- Конкретная причина зависит от игры/скрипта; в этом окружении анимации не
  запускались (`PARTIAL`).
- Не все ошибки LUS попадают в лог с именем unit script — ищите общий
  Lua-traceback и `Script.GetName()`.

## Связанные разделы

- [missing-model-pieces.md](missing-model-pieces.md),
  [wrong-pivots.md](wrong-pivots.md)
- [../lua/index.md](../lua/index.md), [../lua-api/index.md](../lua-api/index.md)
- [../models/index.md](../models/index.md),
  [../file-formats/models.md](../file-formats/models.md)

## Источники

`rts/Sim/Units/Scripts/UnitScriptFactory.cpp`, `UnitScriptEngine.cpp`,
`CobInstance.cpp`, `LuaUnitScript.cpp`, `rts/Sim/Units/UnitDef.cpp`,
`rts/Sim/Misc/ModInfo.cpp`, `doc/site/content/changelogs/changelog-2025-06.markdown`.
