---
hide:
  - footer
---

# Hello World: первый минимальный проект

В прошлом уроке мы запустили пустую игру. Теперь разберёмся, **что находится в её папке и зачем нужны эти файлы**.

Вам не понадобится изучать C++, внутреннее устройство движка или весь язык Lua. Понадобится всего одна небольшая правка кода.

!!! tip "Если вы только начали"
    Сначала [установите движок](first-steps.md) и [запустите учебную игру](../tutorials/01-first-game.md). Здесь мы продолжаем работу с уже созданным проектом.

## 1. Подготовьте установку движка и карту

Откройте в редакторе папку `Recoil/games/minimal-game.sdd`, которую создали на предыдущем уроке.

Посмотрите на её содержимое. Пока запомните только три главных элемента:

```text
minimal-game.sdd/
├── modinfo.lua       ← название и версия игры
├── LuaRules/         ← правила игры
├── LuaUI/            ← интерфейс игрока
└── gamedata/         ← настройки игры
```

Это обычная папка. Вы можете редактировать файлы прямо в ней и перезапускать игру после изменений.

## 2. Запустите

Если игра сейчас закрыта, запустите её той же командой, что в [предыдущем уроке](../tutorials/01-first-game.md). Указывать другую игру или создавать новый проект не нужно.

## 3. Что должно произойти

После начала матча вы увидите пустую карту. Это нормально: мы ещё не добавили юнитов.

В папке записи движка есть файл `infolog.txt`. Это журнал работы игры. Если что-то пошло не так, в нём можно найти сообщение об ошибке.

## 4. Разбор файлов шаблона

### Название игры {#modinfolua}

**Файл:** `modinfo.lua`.

Откройте его. Найдите следующие три строки — они сообщают движку, какую игру он загружает.

```lua
name = "Minimal Recoil Game",
version = "0.1.0",
modtype = 1,
```

| Поле | Простыми словами |
|---|---|
| `name` | Название игры |
| `version` | Версия игры |
| `modtype` | Сообщает движку, что это игра |

Пока оставьте значения прежними: с ними работают команды запуска из следующих уроков. Остальные строки в файле удалять не нужно.

### Правила игры {#luarulesmainlua-и-luarulesdrawlua}

**Папка:** `LuaRules/`.

Представьте, что хотите начислять игроку ресурсы каждые десять секунд или создавать юнита при начале матча. Такой код мы добавим сюда.

Внутри находятся два служебных файла запуска и папка `Gadgets`. Пока служебные файлы менять не нужно.

??? note "Зачем нужны main.lua и draw.lua?"
    Оба файла шаблона подключают готовый обработчик гаджетов:

    ```lua
    VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
    ```

    `LuaRules/main.lua` отвечает за синхронизированную игровую логику (synced), а `draw.lua` — за локальную часть (unsynced). Обработчик загружает скрипты из `LuaRules/Gadgets/` и вызывает их функции при игровых событиях. Для этого шаблона нужны обе точки входа. Подробнее: [организация Lua-кода](../project-structure/lua-code-organization.md).

### Первая правка Lua {#гаджет-luarulesgadgetshello_worldlua}

**Файл:** `LuaRules/Gadgets/hello_world.lua`.

Такой скрипт называют **гаджетом**. Он выполняет часть игровых правил. В нашем шаблоне гаджет пока только пишет сообщения в журнал.

1. Закройте матч.
2. Откройте файл в редакторе.
3. Найдите функцию `gadget:Initialize()` и замените только её этим блоком:

```lua
function gadget:Initialize()
    Spring.Echo("My first game is loaded!")
end
```

Что здесь происходит:

- `function` начинает блок команд, а `end` его завершает.
- `Initialize` — название функции, которую вызывает готовый обработчик при загрузке гаджета.
- `Spring.Echo` выводит ваш текст в журнал игры.

**Проверьте результат:** сохраните файл, снова запустите игру и найдите в журнале `My first game is loaded!`.

Если сообщение есть — вы только что самостоятельно изменили Lua-код игры. Поздравляем!

!!! warning "Не заменяйте весь файл"
    В исходном скрипте также есть функции, которые сообщают о начале матча и периодически выводят число юнитов. Их оставьте без изменений.

??? note "Что ещё есть в гаджете"
    В шаблоне `GetInfo()` задаёт имя и параметры гаджета, `GameStart()` вызывается при старте игры, `GameFrame(frame)` — на каждом кадре симуляции. Скрипт выполняется в synced-окружении; проверка `gadgetHandler:IsSyncedCode()` исключает локальную копию. Смотрите [полный исходный файл](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/LuaRules/Gadgets/hello_world.lua).

### Интерфейс игры {#luauimainlua-и-виджет}

**Папка:** `LuaUI/`.

Здесь находятся элементы, которые видит игрок: текст, кнопки, показатели ресурсов. Маленький скрипт интерфейса называется **виджетом**.

Пока менять эту папку не нужно. Позже мы создадим собственные элементы интерфейса в [уроке про виджеты](../tutorials/05-first-widget.md).

??? note "Как загружается интерфейс шаблона"
    В `LuaUI/main.lua` подключается обработчик виджетов. Учебный файл `LuaUI/Widgets/hello_hud.lua` использует `Spring.GetMyTeamID()`, `Spring.GetTeamResources()`, `Spring.GetGameSeconds()` и рисует информацию через `gl.Text`. Исходник: [hello_hud.lua](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/minimal-game/LuaUI/Widgets/hello_hud.lua).

## 5. Следующие шаги

Прежде чем продолжить, проверьте себя:

- [ ] Я знаю, в каком файле находится название моей игры.
- [ ] Я понимаю, чем игровая логика отличается от интерфейса.
- [ ] Я изменил сообщение в Lua и увидел его в журнале.

Теперь можно создавать первого юнита. Учить все функции Lua заранее не требуется.

## Статус проверки

Оригинальный шаблон успешно загружался в движке без графики. В сохранённом [журнале запуска](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/reports/runtime/minimal-game-headless.log) подтверждены инициализация гаджета и начало матча. Новая строка из урока и отображение интерфейса на вашей карте отдельно не запускались.

??? note "Ссылки на исходники и подробности проверки"
    VERIFIED_RUNTIME: предыдущий headless-тест исходного шаблона 2026.11.11 с пустой встроенной картой; рендер не проверялся. PARTIAL: новый учебный шаг. VERIFIED_TEST: прежние проверки синтаксиса и упаковки. Для упаковки и каталогов см. [форматы архивов](../project-structure/archives.md) и [справочник запуска](launch-reference.md).



    Все ссылки ниже указывают на коммит `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`:

    - [`rts/Lua/LuaRules.cpp L22`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaRules.cpp#L22)
    - [`rts/Lua/LuaUI.cpp L90`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUI.cpp#L90)
    - [`cont/base/springcontent/LuaGadgets/gadgets.lua L26`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaGadgets/gadgets.lua#L26)
    - [`cont/base/springcontent/LuaHandler/handler.lua L232`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/LuaHandler/handler.lua#L232)
    - [`rts/System/FileSystem/ArchiveLoader.cpp L20`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveLoader.cpp#L20)
    - [`rts/System/FileSystem/Archives/DirArchive.cpp L15`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/Archives/DirArchive.cpp#L15)
    - [`rts/System/SpringApp.cpp L719`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/SpringApp.cpp#L719)
    - [`rts/System/FileSystem/DataDirLocater.cpp L391`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/DataDirLocater.cpp#L391)
    - [`rts/System/FileSystem/ArchiveScanner.cpp L129`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/FileSystem/ArchiveScanner.cpp#L129)
    - [`rts/Lua/LuaHandleSynced.cpp L2405`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.cpp#L2405)
    - [`rts/Lua/LuaHandle.cpp L3108`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L3108)
    - [`rts/Lua/LuaSyncedRead.cpp L1833`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaSyncedRead.cpp#L1833)
    - [`rts/Lua/LuaOpenGL.cpp L1565`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaOpenGL.cpp#L1565)


<div class="lesson-nav" markdown>

[← Первая игра](../tutorials/01-first-game.md){ .md-button }

[Далее: первый юнит →](../tutorials/02-first-unit.md){ .md-button .md-button--primary .lesson-next }

</div>
