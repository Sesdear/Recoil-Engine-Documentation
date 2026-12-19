-- Минимальный пример собственных mod rules.
-- Движок читает gamedata/modrules.lua в CModInfo::Init()
-- (rts/Sim/Misc/ModInfo.cpp). В basecontent есть fallback-версия, которая
-- разбирает legacy modrules.tdf; этот файл её переопределяет.
-- Все поля необязательны и читаются через SubTable с значениями по умолчанию.
return {
	construction = {
		constructionDecay = false,
	},
}
