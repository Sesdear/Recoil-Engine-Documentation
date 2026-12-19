#!/usr/bin/env python3
"""Генерация минимальных учебных ассетов RTS Starter (S3O + TGA).

Формат S3O соответствует rts/Rendering/Models/s3o.h и S3OParser.cpp:
  S3OHeader: "Spring unit\0", version=0, radius, height, midx/midy/midz,
             rootPiece, collisionData, texture1, texture2.
  Piece:     name, numchildren, children, numVertices, vertices, vertexType,
             primitiveType, vertexTableSize, vertexTable, collisionData,
             xoffset/yoffset/zoffset.
  Vertex:    8 float32: x, y, z, nx, ny, nz, u, v.
  Индексы:   32-битные int, primitiveType 0 = список треугольников.

Текстура — несжатый 32-битный TGA (BGRA), без палитры.
Запуск из каталога шаблона:
    python3 tools/generate_assets.py
"""
from __future__ import annotations

import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OBJECTS_DIR = os.path.join(ROOT, "objects3d")
TEXTURES_DIR = os.path.join(ROOT, "unittextures")
TEXTURE_NAME = "starter_unit.tga"


def cube_geometry(width: float, height: float, depth: float):
    x0, x1 = -width / 2.0, width / 2.0
    y0, y1 = 0.0, height
    z0, z1 = -depth / 2.0, depth / 2.0

    # Для каждой грани: 4 вершины против часовой стрелки при взгляде снаружи.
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


def build_s3o(width: float, height: float, depth: float,
              texture_name: str = TEXTURE_NAME, piece_name: str = "base") -> bytes:
    vertices, indices = cube_geometry(width, height, depth)

    header_size = 52
    piece_size = 52
    piece_offset = header_size
    name_offset = piece_offset + piece_size
    name_bytes = piece_name.encode("ascii") + b"\0"
    vertices_offset = (name_offset + len(name_bytes) + 3) & ~3
    index_bytes_len = len(indices) * 4
    indices_offset = vertices_offset + len(vertices) * 32
    texture_offset = indices_offset + index_bytes_len

    header = struct.pack(
        "<12sifffffiiii",
        b"Spring unit\0",
        0,                 # version
        0.0, 0.0,          # radius, height: 0 => вычислит парсер
        0.0, 0.0, 0.0,     # midx, midy, midz
        piece_offset,      # rootPiece
        0,                 # collisionData (не используется)
        texture_offset,    # texture1
        0,                 # texture2 (отсутствует)
    )
    piece = struct.pack(
        "<10i3f",
        name_offset,        # name (offset to C string)
        0, 0,               # numchildren, children
        len(vertices),      # numVertices
        vertices_offset,    # vertices
        0,                  # vertexType
        0,                  # primitiveType: triangles
        len(indices),       # vertexTableSize
        indices_offset,     # vertexTable
        0,                  # collisionData
        0.0, 0.0, 0.0,      # xoffset, yoffset, zoffset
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


def write_tga(path: str, width: int = 8, height: int = 8) -> None:
    """32-битный несжатый TGA (imageType=2), origin top-left."""
    header = struct.pack(
        "<BBBHHBHHHHBB",
        0,      # idLength
        0,      # colorMapType
        2,      # imageType: uncompressed true-color
        0, 0, 0,# colorMapSpec
        0, 0,   # xOrigin, yOrigin
        width, height,
        32,     # pixelDepth
        0x28,   # top-left origin + 8 alpha bits
    )
    pixels = bytearray()
    for y in range(height):
        for x in range(width):
            # BGRA: серый корпус + маска teamcolor в альфе.
            shade = 170 if (x + y) % 2 == 0 else 150
            pixels += bytes((shade, shade, shade, 230))
    with open(path, "wb") as f:
        f.write(header)
        f.write(pixels)


MODELS = {
    "starter_builder.s3o": (26.0, 22.0, 30.0),
    "starter_tank.s3o": (30.0, 16.0, 38.0),
    "starter_factory.s3o": (96.0, 48.0, 120.0),
    "starter_generator.s3o": (44.0, 36.0, 44.0),
    "starter_rock.s3o": (26.0, 18.0, 26.0),
}


def main() -> None:
    os.makedirs(OBJECTS_DIR, exist_ok=True)
    os.makedirs(TEXTURES_DIR, exist_ok=True)

    tex_path = os.path.join(TEXTURES_DIR, TEXTURE_NAME)
    write_tga(tex_path)
    print("wrote", os.path.relpath(tex_path, ROOT))

    for filename, dims in MODELS.items():
        data = build_s3o(*dims)
        path = os.path.join(OBJECTS_DIR, filename)
        with open(path, "wb") as f:
            f.write(data)
        print("wrote", os.path.relpath(path, ROOT), f"({len(data)} bytes)")


if __name__ == "__main__":
    main()
