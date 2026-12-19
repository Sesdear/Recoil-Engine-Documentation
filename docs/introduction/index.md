# Введение в Recoil Engine

Этот раздел объясняет, что такое Recoil Engine, откуда он взялся, на каких
платформах работает, как устроен архитектурно и какой путь обучения выбрать.
Материал привязан к исходникам `RecoilEngine` на коммите
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (тег `2026.11.11`) и к
runtime-бинарникам версии `2026.11.11`.

## Страницы раздела

| Страница | О чём |
|---|---|
| [what-is-recoil.md](what-is-recoil.md) | Назначение движка, разделение ответственности движка и игры, типы игр, ограничения. |
| [history-and-spring.md](history-and-spring.md) | Связь со Spring Engine 105.0, датированные версии, ключевые изменения. |
| [platforms.md](platforms.md) | Официальные платформы, архитектуры, CI и готовые сборки. |
| [architecture-overview.md](architecture-overview.md) | Обзор подсистем движка и их взаимодействия (Mermaid). |
| [comparison.md](comparison.md) | Техническое сравнение с Unity, Godot, Unreal Engine и OpenRA. |
| [capabilities-and-limitations.md](capabilities-and-limitations.md) | Что движок умеет и чего от него не ждать. |
| [learning-roadmap.md](learning-roadmap.md) | Маршруты обучения для новичков, опытных разработчиков и разработчиков движка. |
| [development-process.md](development-process.md) | Как устроен цикл разработки игры и какие знания нужны. |

## Как читать статусы источников

На страницах используются метки:

- `VERIFIED_SOURCE` — утверждение проверено по исходникам движка на закреплённом коммите.
- `VERIFIED_RUNTIME` — проверено запуском runtime-бинарника `2026.11.11` (например, `--help`, `--version`, `--list-*`).
- `DOCUMENTED` — так написано в документации движка на том же коммите; не обязательно проверялось исполнением.
- `PARTIAL` — проверена только часть цепочки (например, статически или без запуска движка).
- `UNSUPPORTED` — функциональность отсутствует или официально не поддерживается.

Ссылки на исходники ведут на GitHub-репозиторий
`beyond-all-reason/RecoilEngine`, в закреплённый коммит
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`, с указанием файла и строк
(`blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/<path>#L<line>`).
В конце каждой страницы приведён список pinned-ссылок на использованные
файлы движка.

## Быстрые ссылки

- Первый запуск и структура установки: [../getting-started/first-steps.md](../getting-started/first-steps.md)
- CLI движка: [../getting-started/cli.md](../getting-started/cli.md)
- Сборка из исходников: [../installation/index.md](../installation/index.md)
- Структура игрового проекта: [../project-structure/index.md](../project-structure/index.md)
- Lua API: [../lua-api/index.md](../lua-api/index.md)
- Определения сущностей: [../definitions/index.md](../definitions/index.md)
- Конфигурация: [../configuration/engine-config.md](../configuration/engine-config.md)
- Lua-руководства: [../lua/index.md](../lua/index.md)

> Источники: `README.markdown` L1-L17
> ([ссылка](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L1-L17))
> — `VERIFIED_SOURCE`; runtime-версии `inventory/runtime/version.txt` и
> `inventory/runtime/headless-version.txt` — `VERIFIED_RUNTIME`.

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`README.markdown L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L1)
