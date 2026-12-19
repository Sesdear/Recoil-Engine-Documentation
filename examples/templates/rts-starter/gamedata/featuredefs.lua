-- FeatureDef-таблица шаблона RTS Starter.
-- Загружается через gamedata/defs.lua -> LoadDefs('featureDefs').
-- Поля читаются FeatureDefHandler::CreateFeatureDef()
-- (rts/Sim/Features/FeatureDefHandler.cpp).
local featureDefs = {
	starter_rock = {
		description           = "Стартовый камень (можно переработать).",
		object                = "starter_rock.s3o",
		metal                 = 25,
		energy                = 0,
		damage                = 250, -- здоровье feature
		reclaimable           = true,
		reclaimtime           = 30,
		smoketime             = 200,
		footprintx            = 2,
		footprintz            = 2,
		blocking              = true,
		collisionvolumescales = "26 18 26",
		collisionvolumetype   = "box",
	},
}

return featureDefs
