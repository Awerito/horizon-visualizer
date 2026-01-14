"""
Earth curvature visualization demo.

Shows how apparent curvature changes with altitude, with real-world landmarks.
Controls:
    Scroll: Zoom in/out
    Right-click + drag: Look around
    A/D: Rotate around Earth
    R: Reset to starting position
    ESC: Quit
"""

from ursina import (
    Ursina,
    Entity,
    camera,
    color,
    held_keys,
    Text,
    window,
    Vec3,
    mouse,
    scene,
)
import math

# Scale: 1 unit = 100 km
EARTH_RADIUS_KM = 6371
SCALE = 100  # km per unit
EARTH_RADIUS = EARTH_RADIUS_KM / SCALE  # ~63.71 units

# Landmarks in km altitude (above sea level)
LANDMARKS = [
    (384400, "Moon orbit", color.white),
    (35786, "Geostationary satellites", color.yellow),
    (20200, "GPS satellites", color.orange),
    (400, "ISS - International Space Station", color.cyan),
    (100, "Karman line - Edge of space", color.violet),
    (35, "Felix Baumgartner jump", color.red),
    (12, "Commercial aircraft cruise", color.lime),
    (8.848, "Mount Everest summit", color.white),
    (0.828, "Burj Khalifa top", color.gold),
    (0, "Sea level - You are here", color.azure),
]


class EarthCurvatureDemo:
    def __init__(self):
        # Enable antialiasing
        from panda3d.core import loadPrcFileData

        loadPrcFileData("", "framebuffer-multisample 1")
        loadPrcFileData("", "multisamples 8")

        self.app = Ursina(title="Earth Curvature Visualization", borderless=False)
        window.color = color.black
        window.fps_counter.enabled = True

        self.setup_earth()
        self.setup_horizon_circle()
        self.setup_camera()
        self.setup_ui()

        self.camera_pitch = 0  # 0 = horizonte, +90 = cielo, -90 = suelo
        self.camera_yaw = 0

        # Lock mouse for FPS controls
        mouse.locked = True
        mouse.visible = False

    def setup_earth(self):
        """Create Earth sphere with procedural grid shader."""
        from ursina import Mesh, Shader

        # Procedural grid shader - infinitely scalable
        grid_shader = Shader(
            vertex="""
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
            """,
            fragment="""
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
                // Clamp max only to avoid explosion, no minimum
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

                // Horizon line: draw red line exactly at the visible edge
                // Width in pixels (roughly), no fixed threshold
                float pixels = 4.0;
                float edge_width = fwidth(edge_factor) * pixels;
                // Clamp to ensure visibility at all zoom levels
                edge_width = clamp(edge_width, 0.005, 0.1);
                float horizon_line = 1.0 - smoothstep(0.0, edge_width, edge_factor);

                // Fade out grid lines near the edge (horizon)
                float line_fade = smoothstep(0.05, 0.2, edge_factor);

                // Grid lines using sin() - no mod() discontinuities
                float lat_line = gridLine(lat, 10.0);
                float lon_line = gridLine(lon, 15.0);

                // Special lines: equator and prime meridian
                // Only clamp max to prevent explosion, no minimum
                float lat_width = min(fwidth(lat) * 2.5, 5.0);
                float lon_width = min(fwidth(lon) * 2.5, 5.0);
                float equator = 1.0 - smoothstep(0.0, lat_width * 2.0, abs(lat));
                float prime_meridian = 1.0 - smoothstep(0.0, lon_width * 2.0, abs(lon));
                float anti_meridian = 1.0 - smoothstep(0.0, lon_width * 2.0, abs(lon - 180.0));

                // Apply edge fade to grid lines (but not horizon)
                lat_line *= line_fade;
                lon_line *= line_fade;
                equator *= line_fade;
                prime_meridian *= line_fade;
                anti_meridian *= line_fade;

                // Combine
                vec3 col = ocean;
                col = mix(col, grid_color, max(lat_line, lon_line) * 0.8);
                col = mix(col, equator_color, equator);
                col = mix(col, meridian_color, max(prime_meridian, anti_meridian));
                col = mix(col, horizon_color, horizon_line);

                fragColor = vec4(col, 1.0);
            }
            """,
        )

        # Create sphere mesh with UVs and normals
        subdivisions = 256  # Higher resolution for smooth edges
        vertices = []
        normals = []
        uvs = []
        triangles = []

        for i in range(subdivisions + 1):
            lat = math.pi * (i / subdivisions - 0.5)
            for j in range(subdivisions + 1):
                lon = 2 * math.pi * j / subdivisions
                x = math.cos(lat) * math.cos(lon)
                y = math.sin(lat)
                z = math.cos(lat) * math.sin(lon)
                vertices.append((x * EARTH_RADIUS, y * EARTH_RADIUS, z * EARTH_RADIUS))
                normals.append((x, y, z))  # Normal is just the unit vector for a sphere
                uvs.append((j / subdivisions, i / subdivisions))

        for i in range(subdivisions):
            for j in range(subdivisions):
                p1 = i * (subdivisions + 1) + j
                p2 = p1 + 1
                p3 = p1 + subdivisions + 1
                p4 = p3 + 1
                triangles.append((p1, p2, p3))
                triangles.append((p2, p4, p3))

        mesh = Mesh(vertices=vertices, triangles=triangles, uvs=uvs, normals=normals)
        self.earth = Entity(
            model=mesh,
            shader=grid_shader,
            position=(0, 0, 0),
            rotation_x=-90,  # Rotate so equator is under camera (on Y axis)
            double_sided=True,
        )

    def setup_horizon_circle(self):
        """Horizon is now drawn in the shader - this is kept for compatibility."""
        self.horizon_visible = True

    def update_horizon_circle(self):
        """Horizon is now drawn in the shader - nothing to update."""
        pass

    def setup_camera(self):
        """Initialize camera at Moon distance."""
        self.camera_distance = 384400 / SCALE + EARTH_RADIUS
        camera.position = (0, 0, -self.camera_distance)
        camera.look_at(self.earth)
        camera.fov = 60
        # Dynamic clip planes set in update() based on altitude

        # Atmospheric fog
        from panda3d.core import Fog
        self.fog = Fog("atmospheric")
        self.fog.setColor(0.05, 0.05, 0.1)
        self.update_fog()

    def setup_ui(self):
        """Create HUD elements."""
        self.altitude_text = Text(
            text="",
            position=(-0.85, 0.45),
            scale=1.5,
            color=color.white,
        )

        self.landmark_text = Text(
            text="",
            position=(-0.85, 0.38),
            scale=1.2,
            color=color.yellow,
        )

        self.info_text = Text(
            text="",
            position=(-0.85, 0.30),
            scale=1,
            color=color.light_gray,
        )

        self.controls_text = Text(
            text="Mouse: Look | Scroll: Zoom | R: Reset | ESC: Mouse | Q: Quit",
            position=(-0.85, -0.45),
            scale=0.7,
            color=color.gray,
        )

        self.curvature_text = Text(
            text="",
            position=(0.3, 0.45),
            scale=1,
            color=color.cyan,
        )

    def get_altitude_km(self):
        """Calculate current altitude above Earth surface in km."""
        # With floating origin, use camera_distance directly
        altitude_units = self.camera_distance - EARTH_RADIUS
        return altitude_units * SCALE

    def update_fog(self):
        """Update fog based on altitude for realistic visibility."""
        altitude = self.get_altitude_km()

        if altitude < 100:
            # Below 100km: atmospheric visibility ~30-50km
            visibility_km = 40
            visibility_units = visibility_km / SCALE
            self.fog.setLinearRange(0, visibility_units)
            scene.setFog(self.fog)
        elif altitude < 1000:
            # Thin atmosphere, longer visibility
            visibility_km = 200 + altitude
            visibility_units = visibility_km / SCALE
            self.fog.setLinearRange(0, visibility_units)
            scene.setFog(self.fog)
        else:
            # Space - no fog
            scene.clearFog()

    def get_current_landmark(self, altitude_km):
        """Find the closest landmark to current altitude."""
        closest = None
        min_diff = float("inf")

        for alt, name, col in LANDMARKS:
            diff = abs(altitude_km - alt)
            if diff < min_diff:
                min_diff = diff
                closest = (alt, name, col)

        return closest

    def calculate_horizon_distance(self, altitude_km):
        """Calculate distance to horizon from current altitude."""
        r = EARTH_RADIUS_KM
        h = altitude_km
        if h <= 0:
            return 0
        return math.sqrt(2 * r * h + h * h)

    def calculate_visible_angle(self, altitude_km):
        """Calculate the angle of Earth visible from current altitude."""
        if altitude_km <= 0:
            return 0
        r = EARTH_RADIUS_KM
        h = altitude_km
        sin_angle = r / (r + h)
        angle = math.asin(sin_angle)
        visible_degrees = 2 * (90 - math.degrees(angle))
        return visible_degrees

    def format_distance(self, km):
        """Format distance nicely."""
        if km >= 1000:
            return f"{km:,.0f} km"
        elif km >= 1:
            return f"{km:.1f} km"
        else:
            return f"{km * 1000:.0f} m"

    def update(self):
        """Called every frame."""
        # FPS mouse look
        self.camera_yaw += mouse.velocity[0] * 50
        self.camera_pitch -= mouse.velocity[1] * 50
        self.camera_pitch = max(-89, min(89, self.camera_pitch))

        # Reset
        if held_keys["r"]:
            self.camera_distance = 384400 / SCALE + EARTH_RADIUS
            self.camera_pitch = 0
            self.camera_yaw = 0

        # Clamp minimum distance (at least 10m above surface)
        min_distance = EARTH_RADIUS + 0.0001  # 10m
        self.camera_distance = max(min_distance, self.camera_distance)

        # FLOATING ORIGIN: Camera always at (0,0,0), Earth moves down
        # This avoids float precision issues at large distances
        altitude_units = self.camera_distance - EARTH_RADIUS

        camera.position = Vec3(0, 0, 0)
        # Move Earth so its SURFACE is at -altitude_units (not center)
        self.earth.position = Vec3(0, -(altitude_units + EARTH_RADIUS), 0)

        # Dynamic clip planes based on altitude
        # Keep far/near ratio under 100,000 for good depth precision
        altitude_km = altitude_units * SCALE
        if altitude_km < 1:
            # 1m to 200km (horizon ~5km at 2m, but allow looking up)
            camera.clip_plane_near = 0.00001  # 1m
            camera.clip_plane_far = 2  # 200km
        elif altitude_km < 100:
            # 10m to 2000km
            camera.clip_plane_near = 0.0001  # 10m
            camera.clip_plane_far = 20  # 2000km
        elif altitude_km < 1000:
            # 100m to 20000km (Earth diameter)
            camera.clip_plane_near = 0.001  # 100m
            camera.clip_plane_far = 200  # 20000km
        elif altitude_km < 50000:
            # 1km to 200000km
            camera.clip_plane_near = 0.01  # 1km
            camera.clip_plane_far = 2000  # 200000km
        else:
            # 10km to 1000000km (past Moon)
            camera.clip_plane_near = 0.1  # 10km
            camera.clip_plane_far = 10000  # 1000000km

        # Orientation: standing on surface, ground is DOWN (-Y), horizon is horizontal
        camera.rotation_x = 90 + self.camera_pitch
        camera.rotation_y = self.camera_yaw
        camera.rotation_z = 0

        # Update atmospheric fog
        self.update_fog()

        # Update horizon visualization
        self.update_horizon_circle()

        # Update UI
        altitude = self.get_altitude_km()
        self.altitude_text.text = f"Altitude: {self.format_distance(altitude)}"

        landmark = self.get_current_landmark(altitude)
        if landmark:
            self.landmark_text.text = f"Near: {landmark[1]}"
            self.landmark_text.color = landmark[2]

        horizon_dist = self.calculate_horizon_distance(altitude)
        visible_angle = self.calculate_visible_angle(altitude)

        self.info_text.text = f"Horizon distance: {self.format_distance(horizon_dist)}"

        if altitude > 0:
            earth_fraction = visible_angle / 360 * 100
            self.curvature_text.text = (
                f"Visible Earth arc: {visible_angle:.1f} deg\n"
                f"({earth_fraction:.2f}% of circumference)\n\n"
                f"At aircraft altitude (12km):\n"
                f"  - Horizon: ~391 km away\n"
                f"  - Visible arc: ~7 deg\n"
                f"  - Curvature: barely visible\n\n"
                f"You need ~100km+ altitude\n"
                f"to clearly see curvature"
            )
        else:
            self.curvature_text.text = "On surface: horizon ~5km away"

    def input(self, key):
        """Handle input events."""
        # Zoom as percentage of current distance (3% per scroll tick)
        zoom_factor = 0.03

        if key == "scroll up":
            self.camera_distance *= (1 - zoom_factor)
        elif key == "scroll down":
            self.camera_distance *= (1 + zoom_factor)
        elif key == "escape":
            mouse.locked = not mouse.locked
            mouse.visible = not mouse.locked
        elif key == "h":
            # Toggle horizon visualization (now in shader - could add uniform later)
            pass
        elif key == "q":
            self.app.quit()

    def run(self):
        """Start the application."""
        updater = Entity()
        updater.update = self.update
        updater.input = self.input

        self.app.run()


if __name__ == "__main__":
    demo = EarthCurvatureDemo()
    demo.run()
