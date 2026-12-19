#!/usr/bin/env python3
"""Процедурная генерация ассетов проекта 05-first-weapon-unit.

Создаёт objects3d/gun_turret.s3o, objects3d/target_dummy.s3o и
unittextures/gun_turret.tga. Использует tools/s3o/s3o.py из репозитория.
Запуск из каталога проекта:
    python3 tools/generate_assets.py
"""
from __future__ import annotations

import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(ROOT, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tools", "s3o"))
import s3o  # noqa: E402

OBJECTS_DIR = os.path.join(ROOT, "objects3d")
TEXTURES_DIR = os.path.join(ROOT, "unittextures")
TEXTURE_NAME = "gun_turret.tga"


def add_box(verts, inds, cx, cy, cz, sx, sy, sz, uv=(0.0, 0.0, 1.0, 1.0)):
    x0, x1 = cx - sx / 2.0, cx + sx / 2.0
    y0, y1 = cy - sy / 2.0, cy + sy / 2.0
    z0, z1 = cz - sz / 2.0, cz + sz / 2.0
    u0, v0, u1, v1 = uv
    faces = [
        ((1, 0, 0), [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)]),
        ((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]),
        ((0, 1, 0), [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]),
        ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
        ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
        ((0, 0, -1), [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]),
    ]
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for normal, pts in faces:
        base = len(verts)
        for (x, y, z), (u, v) in zip(pts, uvs):
            verts.append(s3o.S3OVertex(x, y, z, *normal, u, v))
        inds.extend([base, base + 1, base + 2, base, base + 2, base + 3])


def make_model(name, boxes, texture_name):
    verts, inds = [], []
    for box in boxes:
        add_box(verts, inds, *box)
    root = s3o.S3OPiece(name=name, vertices=verts, indices=inds)
    model = s3o.S3OModel(header=s3o.S3OHeader(), root=root, texture1=texture_name)
    mins, maxs = model.bounds()
    model.header.radius = model.calc_draw_radius()
    model.header.height = maxs[1] - mins[1]
    model.header.midpos = (
        (mins[0] + maxs[0]) * 0.5,
        (mins[1] + maxs[1]) * 0.5,
        (mins[2] + maxs[2]) * 0.5,
    )
    return model


def write_tga(path, size=64):
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, size, size, 32, 0x28)
    pixels = bytearray()
    for y in range(size):
        for x in range(size):
            r, g, b = 104, 92, 84
            if (x // 8 + y // 8) % 2 == 0:
                r, g, b = 132, 112, 96
            if 24 <= x < 40 and 24 <= y < 40:
                r, g, b = 200, 120, 50
            team_mask = 255 if 4 <= x < 12 or 52 <= x < 60 else 0
            pixels += bytes((b, g, r, team_mask))
    with open(path, "wb") as f:
        f.write(header)
        f.write(pixels)


def main():
    os.makedirs(OBJECTS_DIR, exist_ok=True)
    os.makedirs(TEXTURES_DIR, exist_ok=True)
    write_tga(os.path.join(TEXTURES_DIR, TEXTURE_NAME))

    models = {
        # Основание + корпус турели в одном piece; без Lua-скрипта башня не вращается.
        "gun_turret.s3o": [
            (0.0, 4.0, 0.0, 24.0, 8.0, 24.0),
            (0.0, 15.0, 0.0, 16.0, 14.0, 16.0),
            (0.0, 16.0, 9.0, 4.0, 4.0, 10.0),
        ],
        "target_dummy.s3o": [
            (0.0, 15.0, 0.0, 18.0, 30.0, 18.0),
        ],
    }

    for filename, boxes in models.items():
        model = make_model("base", boxes, TEXTURE_NAME)
        path = os.path.join(OBJECTS_DIR, filename)
        s3o.write_s3o(model, path)
        parsed = s3o.read_s3o(path)
        report = s3o.validate_s3o(parsed)
        print("wrote", os.path.relpath(path, ROOT), f"({os.path.getsize(path)} bytes)",
              "bounds:", parsed.bounds())
        if not report.ok:
            raise SystemExit("S3O validation failed: " + "; ".join(i.format() for i in report.errors))
        for issue in report.issues:
            print(" ", issue.format())


if __name__ == "__main__":
    main()
