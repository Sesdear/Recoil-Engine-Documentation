<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_projects_docs.py` after editing examples/*/README.md. -->


# Практические проекты

Постепенно усложняющиеся примеры для Recoil Engine **2026.11.11**. Каждый проект — самостоятельная папка с `README.md`, `modinfo.lua`, определениями и Lua-кодом.

## Что это такое

**Практический проект** — это небольшая законченная Recoil-игра, которую можно скопировать в `games/<name>.sdd`, запустить и разобрать по шагам. Проекты идут от минимального Hello World до небольшой RTS с двумя фракциями, экономикой, ИИ и мультиплеером.

## Зачем это нужно

Если вы уже прошли [первые уроки](../tutorials/index.md), проекты помогут закрепить материал на готовых примерах: посмотреть, как устроены реальные `UnitDef`, оружие, модели S3O, гаджеты, виджеты, HUD и сценарии тестирования.

## Как работать с проектами

1. Выберите проект по таблице ниже и откройте его страницу.
2. Прочитайте разделы «Назначение», «Структура» и «Запуск» в карточке проекта.
3. Скопируйте папку в `games/<имя>.sdd` или упакуйте её через `pack.sh`.
4. Запустите движок и сравните ожидаемый результат из раздела «Ожидаемый результат» с фактическим.
5. Меняйте параметры по одному и наблюдайте эффект в игре или в `infolog.txt`.

## Статус проверки

По README проектов **26 из 26** прошли headless runtime smoke (`spring-headless`, встроенная blank-map `InitBlank=1`): движок загрузил `modinfo.lua`, `gamedata/`, synced-гаджеты и `LuaUI` и дошёл до `finished loading and is now ingame`. Это не проверяет OpenGL-рендер, отображение HUD и игровой баланс на реальной карте — эта часть остаётся `PARTIAL`.

## Список проектов

| № | Проект | Описание | Статус |
|---|---|---|---|
| 01 | [01-hello-world — проверка окружения и Hello World](01-hello-world.md) | Минимальный самостоятельный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): проверяет, что движок видит игру, поднимает LuaRules (synced + unsynced) и LuaUI, загружает гаджет и HUD-виджет. Гаджет печатает Hello World при стар... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 02 | [02-minimal-game — минимальный игровой проект](02-minimal-game.md) | Самостоятельная минимальная игра без юнитов: корректный modinfo.lua, synced-гаджет матча (GameStart, GameFrame, GameOver), HUD-виджет и минимальные gamedata/. Демонстрирует: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 03 | [03-first-unit — первый юнит](03-first-unit.md) | Знакомит с минимальным UnitDef и спавном юнита из synced-гаджета. Демонстрирует: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 04 | [04-first-unit-model — юнит с процедурной S3O-моделью](04-first-unit-model.md) | Подробный пример юнита с собственной S3O-моделью из двух pieces, TGA-текстурой и collisionVolume. Демонстрирует: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 05 | [05-first-weapon-unit — первый юнит с оружием](05-first-weapon-unit.md) | Пример UnitDef + WeaponDef и проверки стрельбы: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 06 | [06-tank-rotating-turret — танк с вращающейся башней](06-tank-rotating-turret.md) | Первый проект с Lua Unit Script (LUS) и иерархией pieces модели: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 07 | [07-animated-unit — анимированный объект](07-animated-unit.md) | Учебный пример анимации в Lua Unit Script: статичный маяк animated_beacon с вращающимся ротором (Spin/StopSpin) и качающейся стрелой (Move, Turn, WaitForMove, WaitForTurn, StartThread, Sleep). Показывает: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 08 | [08-infantry-unit — пехотный юнит (KBot)](08-infantry-unit.md) | Пехотный юнит light_infantry с MoveDef класса KBot (speedModClass = 1), моделью из rigid pieces и Lua Unit Script: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 09 | [09-air-unit — воздушный юнит (гоншип)](09-air-unit.md) | Воздушный юнит sky_gunship (вертолёт-гоншип) с canFly = true и hoverAttack = true. Проект демонстрирует: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 10 | [10-naval-unit — морской юнит (корабль и подлодка)](10-naval-unit.md) | Демонстрирует водные юниты и MoveDef класса Ship: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 11 | [11-factory — производственный завод](11-factory.md) | Учебный пример фабрики и мобильного строителя: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 12 | [12-resource-extractor — ресурсодобывающие объекты и генераторы](12-resource-extractor.md) | Демонстрирует нативную экономику Recoil на уровне UnitDef: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 13 | [13-custom-economy — пользовательская экономика (Research Points)](13-custom-economy.md) | Пример дополнительного ресурса Research Points (RP), реализованного целиком в Lua поверх нативных metal/energy: | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 14 | [14-production-chain — производственная цепочка](14-production-chain.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): нативная экономика metalMake/energyUpkeep и Lua-гаджет, который отслеживает цепочку miner → refinery → factory → heavy, очереди заводов и блокирует заказ продвинутого юн... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 15 | [15-game-hud — игровой HUD на RmlUi](15-game-hud.md) | Проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): HUD на RmlUi (.rml + .rcss + LuaUI) с панелью ресурсов, выбранных юнитов, команд/подсказок и минимальный запасной OpenGL-виджет, который включается, если RmlUi недоступен. | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 16 | [16-custom-widget — пользовательский LuaUI-виджет](16-custom-widget.md) | Проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): полноценный пример Widget'а Coordinate & Selection Overlay — оверлей координат камеры/курсора, FPS, времени, статистики выбранного юнита и мировых маркеров, с горячей клавишей F... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 17 | [17-custom-gadget — пользовательский Gadget и синхронизация состояния в UI](17-custom-gadget.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): synced-гаджет считает события UnitCreated/UnitDestroyed и состояние мира, передаёт его через SendToUnsynced → RecvFromSynced в unsynced-гаджет, оттуда — в LuaUI (Script.... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 18 | [18-detection-system — система обнаружения](18-detection-system.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): сочетание нативных механизмов обнаружения (sightDistance/LOS, radarDistance, sonarDistance, stealth, sonarStealth, canCloak) с Lua-надстройкой (автоматическая маскировка... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 19 | [19-custom-command — пользовательская игровая команда](19-custom-command.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): две пользовательские команды — «Построить маяк» (CMD_BEACON = 34000) для командира и «Щит Warden» (CMD_SHIELD = 34001) для боевого юнита — с полным циклом InsertUnitCmdD... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 20 | [20-factions — система фракций (Aurora и Ember)](20-factions.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): две фракции Aurora и Ember с gamedata/sidedata.lua, отдельными UnitDef/WeaponDef, выбором фракции в synced-гаджете по side/team key/fallback и UI-индикацией. | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 21 | [21-tech-tree — технологическое дерево](21-tech-tree.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): исследование в tech_lab открывает продвинутого юнита tech_heavy — динамически добавляет команду строительства в меню командира через Spring.InsertUnitCmdDesc с отрицател... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 22 | [22-custom-shader — пользовательский GLSL-шейдер в LuaUI](22-custom-shader.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): LuaUI-виджет shader_overlay.lua создаёт полноэкранный шейдер #version 420 через gl.CreateShader, передаёт геометрию через VBO/VAO (gl.GetVBO/gl.GetVAO), обновляет форму... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 23 | [23-simple-game-ai — простой игровой AI (Lua AI)](23-simple-game-ai.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): простой детерминированный Lua-бот SimpleBot, который объявляется в LuaAI.lua, назначается команде через start script ([AI0] ShortName=SimpleBot) и реализуется synced-гад... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 24 | [24-multiplayer-match — многопользовательский матч и проверка детерминизма](24-multiplayer-match.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): минимальная игра-пакет для проверки multiplayer-матча и синхронизации — корректный modinfo.lua, детерминированный synced-гаджет (приказы Probe, Lua-хэш состояния, публич... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 25 | [25-benchmark-project — воспроизводимый нагрузочный тест](25-benchmark-project.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): synced-гаджет создаёт настраиваемое число юнитов bench_unit через Spring.CreateUnit, выдаёт приказы движения/атаки через Spring.GiveOrderToUnit, измеряет кадровые метрик... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |
| 26 | [26-minimal-rts — минимальная RTS с двумя фракциями](26-minimal-rts.md) | Учебный проект для Recoil Engine 2026.11.11 (bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): связный каркас RTS из двух фракций (Aurora и Ember) — командир, инженер, пехота, танк, авиация, генератор и завод; нативная экономика metal/energy, строительство, оружие... | headless runtime smoke пройден (2026.11.11); рендер и полный матч не проверялись |

## Дополнительно

- [Шаблоны проектов](templates.md) — минимальный и расширенный шаблоны.
- [Примеры и генераторы S3O](s3o-examples.md) — процедурные модели и конвертация.
- [Cookbook](../cookbook/index.md) и [Tutorials](../tutorials/index.md).

## Следующий шаг

После разбора проектов переходите к [Cookbook: типовые рецепты](../cookbook/index.md) — коротким решениям конкретных задач.

<div class="lesson-nav" markdown>

[← Разработка движка](../engine-development/index.md){ .md-button }

[Далее: Cookbook →](../cookbook/index.md){ .md-button .md-button--primary .lesson-next }

</div>

