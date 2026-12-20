# Определения звуков: `sounds.lua` и `SoundItem`

Страница описывает формат `gamedata/sounds.lua`, поля `SoundItem`, загрузку и разрешение имён в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`), а также звуки `UnitDef`/`WeaponDef` и COB `PLAY_SOUND`. Сначала — практический формат и проверка, затем — таблицы полей и внутреннее устройство.

## Что это такое

`gamedata/sounds.lua` возвращает таблицу `{ SoundItems = { ... }, }`. Каждая запись (кроме `default`) описывает **`SoundItem`** — именованный звук с файлом и параметрами (громкость, pitch, приоритет, 3D/2D, `maxdist`, `looptime`, `preload`). Движок создаёт `SoundItem` лениво при первом обращении по имени (или сразу при `preload`).

## Зачем это нужно

- **Повторное использование**: одно имя `UiClick` или `GenericShot` можно вызывать из Lua, `UnitDef.sounds`, `WeaponDef` и COB-скриптов.
- **Настройка без правки кода**: громкость/разброс pitch/приоритет/лимит одновременных копий/дистанция задаются в одном месте.
- **Предзагрузка**: `preload` или `Spring.PreloadSoundItem` убирают первый лаг при воспроизведении.
- **Расширение**: `Spring.LoadSoundDef(file)` добавляет определения из виджета/мода.

## Практическая реализация

### Шаг 1. Создайте `gamedata/sounds.lua`

```lua
return {
    SoundItems = {
        MyUiClick = {
            file = "sounds/ui/click.ogg",
            gain = 1.0,
            pitch = 1.0,
            in3d = false,
            priority = 2,
        },
        ExampleSound = {
            file = "somedir/subdir/soundfile.ogg",
            gain = 1,
            gainmod = 0.0,
            pitch = 1,
            pitchmod = 0.0,
            dopplerscale = 1,
            priority = 0,
            maxconcurrent = 16,
            maxdist = 20000,
            rolloff = 1,
            in3d = true,
            looptime = 0,
        },
        default = {
            -- fallback profile for items without their own attributes
            -- gainmod = 0.35, pitchmod = 0.3, pitch = 0.7, in3d = true,
        },
    },
}
```

`Spring.GetModOptions` и `Spring.GetMapOptions` доступны в окружении `sounds.lua` (см. [index.md](index.md#практическая-реализация)), поэтому можно выбирать файлы в зависимости от опций.

### Шаг 2. Проверьте в игре

1. Запустите игру с модом. При ошибке в `sounds.lua` в логе будет предупреждение `[Sound] ...` или `sound <name> is missing file tag (ignoring)`.
2. Выполните в unsynced-виджете/консоли:

```lua
local ok = Spring.PlaySoundFile("MyUiClick", 1.0, "ui")
Spring.Echo("play MyUiClick:", ok)
```

Ожидается `true` и звук; при `false` проверьте имя и файл в `infolog.txt`. `Spring.PreloadSoundItem("ExampleSound")` вернёт `true` при первом добавлении в очередь предзагрузки и `false` для уже загруженного/поставленного имени.

## Формат файла

Корневая таблица возвращает `{ SoundItems = { ... } }` (см. эталонный `cont/base/springcontent/gamedata/sounds.lua`; в примере выше — минимальный набор).

Обработка `LoadSoundDefsImpl`:

1. `defsParser->Execute()`. Если парсер невалиден или нет подтаблицы `SoundItems` — предупреждение и `false`.
2. Для каждого ключа `name` из `SoundItems`:
   - таблица `buf` конвертируется в `SoundItemNameMap` (`GetMap(bufmap)` — все ключи/значения приводятся к строкам); `bufmap["name"] = name`.
   - Если `name == "default"`: сохраняется в `defaultItemNameMap` (из него удаляются `name` и `file`) и **не** создаёт `SoundItem`.
   - Если нет ключа `file` — предупреждение `sound <name> is missing file tag (ignoring)`, запись пропускается.
   - Иначе `soundItemDefsMap[name] = bufmap` (перезапись с предупреждением, если имя уже было).
   - Если существует ключ `preload` — немедленно вызывается `MakeItemFromDef(soundItemDefsMap[name])` (предзагрузка буфера при старте).
3. После цикла есть проход по `soundItemDefsMap`: если в записи нет ключа `name`, она заменяется копией `defaultItemNameMap` с добавлением `file`. На практике все не-`default` записи уже получили `name`, так что этот проход выглядит резервным/недостижимым (`PARTIAL`).
4. `MakeItemFromDef(itemDef)`: требует наличие `"file"`; вызывает `LoadSoundBuffer(file)`; если буфер не создан — `0`; иначе добавляет `SoundItem` в `soundItems` и регистрирует `soundMap[item->Name()] = itemID`.

### `Spring.LoadSoundDef(file)`

`Spring.LoadSoundDef(file)` (unsynced Lua) загружает дополнительный файл в том же формате через `LuaParser(file, SPRING_VFS_ZIP_FIRST, SPRING_VFS_ZIP_FIRST)`; возвращает `true`, если парсинг успешен и handle не синхронизированный. Загрузка **не очищает** ранее загруженные определения: одноимённые записи перезаписываются (с предупреждением в логе), уже созданные `SoundItem`/буферы остаются доступны по своим ID/в `soundMap`.

## Поля `SoundItem`

`SoundItem::SoundItem(items)` читает ключи в нижнем регистре через `MapEntryValExtract` (потоковое чтение из строки):

| Ключ | Тип | Default | Ограничения/семантика |
|---|---|---|---|
| `file` | string | — (обязателен) | Путь к WAV/OGG/MP3 (VFS `SPRING_VFS_RAW_FIRST`); без него запись отбрасывается |
| `name` | string | ключ таблицы / имя файла | Уникальное имя для `GetSoundId`/`PlaySoundFile`; при отсутствии берётся имя буфера (путь файла) |
| `gain` | float | `1.0` | Множитель громкости |
| `gainmod` | float | `0.0` | Случайный разброс громкости; clamp `[0,1]`; к `gain` добавляется `rand[-gainmod, +gainmod]` |
| `pitch` | float | `1.0` | Множитель pitch |
| `pitchmod` | float | `0.0` | Случайный разброс pitch; clamp `[0,1]`; аналогично `pitch*(1±pitchmod)` |
| `dopplerscale` | float | `1.0` | Множитель скорости источника для `AL_VELOCITY` (`velocity * dopplerscale * ELMOS_TO_METERS`); `0` отключает доплер |
| `priority` | int | `0` | Приоритет: при нехватке источников вытесняются источники с меньшим приоритетом; `>0` труднее вытеснить, `<0` — легче |
| `maxconcurrent` | unsigned | `16` | Максимум одновременных проигрываний этого `SoundItem` (`PlayNow` отказывает при `currentlyPlaying >= maxconcurrent`) |
| `maxdist` | float | `FLT_MAX` (в примере `20000`) | Отсечка по расстоянию до слушателя (`pos.distance(listenerPos) > maxDist`): источник не запускается, кроме `relative`/2D |
| `rolloff` | float | `1.0` | Множитель `AL_ROLLOFF_FACTOR` (`5.0 * rolloff * heightRolloffModifier`) |
| `in3d` | bool | `true` | `false` → источник относительный (центр/фронт), `rolloff = 0`, без EFX; `true` → 3D-позиция |
| `looptime` | unsigned (мс) | `0` | Если `>0`: `AL_LOOPING = TRUE` и остановка через `looptime` мс (`loopStop = now + ms(looptime)`). Это **не** бесконечный цикл |
| `preload` | любой ключ | нет | Если ключ присутствует (значение не важно), запись сразу загружается в буфер при разборе `sounds.lua` |

- `GetGain()`/`GetPitch()`: при `gainMod > 0`/`pitchMod > 0` используют глобальный `unsynced` RNG: `rand(0..199)/100 - 1` даёт `[-1, 1)`; результат `gain * (1 + rand*gainMod)` и `pitch * (1 + rand*pitchMod)`.
- `PlayNow()`/`StopPlay()`: счётчик `currentlyPlaying` защищает от превышения `maxConcurrent`; увеличивается при `Play`, уменьшается при `Stop`.

## Профиль `default`

- Ключ `default` в `SoundItems` задаёт fallback-профиль: его поля (`gainmod`, `pitchmod`, `pitch`, `rolloff`, `maxdist`, ... кроме `name`/`file`) применяются к записям, у которых нет собственного поля? **Нет**: в текущем коде `defaultItemNameMap` используется только в `GetSoundId` для **сырых файлов**, не описанных в `sounds.lua`: `itemMap = defaultItemNameMap; itemMap["file"] = name; MakeItemFromDef(itemMap)`. К обычным записям `SoundItems` значения из `default` автоматически не подмешиваются; каждая запись читает собственные ключи, а отсутствующие получают встроенные default из таблицы выше. (Проход в конце `LoadSoundDefsImpl` мог бы применять `defaultItemNameMap` к записям без `name`, но такие записи не создаются.) `VERIFIED_SOURCE` по коду; комментарий в `sounds.lua` «used when no corresponding SoundItem is defined for a sound» соответствует именно fallback для сырых файлов.
- `defaultItemNameMap` очищается от `name`/`file` при разборе и используется при загрузке сырых файлов (например, `Spring.PlaySoundFile("sounds/foo.ogg")`, если имени нет в `SoundItems`).

## Разрешение имён (`GetSoundId`)

`CSound::GetSoundId(name)`:

1. Если `soundSources.empty()` — вернуть `0` (нет источников / звук выключен/не инициализирован).
2. `FindLoadedSoundId(name)`: ищет в `soundMap` точно `name`, затем `StringToLower(name)`.
3. `FindSoundItemDef(name)`: ищет в `soundItemDefsMap` точно, затем в нижнем регистре; если найдено — `MakeItemFromDef(*itemDef)`.
4. Иначе считает `name` путём к файлу: `LoadSoundBuffer(name) > 0` → создаёт `SoundItem` из `defaultItemNameMap` + `file = name`; иначе ошибка `[Sound::GetSoundId] could not find sound "<name>"` и `0`.
5. `preloadSet.erase(name)` выполняется при каждом возврате (в т.ч. при ошибке).

`HasSoundItem(name)` проверяет только `soundMap`/`soundItemDefsMap` (не сырые файлы); `GetDefSoundId(name)` возвращает `GetSoundId(name)` только если `HasSoundItem(name)`, иначе `0`.

### Предзагрузка

- `SoundItems.<name>.preload` в `sounds.lua` — загрузка при разборе файла.
- `Spring.PreloadSoundItem(name)` (unsynced Lua) добавляет имя в `preloadSet` (возвращает `true`, если имя добавлено впервые); фоновый поток звука в `CSound::Update()` каждый тик обрабатывает до 4 имён из `preloadSet` (`GetSoundId`).
- `LoadSoundBuffer` кэширует буферы по пути (`SoundBuffer::bufferMap`) и запоминает неудачные пути в `failureSet`, чтобы не пытаться загружать их повторно.

## Звуки `UnitDef`

`UnitDef`-таблица `sounds` читается `CUnitDefHandler::UnitDefLoadSounds`:

Читаемые ключи (8): `ok`, `select`, `arrived`, `build`, `activate`, `deactivate`, `cant`, `underattack`. Для каждого поддерживаются три формы:

1. Строка: `sounds.ok = "sounds/ack.wav"` → один звук с громкостью `1.0`.
2. Массив строк: `sounds.ok = { "sounds/ack1.wav", "sounds/ack2.wav" }` → элементы с индекса 1 до первого пустого, каждый с громкостью `1.0`.
3. Массив таблиц: `sounds.ok = { { file = "sounds/ack1.wav", volume = 0.8 }, ... }` → `volume` читается как float (default `1.0`), `volume <= 0` пропускается.

Имена файлов резолвятся через `CommonDefHandler::LoadSoundFile` (см. [formats.md](formats.md#unitdef--weapondef-звуки-особенности-путей)). Значения `GuiSoundSet` затем доступны в `UnitDefs[id].sounds.{select,ok,arrived,build,repair,working,underattack,cant,activate,deactivate}` как массив `{ {name=..., volume=..., id=... (только unsynced)} }`.

- `repair` и `working` не загружаются `UnitDefLoadSounds`, поэтому их массивы всегда пусты (`PARTIAL` — см. [audio/index.md](index.md)).
- Каналы: `select`/`ok` играются на `UnitReply` (`SelectedUnitsHandler.cpp`), `arrived`/`activate`/`deactivate` — на `General` (`GroundMoveType.cpp`, `Unit.cpp`), `build` — `General` (`Builder.cpp`, `Factory.cpp`); `cant`/`underattack` используются игровым кодом/скриптами; конкретные места вызова ищутся в коде (`PARTIAL`).
- Проигрывание вариантов: `AudioChannel::PlayRandomSample` выбирает случайный индекс `guRNG.NextInt(NumSounds)` (unsynced RNG, поэтому звук не влияет на синхронизацию).

## Звуки `WeaponDef`

`WeaponDef::ParseWeaponSounds`:

| Тег | Fallback | Volume-тег | Назначение |
|---|---|---|---|
| `soundStart` | — | `soundStartVolume` (default `1.0`) | `fireSound[0]` (канал `Battle`) |
| `soundHitDry` | `soundHit` | `soundHitDryVolume` → `soundHitVolume` (default `1.0`) | `hitSound[0]` (попадание не в воду) |
| `soundHitWet` | `soundHit` | `soundHitWetVolume` → `soundHitVolume` (default `1.0`) | `hitSound[1]` (попадание в воду/под воду) |

- Каждый тег задаёт **один** звук (строка), не массив: `AddSoundSetData` вызывается один раз на тег. `hitSound` получает два элемента в порядке `soundHitDry`, затем `soundHitWet`.
- `GameHelper::Explosion`: `soundFlags = CCustomExplosionGenerator::GetFlagsFromHeight(params.pos.y, realHeight)`; `soundNum = (soundFlags & (CEG_SPWF_WATER | CEG_SPWF_UNDERWATER)) != 0` → `hitSound[1]` для воды/под водой, иначе `[0]`; играет на `Battle` с `soundSet.getVolume(soundNum)`.
- `soundTrigger` (default: `true` для single-sample/single-shot оружия, иначе `false`): если `true`, звук выстрела играется только один раз на очередь (при `salvoLeft == salvoSize - 1` или `!soundTrigger` — каждый выстрел).
- В Lua `WeaponDefs[id]` доступны `fireSound` и `hitSound` (read-only таблицы `GuiSoundSet`).

## COB `PLAY_SOUND` и `UnitReply`

- Opcode `PLAY_SOUND` (`p1` — индекс звука COB-файла, `p2` — громкость в `COBSCALE`, `p3` — видимость 0..7, `p4` — `0` для 3D в позиции юнита / иначе 2D) вызывает `Channels::General->PlaySample(...)`.
- `PLAY_SOUND` работает только для `CCobInstance`; в Lua-скриптах юнитов `GetUnitCOBValue(PLAY_SOUND)` не работает — используйте `Spring.PlaySoundFile` (комментарий в коде).
- `CCobInstance::PlayUnitSound` играет на `UnitReply` с позицией/скоростью юнита и громкостью `attr` (`PlaySample(cobFile->sounds[snr], unit->pos, unit->speed, attr)`).
- Звуки COB-файла (`cobFile->sounds`) загружаются из `scripts/<name>.cob`/Lua-скриптов; `p1` проверяется на диапазон `[0, sounds.size())`.

## Пример полного `sounds.lua`

См. [examples.md](examples.md#1-gamedatasoundslua).

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `sound <name> is missing file tag (ignoring)` | В записи `SoundItems` нет `file` | Добавьте `file = "sounds/..."`; проверьте синтаксис Lua |
| `[Sound::GetSoundId] could not find sound "<name>"` | Имя не найдено в `SoundItems` и файл по этому пути не загрузился | Проверьте имя (регистр ищется в lower-case), путь в VFS, расширение |
| `default` не меняет громкость/питч обычных записей | `default` применяется только к сырым файлам, не к записям `SoundItems` | Укажите параметры в каждой записи |
| `preload = false` всё равно грузит звук | Проверяется наличие ключа `preload`, а не значение | Удалите ключ, если предзагрузка не нужна |
| `looptime = 5000` не «бесконечный цикл» | `looptime` — конечная длительность в мс, после которой звук останавливается | Для бесконечного цикла перезапускайте звук в Lua |
| `UnitDef.sounds.repair/working` пусты | Эти поля не читаются `UnitDefLoadSounds` (`PARTIAL`) | Используйте другие звуки или `PlaySoundFile` |
| `UnitDef`/`WeaponDef` звук по имени не работает | Имя не найдено через `CommonDefHandler::LoadSoundFile` (проверяются расширение `wav/ogg`, `SoundItem`, затем `sounds/<name>.wav`) | Укажите полный путь с расширением, имя `SoundItem` или добавьте `sounds/<name>.wav` |
| MP3 в `soundStart` не играет | `LoadSoundFile` не поддерживает mp3 напрямую | Определите `SoundItem` с `file = "...mp3"` и укажите его имя |
| `Spring.LoadSoundDef` перезаписал/не заменил уже созданный звук | Перезапись определения не удаляет старые `SoundItem`/буферы; `GetSoundId` сначала ищет в `soundMap` | Перезапустите игру или используйте новое имя для изменённого звука |
| `PLAY_SOUND` в Lua-скрипте юнита не работает | Opcode поддерживается только в `CCobInstance` | Используйте `Spring.PlaySoundFile` из unsynced-части |
| `soundHitWet` не играет | Попадание не классифицировано как вода (`CEG_SPWF_WATER|UNDERWATER`) или задан только `soundHit` | Проверьте флаги высоты/взрыва и теги `soundHitDry`/`soundHitWet` |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **Загрузка:** `Game.cpp#L639-L651` — `LuaParser("gamedata/sounds.lua", SPRING_VFS_MOD_BASE, ...)`, добавление `Spring.GetModOptions`/`GetMapOptions`, `LoadSoundDefs`, `chatSound = GetDefSoundId("IncomingChat")`; `ISound.cpp#L149-L152`; `Sound.cpp#L970-L1047` (`LoadSoundDefsImpl`: `SoundItems`, `default` → `defaultItemNameMap`, проверка `file`, `preload` → `MakeItemFromDef`, запись в `soundItemDefsMap`, fallback-проход); `MakeItemFromDef` (`#L892-L911`).
    - **`SoundItem`:** `SoundItem.cpp#L13-L16` (`GetGain`/`GetPitch`/RNG), `#L37-L58` (`MapEntryValExtract`), `#L60-L74` (`PlayNow`/`StopPlay`), `#L76-L94`; `SoundItem.h#L37-L69`.
    - **`GetSoundId`:** `Sound.cpp#L221-L250` (порядок поиска), `FindLoadedSoundId` (`#L199-L208`), `FindSoundItemDef` (`#L210-L238`), сырой файл через `defaultItemNameMap` (`#L240-L249`), `HasSoundItem`/`GetDefSoundId` (`#L168-L197`); `PreloadSoundItem` (`Sound.cpp#L179-L187`, `LuaUnsyncedCtrl.cpp#L4926-L4939`); `LoadSoundBuffer` (`Sound.cpp#L1050-L1060`); `CSound::Update` обрабатывает до 4 имён из `preloadSet` (`#L874-L882`).
    - **UnitDef:** `UnitDefHandler.cpp#L154-L203` (`UnitDefLoadSounds`: 8 ключей, строка/массив строк/массив таблиц); `UnitDef.h#L369-L381` (`repair`/`working` присутствуют в структуре, но не загружаются); `LuaUnitDefs.cpp#L395-L434`; `PlayRandomSample` (`AudioChannel.cpp#L157-L169`, `guRNG`).
    - **WeaponDef:** `WeaponDef.cpp#L578-L608` (`ParseWeaponSounds`: `soundStart`, `soundHitDry`/`soundHitWet`/`soundHit`, volume-теги, `AddSoundSetData`); `WeaponDef.cpp#L287`, `#L455` (`soundTrigger`); `Weapon.cpp#L1290-L1295`; `GameHelper.cpp#L341-L354` (выбор `hitSound[0/1]` по `CEG_SPWF_WATER|UNDERWATER`); `LuaWeaponDefs.cpp#L444-L445`.
    - **COB:** `UnitScript.cpp#L1253-L1319` (`PLAY_SOUND`: `p1` индекс, `p2/COBSCALE`, `p3` видимость 0..7, `p4` 3D/2D, `Channels::General`); `CobInstance.cpp#L759-L763` (`PlayUnitSound` → `UnitReply`); `p1` range check (`UnitScript.cpp#L1261-L1267`).

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/System/Sound/OpenAL/Sound.cpp`, `SoundItem.cpp/.h`, `SoundBuffer.cpp`, `AudioChannel.cpp`, `rts/System/Sound/ISound.cpp`, `rts/Game/Game.cpp`, `rts/Sim/Misc/CommonDefHandler.cpp`, `rts/Sim/Units/UnitDefHandler.cpp`, `UnitDef.h`, `rts/Sim/Weapons/WeaponDef.cpp`, `Weapon.cpp`, `rts/Game/GameHelper.cpp`, `rts/Sim/Units/Scripts/UnitScript.cpp`, `CobInstance.cpp`, `rts/Lua/LuaUnsyncedCtrl.cpp`, `LuaUnitDefs.cpp`, `LuaWeaponDefs.cpp`, `cont/base/springcontent/gamedata/sounds.lua`; ссылки на строки — в C++-блоке выше.

    Статус: формат, поля и разрешение имён — `VERIFIED_SOURCE`; `repair`/`working` и места вызова `cant`/`underattack` — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Game/Game.cpp#L639-L651`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/Game.cpp#L639-L651)
    - [`rts/Game/GameHelper.cpp#L341-L354`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameHelper.cpp#L341-L354)
    - [`rts/Lua/LuaUnitDefs.cpp#L395-L434`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnitDefs.cpp#L395-L434)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L4926-L4939`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4926-L4939)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L777-L792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L777-L792)
    - [`rts/Lua/LuaWeaponDefs.cpp#L444-L445`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaWeaponDefs.cpp#L444-L445)
    - [`rts/Sim/Units/Scripts/CobInstance.cpp#L759-L763`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/CobInstance.cpp#L759-L763)
    - [`rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1259`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1259)
    - [`rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1319`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1253-L1319)
    - [`rts/Sim/Units/Scripts/UnitScript.cpp#L1261-L1267`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/Scripts/UnitScript.cpp#L1261-L1267)
    - [`rts/Sim/Units/UnitDefHandler.cpp#L154-L203`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/UnitDefHandler.cpp#L154-L203)
    - [`rts/Sim/Weapons/Weapon.cpp#L1290-L1295`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.cpp#L1290-L1295)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L287`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L287)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L455`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L455)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L578-L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L578-L608)
    - [`rts/Sim/Weapons/WeaponDef.cpp#L587-L608`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/WeaponDef.cpp#L587-L608)
    - [`rts/System/Sound/ISound.cpp#L149-L152`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/ISound.cpp#L149-L152)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L157-L169`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L157-L169)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1004-L1008`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1004-L1008)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1011-L1025`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1011-L1025)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1050-L1060`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1050-L1060)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L168-L197`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L168-L197)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L179-L187`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L179-L187)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L199-L208`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L199-L208)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L210-L238`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L210-L238)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L221-L250`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L221-L250)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L240-L246`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L240-L246)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L240-L249`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L240-L249)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L874-L882`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L874-L882)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L892-L911`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L892-L911)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L970-L1047`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L970-L1047)
    - [`rts/System/Sound/OpenAL/SoundItem.cpp#L13-L16`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.cpp#L13-L16)
    - [`rts/System/Sound/OpenAL/SoundItem.cpp#L37-L58`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.cpp#L37-L58)
    - [`rts/System/Sound/OpenAL/SoundItem.cpp#L60-L74`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.cpp#L60-L74)
    - [`rts/System/Sound/OpenAL/SoundItem.cpp#L76-L94`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.cpp#L76-L94)
    - [`rts/System/Sound/OpenAL/SoundItem.h#L37-L69`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundItem.h#L37-L69)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L185-L189`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L185-L189)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L227-L228`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L227-L228)

## Связанные материалы

- [audio/index.md](index.md) — обзор звука и конфигурация.
- [formats.md](formats.md) — форматы файлов и особенности путей для UnitDef/WeaponDef.
- [spatial-and-channels.md](spatial-and-channels.md) — каналы, приоритеты, 3D, EFX.
- [lua-audio.md](lua-audio.md) — Lua API звука.
- [examples.md](examples.md#1-gamedatasoundslua) — пример `sounds.lua`.

## Следующий шаг

[Каналы, приоритеты, 3D-пространство и EFX →](spatial-and-channels.md)
