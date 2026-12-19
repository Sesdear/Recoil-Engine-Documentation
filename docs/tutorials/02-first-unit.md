---
hide:
  - footer
---

# Урок 02. Первый юнит

**Результат:** создадим свой неподвижный юнит с моделью, здоровьем и стоимостью. Научимся менять его характеристики и добавлять на карту во время теста.

Продолжайте работать с папкой `Recoil/games/minimal-game.sdd` из [предыдущего урока](01-first-game.md).

## Что такое юнит?

Юнит — игровой объект: танк, самолёт, пехотинец или здание. У него есть внешний вид и характеристики. Движок сам создаёт экземпляры юнитов, а мы описываем их свойства.

Свойства записываются в Lua-файле. Такой набор свойств называется **UnitDef** (определение юнита). Сегодня мы сделаем учебный объект, который не двигается и не атакует. Затем добавим эти возможности.

## 1. Добавьте модель и текстуру

Откройте скачанные ранее файлы документации, папку `examples/templates/rts-starter/`. В ней уже имеются учебные ассеты, поэтому Blender и генерация моделей пока не нужны.

Создайте в своей игре папки `objects3d`, `unittextures`, `units` и `weapons`, если их ещё нет. Скопируйте два файла:

| Из шаблона rts-starter | В ваш minimal-game.sdd |
|---|---|
| [objects3d/starter_tank.s3o](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/objects3d/starter_tank.s3o) | `objects3d/starter_tank.s3o` |
| [unittextures/starter_unit.tga](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/examples/templates/rts-starter/unittextures/starter_unit.tga) | `unittextures/starter_unit.tga` |

Модель задаёт форму юнита, а текстура — изображение на его поверхности. Файл S3O содержит ссылку на текстуру. Не переименовывайте её отдельно от модели.

## 2. Опишите юнит

В папке `units` создайте файл `light_turret.lua` и вставьте код целиком:

```lua
return {
    light_turret = {
        name = "Light Turret",
        description = "My first unit",
        objectname = "starter_tank.s3o",
        script = "none.lua",

        health = 450,
        metalcost = 90,
        energycost = 60,
        buildtime = 120,

        canmove = false,
        canattack = false,
        footprintx = 2,
        footprintz = 2,
        sightdistance = 380,

        explodeas = "noweapon",
        selfdestructas = "noweapon",
    },
}
```

Смысл основных полей:

| Свойство | Что означает |
|---|---|
| `light_turret` | Внутреннее имя для команд и скриптов |
| `name` | Имя, которое увидит игрок |
| `objectname` | Имя файла модели в `objects3d/` |
| `health` | Максимальное здоровье |
| `metalcost`, `energycost` | Стоимость создания в металле и энергии |
| `buildtime` | Объём работы для строительства, не время в секундах |
| `canmove`, `canattack` | Может ли юнит двигаться и атаковать |
| `footprintx`, `footprintz` | Размер занимаемой площади на карте |
| `sightdistance` | Дальность обзора |

Для этого простого объекта скрипт анимаций пока не нужен. Если убрать модель или ошибиться в её имени, стандартный загрузчик может удалить определение юнита.

## 3. Добавьте заглушку для уничтожения юнита

Два последних поля указывают эффект уничтожения. Пока нам не нужен настоящий эффект, поэтому создадим файл `weapons/noweapon.lua`:

```lua
return {
    noweapon = {
        name = "No Weapon",
        weapontype = "Cannon",
        range = 1,
        reloadtime = 1.0,
        weaponvelocity = 100,
        damage = { default = 0 },
        size = 1,
        rgbcolor = [[0.2 0.2 0.2]],
    },
}
```

Это не пушка юнита: мы не добавили ему оружие, а заглушка нужна для ссылок `explodeas` и `selfdestructas`.

Теперь основные новые файлы находятся здесь:

```text
minimal-game.sdd/
├── modinfo.lua
├── LuaRules/                  (из прошлого урока)
├── LuaUI/                     (из прошлого урока)
├── gamedata/                  (из прошлого урока)
├── units/light_turret.lua
├── weapons/noweapon.lua
├── objects3d/starter_tank.s3o
└── unittextures/starter_unit.tga
```

## 4. Создайте юнит на карте

Запустите игру той же командой, что в [уроке 01](01-first-game.md). Начните локальный матч. Откройте игровой чат, обычно клавишей Enter, и введите по очереди:

```text
/cheat
/give light_turret
```

Вторая команда создаёт юнит по его внутреннему имени около позиции курсора на карте. Направьте курсор на свободный участок земли. Если локальный тест не начался или нет прав на команды, проверьте журнал и режим запуска.

Ожидаемый результат — на карте появится учебная модель. Вы сможете выделить её; она не будет ездить или стрелять. Команды для тестирования не являются обычным способом производства юнитов в RTS.

## 5. Проверьте здоровье и измените его

Закройте матч. В `units/light_turret.lua` найдите `health = 450` и замените на `health = 1000`. Сохраните файл, снова запустите игру и создайте юнит командой `/give light_turret` после включения cheat.

Если интерфейс показывает характеристики выделенного юнита, проверьте его здоровье. Для более надёжной проверки добавьте в конец `LuaRules/Gadgets/hello_world.lua`:

```lua
function gadget:UnitCreated(unitID, unitDefID, unitTeam, builderID)
    local hp, maxHp = Spring.GetUnitHealth(unitID)
    Spring.Echo("Created", UnitDefs[unitDefID].name, "max HP:", maxHp)
end
```

Перезапустите и создайте объект ещё раз. В `infolog.txt` найдите сообщение `Created light_turret max HP:` со значением 1000. Это событие вызывается для вновь созданных юнитов.

## Если юнит не появился

| Симптом | Что проверить |
|---|---|
| `missing model file` | Имя модели и папку `objects3d` |
| `missing NOWEAPON` | Файл `weapons/noweapon.lua` |
| Ошибка Lua | Запятые, кавычки и фигурные скобки в файлах |
| Команда не работает | Матч начался, cheat включён, имя `light_turret` написано правильно |

## Проверьте себя

- [ ] Я понимаю разницу между моделью и UnitDef.
- [ ] Я создал свой юнит на карте.
- [ ] Я изменил его здоровье и проверил результат.

В следующем уроке сделаем юнит, который может двигаться и атаковать, и познакомимся с определениями оружия и скриптами юнитов.

??? note "Источники и проверка"
    - [UnitDef: чтение name, health, metalCost](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDef.cpp).
    - [Загрузчик определений и проверка модели](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/unitdefs.lua).
    - [Загрузчик оружия](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/gamedata/weapondefs.lua).
    - [Отдельный проект первого юнита](../projects/03-first-unit.md) и [его сохранённый headless-лог](https://github.com/Sesdear/Recoil-Engine-Documentation/blob/main/reports/runtime/examples/03-first-unit.log) — лог подтверждает загрузку, не визуальное отображение юнита.
    - [Справочник свойств UnitDef](../definitions/unitdefs/index.md), [модели](../models/index.md).
    - Файлы модели и текстуры подтверждены в репозитории. Сам пошаговый пример и его отображение в игре отдельно не проверены (PARTIAL).

<div class="lesson-nav" markdown>

[← Первый проект](../getting-started/hello-world.md){ .md-button }

[Далее: первое оружие →](03-first-weapon.md){ .md-button .md-button--primary .lesson-next }

</div>
