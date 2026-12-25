"""Batch the many small, flat-shaded forest shapes into a few Blender meshes."""
import math

from mathutils import Vector
from kit import ink, mesh


class Shapes:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.materials = []
        self.indices = []

    def add(self, verts, faces, mat):
        if mat not in self.materials:
            self.materials.append(mat)
        index = self.materials.index(mat)
        start = len(self.verts)
        self.verts.extend(verts)
        for face in faces:
            self.faces.append(tuple(start + i for i in face))
            self.indices.append(index)

    def solid(self, rings, mat):
        """Join equal-size rings, ordered counterclockwise looking from the tip."""
        n = len(rings[0])
        faces = [tuple(reversed(range(n)))]
        for row in range(len(rings) - 1):
            for i in range(n):
                a = row * n + i
                b = row * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
        end = (len(rings) - 1) * n
        faces.append(tuple(range(end, end + n)))
        self.add([p for ring in rings for p in ring], faces, mat)

    def taper(self, a, b, ra, rb, mat, sides=7):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        circle = [u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides)
                  for i in range(sides)]
        self.solid([[a + p * ra for p in circle], [b + p * rb for p in circle]], mat)

    def finish(self, name, outline=0):
        obj = mesh(name, self.verts, self.faces, self.materials[0])
        for mat in self.materials[1:]:
            obj.data.materials.append(mat)
        obj.data.polygons.foreach_set('material_index', self.indices)
        obj.data.update()
        return ink(obj, outline) if outline else obj
