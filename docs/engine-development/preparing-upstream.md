# Подготовка изменений для upstream

Страница собирает требования к вкладу в upstream Recoil Engine: лицензия, политика использования ИИ, ветка/коммиты/PR, обязательные CI-проверки и чек-лист перед отправкой. Она нужна внешнему контрибьютору или разработчику, который хочет отправить исправление/возможность в `beyond-all-reason/RecoilEngine`.

Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, версия `2026.11.11`. **Никакие git-команды (commit/push/PR) в рамках подготовки документации не выполнялись.**

## 1. Лицензия и происхождение кода

- Recoil Engine распространяется под **GPL v2 or later** (заголовок в каждом файле:
  `This file is part of the Spring engine (GPL v2 or later), see LICENSE.html`; в репозитории есть `LICENSE`,
  `COPYING`, `gpl-2.0.txt`, `gpl-3.0.txt`). Новые файлы должны иметь совместимую лицензию и GPL-заголовок
  (`AGENTS.md` — `DOCUMENTED`; фактически во всех файлах `rts/**` — `VERIFIED_SOURCE`).
- Внешние библиотеки в `rts/lib/` — submodules со своими лицензиями (см. `THIRD_PARTY_NOTICES.md`/их файлы);
  не копируйте код с несовместимой лицензией без согласования.
- Изменения в upstream отправляются в `beyond-all-reason/RecoilEngine`; этот репозиторий документации —
  отдельный (`Sesdear/Recoil-Engine-Documentation`). Не смешивайте патчи движка с файлами документации.

## 2. Политика использования ИИ (`AI_POLICY.md`)

Перед любым вкладом в upstream прочитайте `AI_POLICY.md` полностью. Ключевые требования (`DOCUMENTED`):

1. **Раскрывайте любое использование ИИ**: укажите инструмент (например, OpenCode/ChatGPT/Claude Code) и степень
   помощи ИИ.
2. **AI-PR только для принятых (accepted) issue**: drive-by PR без ссылки на принятый issue будут закрыты; без
   раскрытия ИИ и при подозрении — также закрыты. Если хотите поделиться кодом без принятого issue — откройте
   discussion/приложите к существующей.
3. **Полная человеческая проверка**: AI-код должен быть полностью проверен человеком в реальном использовании;
   нельзя отправлять «гипотетически корректный» код, не протестированный на платформе/в окружении.
4. **Issue/discussions с ИИ — только с human-in-the-loop**: любой AI-контент должен быть проверен и отредактирован
   человеком; ИИ склонен к многословию/шуму.
5. **Запрещён AI-генерируемый медиа-контент** (арт, изображения, видео, аудио); разрешены только текст и код
   согласно правилам.
6. **Нарушители могут быть забанены/публично высмеяны**; правило действует для внешних контрибуторов,
   мейнтейнеры — исключение по своему усмотрению.

Дополнительно из `contributing.md` (`DOCUMENTED`):
- перед началом — создайте/найдите issue и обсудите с ответственными разработчиками;
- Recoil — не только BAR: не добавляйте игровой дизайн в движок;
- чистые рефакторинги без изменения логики — в начало PR, маленькими коммитами;
- «настоящих тестов не так много»: для Lua можно написать тестовый wupget, иначе — ручная процедура с описанием;
  автоматические тесты приветствуются;
- после отправки можно пинговать мейнтейнеров; ревью и мерж могут делать разные люди; патчи обычно мержатся
  пачками перед/после релиза (примерно каждые 2–3 месяца), конкретного расписания нет;
- список ответственных (lead `ivand`/`@lhog`, vice-lead `Tarnished Knight`/`@lostsquirrel1` (pathfinding/оптимизация),
  `Marek`/`@p2004a` (инфраструктура/внешние протоколы), `rhys-vdw`/`@duke_of_gloat` (документация/тулинг),
  `saurtron` (шрифты/перф), `sprunk` (геймплей API), а также менее активные эксперты) — см. `contributing.md`.

## 3. Ветка, коммиты, PR

Рекомендуемая последовательность (не выполнялась в этом окружении):

1. Форк `beyond-all-reason/RecoilEngine` на GitHub; ветка от актуального `master` (или релизной ветки, если
   исправление для неё) с осмысленным именем (`fix/...`, `feature/...`).
2. Инициализируйте submodules: `git submodule update --init --recursive`.
3. Делайте небольшие логические коммиты; сообщения — краткие, с указанием issue (`#NNNN`), при необходимости —
   отдельный рефакторинг-коммит в начале.
4. Перед PR выполните сборку/тесты по [build-and-test.md](build-and-test.md); для изменений симуляции —
   `synctest`/`streflop-float-test`, для Lua — `check-lua`; для рендера/UI — ручной сценарий/скриншоты.
5. В описании PR укажите: ссылку на issue, что изменено и почему, какие тесты/ручные проверки выполнены (и на каких
   платформах), влияние на совместимость/производительность, **раскрытие ИИ** (инструмент и объём), если применимо.
6. Не добавляйте несвязанные изменения/форматирование/шумы/секреты; придерживайтесь [coding-standards.md](coding-standards.md).

> Для изменений в этом репозитории документации: следуйте `AGENTS.md` репозитория документации (язык, статусы,
> pinned-ссылки, авто-генерируемые файлы, проверки `scripts/check_docs.py` и т.д.); не изменяйте исходники движка.

## 4. CI, который нужно пройти

| Проверка | Что делает | Как воспроизвести локально | Источник |
|---|---|---|---|
| Build Engine v2 | Сборка `amd64-linux`, `arm64-linux`, `amd64-windows` | `docker-build-v2/build.sh linux` / `windows`, или CMake-сборка на Linux/Windows | [engine-build.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml) — `DOCUMENTED` |
| Sync test | BAR `synctest` на 3 платформах, сравнение digest | `test/synctest/README.md`: `pr-downloader` + `spring-headless --isolation --write-dir ./bar-data startscript.txt` | [synctest.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/synctest.yml), [test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md) — `DOCUMENTED` |
| STREFLOP Float Sync Test | SSE/NEON/Soft float-тест | `cmake -B build -S tools/sync-test -DSTREFLOP_MODE=SSE && cmake --build build --target streflop-float-test` | [streflop-float-test.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/streflop-float-test.yml) — `DOCUMENTED` |
| Check Lua library | `lua-language-server --check` + `lua-doc-extractor-rs` | `cd doc/site && mise run lua_check` (инструменты из `mise.toml`) | [check-lua.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml) — `DOCUMENTED` |
| Unit tests | `tests`/`ctest` | `cmake --build build --target check` | [test/AGENTS.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/AGENTS.md) — `DOCUMENTED` |
| Docs site / Lua library generation | `generate-lua-library.yml`, `publish-site.yml` (для документации) | см. workflow/`doc/site/mise.toml` | `.github/workflows/*` — `DOCUMENTED` |

## 5. Совместимость и качество

- Оцените изменение по `coding-agents/BACKWARDS_COMPATIBILITY.md` (см. [backward-compatibility.md](backward-compatibility.md)):
  кому оно навредит, насколько механична адаптация, нужен ли `Engine.FeatureSupport`/новый тег/настройка.
- Для производительности сверьтесь с `coding-agents/ENGINE_PERFORMANCE.md`: не ломайте однопоточную модель
  sim/draw без крайней необходимости, сохраняйте детерминизм `for_mt`-секций, измеряйте, а не предполагайте.
- Не ослабляйте проверки/тесты; не меняйте существующие контракты без обоснования.
- Убедитесь, что изменение не требует правок в закрытых/внешних компонентах без плана миграции.

## 6. Чек-лист перед отправкой PR

- [ ] Есть принятый issue/обсуждение; PR ссылается на него.
- [ ] Раскрыто использование ИИ (инструмент/степень) согласно `AI_POLICY.md`; код проверен человеком на реальной
      платформе/сценарии.
- [ ] Ветка от актуального `master`/релиза, submodules инициализированы, нет несвязанных изменений.
- [ ] Сборка целевых бинарников успешна; пройдены релевантные `ctest`/`synctest`/`streflop`/`check-lua` и ручные
      сценарии (описаны в PR).
- [ ] Соблюдён стиль (табы, GPL-заголовок, именование), обновлены doc-комментарии/сайт/`Engine.FeatureSupport`
      при изменении API.
- [ ] Нет секретов/отладочных файлов/временных артефактов; лицензия совместима.

> **Статус:** требования политики/процесса — `DOCUMENTED` по `AI_POLICY.md`/`contributing.md`/`AGENTS.md`;
> команды CI — `DOCUMENTED` по workflow; реальные сборка/тесты/PR не выполнялись (`UNVERIFIED` для фактического
> прохождения CI).

## 7. Типичные ошибки

| Ошибка | Последствие | Как исправить |
|---|---|---|
| PR без ссылки на принятый issue | AI-PR и drive-by PR будут закрыты по `AI_POLICY.md`/`contributing.md` | Создайте/найдите issue, обсудите изменение, укажите `#NNNN` в PR |
| Не раскрыто использование ИИ | PR закрывается; нарушение политики | Укажите инструмент и степень помощи ИИ в описании PR |
| Отправлен непроверенный AI-код | Нарушение требования полной человеческой проверки | Соберите и проверьте изменение в реальном окружении/сценарии |
| В одном PR смешаны рефакторинг и функциональность/форматирование | Тяжело ревьюить, риск конфликтов | Разделите логические коммиты, рефакторинг — отдельно в начале |
| Не инициализированы submodules/не собрана нужная цель | Локально «работает», в CI падает | `git submodule update --init --recursive`, соберите затронутые цели по [build-and-test.md](build-and-test.md) |
| Нет плана миграции для изменения Lua API/тега/сети | Ломаются игры/реплеи | Оцените по [backward-compatibility.md](backward-compatibility.md), добавьте `Engine.FeatureSupport`/fallback |

## 8. Связанные материалы

- [coding-standards.md](coding-standards.md) — стиль кода и форматирование.
- [build-and-test.md](build-and-test.md) — сборка, `ctest`, `synctest`, `streflop`, `check-lua`.
- [backward-compatibility.md](backward-compatibility.md) — оценка совместимости и версионирование.
- [architecture-decisions.md](architecture-decisions.md) — ограничения архитектуры (сеть, пулы, реплеи).
- [../multiplayer/architecture.md](../multiplayer/architecture.md), [../networking/desync.md](../networking/desync.md) — проверка сетевых изменений.
- [../engine-internals/index.md](../engine-internals/index.md) — устройство движка.

## Следующий шаг

[Открыть демонстрационные патчи →](patches/README.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `AI_POLICY.md`, `contributing.md`, `AGENTS.md`, `coding-agents/BACKWARDS_COMPATIBILITY.md`, `coding-agents/ENGINE_PERFORMANCE.md`, `LICENSE`/`gpl-2.0.txt`, `.github/workflows/*`, `docker-build-v2/*`.

    Ключевые ссылки: [engine-build.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml), [synctest.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/synctest.yml), [streflop-float-test.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/streflop-float-test.yml), [check-lua.yml](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/check-lua.yml), [test/synctest/README.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/synctest/README.md), [test/AGENTS.md](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/test/AGENTS.md).

    Статус: политика и процесс — `DOCUMENTED`; реальные сборка/тесты/PR не выполнялись (`UNVERIFIED` для фактического прохождения CI). Исправлено случайное китайское слово «格式化» в тексте о форматировании.
