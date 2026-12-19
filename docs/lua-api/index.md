<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Справочник Lua API

Справочник построен по исходникам Recoil Engine **2026.11.11** (commit `bf703434be`).

## Статистика инвентаризации

| Показатель | Значение |
|---|---:|
| Записей функций (с перегрузками) | 1674 |
| Уникальных имён функций | 1532 |
| Call-out'ов | 1373 |
| Методов классов | 126 |
| Call-in'ов | 175 |
| Функций с перегрузками | 105 |
| Зарегистрированных функций без doc-комментария | 23 |
| Классов / таблиц / псевдонимов / enum'ов | 88 / 13 / 32 / 17 |

## Разделы

| Раздел | Что внутри |
|---|---|
| [Synced Read](synced-read/index.md) | 287 функций чтения синхронизированного состояния |
| [Synced Control](synced-control/index.md) | 226 функций управления синхронизированным состоянием |
| [Unsynced Read](unsynced-read/index.md) | 194 функций чтения клиентского состояния |
| [Unsynced Control](unsynced-control/index.md) | 170 функций управления клиентом |
| [Call-outs](call-outs/index.md) | Навигация по call-out'ам и глобальным функциям |
| [Call-ins](call-ins/index.md) | 175 call-in'ов и 40 call-in'ов Unit Scripts |
| [Пространства имён](namespaces/index.md) | `Spring.*` вложенные таблицы, `VFS`, `gl`, `RmlUi`, `Script`, `math`, `Encoding`, ... |
| [Константы](constants/index.md) | 966 констант и полей таблиц |
| [Алфавитный указатель](api-index/index.md) | Все функции по алфавиту |

## Как читать справочник

- **Контексты** указаны по фактическим регистрациям в `PushEntries`/`Init` движка: `LuaRules (synced)`, `LuaRules (unsynced)`, `LuaGaia (synced)`, `LuaGaia (unsynced)`, `LuaUI`, `LuaMenu`, `LuaIntro`. Один и тот же call-out может быть доступен в нескольких контекстах; `LuaMenu` и `LuaIntro` получают ограниченный набор функций через wrapper-функции.
- **Статус `VERIFIED_SOURCE`** означает, что функция найдена в зарегистрированных C++ таблицах pinned commit. `VERIFIED_RUNTIME` — метаданные, подтверждённые запуском официального бинарника 2026.11.11 (конфигурация, команды, def-tags).
- **Значения по умолчанию** параметров извлечены из doc-аннотаций и вызовов `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации и требует чтения реализации.
- **Doc-комментарии** взяты из исходников (`/*** ... */`) и могут быть неполными; для функций без комментариев сигнатура требует проверки по C++.
- Машинно-читаемые данные: `inventory/lua-api.json`, `inventory/callins.json`, `inventory/constants.json`.
