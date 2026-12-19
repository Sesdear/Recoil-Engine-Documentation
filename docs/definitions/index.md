# Определения Recoil Engine

Recoil Engine загружает описания игровых объектов из Lua-файлов (`gamedata/*.lua`) через `LuaParser` и специализированные обработчики. Эта версия документации описывает определения, которые реально обрабатываются движком **2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).

> **Граница движка и игры.** Движок читает перечисленные ниже поля и придаёт им фиксированный смысл. Поле `customParams` (а также произвольные ключи, не распознанные движком) не интерпретируется движком и предназначено для Lua-кода игры. Подробнее: [CustomParams](../configuration/customparams.md).

## Справочники определений

| Определение | Руководство | Сгенерированный справочник | Машинно-читаемый индекс |
|---|---|---|---|
| `UnitDefs` | [UnitDefs](unitdefs/index.md) | [reference.md](unitdefs/reference.md) (253 Lua-поля) | `inventory/unitdefs.json` |
| `WeaponDefs` | [WeaponDefs](weapondefs/index.md) | [reference.md](weapondefs/reference.md) (182 тега + 130 Lua-полей) | `inventory/weapondefs.json` |
| `FeatureDefs` | [FeatureDefs](featuredefs/index.md) | [reference.md](featuredefs/reference.md) (43 Lua-поля) | `inventory/featuredefs.json` |
| `MoveDefs` | [MoveDefs](movedefs/index.md) | [reference.md](movedefs/reference.md) (33 ключа + 14 Lua-полей) | `inventory/movedefs.json` |

Дополнительные определения и конфигурации:

- [MapInfo](../maps/mapinfo.md) — параметры карты (`mapinfo.lua`).
- [ModInfo](../configuration/modinfo.md) — метаданные игры (`modinfo.lua`).
- [ModOptions](../configuration/modoptions.md) и [ModRules](../configuration/modrules.md).
- [Start scripts](../configuration/start-scripts.md) — сценарий запуска матча.
- [SoundDefs](../audio/sounddefs.md) — описания звуков.
- [Springsettings / Engine Config](../configuration/engine-config.md) — 348 переменных конфигурации движка.
- [Файловые форматы](../file-formats/index.md) — форматы и VFS.

## Как движок загружает определения

1. `LuaParser` читает `gamedata/unitdefs.lua` (или эквивалентные файлы игры; точная схема загрузки зависит от `basecontent`/`gamedata` и описана в [Структуре проекта](../project-structure/index.md) и руководствах).
2. `CUnitDefHandler`, `CWeaponDefHandler`, `CFeatureDefHandler`, `CMoveDefHandler` разбирают таблицы и заполняют C++-структуры.
3. Метаданные `WeaponDefs` (описания, значения по умолчанию, fallback/scale) регистрируются через `DEFTAG`/`WEAPONTAG` в `rts/Sim/Weapons/WeaponDef.cpp` и доступны через `spring --list-def-tags` (182 тега в runtime 2026.11.11).
4. Lua-прокси-таблицы (`UnitDefs[id]`, `WeaponDefs[id]`, `FeatureDefs[id]`) формируются в `rts/Lua/LuaUnitDefs.cpp`, `LuaWeaponDefs.cpp`, `LuaFeatureDefs.cpp`. Часть полей — вычисляемые getter'ы, недоступные для записи; обычные поля можно изменять при включённом `editDefs`.
5. `MoveDef` доступен как `UnitDefs[id].moveDef` (Lua-таблица из `MoveDefTable()`).

## Статусы

Все записи в индексах получены из pinned исходников и/или официального бинарника 2026.11.11 (`VERIFIED_SOURCE` / `VERIFIED_RUNTIME`). Если поле не описано в doc-комментарии, это явно указано в сгенерированных таблицах; значения по умолчанию для `UnitDefs`/`FeatureDefs` требуют чтения парсеров (`UnitDef.cpp`, `FeatureDef.cpp`), поскольку движок не публикует для них машинно-читаемые метаданные через `--list-def-tags`.
