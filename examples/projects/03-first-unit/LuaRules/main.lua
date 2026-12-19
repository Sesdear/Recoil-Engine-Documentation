-- Синхронизированная точка входа LuaRules.
-- Движок загружает этот файл с режимом VFS.GAME .. VFS.BASE (rts/Lua/LuaRules.cpp).
-- Подключаем стандартный обработчик гаджетов из basecontent
-- (cont/base/springcontent/LuaGadgets/gadgets.lua).
VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
