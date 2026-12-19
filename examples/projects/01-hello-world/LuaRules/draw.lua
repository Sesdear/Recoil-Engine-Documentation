-- Несинхронизированная точка входа LuaRules (draw.lua).
-- CSplitLuaHandle требует обе точки входа: без draw.lua LuaRules целиком
-- не инициализируется (rts/Lua/LuaHandleSynced.cpp).
-- Гаджеты загружаются тем же обработчиком; для synced-логики используется
-- gadgetHandler:IsSyncedCode().
VFS.Include("luagadgets/gadgets.lua", nil, VFS.BASE)
