#!/usr/bin/env python3
"""Generate a minimal valid S3O cube with correct UVs and team-color masks.

Texture conventions used by Recoil's S3O shader (ModelFragProgGL4.glsl):
  * texture1 RGB = diffuse, texture1 ALPHA = team-color mask (1 => team color)
  * texture2 R = self-illumination, G = reflectivity, B = unused by engine shader,
    ALPHA = 1-bit opacity cutoff (>= 0.5 opaque)

Usage:
  python3 examples/s3o/create_simple_s3o.py [output.s3o] [--no-textures]
"""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "tools" / "s3o"))

import s3o  # noqa: E402


def build_cube_piece(
    name: str = "base",
    *,
    half_width: float = 8.0,
    height: float = 16.0,
) -> s3o.S3OPiece:
    """Cube sitting on the ground plane (Y=0), outward CCW triangles."""
    x0, x1 = -half_width, half_width
    z0, z1 = -half_width, half_width
    y0, y1 = 0.0, height

    # Each face: 4 corners in CCW order seen from outside, then UVs, normal.
    faces = [
        # bottom (normal -Y), viewed from below: CCW
        ([(-half_width, y0, -half_width), (-half_width, y0, half_width), (half_width, y0, half_width), (half_width, y0, -half_width)], (0, -1, 0)),
        # top (normal +Y)
        ([(-half_width, y1, -half_width), (half_width, y1, -half_width), (half_width, y1, half_width), (-half_width, y1, half_width)], (0, 1, 0)),
        # +X
        ([(x1, y0, -half_width), (x1, y0, half_width), (x1, y1, half_width), (x1, y1, -half_width)], (1, 0, 0)),
        # -X
        ([(x0, y0, half_width), (x0, y0, -half_width), (x0, y1, -half_width), (x0, y1, half_width)], (-1, 0, 0)),
        # +Z
        ([(half_width, y0, z1), (-half_width, y0, z1), (-half_width, y1, z1), (half_width, y1, z1)], (0, 0, 1)),
        # -Z
        ([(-half_width, y0, z0), (half_width, y0, z0), (half_width, y1, z0), (-half_width, y1, z0)], (0, 0, -1)),
    ]
    uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]

    piece = s3o.S3OPiece(name=name, primitive_type=s3o.PRIM_TRIANGLES)
    for corners, normal in faces:
        base_index = len(piece.vertices)
        for corner, tex in zip(corners, uv):
            piece.vertices.append(
                s3o.S3OVertex(
                    xpos=corner[0], ypos=corner[1], zpos=corner[2],
                    xnormal=float(normal[0]), ynormal=float(normal[1]), znormal=float(normal[2]),
                    texu=tex[0], texv=tex[1],
                )
            )
        piece.indices.extend(
            [base_index + 0, base_index + 1, base_index + 2, base_index + 0, base_index + 2, base_index + 3]
        )
    return piece


def build_simple_cube_model(
    texture1: str = "simple_cube_1.tga",
    texture2: str = "simple_cube_2.tga",
) -> s3o.S3OModel:
    model = s3o.S3OModel(
        header=s3o.S3OHeader(
            radius=0.0,  # <=0.01 => engine computes radius from bounds
            height=0.0,  # <=0.01 => engine computes height from bounds
            midx=0.0,
            midy=8.0,   # middle of the 16-elmo-tall cube
            midz=0.0,
        ),
        root=build_cube_piece("base"),
        texture1=texture1,
        texture2=texture2,
    )
    return model


def write_tga_texture1(path: Path, size: int = 64) -> None:
    """Write an uncompressed 32-bit BGRA TGA: diffuse RGB + team-color alpha mask."""
    header = struct.pack(
        "<BBBHHBHHHHBB",
        0, 0, 2,  # no ID, color-mapped=0, true-color=2
        0, 0, 0,
        0, 0,
        size, size,
        32, 0x28,  # 32 bpp, top-left origin + 8 alpha bits
    )
    pixels = bytearray()
    for y in range(size):
        for x in range(size):
            # bluish-grey checker diffuse
            checker = ((x // 8) + (y // 8)) & 1
            r = 70 if checker else 55
            g = 95 if checker else 80
            b = 130 if checker else 110
            # team-color stripe: vertical band in U [0.10, 0.25)
            u = (x + 0.5) / size
            alpha = 255 if 0.10 <= u < 0.25 else 0
            pixels.extend((b, g, r, alpha))  # BGRA
    Path(path).write_bytes(header + bytes(pixels))


def write_tga_texture2(path: Path, size: int = 64) -> None:
    """Write an uncompressed 32-bit BGRA TGA: R=glow, G=reflectivity, A=opacity mask."""
    header = struct.pack(
        "<BBBHHBHHHHBB",
        0, 0, 2,
        0, 0, 0,
        0, 0,
        size, size,
        32, 0x28,
    )
    pixels = bytearray()
    for y in range(size):
        for x in range(size):
            glow = 0
            reflectivity = 64  # 0.25 * 255; shader multiplies specular by G*4
            alpha = 255        # >= 0.5 -> fully opaque in the S3O shader
            pixels.extend((glow, reflectivity, glow, alpha))  # BGRA: B=0, G=reflectivity, R=glow
    Path(path).write_bytes(header + bytes(pixels))


def write_simple_example(output: Path, *, textures: bool = True) -> tuple[Path, Path | None, Path | None]:
    output.parent.mkdir(parents=True, exist_ok=True)
    tex1_name = f"{output.stem}_1.tga"
    tex2_name = f"{output.stem}_2.tga"
    model = build_simple_cube_model(tex1_name, tex2_name)
    raw = s3o.write_s3o(model, output)
    report = s3o.validate_s3o(model)
    if report.errors:
        raise RuntimeError("generated model failed validation: " + "; ".join(i.format() for i in report.errors))

    tex1_path = tex2_path = None
    if textures:
        tex1_path = output.with_name(tex1_name)
        tex2_path = output.with_name(tex2_name)
        write_tga_texture1(tex1_path)
        write_tga_texture2(tex2_path)
    print(
        f"wrote {output} ({len(raw)} bytes): pieces={len(model.pieces())}, "
        f"vertices={len(model.root.vertices)}, indices={len(model.root.indices)}, "
        f"effective radius={model.effective_radius():.3f}"
    )
    if textures:
        print(f"wrote demo textures {tex1_path} and {tex2_path} (copy into a game's unittextures/ to use them)")
    return output, tex1_path, tex2_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        nargs="?",
        default=str(REPO_ROOT / "examples" / "s3o" / "generated" / "simple_cube.s3o"),
    )
    parser.add_argument("--no-textures", action="store_true", help="do not write demo TGA textures")
    args = parser.parse_args(argv)
    write_simple_example(Path(args.output), textures=not args.no_textures)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
