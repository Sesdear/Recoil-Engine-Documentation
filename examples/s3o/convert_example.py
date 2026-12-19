#!/usr/bin/env python3
"""Convert a simple JSON model description or a small Wavefront OBJ file to S3O.

Honest limitations:
  * JSON schema: see tools/s3o/s3o.py model_from_dict (pieces, local offsets,
    vertices with normals/UVs, indices; no rotations/scales per piece).
  * OBJ: only v/vt/vn/f and g/o; faces are triangulated as fans; no materials,
    embedded textures, smoothing groups beyond authored normals, lines, curves,
    animations, or OBJ transforms.  Coordinates are kept as-is (assume Y-up).
  * S3O itself stores no rotations/scales/animations: only name, local translation,
    vertices/normals/UVs, indices and two texture filenames.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "tools" / "s3o"))

import s3o  # noqa: E402


def convert_file(input_path: Path, output_path: Path, *, tex1: str = "", tex2: str = "", scale: float = 1.0) -> s3o.S3OModel:
    suffix = input_path.suffix.lower()
    text = input_path.read_text(encoding="utf-8")
    if suffix == ".obj":
        model = s3o.obj_to_model(text, scale=scale, texture1=tex1, texture2=tex2)
    elif suffix == ".json":
        model = s3o.model_from_dict(json.loads(text))
        if scale != 1.0:
            for piece in model.pieces():
                for v in piece.vertices:
                    v.xpos *= scale
                    v.ypos *= scale
                    v.zpos *= scale
            model.header.radius *= scale
            model.header.height *= scale
            model.header.midx *= scale
            model.header.midy *= scale
            model.header.midz *= scale
        if tex1:
            model.texture1 = tex1
        if tex2:
            model.texture2 = tex2
    else:
        raise ValueError(f"unsupported input extension {suffix!r}; use .json or .obj")

    report = s3o.validate_s3o(model)
    if report.errors:
        raise ValueError("validation errors: " + "; ".join(i.format() for i in report.errors))
    s3o.write_s3o(model, output_path)
    return model


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", help="input .obj or .json")
    parser.add_argument("output", help="output .s3o")
    parser.add_argument("--tex1", default="", help="texture1 filename stored in header")
    parser.add_argument("--tex2", default="", help="texture2 filename stored in header")
    parser.add_argument("--scale", type=float, default=1.0)
    args = parser.parse_args(argv)

    try:
        model = convert_file(Path(args.input), Path(args.output), tex1=args.tex1, tex2=args.tex2, scale=args.scale)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    pieces = model.pieces()
    print(
        f"converted {args.input} -> {args.output}: pieces={len(pieces)}, "
        f"vertices={sum(len(p.vertices) for p in pieces)}, "
        f"indices={sum(len(p.indices) for p in pieces)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
