# Источники

Документация построена в порядке приоритета, заданном для проекта. Ниже
перечислены источники, дата проверки и способ использования.

| № | Источник | Версия / commit | Использование | Лицензия / примечание |
|---|---|---|---|---|
| 1 | <https://github.com/beyond-all-reason/RecoilEngine> | tag `2026.11.11`, commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, ветка `rel2611` | Основной источник истины: C++ код, Lua bindings, doc-комментарии, конфигурации, DEFTAG, changelog | GPL-2.0-or-later (`LICENSE` движка); исходники не изменялись |
| 2 | Официальный релиз `recoil_2026.11.11_amd64-linux.7z` | tag `2026.11.11` | Runtime-проверка `--version`, `--help`, `--list-config-vars`, `--list-def-tags`, `--list-synced-commands`, `--list-unsynced-commands`, `--list-skirmish-ais`; снимки в `inventory/runtime/` | Бинарник не распространяется в этом репозитории |
| 3 | <https://recoilengine.org/> и `doc/site/content/**` внутри движка | снимок в commit `bf703434...` | Официальные статьи и руководства, changelog, статьи о netcode, start script, VFS, RmlUi, Blender/glTF | Использованы как вспомогательные; технические детали сверялись с исходниками |
| 4 | `doc/site/data/*.json` внутри движка | commit `bf703434...` | Вспомогательное сравнение метаданных; при расхождении приоритет у runtime-вывода 2026.11.11 и исходников | Например, статический `configs.json` содержал 310 записей, тогда как runtime 2026.11.11 — 347 |
| 5 | `rts/Lua/library/**` (`Types.lua`, `tracy.lua`, `Rules*Callins.lua`, `Spring.lua`, `Script.lua`) | commit `bf703434...` | Типы, псевдонимы, helper-аннотации | Часть исходного дерева движка |
| 6 | <https://github.com/beyond-all-reason/recoil-lua-library> | внешний репозиторий, упомянут в `doc/site/content/development/documenting-lua.md` | Указан как официальный способ поставки Lua-библиотеки для автодополнения; не копировался целиком | Проверять совместимость с 2026.11.11 перед использованием |
| 7 | <https://github.com/beyond-all-reason/Beyond-All-Reason> | не клонировался в рамках данной сессии | Внешний ориентир для примеров игровых механик; не является доказательством нативной поддержки движком | GPL/собственные лицензии проекта |
| 8 | <https://github.com/ZeroK-RTS/Zero-K> | не клонировался в рамках данной сессии | Внешний ориентир; не является доказательством нативной поддержки движком | Собственные лицензии проекта |
| 9 | <https://springrts.com/wiki/> | не копировалась | Исторический контекст Spring Engine; отличия Recoil проверяются по исходникам | Wiki Spring Engine |
| 10 | Документация инструментов (MkDocs Material, Mermaid, LuaDoc/EmmyLua, Blender, Tracy, 7-Zip и др.) | официальные сайты/пакеты | Только для описания инструментов и инфраструктуры сайта | См. `THIRD_PARTY_NOTICES.md` |

## Что не использовалось как источник истины

- Утверждения «как в Spring Engine» без проверки по коду Recoil 2026.11.11.
- Механики конкретных игр (BAR/Zero-K), выданные за нативные возможности движка.
- Неподтверждённые форматы моделей/текстур и графические технологии.
- Результаты бенчмарков, которых не было.

## Воспроизведение анализа

```bash
git clone https://github.com/beyond-all-reason/RecoilEngine.git /tmp/opencode/RecoilEngine
cd /tmp/opencode/RecoilEngine
git checkout 2026.11.11   # commit bf703434be9d504d48ccbf3d2ca5ee8f37e37d00

# Официальный бинарник (для обновления inventory/runtime/):
# https://github.com/beyond-all-reason/RecoilEngine/releases/tag/2026.11.11
# recoil_2026.11.11_amd64-linux.7z

cd /path/to/Recoil-Engine-Documentation-
python3 scripts/build_inventory.py --engine-dir /tmp/opencode/RecoilEngine
python3 scripts/generate_docs.py
python3 scripts/update_nav.py
```

При обновлении движка см. `CONTRIBUTING.md` и `scripts/compare_versions.py`.
