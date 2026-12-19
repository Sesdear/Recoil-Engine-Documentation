# Cookbook: типовые рецепты

**Статус:** справочник рецептов для Recoil Engine `2026.11.11` (`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). API и поведение сверены с исходниками (`VERIFIED_SOURCE`); примеры проверены статически (`luac -p`, Lua 5.4) и **не запускались в движке** (`PARTIAL`), если в рецепте не сказано иное.

Короткие рабочие рецепты для частых задач мододела: от создания юнита и изменения его состояния до HUD, экономики, эффектов, диагностики desync и оптимизации Lua.

## Как читать рецепты

Каждый рецепт содержит:

- **задачу и контекст** — где выполнять код (synced `LuaRules`/гаджет или unsynced `LuaUI`/виджет);
- **минимальный пример** — код, который можно адаптировать под свой мод;
- **пояснение и ограничения** — важные проверки прав, LOS, детерминизм, стоимость вызова;
- **источники** — ссылки на pinned commit и связанные разделы.

Общие правила:

- Synced-код (`LuaRules/Gadgets`, synced-часть `LuaRules`) изменяет симуляцию; unsynced-код (`LuaUI`) только читает состояние и рисует/отправляет запросы.
- Команды и изменения состояния из LuaUI должны проходить через synced-валидацию (`Spring.SendLuaRulesMsg`, `Spring.GiveOrderToUnit` с проверкой `AllowCommand` и т. п.).
- В synced-коде не используйте `os.time`, `os.clock`, недетерминированный обход `pairs` и локальные файлы.
- Примеры написаны в синтаксисе Lua 5.1 (движок использует Lua 5.1 с правками Recoil); локальный `luac` может быть версии 5.4 и проверяет только синтаксис.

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
| [add-custom-command.md](add-custom-command.md) | Добавить кнопку/команду юниту | synced + `CommandNotify` |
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

## Связанные разделы

- [../tutorials/index.md](../tutorials/index.md) — пошаговый курс.
- [../lua-api/index.md](../lua-api/index.md) — справочник API.
- [../gadgets/index.md](../gadgets/index.md) · [../widgets/index.md](../widgets/index.md) · [../user-interface/index.md](../user-interface/index.md)
- [../performance/index.md](../performance/index.md) · [../debugging/index.md](../debugging/index.md) · [../networking/desync.md](../networking/desync.md)
