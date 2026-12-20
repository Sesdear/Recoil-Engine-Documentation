# Бенчмарки и воспроизводимые измерения

Зафиксируйте версию движка, карту, количество объектов и действия в матче. Не сравнивайте пустую карту в одной сборке с движущимися юнитами в другой. Сначала повторите один и тот же тест и только потом меняйте нагрузку.

Этот раздел — набор методик, сценариев и заготовок для воспроизводимого тестирования производительности Recoil Engine **2026.11.11** (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`). Вы научитесь фиксировать условия эксперимента, выбирать сценарий нагрузки, заполнять протокол и понимать ограничения замеров. Исходные файлы находятся в каталоге [`benchmarks/`](https://github.com/Sesdear/Recoil-Engine-Documentation/tree/main/benchmarks).

??? info "Источники и проверка достоверности"

    **Статус:** реальные числовые результаты **не получены**. В окружении подготовки отсутствуют полноценные игровые архивы и карты; сценарии не запускались в движке. Предоставлены методика, шаблон протокола, shell-скрипт и Lua-гаджет, проверенные статически (`bash -n`, `luac -p`). Не используйте этот раздел как источник чисел FPS/RAM/VRAM без собственных измерений.

## Что это такое

Бенчмарк — это повторяемый тест с зафиксированными условиями, который позволяет сравнить производительность двух конфигураций (до/после оптимизации, разные настройки, разное железо). В отличие от субъективного «кажется, стало быстрее», бенчмарк сохраняет:

- точную версию и сборку движка;
- описание железа и настроек;
- одинаковый сценарий нагрузки;
- сырые логи и метрики;
- несколько повторов и итоговую статистику.

Готовые сценарии лежат в `benchmarks/scenarios/`, шаблон протокола — в `benchmarks/RESULTS_TEMPLATE.md`, вспомогательный гаджет и скрипт запуска — в `benchmarks/runner/`.

## Зачем это нужно

Вы оптимизировали Lua-гаджет и хотите понять, помогло ли. Без бенчмарка легко обмануться: изменилась карта, число юнитов, разрешение или фоновая нагрузка — и «ускорение» оказывается случайностью. Бенчмарк помогает:

1. зафиксировать одинаковый сценарий и сравнить метрики до/после;
2. отделить эффект правки от шума и прогрева;
3. приложить к отчёту сырые логи, чтобы результат можно было перепроверить.

## Как пользоваться

1. **Зафиксируйте версию и сборку:** `spring --version`, `spring --sync-version`, commit, тип сборки, `TRACY_ENABLE`, флаги компилятора.
2. **Опишите оборудование и ОС:** CPU (ядра/потоки/частота), RAM, GPU/VRAM, драйвер, ОС/ядро, разрешение, режим питания.
3. **Сохраните настройки:** `springsettings.cfg`, `modrules.lua`, `[MODOPTIONS]`, `[MAPOPTIONS]`, start script, `FixedRNGSeed`, `RecordDemo=0`.
4. **Изолируйте данные:** `--isolation --isolation-dir <data>` и `--write-dir <out>`; см. [Конфигурация](../configuration/springsettings.md).
5. **Выберите сценарий** из таблицы ниже и подготовьте карту/игру/архивы.
6. **Снимите метрики:** frame time/FPS (рендер), sim frame time (CPU), `Sim::*`/`Draw`-таймеры, Lua call-in/GC (`Spring.GetLuaMemUsage`, Tracy), pathfinding, RAM/VRAM, сетевой трафик. Для `spring-headless` доступна только симуляция/Lua; `spring-dedicated` не симулирует игру.
7. **Повторите прогоны:** прогрев, минимум 3–5 прогонов, медиана/min/max, сохранение сырых логов и заполнение протокола.

### Runner и протокол

- [`runner/README.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/runner/README.md) — как подключить гаджет `benchmark_gadget.lua` к тестовой игре и запустить `run_benchmark.sh` (шаблон старт-скрипта + headless-запуск).
- [`RESULTS_TEMPLATE.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/RESULTS_TEMPLATE.md) — шаблон протокола: идентификация прогона, железо, настройки, сырые файлы, метрики.
- [Практический проект 25: Benchmark-проект](../projects/25-benchmark-project.md) — пример игры с нагрузочным гаджетом.

## Сценарии

| Сценарий | Что варьируется | Файл |
|---|---|---|
| Статичные юниты | число юнитов, тип UnitDef, плотность | [`scenarios/static-units.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/static-units.md) |
| Движущиеся юниты | число, приказы `MOVE`, частота перенацеливания | [`scenarios/moving-units.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/moving-units.md) |
| Массовый pathfinding | число юнитов, размер карты, препятствия | [`scenarios/mass-pathfinding.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/mass-pathfinding.md) |
| Коллизии | плотность, типы юнитов, столкновения | [`scenarios/collisions.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/collisions.md) |
| Снаряды | число выстрелов/снарядов, WeaponDef | [`scenarios/projectiles.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/projectiles.md) |
| Lua-события | число call-in'ов/виджетов/гаджетов | [`scenarios/lua-events.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/lua-events.md) |
| Большие карты | размер карты, рельеф, pathfinding/рендер | [`scenarios/large-map.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/large-map.md) |
| Сложные модели | число pieces, вершины, LOD/материалы | [`scenarios/complex-models.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/complex-models.md) |
| Тяжёлый UI | число виджетов, RmlUi/OpenGL-отрисовка | [`scenarios/heavy-ui.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/heavy-ui.md) |
| Multiplayer | число игроков/команд, трафик, sync | [`scenarios/multiplayer.md`](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/benchmarks/scenarios/multiplayer.md) |

## Типичные ошибки

| Ошибка | Почему это плохо | Как правильно |
|---|---|---|
| Сравнивать разные сборки/версии движка или разные наборы контента | Меняется не только проверяемая правка | Одинаковый билд, архивы, карта и настройки |
| Один прогон без прогрева | Первые кадры включают загрузку/компиляцию шейдеров | Прогрев + минимум 3–5 прогонов, медиана и разброс |
| Не сохранять сырые логи и конфигурацию | Результат нельзя проверить или воспроизвести | `infolog.txt`, протокол по шаблону, `springsettings.cfg`, start script |
| Ждать от Lua-гаджета нулевых накладных расходов | Замеры через гаджет добавляют расходы на каждом кадре | Для точной диагностики — Tracy и встроенные профайлеры, см. [profiling.md](../performance/profiling.md) |
| Мерить рендер в `spring-headless` | В headless нет отрисовки | Для графики — обычная сборка или `--background-window` |
| Оставлять `RecordDemo=1` по умолчанию | Запись демо создаёт дополнительную нагрузку и файлы | Указывайте `RecordDemo=0` в протоколе |
| Делать выводы по числам без указания железа/настроек | Результат нельзя воспроизвести | Заполняйте все поля `RESULTS_TEMPLATE.md`; без этого результат `UNVERIFIED` |

## Ограничения измерений

- Замеры через Lua-гаджет добавляют накладные расходы на каждом кадре; для точной диагностики используйте Tracy (`TRACY_ENABLE=ON`) и встроенные профайлеры: [Производительность → Профилирование](../performance/profiling.md).
- `spring-headless` не выполняет рендеринг; для unattended-запуска с графикой используйте `spring --background-window`.
- Не сравнивайте разные сборки/версии движка и разные наборы контента как эквивалентные условия.
- Результаты без сырых логов, конфигурации и описания железа считаются `UNVERIFIED`.

## Связанные материалы

- [Производительность и оптимизация](../performance/index.md)
- [Узкие места](../performance/bottlenecks.md)
- [Уровни оптимизации](../performance/level1-content.md)
- [Профилирование](../performance/profiling.md)
- [Практический проект 25: Benchmark-проект](../projects/25-benchmark-project.md)
- [Start scripts](../configuration/start-scripts.md)
- [Файловые форматы → архивы](../file-formats/archives.md)

## Следующий шаг

Перейдите к справочнику по конфигурации движка, чтобы управлять настройками воспроизводимо: [Конфигурация](../configuration/index.md).

<div class="lesson-nav" markdown>

[← Производительность](../performance/index.md){ .md-button }

[Далее: Конфигурация →](../configuration/index.md){ .md-button .md-button--primary .lesson-next }

</div>
