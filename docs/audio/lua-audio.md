# Lua API звука (`LuaUnsyncedCtrl` / `LuaUnsyncedRead`)

Источники: `rts/Lua/LuaUnsyncedCtrl.cpp`, `LuaUnsyncedRead.cpp`, `LuaHandleSynced.cpp`, `rts/System/Sound/OpenAL/*`, `rts/Sim/Units/Scripts/UnitScript.cpp`; pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Все функции звука находятся в **unsynced** control/read (доступны виджетам, unsynced-гаджетам, меню/UI Lua), а не в synced-гаджетах. `VERIFIED_SOURCE`.

## Обзор функций

| Функция | Контекст | Возврат | Кратко |
|---|---|---|---|
| `Spring.LoadSoundDef(file)` | unsynced ctrl | `boolean` | Загрузить дополнительный `sounds.lua`-подобный файл |
| `Spring.PlaySoundFile(soundfile [, volume [, x,y,z [, vx,vy,vz] [, channel]]])` | unsynced ctrl | `boolean` | Проиграть `SoundItem`/файл (2D или 3D) |
| `Spring.StopSoundByFilename(soundfile [, channel])` | unsynced ctrl | `boolean` | Остановить все экземпляры звука |
| `Spring.PlaySoundStream(file [, volume [, enqueue]])` | unsynced ctrl | `boolean` | Запустить OGG/MP3-поток на `BGMusic` |
| `Spring.StopSoundStream()` | unsynced ctrl | `nil` | Остановить поток |
| `Spring.PauseSoundStream()` | unsynced ctrl | `nil` | Пауза/продолжить поток |
| `Spring.SetSoundStreamVolume(volume)` | unsynced ctrl | `nil` | Изменить громкость канала `BGMusic` |
| `Spring.PreloadSoundItem(name)` | unsynced ctrl | `boolean` | Поставить имя в очередь предзагрузки |
| `Spring.SetSoundEffectParams(presetOrTable)` | unsynced ctrl | `nil` | Установить EFX-пресет/параметры |
| `Spring.GetSoundDevices()` | unsynced read | `{ {name=string}, ... }` | Список устройств вывода |
| `Spring.GetSoundStreamTime()` | unsynced read | `playTime, totalTime` | Время потока (сек) |
| `Spring.GetSoundEffectParams()` | unsynced read | `table?` | Текущие EFX-параметры или `nil` |

## `Spring.PlaySoundFile`

Сигнатура (по коду): `PlaySoundFile(soundfile [, volume=1.0 [, posX, posY, posZ [, velX, velY, velZ] [, channel]]])` ([LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L824-L884)).

Разбор аргументов:

1. `soundID = sound->GetSoundId(soundfile)`. Если `0` (не найдено/не загрузилось) → `return false` (звук не играет).
   - `soundfile` может быть именем из `SoundItems` (в т.ч. с `preload`) или путём к файлу WAV/OGG/MP3 (VFS `SPRING_VFS_RAW_FIRST`). Поиск имени: `soundMap`/`soundItemDefsMap` точно, затем в нижнем регистре; если не найдено — как путь к файлу ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L221-L250)).
2. `volume = luaL_optfloat(L, 2, 1.0f)`.
3. Позиция: если `args >= 5` и аргументы 3,4,5 — числа, читается `pos = (x,y,z)`, `index = 6`.
4. Скорость: если после позиции `args >= 8` и аргументы 6,7,8 — числа, читается `speed = (vx,vy,vz)`, `index = 9`.
5. Канал: `ParseSoundChannel` по аргументу `index` (последний после позиции/скорости). Допустимые строки (lowercase): `"general"`, `"battle"`, `"sfx"` (=battle), `"unitreply"`, `"voice"` (=unitreply), `"userinterface"`, `"ui"`. Если аргумент не nil и не распознан — **не ошибка**, используется `General`. `nil`/отсутствие → `General` ([LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L794-L822), [LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L863-L867)).
   - Важно: из-за разбора «последний аргумент после троек» канал без позиции — это **3-й аргумент**: `PlaySoundFile("click", 1.0, "ui")`; с позицией без скорости — 6-й: `PlaySoundFile("hit", 1.0, x, y, z, "battle")`; с позицией и скоростью — 9-й: `PlaySoundFile("shot", 1.0, x, y, z, vx, vy, vz, "battle")`.
6. Вызов:
   - `index < 6` (нет позиции) → `channel->PlaySample(soundID, volume)` — 2D-звук (relative, без 3D/доплера, `maxdist` игнорируется);
   - `index >= 9` (есть позиция и скорость) → `channel->PlaySample(soundID, pos, speed, volume)` — 3D с доплером;
   - иначе (есть позиция, нет скорости) → `channel->PlaySample(soundID, pos, volume)` — 3D, скорость `ZeroVector` ([AudioChannel.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/AudioChannel.cpp#L136-L154)).
7. Возврат: `!CLuaHandle::GetHandleSynced(L)` — в unsynced `true`, если `soundID != 0` (даже если звук потом отброшен лимитами); в synced-контексте всегда `false`, при этом вызов `PlaySample` в коде выполняется **до** возврата (но сама функция зарегистрирована в `LuaUnsyncedCtrl`).

Ошибки/нюансы:
- Если `soundID == 0`, возвращается `false` и игра не начинается (например, файл не найден — в логе `[Sound::GetSoundId] could not find sound "<name>"`).
- `volume <= 0` → звук не играет (`FindSourceAndPlay` возвращает).
- Если канал `!enabled`, эмиссии/источники исчерпаны, `maxdist` превышен (для 3D), `maxconcurrent` исчерпан — звук отбрасывается, но `PlaySoundFile` всё равно возвращает `true`.
- Для 2D-звука из `SoundItems` с `in3d=true` он всё равно играется как `relative` (центр), т.к. `PlaySample(id, volume)` вызывает `FindSourceAndPlay(..., relative=true)`.

## `Spring.StopSoundByFilename`

`StopSoundByFilename(soundfile [, channel])` ([LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L887-L905))

- `channel` — необязательный; если передан и не `nil`, но не распознан `ParseSoundChannel` → `luaL_error("unknown sound channel")`. Если `nil`/не передан — ищет по всем каналам.
- `sound->StopSoundItem(name, channel)`: `FindLoadedSoundId(name)` (точно, затем lowercase). Если звук ещё не был загружен в `soundMap` (например, есть только определение в `soundItemsDefsMap`, но `GetSoundId` не вызывался) — вернёт `false` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L297-L312)).
- Перебирает все `CSoundSource` и останавливает те, у которых `curPlayingItem.id == itemID` или `asyncPlayItem.id == itemID` (с учётом канала); возвращает `true`, если что-то остановлено ([SoundSource.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/SoundSource.cpp#L203-L220)).
- Возврат `stopped && !synced`.
- Останавливает **все** экземпляры данного `SoundItem`/файла (включая запущенные из UnitDef/оружия, если совпал `SoundItem`).

## `Spring.LoadSoundDef`

`LoadSoundDef(file)` → `boolean` ([LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L777-L792))

- Парсер: `LuaParser(file, SPRING_VFS_ZIP_FIRST, SPRING_VFS_ZIP_FIRST)`; `sound->LoadSoundDefs(&parser)` (см. [sounddefs.md](sounddefs.md)).
- `retval` — `true`, если файл разобран и `SoundItems` найдена. Возвращает `retval && !GetHandleSynced(L)`.
- Загружает/перезаписывает определения по именам; не очищает старые; буферы загружаются лениво (кроме `preload`). Полезно для виджетов/UI, но **не** для synced-гаджетов (недоступна в synced-контексте как функция `LuaUnsyncedCtrl`).
- Пример: `local ok = Spring.LoadSoundDef("LuaUI/sounds/custom.lua")`.

## Предзагрузка: `Spring.PreloadSoundItem`

`PreloadSoundItem(name)` → `boolean` ([LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L4926-L4939), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L179-L187))

- Вставляет `name` в `preloadSet`; `true`, если имя добавлено впервые (и не synced). Если имя уже в очереди/загружено — `false` (для уже загруженного имени `preloadSet.insert` вернёт `false`, т.к. `GetSoundId` удаляет имя из `preloadSet`).
- Звуковой поток в `CSound::Update()` забирает до 4 имён из `preloadSet` за тик (~30 Гц) и вызывает `GetSoundId`, загружая буфер и создавая `SoundItem` ([Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L874-L882)).
- Не блокирует вызывающий поток; можно использовать для устранения первого лага при `PlaySoundFile`.

## Потоковое аудио

### `Spring.PlaySoundStream(oggfile [, volume=1.0 [, enqueue=false]])`

- Вызывает `Channels::BGMusic->StreamPlay(file, volume, enqueue)` ([LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L908-L929)).
- Формат: OGG или MP3 (см. [formats.md](formats.md#потоковое-воспроизведение-musicstream)); WAV — нет.
- `enqueue=true`: если поток уже играет, файл ставится в очередь (до 10; в коде отмечено, что очередь реализована с ошибкой (`broken queue`) — см. [spatial-and-channels.md](spatial-and-channels.md#потоковое-аудио-audiochannelstreamplay-musicstream)).
- Возвращает `true` в unsynced (не проверяет существование файла/успешность запуска — ошибки только в логе).
- Документация движка упоминает «Multiple sound streams may be played at once» (комментарий), но `LuaUnsyncedCtrl::PlaySoundStream` всегда использует один канал `BGMusic` и один `curStreamSrc`; одновременно играет один поток, остальные — в очереди (`PARTIAL`: фактически один активный поток).

### Остальные функции потока

- `Spring.StopSoundStream()` → `Channels::BGMusic->StreamStop()` (останавливает текущий источник и очищает `curStream`); nil.
- `Spring.PauseSoundStream()` → `Channels::BGMusic->StreamPause()` (пауза/продолжить); nil.
- `Spring.SetSoundStreamVolume(volume)` → `Channels::BGMusic->SetVolume(volume)`; nil. Влияет на все звуки канала `BGMusic` (и активный стрим через `UpdateVolume`, см. нюанс с начальным `AL_GAIN` в [spatial-and-channels.md](spatial-and-channels.md#потоковое-аудио-audiochannelstreamplay-musicstream)).
- `Spring.GetSoundStreamTime()` → `playTime, totalTime` (секунды, числа с плавающей точкой; `playTime = StreamGetPlayTime()`, `totalTime = StreamGetTime()`); если потока нет — оба `0` ([LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3706-L3717)).

## EFX: `SetSoundEffectParams` / `GetSoundEffectParams`

### `Spring.SetSoundEffectParams(presetOrTable)`

([LuaUnsyncedCtrl.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L969-L1073))

- На headless/`NO_SOUND` или если `!efx.Supported()` — сразу `return 0` (no-op).
- Если аргумент — строка: `efx.SetPreset(name, false)` (с немедленным `CommitEffects()`); если имя не найдено в `eaxPresets` — молча ничего не меняет.
- Если аргумент — таблица:
  1. Ключ `preset` (строка): `efx.SetPreset(name, false, false)` — загружает пресет **без** коммита; неизвестное имя игнорируется (остаются предыдущие свойства).
  2. Ключ `passfilter` (таблица): для каждой пары `key=value`, где `key` — строка, значение — число, ключ есть в `nameToALFilterParam` (`gainlf`, `gainhf`) и тип параметра `FLOAT`: `filter_props_f[param] = value`. Остальные ключи/значения игнорируются.
  3. Ключ `reverb` (таблица): для каждого `key=value`, `key` из `nameToALParam` (список см. [spatial-and-channels.md](spatial-and-channels.md#параметры-efx-имена-для-lua)):
     - если значение — таблица: для `VECTOR`-параметра (`reflectionspan`, `latereverbpan`) читаются 3 числа (`ParseFloatArray >= 3`);
     - если число: для `FLOAT`;
     - если boolean: для `BOOL`.
     Типы не совпадают — значение игнорируется.
  4. В конце `efx.CommitEffects()` — применяет всё глобально ко всем 3D-источникам.
- Если аргумент не строка и не таблица — `luaL_error("Incorrect arguments to SetSoundEffectParams()")`.
- Возврат — `0` (nil).

### `Spring.GetSoundEffectParams()`

([LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3720-L3802))

- Если headless/`NO_SOUND` или `!efx.Supported()` — возвращает `nil` (0 значений).
- Иначе таблица `{ passfilter = { [name]=number, ... }, reverb = { [name]=number|boolean|{x,y,z}, ... } }`, где имена — из `nameToALFilterParam`/`alParamToName` (обратное отображение).
- Возвращаются текущие `efx.sfxProperties`, т.е. после `mapinfo.sound.preset`, `snd_eaxpreset`, `SetSoundEffectParams`.

### `Spring.GetSoundDevices()`

([LuaUnsyncedRead.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3686-L3704), [Sound.cpp](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Sound/OpenAL/Sound.cpp#L1172-L1199))

- Возвращает массив `{ { name = <string> }, ... }`.
- При `UseSDLAudio=true` и активном SDL-выводе — имена устройств из `SDL_GetAudioDeviceName`; иначе — из OpenAL (`ALC_ENUMERATE_ALL_EXT`/`ALC_ENUMERATION_EXT`, строка через `\0`).
- Используется для выбора значения `snd_device`.

## Synced-контекст и передача событий

- Все перечисленные функции — из `LuaUnsyncedCtrl`/`LuaUnsyncedRead`; в synced-гаджетах они не зарегистрированы (попытка вызова даст ошибку «not available in synced context»). Для запуска звука по синхронизированному событию используйте `Spring.SendToUnsynced(...)` (или `Spring.SendLuaUIMsg`/`SendLuaMenuMsg`) и обрабатывайте в unsynced-гаджете/виджете, либо `Script.CreateScream`/`Spring.PlaySoundFile` из unsynced-кода.
- `SoundDef`, `PlaySoundFile`, `StopSoundByFilename`, `PreloadSoundItem` дополнительно возвращают `false` при `CLuaHandle::GetHandleSynced(L)` (защита на случай вызова из synced-контекста, если функция всё же доступна).
- `Spring.PlaySoundStream` в synced возвращает `false`, но код `LuaUnsyncedCtrl` не проверяет `synced` до вызова `StreamPlay` — потенциальный побочный эффект при прямом вызове из synced (`PARTIAL`; штатно функция недоступна synced-гаджетам).
- `MoveCtrlNotify` и другие call-in'ы к звуку отношения не имеют; специальных звуковых call-in'ов в движке нет (`UNSUPPORTED` для событий «звук доиграл» — отслеживайте по времени/`GetSoundStreamTime` только для потока).

## Ограничения Lua API

- Нет функции чтения/изменения громкости отдельных каналов, кроме `SetSoundStreamVolume` (только `BGMusic`) и конфига `snd_vol*`; нет `GetChannelVolume`, нет управления паузой/остановкой отдельных 3D-источников, кроме `StopSoundByFilename` (по имени `SoundItem`/файла, все экземпляры).
- Нет Lua API для позиционного EFX (один глобальный эффект) и для создания `SoundItem` в рантайме (только через `LoadSoundDef`/перезагрузку `sounds.lua`).
- Нет Lua API для изменения `looptime`, `maxconcurrent`, `maxdist` конкретного `SoundItem` после загрузки (кроме перезагрузки определения с тем же именем — но уже созданные ID/звуки остаются старыми; новые `GetSoundId` для того же имени вернут старый загруженный `soundMap` ID, см. порядок `FindLoadedSoundId` перед `FindSoundItemDef` в `GetSoundId` — `PARTIAL`/важно учитывать!).
- Нет прямого Lua API для воспроизведения звука из synced-кода; используйте unsynced-канал.
