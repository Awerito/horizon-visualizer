"""Main application class."""

import math

from ursina import (
    Ursina,
    Entity,
    camera,
    color,
    held_keys,
    window,
    Vec3,
    mouse,
    scene,
)
from panda3d.core import Fog, loadPrcFileData, Vec3 as PandaVec3, RenderModeAttrib

from constants import EARTH_RADIUS, EARTH_RADIUS_KM, SCALE
from earth import create_earth
from ui import HUD, Minimap


class EarthCurvatureDemo:
    """Main application for Earth curvature visualization."""

    def __init__(self):
        # Enable antialiasing
        loadPrcFileData("", "framebuffer-multisample 1")
        loadPrcFileData("", "multisamples 8")

        self.app = Ursina(title="Earth Curvature Visualization", borderless=False)
        window.color = color.black
        window.fps_counter.enabled = True

        self.earth = create_earth()
        self.hud = HUD()
        self.minimap = Minimap()
        self._setup_camera()
        self._setup_fog()

        self.camera_pitch = 0
        self.camera_yaw = 0
        self.wireframe = False

        mouse.locked = True
        mouse.visible = False

    def _setup_camera(self):
        """Initialize camera at Moon distance."""
        self.camera_distance = 384400 / SCALE + EARTH_RADIUS
        camera.position = (0, 0, -self.camera_distance)
        camera.look_at(self.earth)
        camera.fov = 60

    def _setup_fog(self):
        """Setup atmospheric fog."""
        self.fog = Fog("atmospheric")
        self.fog.setColor(0.05, 0.05, 0.1)

    def _update_fog(self, altitude_km):
        """Update fog based on altitude."""
        if altitude_km < 100:
            visibility_km = 40
            visibility_units = visibility_km / SCALE
            self.fog.setLinearRange(0, visibility_units)
            scene.setFog(self.fog)
        elif altitude_km < 1000:
            visibility_km = 200 + altitude_km
            visibility_units = visibility_km / SCALE
            self.fog.setLinearRange(0, visibility_units)
            scene.setFog(self.fog)
        else:
            scene.clearFog()

    def _update_clip_planes(self, altitude_km):
        """Set clip planes based on altitude for depth precision."""
        if altitude_km < 1:
            camera.clip_plane_near = 0.00001  # 1m
            camera.clip_plane_far = 2  # 200km
        elif altitude_km < 100:
            camera.clip_plane_near = 0.0001  # 10m
            camera.clip_plane_far = 20  # 2000km
        elif altitude_km < 1000:
            camera.clip_plane_near = 0.001  # 100m
            camera.clip_plane_far = 200  # 20000km
        elif altitude_km < 50000:
            camera.clip_plane_near = 0.01  # 1km
            camera.clip_plane_far = 2000  # 200000km
        else:
            camera.clip_plane_near = 0.1  # 10km
            camera.clip_plane_far = 10000  # 1000000km

    def _get_altitude_km(self):
        """Get current altitude in km."""
        altitude_units = self.camera_distance - EARTH_RADIUS
        return altitude_units * SCALE

    def _calculate_horizon_distance(self, altitude_km):
        """Calculate distance to horizon."""
        if altitude_km <= 0:
            return 0
        r = EARTH_RADIUS_KM
        h = altitude_km
        return math.sqrt(2 * r * h + h * h)

    def _calculate_visible_angle(self, altitude_km):
        """Calculate visible Earth arc angle."""
        if altitude_km <= 0:
            return 0
        r = EARTH_RADIUS_KM
        h = altitude_km
        sin_angle = r / (r + h)
        angle = math.asin(sin_angle)
        return 2 * (90 - math.degrees(angle))

    def _get_expected_tess_level(self, altitude_units):
        """Calculate expected tessellation level (mirrors shader logic)."""
        rel_dist = altitude_units / EARTH_RADIUS

        # Thresholds: 10m, 100m, 1km, 10km, 100km, 1000km
        if rel_dist < 0.0000016:
            return 64
        elif rel_dist < 0.000016:
            t = (rel_dist - 0.0000016) / 0.0000144
            return int(64 + (48 - 64) * t)
        elif rel_dist < 0.00016:
            t = (rel_dist - 0.000016) / 0.000144
            return int(48 + (32 - 48) * t)
        elif rel_dist < 0.0016:
            t = (rel_dist - 0.00016) / 0.00144
            return int(32 + (16 - 32) * t)
        elif rel_dist < 0.016:
            t = (rel_dist - 0.0016) / 0.0144
            return int(16 + (8 - 16) * t)
        elif rel_dist < 0.16:
            t = (rel_dist - 0.016) / 0.144
            return int(8 + (4 - 8) * t)
        elif rel_dist < 1.6:
            t = (rel_dist - 0.16) / 1.44
            return int(4 + (2 - 4) * t)
        else:
            return 2

    def update(self):
        """Called every frame."""
        # Mouse look
        self.camera_yaw += mouse.velocity[0] * 50
        self.camera_pitch -= mouse.velocity[1] * 50
        self.camera_pitch = max(-89, min(89, self.camera_pitch))

        # Reset
        if held_keys["r"]:
            self.camera_distance = 384400 / SCALE + EARTH_RADIUS
            self.camera_pitch = 0
            self.camera_yaw = 0

        # Clamp minimum distance
        min_distance = EARTH_RADIUS + 0.00001  # 1m
        self.camera_distance = max(min_distance, self.camera_distance)

        # Floating origin
        altitude_units = self.camera_distance - EARTH_RADIUS
        altitude_km = altitude_units * SCALE

        camera.position = Vec3(0, 0, 0)
        self.earth.position = Vec3(0, -(altitude_units + EARTH_RADIUS), 0)

        self._update_clip_planes(altitude_km)

        camera.rotation_x = 90 + self.camera_pitch
        camera.rotation_y = self.camera_yaw
        camera.rotation_z = 0

        self._update_fog(altitude_km)

        # Update HUD and minimap
        horizon_dist = self._calculate_horizon_distance(altitude_km)
        visible_angle = self._calculate_visible_angle(altitude_km)
        self.hud.update(altitude_km, horizon_dist, visible_angle)
        self.minimap.update(altitude_km)

    def input(self, key):
        """Handle input."""
        zoom_factor = 0.05

        if key == "scroll up":
            # Zoom applies to altitude, not total distance
            altitude = self.camera_distance - EARTH_RADIUS
            altitude *= (1 - zoom_factor)
            self.camera_distance = EARTH_RADIUS + altitude
        elif key == "scroll down":
            altitude = self.camera_distance - EARTH_RADIUS
            altitude *= (1 + zoom_factor)
            self.camera_distance = EARTH_RADIUS + altitude
        elif key == "escape":
            mouse.locked = not mouse.locked
            mouse.visible = not mouse.locked
        elif key == "q":
            self.app.quit()
        elif key == "w":
            # Toggle wireframe mode
            self.wireframe = not self.wireframe
            if self.wireframe:
                self.earth.shader_np.setRenderModeWireframe()
            else:
                self.earth.shader_np.setRenderModeFilled()

    def run(self):
        """Start the application."""
        updater = Entity()
        updater.update = self.update
        updater.input = self.input
        self.app.run()
