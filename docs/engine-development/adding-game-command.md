# Добавление чат-команды (`/command`)

Страница показывает, как добавить новую текстовую команду `/...` в консоль/чат Recoil Engine: выбрать между synced- и unsynced-исполнением, зарегистрировать executor и проверить результат. Она нужна разработчику движка, который хочет расширить управление игрой/сервером/UI командой без изменения Lua-модов.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Дополнительная теория — [../engine-internals/commands.md](../engine-internals/commands.md) и [../configuration/commands.md](../configuration/commands.md).

## 1. Synced или unsynced?

| Тип | Базовый класс | Где исполняется | Примеры | Когда выбирать |
|---|---|---|---|---|
| Synced | `ISyncedActionExecutor` (`SyncedActionExecutor.h`) | В synced-симуляции у **всех** клиентов после прохождения через сервер (`NETMSG_CCOMMAND`) | `/cheat`, `/godmode`, `/globallos`, `/give`, `/atm`, `/nohelp`, `/desync`, `/luarules`, `/reloadcob` | Команда меняет состояние мира/правила/симуляцию |
| Unsynced | `IUnsyncedActionExecutor` (`UnsyncedActionExecutor.h`) | Локально у нажавшего клиента (через `ActionPressed`), не пересылается | `/say`, `/spectator`, `/specfullview`, `/pause`, `/debug`, `/dumpstate`, `/luagc`, `/set`, `/team`, `/aicontrol` | Команда меняет только локальный UI/камеру/настройки/отправляет отдельный запрос |

Общий путь описан в [../engine-internals/commands.md](../engine-internals/commands.md):
`CGame::ProcessCommandText` → `ProcessAction` → `ActionPressed` (unsynced или `CommandMessage` на сервер) и на
клиентах `ActionReceived` (synced). `IActionExecutor::ExecuteAction` (`rts/Game/IActionExecutor.h:96`) проверяет
`IsCheatRequired() && !gs->cheatEnabled` до вызова `Execute(action)`.

## 2. Создание synced-команды

1. В `rts/Game/SyncedGameCommands.cpp` (в анонимном namespace) объявите класс-наследник
   `ISyncedActionExecutor`:

   ```cpp
   class ExampleActionExecutor : public ISyncedActionExecutor {
   public:
       ExampleActionExecutor() : ISyncedActionExecutor(
           "Example",
           "Demonstration synced command; logs issuing player and arguments.",
           false // cheatRequired
       ) {}

       bool Execute(const SyncedAction& action) const final {
           if (!playerHandler.IsValidPlayer(action.GetPlayerID()))
               return false;
           LOG("ExampleAction: player=%d args=\"%s\"",
               action.GetPlayerID(), action.GetArgs().c_str());
           return true;
       }
   };
   ```

   Конструктор `ISyncedActionExecutor(command, description, cheatRequired=false)` определен в
   `SyncedActionExecutor.h`; `action.GetArgs()` — строка после имени команды, `action.GetPlayerID()` — номер
   игрока-отправителя (для `SERVER_PLAYER` — 255). `action.GetInnerAction()`/`GetCmd()`/`GetArgs()` доступны через
   `IAction` (`IActionExecutor.h:9`).
2. Зарегистрируйте executor в `SyncedGameCommands::AddDefaultActionExecutors()`:

   ```cpp
   AddActionExecutor(AllocActionExecutor<ExampleActionExecutor>());
   ```

   `AllocActionExecutor<T>` размещает объект в статическом пуле `actionExecutorMem[1<<16]` (не используйте `new`);
   имена команд приводятся к нижнему регистру и должны быть уникальны (`AddActionExecutor` игнорирует дубликат).
   ([IGameCommands.h:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L38), [IGameCommands.h:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L121), [IGameCommands.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L137) — `VERIFIED_SOURCE`).
3. Если команда должна быть **server-only** (исполняется только локальным хостом/autohost через
   `CGameServer::PushAction`), добавьте её имя в `CGameServer::commandBlacklist` (`rts/Net/GameServer.cpp:115`) и
   реализуйте обработку в `CGameServer::PushAction()` (`hashString` switch); иначе клиенты исполнят её как
   synced-команду через `ActionReceived` (но сервер всё равно пропустит `NETMSG_CCOMMAND` всем). Для обычной
   synced-команды, меняющей симуляцию, **не** добавляйте её в blacklist, если не нужен серверный контроль.
4. Проверьте `CGame::LoadInterface`: имена executor'ов автоматически попадают в `wordCompletion` как `/имя`
   (`Game.cpp:830`/`LoadInterface`), а `--list-synced-commands` выведет JSON с `command/description/
   cheatRequired/arguments` (`IGameCommands::JsonOutput`).
5. Если команда должна требовать cheat — передайте `true` в конструктор; проверка выполняется в
   `ExecuteAction` (вы получите предупреждение `Chat command /example (synced) cannot be executed (cheats required)!`
   и `false`). Для команд, меняющих ресурсы/юниты, обычно `cheatRequired=true`.
6. **Безопасность**: `Execute` выполняется в synced-симуляции на всех клиентах; проверяйте `playerID`
   (`playerHandler.IsValidPlayer`, права капитана/команды), не делайте недетерминированных действий и не
   полагайтесь на то, что команду прислал только хост (если она не в blacklist). См.
   [../multiplayer/security.md](../multiplayer/security.md).
7. Для нестандартных аргументов опишите их в конструкторе `arguments` (`std::vector<std::pair<std::string,std::string>>`)
   — они попадут в `--list-synced-commands` JSON.

## 3. Создание unsynced-команды

1. В `rts/Game/UnsyncedGameCommands.cpp` объявите класс-наследник `IUnsyncedActionExecutor`
   (`UnsyncedActionExecutor.h`):

   ```cpp
   class ExampleUnsyncedActionExecutor : public IUnsyncedActionExecutor {
   public:
       ExampleUnsyncedActionExecutor() : IUnsyncedActionExecutor(
           "ExampleLocal",
           "Demonstration unsynced command."
       ) {}

       bool Execute(const UnsyncedAction& action) const final {
           LOG("ExampleLocal: args=\"%s\" repeat=%d",
               action.GetArgs().c_str(), action.IsRepeat());
           return true;
       }
   };
   ```

   `UnsyncedAction::IsRepeat()` сообщает, что действие вызвано повторно (например, удержание клавиши); для
   удержания можно переопределить `ExecuteRelease(const UnsyncedAction&) const` (виртуальный метод
   `IUnsyncedActionExecutor`, по умолчанию `false`).
2. Зарегистрируйте в `UnsyncedGameCommands::AddDefaultActionExecutors()` через
   `AddActionExecutor(AllocActionExecutor<ExampleUnsyncedActionExecutor>());`.
3. `IUnsyncedActionExecutor` принимает также `arguments` (4-й параметр конструктора: `command`, `description`, `cheatRequired`, `arguments`) для JSON-справки. Команда
   исполняется в `CGame::ActionPressed` до `CGameServer::IsServerCommand`/консоли; `CGame::ActionReleased` вызывает
   `unsyncedGameCommands->ActionReleased(action)`.

## 4. Пример демонстрационного патча

[patches/example-add-game-command.patch](patches/example-add-game-command.patch) добавляет synced-команду
`/Example` в `rts/Game/SyncedGameCommands.cpp` и регистрирует её. Патч **не применялся к движку и не собирался**
(`EXPERIMENTAL`); проверьте включения (`ILog.h`, `PlayerHandler` уже есть в `SyncedGameCommands.cpp`), права и
необходимость `cheatRequired`.

## 5. Типичные ошибки

| Ошибка | Симптом | Решение |
|---|---|---|
| Команда не находится | Зарегистрирована после `CGame::LoadInterface` или не вызван `AddDefaultActionExecutors` | Регистрировать в `AddDefaultActionExecutors`; `CreateInstance` вызывается в конструкторе `CGame`, `AddDefaultActionExecutors` — в `LoadInterface` и `--list-*` |
| Synced-команда не срабатывает | Вызывается из unsynced-пути и не отправляется на сервер; или executor не synced | Для synced-команд используйте `ISyncedActionExecutor`; отправка идёт через `CommandMessage` (`NETMSG_CCOMMAND`), только сервер решает, broadcast'ить ли |
| `/example` говорит `not allowed` | Команда в `commandBlacklist`, но отправитель не локальный хост | Убрать из blacklist (если должна быть synced у всех) или исполнять только на хосте |
| Требуется cheat, но не работает | `cheatRequired=true`, `gs->cheatEnabled=false` | Включить `/cheat` или поставить `cheatRequired=false` (только если безопасно) |
| Дубликат команды | `AddActionExecutor` молча игнорирует | Выбрать уникальное имя (регистронезависимо); проверить `commands.json`/`--list-*` |
| Переполнение пула executor'ов | `assert(false)` в `AllocActionExecutor` при >64 КБ | Не создавать слишком много/слишком большие executor'ы; пул `actionExecutorMem` — 64 КБ |
| Падение из-за неверного `playerID` | `SERVER_PLAYER=255` или невалидный игрок | Проверять `playerHandler.IsValidPlayer`/`action.GetPlayerID()` |

## 6. Ограничения

- Список команд — плоская карта `unsynced_map<string, TActionExecutor*>`; ordering/алиасы реализуются через
  `AliasActionExecutor`/`SequentialActionExecutor` (unsynced) — см. `UnsyncedGameCommands.cpp:154`, `:182`.
- `IGameCommands` использует фиксированный пул `std::array<uint8_t, 1 << 16> actionExecutorMem` — суммарный
  размер всех executor'ов ограничен 64 КБ; деструкторы вызываются в `RemoveAllActionExecutors()` вручную
  (`pair.second->~TActionExecutor()`).
- Команда, меняющая synced-состояние, должна быть одинаково понятна всем клиентам одной версии; изменение
  синтаксиса/поведения существующей команды — вопрос обратной совместимости (см.
  [backward-compatibility.md](backward-compatibility.md)).
- Сборка/проверка примера не выполнялась (`EXPERIMENTAL`).

## 7. Связанные материалы

- [../engine-internals/commands.md](../engine-internals/commands.md) — путь `Action`/`Command`, `IActionExecutor`, серверная обработка `NETMSG_CCOMMAND`.
- [../configuration/commands.md](../configuration/commands.md) — справочник команд `/...`.
- [adding-lua-api.md](adding-lua-api.md) — добавление функции Lua API для модов.
- [backward-compatibility.md](backward-compatibility.md) — совместимость синтаксиса/поведения существующих команд.
- [build-and-test.md](build-and-test.md) — сборка и проверка, включая `--list-*-commands`.
- [patches/example-add-game-command.patch](patches/example-add-game-command.patch) — демонстрационный патч (`EXPERIMENTAL`).

## Следующий шаг

[Добавить поле в определения (`DEFTAG`/`WEAPONTAG`) →](adding-definition-tag.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: `rts/Game/IActionExecutor.h`, `SyncedActionExecutor.h`, `UnsyncedActionExecutor.h`, `IGameCommands.h`, `SyncedGameCommands.{h,cpp}`, `UnsyncedGameCommands.{h,cpp}`, `rts/Game/Game.cpp` (`ProcessAction`, `ActionPressed`, `ActionReceived`, `ActionReleased`), `rts/Net/GameServer.cpp` (`commandBlacklist`, `ProcessPacket(NETMSG_CCOMMAND)`), `rts/System/SpringApp.cpp` (`--list-*-commands`).

    Ключевые ссылки: [IActionExecutor.h:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IActionExecutor.h#L35), [IActionExecutor.h:96](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IActionExecutor.h#L96), [IGameCommands.h:38](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L38), [IGameCommands.h:121](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L121), [IGameCommands.h:137](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IGameCommands.h#L137), [SyncedGameCommands.cpp:580](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/SyncedGameCommands.cpp#L580), [UnsyncedGameCommands.cpp:4067](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L4067), [UnsyncedGameCommands.cpp:154](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L154), [UnsyncedGameCommands.cpp:182](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/UnsyncedGameCommands.cpp#L182).

    Статус: архитектура executor'ов, пул 64 КБ, путь synced/unsynced — `VERIFIED_SOURCE`; пример патча — `EXPERIMENTAL`. Уточнено: `arguments` — 4-й параметр конструктора `IUnsyncedActionExecutor`, а не 5-й.
