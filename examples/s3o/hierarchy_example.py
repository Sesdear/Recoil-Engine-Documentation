#!/usr/bin/env python3
"""Build an S3O model with a nested piece hierarchy and print its traversal.

Demonstrates:
  * local offsets (relative to parent) and accumulated model-space offsets;
  * flattening order used by S3DModel::FlattenPieceTree (DFS pre-order);
  * name->index map and reparenting while preserving model-space translation.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT / "tools" / "s3o"))
sys.path.insert(0, str(HERE))

import s3o  # noqa: E402
from create_simple_s3o import build_cube_piece, write_tga_texture1, write_tga_texture2  # noqa: E402


def _scaled_box(name: str, sx: float, sy: float, sz: float, *, y_base: float = 0.0) -> s3o.S3OPiece:
    piece = build_cube_piece(name, half_width=1.0, height=2.0)
    for v in piece.vertices:
        v.xpos *= sx
        v.zpos *= sz
        v.ypos = y_base + (v.ypos / 2.0) * sy
    return piece


def build_hierarchy_model(texture1: str = "hierarchy_1.tga", texture2: str = "hierarchy_2.tga") -> s3o.S3OModel:
    root = _scaled_box("base", 8.0, 2.0, 8.0)  # 16 x 4 x 16 box on ground
    turret = _scaled_box("turret", 4.0, 1.5, 4.0)
    turret.offset = (0.0, 4.0, 0.0)
    root.add_child(turret)

    barrel = _scaled_box("barrel", 1.0, 1.0, 8.0)
    barrel.offset = (0.0, 1.0, 2.5)
    turret.add_child(barrel)

    antenna = _scaled_box("antenna", 0.25, 5.0, 0.25)
    antenna.offset = (6.0, 4.0, 0.0)
    root.add_child(antenna)

    # Example: move "antenna" under "turret" without changing its model-space position.
    offsets_before = s3o.global_offsets(root)
    before = offsets_before[id(antenna)]
    s3o.reparent_piece(root, antenna, turret)
    after = s3o.global_offsets(root)[id(antenna)]
    assert all(abs(before[i] - after[i]) < 1e-6 for i in range(3)), (before, after)

    return s3o.S3OModel(
        header=s3o.S3OHeader(radius=0.0, height=0.0, midx=0.0, midy=7.0, midz=0.0),
        root=root,
        texture1=texture1,
        texture2=texture2,
    )


def print_hierarchy(model: s3o.S3OModel) -> None:
    offsets = s3o.global_offsets(model)
    print("Flattened pieces (DFS pre-order; same order as engine pieceObjects):")
    for index, piece in enumerate(model.pieces()):
        g = offsets[id(piece)]
        print(
            f"  [{index}] {piece.name:<8} local=({piece.xoffset:g}, {piece.yoffset:g}, {piece.zoffset:g}) "
            f"global=({g[0]:g}, {g[1]:g}, {g[2]:g})"
        )
    print("Piece map (name -> flattened index):", model.piece_map())
    mins, maxs = model.bounds()
    print(f"Bounds: ({mins[0]:g}, {mins[1]:g}, {mins[2]:g}) .. ({maxs[0]:g}, {maxs[1]:g}, {maxs[2]:g})")
    print(f"Effective radius={model.effective_radius():.3f}, height={model.effective_height():.3f}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        nargs="?",
        default=str(REPO_ROOT / "examples" / "s3o" / "generated" / "hierarchy.s3o"),
    )
    parser.add_argument("--no-textures", action="store_true")
    args = parser.parse_args(argv)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    model = build_hierarchy_model(f"{output.stem}_1.tga", f"{output.stem}_2.tga")
    raw = s3o.write_s3o(model, output)
    report = s3o.validate_s3o(model)
    if report.errors:
        raise RuntimeError("; ".join(i.format() for i in report.errors))
    print_hierarchy(model)
    print(f"wrote {output} ({len(raw)} bytes)")
    if not args.no_textures:
        write_tga_texture1(output.with_name(f"{output.stem}_1.tga"))
        write_tga_texture2(output.with_name(f"{output.stem}_2.tga"))
        print("wrote demo TGA textures next to the model")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
