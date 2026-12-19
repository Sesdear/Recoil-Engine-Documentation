-- Металлоэкстрактор (проект 12-resource-extractor).
-- extractsMetal > 0 + непустой yardmap => IsExtractorUnit() и IsBuildingUnit().
-- Добыча считается по металл-карте в радиусе mapinfo.extractorRadius (500 по умолчанию).
return {
	mex = {
		name        = "mex",
		humanname   = "Metal Extractor",
		description = "Добывает металл из металл-карты (extractsMetal = 0.001).",

		objectname  = "mex.s3o",
		script      = "none.lua",

		health    = 500,
		metalcost = 60,
		energycost = 20,
		buildtime = 8,
		mass      = 500,

		sightdistance = 300,
		footprintx    = 2,
		footprintz    = 2,
		yardmap       = "oo oo",

		canmove   = false,
		canattack = false,

		extractsmetal    = 0.001,
		energyuse        = 3, -- условный расход энергии при activated
		activatewhenbuilt = true,
		onoffable        = true,

		collisionvolumetype    = "box",
		collisionvolumescales  = "18 22 18",
		collisionvolumeoffsets = "0 11 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "metal_extractor",
		},
	},
}
