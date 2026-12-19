#!/usr/bin/env python3
"""Command line utility for Recoil S3O models: info, validate, convert, roundtrip."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import s3o  # noqa: E402


def _piece_depth(piece: s3o.S3OPiece) -> int:
    return 1 + max((_piece_depth(c) for c in piece.children), default=0)


def model_summary(model: s3o.S3OModel, source: str | None = None) -> dict[str, Any]:
    pieces = model.pieces()
    mins, maxs = model.bounds()
    prim_counts = {
        "triangles": 0,
        "triangle_strip": 0,
        "quads": 0,
        "unknown": 0,
    }
    triangle_equiv = 0
    total_vertices = 0
    total_indices = 0
    for piece in pieces:
        total_vertices += len(piece.vertices)
        total_indices += len(piece.indices)
        name = s3o.PRIMITIVE_NAMES.get(piece.primitive_type, "unknown")
        prim_counts[name] = prim_counts.get(name, 0) + 1
        if piece.primitive_type == s3o.PRIM_TRIANGLES:
            triangle_equiv += len(piece.indices) // 3
        elif piece.primitive_type == s3o.PRIM_QUADS:
            triangle_equiv += (len(piece.indices) // 4) * 2
        elif piece.primitive_type == s3o.PRIM_TRIANGLE_STRIP:
            triangle_equiv += max(0, len(piece.indices) - 2)

    return {
        "source": source,
        "magic": model.header.magic.decode("ascii", "replace").rstrip("\x00"),
        "version": model.header.version,
        "texture1": model.texture1,
        "texture2": model.texture2,
        "radius_header": model.header.radius,
        "radius_effective": model.effective_radius(),
        "height_header": model.header.height,
        "height_effective": model.effective_height(),
        "midpos": list(model.midpos),
        "bounds": {"mins": list(mins), "maxs": list(maxs)},
        "piece_count": len(pieces),
        "max_depth": _piece_depth(model.root),
        "vertex_count": total_vertices,
        "index_count": total_indices,
        "triangle_equivalent": triangle_equiv,
        "primitive_counts": prim_counts,
        "root_name": model.root.name,
    }


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def cmd_info(args: argparse.Namespace) -> int:
    try:
        model = s3o.read_s3o(args.input)
    except s3o.S3OError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    summary = model_summary(model, args.input)
    if args.json:
        _print_json(summary)
        return 0
    print(f"S3O model: {args.input}")
    print(f"  magic: {summary['magic']!r}  version: {summary['version']}")
    print(f"  texture1: {summary['texture1']!r}  texture2: {summary['texture2']!r}")
    print(
        f"  radius: {summary['radius_header']:g} (effective {summary['radius_effective']:.4f})"
        f"  height: {summary['height_header']:g} (effective {summary['height_effective']:.4f})"
    )
    print(f"  midpos: ({summary['midpos'][0]:g}, {summary['midpos'][1]:g}, {summary['midpos'][2]:g})")
    mins = summary["bounds"]["mins"]
    maxs = summary["bounds"]["maxs"]
    print(
        "  bounds: "
        f"({mins[0]:g}, {mins[1]:g}, {mins[2]:g}) .. ({maxs[0]:g}, {maxs[1]:g}, {maxs[2]:g})"
    )
    print(
        f"  pieces: {summary['piece_count']} (max depth {summary['max_depth']}, root '{summary['root_name']}')"
    )
    print(
        f"  vertices: {summary['vertex_count']}  indices: {summary['index_count']}  "
        f"~triangles: {summary['triangle_equivalent']}"
    )
    print("  primitive counts: " + ", ".join(f"{k}={v}" for k, v in summary["primitive_counts"].items()))
    print("  pieces (flattened DFS pre-order):")
    offsets = s3o.global_offsets(model)
    for i, piece in enumerate(model.pieces()):
        g = offsets[id(piece)]
        print(
            f"    [{i}] {piece.name!r}: v={len(piece.vertices)} i={len(piece.indices)} "
            f"prim={s3o.PRIMITIVE_NAMES.get(piece.primitive_type, piece.primitive_type)} "
            f"local=({piece.xoffset:g},{piece.yoffset:g},{piece.zoffset:g}) "
            f"global=({g[0]:g},{g[1]:g},{g[2]:g})"
        )
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        model = s3o.read_s3o(args.input)
    except s3o.S3OError as exc:
        payload = {"ok": False, "parse_error": str(exc), "issues": []}
        if args.json:
            _print_json(payload)
        else:
            print(f"PARSE ERROR: {exc}", file=sys.stderr)
        return 1

    report = s3o.validate_s3o(model, strict=args.strict)
    has_errors = bool(report.errors)
    has_warnings = bool(report.warnings)
    ok = not has_errors and not (args.strict and has_warnings)
    if args.json:
        _print_json(
            {
                "ok": ok,
                "errors": len(report.errors),
                "warnings": len(report.warnings),
                "issues": [
                    {
                        "severity": i.severity,
                        "code": i.code,
                        "message": i.message,
                        "piece": i.piece,
                    }
                    for i in report.issues
                ],
            }
        )
    else:
        for issue in report.issues:
            print(issue.format())
        if not report.issues:
            print("OK: no issues found")
        else:
            print(
                f"{'OK' if ok else 'FAILED'}: errors={len(report.errors)}, warnings={len(report.warnings)}"
            )
    return 0 if ok else 1


def cmd_roundtrip(args: argparse.Namespace) -> int:
    try:
        raw = Path(args.input).read_bytes()
        model = s3o.read_s3o_bytes(raw)
        out = s3o.write_s3o_bytes(model)
        report = s3o.validate_s3o(model)
    except (OSError, s3o.S3OError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    Path(args.output).write_bytes(out)
    identical = raw == out
    print(
        f"roundtrip: {args.input} ({len(raw)} bytes) -> {args.output} ({len(out)} bytes); "
        f"byte-identical={identical}; errors={len(report.errors)}, warnings={len(report.warnings)}"
    )
    if args.strict and report.warnings:
        return 1
    return 0 if not report.errors else 1


def cmd_convert(args: argparse.Namespace) -> int:
    input_path = Path(args.input)
    try:
        source = input_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    fmt = args.format
    if fmt == "auto":
        fmt = {".obj": "obj", ".json": "json"}.get(input_path.suffix.lower(), "json")
    try:
        if fmt == "obj":
            model = s3o.obj_to_model(
                source,
                scale=args.scale,
                texture1=args.tex1,
                texture2=args.tex2,
            )
        elif fmt == "json":
            data = json.loads(source)
            model = s3o.model_from_dict(data)
            if args.scale != 1.0:
                for piece in model.pieces():
                    for v in piece.vertices:
                        v.xpos *= args.scale
                        v.ypos *= args.scale
                        v.zpos *= args.scale
                model.header.radius *= args.scale
                model.header.height *= args.scale
                model.header.midx *= args.scale
                model.header.midy *= args.scale
                model.header.midz *= args.scale
            if args.tex1:
                model.texture1 = args.tex1
            if args.tex2:
                model.texture2 = args.tex2
        else:
            raise ValueError(f"unknown input format {fmt!r}")
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"CONVERT ERROR: {exc}", file=sys.stderr)
        return 1

    if args.radius is not None:
        model.header.radius = args.radius
    if args.height is not None:
        model.header.height = args.height
    if args.midpos is not None:
        try:
            values = [float(x) for x in args.midpos.split(",")]
            if len(values) != 3:
                raise ValueError
        except ValueError:
            print("ERROR: --midpos expects x,y,z", file=sys.stderr)
            return 2
        model.header.midpos = values

    report = s3o.validate_s3o(model)
    if report.errors:
        for issue in report.issues:
            if issue.severity == "error":
                print(issue.format(), file=sys.stderr)
        print("CONVERT ERROR: generated model has validation errors", file=sys.stderr)
        return 1
    try:
        raw = s3o.write_s3o(model, args.output)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    summary = model_summary(model, args.input)
    print(
        f"converted {args.input} ({fmt}) -> {args.output}: {len(raw)} bytes, "
        f"pieces={summary['piece_count']}, vertices={summary['vertex_count']}, "
        f"indices={summary['index_count']}, warnings={len(report.warnings)}"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="s3o_tool.py",
        description="Inspect, validate, convert and canonicalize Recoil Engine .s3o models.",
    )
    parser.add_argument("--version", action="version", version="s3o_tool 1.0 (Recoil 2026.11.11 layout)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_info = sub.add_parser("info", help="show model summary")
    p_info.add_argument("input")
    p_info.add_argument("--json", action="store_true")
    p_info.set_defaults(func=cmd_info)

    p_val = sub.add_parser("validate", help="validate a model and report issues")
    p_val.add_argument("input")
    p_val.add_argument("--strict", action="store_true", help="treat warnings as failure")
    p_val.add_argument("--json", action="store_true")
    p_val.set_defaults(func=cmd_validate)

    p_rt = sub.add_parser("roundtrip", help="read and rewrite a model in canonical layout")
    p_rt.add_argument("input")
    p_rt.add_argument("output")
    p_rt.add_argument("--strict", action="store_true")
    p_rt.set_defaults(func=cmd_roundtrip)

    p_conv = sub.add_parser("convert", help="convert JSON/OBJ model description to S3O")
    p_conv.add_argument("input")
    p_conv.add_argument("output")
    p_conv.add_argument("--format", choices=("auto", "json", "obj"), default="auto")
    p_conv.add_argument("--tex1", default="", help="texture1 filename stored in the S3O header")
    p_conv.add_argument("--tex2", default="", help="texture2 filename stored in the S3O header")
    p_conv.add_argument("--scale", type=float, default=1.0)
    p_conv.add_argument("--radius", type=float, default=None)
    p_conv.add_argument("--height", type=float, default=None)
    p_conv.add_argument("--midpos", default=None, help="x,y,z")
    p_conv.set_defaults(func=cmd_convert)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
