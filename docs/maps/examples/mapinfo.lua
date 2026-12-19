-- Пример mapinfo.lua для Recoil Engine 2026.11.11
-- Поля соответствуют CMapInfo (rts/Map/MapInfo.cpp) и ArchiveScanner.
-- Координаты startPos задаются в мировых эльмах (1 клетка heightmap = 8 эльмов).

local mapinfo = {
	name = "Example Flat Map",
	shortname = "EFM",
	version = "1.0",
	description = "Example mapinfo for documentation",
	author = "Recoil Engine docs",
	modtype = 3, -- 3 = map
	mapfile = "maps/generated.smf",
	depend = { "Map Helper v1" },

	-- Глобальные параметры карты (ReadGlobal)
	maphardness = 100.0,
	notDeformable = false,
	gravity = 130.0,          -- эльмы/с^2, положительное число
	tidalStrength = 0.0,
	maxMetal = 0.02,          -- сколько металла даёт 255 в metalmap
	extractorRadius = 500.0,
	voidAlphaMin = 0.9,
	voidWater = false,
	voidGround = false,
	autoShowMetal = true,

	-- SMF-специфичные override'ы (ReadSMF)
	smf = {
		-- minHeight = 0,
		-- maxHeight = 1000,
		-- minimapTex = "maps/minimap.dds",
		-- metalmapTex = "maps/metalmap.png",
		-- typemapTex = "maps/typemap.png",
		-- grassmapTex = "maps/grassmap.png",
		-- smtFileName0 = "generated.smt",
	},

	-- Ресурсы/текстуры (FIND_MAP_TEXTURE добавляет префикс maps/, если файла нет в VFS)
	resources = {
		-- detailTex = "maps/detail.png",
		-- specularTex = "maps/specular.png",
		-- splatDetailTex = "maps/splatdetail.png",
		-- splatDistrTex = "maps/splatdistr.png",
		-- splatDetailNormalTex1 = "maps/splatnormal1.png",
		-- splatDetailNormalTex2 = "maps/splatnormal2.png",
		-- splatDetailNormalTex3 = "maps/splatnormal3.png",
		-- splatDetailNormalTex4 = "maps/splatnormal4.png",
		-- splatDetailNormalDiffuseAlpha = false,
		-- grassBladeTex = "maps/grassblade.png",
		-- grassShadingTex = "maps/grassshading.png",
		-- skyReflectModTex = "maps/skyreflect.png",
		-- detailNormalTex = "maps/detailnormal.png",
		-- lightEmissionTex = "maps/emission.png",
		-- parallaxHeightTex = "maps/parallax.png",
	},

	splats = {
		texScales = { 0.02, 0.02, 0.02, 0.02 },
		texMults  = { 1.0, 1.0, 1.0, 1.0 },
	},

	atmosphere = {
		minWind = 5.0,
		maxWind = 25.0,
		fogStart = 0.1,
		fogEnd = 1.0,
		fogColor = { 0.7, 0.7, 0.8 },
		skyColor = { 0.1, 0.15, 0.7 },
		skyBox = "",
		skyAxisAngle = { 0.0, 0.0, 1.0, 0.0 },
		sunColor = { 1.0, 1.0, 1.0 },
		cloudColor = { 1.0, 1.0, 1.0 },
		cloudDensity = 0.5,
		fluidDensity = 0.3,
	},

	grass = {
		bladeWaveScale = 1.0,
		bladeWidth = 0.7,
		bladeHeight = 4.5,
		bladeAngle = 1.0,
		maxStrawsPerTurf = 150,
		bladeColor = { 0.10, 0.40, 0.10 },
	},

	lighting = {
		sunDir = { 0.0, 1.0, 2.0, 1.0 },
		groundAmbientColor = { 0.5, 0.5, 0.5 },
		groundDiffuseColor = { 0.5, 0.5, 0.5 },
		groundSpecularColor = { 0.1, 0.1, 0.1 },
		groundShadowDensity = 0.8,
		unitAmbientColor = { 0.4, 0.4, 0.4 },
		unitDiffuseColor = { 0.7, 0.7, 0.7 },
		unitSpecularColor = { 0.7, 0.7, 0.7 },
		unitShadowDensity = 0.8,
		specularExponent = 100.0,
	},

	water = {
		fluidDensity = 240.0,
		damage = 0.0,
		repeatX = 0.0,
		repeatY = 0.0,
		absorb = { 0.0, 0.0, 0.0 },
		baseColor = { 0.0, 0.0, 0.0 },
		minColor = { 0.0, 0.0, 0.0 },
		surfaceColor = { 0.75, 0.8, 0.85 },
		surfaceAlpha = 0.55,
		planeColor = { 0.0, 0.4, 0.0 },
		diffuseColor = { 1.0, 1.0, 1.0 },
		ambientFactor = 1.0,
		diffuseFactor = 1.0,
		specularFactor = 1.0,
		specularPower = 20.0,
		fresnelMin = 0.2,
		fresnelMax = 0.8,
		fresnelPower = 4.0,
		reflectionDistortion = 1.0,
		blurBase = 2.0,
		blurExponent = 1.5,
		perlinStartFreq = 8.0,
		perlinLacunarity = 3.0,
		perlinAmplitude = 0.9,
		windSpeed = 1.0,
		waveOffsetFactor = 0.0,
		waveLength = 0.15,
		waveFoamDistortion = 0.05,
		waveFoamIntensity = 0.5,
		causticsResolution = 75.0,
		causticsStrength = 0.08,
		shoreWaves = true,
		forceRendering = false,
	},

	sound = {
		preset = "default",
		passfilter = {
			gainlf = 1.0,
			gainhf = 1.0,
		},
		-- Внимание: sound.reverb в этой версии движка фактически не читается (см. docs/maps/mapinfo.md)
	},

	teams = {
		[0] = { startPos = { x = 512, z = 512 } },
		[1] = { startPos = { x = 1536, z = 1536 } },
	},

	terrainTypes = {
		[0] = {
			name = "Default",
			hardness = 1.0,
			receiveTracks = true,
			moveSpeeds = { tank = 1.0, kbot = 1.0, hover = 1.0, ship = 1.0 },
		},
		[1] = {
			name = "Slow Mud",
			hardness = 0.5,
			receiveTracks = true,
			moveSpeeds = { tank = 0.5, kbot = 0.7, hover = 1.0, ship = 1.0 },
		},
	},

	pfs = {
		qtpfsConstants = {
			layersPerUpdate = 5,
			maxTeamSearches = 25,
			minNodeSizeX = 8,
			minNodeSizeZ = 8,
			maxNodeDepth = 16,
			numSpeedModBins = 10,
			minSpeedModVal = 0.0,
			maxSpeedModVal = 2.0,
			maxNodesSearched = 0,
			maxRelativeNodesSearched = 0.0,
		},
	},
}

return mapinfo
