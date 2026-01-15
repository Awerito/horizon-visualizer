# Earth Curvature Visualization

An interactive 3D visualization exploring how Earth's curvature appears at
different altitudes.

## What This Demonstrates

There's a persistent misunderstanding in debates about Earth's shape regarding
"curvature." Many people expect to see an obvious curve at ground level, and
when they don't, they conclude the Earth must be flat. This visualization helps
illustrate why that expectation is mistaken.

### The Horizon Paradox

When you stand on Earth's surface, the horizon appears perfectly flat. This
isn't evidence of a flat Earth—it's a consequence of geometry:

- **You're standing on a circle, not a plane.** At any point on a sphere, you
can see in all directions until your line of sight becomes tangent to the
surface. This creates a circular horizon around you.

- **The circle is enormous relative to you.** At sea level, the horizon is
about 5 km away in every direction. You're at the center of a ~30 km diameter
circle. Any arc of a circle this large appears straight to human perception.

- **The horizon drops as you rise.** On a flat plane, the horizon would always
stay at eye level no matter how high you go. On a sphere, the horizon drops
below eye level as you gain altitude—the tangent point moves further away and
lower. This is measurable and observable.

- **The visible area expands with altitude.** At sea level, you see a tiny
patch. From aircraft altitude (~12 km), you can see about 391 km to the
horizon. From the ISS (~400 km), you see a significant portion of Earth. But
even from the Moon's distance, you can never see more than half.

### What You Can Observe

| Altitude | Horizon Distance | Visible Arc | Notes |
|----------|-----------------|-------------|-------|
| Sea level (1.7m) | ~5 km | 0.08° | Horizon appears flat |
| Burj Khalifa (828m) | ~103 km | 1.8° | Still appears flat |
| Commercial aircraft (12 km) | ~391 km | 7° | Curvature barely perceptible |
| Edge of space (100 km) | ~1,134 km | 20° | Curvature becomes visible |
| ISS (400 km) | ~2,294 km | 39° | Clear curvature |
| GPS satellites (20,200 km) | ~12,756 km | 151° | See most of a hemisphere |
| Moon (384,400 km) | ~12,756 km | 179° | Nearly half of Earth visible |

### A Note on Belief

This visualization doesn't aim to "prove" anything. Those determined to
disbelieve will find ways to dismiss any evidence—that's the nature of
motivated reasoning. This is simply an educational toy for those curious about
the geometry involved.

## Controls

| Key/Action | Function |
|------------|----------|
| Mouse | Look around |
| Scroll wheel | Zoom in/out |
| R | Reset to Moon distance |
| W | Toggle wireframe mode |
| ESC | Toggle mouse capture |
| Q | Quit |

## Technical Implementation

This project turned out to be a surprisingly challenging graphics programming
exercise. Rendering a planet at scales from 1 meter to 400,000 km reveals
problems you'd never encounter in typical game development.

### The Scale Problem

Earth's radius is 6,371 km. Representing this while also showing detail at
human scale (1-2 meters) means dealing with a dynamic range of about 10^7.
Standard floating-point precision breaks down across these scales.

**Solution:** Floating origin—the camera stays at (0,0,0) and the Earth moves
relative to it, keeping all calculations in a numerically stable range near the
origin.

### Depth Buffer Precision

Standard depth buffers use fixed precision distributed logarithmically. When
your scene spans from 1 meter to millions of kilometers, you get severe
z-fighting (flickering surfaces).

**Solution:** Dynamic clip planes that adjust based on altitude, keeping the
near/far ratio reasonable at each scale.

### The Grid Line Anti-Aliasing Nightmare

This was the hardest problem. Drawing latitude/longitude grid lines seems
simple—until you try to make them look consistent at all zoom levels.

**The problem:** Screen-space anti-aliasing uses `fwidth()` to compute how fast
texture coordinates change across a pixel. At triangle edges, this computation
becomes unstable. With a `sin()`-based grid function, these errors get
amplified proportionally to the frequency.

Lines spaced at 180° (equator) looked fine because `sin()` oscillates
slowly—derivative errors stay small. Lines spaced at 10° looked broken and
dashed because `sin()` oscillates 18x faster, amplifying the same errors by
18x.

**Solution:** Replace `sin()` with `fract()` for distance calculation. Instead
of:
```glsl
float s = sin(coord * PI / spacing);  // Oscillates, amplifies errors
```
Use:
```glsl
float dist = abs(fract(coord/spacing - 0.5) - 0.5) * spacing;  // Linear, stable
```

The `fract()` approach computes actual distance to the nearest grid line (a
sawtooth wave) rather than a sine wave. The derivative is constant (1/spacing)
rather than oscillating, so `fwidth()` errors don't get amplified.

### Geometry Limitations

At very close zoom (< 1 km altitude), the 256-subdivision mesh becomes visible
as individual triangles. The grid lines still render, but you can see the
triangular mesh structure. Proper tessellation shaders could add geometry
dynamically, but that's a deeper rabbit hole.

## Requirements

- Python 3.8+
- Ursina engine (`pip install ursina`)

## Running

```bash
python main.py
```

## Files

- `main.py` - Entry point
- `app.py` - Main application class, camera controls, input handling
- `earth.py` - Sphere mesh generation
- `shaders.py` - GLSL vertex and fragment shaders for grid rendering
- `ui.py` - HUD elements
- `constants.py` - Scale factors and landmark definitions

## License

MIT
