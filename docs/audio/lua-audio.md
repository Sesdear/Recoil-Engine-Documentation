# Lua API звука (`LuaUnsyncedCtrl` / `LuaUnsyncedRead`)

Страница описывает функции звука, доступные из Lua в Recoil Engine `2026.11.11` (commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`): загрузку определений, воспроизведение 2D/3D, остановку, потоки, предзагрузку и EFX. Сначала — практические примеры и таблицы, затем — правила аргументов, контексты synced/unsynced и ограничения.

## Что это такое

Звуковые функции находятся в `LuaUnsyncedCtrl` (`LoadSoundDef`, `PlaySoundFile`, `StopSoundByFilename`, `PlaySoundStream`, `StopSoundStream`, `PauseSoundStream`, `SetSoundStreamVolume`, `PreloadSoundItem`, `SetSoundEffectParams`) и `LuaUnsyncedRead` (`GetSoundDevices`, `GetSoundStreamTime`, `GetSoundEffectParams`). Они предназначены для **unsynced**-контекста (LuaUI/виджеты/unsynced-гаджеты).

> Технически `LuaUnsyncedCtrl` регистрируется и в synced-обработчике Lua (`LuaHandleSynced.cpp:509`), но функции спроектированы как unsynced: возвращают `false` при `GetHandleSynced(L) == true`, а часть побочных эффектов при этом не подавляется. `LuaUnsyncedRead` в synced-обработчик не добавляется вовсе. Подробности — в разделе [Synced-контекст](#synced-контекст-и-передача-событий).

## Зачем это нужно

Через Lua звук используют для:

- UI-кликов и уведомлений (`PlaySoundFile("UiClick", 1.0, "ui")`);
- 3D-выстрелов/взрывов в точке с учётом скорости (доплер);
- остановки/замены звука по имени (`StopSoundByFilename`);
- загрузки дополнительных `sounds.lua` из виджетов (`LoadSoundDef`);
- музыки и потоков OGG/MP3 (`PlaySoundStream`, `GetSoundStreamTime`);
- глобальных EFX-эффектов (`SetSoundEffectParams`, `GetSoundEffectParams`).

## Практическая реализация

### Быстрый пример из unsynced-виджета

```lua
function widget:Initialize()
    -- 2D UI-звук (канал передаётся 3-м аргументом)
    Spring.PlaySoundFile("UiClick", 0.9, "ui")

    -- 3D-звук в точке (1000, 50, 800) со скоростью (0, 0, 0), канал battle (9-й аргумент)
    Spring.PlaySoundFile("GenericShot", 1.0, 1000, 50, 800, 0, 0, 0, "battle")

    -- Предзагрузка заранее (асинхронно)
    Spring.PreloadSoundItem("BigExplosion")
end
```

Проверка: в `infolog.txt` нет `could not find sound`; оба вызова возвращают `true`; UI-клик замолкает при `snd_volui = 0`, выстрел — при `snd_volbattle = 0`. Статус примеров — `PARTIAL` (иллюстрация API, не запускались в движке в рамках документации).

### Обзор функций

| Функция | Контекст (регистрация) | Возврат | Кратко |
|---|---|---|---|
| `Spring.LoadSoundDef(file)` | `LuaUnsyncedCtrl` (зарегистрирована и в synced, возвращает `false` в synced) | `boolean` | Загрузить дополнительный `sounds.lua`-подобный файл |
| `Spring.PlaySoundFile(soundfile [, volume [, x,y,z [, vx,vy,vz] [, channel]]])` | `LuaUnsyncedCtrl` | `boolean` | Проиграть `SoundItem`/файл (2D или 3D) |
| `Spring.StopSoundByFilename(soundfile [, channel])` | `LuaUnsyncedCtrl` | `boolean` | Остановить все экземпляры звука |
| `Spring.PlaySoundStream(file [, volume [, enqueue]])` | `LuaUnsyncedCtrl` | `boolean` | Запустить OGG/MP3-поток на `BGMusic` |
| `Spring.StopSoundStream()` | `LuaUnsyncedCtrl` | `nil` | Остановить поток |
| `Spring.PauseSoundStream()` | `LuaUnsyncedCtrl` | `nil` | Пауза/продолжить поток |
| `Spring.SetSoundStreamVolume(volume)` | `LuaUnsyncedCtrl` | `nil` | Изменить громкость канала `BGMusic` |
| `Spring.PreloadSoundItem(name)` | `LuaUnsyncedCtrl` | `boolean` | Поставить имя в очередь предзагрузки |
| `Spring.SetSoundEffectParams(presetOrTable)` | `LuaUnsyncedCtrl` | `nil` | Установить EFX-пресет/параметры |
| `Spring.GetSoundDevices()` | `LuaUnsyncedRead` (только unsynced) | `{ {name=string}, ... }` | Список устройств вывода |
| `Spring.GetSoundStreamTime()` | `LuaUnsyncedRead` (только unsynced) | `playTime, totalTime` (сек) | Время потока |
| `Spring.GetSoundEffectParams()` | `LuaUnsyncedRead` (только unsynced) | `table?` | Текущие EFX-параметры или `nil` |

## `Spring.PlaySoundFile`

Сигнатура (по коду): `PlaySoundFile(soundfile [, volume=1.0 [, posX, posY, posZ [, velX, velY, velZ] [, channel]]])`.

Разбор аргументов:

1. `soundID = sound->GetSoundId(soundfile)`. Если `0` (не найдено/не загрузилось) → `return false` (звук не играет).
   - `soundfile` может быть именем из `SoundItems` (в т.ч. с `preload`) или путём к файлу WAV/OGG/MP3 (VFS `SPRING_VFS_RAW_FIRST`). Поиск имени: `soundMap`/`soundItemDefsMap` точно, затем в нижнем регистре; если не найдено — как путь к файлу.
2. `volume = luaL_optfloat(L, 2, 1.0f)`.
3. Позиция: если `args >= 5` и аргументы 3, 4, 5 — числа, читается `pos = (x,y,z)`, `index = 6`.
4. Скорость: если после позиции `args >= 8` и аргументы 6, 7, 8 — числа, читается `speed = (vx,vy,vz)`, `index = 9`.
5. Канал: `ParseSoundChannel` по аргументу `index` (последний после позиции/скорости). Допустимые строки (lowercase): `"general"`, `"battle"`, `"sfx"` (= battle), `"unitreply"`, `"voice"` (= unitreply), `"userinterface"`, `"ui"`. Если аргумент не nil и не распознан — **не ошибка**, используется `General`. `nil`/отсутствие → `General`.
   - Важно: из-за разбора «последний аргумент после троек» канал без позиции — это **3-й аргумент**: `PlaySoundFile("click", 1.0, "ui")`; с позицией без скорости — 6-й: `PlaySoundFile("hit", 1.0, x, y, z, "battle")`; с позицией и скоростью — 9-й: `PlaySoundFile("shot", 1.0, x, y, z, vx, vy, vz, "battle")`.
6. Вызов:
   - `index < 6` (нет позиции) → `channel->PlaySample(soundID, volume)` — 2D-звук (relative, без 3D/доплера, `maxdist` игнорируется);
   - `index >= 9` (есть позиция и скорость) → `channel->PlaySample(soundID, pos, speed, volume)` — 3D с доплером;
   - иначе (есть позиция, нет скорости) → `channel->PlaySample(soundID, pos, volume)` — 3D, скорость `ZeroVector`.
7. Возврат: `!CLuaHandle::GetHandleSynced(L)` — в unsynced `true`, если `soundID != 0` (даже если звук потом отброшен лимитами); в synced-контексте всегда `false`, при этом вызов `PlaySample` в коде выполняется **до** возврата.

Ошибки/нюансы:

- Если `soundID == 0`, возвращается `false` и игра не начинается (например, файл не найден — в логе `[Sound::GetSoundId] could not find sound "<name>"`).
- `volume <= 0` → звук не играет (`FindSourceAndPlay` возвращает).
- Если канал `!enabled`, эмиссии/источники исчерпаны, `maxdist` превышен (для 3D), `maxconcurrent` исчерпан — звук отбрасывается, но `PlaySoundFile` всё равно возвращает `true`.
- Для 2D-звука из `SoundItems` с `in3d = true` он всё равно играется как `relative` (центр), т.к. `PlaySample(id, volume)` вызывает `FindSourceAndPlay(..., relative=true)`.

## `Spring.StopSoundByFilename`

`StopSoundByFilename(soundfile [, channel])`:

- `channel` — необязательный; если передан и не `nil`, но не распознан `ParseSoundChannel` → `luaL_error("unknown sound channel")`. Если `nil`/не передан — ищет по всем каналам.
- `sound->StopSoundItem(name, channel)`: `FindLoadedSoundId(name)` (точно, затем lowercase). Если звук ещё не был загружен в `soundMap` (например, есть только определение в `soundItemsDefsMap`, но `GetSoundId` не вызывался) — вернёт `false`.
- Перебирает все `CSoundSource` и останавливает те, у которых `curPlayingItem.id == itemID` или `asyncPlayItem.id == itemID` (с учётом канала); возвращает `true`, если что-то остановлено.
- Возврат `stopped && !synced`.
- Останавливает **все** экземпляры данного `SoundItem`/файла (включая запущенные из UnitDef/оружия, если совпал `SoundItem`).

## `Spring.LoadSoundDef`

`LoadSoundDef(file)` → `boolean`:

- Парсер: `LuaParser(file, SPRING_VFS_ZIP_FIRST, SPRING_VFS_ZIP_FIRST)`; `sound->LoadSoundDefs(&parser)` (см. [sounddefs.md](sounddefs.md)).
- `retval` — `true`, если файл разобран и `SoundItems` найдена. Возвращает `retval && !GetHandleSynced(L)`.
- Загружает/перезаписывает определения по именам; не очищает старые; буферы загружаются лениво (кроме `preload`). Полезно для виджетов/UI.
- Пример: `local ok = Spring.LoadSoundDef("LuaUI/sounds/custom.lua")`.

## Предзагрузка: `Spring.PreloadSoundItem`

`PreloadSoundItem(name)` → `boolean`:

- Вставляет `name` в `preloadSet`; `true`, если имя добавлено впервые (и не synced). Если имя уже в очереди/загружено — `false` (для уже загруженного имени `preloadSet.insert` вернёт `false`, т.к. `GetSoundId` удаляет имя из `preloadSet`).
- Звуковой поток в `CSound::Update()` забирает до 4 имён из `preloadSet` за тик (~30 Гц) и вызывает `GetSoundId`, загружая буфер и создавая `SoundItem`.
- Не блокирует вызывающий поток; можно использовать для устранения первого лага при `PlaySoundFile`.

## Потоковое аудио

### `Spring.PlaySoundStream(oggfile [, volume=1.0 [, enqueue=false]])`

- Вызывает `Channels::BGMusic->StreamPlay(file, volume, enqueue)`.
- Формат: OGG или MP3 (см. [formats.md](formats.md#потоковое-воспроизведение-musicstream)); WAV — нет.
- `enqueue = true`: если поток уже играет, файл ставится в очередь (до 10; в коде отмечено, что очередь реализована с ошибкой (`broken queue`) — см. [spatial-and-channels.md](spatial-and-channels.md#потоковое-аудио-audiochannelstreamplay-musicstream)).
- Возвращает `true` в unsynced (не проверяет существование файла/успешность запуска — ошибки только в логе).
- Документация движка упоминает «Multiple sound streams may be played at once» (комментарий), но `LuaUnsyncedCtrl::PlaySoundStream` всегда использует один канал `BGMusic` и один `curStreamSrc`; одновременно играет один поток, остальные — в очереди (`PARTIAL`: фактически один активный поток).

### Остальные функции потока

- `Spring.StopSoundStream()` → `Channels::BGMusic->StreamStop()` (останавливает текущий источник и очищает `curStream`); `nil`.
- `Spring.PauseSoundStream()` → `Channels::BGMusic->StreamPause()` (пауза/продолжить); `nil`.
- `Spring.SetSoundStreamVolume(volume)` → `Channels::BGMusic->SetVolume(volume)`; `nil`. Влияет на все звуки канала `BGMusic` (и активный стрим через `UpdateVolume`, см. нюанс с начальным `AL_GAIN` в [spatial-and-channels.md](spatial-and-channels.md#потоковое-аудио-audiochannelstreamplay-musicstream)).
- `Spring.GetSoundStreamTime()` → `playTime, totalTime` (секунды, числа с плавающей точкой; `playTime = StreamGetPlayTime()`, `totalTime = StreamGetTime()`); если потока нет — оба `0`.

## EFX: `SetSoundEffectParams` / `GetSoundEffectParams`

### `Spring.SetSoundEffectParams(presetOrTable)`

- На headless/`NO_SOUND` или если `!efx.Supported()` — сразу `return 0` (no-op).
- Если аргумент — строка: `efx.SetPreset(name, false)` (с немедленным `CommitEffects()`); если имя не найдено в `eaxPresets` — молча ничего не меняет.
- Если аргумент — таблица:
  1. Ключ `preset` (строка): `efx.SetPreset(name, false, false)` — загружает пресет **без** коммита; неизвестное имя игнорируется (остаются предыдущие свойства).
  2. Ключ `passfilter` (таблица): для каждой пары `key = value`, где `key` — строка, значение — число, ключ есть в `nameToALFilterParam` (`gainlf`, `gainhf`) и тип параметра `FLOAT`: `filter_props_f[param] = value`. Остальные ключи/значения игнорируются.
  3. Ключ `reverb` (таблица): для каждого `key = value`, `key` из `nameToALParam` (список см. [spatial-and-channels.md](spatial-and-channels.md#параметры-efx-имена-для-lua)):
     - если значение — таблица: для `VECTOR`-параметра (`reflectionspan`, `latereverbpan`) читаются 3 числа (`ParseFloatArray >= 3`);
     - если число: для `FLOAT`;
     - если boolean: для `BOOL`.
     Типы не совпадают — значение игнорируется.
  4. В конце `efx.CommitEffects()` — применяет всё глобально ко всем 3D-источникам.
- Если аргумент не строка и не таблица — `luaL_error("Incorrect arguments to SetSoundEffectParams()")`.
- Возврат — `0` (`nil`).

### `Spring.GetSoundEffectParams()`

- Если headless/`NO_SOUND` или `!efx.Supported()` — возвращает `nil` (0 значений).
- Иначе таблица `{ passfilter = { [name] = number, ... }, reverb = { [name] = number|boolean|{x,y,z}, ... } }`, где имена — из `nameToALFilterParam`/`alParamToName` (обратное отображение).
- Возвращаются текущие `efx.sfxProperties`, т.е. после `mapinfo.sound.preset`, `snd_eaxpreset`, `SetSoundEffectParams`.

### `Spring.GetSoundDevices()`

- Возвращает массив `{ { name = <string> }, ... }`.
- При `UseSDLAudio = true` и активном SDL-выводе — имена устройств из `SDL_GetAudioDeviceName`; иначе — из OpenAL (`ALC_ENUMERATE_ALL_EXT`/`ALC_ENUMERATION_EXT`, строка через `\0`).
- Используется для выбора значения `snd_device`.

## Synced-контекст и передача событий

Точная картина в pinned commit (`VERIFIED_SOURCE` по коду):

- `LuaHandleSynced` подключает `LuaUnsyncedCtrl` **и** к synced-, и к unsynced-обработчикам; `LuaUnsyncedRead` — только к unsynced.
- Функции `LuaUnsyncedCtrl`, возвращающие `boolean` (`LoadSoundDef`, `PlaySoundFile`, `StopSoundByFilename`, `PlaySoundStream`, `PreloadSoundItem`), в synced-контексте возвращают `false`, **но побочный эффект не отменяется**: `PlaySoundFile` вызывает `PlaySample` до проверки, `LoadSoundDef` вызывает `LoadSoundDefs`, `StopSoundByFilename` вызывает `StopSoundItem`, `LoadSoundDef`/`PreloadSoundItem` меняют состояние звука.
- `StopSoundStream`, `PauseSoundStream`, `SetSoundStreamVolume`, `SetSoundEffectParams` не проверяют `GetHandleSynced` и выполняют действие.
- `GetSoundDevices`, `GetSoundStreamTime`, `GetSoundEffectParams` в synced-обработчике не зарегистрированы — там они отсутствуют (`nil` / ошибка вызова).
- Штатный способ запустить звук по синхронизированному событию — глобальная `SendToUnsynced(...)` (или `Spring.SendLuaUIMsg`/`Spring.SendLuaMenuMsg`) в unsynced-гаджет/виджет, где вызывается `PlaySoundFile`.
- `MoveCtrlNotify` и другие call-in'ы к звуку отношения не имеют; специальных звуковых call-in'ов в движке нет (`UNSUPPORTED` для событий «звук доиграл» — отслеживайте по времени/`GetSoundStreamTime` только для потока).

## Ограничения Lua API

- Нет функции чтения/изменения громкости отдельных каналов, кроме `SetSoundStreamVolume` (только `BGMusic`) и конфига `snd_vol*`; нет `GetChannelVolume`, нет управления паузой/остановкой отдельных 3D-источников, кроме `StopSoundByFilename` (по имени `SoundItem`/файла, все экземпляры).
- Нет Lua API для позиционного EFX (один глобальный эффект) и для создания `SoundItem` в рантайме (только через `LoadSoundDef`/перезагрузку `sounds.lua`).
- Нет Lua API для изменения `looptime`, `maxconcurrent`, `maxdist` конкретного `SoundItem` после загрузки (кроме перезагрузки определения с тем же именем — но уже созданные ID/звуки остаются старыми; новые `GetSoundId` для того же имени вернут старый загруженный `soundMap` ID, см. порядок `FindLoadedSoundId` перед `FindSoundItemDef` в `GetSoundId` — `PARTIAL`/важно учитывать).
- Нет прямого Lua API для воспроизведения звука из synced-кода; используйте unsynced-канал.
- `GetSoundEffectParams` возвращает `nil` на headless/без EFX; проверяйте перед изменением.

## Пример кода

Примеры для всех функций (sounds.lua, UI/3D, поток, EFX, UnitDef/WeaponDef, synced→unsynced) собраны в [examples.md](examples.md). Краткий пример потока:

```lua
-- Запуск потока и отслеживание времени (unsynced)
Spring.PlaySoundStream("music/track1.ogg", 0.6, false)
function widget:Update(dt)
    local playTime, totalTime = Spring.GetSoundStreamTime()
    if totalTime > 0 and playTime >= totalTime - 0.05 then
        Spring.Echo("track finished")
    end
end
```

## Типичные ошибки

| Симптом | Причина | Как проверить и исправить |
|---|---|---|
| `PlaySoundFile` вернул `false` в unsynced | Имя/файл не найден (`GetSoundId == 0`) | Проверьте `infolog.txt` (`could not find sound`), путь/расширение/имя `SoundItem` |
| `PlaySoundFile` вернул `false` в synced | Функция возвращает `!GetHandleSynced(L)` | Вызывайте из unsynced-виджета/гаджета; из synced используйте `SendToUnsynced` |
| Из synced-гаджета звук всё равно проигрался, хотя вернулось `false` | Побочный эффект `PlaySample` выполняется до проверки synced | Не вызывайте звуковые функции напрямую из synced; используйте `SendToUnsynced` |
| `GetSoundEffectParams`/`GetSoundStreamTime` «nil» в synced | `LuaUnsyncedRead` не регистрируется в synced-обработчике | Вызывайте из unsynced-кода |
| Звук не играет, хотя `PlaySoundFile` = `true` | Лимиты канала/`emitsPerFrame`/`maxconcurrent`, `maxdist`, `volume <= 0`, канал выключен | Проверьте настройки и `SoundItem`; см. [spatial-and-channels.md](spatial-and-channels.md) |
| `StopSoundByFilename` вернул `false` | Звук ещё не был загружен (`GetSoundId` не вызывался) или неизвестный канал вызывает ошибку | Сначала воспроизведите/загрузите звук; проверьте имя канала |
| Канал передан не туда | Канал — последний аргумент после позиции/скорости: 3-й без позиции, 6-й с позицией, 9-й с позицией и скоростью | Сверьте сигнатуру `PlaySoundFile` выше |
| `StopSoundByFilename` остановил лишние звуки | Останавливаются все экземпляры с тем же `SoundItem`/файлом на выбранных каналах | Указывайте конкретный канал или уникальное имя |
| `StopSoundStream`/`PauseSoundStream`/`SetSoundStreamVolume` повлияли на другой виджет | Канал `BGMusic` общий, поток один | Координируйте управление музыкой между виджетами |
| `PlaySoundStream` = `true`, но тишина | Файл отсутствует или не OGG/MP3 | Смотрите `[MusicStream::Play] File doesn't exist`; проверьте формат |
| `SetSoundEffectParams` не действует | Headless/`NO_SOUND`, `!efx.Supported()`, неизвестный пресет/ключ/тип | Проверьте `GetSoundEffectParams() ~= nil`; используйте корректные имена/типы |
| `LoadSoundDef` вернул `false`, но определения загрузились | Побочный эффект выполняется, возврат гасится в synced | Вызывайте из unsynced; для перезагрузки используйте новое имя |

## Технические подробности

??? note "Внутреннее устройство движка (C++)"

    - **`PlaySoundFile` (`LuaUnsyncedCtrl.cpp#L824-L884`):** `GetSoundId`, `luaL_optfloat(volume=1.0)`, разбор `pos` при `args >= 5`, `speed` при `args >= 8`, `ParseSoundChannel` (последний индекс после троек; неизвестное → `General`), выбор `PlaySample(id, volume)` / `(id, pos, volume)` / `(id, pos, speed, volume)`, возврат `!GetHandleSynced`.
    - **`StopSoundByFilename` (`#L887-L905`):** `ParseSoundChannel(L, 2)`; неизвестный не-nil канал → `luaL_error`; `sound->StopSoundItem` (`Sound.cpp#L297-L312`) ищет `FindLoadedSoundId` и останавливает `SoundSource` с совпадающим `curPlayingItem.id`/`asyncPlayItem.id` (`SoundSource.cpp#L203-L220`); возврат `stopped && !synced`.
    - **`LoadSoundDef` (`#L777-L792`):** `LuaParser(file, SPRING_VFS_ZIP_FIRST, ...)`, `sound->LoadSoundDefs`, `retval && !synced`.
    - **`PreloadSoundItem` (`#L4926-L4939`):** `sound->PreloadSoundItem` (`Sound.cpp#L179-L187`: `preloadSet.insert`), `retval && !synced`; обработка до 4 имён за тик (`Sound.cpp#L874-L882`).
    - **Поток (`#L908-L966`):** `PlaySoundStream` → `BGMusic->StreamPlay` (`AudioChannel.cpp#L172-L198`), возврат `!synced`; `Stop/Pause/SetVolume` → `StreamStop`/`StreamPause`/`SetVolume`; `GetSoundStreamTime` (`LuaUnsyncedRead.cpp#L3706-L3717`, `StreamGetPlayTime`/`StreamGetTime`).
    - **EFX (`LuaUnsyncedCtrl.cpp#L969-L1073`, `LuaUnsyncedRead.cpp#L3720-L3802`):** проверка `HEADLESS`/`NO_SOUND`/`efx.Supported()`; строка → `SetPreset`; таблица → `preset` без коммита, `passfilter` (`nameToALFilterParam`, `FLOAT`), `reverb` (`nameToALParam`, vector/float/bool), `CommitEffects()`; `GetSoundEffectParams` возвращает `passfilter`/`reverb` из `efx.sfxProperties`; `GetSoundDevices` (`LuaUnsyncedRead.cpp#L3686-L3704`, SDL/OpenAL).
    - **Synced/unsynced:** `LuaHandleSynced.cpp#L128-L140` (unsynced: SyncedRead + UnsyncedCtrl + UnsyncedRead), `#L500-L512` (synced: UnsyncedCtrl + SyncedCtrl + SyncedRead, без UnsyncedRead); проверки `GetHandleSynced` в функциях `LuaUnsyncedCtrl`.

??? info "Источники и проверка достоверности"

    Исходники pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`: `rts/Lua/LuaUnsyncedCtrl.cpp`, `LuaUnsyncedRead.cpp`, `LuaHandleSynced.cpp`, `rts/System/Sound/OpenAL/*`, `rts/Sim/Units/Scripts/UnitScript.cpp`; ссылки на строки — в C++-блоке выше.

    Статус: сигнатуры, разбор аргументов и контексты — `VERIFIED_SOURCE`; примеры и оговорка о фактическом одном активном потоке — `PARTIAL`.

    Полный перечень исходников pinned commit (ссылки из прежней версии страницы):

    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L4926-L4939`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4926-L4939)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L777-L792`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L777-L792)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L794-L822`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L794-L822)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L824-L884`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L824-L884)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L863-L867`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L863-L867)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L887-L905`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L887-L905)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L908-L929`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L908-L929)
    - [`rts/Lua/LuaUnsyncedCtrl.cpp#L969-L1073`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L969-L1073)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L3686-L3704`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3686-L3704)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L3706-L3717`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3706-L3717)
    - [`rts/Lua/LuaUnsyncedRead.cpp#L3720-L3802`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3720-L3802)
    - [`rts/System/Sound/OpenAL/AudioChannel.cpp#L136-L154`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L136-L154)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L1172-L1199`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1172-L1199)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L179-L187`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L179-L187)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L221-L250`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L221-L250)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L297-L312`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L297-L312)
    - [`rts/System/Sound/OpenAL/Sound.cpp#L874-L882`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L874-L882)
    - [`rts/System/Sound/OpenAL/SoundSource.cpp#L203-L220`](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L203-L220)

## Связанные материалы

- [audio/index.md](index.md) — обзор звука и конфигурация.
- [sounddefs.md](sounddefs.md) — `sounds.lua`/`SoundItem`.
- [formats.md](formats.md) — форматы и потоки.
- [spatial-and-channels.md](spatial-and-channels.md) — каналы, приоритеты, 3D, EFX.
- [examples.md](examples.md) — готовые примеры.

## Следующий шаг

[Примеры: звук →](examples.md)
