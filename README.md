# Earth Curvature Visualization

An interactive 3D visualization for exploring how Earth's curvature works (and
why almost everyone gets it wrong).

## The Thing Everyone Gets Wrong

Here's the fun part: both flat-earthers AND globe-earthers usually
misunderstand what "seeing the curvature" actually means.

**The common mistake:** People think the curve goes "downward" - like you're
looking at the edge of a bowl and should see it bending away from you.

**The actual geometry:** The horizon is a CIRCLE around you. The curve doesn't
go "down", it goes "toward you" - it's the circle closing on itself. If the
curve went "downward", we'd be living on a cylinder, not a sphere.

Think about it: from the Moon, does Earth's curve go "down"? Obviously not.
You see a full circle. The curve goes in ALL directions, closing into itself.
You can't form a circle if the curve only goes "down".

## So Where Does The "Drop" Come From?

When you're at ground level, you're eye-level with the horizon circle - you
see it edge-on, so it looks like a straight line.

When you go up, you start seeing that circle FROM ABOVE. You're still looking
toward its edge, but now at an angle. The "drop" you see at the edges of your
vision isn't the Earth "curving down" - it's what happens when you look at a
disk from above. The edges appear lower than the center.

## The Math

When you're at height $h$, the horizon sits at a "dip angle" below horizontal:

$$\theta_{dip} = \arccos\left(\frac{R}{R + h}\right)$$

Where $R$ = Earth's radius (6,371 km). See [derivation](docs/dip_angle_derivation.md).

The horizon also appears to **curve down at the edges** of your field of view
(perspective projection makes the sides appear lower than the center). The math
for this is more involved—see [Walter Bislins' derivation][bislins-drop] for
the complete formulas, and his [Globe Perspective App][bislins-app] for an
interactive visualization.

[bislins-drop]: https://walter.bislins.ch/bloge/index.asp?page=Calculating+left-right+Horizon+Drop
[bislins-app]: https://walter.bislins.ch/bloge/index.asp?page=Perspective+on+a+Globe

## What The Numbers Actually Say

| Altitude | Dip Angle | Verdict |
|----------|-----------|---------|
| Sea level (1.7 m) | 0.04° | Invisible. Not even close. |
| Burj Khalifa (828 m) | 0.9° | Still nothing. |
| Commercial flight (12 km) | 3.5° | Barely perceptible, lost in window distortion |
| Felix Baumgartner (35 km) | 6° | Getting there. Subtle but real. |
| Edge of space (100 km) | 10° | Visible. You'd notice. |
| ISS (400 km) | 20° | Clear. Definitely see the arc. |

**The 12 km problem:** At commercial flight altitude, the dip is only 3.5°.
Window distortion, atmospheric refraction, and aircraft tilt all introduce
errors of 1-2°. So arguing "I can see it" vs "I can't see it" is arguing about
noise. Neither side wins here.

**Note:** The "curve" you see depends on your field of view. The wider the FOV,
the more pronounced the curve appears. From very high up (like the Moon), you
see the entire Earth disk—at that point it's obviously round.

## What This Is

A toy for exploring geometry.

## Controls

| Key/Action | Function |
|------------|----------|
| Scroll wheel | Change altitude (zoom) |
| Mouse | Look around |
| R | Reset to Moon distance |
| W | Toggle wireframe mode |
| ESC | Toggle mouse capture |
| Q | Quit |

## Running

```bash
pip install ursina
python main.py
```

## Technical Notes

Rendering a planet at scales from 1 meter to 400,000 km breaks normal graphics
assumptions (z-fighting, float precision). Fixed with floating origin and
dynamic clip planes. Grid lines use `fract()` instead of `sin()` to keep
anti-aliasing stable across zoom levels.

## License

MIT
