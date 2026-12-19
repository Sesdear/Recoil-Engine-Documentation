#version 420

// Полноэкранный прямоугольник в clip-space: VAO/VBO из LuaUI-виджета
// передаёт позиции и UV через атрибуты 0 и 1.
layout(location = 0) in vec2 a_pos;
layout(location = 1) in vec2 a_uv;

out vec2 v_uv;

void main() {
	v_uv = a_uv;
	gl_Position = vec4(a_pos, 0.0, 1.0);
}
