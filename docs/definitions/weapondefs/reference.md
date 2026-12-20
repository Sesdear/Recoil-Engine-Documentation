<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# WeaponDefs: справочник параметров

Теги `WeaponDefs` из `WEAPONTAG`/`WEAPONDUMMYTAG` (rts/Sim/Weapons/WeaponDef.cpp) и метаданных, подтверждённых `spring --list-def-tags` официального бинарника 2026.11.11. `internalName` — имя C++ поля/тега; внешнее имя в Lua/конфиге указано в первом столбце. `scaleValue`/`scaleValueString` показывают преобразование значения при загрузке. Отдельная таблица ниже — поля Lua-прокси `WeaponDefs[id]`.

Всего параметров: **182**. Машинно-читаемый индекс: `inventory/weapondefs.json`.

Это справочная таблица для поиска конкретного поля. Если вы только начинаете и хотите понять, как описать объект и проверить его в игре, сначала прочитайте [руководство раздела](index.md) и [первые уроки](../../tutorials/index.md).

## Как читать справочник

- **Поле / Тег** — имя в конфигурации или Lua-прокси; **Тип** — ожидаемый тип значения.
- **Доступ / Изменяемо** — вычисляемый getter или обычное поле; разрешена ли запись при включённом `editDefs`.
- **По умолчанию / Fallback / Scale** — значения и преобразования, извлечённые из исходников и метаданных движка; «—» означает отсутствие подтверждённого значения.
- **Источник** — ссылка на C++ файл и строку закреплённого коммита `bf703434...`; это техническая подробность для проверки, а не обязательный параметр.

## Страницы справочника

| Страница | Параметры |
|---|---|
| [accuracy — colormap](reference-01.md) | 37 |
| [commandfire — impulseBoost](reference-02.md) | 37 |
| [impulseFactor — scarGlow](reference-03.md) | 37 |
| [scarGlowColorMap — soundHitDryVolume](reference-04.md) | 37 |
| [soundHitWet — wobble](reference-05.md) | 34 |

## Связанные материалы

- [Руководство раздела WeaponDefs](index.md)
- [Определения Recoil Engine](../index.md)
- [Справочник Lua API](../../lua-api/index.md)
- [Tutorials: пошаговые уроки](../../tutorials/index.md)

??? info "Источники и проверка достоверности"
    - Таблица сгенерирована из `inventory/weapondefs.json` по исходникам Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`).
    - Ссылки в столбце «Источник» ведут на закреплённый коммит; статус записей — `VERIFIED_SOURCE`.

## Lua-прокси поля `WeaponDefs[id]`

- [accuracy — noFriendlyCollide](reference-lua-01.md) (65 полей)
- [noGroundCollide — wobble](reference-lua-02.md) (65 полей)
