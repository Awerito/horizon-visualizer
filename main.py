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
    time,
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
        loadPrcFileData("", "multisamples 4")

        self.app = Ursina(title="Earth Curvature Visualization", borderless=False)
        window.color = color.black
        window.fps_counter.enabled = True

        self.setup_earth()
        self.setup_camera()
        self.setup_ui()

        self.camera_pitch = 0
        self.camera_yaw = 0

        # Lock mouse for FPS controls
        mouse.locked = True
        mouse.visible = False

    def setup_earth(self):
        """Create Earth sphere with grid texture."""
        from ursina import Mesh

        # Create high-res sphere mesh
        subdivisions = 64
        vertices = []
        uvs = []
        triangles = []

        for i in range(subdivisions + 1):
            lat = math.pi * (i / subdivisions - 0.5)  # -pi/2 to pi/2
            for j in range(subdivisions + 1):
                lon = 2 * math.pi * j / subdivisions  # 0 to 2pi

                x = math.cos(lat) * math.cos(lon)
                y = math.sin(lat)
                z = math.cos(lat) * math.sin(lon)

                vertices.append((x * EARTH_RADIUS, y * EARTH_RADIUS, z * EARTH_RADIUS))
                uvs.append((j / subdivisions, i / subdivisions))

        # Create triangles
        for i in range(subdivisions):
            for j in range(subdivisions):
                p1 = i * (subdivisions + 1) + j
                p2 = p1 + 1
                p3 = p1 + subdivisions + 1
                p4 = p3 + 1

                triangles.append((p1, p2, p3))
                triangles.append((p2, p4, p3))

        mesh = Mesh(vertices=vertices, triangles=triangles, uvs=uvs)
        self.earth = Entity(
            model=mesh,
            texture="earth_grid.png",
            position=(0, 0, 0),
            double_sided=False,
        )
        # Enable backface culling
        self.earth.setTwoSided(False)

    def setup_camera(self):
        """Initialize camera at Moon distance."""
        self.camera_distance = 384400 / SCALE + EARTH_RADIUS
        camera.position = (0, 0, -self.camera_distance)
        camera.look_at(self.earth)
        camera.fov = 60
        self.base_speed = 50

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
            text="Mouse: Look | Scroll: Zoom | R: Reset | ESC: Unlock mouse | Q: Quit",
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
        dist = math.sqrt(
            camera.position.x ** 2
            + camera.position.y ** 2
            + camera.position.z ** 2
        )
        altitude_units = dist - EARTH_RADIUS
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
        altitude = self.get_altitude_km()

        # Dynamic speed based on altitude
        speed_multiplier = max(1, altitude / 100)
        move_speed = self.base_speed * speed_multiplier * time.dt

        # Movement controls
        if held_keys["w"] or held_keys["up arrow"]:
            self.camera_distance -= move_speed
        if held_keys["s"] or held_keys["down arrow"]:
            self.camera_distance += move_speed

        # Rotation around Earth with A/D
        if held_keys["a"] or held_keys["left arrow"]:
            self.rotation_angle += 50 * time.dt
        if held_keys["d"] or held_keys["right arrow"]:
            self.rotation_angle -= 50 * time.dt

        # FPS mouse look
        self.camera_yaw += mouse.velocity[0] * 50
        self.camera_pitch -= mouse.velocity[1] * 50
        self.camera_pitch = max(-89, min(89, self.camera_pitch))

        # Reset
        if held_keys["r"]:
            self.camera_distance = 384400 / SCALE + EARTH_RADIUS
            self.camera_pitch = 0
            self.camera_yaw = 0

        # Clamp minimum distance
        min_distance = EARTH_RADIUS + 0.001
        self.camera_distance = max(min_distance, self.camera_distance)

        # Camera at distance on Z+, looking at origin (Z-)
        camera.position = Vec3(0, 0, self.camera_distance)
        camera.rotation_x = self.camera_pitch
        camera.rotation_y = 180 + self.camera_yaw

        # Update atmospheric fog
        self.update_fog()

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
