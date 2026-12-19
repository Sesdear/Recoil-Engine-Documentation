# Ограничения

Раздел описывает подтверждённые ограничения Recoil Engine 2026.11.11
(commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), неподдерживаемые
возможности и экспериментальные функции. Ограничения перечислены по исходникам
pinned commit; реальные нагрузочные проверки лимитов не выполнялись.

| Страница | Содержание |
|---|---|
| [engine-limitations.md](engine-limitations.md) | Жёсткие лимиты симуляции/рендера, требования к платформе и архитектуре, отсутствующие подсистемы |
| [unsupported-features.md](unsupported-features.md) | Форматы, API и возможности, которые движок не поддерживает |
| [experimental.md](experimental.md) | Экспериментальные и рискованные настройки/функции и известные дефекты |

## Ключевые ограничения кратко

| Область | Ограничение | Статус |
|---|---|---|
| Платформа | Только 64-bit сборки (32-bit удалены в 2025.06) | `VERIFIED_SOURCE` |
| Графика | Только OpenGL; Vulkan/D3D не поддерживаются | `VERIFIED_SOURCE` |
| Симуляция | Детерминированная lockstep-модель (`GAME_SPEED=30`, `SYNCCHECK` по умолчанию) — нет встроенной клиент-серверной физики | `VERIFIED_SOURCE` |
| Объекты | `MAX_UNITS=32000`, `MAX_FEATURES=32000`, `MAX_PROJECTILES=128000` | `VERIFIED_SOURCE` |
| Модели | `MAX_PIECES_PER_MODEL=65534`, `MAX_MODEL_OBJECTS=3840` | `VERIFIED_SOURCE` |
| Lua | `LuaAllocLimit` по умолчанию 1536 MiB; synced sandbox без `io/os/debug` | `VERIFIED_SOURCE` |
| Сохранения | `.ssf`/`.slsf` не гарантируют точного продолжения симуляции | `DOCUMENTED` |
| Сеть | В движке нет lobby-сервера/матчмейкинга; `spring-dedicated` только ретранслирует трафик | `VERIFIED_SOURCE` |

## Связанные разделы

- [../migration/from-spring.md](../migration/from-spring.md)
- [../configuration/engine-config.md](../configuration/engine-config.md)
- [../file-formats/index.md](../file-formats/index.md)
- [../debugging/index.md](../debugging/index.md)
- [../troubleshooting/freezes-and-crashes.md](../troubleshooting/freezes-and-crashes.md)
