#!/usr/bin/env python3
"""
Earth curvature visualization demo.

Shows how apparent curvature changes with altitude, with real-world landmarks.

Controls:
    Scroll: Zoom in/out
    Mouse: Look around
    R: Reset to starting position
    ESC: Toggle mouse lock
    Q: Quit
"""

from app import EarthCurvatureDemo


if __name__ == "__main__":
    demo = EarthCurvatureDemo()
    demo.run()
