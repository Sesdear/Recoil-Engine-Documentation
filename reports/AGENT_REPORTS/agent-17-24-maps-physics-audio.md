# Agent 17–24: карты, коллизии, физика, движение, pathfinding, звук

**Статус:** completed (2026-12-19)

## Созданные файлы

- `docs/maps/**` (11 + `examples/mapinfo.lua`), `docs/terrain/index.md`,
  `docs/collision/**` (4), `docs/physics/**` (4), `docs/movement/**` (9),
  `docs/pathfinding/**` (4), `docs/audio/**` (6).

## Проверки

- `scripts/check_docs.py` в зоне ответственности — 0 ошибок и предупреждений.
- Все 29 Lua-блоков документации и `docs/maps/examples/mapinfo.lua` прошли
  `luac -p`.
- Относительные ссылки, якоря, pinned-ссылки и диапазоны строк проверены
  собственным валидатором.

## Ключевые находки по 2026.11.11

- Rigid-body/ragdoll/произвольных mesh-коллизий в движке нет; физика
  специализированная (MoveType, снаряды, features).
- `MoveCtrl.SetGravity` — множитель гравитации для `CScriptMoveType`;
  глобального `Spring.SetGravity` нет.
- `airStrafe` не выбирает воздушный MoveType; выбор задают
  `IsStrafingAirUnit`/`IsHoveringAirUnit`.
- HAPFS — PFS по умолчанию; QTPFS не поддерживает `SetNodeExtraCosts`;
  `PathingThreadCount` в pinned-коммите не используется; flow map отключён.
- Зафиксированы особенности: баг разбора подтабличного
  `collisionVolume = { type = ... }`; `mapinfo.sound.reverb` не читается;
  `UnitDef.sounds.repair/working` не загружаются; `PlaySoundStream`
  возвращает успех без проверки файла; `looptime` — конечная длительность;
  `SoundBuffer::LoadWAV` неточно считает `length`; QTPFS
  `GetPathWayPoints` возвращает `starts` из трёх нулей.

## Ограничения

- Примеры имеют статус `PARTIAL`: статическая/синтаксическая проверка есть,
  запуск в движке не выполнялся.
