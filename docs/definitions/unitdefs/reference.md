<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# UnitDefs: справочник параметров

Поля прокси-таблицы `UnitDefs[id]`, извлечённые из `LuaUnitDefs::InitParamMap()` (rts/Lua/LuaUnitDefs.cpp). Часть полей — вычисляемые getter'ы (`ADD_FUNCTION`), остальные читаются напрямую из C++ структуры `UnitDef`; при `editDefs` поля (кроме getter'ов) можно изменять из Lua. Значения по умолчанию и парсинг тегов см. в `rts/Sim/Units/UnitDef.cpp` и `UnitDefHandler.cpp`. Руководство: [UnitDefs](index.md).

Всего параметров: **253**. Машинно-читаемый индекс: `inventory/unitdefs.json`.

Это справочная таблица для поиска конкретного поля. Если вы только начинаете и хотите понять, как описать объект и проверить его в игре, сначала прочитайте [руководство раздела](index.md) и [первые уроки](../../tutorials/index.md).

## Как читать справочник

- **Поле / Тег** — имя в конфигурации или Lua-прокси; **Тип** — ожидаемый тип значения.
- **Доступ / Изменяемо** — вычисляемый getter или обычное поле; разрешена ли запись при включённом `editDefs`.
- **По умолчанию / Fallback / Scale** — значения и преобразования, извлечённые из исходников и метаданных движка; «—» означает отсутствие подтверждённого значения.
- **Источник** — ссылка на C++ файл и строку закреплённого коммита `bf703434...`; это техническая подробность для проверки, а не обязательный параметр.

## Страницы справочника

| Страница | Параметры |
|---|---|
| [activateWhenBuilt — decoyDef](reference-01.md) | 64 |
| [description — jammerRadius](reference-02.md) | 64 |
| [kamikazeDist — seismicDistance](reference-03.md) | 64 |
| [seismicRadius — zsize](reference-04.md) | 61 |

## Связанные материалы

- [Руководство раздела UnitDefs](index.md)
- [Определения Recoil Engine](../index.md)
- [Справочник Lua API](../../lua-api/index.md)
- [Tutorials: пошаговые уроки](../../tutorials/index.md)

??? info "Источники и проверка достоверности"
    - Таблица сгенерирована из `inventory/unitdefs.json` по исходникам Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
    - Ссылки в столбце «Источник» ведут на закреплённый коммит; статус записей — `VERIFIED_SOURCE`.
