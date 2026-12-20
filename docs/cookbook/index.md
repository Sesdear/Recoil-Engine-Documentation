# Cookbook: типовые рецепты

Здесь короткие рецепты для тех, у кого уже запускается своя игра. Найдите одно действие, выполните его в указанном файле и сверяйтесь с ожидаемым результатом. Для проекта с нуля лучше идти по [урокам](../tutorials/index.md).

??? info "Источники и проверка достоверности"

    **Статус:** справочник рецептов для Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). API и поведение сверены с исходниками (`VERIFIED_SOURCE`); примеры проверены статически (`luac -p`, Lua 5.4) и **не запускались в движке** (`PARTIAL`), если в рецепте не сказано иное.

Короткие рабочие рецепты для частых задач мододела: от создания юнита и изменения его состояния до HUD, экономики, эффектов, диагностики desync и оптимизации Lua.

## Что это такое

**Cookbook** — это не последовательный курс и не полный справочник API, а набор самостоятельных рецептов. Каждый рецепт решает одну конкретную задачу: показывает, в каком Lua-окружении выполнять код, даёт минимальный пример, поясняет ключевые вызовы и перечисляет ограничения.

Рецепты опираются на [уроки](../tutorials/index.md), [практические проекты](../projects/index.md) и [справочник Lua API](../lua-api/index.md). Если вы ещё не запускали движок и свою игру, начните с [первых шагов](../getting-started/first-steps.md).

## Зачем это нужно

Представьте, что в вашей RTS нужно быстро решить типовую задачу: выдать игроку уведомление о появлении юнита, изменить скорость танка, создать снаряд из скриптовой способности или показать ресурсы на HUD. Вместо изучения всего API подряд вы открываете нужный рецепт, копируете каркас гаджета или виджета, меняете имена своих юнитов и проверяете результат в игре.

## Как читать рецепты

Каждый рецепт содержит:

- **задачу и контекст** — где выполнять код (synced `LuaRules`/гаджет или unsynced `LuaUI`/виджет);
- **минимальный пример** — код, который можно адаптировать под свой мод;
- **пояснение и ограничения** — важные проверки прав, LOS, детерминизм, стоимость вызова;
- **проверку результата и типичные ошибки** — что ожидать в логе/игре и почему пример может не сработать;
- **источники** — ссылки на pinned commit и связанные разделы.

Общие правила:

- Synced-код (`LuaRules/Gadgets`, synced-часть `LuaRules`) изменяет симуляцию; unsynced-код (`LuaUI`, `LuaRules/draw.lua`) только читает локальное состояние, рисует или отправляет запросы.
- Команды и изменения состояния из LuaUI должны проходить через synced-валидацию (`Spring.SendLuaRulesMsg`, `Spring.GiveOrderToUnit` с проверкой `AllowCommand` и т. п.).
- В synced-коде не используйте `os.time`, `os.clock`, недетерминированный обход `pairs` и локальные файлы.
- Примеры написаны в синтаксисе Lua 5.1 (движок использует Lua 5.1 с правками Recoil); локальный `luac` может быть версии 5.4 и проверяет только синтаксис.
- Имена вроде `pulse_tank`, `pulse_cannon`, `light_turret` взяты из учебных уроков 02–03; в своём проекте замените их на реальные имена `UnitDef`/`WeaponDef`, если они отличаются.

### Контексты выполнения

| Контекст | Где код | Что можно | Чего нельзя |
|---|---|---|---|
| Synced `LuaRules` | `LuaRules/main.lua`, `LuaRules/Gadgets/*.lua` (при `IsSyncedCode() == true`) | `CreateUnit`, `DestroyUnit`, `SetUnitHealth`, `TransferUnit`, `SetUnitCloak`, `SetUnitRulesParam`, `SpawnProjectile`, `SpawnCEG`, работа с картой и фичами | Читать локальные файлы, использовать `os.time`/`os.clock` для логики, вызывать `gl`/`DrawScreen` |
| Unsynced `LuaRules` | `LuaRules/draw.lua` и unsynced-экземпляр гаджетов | Получать `SendToUnsynced`, читать `SYNCED`-копии, отправлять сообщения в synced через `Spring.SendLuaRulesMsg` | Менять симуляцию, использовать `gl` (в unsynced LuaRules его обычно нет) |
| `LuaUI` | `LuaUI/main.lua`, `LuaUI/Widgets/*.lua` | `DrawScreen`, `DrawWorld`, `gl.*`, `RmlUi`, выделение, звук, маркеры, читать видимые данные и `RulesParam` | Создавать/уничтожать юнитов, менять здоровье, спавнить CEG/снаряды |
| Lua unit script | `scripts/<unit>.lua` через `unit_script.lua` | Анимировать части модели, `AimWeapon`, `FireWeapon`, `Shot`, `Killed` | Вызывать функции без активного unit script (нужен `CallAsUnit`) |

## Указатель рецептов

### Юниты и их состояние

| Рецепт | Задача | Контекст |
|---|---|---|
| [create-unit.md](create-unit.md) | Создать юнит в заданной точке | synced |
| [destroy-unit.md](destroy-unit.md) | Уничтожить/убрать юнит | synced |
| [detect-unit-created.md](detect-unit-created.md) | Реагировать на появление юнита | synced/unsynced |
| [get-position.md](get-position.md) | Получить координаты и ориентацию | synced/unsynced |
| [modify-health.md](modify-health.md) | Изменить здоровье и максимальный запас HP | synced |
| [modify-speed.md](modify-speed.md) | Изменить скорость движения | synced |
| [rotate-turret.md](rotate-turret.md) | Навести/повернуть башню | Lua unit script / synced |
| [move-model-piece.md](move-model-piece.md) | Двигать/анимировать часть модели | Lua unit script / synced |
| [cloak-unit.md](cloak-unit.md) | Включить/выключить маскировку | synced |
| [assign-team.md](assign-team.md) | Назначить игрока команде | synced |
| [change-unit-team.md](change-unit-team.md) | Передать юнит другой команде | synced |

### Приказы, команды и события

| Рецепт | Задача | Контекст |
|---|---|---|
| [get-selected-units.md](get-selected-units.md) | Получить/изменить выделение | LuaUI (unsynced) |
| [add-custom-command.md](add-custom-command.md) | Добавить кнопку/команду юниту | synced + `CommandFallback` |
| [shot-event.md](shot-event.md) | Узнать о выстреле/снаряде | synced / Lua unit script |
| [spawn-projectile.md](spawn-projectile.md) | Создать снаряд через API | synced |
| [visual-effect.md](visual-effect.md) | CEG, звук, маркер, декаль | synced/unsynced |
| [read-rules-params.md](read-rules-params.md) | Передать произвольные данные в UI | synced → чтение везде |
| [send-synced-to-unsynced.md](send-synced-to-unsynced.md) | Отправить событие из synced в unsynced | synced → unsynced |

### Мир, экономика и интерфейс

| Рецепт | Задача | Контекст |
|---|---|---|
| [modify-terrain.md](modify-terrain.md) | Изменить высоту/тип участка карты | synced |
| [map-data.md](map-data.md) | Размеры карты, высоты, металл, типы terrain | synced/unsynced |
| [custom-resource.md](custom-resource.md) | Ввести собственный ресурс | synced + RulesParam |
| [ui-panel.md](ui-panel.md) | Сделать панель HUD на RmlUi | LuaUI |

### Отладка и производительность

| Рецепт | Задача | Контекст |
|---|---|---|
| [diagnose-desync.md](diagnose-desync.md) | Найти причину рассинхронизации | synced + логи/дампы |
| [optimize-lua-queries.md](optimize-lua-queries.md) | Уменьшить нагрузку Lua-запросов | synced/unsynced |

## Как проверить рецепт

1. Определите контекст из таблицы выше. Код synced-гаджета кладите в `LuaRules/Gadgets/<name>.lua` (с проверкой `gadgetHandler:IsSyncedCode()`), виджета — в `LuaUI/Widgets/<name>.lua`. Точки входа `LuaRules/main.lua`, `draw.lua` и `LuaUI/main.lua` должны подключать обработчики (см. [организацию Lua-кода](../project-structure/lua-code-organization.md)).
2. Проверьте синтаксис локально: `luac -p <файл>.lua`. Помните, что локальный `luac` может быть 5.4 и не проверяет поведение API.
3. Запустите игру с картой, включите при необходимости `/cheat` и выполните команду из рецепта (например, `/luarules ...` для synced-гаджета). Ожидаемые строки лога указаны в разделе «Проверка результата» конкретного рецепта.
4. Откройте `infolog.txt` в write-dir и убедитесь, что нет ошибок `Failed to load`, `LuaError` или предупреждений об отсутствующих ресурсах/определениях.
5. Если рецепт использует RmlUi, звук или `gl.*`, проверяйте результат в графическом клиенте: `spring-headless` не выполняет OpenGL-отрисовку и не проигрывает звук.

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `attempt to call field '...' (a nil value)` | Функция вызвана не в том окружении (например, `CreateUnit` из LuaUI) или отсутствует в этой версии | Сверьте контекст в таблице выше и в [Lua API](../lua-api/index.md); перенесите вызов в synced/unsynced-часть |
| Гаджет не реагирует на `/luarules <cmd>` | Файл не в `LuaRules/Gadgets/`, нет `Initialize`/`AddChatAction`, гаджет не synced или не подключён обработчик | Проверьте путь, `GetInfo`/`desc`, `IsSyncedCode()`, точки входа и строки `Loaded SYNCED gadget` в логе |
| Виджет не появился | Нет `LuaUI/Widgets/` или `main.lua` не подключает `LuaHandler/handler.lua`; ошибка в `GetInfo`/файле | Смотрите `infolog.txt`; проверьте `luac -p`, путь и `enabled = true` |
| Изменения в LuaUI не влияют на игру | LuaUI — локальное окружение; команды должны идти в synced-гаджет через `SendLuaRulesMsg` или `GiveOrderToUnit` | Перенесите игровую логику в synced-код, а в UI оставьте отображение/ввод |
| `SetUnitRulesParam`/`SetTeamRulesParam` не проходит | Третий аргумент `losAccess` передан строкой вместо таблицы или параметр скрыт LOS-маской | Используйте `{ public = true }` для чтения из LuaUI; см. [read-rules-params.md](read-rules-params.md) |
| Ошибки рассинхрона в мультиплеере | В synced-коде используются `os.time`, локальные файлы, недетерминированный обход `pairs`, несинхронные команды | См. [diagnose-desync.md](diagnose-desync.md); проверяйте детерминизм и симметричный порядок вызовов |
| `luac -p` проходит, а в движке ошибка | Локальный `luac` 5.4 принимает синтаксис, недоступный Lua 5.1, или ошибка логическая/API | Пишите в синтаксисе Lua 5.1 и проверяйте `infolog.txt` после запуска |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"
    - **Synced/unsynced split.** `CLuaRules` и `CLuaGaia` создают пару обработчиков (`CSyncedLuaHandle` + `CUnsyncedLuaHandle`): synced-часть получает `LuaSyncedCtrl`/`LuaSyncedRead` и call-in'ы `Allow*`, `CommandFallback`, `ProjectileCreated`, изменяющие симуляцию; unsynced-часть — `LuaUnsyncedCtrl`/`LuaUnsyncedRead`, `gl`, `SendToUnsynced` и локальные события. `CLuaUI` использует только unsynced-обработчик с `RmlUi` и `LuaUICommand` ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp), [`LuaUI.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)).
    - **Обработчики аддонов.** `luagadgets/gadgets.lua` загружает `LuaRules/Gadgets/*.lua`, сортирует по `layer`/`orderList` и оборачивает call-in'ы в `SafeWrap`; `LuaHandler/handler.lua` загружает `LuaUI/Widgets/*.lua`, учитывая `before`/`after`, `layer` и `api`. Функции `AddChatAction`/`AddSyncAction` регистрируются в `actions.lua` и вызывают переданный callback с `(cmd, line, words, playerID)` для чата или `(cmd, ...)` для sync-сообщений ([`gadgets.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua), [`actions.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/actions.lua), [`handler.lua`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua)).
    - **Контекстные ограничения.** Вызовы `Spring.*` из разных таблиц проверяют контекст (synced/unsynced/UI) при регистрации; например, `LuaSyncedCtrl` регистрируется только в synced-обработчике, `LuaUICommand`/`RmlUi` — в LuaUI. `LuaUnsyncedCtrl` технически добавляется и в synced-обработчик, но функции спроектированы для unsynced (например, `PlaySoundFile` возвращает `false` из synced) ([`LuaHandleSynced.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp), [`LuaUnsyncedCtrl.cpp`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp)).

??? info "Источники и проверка достоверности"
    - Рецепты привязаны к коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (версия `2026.11.11`).
    - API и поведение сверены с исходниками `rts/Lua/*`, `rts/Sim/*`, `rts/Rml/SolLua/*` и `cont/base/springcontent/*` (`VERIFIED_SOURCE`).
    - Примеры прошли только статическую проверку синтаксиса (`luac -p`, `PARTIAL`), если в конкретном рецепте не указано иное; сохранённых runtime-логов для рецептов нет.

## Связанные разделы

- [../tutorials/index.md](../tutorials/index.md) — пошаговый курс.
- [../projects/index.md](../projects/index.md) — готовые учебные проекты.
- [../lua-api/index.md](../lua-api/index.md) — справочник API.
- [../gadgets/index.md](../gadgets/index.md) · [../widgets/index.md](../widgets/index.md) · [../user-interface/index.md](../user-interface/index.md)
- [../performance/index.md](../performance/index.md) · [../debugging/index.md](../debugging/index.md) · [../networking/desync.md](../networking/desync.md)
- [../project-structure/lua-code-organization.md](../project-structure/lua-code-organization.md) — точки входа, synced/unsynced и обработчики.

## Следующий шаг

Если вы переносите существующий проект или обновляете код после изменений Recoil, переходите к [руководству по миграции](../migration/index.md).

<div class="lesson-nav" markdown>

[← Практические проекты](../projects/index.md){ .md-button }

[Далее: Миграция →](../migration/index.md){ .md-button .md-button--primary .lesson-next }

</div>
