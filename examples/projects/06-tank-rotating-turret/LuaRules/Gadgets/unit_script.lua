-- Загрузчик штатного Lua Unit Script framework из basecontent.
-- UNITSCRIPT_DIR — каталог, в котором framework ищет scripts/*.lua.
-- Эквивалент обёртки из RecoilExampleMod: include("luagadgets/gadgets/unit_script.lua").
UNITSCRIPT_DIR = "scripts/"
return VFS.Include("luagadgets/gadgets/unit_script.lua", gadget, VFS.BASE)
