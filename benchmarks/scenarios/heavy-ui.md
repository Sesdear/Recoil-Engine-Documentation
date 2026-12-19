# Сценарий: тяжёлый интерфейс (`heavy-ui`)

**Назначение:** измерить стоимость `LuaUI`/виджетов и/или RmlUi-документов в
draw frame (и косвенно в `Update`), без изменения симуляции.

**Статус:** шаблон; запусков не было (`PARTIAL`). Требует оконного запуска
(`spring`, не `spring-headless`).

## Что проверяется

- Время `Update`/draw-callin'ов виджетов, LuaGC unsynced, стоимость отрисовки
  UI.
- Влияние RmlUi-документов/стилей и частоты обновления.
- Влияние `MiniMapRefreshRate`, `BuildIconsFirst`, `ShowFPS`,
  `TooltipOutlineFont`, `AllowColorFonts` и настроек шрифтов
  (`UseFontConfigSystemFonts`, `FontConfigSearchAttributes`, `MaxPinnedFonts`).

## Параметры

| Параметр | Рекомендуемые серии | Комментарий |
|---|---|---|
| UI-набор | baseline (без лишних виджетов) vs набор тяжёлых виджетов | вычитайте baseline |
| `MiniMapRefreshRate` | 0 (auto) / 10 / 60 | config; требует `MiniMapRenderToTexture`, если применимо |
| `LuaSocketEnabled` | 1/0 | config (readOnly), если виджеты используют сокеты |
| Разрешение/окно | фиксированы | UI-нагрузка зависит от пикселей |
| `bench_order` | `none` | симуляция не должна быть узким местом |
| `ShowFPS` | 0/1 | для визуального контроля FPS |
| RmlUi | пустой документ vs сложный | если игра использует RmlUi |

Настройки и значения по умолчанию: [`MiniMap.cpp:79`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UI/MiniMap.cpp#L79),
[`SpringApp.cpp:115-120`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L115-L120),
[`LuaUI.cpp:47`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L47).

## Как запускать

- Запуск `spring` (обычный бинарник) с start script напрямую; для unattended
  режима добавьте `--background-window` (см. `doc/pr-changelogs/3708.md`).
- Для сравнения отключайте/включайте виджеты в тестовой копии игры; не
  меняйте оригинал.
- Headless для этого сценария не подходит: draw-callin'ы и UI не
  отрисовываются.

## Что измерять

| Метрика | Инструмент |
|---|---|
| Draw FPS / frame time | `Update(dt)`, `ShowFPS`, внешний монитор, Tracy |
| `Lua::Callins::Unsynced`, `Lua::CollectGarbage::Unsynced` | `/debug`, `Spring.GetProfilerTimeRecord` |
| GPU-зоны UI/RmlUi (если есть) | Tracy GPU zones, GL debug groups |
| Lua memory unsynced | `Spring.GetLuaMemUsage()` |

## Как фиксировать

- Одинаковые разрешение, DPI/масштаб, язык, шрифты, набор виджетов, карта и
  позиция камеры.
- 3–5 прогонов; отдельно фиксируйте пики/фризы (GC, загрузка шрифтов).
- Заполняйте [../RESULTS_TEMPLATE.md](../RESULTS_TEMPLATE.md).

## Ограничения

- UI-нагрузка зависит от конкретных виджетов/игры и драйвера; синтетические
  виджеты могут не отражать реальный профиль.
- В `spring-headless` виджеты работают, но визуальная стоимость отсутствует;
  не используйте headless для оценки UI FPS.

## Связанные разделы

- [../../docs/performance/level3-engine-settings.md](../../docs/performance/level3-engine-settings.md)
- [../../docs/performance/profiling.md](../../docs/performance/profiling.md)
- [../../docs/troubleshooting/widget-not-shown.md](../../docs/troubleshooting/widget-not-shown.md)
