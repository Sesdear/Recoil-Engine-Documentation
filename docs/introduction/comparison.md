# Сравнение с другими движками

Страница сопоставляет Recoil Engine с Unity, Godot, Unreal Engine и OpenRA по лицензии, языкам, модели исполнения и встроенным RTS-системам. Сравнение техническое, без субъективных оценок; конкретные версии и условия внешних продуктов могут меняться.

Для Recoil утверждения привязаны к исходникам и документации закреплённого коммита `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`; для других движков — к их официальной документации и лицензиям (внешние ссылки, статус `DOCUMENTED`).

## Кратко

- **Recoil** — специализированный RTS-движок с детерминированной симуляцией, Lua-логикой и готовыми подсистемами юнитов, pathfinding, сети и реплеев.
- **Unity, Godot, Unreal Engine** — универсальные движки с редакторами и большими экосистемами; RTS-логику, синхронизацию и pathfinding в них обычно пишут или подключают отдельно.
- **OpenRA** — открытый 2D-RTS на C# с YAML-описаниями (MiniYAML), ориентированный на ремейки классических стратегий.

## Сводная таблица

| Критерий | Recoil Engine | Unity | Godot | Unreal Engine | OpenRA |
|---|---|---|---|---|---|
| Лицензия движка | GPL v2-or-later (исходники; игры обязаны соблюдать GPL) | Проприетарная (Unity Personal/Pro/Enterprise) | MIT | Проприетарная (EULA, роялти при пороге) | GPL v3 |
| Языки разработки игры | Lua 5.1 (с правками Recoil) для логики/UI; C++23 для движка | C# (Unity API), шейдеры HLSL/CG и др. | GDScript, C#/.NET, C++ (GDExtension) | C++ и Blueprints; Unreal Script устарел | C# (OpenRA API), YAML-описания (MiniYAML) |
| Модель исполнения | Детерминированная симуляция 30 Гц + unsynced-клиент; Lua synced/unsynced | Игровой цикл C#/нативный; сеть решает разработчик/пакеты | SceneTree/ноды; сеть решает разработчик | Actor/Component, собственный игровой цикл; сеть через UE Networking | Движок RTS на C#, детерминированные команды и синхронизация для сетевых матчей |
| Встроенная RTS-логика | Да: юниты, команды, ресурсы, pathfinding, LoS/радар, снаряды, фабрики, реплеи, синхронизация | Нет (нужны ассеты/плагины/свой код) | Нет (нужны плагины/свой код) | Частично (общие игровые системы, но RTS-механики — на разработчике) | Да (RTS-специализация, но движок ориентирован на 2D-спрайты/тайлы) |
| Рендеринг | OpenGL 3.0+/GL4-шейдеры, S3O/3DO/glTF/Assimp-модели, RmlUi | Мультиплатформенные бэкенды (DX/Vulkan/Metal/OpenGL) | Vulkan/OpenGL/WebGPU (в зависимости от версии) | DirectX 11/12, Vulkan, Metal (высококачественная 3D-графика) | 2D-спрайты/тайлы (SDL/OpenGL) |
| Редактор | Нет встроенного визуального редактора уровней/юнитов; внешние инструменты (Blender, PyMapConv и др.) | Unity Editor (сцены, ассеты, инспектор) | Godot Editor (сцены, ноды, инспектор) | Unreal Editor (уровни, Blueprints, материалы) | Внешний Map Editor; описания в YAML |
| Кроссплатформенность | Linux amd64/arm64, Windows amd64 (официально); macOS — нет | Широкая (Windows/macOS/Linux, консоли, мобильные) | Широкая (Windows/macOS/Linux, мобильные, Web) | Широкая (Windows/macOS/Linux, консоли, мобильные) | Windows/Linux (зависит от .NET) |
| Масштаб юнитов | Оптимизирован под большие RTS-баталии (тысячи юнитов; см. заявления проекта) | Зависит от реализации и DOTS/ECS | Зависит от реализации | Зависит от реализации | Ориентирован на классические 2D RTS (сотни–тысячи юнитов) |
| Лицензия контента | Контент может оставаться проприетарным при соблюдении GPL для кода | Контент принадлежит разработчику | Контент принадлежит разработчику | Контент принадлежит разработчику | Контент под своей лицензией |

## Когда Recoil технически выделяется

1. **Готовая RTS-симуляция**: pathfinding (HAPFS/QTPFS), управление юнитами/командами, ресурсы, фабрики, оружие/снаряды, LoS/радар, синхронизация и реплеи уже в движке. В Unity/Godot/Unreal эти системы придётся писать или собирать из сторонних решений.
2. **Deterministic lockstep**: `streflop`, `SYNCCHECK` и разделение synced/unsynced — встроенная модель, а не надстройка.
3. **Data-driven Lua-контент**: `gamedata/*` и LuaRules/LuaUI позволяют описывать почти всю игру без пересборки C++.
4. **Headless/dedicated из коробки**: отдельные цели `spring-headless` и `spring-dedicated` для симуляции и хостинга.

## Где Recoil проигрывает по возможностям

1. **Редактор и инструментарий**: нет встроенного редактора уровней, анимаций и UI; для моделей/карт нужны внешние инструменты (Blender/S3O Kit, PyMapConv, SpringBoard).
2. **Кроссплатформенность**: официально только Linux amd64/arm64 и Windows amd64; macOS и 32-bit не поддерживаются.
3. **Графический стек**: OpenGL-ориентированный рендер и собственный формат S3O/3DO; современные PBR-пайплайны и редакторы материалов Unreal/Unity богаче (хотя glTF и шейдеры поддерживаются).
4. **Экосистема и найм**: меньше готовых ассетов/плагинов и специалистов, чем у Unity/Unreal; язык Lua 5.1 и GPL-модель могут быть ограничением для части коммерческих проектов.
5. **Жанровая специализация**: движок оптимизирован под RTS в духе Total Annihilation; для FPS/MMO/мобильных казуальных игр он не даёт готовых решений.

## Сравнение с OpenRA подробнее

OpenRA — открытый движок для ремейков/модов классических 2D RTS (Command & Conquer, Red Alert, Dune 2000), написанный на C#; контент и правила описываются YAML-файлами (MiniYAML), рендер — 2D-спрайты/тайлы. Recoil, в свою очередь, вырос из Spring (3D-ориентированный RTS-движок с физикой/снарядами и Lua-логикой) и поддерживает 3D-модели S3O/glTF/3DO. Оба проекта открыты (Recoil — GPL v2+, OpenRA — GPL v3), но различаются языком расширения, форматом контента и областью применения: OpenRA нацелен на воссоздание 2D-RTS, Recoil — на оригинальные 3D/2.5D RTS с масштабной симуляцией.

## Вывод без оценок

- Если нужна **готовая RTS-платформа с Lua-модами, детерминированной симуляцией и large-scale юнитами** — Recoil предоставляет эти подсистемы сразу.
- Если нужен **универсальный движок с редактором, широкой платформенной поддержкой и большим рынком ассетов** — Unity/Godot/Unreal дают больше готовой инфраструктуры вне RTS-специфики.
- Если цель — **2D-ремейк классической RTS с YAML-описаниями** — OpenRA ближе по модели контента и рендеру.

## Технические подробности

??? info "Источники и проверка достоверности"
    Источники Recoil: `README.markdown` L1-L17, L59-L61; `doc/site/content/articles/choose-recoil.md` L11-L44; `doc/site/content/_index.md` L1-L30; `rts/lib/lua/include/lua.h` L19-L21; `CMakeLists.txt` L1-L5, L103-L119; `.github/workflows/engine-build.yml` (платформы); `doc/site/content/docs/guides/tools.md` (внешние инструменты); `rts/Rendering/Models/IModelParser.cpp` L44-L70; `doc/site/content/changelogs/changelog-2026-06.markdown` L6-L22. Статус: `VERIFIED_SOURCE` / `DOCUMENTED`.

    Внешние источники (`DOCUMENTED`): официальные страницы лицензий и документации Unity (<https://unity.com/legal>), Godot (<https://docs.godotengine.org/en/stable/>), Unreal Engine (<https://www.unrealengine.com/en-US/eula>), OpenRA (<https://github.com/OpenRA/OpenRA>). Конкретные версии и условия этих продуктов могут меняться; таблица отражает общее позиционирование.

    Дополнительные ссылки Recoil: `doc/site/content/docs/guides/tools.md`; `doc/site/content/articles/choose-recoil.md`; `.github/workflows/engine-build.yml`; `doc/site/content/changelogs/changelog-2026-06.markdown`; `doc/site/content/docs/guides/getting-started/blender-gltf-import/_index.md` L10-L40 (`DOCUMENTED`).

    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`README.markdown L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/README.markdown#L1)
    - [`doc/site/content/articles/choose-recoil.md L11`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/articles/choose-recoil.md#L11)
    - [`doc/site/content/_index.md L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/_index.md#L1)
    - [`rts/lib/lua/include/lua.h L19`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/lib/lua/include/lua.h#L19)
    - [`CMakeLists.txt L1`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/CMakeLists.txt#L1)
    - [`.github/workflows/engine-build.yml`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/.github/workflows/engine-build.yml)
    - [`rts/Rendering/Models/IModelParser.cpp L44`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/IModelParser.cpp#L44)
    - [`doc/site/content/changelogs/changelog-2026-06.markdown L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/doc/site/content/changelogs/changelog-2026-06.markdown#L6)

## Связанные материалы

- [Что такое Recoil Engine](what-is-recoil.md)
- [Возможности и ограничения](capabilities-and-limitations.md)
- [Поддерживаемые платформы](platforms.md)
- [История Recoil и связь со Spring](history-and-spring.md)

## Следующий шаг

Разберитесь, как устроен процесс разработки игры и когда нужны изменения C++: переходите к [процессу разработки игры](development-process.md).

<div class="lesson-nav" markdown>

[← Возможности и ограничения](capabilities-and-limitations.md){ .md-button }

[Далее: Процесс разработки игры →](development-process.md){ .md-button .md-button--primary .lesson-next }

</div>
