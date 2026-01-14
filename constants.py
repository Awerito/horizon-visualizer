"""Constants and configuration for Earth curvature visualization."""

from ursina import color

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
