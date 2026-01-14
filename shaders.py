"""GLSL shaders for Earth rendering."""

VERTEX_SHADER = """
#version 140
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelViewMatrix;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
out vec3 view_normal;
out vec3 view_pos;

void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    uv = p3d_MultiTexCoord0;
    view_normal = mat3(p3d_ModelViewMatrix) * p3d_Normal;
    view_pos = (p3d_ModelViewMatrix * p3d_Vertex).xyz;
}
"""

FRAGMENT_SHADER = """
#version 140
in vec2 uv;
in vec3 view_normal;
in vec3 view_pos;
out vec4 fragColor;

float gridLine(float coord, float spacing) {
    // Distance to nearest grid line in coordinate units
    float dist = abs(fract(coord / spacing - 0.5) - 0.5) * spacing;
    // Convert to screen-space (pixels) by dividing by fwidth
    float fw = fwidth(coord);
    float screenDist = dist / max(fw, 0.0001);
    // 1 pixel line with 1.5 pixel anti-alias
    return 1.0 - smoothstep(0.5, 2.0, screenDist);
}

void main() {
    vec3 ocean = vec3(0.1, 0.2, 0.4);
    vec3 grid_color = vec3(0.0, 0.8, 0.8);
    vec3 equator_color = vec3(1.0, 1.0, 0.0);
    vec3 meridian_color = vec3(1.0, 0.5, 0.0);
    vec3 horizon_color = vec3(1.0, 0.0, 0.0);

    float lon = uv.x * 360.0;
    float lat = (uv.y - 0.5) * 180.0;

    vec3 view_dir = normalize(-view_pos);
    vec3 normal = normalize(view_normal);
    float edge_factor = abs(dot(normal, view_dir));

    float horizon_line = 1.0 - smoothstep(0.01, 0.03, edge_factor);

    float lat_line = gridLine(lat, 10.0);
    float lon_line = gridLine(lon, 15.0);
    float equator = gridLine(lat, 180.0);
    float prime_meridian = gridLine(lon, 360.0);
    float anti_meridian = gridLine(lon - 180.0, 360.0);

    vec3 col = ocean;
    col = mix(col, grid_color, max(lat_line, lon_line));
    col = mix(col, equator_color, equator);
    col = mix(col, meridian_color, max(prime_meridian, anti_meridian));
    col = mix(col, horizon_color, horizon_line);

    fragColor = vec4(col, 1.0);
}
"""
