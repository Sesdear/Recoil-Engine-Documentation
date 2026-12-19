-- UnitDef проекта 04-first-unit-model.
-- Демонстрирует модель S3O из двух pieces (base + top), текстуру,
-- collisionVolume и getter'ы radius/height, которые движок берёт из S3O.
return {
	model_unit = {
		name        = "model_unit",
		humanname   = "Model Unit",
		description = "Демонстрационный юнит с процедурной S3O-моделью из двух pieces.",

		objectname  = "model_unit.s3o",
		script      = "none.lua",

		health      = 420,
		metalcost   = 70,
		energycost  = 30,
		buildtime   = 8,
		mass        = 70,

		sightdistance = 360,
		footprintx    = 2,
		footprintz    = 2,

		canmove     = false,
		canattack   = false,
		canguard    = false,
		canpatrol   = false,
		canrepeat   = false,
		reclaimable = false,
		repairable  = false,
		capturable  = false,

		-- Объём коллизии/выделения (elmo), центр по Y = 13.
		collisionvolumetype    = "box",
		collisionvolumescales  = "30 26 36",
		collisionvolumeoffsets = "0 13 0",

		explodeas      = "noweapon",
		selfdestructas = "noweapon",

		customparams = {
			role = "model_demo",
		},
	},
}
