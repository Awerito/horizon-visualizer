"""UI/HUD elements."""

import math

from ursina import Text, Entity, camera, color, Mesh

from constants import LANDMARKS, EARTH_RADIUS_KM


def create_circle_mesh(segments=32):
    """Create a filled circle mesh."""
    verts = [(0, 0, 0)]  # center
    for i in range(segments + 1):
        angle = 2 * math.pi * i / segments
        verts.append((math.cos(angle) * 0.5, math.sin(angle) * 0.5, 0))

    tris = []
    for i in range(segments):
        tris.append((0, i + 1, i + 2))

    return Mesh(vertices=verts, triangles=tris, mode="triangle")


class HUD:
    """Heads-up display for altitude and info."""

    def __init__(self):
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
            text="Mouse: Look | Scroll: Zoom | R: Reset | W: Wireframe | ESC: Mouse | Q: Quit",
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

    def update(self, altitude_km, horizon_dist_km, visible_angle, tess_level=None):
        """Update all HUD elements."""
        self.altitude_text.text = f"Altitude: {format_distance(altitude_km)}"
        if tess_level is not None:
            self.altitude_text.text += f" | Tess: {tess_level}"

        landmark = get_closest_landmark(altitude_km)
        if landmark:
            self.landmark_text.text = f"Near: {landmark[1]}"
            self.landmark_text.color = landmark[2]

        self.info_text.text = f"Horizon distance: {format_distance(horizon_dist_km)}"

        if altitude_km > 0:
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


def format_distance(km):
    """Format distance for display."""
    if km >= 1000:
        return f"{km:,.0f} km"
    elif km >= 1:
        return f"{km:.1f} km"
    else:
        return f"{km * 1000:.0f} m"


def get_closest_landmark(altitude_km):
    """Find the closest landmark to current altitude."""
    closest = None
    min_diff = float("inf")

    for alt, name, col in LANDMARKS:
        diff = abs(altitude_km - alt)
        if diff < min_diff:
            min_diff = diff
            closest = (alt, name, col)

    return closest


class Minimap:
    """Minimap showing observer position and visible horizon from above."""

    def __init__(self):
        self.center_x = 0.75
        self.center_y = 0.35
        self.size = 0.11

        # Background border
        self.background = Entity(
            parent=camera.ui,
            model=create_circle_mesh(),
            color=color.rgb(60, 60, 60),
            scale=self.size * 1.08,
            position=(self.center_x, self.center_y, 4),
        )

        # Full Earth (gray - what you can't see)
        self.earth_circle = Entity(
            parent=camera.ui,
            model=create_circle_mesh(),
            color=color.rgb(100, 100, 100),
            scale=self.size,
            position=(self.center_x, self.center_y, 3),
        )

        # Visible horizon (cyan - what you can see)
        self.horizon_circle = Entity(
            parent=camera.ui,
            model=create_circle_mesh(),
            color=color.rgb(0, 200, 255),
            scale=self.size * 0.1,
            position=(self.center_x, self.center_y, 2),
        )

        # Observer (small white dot)
        self.observer = Entity(
            parent=camera.ui,
            model=create_circle_mesh(),
            color=color.white,
            scale=0.006,
            position=(self.center_x, self.center_y, 1),
        )

    def update(self, altitude_km):
        """Update horizon circle based on altitude."""
        r = EARTH_RADIUS_KM
        h = max(altitude_km, 0.001)

        # Horizon radius as fraction of Earth
        # cos(theta) = sqrt(1 - (R/(R+h))^2)
        sin_theta = r / (r + h)
        cos_theta = math.sqrt(1 - sin_theta * sin_theta)

        horizon_scale = cos_theta * self.size
        self.horizon_circle.scale = horizon_scale
