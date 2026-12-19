# Agent 11–13/16: юниты, оружие, определения, анимации

**Статус:** completed (2026-12-19)

## Созданные файлы

- `docs/units/**`, `docs/weapons/**`, `docs/projectiles/**`, `docs/features/**`,
  `docs/animations/**`.
- `docs/definitions/{unitdefs,weapondefs,featuredefs,movedefs}/index.md`.

## Проверки

- `python3 scripts/validate_inventory.py` — OK.
- `python3 scripts/check_examples.py` — OK; все Lua-блоки назначенных страниц
  прошли `luac -p`.
- `python3 scripts/check_docs.py` — в назначенных разделах 0 ошибок и
  предупреждений.
- `python3 -m unittest discover -s tests` — 31 тест, OK.

## Ключевые уточнения по исходникам 2026.11.11

- `UnitDefs`/`WeaponDefs`: `targetable` по умолчанию `0`; неизвестные
  бронеклассы в `damage` пропускаются; `SFXTypes`, `buildOptions`, `yardMap`,
  `canCrash` сверены с парсерами.
- Уточнены ключи/возвраты `SpawnProjectile`/`SpawnExplosion`/`SpawnCEG`/
  `SpawnSFX`, формат `damages`, классы снарядов и перехватчиков.
- Сверены `AllowWeaponTargetCheck`/`AllowWeaponInterceptTarget`, `beamburst`,
  `CPlasmaRepulser`, `SetUnitCloak`, сенсоры/сонар, транспорт, захват/реклейм,
  `canSubmerge`, call-in'ы LUS.

## Ограничения

- Примеры в документации статически проверены, но не запускались в движке
  (`PARTIAL`); компилятора BOS → COB в движке нет.
