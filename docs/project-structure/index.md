# Структура проекта игры

Раздел объясняет, как устроен проект Recoil-игры на диске и в VFS: какие
каталоги и точки входа обязательны, в каком порядке всё загружается, как
именовать файлы, какие форматы архивов используются, как организовать Lua-
код и ассеты, как упаковать и распространить игру.

Все утверждения привязаны к коммиту
`bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (версия `2026.11.11`).

## Страницы раздела

| Страница | Содержание |
|---|---|
| [directory-layout.md](directory-layout.md) | Карта каталогов игры/карты/установки и точек входа. |
| [load-order.md](load-order.md) | Порядок сканирования архивов, VFS-секции, defs, Lua-обработчики, call-in-порядок. |
| [naming-rules.md](naming-rules.md) | Регистр, разделители, `springignore.txt`, имена архивов и полей. |
| [archives.md](archives.md) | `.sd7`, `.sdz`, `.sdd`, `.sdp`/Rapid, `.sva`, VFS-режимы и приоритеты. |
| [lua-code-organization.md](lua-code-organization.md) | Точки входа vs аддоны, обработчики, synced/unsynced, коммуникация. |
| [assets-organization.md](assets-organization.md) | Где движок ищет модели, текстуры, иконки, звуки, шрифты, карты. |
| [packaging-and-distribution.md](packaging-and-distribution.md) | Упаковка, контрольные суммы, Rapid/GitHub Releases, совместимость. |
| [templates.md](templates.md) | Подробное описание шаблонов `minimal-game` и `rts-starter`. |

## Предварительные знания

- Понятия VFS (виртуальная файловая система) и «архив — это каталог или
  сжатый файл с одинаковой внутренней структурой».
- Lua 5.1 (таблицы, функции, окружения).
- Базовое знакомство с [../getting-started/first-steps.md](../getting-started/first-steps.md)
  и [../introduction/architecture-overview.md](../introduction/architecture-overview.md).

## Мини-схема

```mermaid
flowchart LR
    G["games/MyGame.sdd|.sdz|.sd7"] --> V["VFS<br/>секция Mod"]
    M["maps/MyMap.sdz|.sd7"] --> V2["VFS<br/>секция Map"]
    B["base/springcontent.sdz"] --> V3["VFS<br/>секция Base"]
    V --> D["gamedata/defs.lua<br/>unitDefs, weaponDefs, ..."]
    V --> L["LuaRules / LuaUI / LuaGaia / LuaIntro / LuaMenu"]
    V2 --> D
    V3 --> D
    V3 --> L
```

> Источники: `rts/System/FileSystem/VFSModes.h` L6-L20;
> `rts/Lua/LuaVFS.cpp` L85-L185;
> `rts/Game/Game.cpp` L356-L480. `VERIFIED_SOURCE`.

См. также: [../getting-started/hello-world.md](../getting-started/hello-world.md),
[../definitions/index.md](../definitions/index.md),
[../lua-api/index.md](../lua-api/index.md).

## Ссылки на источники (pinned commit)


Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

- [`rts/System/FileSystem/VFSModes.h L6`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/VFSModes.h#L6)
- [`rts/Lua/LuaVFS.cpp L85`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaVFS.cpp#L85)
- [`rts/Game/Game.cpp L356`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L356)
