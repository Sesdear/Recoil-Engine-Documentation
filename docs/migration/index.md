# Миграция

Руководства по переходу на Recoil Engine 2026.11.11 (commit
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`) с Spring 105 и с более ранних
версий Recoil 2025–2026.

| Страница | Что внутри |
|---|---|
| [from-spring.md](from-spring.md) | Переход со Spring 105: изменения API/Lua/defs/VFS/рендера и замены |
| [changes-2025-2026.md](changes-2025-2026.md) | Хронология ключевых изменений по релизам 2025.01–2026.09 и PR-заметкам pinned commit |
| [checklist.md](checklist.md) | Пошаговый чек-лист миграции и проверки |

## Главное о версии

- Начиная с 2025.01 версия движка — **дата-based** (`2025.01`, `2025.04`,
  `2025.06`, `2026.06`, `2026.07`, `2026.09`, `2026.11.11`), а не `105.x`.
- Pinned-версия: `2026.11.11`, commit
  `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (см. `ENGINE_VERSION.md`).
- Поддерживаемые платформы релиза: x86-64 Linux, arm64 Linux, x86-64 Windows
  (`ENGINE_VERSION.md`, workflow сборки); 32-битные сборки удалены в 2025.06;
  macOS в официальную матрицу релиза не входит (`PARTIAL` для самостоятельной
  сборки).
- Часть изменений описана в `doc/pr-changelogs/*.md` — файлы присутствуют в
  pinned commit, но не все вошли в `changelog-2026-09.markdown` (это
  изменения, подготовленные после/поверх релизного changelog). В документации
  они помечаются отдельно.

## Источники

- [`doc/site/content/docs/guides/migrating-from-spring.md`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/docs/guides/migrating-from-spring.md)
- [`doc/site/content/changelogs/`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs)
- [`doc/pr-changelogs/`](https://github.com/beyond-all-reason/RecoilEngine/tree/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/pr-changelogs)
- `ENGINE_VERSION.md`, `scripts/compare_versions.py` (сравнение инвентаризаций).

## Связанные разделы

- [../glossary/index.md](../glossary/index.md)
- [../limitations/index.md](../limitations/index.md)
- [../configuration/customparams.md](../configuration/customparams.md)
- [../file-formats/archives.md](../file-formats/archives.md)
