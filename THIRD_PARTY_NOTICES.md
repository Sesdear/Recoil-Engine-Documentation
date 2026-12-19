# Third-party notices

Этот репозиторий содержит **документацию** и вспомогательные инструменты для
Recoil Engine. Исходный код Recoil Engine не копируется в репозиторий целиком;
ссылки ведут на pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## Recoil Engine

- Источник: <https://github.com/beyond-all-reason/RecoilEngine>
- Лицензия исходного кода: GNU GPL v2 or later (см. `LICENSE` движка;
  Recoil является форком/продолжением Spring RTS Engine).
- Doc-комментарии `/*** ... */`, имена API, сигнатуры и фрагменты метаданных
  извлекаются из исходников Recoil Engine скриптом
  `scripts/build_inventory.py` и преобразуются в справочные страницы. Тексты
  документации написаны на русском языке; исходные описания API цитируются в
  объёме, необходимом для технической точности, с указанием источника и
  лицензии GPL-2.0-or-later.

## Зависимости движка, упомянутые в документации

В документации упоминаются (но не распространяются в этом репозитории)
сторонние библиотеки и компоненты Recoil Engine, включая: Lua, sol2, RmlUi,
Assimp, fastgltf, simdjson, fmt, Entt, cereal, mimalloc, mimalloc/smmalloc,
Tracy, OpenAL Soft, SDL2, FreeType, FontConfig, zlib/minizip, 7-Zip, streflop,
monocypher, xsimd, sse2neon, luasocket, dr_mp3 и другие. Их лицензии указаны в
самом репозитории Recoil Engine и в `THIRD_PARTY_NOTICES`/`LICENSE`
соответствующих проектов.

## Инструменты документации

- **MkDocs** — BSD-2-Clause.
- **Material for MkDocs** — MIT.
- **Mermaid** — MIT (подключается на сайте через CDN `unpkg.com`).
- **mike** (опционально, версионирование сайта) — BSD-3-Clause.
- **Big Buck Bunny / любые медиа** не используются; в шаблонах и примерах
  используются только собственные процедурно создаваемые ресурсы или
  инструкции по созданию.

## Сторонние источники, упомянутые в документации

BAR (Beyond All Reason), Zero-K, Spring Engine wiki, Blender, Lua Language
Server/EmmyLua, Tracy, 7-Zip, ZIP и др. Являются отдельными проектами со своими
лицензиями; в этом репозитории их код не распространяется.

## Лицензия документации

См. `LICENSE` в корне репозитория (GNU GPL v2 or later, совместимо с
лицензированием Recoil Engine).
