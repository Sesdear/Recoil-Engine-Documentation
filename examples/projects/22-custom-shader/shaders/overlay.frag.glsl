#version 420

// Экранный эффект: мягкая виньетка, сканлайны и бегущая волна.
// u_time обновляется из LuaUI через gl.Uniform, u_intensity масштабирует
// прозрачность, u_tint задаёт базовый оттенок.
in vec2 v_uv;
out vec4 fragColor;

uniform float u_time;
uniform float u_intensity;
uniform vec4 u_tint;

void main() {
	vec2 p = v_uv * 2.0 - 1.0;
	float radius = length(p);

	float vignette = smoothstep(0.55, 1.25, radius);
	float scan = 0.5 + 0.5 * sin(v_uv.y * 240.0 + u_time * 4.0);
	float sweep = 0.5 + 0.5 * sin(u_time * 1.3 - v_uv.x * 6.0);
	float pulse = mix(scan, sweep, 0.35);

	float alpha = (vignette * 0.35 + (1.0 - scan) * 0.05 + pulse * 0.03) * u_intensity;
	vec3 color = mix(u_tint.rgb, vec3(0.65, 1.0, 0.95), pulse * 0.25);
	fragColor = vec4(color, clamp(alpha, 0.0, 0.85));
}
