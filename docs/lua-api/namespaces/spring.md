<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Таблица Spring

Таблица `Spring` — основное пространство имён call-out'ов движка. Функции распределены по категориям в зависимости от модуля регистрации; вложенные таблицы вынесены на отдельные страницы.

## Категории функций `Spring.*`

| Категория | Описание | Функций |
|---|---|---:|
| [Synced Read API](../synced-read/index.md) | Функции чтения синхронизированного состояния (LuaRules/Gaia synced, а также доступные в других контекстах через общие модули). | 287 |
| [Synced Control API](../synced-control/index.md) | Функции изменения синхронизированного состояния симуляции. | 226 |
| [Unsynced Read API](../unsynced-read/index.md) | Функции чтения несинхронизированного/клиентского состояния. | 194 |
| [Unsynced Control API](../unsynced-control/index.md) | Функции управления клиентской частью: звук, ввод, UI, конфигурация. | 170 |

## Вложенные таблицы

| Таблица | Описание | Функций |
|---|---|---:|
| [`Spring.MoveCtrl`](spring-movectrl.md) | Ручное управление движением юнита (`CScriptMoveType`), только synced. | 40 |
| [`Spring.UnitScript`](spring-unitscript.md) | API Lua Unit Scripts: анимация pieces, вызовы call-in'ов, только synced. | 38 |
| [`Spring.UnitRendering`](spring-unitrendering.md) | Управление LOD, материалами и кастомной отрисовкой юнитов, только LuaRules unsynced. | 17 |
| [`Spring.FeatureRendering`](spring-featurerendering.md) | Управление LOD, материалами и кастомной отрисовкой features, только LuaRules unsynced. | 17 |

## Константы

Константы `Spring.ALL_UNITS`, `Spring.MY_UNITS`, `Spring.ALLY_UNITS`, `Spring.ENEMY_UNITS` и указатели на вложенные таблицы (`Spring.MoveCtrl`, `Spring.UnitScript`, `Spring.UnitRendering`, `Spring.FeatureRendering`) описаны в [справочнике констант](../constants/spring.md).

Все функции `Spring.*` в алфавитном порядке см. в [общем указателе API](../api-index/index.md).
