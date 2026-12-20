# Основные иерархии классов

Страница собирает проверенные по коду иерархии ключевых C++-классов Recoil Engine: контроллеры приложения, события/Lua, объекты мира, команды/ИИ, сеть и рендеринг. Она нужна разработчику движка как быстрый справочник «кто от кого наследуется и кто чем владеет» перед чтением или изменением подсистемы.

Версия движка: `2026.11.11`, pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00`. Показаны только проверенные по коду классы; поведение подсистем раскрыто на соседних страницах раздела.

## 1. Контроллеры и приложение

```mermaid
classDiagram
  CGameController <|-- CPreGame
  CGameController <|-- CLoadScreen
  CGameController <|-- CGame
  CGameController <|-- SelectMenu
  CGameController <|-- CLuaMenuController
  class SpringApp
  SpringApp --> CGameController : activeController*
```

`SpringApp` (`rts/System/SpringApp.h`) не является контроллером; управляет `activeController` (`CGameController*`),
`ClientSetup`, вводом и жизненным циклом. `CGameController` предоставляет виртуальные `Update/Draw/Key*/Text*/
ResizeEvent/Mouse*/GetInputReceiver` ([GameController.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameController.h#L15) — `VERIFIED_SOURCE`).

## 2. События и Lua

```mermaid
classDiagram
  CEventClient <|-- CLuaHandle
  CEventClient <|-- CProjectileDrawer
  CLuaHandle <|-- CUnsyncedLuaHandle
  CLuaHandle <|-- CSyncedLuaHandle
  CLuaHandle <|-- CLuaUI
  CLuaHandle <|-- CLuaMenu
  CLuaHandle <|-- CLuaIntro
  CSplitLuaHandle *-- CSyncedLuaHandle
  CSplitLuaHandle *-- CUnsyncedLuaHandle
  CSplitLuaHandle <|-- CLuaRules
  CSplitLuaHandle <|-- CLuaGaia
  CLuaHandle --> luaContextData
  CLuaHandle --> lua_State
```

- `CEventClient` — базовый подписчик событий (`name`, `order`, `synced_`, `WantsEvent`, `GetReadAllyTeam`)
  ([EventClient.h:57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventClient.h#L57)).
- `CLuaHandle : CEventClient` — общий Lua-хэндл; `CSyncedLuaHandle`/`CUnsyncedLuaHandle` — части
  `CSplitLuaHandle` (LuaRules/LuaGaia); `CLuaUI`, `CLuaMenu`, `CLuaIntro` — самостоятельные `CLuaHandle`
  ([LuaHandle.h:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L52), [LuaHandleSynced.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L18)).
- `CProjectileDrawer : CEventClient` (`rts/Rendering/Env/Particles/ProjectileDrawer.h:27`) — пример
  C++-подписчика, не Lua.

## 3. Объекты мира

```mermaid
classDiagram
  CObject <|-- CWorldObject
  CWorldObject <|-- CSolidObject
  CSolidObject <|-- CUnit
  CSolidObject <|-- CFeature
  CWorldObject <|-- CExpGenSpawnable
  CExpGenSpawnable <|-- CProjectile
  CProjectile <|-- CWeaponProjectile
  CProjectile <|-- CFlareProjectile
  CProjectile <|-- CFireProjectile
  CProjectile <|-- CPieceProjectile
  CProjectile <|-- CExpGenSpawner
  CWeaponProjectile <|-- CBeamLaserProjectile
  CWeaponProjectile <|-- CEmgProjectile
  CWeaponProjectile <|-- CExplosiveProjectile
  CWeaponProjectile <|-- CFireBallProjectile
  CWeaponProjectile <|-- CFlameProjectile
  CWeaponProjectile <|-- CLargeBeamLaserProjectile
  CWeaponProjectile <|-- CLaserProjectile
  CWeaponProjectile <|-- CLightningProjectile
  CWeaponProjectile <|-- CMissileProjectile
  CWeaponProjectile <|-- CStarburstProjectile
  CWeaponProjectile <|-- CTorpedoProjectile
  CUnit <|-- CBuilder
  CUnit <|-- CFactory
  CUnit <|-- CExtractorBuilding
```

- `CObject` (`rts/System/Object.h`) — базовый класс с `DependentDied`/`AddDeathDependence`; `CWorldObject` — с
  позицией/скоростью/радиусом; `CSolidObject` — с массой/коллизией/LOS/блокировкой.
- `CFeature : CSolidObject, spring::noncopyable`; `CUnit : CSolidObject`.
- `CUnit` имеет специализации `CBuilder`, `CFactory`, `CExtractorBuilding` (размещаются в `LargestDerivedFromCUnit`
  union пула).
- Подклассы `CProjectile`: `CFireProjectile`, `CFlareProjectile`, `CPieceProjectile`, `CExpGenSpawner`,
  `CWeaponProjectile` и его проекции из списка выше (`rts/Sim/Projectiles/*.h`).
- `CWeapon : CObject` (`rts/Sim/Weapons/Weapon.h`): `CBeamLaser`, `CBombDropper`, `CCannon`, `CDGunWeapon`,
  `CEmgCannon`, `CFlameThrower`, `CLaserCannon`, `CLightningCannon`, `CMeleeWeapon`, `CMissileLauncher`,
  `CNoWeapon`, `CPlasmaRepulser`, `CRifle`, `CStarburstLauncher`, `CTorpedoLauncher`.
- `AMoveType : CObject` (`rts/Sim/MoveTypes/MoveType.h`): `CGroundMoveType`, `CStaticMoveType`, `CScriptMoveType`,
  `AAirMoveType` → `CHoverAirMoveType`/`CStrafeAirMoveType`.

## 4. Команды и ИИ

```mermaid
classDiagram
  CObject <|-- CCommandAI
  CCommandAI <|-- CMobileCAI
  CCommandAI <|-- CBuilderCAI
  CCommandAI <|-- CFactoryCAI
  CCommandAI <|-- CAirCAI
  CCommandAI --> CCommandQueue
  CCommandQueue --> Command
```

- `CCommandAI : CObject`, содержит `CCommandQueue commandQue` (`std::deque<Command>`) и
  `possibleCommands`; подклассы переопределяют `GiveCommandReal`, `SlowUpdate`, `FinishCommand`,
  `AllowedCommand` (`rts/Sim/Units/CommandAI/*.h`) ([CommandAI.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.h#L19)).
- `IActionExecutor<ActionType, synced>` → `ISyncedActionExecutor`/`IUnsyncedActionExecutor` — исполнители
  чат-команд `Action` (не путать с `Command` юнита) ([IActionExecutor.h:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IActionExecutor.h#L35)).
- AI: `CEngineOutHandler` содержит `std::array<CSkirmishAIWrapper, MAX_AIS>`; `AILibraryManager` — map'ы
  загруженных `CAIInterfaceLibrary`/`CSkirmishAILibrary` ([EngineOutHandler.h:103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.h#L103), [AILibraryManager.h:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AILibraryManager.h#L150)).

## 5. Сеть

```mermaid
classDiagram
  CConnection <|-- UDPConnection
  CConnection <|-- CLocalConnection
  CConnection <|-- CLoopbackConnection
  CNetProtocol o-- CConnection : serverConnPtr
  CNetProtocol o-- CDemoRecorder : demoRecordPtr
  CGameServer o-- UDPListener
  CGameServer o-- CDemoReader
  CGameServer o-- CDemoRecorder
  CGameServer o-- AutohostInterface
  CGameServer *-- GameParticipant
  CDemo <|-- CDemoRecorder
  CDemo <|-- CDemoReader
  GameParticipant o-- CConnection : clientLink
```

- `CNetProtocol` хранит `CConnection*` и `CDemoRecorder*` (placement new в статических буферах) ([NetProtocol.h:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L84)).
- `CGameServer` владеет `UDPListener`, `CDemoReader`, `CDemoRecorder`, `AutohostInterface`, `players`
  (`std::vector<GameParticipant>`) ([GameServer.h:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L214)).
- `GameParticipant : PlayerBase` (не `CPlayer`) — серверное представление участника; `CPlayer` — клиентское
  synced-представление игрока (`rts/Game/Players/Player.h`).

## 6. Рендеринг

```mermaid
classDiagram
  CUnitDrawer <|-- CUnitDrawerBase
  CUnitDrawerBase <|-- CUnitDrawerGLSL
  CUnitDrawerGLSL <|-- CUnitDrawerGL4
  CFeatureDrawer <|-- CFeatureDrawerBase
  CFeatureDrawerBase <|-- CFeatureDrawerLegacy
  CFeatureDrawerLegacy <|-- CFeatureDrawerGLSL
  CFeatureDrawerLegacy <|-- CFeatureDrawerGL4
  CWorldDrawer ..> CUnitDrawer
  CWorldDrawer ..> CFeatureDrawer
  CWorldDrawer ..> CProjectileDrawer
  CWorldDrawer ..> CMiniMap
```

- `CWorldDrawer` не наследует общий базовый drawer; он вызывает `unitDrawer`, `featureDrawer`, `projectileDrawer`,
  `readMap->GetGroundDrawer()`, `ISky`, `IWater`, `shadowHandler`, `IInfoTextureHandler` и т.д.
  ([WorldDrawer.cpp:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L1) — `VERIFIED_SOURCE`).
- `CUnitDrawer` — статический фасад (`InitStatic`, `UpdateStatic`, `Draw`, `DrawAlphaPass`, `DrawUnitIcons`),
  реализации `CUnitDrawerBase`/`CUnitDrawerGLSL`/`CUnitDrawerGL4`; аналогично `CFeatureDrawer`.
- `CProjectileDrawer : CEventClient`; `CMiniMap : CInputReceiver`; `CSceneTarget` — HDR/display-pass менеджер.
- `CGlobalRendering` — глобальное unsynced-состояние окна/GL/таймингов; `CShaderHandler`/`Shader::IProgramObject` —
  шейдеры.

## 7. Типичные ошибки при чтении и изменении иерархий

| Ошибка/симптом | Причина | Как проверить/исправить |
|---|---|---|
| Путают `GameParticipant` и `CPlayer` | `GameParticipant` — серверное представление участника, `CPlayer` — клиентское synced-представление | Сверьте раздел §5 и [application-lifecycle.md](application-lifecycle.md)/[network-subsystem.md](network-subsystem.md) |
| Ожидают общий базовый класс у всех drawer'ов | `CWorldDrawer` не наследует базу; он вызывает `unitDrawer`/`featureDrawer`/`projectileDrawer` напрямую | Смотрите §6; для своих проходов используйте `CWorldDrawer`/`CEventHandler::Draw*` |
| Ошибка компиляции при добавлении подкласса `CUnit`/`CProjectile` | Размеры объектов/пулов и `LargestDerivedFromCUnit`/`static_assert` ограничивают тип | Проверьте `UnitMemPool`/`MoveTypeFactory` и пулы перед добавлением класса |
| Пытаются наследовать `CEventClient` и забывают регистрацию | `CEventClient` сам не подключается к `CEventHandler` | Вызовите `eventHandler.AddClient(this)`; см. [event-system.md](event-system.md) |
| Неверный тип `CConnection`/`CCommandAI` | Абстрактные интерфейсы и множество подклассов; `CCommandAI : CObject`, а не `CUnit` | Сверяйте диаграммы и заголовки `rts/**` pinned commit |

## 8. Связанные материалы

- [event-system.md](event-system.md) — `CEventClient`/`CEventHandler`.
- [lua-bindings.md](lua-bindings.md) — иерархия Lua-хэндлов.
- [units-and-objects.md](units-and-objects.md), [commands.md](commands.md), [network-subsystem.md](network-subsystem.md), [rendering-loop.md](rendering-loop.md) — подсистемы, показанные на диаграммах.
- [extension-points.md](extension-points.md) — куда встраивать наследников.
- [../engine-development/coding-standards.md](../engine-development/coding-standards.md) — стиль и ограничения.

## Следующий шаг

[Перейти к разработке движка →](../engine-development/index.md)

??? info "Источники и проверка достоверности"
    Pinned commit `bf703434be9d504d48ccbf3d2ca5ee8f37e37d00` (`2026.11.11`).

    Файлы-источники: заголовки `rts/Lua/LuaHandle*.h`, `rts/Sim/{Objects,Units,Features,Projectiles,Weapons,MoveTypes}/*.h`, `rts/Game/{Game,PreGame,LoadScreen,GameController}.h`, `rts/Menu/*.h`, `rts/System/Object.h`, `rts/System/EventClient.h`, `rts/Net/**`, `rts/Rendering/{WorldDrawer,Units/UnitDrawer,Features/FeatureDrawer}.h`.

    Ключевые ссылки: [GameController.h:15](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/GameController.h#L15), [EventClient.h:57](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/System/EventClient.h#L57), [LuaHandle.h:52](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandle.h#L52), [LuaHandleSynced.h:18](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaHandleSynced.h#L18), [ProjectileDrawer.h:27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Env/Particles/ProjectileDrawer.h#L27), [Weapon.h:27](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Weapons/Weapon.h#L27), [CommandAI.h:19](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Units/CommandAI/CommandAI.h#L19), [IActionExecutor.h:35](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Game/IActionExecutor.h#L35), [EngineOutHandler.h:103](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/EngineOutHandler.h#L103), [AILibraryManager.h:150](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/ExternalAI/AILibraryManager.h#L150), [NetProtocol.h:84](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/Protocol/NetProtocol.h#L84), [GameServer.h:214](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Net/GameServer.h#L214), [WorldDrawer.cpp:1](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/WorldDrawer.cpp#L1).

    Статус: иерархии и владение — `VERIFIED_SOURCE` по заголовкам pinned commit; сборка/запуск не выполнялись.
