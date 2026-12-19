# Сетевой протокол и сообщения

Страница описывает сетевой протокол Recoil Engine `2026.11.11`: два уровня пакетов (прикладное сообщение → chunk → UDP Packet), формат каждого уровня, таблицу `NETMSG_*` и ограничения на размеры/длины. Она нужна разработчику движка или инструментов, который разбирает трафик, добавляет сообщение или диагностирует ошибки разбора. Все факты ниже проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`.

## 1. Два уровня пакетов

```text
прикладной поток
  RawPacket (PackPacket): [id:uint8][payload ...]       ← NETMSG_*, ручная сериализация
        │
        ▼  UDPConnection::Flush(): нарезка на chunks ≤ 254 байт
  Chunk: [chunkNumber:int32][chunkSize:uint8][data...]   ← 5 байт заголовка
        │
        ▼  UDPConnection::SendIfNecessary(): сборка Packet ≤ MTU
  Packet: [lastContinuous:int32][nakType:int8][checksum:uint8]
          [naks...][chunk...]                            ← 6 байт заголовка + chunks
        │
        ▼  UDP socket (asio)
```

| Уровень | Детали | Источник | Статус |
|---|---|---|---|
| Прикладное сообщение | Первый байт — `NETMSG_*`; длина определяется `ProtocolDef` (фиксированная, 1-байтовый или 2-байтовый размер). `RawPacket` — это же `PackPacket` | [RawPacket.h:100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/RawPacket.h#L100), [ProtocolDef.cpp:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/ProtocolDef.cpp#L30) | `VERIFIED_SOURCE` |
| Размер сообщения `messageSize` | Включает сам байт `command` и байты размера; строки передаются с завершающим `\0` | [NetMessageTypes.h:7](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetMessageTypes.h#L7), [UnpackPacket.h:56](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UnpackPacket.h#L56) | `VERIFIED_SOURCE` |
| Chunk | `int32 chunkNumber`, `uint8 chunkSize`, данные; `Chunk::maxSize=254`, `headerSize=5`; `Chunk` не может быть больше 254 байт | [UDPConnection.h:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L30), [UDPConnection.cpp:835](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L835) | `VERIFIED_SOURCE` |
| Packet | `int32 lastContinuous`, `int8 nakType`, `uint8 checksum`; при `nakType>0` далее `nakType` байт NAK, затем chunks. `Packet::headerSize=6` | [UDPConnection.h:42](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L42), [UDPConnection.cpp:155](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L155) | `VERIFIED_SOURCE` |
| Контроль целостности | 8-битная CRC (`CRC` из `System/CRC.h`) по полям Packet; при несовпадении пакет отбрасывается с логом `discarding incoming corrupted packet` | [UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524) | `VERIFIED_SOURCE` |
| Фрагментация прикладного сообщения | Сырые данные сообщения режутся на chunks по `maxChunkSize=254`; если сообщение не влезает в chunk, остаток кладётся в следующий `RawPacket` в `outgoingData`. Несколько chunks собираются в один UDP Packet до `mtu` | [UDPConnection.cpp:696](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L696), [UDPConnection.cpp:846](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L846) | `VERIFIED_SOURCE` |
| Сборка прикладных сообщений | После упорядочивания chunks в `waitBuffer` сканируются сообщения через `ProtocolDef::PacketLength`; при нехватке байт остаток сохраняется в `fragmentBuffer`, при невалидном ID/длине пропускается один байт | [UDPConnection.cpp:524](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L524) | `VERIFIED_SOURCE` |
| Порядок байт | В `BaseNetProtocol` и `RawPacket`/`UnpackPacket` используется `memcpy` без преобразования endianness; `swab()` применяется только в демо-заголовках/статистике | [BaseNetProtocol.cpp:21](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L21), [demofile.h:75](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h#L75) | `VERIFIED_SOURCE` |
| Версия протокола | `NETWORK_VERSION = atoi(SpringVersion::GetMajor())`; major-часть версии движка — номер версии сети. Для релиза `2026.11.11` это `atoi("2026") = 2026` | [BaseNetProtocol.h:29](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.h#L29), [GameServer.cpp:1915](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1915) | `VERIFIED_SOURCE` |
| Проверка версии в handshake | Сравниваются `NETWORK_VERSION` (uint16) и строка полной sync-версии первого клиента; несовпадение → отказ подключения | [GameServer.cpp:1915](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1915), [GameServer.cpp:2959](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L2959) | `VERIFIED_SOURCE` |

### 1.1 Как `ProtocolDef` отличает варианты длины

`CBaseNetProtocol` в конструкторе регистрирует каждый `NETMSG_*`:

- `length > 0` — фиксированная длина в байтах (например `NETMSG_NEWFRAME = 1`, `NETMSG_KEYFRAME = 5`);
- `length == -1` — второй байт (`uint8`) задаёт полный размер сообщения (например `NETMSG_MAPDRAW`);
- `length == -2` — байты 1..2 (`uint16`) задают полный размер сообщения (например `NETMSG_QUIT`, `NETMSG_COMMAND`, `NETMSG_SELECT`, `NETMSG_GAMEDATA`).

([BaseNetProtocol.cpp:615](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L615),
[ProtocolDef.cpp:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/ProtocolDef.cpp#L30) — `VERIFIED_SOURCE`.)

Важно: комментарии в `NetMessageTypes.h` местами **устарели** относительно фактического кода сериализации. Например:
`NETMSG_GAMEDATA` в комментарии описан как «setupText/script/map/checksums/seed», а фактически `GameData::Pack()`
пишет `uint16 packetSize, uint16 compressedSize, compressed[zlib], mapChecksum[64], modChecksum[64], uint32 seed`;
`NETMSG_CREATE_NEWPLAYER` в комментарии имеет `uint8 messageSize`, а `ProtocolDef` регистрирует его как `-2`
(`uint16` размер). Проверяйте `BaseNetProtocol.cpp` и `GameData.cpp`, а не только комментарии
([GameData.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L70),
[GameServer.cpp:512](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L512) — `VERIFIED_SOURCE`).

## 2. `NETMSG_*` — таблица сообщений

Направления: `C→S` — клиент → сервер, `S→C` — сервер → клиент(ам), `S↔C` — в обе стороны.
«Ретрансляция» означает, что сервер проверяет `playerNum` и вызывает `Broadcast(packet)` без изменения содержимого.

| ID | Сообщение | Направление | Полезная нагрузка (после байта ID) | Назначение / обработка | Источник |
|---:|---|---|---|---|---|
| 1 | `NETMSG_KEYFRAME` | S→C; C→S (эхо) | `int32 frameNum` | Сервер шлёт каждый 16-й кадр; клиент проверяет `frameNum == gs->frameNum + 1` и отправляет эхо; сервер использует для `lastFrameResponse` | [NetMessageTypes.h:25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetMessageTypes.h#L25), [NetCommands.cpp:593](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L593) |
| 2 | `NETMSG_NEWFRAME` | S→C | нет данных | Запускает очередной `CGame::SimFrame()` и служит измерением ping/очереди | [NetCommands.cpp:607](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L607) |
| 3 | `NETMSG_QUIT` | S→C, C→S | `uint16 msgSize`, `string reason` | Сервер отклоняет подключение/завершает игру; клиент при выходе тоже шлёт `QUIT` | [BaseNetProtocol.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L34), [NetCommands.cpp:318](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L318) |
| 4 | `NETMSG_STARTPLAYING` | S→C (и локальный хост→S) | `uint32 countdownMs` | Countdown до старта или `0` = старт сейчас; на клиенте `StartCountdown()` / `StartPlaying()` | [NetCommands.cpp:351](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L351) |
| 5 | `NETMSG_SETPLAYERNUM` | S→C | `uint8 playerNum` | Назначает локальный `gu->myPlayerNum`; после этого клиент шлёт `CLIENTDATA` и создаёт `CLoadScreen` | [PreGame.cpp:453](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L453) |
| 6 | `NETMSG_PLAYERNAME` | C→S (и S→C broadcast) | `uint8 playerNum`, `string name` (header `-1`: 1 байт размера) | Клиент сообщает имя после загрузки; сервер помечает участника `INGAME`, рассылает имя остальным | [GameServer.cpp:1144](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1144) |
| 7 | `NETMSG_CHAT` | C→S, S→C (ретра) | `uint8 from`, `uint8 dest`, `string message`; `dest`: 252 allies, 253 spectators, 254 everyone, иначе playerID; max msg 127 байт | Чат; сервер проверяет `from == отправитель`, mute-флаги, рассылает; клиент фильтрует по destination/spectator | [ChatMessage.h:20](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ChatMessage.h#L20), [GameServer.cpp:1176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1176) |
| 8 | `NETMSG_RANDSEED` | S→C | `uint32 randSeed` | Инициализирует синхронизированный `gsRNG` | [NetCommands.cpp:534](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L534) |
| 9 | `NETMSG_GAMEID` | S→C | 16 байт `gameID` | Уникальный идентификатор партии; также пишется в демо; вызывает `GameID` call-in | [NetCommands.cpp:540](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L540) |
| 10 | `NETMSG_PATH_CHECKSUM` | C→S, S→C (ретра) | `uint8 playerNum`, `uint32 checksum` | Сверка контрольной суммы path-кэша; при расхождении предупреждение и `RemoveCacheFiles()` | [GameServer.cpp:1166](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1166), [NetCommands.cpp:559](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L559) |
| 11 | `NETMSG_COMMAND` | C→S, S→C (ретра) | `uint16 size`, `uint8 playerNum`, `int32 cmdID`, `int32 timeout`, `uint8 options`, `uint32 numParams`, `float params[numParams]` | Приказ выбранным юнитам; сервер проверяет `playerNum` и ретранслирует; клиент вызывает `selectedUnitsHandler.NetOrder` | [BaseNetProtocol.cpp:118](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L118), [NetCommands.cpp:679](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L679) |
| 12 | `NETMSG_SELECT` | C→S, S→C (ретра) | `uint16 size`, `uint8 playerNum`, `int16 unitIDs[...]` | Текущее выделение игрока (`netSelected`); размер вычисляется из `packetSize`; клиент валидирует ID и права | [NetCommands.cpp:715](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L715) |
| 13 | `NETMSG_PAUSE` | C→S, S→C (ретра) | `uint8 playerNum`, `uint8 bPaused` | Пауза; сервер проверяет `gamePausable || isLocal`, spectator не может ставить паузу; `bPaused=0` сбрасывает `syncErrorFrame` | [GameServer.cpp:1100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1100) |
| 14 | `NETMSG_AICOMMAND` | C→S, S→C (ретра) | `uint16 size`, `playerNum`, `aiInstID`, `aiTeamID`, `int16 unitID`, `int32 cmdID`, `int32 timeout`, `uint8 options`, `uint32 numParams`, `float params[]` | Команда AI-юниту/через LuaUnsyncedCtrl; сервер валидирует AI/team | [BaseNetProtocol.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L140) |
| 15 | `NETMSG_AICOMMANDS` | C→S, S→C (ретра) | `uint16 size`, `playerNum`, `aiID`, `pairwise`, `int32 sameCmdID`, `uint8 sameCmdOpt`, `uint16 sameCmdParamSize`, `int16 unitCount`, `unitIDs[]`, `int16 commandCount`, команды | Пакет массовых AI-команд (LuaUnsyncedCtrl `GiveOrderToUnit` и т.п.); `aiInstID` на клиенте должен быть `MAX_AIS` | [NetCommands.cpp:808](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L808) |
| 16 | `NETMSG_AISHARE` | C→S, S→C (ретра) | `uint16 size`, `playerNum`, `aiID`, `sourceTeam`, `destTeam`, `float metal`, `float energy`, `int16 unitIDs[]` | Передача ресурсов/юнитов от AI; клиент вызывает `AllowResourceTransfer`/`ChangeTeam` | [NetCommands.cpp:894](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L894) |
| 19 | `NETMSG_USER_SPEED` | C→S, S→C | `uint8 playerNum`, `float userSpeed` | Пользовательская скорость; сервер clamp'ит в `[minUserSpeed,maxUserSpeed]` | [GameServer.cpp:1123](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1123) |
| 20 | `NETMSG_INTERNAL_SPEED` | S→C | `float internalSpeed` | Фактическая скорость симуляции после lag protection | [NetCommands.cpp:403](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L403) |
| 21 | `NETMSG_CPU_USAGE` | C→S | `float cpuUsage` | Клиент раз в секунду посылает оценку загрузки CPU | [NetCommands.cpp:73](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L73) |
| 22 | `NETMSG_DIRECT_CONTROL` | C→S, S→C (ретра) | `uint8 playerNum` | Игрок берёт/отпускает юнит в FPS-контроль; spectator-запрос отклоняется сервером | [GameServer.cpp:1471](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1471) |
| 23 | `NETMSG_DC_UPDATE` | C→S, S→C (ретра) | `uint8 playerNum`, `uint8 status`, `int16 heading`, `int16 pitch` | Состояние FPS-контроллера | [NetCommands.cpp:1472](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1472) |
| 26 | `NETMSG_SHARE` | C→S, S→C (ретра) | `uint8 playerNum`, `uint8 shareTeam`, `uint8 bShareUnits`, `float shareMetal`, `float shareEnergy` | Передача ресурсов/юнитов союзнику; `AllowResourceTransfer` | [NetCommands.cpp:1041](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1041) |
| 27 | `NETMSG_SETSHARE` | C→S, S→C (ретра) | `uint8 playerNum`, `uint8 myTeam`, `float metalFraction`, `float energyFraction` | Установка доли ресурсов; `AllowResourceLevel` | [NetCommands.cpp:1109](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1109) |
| 29 | `NETMSG_PLAYERSTAT` | C→S, S→C (ретра) | `uint8 playerNum`, `PlayerStatistics stats` (фиксированный размер) | Статистика игрока; пишется в демо; сервер пересылает | [BaseNetProtocol.cpp:297](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L297) |
| 30 | `NETMSG_GAMEOVER` | C→S, S→C (ретра) | `uint8 msgSize`, `uint8 playerNum`, `uint8 winningAllyTeams[...]` | Победители; сервер уведомляет autohost и рассылает; клиент в игре игнорирует (вычисляет сам), но пакет важен для реплея | [GameServer.cpp:1829](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1829) |
| 31 | `NETMSG_MAPDRAW_OLD` | — | старый формат | Клиент логирует `Invalid network opcode` и игнорирует | [NetCommands.cpp:1147](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1147) |
| 32 | `NETMSG_MAPDRAW` | C→S, S→C (ретра) | `uint8 msgSize`, `uint8 playerNum`, `uint8 command` (`MAPDRAW_POINT/ERASE/LINE`), далее координаты `uint32 x/z` (и `label`/`fromLua` для point, `x1,z1,x2,z2,fromLua` для line) | Рисование на карте; сервер ограничивает частоту (≥50 мс между пакетами, >25 — drop) и проверяет `allowSpecDraw` | [BaseNetProtocol.cpp:325](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L325), [GameServer.cpp:1437](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1437) |
| 33 | `NETMSG_SYNCRESPONSE` | C→S; S→C (эхо для демо) | `uint8 playerNum`, `int32 frameNum`, `uint32 checksum` (фиксированные 10 байт) | Sync check; сервер сверяет checksum и эхо-рассылает каждые `syncResponseEchoInterval = GAME_SPEED*2` кадров | [GameServer.cpp:1383](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1383) |
| 35 | `NETMSG_SYSTEMMSG` | S→C (и C→S) | `uint16 msgSize`, `uint8 playerNum`, `string message` | Системное сообщение в чат/лог; сервер ретранслирует `SYSTEMMSG` от клиента после проверки `playerNum` | [BaseNetProtocol.cpp:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L386), [GameServer.cpp:1193](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1193) |
| 36 | `NETMSG_STARTPOS` | C→S, S→C | `uint8 playerNum`, `uint8 team`, `uint8 readyState`, `float x,y,z` | Выбор стартовой позиции (`StartPosType=2`); сервер проверяет принадлежность команды игроку | [GameServer.cpp:1210](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1210) |
| 38 | `NETMSG_PLAYERINFO` | S→C | `uint8 playerNum`, `float cpuUsage`, `int32 ping` | Периодическая (раз в 2 с) информация о загрузке/ping; ping в мс на сервере, клиент отображает | [GameServer.cpp:910](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L910) |
| 39 | `NETMSG_PLAYERLEFT` | S→C | `uint8 playerNum`, `uint8 bIntended` (0 timeout, 1 quit, 2 forced) | Уведомление о выходе/кике игрока | [NetCommands.cpp:336](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L336) |
| 41–45 | `NETMSG_SD_*` | S↔C | см. `SyncDebugger` | Только при `#ifdef SYNCDEBUG`: запросы/ответы checksum и блоков истории | [NetMessageTypes.h:58](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetMessageTypes.h#L58) |
| 46 | `NETMSG_GAMESTATE_DUMP` | S→C | `uint32 frameNum` | Запрос клиентам сдампить состояние для диагностики desync | [NetCommands.cpp:1582](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1582) |
| 49 | `NETMSG_LOGMSG` | C→S, S→C (ретра) | `uint16 packetSize`, `uint8 playerNum`, `uint8 level`, `string strData` | Лог-сообщение от клиента (макрос `CLIENT_NETLOG` в не-dedicated сборке) | [BaseNetProtocol.cpp:424](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L424), [NetCommands.cpp:969](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L969) |
| 50 | `NETMSG_LUAMSG` | C→S, S→C (ретра) | `uint16 packetSize`, `uint8 playerNum`, `uint16 script`, `uint8 mode`, `uint8 data[...]` | Межскриптовые сообщения (`SendLuaRulesMsg`, `SendLuaUIMsg` и т.д.); `CLuaHandle::HandleLuaMsg` | [NetCommands.cpp:1008](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1008), [LuaHandle.cpp:2517](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.cpp#L2517) |
| 51 | `NETMSG_TEAM` | C→S, S→C (ретра) | `uint8 playerNum`, `uint8 action`, `uint8 param1`, `uint8 param2` (5 байт всего) | `TEAMMSG_GIVEAWAY=1` (toTeam, fromTeam), `TEAMMSG_RESIGN=2`, `TEAMMSG_JOIN_TEAM=3`, `TEAMMSG_TEAM_DIED=4` | [BaseNetProtocol.cpp:453](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L453), [GameServer.cpp:1498](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1498) |
| 52 | `NETMSG_GAMEDATA` | S→C (один раз при подключении) | `uint16 packetSize`, `uint16 compressedSize`, `compressed[]` (zlib), `mapChecksum[64]`, `modChecksum[64]`, `uint32 randomSeed` | Start script + SHA-512 хэши карты/мода + seed; max 65535 байт (`GameData::MAX_PACKED_SIZE`) | [GameData.cpp:70](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L70), [GameData.h:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.h#L17) |
| 53 | `NETMSG_ALLIANCE` | C→S, S→C (ретра) | `uint8 playerNum`, `uint8 otherAllyTeam`, `uint8 allied` | Изменение союза (если `fixedAllies=0`); сервер запрещает spoof своей allyteam | [GameServer.cpp:1779](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1779) |
| 54 | `NETMSG_CCOMMAND` | C→S; S→C/из autohost | `uint16 size`, `uint8 playerNum`, `string command`, `string extra` | Текстовая команда (`/cheat`, `/kick`, ...); сервер исполняет server-blacklisted команды только от локального хоста, остальные ретранслирует; клиент вызывает `ActionReceived` | [CommandMessage.cpp:14](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/CommandMessage.cpp#L14), [GameServer.cpp:1797](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1797) |
| 60 | `NETMSG_TEAMSTAT` | C→S/ autohost | `uint8 teamNum`, `TeamStatistics` (fixed `2 + sizeof(TeamStatistics)`) | Пересылается в `AutohostInterface`, клиент игнорирует | [BaseNetProtocol.cpp:304](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L304), [NetCommands.cpp:1263](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1263) |
| 61 | `NETMSG_CLIENTDATA` | C→S, S→C (ретра) | `uint16 size`, `uint8 playerNum`, `uint8 data[]` | Сжатые клиентские данные (для лога при `LogClientData=true`); сервер ретранслирует без разбора | [GameServer.cpp:1860](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1860), [NetCommands.cpp:1537](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1537) |
| 65 | `NETMSG_ATTEMPTCONNECT` | C→S | `uint16 size`, `uint16 netversion`, `string name`, `string passwd`, `string version`, `string platform`, `uint8 reconnect`, `uint8 netloss` | Первый пакет клиента; обрабатывается `HandleConnectionAttempts` до `BindConnection` | [BaseNetProtocol.cpp:237](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L237), [GameServer.cpp:1895](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1895) |
| 66 | `NETMSG_REJECT_CONNECT` | S→C | `string reason` (header `uint16`) | Отказ до/вместо `BindConnection` для лимитированных адресов; `CPreGame` показывает причину | [BaseNetProtocol.cpp:270](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L270), [GameServer.cpp:1952](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1952) |
| 70 | `NETMSG_AI_CREATED` | C→S, S→C (ретра) | `uint8 msgSize`, `uint8 playerNum`, `uint8 whichSkirmishAI`, `uint8 team`, `string name` | Создание Skirmish AI (в т.ч. `/aicontrol`), сервер выдаёт реальный `skirmishAIId` | [GameServer.cpp:1657](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1657) |
| 71 | `NETMSG_AI_STATE_CHANGED` | C→S, S→C (ретра) | `uint8 playerNum`, `uint8 aiID`, `uint8 newState` | Смена состояния AI (`SKIRMAISTATE_*`); сервер проверяет права | [GameServer.cpp:1726](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1726) |
| 72 | `NETMSG_REQUEST_TEAMSTAT` | — | `uint8 teamNum`, `uint16 statFrameNum` (4 байта) | Комментарий `used by LadderBot`; обработчик на сервере в этом дереве отсутствует (попадает в default) | [NetMessageTypes.h:89](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetMessageTypes.h#L89), [BaseNetProtocol.cpp:667](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L667) |
| 75 | `NETMSG_CREATE_NEWPLAYER` | S→C (mid-game join / broadcast) | `uint16 size`, `uint8 playerNum`, `uint8 spectator`, `uint8 teamNum`, `string playerName` | Добавление нового игрока (в т.ч. зрителя) в `PlayerHandler` и `CDemoRecorder` | [GameServer.cpp:519](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L519), [NetCommands.cpp:1494](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1494) |
| 76 | `NETMSG_AICOMMAND_TRACKED` | C→S, S→C | как `AICOMMAND` + `int32 aiCommandID` после `options` | AI-команда с идентификатором отслеживания | [BaseNetProtocol.cpp:140](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L140) |
| 77 | `NETMSG_GAME_FRAME_PROGRESS` | S→C | `int32 frameNum` | Спецпакет в обход очереди/кеша; клиент вызывает unsynced `GameProgress(frame)` для индикации догона | [NetCommands.cpp:141](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L141) |
| 78 | `NETMSG_PING` | C→S, S→C | `uint8 playerNum`, `uint8 pingTag`, `float localTime` | Ping-запрос/эхо; сервер ограничивает частоту (≥20 мс); клиент обрабатывает `eventHandler.Pong` | [GameServer.cpp:1087](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1087), [NetCommands.cpp:132](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L132) |

Примечание: числовые ID не непрерывны (пропуски 17–18, 24–25, 28, 34, 37, 40, 47–48, 55–59, 62–64, 67–69, 73–74); это
исторические резервы, а не отдельные сообщения. Полный enum — в `NetMessageTypes.h`
([NetMessageTypes.h:24](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetMessageTypes.h#L24) — `VERIFIED_SOURCE`).

## 3. Формат демо-потока vs сетевой поток

Демо хранит **байты сетевых сообщений как есть** (после `RawPacket`), упакованные в chunks с `modGameTime`:

- `DemoFileHeader` (magic `"spring demofile"`, version 5), затем start script (`scriptSize`), затем demo stream
  (`DemoStreamChunkHeader{float modGameTime; uint32 length;}` + `length` байт сетевого потока), затем статистика
  игроков/команд и победители ([demofile.h:36](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/demofile.h#L36)).
- При записи `CDemoRecorder::SaveToDemo` получает сырые `RawPacket` сообщения; при просмотре `CDemoReader` возвращает
  `RawPacket`, который снова проходит через ту же клиентскую обработку в `CGame::ClientReadNet`
  ([DemoRecorder.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/LoadSave/DemoRecorder.cpp#L129),
  [NetProtocol.cpp:129](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.cpp#L129)).

## 4. Лимиты протокола и размеров

| Ограничение | Значение | Где проверяется | Статус |
|---|---|---|---|
| `NETMSG_GAMEDATA` max | `GameData::MAX_PACKED_SIZE = 65535` байт; больше → `Pack()` возвращает nullptr, подключение отклоняется с `GameDataTooLarge` | [GameData.h:17](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.h#L17), [GameData.cpp:83](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameData.cpp#L83) | `VERIFIED_SOURCE` |
| Размер строкового сообщения `NETMSG_*` с `uint16 size` | `< 65536`; `SendAICommand`, `SendAIShare`, `SendLogMsg`, `SendLuaMsg` бросают `PackPacketException` при превышении | [BaseNetProtocol.cpp:169](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L169), [BaseNetProtocol.cpp:424](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L424) | `VERIFIED_SOURCE` |
| `SYSTEMMSG` message | обрезается до `65000 + "..."` | [BaseNetProtocol.cpp:386](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/BaseNetProtocol.cpp#L386) | `VERIFIED_SOURCE` |
| `CHAT` message | `MAX_MSG_SIZE = UINT8_MAX / 2 = 127` байт | [ChatMessage.h:22](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/ChatMessage.h#L22) | `VERIFIED_SOURCE` |
| Chunk data | `maxChunkSize = 254`, `chunkSize` — uint8, `Chunk::maxSize = 254` | [UDPConnection.cpp:26](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L26), [UDPConnection.h:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.h#L30) | `VERIFIED_SOURCE` |
| UDP packet buffer | `udpMaxPacketSize = 4096`; `mtu` из `MaximumTransmissionUnit` (default 1400, min 400) | [UDPConnection.cpp:25](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UDPConnection.cpp#L25), [GlobalConfig.cpp:34](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/GlobalConfig.cpp#L34) | `VERIFIED_SOURCE` |
| Игроки | `MAX_PLAYERS = 251`, `playerNum` — `uint8` в пакетах, `SERVER_PLAYER = 255` | [GlobalConstants.h:87](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L87), [GameServer.h:32](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L32) | `VERIFIED_SOURCE` |
| Команды/AI | `MAX_TEAMS = 255`, `MAX_AIS = 255`, `MAX_WEAPONS_PER_UNIT = 32` | [GlobalConstants.h:77](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L77), [GlobalConstants.h:96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L96) | `VERIFIED_SOURCE` |
| Юниты/фичи в ID-пространстве | `MAX_UNITS = 32000`, `MAX_FEATURES = 32000`; `static_assert(MAX_UNITS + MAX_FEATURES < uint16_t max)` — протокол пакует их вместе в 16 бит | [GlobalConstants.h:114](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L114) | `VERIFIED_SOURCE` |
| Проекты/снаряды | `MAX_PROJECTILES = 128000` | [GlobalConstants.h:116](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/GlobalConstants.h#L116) | `VERIFIED_SOURCE` |
| Параметры команды | `MAX_COMMAND_PARAMS = 8`; в сети число параметров `uint32` (теоретически больше, но движок ограничивает структуру `Command`) | [Command.h:146](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/Command.h#L146) | `VERIFIED_SOURCE` |
| `SEQUENCE`/`uint16` длины сообщений | `ProtocolDef` отклоняет `messageSize < 2` (для `-1`) и `< 3` (для `-2`) | [ProtocolDef.cpp:30](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/ProtocolDef.cpp#L30) | `VERIFIED_SOURCE` |

## 5. Валидация и ошибки разбора

- `netcode::UnpackPacket` проверяет границы при каждом чтении поля/вектора/строки и бросает `UnpackPacketException`
  при нехватке байт или отсутствии `\0` в строке; обработчики `GameServer::ProcessPacket` и `CGame::ClientReadNet`
  оборачивают разбор в `try/catch` и логируют сообщение об ошибке, не роняя процесс
  ([UnpackPacket.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/Net/UnpackPacket.h#L18),
  [GameServer.cpp:1176](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1176)).
- Проверка «отправитель == заявленный playerNum» применяется в `ProcessPacket` к `PING`, `PAUSE`, `COMMAND`, `SELECT`,
  `STARTPOS`, `AICOMMAND*`, `AISHARE`, `CHAT`, `SYSTEMMSG`, `SHARE`, `SETSHARE`, `PLAYERSTAT`, `MAPDRAW`,
  `DIRECT_CONTROL`, `DC_UPDATE`, `TEAM`, `AI_CREATED`, `AI_STATE_CHANGED`, `ALLIANCE`, `GAMEOVER`; при несоответствии
  сервер шлёт системное сообщение `WrongPlayer` и отбрасывает пакет
  ([GameServer.cpp:1067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1067) — `VERIFIED_SOURCE`).
- `NETMSG_COMMAND` и `NETMSG_SELECT` проверяют только корректность `playerNum` и размера пакета и ретранслируются;
  семантика (права на юниты) проверяется уже в клиентской симуляции через `CanControlTeam`/`AllowCommand`
  ([GameServer.cpp:1239](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1239),
  [SelectedUnitsAI.cpp:88](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SelectedUnitsAI.cpp#L88) — `VERIFIED_SOURCE`; риски см. [security.md](security.md)).
- `NETMSG_LUAMSG` с сервера пересылается без модификации, но только если `demoReader == nullptr`; на клиенте
  отправитель передаётся в `CLuaHandle::HandleLuaMsg(playerID, script, mode, data)`
  ([GameServer.cpp:1357](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.cpp#L1357),
  [NetCommands.cpp:1008](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/NetCommands.cpp#L1008)).
- В `CPreGame` неизвестные типы пакетов логируются как warning; ошибки `NETMSG_GAMEDATA`/`SETPLAYERNUM` приводят к
  `content_error` ([PreGame.cpp:344](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/PreGame.cpp#L344) — `VERIFIED_SOURCE`).

## 6. Связанные подсистемы

- Надёжность/таймауты/потери UDP — [../networking/index.md](../networking/index.md).
- Синхропроверки и диагностика desync — [../networking/desync.md](../networking/desync.md).
- Обработка команд на клиенте/сервере — [../engine-internals/commands.md](../engine-internals/commands.md).
- Сериализация/сохранения (`creg`) — [replays.md](replays.md) и [../engine-development/adding-definition-tag.md](../engine-development/adding-definition-tag.md).

## 7. Типичные ошибки

| Ошибка | Что не так | Как правильно |
|---|---|---|
| Ориентироваться только на комментарии в `NetMessageTypes.h` | Комментарии местами устарели (например, формат `GAMEDATA`/`CREATE_NEWPLAYER`) | Сверяйте `BaseNetProtocol.cpp`, `ProtocolDef.cpp`, `GameData.cpp` |
| Менять формат сообщения, не обновив `ProtocolDef` | Клиент неверно определит длину и потеряет поток | Обновляйте регистрацию длины (`>0`, `-1`, `-2`) и проверяйте `UnpackPacket` |
| Полагаться на 16-битный размер строки без лимита | `uint16 size` ограничивает сообщение 65535 байтами; `Pack` может бросить `PackPacketException` | Проверяйте лимиты и обрабатывайте ошибку |
| Ждать сетевой порядок байт (big-endian) | `memcpy` без преобразования; `swab` только в демо/статистике | Учитывайте endianness платформы |
| Ожидать шифрование/сжатие всех сообщений | `zlib` только у `NETMSG_GAMEDATA`; шифрования нет | См. [../networking/index.md](../networking/index.md), [security.md](security.md) |
| Считать, что `NETMSG_LUAMSG` валидируется движком | Сервер пересылает содержимое без проверки; `playerID` передаётся в `HandleLuaMsg` | Валидируйте отправителя и данные в моде |

## Связанные материалы

- [Multiplayer: обзор и проверка матча](index.md)
- [Архитектура multiplayer-матча](architecture.md)
- [Сеть и синхронизация](../networking/index.md)
- [Детерминизм и отладка desync](../networking/desync.md)
- [Реплеи и сохранения](replays.md)
- [Команды движка](../engine-internals/commands.md)

## Следующий шаг

Разберитесь, как поток пакетов превращается в реплей: [Реплеи и сохранения](replays.md).

??? info "Источники и проверка достоверности"

    Все факты проверены по pinned-коммиту `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`
    (`VERIFIED_SOURCE`, если рядом не указан `DOCUMENTED`).

    Основные источники: `rts/Net/Protocol/NetMessageTypes.h`, `BaseNetProtocol.{h,cpp}`,
    `rts/System/Net/{PackPacket,UnpackPacket,RawPacket,ProtocolDef,UDPConnection,UDPListener}`, `rts/Net/GameServer.cpp`,
    `rts/Net/NetCommands.cpp`, `rts/Game/GameData.cpp`, `rts/Game/ChatMessage.*`.
