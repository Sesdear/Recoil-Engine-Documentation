#!/usr/bin/env python3
"""Процедурная генерация минимальных S3O-моделей и TGA-текстуры.

Читает assets.json в корне проекта. Формат S3O соответствует
rts/Rendering/Models/s3o.h и S3OParser.cpp (pinned commit
bf703434be9d504d48ccbf3d2ca5ee8f37e37d00): заголовок 52 байта, piece 52 байта,
вершина 8 float32, индексы int32. Текстура — несжатый 32-битный TGA (BGRA).
"""
from __future__ import annotations

import json
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cube_geometry(width: float, height: float, depth: float):
    x0, x1 = -width / 2.0, width / 2.0
    y0, y1 = 0.0, height
    z0, z1 = -depth / 2.0, depth / 2.0
    faces = [
        ((1, 0, 0), [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)]),
        ((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]),
        ((0, 1, 0), [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]),
        ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
        ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
        ((0, 0, -1), [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]),
    ]
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    vertices = []
    indices = []
    for normal, pts in faces:
        base = len(vertices)
        for (x, y, z), (u, v) in zip(pts, uvs):
            vertices.append((x, y, z, *normal, u, v))
        indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])
    return vertices, indices


def build_s3o(width: float, height: float, depth: float, texture_name: str) -> bytes:
    vertices, indices = cube_geometry(width, height, depth)
    piece_offset = 52
    name_offset = piece_offset + 52
    name_bytes = b"base\0"
    vertices_offset = (name_offset + len(name_bytes) + 3) & ~3
    indices_offset = vertices_offset + len(vertices) * 32
    texture_offset = indices_offset + len(indices) * 4

    header = struct.pack(
        "<12sifffffiiii",
        b"Spring unit\0",
        0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        piece_offset,
        0,
        texture_offset,
        0,
    )
    piece = struct.pack(
        "<10i3f",
        name_offset,
        0,
        0,
        len(vertices),
        vertices_offset,
        0,
        0,
        len(indices),
        indices_offset,
        0,
        0.0,
        0.0,
        0.0,
    )
    out = bytearray()
    out += header
    out += piece
    out += name_bytes
    out += b"\0" * (vertices_offset - len(out))
    for vert in vertices:
        out += struct.pack("<8f", *vert)
    for idx in indices:
        out += struct.pack("<i", idx)
    out += texture_name.encode("ascii") + b"\0"
    return bytes(out)


def write_tga(path: str, width: int, height: int, color) -> None:
    r, g, b = [max(0, min(255, int(c))) for c in color[:3]]
    header = struct.pack(
        "<BBBHHBHHHHBB",
        0, 0, 2, 0, 0, 0, 0, 0, width, height, 32, 0x28,
    )
    pixels = bytearray()
    for y in range(height):
        for x in range(width):
            shade = 1.0 - 0.22 * ((x // 2 + y // 2) % 2)
            if x in (0, width - 1) or y in (0, height - 1):
                shade *= 0.78
            rr = max(0, min(255, int(r * shade)))
            gg = max(0, min(255, int(g * shade)))
            bb = max(0, min(255, int(b * shade)))
            pixels += bytes((bb, gg, rr, 255))
    with open(path, "wb") as f:
        f.write(header)
        f.write(pixels)


def main() -> None:
    manifest_path = os.path.join(ROOT, "assets.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    objects_dir = os.path.join(ROOT, "objects3d")
    textures_dir = os.path.join(ROOT, "unittextures")
    os.makedirs(objects_dir, exist_ok=True)
    os.makedirs(textures_dir, exist_ok=True)

    texture = manifest["texture"]
    color = manifest.get("color", [150, 150, 150])
    size = manifest.get("texture_size", [16, 16])
    tex_path = os.path.join(textures_dir, texture)
    write_tga(tex_path, size[0], size[1], color)
    print("wrote", os.path.relpath(tex_path, ROOT))

    for filename, dims in manifest["models"].items():
        data = build_s3o(float(dims[0]), float(dims[1]), float(dims[2]), texture)
        path = os.path.join(objects_dir, filename)
        with open(path, "wb") as f:
            f.write(data)
        print("wrote", os.path.relpath(path, ROOT), f"({len(data)} bytes)")


if __name__ == "__main__":
    main()
