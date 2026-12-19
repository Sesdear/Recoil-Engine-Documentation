-- Правила матча для шаблона RTS Starter.
-- Читается CModInfo::Init() из rts/Sim/Misc/ModInfo.cpp.
-- Здесь переопределяем только то, что важно для шаблона; остальные
-- параметры получают встроенные значения по умолчанию.
return {
	construction = {
		constructionDecay = false,
	},
}
