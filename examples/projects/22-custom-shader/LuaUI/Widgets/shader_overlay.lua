-- Виджет пользовательского GLSL-шейдера.
-- Использует современные VAO/VBO (gl.GetVBO/gl.GetVAO) и gl.CreateShader
-- с #version 420. Шейдеры лежат в shaders/overlay.vert.glsl и
-- shaders/overlay.frag.glsl и загружаются через VFS.LoadFile.
--
-- Ограничения:
--   * gl.* отсутствует в headless-сборке и при выключенном LuaShaders;
--   * gl.UseShader/gl.Uniform допустимы только в Draw*-callin (или в
--     gl.ActiveShader для не-draw контекста);
--   * gl.GetVBO/gl.GetVAO требуют поддержки GL_ARB_vertex_buffer_object,
--     GL_ARB_vertex_array_object и др. (возвращают nil при отсутствии).
-- F9 скрывает/показывает эффект; состояние хранится в конфиге.

function widget:GetInfo()
	return {
		name = "GLSL Overlay Demo",
		desc = "Полноэкранный шейдерный оверлей на GLSL 420 (F9 — вкл/выкл).",
		author = "Recoil Engine Documentation",
		date = "2026-12-19",
		license = "GPL-3.0-or-later",
		layer = -100,
		enabled = true,
	}
end

local CONFIG_KEY = "shader_overlay_enabled"
local VERT_PATH = "shaders/overlay.vert.glsl"
local FRAG_PATH = "shaders/overlay.frag.glsl"

local enabled = true
local elapsed = 0
local intensity = 0.65
local toggleKey = nil

local shaderID = nil
local vbo = nil
local vao = nil

local function Goodbye(reason)
	Spring.Echo("[shader-overlay] " .. reason)
	if widgetHandler and widgetHandler.RemoveWidget then
		widgetHandler:RemoveWidget()
	end
end

local function CleanupGL()
	if vao then
		vao:Delete()
		vao = nil
	end
	if vbo then
		vbo:Delete()
		vbo = nil
	end
	if shaderID then
		gl.DeleteShader(shaderID)
		shaderID = nil
	end
end

local function InitGL()
	if not gl.CreateShader or not gl.GetVBO or not gl.GetVAO then
		return false, "GL API недоступен (headless/LuaShaders=false?)"
	end

	local vertSrc = VFS.LoadFile(VERT_PATH)
	local fragSrc = VFS.LoadFile(FRAG_PATH)
	if not vertSrc or not fragSrc then
		return false, "не удалось прочитать GLSL-файлы через VFS.LoadFile"
	end

	shaderID = gl.CreateShader({
		vertex = vertSrc,
		fragment = fragSrc,
		uniformFloat = {
			u_time = 0.0,
			u_intensity = intensity,
			u_tint = { 0.25, 0.85, 0.95, 1.0 },
		},
	})
	if not shaderID then
		return false, "компиляция/линковка шейдера не удалась: " .. tostring(gl.GetShaderLog())
	end

	-- Полноэкранный quad: 4 вершины, атрибут 0 = clip-space позиция (vec2),
	-- атрибут 1 = UV (vec2). Формат interleaved: x y u v на вершину.
	vbo = gl.GetVBO(GL.ARRAY_BUFFER, false)
	if not vbo then
		CleanupGL()
		return false, "gl.GetVBO вернул nil"
	end
	vbo:Define(4, {
		{ id = 0, name = "a_pos", size = 2 },
		{ id = 1, name = "a_uv", size = 2 },
	})
	vbo:Upload({
		-1.0, -1.0, 0.0, 0.0,
		 1.0, -1.0, 1.0, 0.0,
		-1.0,  1.0, 0.0, 1.0,
		 1.0,  1.0, 1.0, 1.0,
	})

	vao = gl.GetVAO()
	if not vao then
		CleanupGL()
		return false, "gl.GetVAO вернул nil"
	end
	vao:AttachVertexBuffer(vbo)
	return true
end

function widget:Initialize()
	enabled = Spring.GetConfigInt(CONFIG_KEY, 1) ~= 0
	toggleKey = Spring.GetKeyCode("f9")

	local ok, err = InitGL()
	if not ok then
		CleanupGL()
		Goodbye(err)
		return
	end
	Spring.Echo("[shader-overlay] initialized: GLSL overlay ready (F9 toggles)")
end

function widget:Shutdown()
	CleanupGL()
	Spring.Echo("[shader-overlay] shutdown")
end

function widget:KeyPress(key, mods, isRepeat)
	if key == toggleKey and not isRepeat then
		enabled = not enabled
		Spring.SetConfigInt(CONFIG_KEY, enabled and 1 or 0)
		Spring.Echo("[shader-overlay] effect " .. (enabled and "enabled" or "disabled"))
		return true
	end
	return false
end

function widget:Update(dt)
	elapsed = elapsed + (dt or 0)
end

function widget:DrawScreen(viewSizeX, viewSizeY)
	if not enabled or not shaderID or not vao then
		return
	end

	-- GL-состояние: прозрачное наложение поверх кадра, без depth-теста.
	gl.UseShader(shaderID)
	gl.Uniform("u_time", elapsed)
	gl.Uniform("u_intensity", intensity)
	gl.DepthTest(false)
	gl.Blending(GL.SRC_ALPHA, GL.ONE_MINUS_SRC_ALPHA)

	vao:DrawArrays(GL.TRIANGLE_STRIP, 4)

	gl.UseShader(0)
	gl.Blending(false)
	gl.DepthTest(false)
	gl.Color(1.0, 1.0, 1.0, 1.0)
end
