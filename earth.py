"""Earth mesh creation."""

import math
from ursina import Entity, Mesh, Shader

from constants import EARTH_RADIUS
from shaders import VERTEX_SHADER, FRAGMENT_SHADER


def create_earth_mesh(subdivisions=256):
    """Create sphere mesh with UVs and normals."""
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
            normals.append((x, y, z))
            uvs.append((j / subdivisions, i / subdivisions))

    for i in range(subdivisions):
        for j in range(subdivisions):
            p1 = i * (subdivisions + 1) + j
            p2 = p1 + 1
            p3 = p1 + subdivisions + 1
            p4 = p3 + 1
            triangles.append((p1, p2, p3))
            triangles.append((p2, p4, p3))

    return Mesh(vertices=vertices, triangles=triangles, uvs=uvs, normals=normals)


def create_earth():
    """Create Earth entity with shader."""
    shader = Shader(vertex=VERTEX_SHADER, fragment=FRAGMENT_SHADER)
    mesh = create_earth_mesh()

    earth = Entity(
        model=mesh,
        shader=shader,
        position=(0, 0, 0),
        rotation_x=-90,
        double_sided=True,
    )

    # For compatibility with app.py that might try to access shader_np
    earth.shader_np = earth

    return earth
