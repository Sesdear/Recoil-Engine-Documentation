# Team color и пользовательские цвета

**Статус:** `VERIFIED_SOURCE` по `S3OTextureHandler.cpp`, `ModelFragProgGL4.glsl`, `ModelDrawerState.cpp`, `UniformConstants.cpp`, `LuaUnsyncedCtrl/Read.cpp`, `3DOTextureHandler.cpp`.

## Как team color хранится в текстурах S3O/ASS

S3O/Assimp/glTF-модели используют одну и ту же пару текстур (`texture1`/`texture2`) и шейдер моделей:

- **`texture1`**: RGB — диффузный цвет; **A** — маска team color (`0` — диффуз, `1` — team color). В шейдере: `texColor1.rgb = mix(texColor1.rgb, teamCol.rgb, texColor1.a)` ([ModelFragProgGL4.glsl:93-104](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelFragProgGL4.glsl#L93-L104)).
- **`texture2`**: R — self-illumination, G — reflectivity (входит в блик и смешивается с cubemap reflection: `light = mix(light, reflColor, tex2.g)`, `specular *= tex2.g * 4.0`, `light += tex2.rrr`), A — 1-bit opacity (`alpha = teamCol.a * (tex2.a >= 0.5)`).
- **`teamCol`** в GL4-шейдере приходит из UBO `teamColor[2048]` по индексу палитры инстанса (`paletteIndex = instData.z & 0x07FFu`, `teamCol.a = teamColorAlpha`), в legacy GLSL — из uniform `teamColor` ([ModelVertProgGL4.glsl:362-366](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/cont/base/springcontent/shaders/GLSL/ModelVertProgGL4.glsl#L362-L366), [ModelDrawerState.cpp:174-189, 293-305](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerState.cpp#L174-L189)).
- `CModelDrawerHelper::GetTeamColor(team, alpha)` берёт `CTeam::color[0..3] / 255.0f` и подставляет `alpha` ([ModelDrawerHelpers.cpp:82-92](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerHelpers.cpp#L82-L92)).
- `teamColorAlpha` — альфа team color для текущего прохода (1.0 в opaque; в alpha-проходе используется `IModelDrawerState::alphaValues.x`, зависящий от `UnitTransparency`; ghosted значения `.y/.z`; см. [ModelDrawerState.cpp:455-480](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Common/ModelDrawerState.cpp#L455-L480)).

> **Важно:** альфа-канал `texture1` в S3O-шейдере — **не прозрачность**, а маска team color. Прозрачность/отсечение задаёт `texture2.a` (cutoff 0.5) и альфа команды/прохода.

### `invertteamcolor` и `fliptextures`

Это параметры метаданных Assimp/glTF (не поля S3O):

- `invertteamcolor` передаётся как `invertAlpha` в `CS3OTextureHandler::PreloadTexture`; при `true` для `texture1` вызывается `CBitmap::InvertAlpha()` (`max - alpha`, [Bitmap.cpp:818-833](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/Bitmap.cpp#L818-L833)) — маска team color инвертируется. Для `texture2` альфа **никогда** не инвертируется ([S3OTextureHandler.cpp:92-100](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/S3OTextureHandler.cpp#L92-L100)).
- Default: **Assimp** — `invertteamcolor = true` и `fliptextures = true` (историческая совместимость), **glTF** — оба `false` ([AssParser.cpp:597-601](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/AssParser.cpp#L597-L601), [GLTFParser.cpp:493-497](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/GLTFParser.cpp#L493-L497)). S3O-парсер всегда вызывает `PreloadTexture(model, false, false)` ([S3OParser.cpp:70-74](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Models/S3OParser.cpp#L70-L74)).
- `fliptextures` вызывает `ReverseYAxis()` у bitmap до создания текстуры.

### 3DO

`C3DOTextureHandler` конвертирует старые 3DO-текстуры в ту же пару:

- исходный alpha исходной текстуры переносится в `texture2.G` (reflectivity), `texture1.A` обнуляется;
- для имён из `unittextures/tatex/teamtex.txt` «фиолетовые» пиксели (`R == B && G == 0`) превращаются в чёрный цвет с `A = min(255, lum * 1.5)` — это team-color маска;
- палитровые текстуры `ta_colorN` создаются из `unittextures/tatex/palette.pal` ([3DOTextureHandler.cpp:190-299](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/Textures/3DOTextureHandler.cpp#L190-L299)).

## Палитра team color и custom colors

`UniformParamsBuffer.teamColor` — массив `vec4 teamColor[2048]` ([UniformConstants.h:92](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Rendering/UniformConstants.h#L92)):

| Слоты | Назначение |
| --- | --- |
| `0..254` | цвета команд (`CTeam::color` в RGBA / 255); обновляются в `UniformConstants::UpdateParamsImpl` для активных команд |
| `255` | зарезервировано |
| `256..2047` | пользовательская палитра: `CUSTOM_COLOR_PALETTE_BASE = 256`, `MAX_CUSTOM_COLORS = 1792` (индексы 0..1791) |

Ключевые API:

| Функция | Поведение |
| --- | --- |
| `Spring.GetTeamColor(teamID)` | RGBA 0..1 из `CTeam::color`; невалидный teamID → нет значений ([LuaUnsyncedRead.cpp:3545-3567](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedRead.cpp#L3545-L3567)) |
| `Spring.SetTeamColor(teamID, r, g, b, alpha?)` | задаёт `CTeam::color` (8-bit, clamp 0..1, alpha default 1) ([LuaUnsyncedCtrl.cpp:2983-3006](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L2983-L3006)) |
| `Spring.SetCustomPaletteColor(index, r, g, b)` | `index` 0..1791 (слот 256+index); alpha=1; clamp 0..1 ([LuaUnsyncedCtrl.cpp:3009-3029](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3009-L3029), [CustomColorPalette.cpp:25-39](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Sim/Misc/CustomColorPalette.cpp#L25-L39)) |
| `Spring.GetCustomPaletteColor(index)` | возвращает RGB (и alpha=1) |
| `Spring.SetUnitPaletteIndex(unitID, customIndex?)` | `customIndex` 0..1791 → unit получает цвет из custom палитры; `nil` сбрасывает на team color; unit ID невалидный — no-op ([LuaUnsyncedCtrl.cpp:3034-3054](https://github.com/beyond-all-reason/RecoilEngine/blob/bf703434be9d504d48ccbf3d2ca5ee8f37e37d00/rts/Lua/LuaUnsyncedCtrl.cpp#L3034-L3054)) |
| `Spring.GetUnitPaletteIndex(unitID)` | customIndex или `nil` если используется team color |
| `Spring.SetFeaturePaletteIndex(featureID, customIndex?)`, `GetFeaturePaletteIndex` | то же для features; custom цвет фичи не меняется при смене команды |
| `Spring.SetUnitPaletteIndex`/`SetFeaturePaletteIndex`+`SetCustomPaletteColor` | позволяют перекрашивать отдельные юниты/фичи (например, отряды/состояния) |

`paletteIndex` хранится в `CSolidObject` (по умолчанию = team; при смене команды, если был team-based, обновляется; custom остаётся) и передаётся в `SInstanceData.info` (11 бит, `0..2047`) для GL4 path. Для legacy GLSL path цвет берётся из `CModelDrawerHelper::GetTeamColor(team, alpha)` по текущему team; custom palette в legacy-ветке не используется (модель-шейдер получает только `teamColor`).

### Пример

```lua
-- В widget:Initialize()
Spring.SetCustomPaletteColor(0, 1.0, 0.2, 0.1) -- слот палитры 256
Spring.SetCustomPaletteColor(1, 0.2, 1.0, 0.3)

-- Покрасить конкретный юнит в custom цвет; nil вернёт team color
Spring.SetUnitPaletteIndex(unitID, 0)
Spring.SetUnitPaletteIndex(unitID, nil)
```

## Checks

- Для S3O: убедитесь, что `texture1` имеет alpha-канал (TGA 32-bit/PNG RGBA/DDS с alpha) и маска записана в alpha, а не в RGB; `texture2` alpha ≥ 0.5 на видимых участках.
- Для Assimp: проверьте `invertteamcolor` (default true может инвертировать неожиданно); для glTF default false.
- Team color применяется только к RGB диффуза (через `texture1.a`) и не меняет `texture2` (glow/reflection).

## Связанные разделы

- [S3O Texture Handler](s3o-texture-handler.md)
- [Alpha и mipmaps](alpha-and-mipmaps.md)
- [S3O-спецификация](../models/s3o-spec.md)
- [Материалы](../materials/index.md)
