"""GLSL shaders for Earth rendering."""

VERTEX_SHADER = """
#version 140
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
uniform mat4 p3d_ModelViewMatrix;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
out vec3 world_pos;
out vec3 view_normal;
out vec3 view_pos;

void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    uv = p3d_MultiTexCoord0;
    world_pos = (p3d_ModelMatrix * p3d_Vertex).xyz;
    view_normal = mat3(p3d_ModelViewMatrix) * p3d_Normal;
    view_pos = (p3d_ModelViewMatrix * p3d_Vertex).xyz;
}
"""

FRAGMENT_SHADER = """
#version 140
in vec2 uv;
in vec3 world_pos;
in vec3 view_normal;
in vec3 view_pos;
out vec4 fragColor;

// Grid line using sin() to avoid mod() discontinuities
float gridLine(float coord, float spacing) {
    float s = sin(coord * 3.14159265 / spacing);
    float ds = fwidth(coord) * 3.14159265 / spacing;
    ds = min(ds, 0.5);
    return 1.0 - smoothstep(0.0, ds, abs(s));
}

void main() {
    vec3 ocean = vec3(0.1, 0.2, 0.4);
    vec3 grid_color = vec3(0.0, 0.8, 0.8);
    vec3 equator_color = vec3(1.0, 1.0, 0.0);
    vec3 meridian_color = vec3(1.0, 0.5, 0.0);
    vec3 horizon_color = vec3(1.0, 0.0, 0.0);

    // Convert UV to lat/lon in degrees
    float lon = uv.x * 360.0;
    float lat = (uv.y - 0.5) * 180.0;

    // Calculate edge factor based on view angle
    vec3 view_dir = normalize(-view_pos);
    vec3 normal = normalize(view_normal);
    float edge_factor = abs(dot(normal, view_dir));

    // Horizon line
    float pixels = 4.0;
    float edge_width = fwidth(edge_factor) * pixels;
    edge_width = clamp(edge_width, 0.005, 0.1);
    float horizon_line = 1.0 - smoothstep(0.0, edge_width, edge_factor);

    // Grid lines using sin() - no mod() discontinuities
    float lat_line = gridLine(lat, 10.0);
    float lon_line = gridLine(lon, 15.0);

    // Special lines: equator and prime meridian
    // Clamp width to prevent explosion near edges
    float lat_width = clamp(fwidth(lat) * 2.5, 0.0, 2.0);
    float lon_width = clamp(fwidth(lon) * 2.5, 0.0, 2.0);
    float equator = 1.0 - smoothstep(0.0, lat_width * 2.0, abs(lat));
    float prime_meridian = 1.0 - smoothstep(0.0, lon_width * 2.0, abs(lon));
    float anti_meridian = 1.0 - smoothstep(0.0, lon_width * 2.0, abs(lon - 180.0));

    // Combine
    vec3 col = ocean;
    col = mix(col, grid_color, max(lat_line, lon_line) * 0.8);
    col = mix(col, equator_color, equator);
    col = mix(col, meridian_color, max(prime_meridian, anti_meridian));
    col = mix(col, horizon_color, horizon_line);

    fragColor = vec4(col, 1.0);
}
"""
