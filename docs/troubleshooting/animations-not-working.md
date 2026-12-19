# Анимации не работают

Симптомы: модель статична, piece не вращаются/не двигаются, скрипт юнита не
вызывается, ошибки COB/Lua unit script. Страница помогает определить, какой
скрипт загружается, где его искать и почему анимация не запускается в Recoil
Engine **2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
Поведение сверено с pinned-исходниками (`VERIFIED_SOURCE`); визуальные
запуски в этом окружении не выполнялись (`PARTIAL`).

## Как выбирается и запускается unit script

- **Def-ключ `script`:** `UnitDef` задаёт `script` (по умолчанию
  `unitName + ".cob"`), из которого формируется полный путь
  `scriptName = "scripts/" + udTable.GetString("script", unitName + ".cob")`.
  То есть в def указывается имя файла относительно `scripts/`, а не полный
  путь с `scripts/`.
- **Lua-поле `UnitDefs[id]`:** в Lua-таблице `UnitDefs` поле называется
  **`scriptName`** (строка вида `"scripts/<name>.cob"`); для обратной
  совместимости есть псевдоним **`scriptPath`** с тем же значением. Поля
  `script` в `UnitDefs[id]` **нет** — `UnitDefs[id].script` вернёт `nil`
  (`VERIFIED_SOURCE`: `rts/Lua/LuaUnitDefs.cpp`, строки 903–904).
- **Режим COB:** `CUnitScriptFactory::CreateScript`:
  - если расширение `scriptName` не `cob` — возвращает `CNullUnitScript`
    (Lua unit scripts подключаются отдельно через `CLuaUnitScript` /
    `Spring.UnitScript.CreateScript`, а не через этот путь);
  - для `.cob` загружает `cobFileHandler->GetCobFile(scriptName)`; при ошибке
    — warning `[UnitScriptFactory] could not load COB script "<script>" for
    unit "<unit>"` и пустой скрипт.
- **Тик анимации:** `CUnitScriptEngine::Tick(deltaTime = 1000/GAME_SPEED)`
  вызывается каждый `SimFrame`; анимируются только экземпляры,
  зарегистрированные как анимирующиеся (`AddInstance`).
- **Lua unit scripts (LUS):** это скрипты в synced Lua (`LuaRules`/basecontent
  `unit_script` gadget обычно загружает `*.lua` unit scripts и вызывает
  `Spring.UnitScript.CreateScript(unitID, callins)`); ошибки в callout'ах
  логируются как Lua-ошибки. См. [../lua-api/index.md](../lua-api/index.md) и
  [../animations/index.md](../animations/index.md).

## Типичные причины

| Симптом | Причина | Что проверить / решение |
|---|---|---|
| Модель статична, в логе `could not load COB script` | Нет файла `.cob` по `scriptName` или он не читается | Проверьте `UnitDefs[id].scriptName`, наличие файла `scripts/<name>.cob` в VFS и регистр |
| `UnitDefs[id].script` равен `nil` в Lua | В Lua-таблице поле называется `scriptName`/`scriptPath` | Используйте `UnitDefs[id].scriptName` (legacy `scriptPath`) |
| Скрипт не грузится как COB | Расширение `scriptName` не `.cob` (например, `.lua`) | Для LUS нужен загрузчик `Spring.UnitScript.CreateScript`, а не путь COB |
| Ошибка загрузки COB | Битый/несовместимый COB | Ищите `[UnitScriptFactory] could not load COB script` и `unknown COB script` в логе |
| Piece не найден | Анимация обращается к несуществующему piece | См. [missing-model-pieces.md](missing-model-pieces.md); проверьте `could not find piece named` |
| LUS не подключён | В игре нет gadget/кода, создающего Lua unit script (`Spring.UnitScript.CreateScript`), или callout'ы возвращают неверные значения | Проверьте `unit_script.lua`/basecontent, `Script.GetName()` и ошибки Lua; `AimWeapon`/`FireWeapon` должны завершать действие корректно |
| Скрипт работает, но модель не обновляется | Неверные pivots/иерархия pieces, скрытые pieces (`SetPieceVisibility`/`Hide`) или шейдер модели | См. [wrong-pivots.md](wrong-pivots.md); с 2025.06 unit-шейдеры получают TRS-трансформы вместо матриц — кастомные GL4-шейдеры нужно обновить |
| Анимации стоят на паузе/при скорости 0 | Тик анимаций привязан к sim frame (30 Гц при speed=1), а не к draw FPS | Проверьте скорость симуляции/паузу; не путайте `GameFrame` и `Update` |

## Диагностика

1. **Включите секции логов** в `springsettings.cfg`:

   ```ini
   LogSections = Model:20,Piece:20,VFS:30
   LogFlushLevel = 40
   ```

   Ищите `could not load COB script`, `could not find piece named`,
   `Lua UnitScript error`, `unknown COB script`, Lua traceback.

2. **Проверьте `scriptName` в Lua** (например, из отладочного виджета или
   synced-гаджета с известным `unitDefID`):

   ```lua
   -- Фрагмент отладки (доступ к UnitDefs есть в Lua-контекстах)
   local ud = UnitDefs[unitDefID]
   if ud then
       Spring.Echo("scriptName =", ud.scriptName)
       -- legacy-псевдоним: ud.scriptPath (то же значение)
   end
   ```

   Сравните значение с реальным путём файла в архиве (должно быть
   `scripts/<name>.cob`). Не ищите поле `script` в `UnitDefs[id]`.

3. **Для COB:** проверьте, что файл лежит в `scripts/<name>.cob` и корректно
   читается; в `infolog.txt` нет `unknown COB script` или ошибки загрузки.

4. **Для LUS:** добавьте отладочный `Spring.Log` в `Create`/`AimWeapon`/
   `Update` или проверьте `Script.GetName()`; убедитесь, что
   `unit_script.lua` (basecontent) включён в игру и `LuaRules` synced
   работает.

5. **Проверьте `scripts/` в VFS** игры/зависимостей/base и регистр имён.

## Типичные ошибки диагностики

| Ошибка | Почему не работает | Как правильно |
|---|---|---|
| Проверять `UnitDefs[id].script` | Такого поля в Lua-таблице нет | Используйте `UnitDefs[id].scriptName` (или legacy `scriptPath`) |
| Указывать в def `script = "scripts/foo.cob"` | Движок сам добавляет префикс `scripts/` | Указывайте `script = "foo.cob"` (или не указывайте — возьмётся `<unitName>.cob`) |
| Искать `.lua` через COB-путь | Не-`.cob` расширение даёт `CNullUnitScript` | Подключайте LUS через `Spring.UnitScript.CreateScript` в synced-гаджете |
| Смотреть только `infolog` без секций `Model`/`Piece` | warning'и могут быть отфильтрованы | Включите `LogSections=Model:20,Piece:20,VFS:30` |
| Ждать анимацию при `speed=0`/паузе | Анимации тикают по sim-кадрам | Запустите симуляцию; проверьте speed |

## Ограничения

- Конкретная причина зависит от игры/скрипта; в этом окружении анимации не
  запускались (`PARTIAL`).
- Не все ошибки LUS попадают в лог с именем unit script — ищите общий
  Lua-traceback и `Script.GetName()`.
- `UnitDefs[id].scriptName` содержит путь с префиксом `scripts/`; для LUS
  значение этого поля не описывает загрузку Lua-скрипта.

??? note "Внутреннее устройство движка (C++)"
    - Формирование имени скрипта:
      [`UnitDef.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp#L650).
    - Поля Lua `UnitDefs`: `ADD_STRING("scriptName", ud.scriptName);` и
      `ADD_STRING("scriptPath", ud.scriptName); // backward compatibility`
      ([`LuaUnitDefs.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L903-L904)).
    - Выбор/загрузка скрипта:
      [`UnitScriptFactory.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptFactory.cpp#L30-L55).
    - Тик скриптов:
      [`UnitScriptEngine.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScriptEngine.cpp#L130-L165).
    - TRS-трансформы в unit-шейдерах (2025.06):
      [`changelog-2025-06.markdown`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2025-06.markdown#L116-L123).

## Связанные разделы

- [missing-model-pieces.md](missing-model-pieces.md),
  [wrong-pivots.md](wrong-pivots.md)
- [../lua/index.md](../lua/index.md), [../lua-api/index.md](../lua-api/index.md),
  [../animations/index.md](../animations/index.md)
- [../models/index.md](../models/index.md),
  [../file-formats/models.md](../file-formats/models.md)

??? info "Источники и проверка достоверности"
    - `rts/Sim/Units/Scripts/UnitScriptFactory.cpp`, `UnitScriptEngine.cpp`,
      `CobInstance.cpp`, `LuaUnitScript.cpp`, `rts/Sim/Units/UnitDef.cpp`,
      `rts/Lua/LuaUnitDefs.cpp`, `rts/Sim/Misc/ModInfo.cpp`,
      `doc/site/content/changelogs/changelog-2025-06.markdown`.
    - Загрузка скриптов и имена полей подтверждены по pinned-исходникам
      (`VERIFIED_SOURCE`); реальные запуски анимаций не выполнялись
      (`PARTIAL`).

## Следующий шаг

Если скрипт загружается, но модель выглядит смещённой или вращается не вокруг
той точки, смотрите [wrong-pivots.md](wrong-pivots.md).
