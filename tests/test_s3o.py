#!/usr/bin/env python3
"""Tests for the standalone S3O tooling (tools/s3o, examples/s3o)."""

from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools" / "s3o"
EXAMPLES_DIR = REPO_ROOT / "examples" / "s3o"
sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(EXAMPLES_DIR))

import s3o  # noqa: E402
import create_simple_s3o  # noqa: E402
import hierarchy_example  # noqa: E402


def make_small_model() -> s3o.S3OModel:
    root = s3o.S3OPiece(
        name="root",
        vertices=[
            s3o.S3OVertex(0, 0, 0, 0, 1, 0, 0, 0),
            s3o.S3OVertex(1, 0, 0, 0, 1, 0, 1, 0),
            s3o.S3OVertex(0, 0, 1, 0, 1, 0, 0, 1),
        ],
        indices=[0, 1, 2],
    )
    return s3o.S3OModel(
        header=s3o.S3OHeader(radius=0.0, height=0.0, midx=0.5, midy=0.25, midz=0.75),
        root=root,
        texture1="test1.dds",
        texture2="test2.dds",
    )


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(TOOLS_DIR / "s3o_tool.py"), *args],
        capture_output=True,
        text=True,
        timeout=30,
    )


class TestS3OLayoutAndIO(unittest.TestCase):
    def test_struct_sizes_match_engine(self) -> None:
        self.assertEqual(s3o.HEADER_SIZE, 52)
        self.assertEqual(s3o.PIECE_SIZE, 52)
        self.assertEqual(s3o.VERTEX_SIZE, 32)
        self.assertEqual(len(s3o.MAGIC), 12)
        self.assertEqual(s3o.MAX_PIECES_PER_MODEL, 65534)
        self.assertEqual(s3o.INITIAL_PIECE_POOL_SIZE, 61440)

    def test_header_offsets_and_values(self) -> None:
        model = make_small_model()
        raw = s3o.write_s3o_bytes(model)
        self.assertGreaterEqual(len(raw), s3o.HEADER_SIZE + s3o.PIECE_SIZE)
        magic, version, radius, height, midx, midy, midz, root, coll, tex1, tex2 = struct.unpack_from(
            "<12si5f4i", raw, 0
        )
        self.assertEqual(magic, b"Spring unit\x00")
        self.assertEqual(version, 0)
        self.assertEqual((radius, height), (0.0, 0.0))
        self.assertEqual((midx, midy, midz), (0.5, 0.25, 0.75))
        self.assertEqual(coll, 0)
        self.assertEqual(root, s3o.HEADER_SIZE)
        self.assertEqual(raw[tex1:].split(b"\0", 1)[0], b"test1.dds")
        self.assertEqual(raw[tex2:].split(b"\0", 1)[0], b"test2.dds")

    def test_roundtrip_simple_and_canonical_stability(self) -> None:
        model = make_small_model()
        raw1 = s3o.write_s3o_bytes(model)
        parsed = s3o.read_s3o_bytes(raw1)
        self.assertEqual(parsed, model)
        raw2 = s3o.write_s3o_bytes(parsed)
        self.assertEqual(raw1, raw2)
        self.assertEqual(s3o.roundtrip_bytes(raw1), raw1)

    def test_roundtrip_cube_example(self) -> None:
        model = create_simple_s3o.build_simple_cube_model()
        raw = s3o.write_s3o_bytes(model)
        parsed = s3o.read_s3o_bytes(raw)
        self.assertEqual(parsed, model)
        self.assertEqual(len(parsed.root.vertices), 24)
        self.assertEqual(len(parsed.root.indices), 36)
        mins, maxs = parsed.bounds()
        self.assertEqual(mins, (-8.0, 0.0, -8.0))
        self.assertEqual(maxs, (8.0, 16.0, 8.0))
        self.assertAlmostEqual(parsed.calc_draw_height(), 16.0, places=5)
        self.assertAlmostEqual(parsed.calc_draw_radius(), (3 * 16.0**2) ** 0.5 / 2.0, places=5)
        self.assertAlmostEqual(parsed.effective_height(), 16.0, places=5)
        report = s3o.validate_s3o(parsed)
        self.assertTrue(report.ok, [i.format() for i in report.issues])

    def test_piece_and_vertex_offsets(self) -> None:
        model = make_small_model()
        raw = s3o.write_s3o_bytes(model)
        parsed = s3o.read_s3o_bytes(raw)
        piece = parsed.root
        self.assertIsNotNone(piece.source_offset)
        off = piece.source_offset
        assert off is not None
        fields = struct.unpack_from("<13i", raw, off)
        name_off = fields[0]
        self.assertGreaterEqual(name_off, 0)
        self.assertEqual(raw[name_off : raw.find(b"\0", name_off)], b"root")
        verts_off = fields[4]
        self.assertEqual(verts_off % 4, 0)
        self.assertEqual(len(raw) >= verts_off + 3 * 32, True)
        idx_off = fields[8]
        self.assertEqual(struct.unpack_from("<3I", raw, idx_off), (0, 1, 2))

    def test_empty_piece_and_empty_textures(self) -> None:
        model = s3o.S3OModel(
            header=s3o.S3OHeader(radius=-5.0, height=0.0, midx=1.0, midy=2.0, midz=3.0),
            root=s3o.S3OPiece(name=""),
            texture1="",
            texture2="",
        )
        raw = s3o.write_s3o_bytes(model)
        parsed = s3o.read_s3o_bytes(raw)
        self.assertEqual(parsed, model)
        _, _, _, _, _, _, _, root_off, _, tex1_off, tex2_off = struct.unpack_from("<12si5f4i", raw, 0)
        self.assertEqual(root_off, 52)
        self.assertEqual(tex1_off, 0)
        self.assertEqual(tex2_off, 0)
        report = s3o.validate_s3o(parsed)
        self.assertTrue(report.ok)
        codes = {i.code for i in report.issues}
        self.assertIn("radius_fallback", codes)
        self.assertIn("no_texture1", codes)
        self.assertIn("no_texture2", codes)
        self.assertIn("empty_name", codes)
        self.assertEqual(parsed.effective_radius(), 0.0)

    def test_unicode_and_arbitrary_name_bytes_roundtrip(self) -> None:
        model = make_small_model()
        model.root.name = "turret_α"
        model.root.add_child(s3o.S3OPiece(name="child_\udcff"))
        raw = s3o.write_s3o_bytes(model)
        parsed = s3o.read_s3o_bytes(raw)
        self.assertEqual([p.name for p in parsed.pieces()], ["turret_α", "child_\udcff"])


class TestS3OHierarchyAndPrimitives(unittest.TestCase):
    def test_hierarchy_example_and_flatten_order(self) -> None:
        model = hierarchy_example.build_hierarchy_model()
        self.assertEqual([p.name for p in model.pieces()], ["base", "turret", "barrel", "antenna"])
        self.assertEqual(model.piece_map(), {"base": 0, "turret": 1, "barrel": 2, "antenna": 3})
        offsets = s3o.global_offsets(model)
        base = model.find_piece("base")
        turret = model.find_piece("turret")
        barrel = model.find_piece("barrel")
        antenna = model.find_piece("antenna")
        assert base and turret and barrel and antenna
        self.assertEqual(offsets[id(base)], (0.0, 0.0, 0.0))
        self.assertEqual(offsets[id(turret)], (0.0, 4.0, 0.0))
        self.assertEqual(offsets[id(barrel)], (0.0, 5.0, 2.5))
        self.assertEqual(offsets[id(antenna)], (6.0, 4.0, 0.0))
        self.assertIn(antenna, turret.children)
        self.assertNotIn(antenna, base.children)

    def test_reparent_piece_preserves_position_and_rejects_bad_moves(self) -> None:
        model = make_small_model()
        model.root.offset = (1.0, 2.0, 3.0)
        model.root.name = "root"
        a = s3o.S3OPiece(name="a")
        b = s3o.S3OPiece(name="b")
        c = s3o.S3OPiece(name="c")
        a.offset = (4.0, 0.0, 0.0)
        b.offset = (0.0, 5.0, 0.0)
        c.offset = (0.0, 0.0, 6.0)
        model.root.add_child(a)
        a.add_child(c)
        model.root.add_child(b)
        before = s3o.global_offsets(model)[id(c)]
        s3o.reparent_piece(model, c, b)
        after = s3o.global_offsets(model)[id(c)]
        self.assertEqual(before, after)
        self.assertIn(c, b.children)
        self.assertNotIn(c, a.children)
        with self.assertRaises(ValueError):
            s3o.reparent_piece(model, model.root, b)
        with self.assertRaises(ValueError):
            s3o.reparent_piece(model, b, c)  # b is not a descendant of c, but c's subtree? c is under b? no: c is child of b, so b->c invalid because b is ancestor of c? Wait b is ancestor of c, new parent c is descendant of b.
        with self.assertRaises(ValueError):
            s3o.reparent_piece(model, c, c)

    def test_primitive_types_quads_strips_and_triangulation(self) -> None:
        quad = s3o.S3OPiece(
            name="quad",
            vertices=[s3o.S3OVertex.from_values([x, 0, z, 0, 1, 0, 0, 0]) for x, z in ((0, 0), (1, 0), (1, 1), (0, 1))],
            indices=[0, 1, 2, 3],
            primitive_type=s3o.PRIM_QUADS,
        )
        strip = s3o.S3OPiece(
            name="strip",
            vertices=[s3o.S3OVertex.from_values([x, 0, 0, 0, 1, 0, 0, 0]) for x in range(5)],
            indices=[0, 1, 2, 0xFFFFFFFF, 2, 3, 4],
            primitive_type=s3o.PRIM_TRIANGLE_STRIP,
        )
        model = s3o.S3OModel(root=quad, texture1="t1", texture2="t2")
        quad.add_child(strip)
        raw = s3o.write_s3o_bytes(model)
        parsed = s3o.read_s3o_bytes(raw)
        self.assertEqual(parsed.root.primitive_type, s3o.PRIM_QUADS)
        self.assertEqual(parsed.root.children[0].indices, [0, 1, 2, 0xFFFFFFFF, 2, 3, 4])

        self.assertEqual(s3o.triangulate_indices([0, 1, 2, 3], s3o.PRIM_QUADS), [0, 1, 2, 0, 2, 3])
        self.assertEqual(
            s3o.triangulate_indices([0, 1, 2, 0xFFFFFFFF, 2, 3, 4], s3o.PRIM_TRIANGLE_STRIP),
            [0, 1, 2, 2, 3, 4],
        )
        # Engine-compat mode documents 2026.11.11 Trianglize behavior (3*n zeros + no winding swap).
        engine_strip = s3o.triangulate_indices([0, 1, 2, 0xFFFFFFFF, 2, 3, 4], s3o.PRIM_TRIANGLE_STRIP, engine_compat=True)
        self.assertEqual(engine_strip[: 21], [0] * 21)
        self.assertEqual(engine_strip[21:], [0, 1, 2, 2, 3, 4, 3, 4, 5][:6])  # note second marker windows skipped
        with self.assertRaises(ValueError):
            s3o.triangulate_indices([0, 1, 2], s3o.PRIM_QUADS)

        report = s3o.validate_s3o(parsed)
        self.assertTrue(report.ok)
        codes = {i.code for i in report.issues}
        self.assertIn("strip_engine_bug", codes)

    def test_validator_reports_errors_and_warnings(self) -> None:
        base = make_small_model()
        self.assertTrue(s3o.validate_s3o(base).ok)

        bad = copy.deepcopy(base)
        bad.header.version = 7
        bad.header.collision_data = 1
        bad.texture1 = ""
        bad.root.collision_data = 456
        bad.root.primitive_type = 2
        bad.root.indices = [0, 1]
        bad.root.vertex_type = 1
        bad.root.vertices[0].xpos = float("nan")
        bad.root.vertices[1].normal = (0.0, 0.0, 0.0)
        bad.root.add_child(s3o.S3OPiece(name="root"))
        report = s3o.validate_s3o(bad)
        self.assertFalse(report.ok)
        codes = {i.code for i in report.issues}
        for expected in (
            "version",
            "collision_data",
            "piece_collision_data",
            "quad_count",
            "vertex_type",
            "nonfinite_position",
            "bad_normals",
            "duplicate_name",
            "no_texture1",
        ):
            self.assertIn(expected, codes, expected)

        unknown = copy.deepcopy(base)
        unknown.root.primitive_type = 99
        self.assertIn("unknown_primitive", {i.code for i in s3o.validate_s3o(unknown).issues})

        bad_tri = copy.deepcopy(base)
        bad_tri.root.indices = [0, 1]
        self.assertIn("triangle_count", {i.code for i in s3o.validate_s3o(bad_tri).issues})

        bad_index = copy.deepcopy(base)
        bad_index.root.indices = [0, 1, 3]
        self.assertIn("index_range", {i.code for i in s3o.validate_s3o(bad_index).issues})

        bad_quad = copy.deepcopy(base)
        bad_quad.root.primitive_type = s3o.PRIM_QUADS
        bad_quad.root.indices = [0, 1, 2]
        self.assertIn("quad_count", {i.code for i in s3o.validate_s3o(bad_quad).issues})

        bad_marker = copy.deepcopy(base)
        bad_marker.root.indices = [0, 1, 0xFFFFFFFF]
        self.assertIn("strip_marker", {i.code for i in s3o.validate_s3o(bad_marker).issues})


class TestS3OCorruptedFiles(unittest.TestCase):
    def setUp(self) -> None:
        self.model = make_small_model()
        self.raw = s3o.write_s3o_bytes(self.model)
        # Locate piece offset and index table offset for patch-based corruption tests.
        self.root_off = struct.unpack_from("<i", self.raw, 36)[0]
        fields = struct.unpack_from("<13i", self.raw, self.root_off)
        self.vertices_off = fields[4]
        self.vertex_table_off = fields[8]

    def patched(self, offset: int, fmt: str, value: int | float) -> bytes:
        buf = bytearray(self.raw)
        struct.pack_into(fmt, buf, offset, value)
        return bytes(buf)

    def test_truncated_header(self) -> None:
        with self.assertRaises(s3o.S3OParseError):
            s3o.read_s3o_bytes(b"")
        with self.assertRaises(s3o.S3OParseError):
            s3o.read_s3o_bytes(self.raw[:51])

    def test_bad_magic(self) -> None:
        bad = b"NotS3O!!!!!\x00" + self.raw[12:]
        with self.assertRaises(s3o.S3OParseError):
            s3o.read_s3o_bytes(bad)
        # check_magic=False parses structurally and validator reports it
        model = s3o.read_s3o_bytes(bad, check_magic=False)
        self.assertIn("bad_magic", {i.code for i in s3o.validate_s3o(model).issues})

    def test_root_offset_out_of_bounds(self) -> None:
        for value in (-1, len(self.raw), len(self.raw) - 10):
            bad = self.patched(36, "<i", value)
            with self.assertRaises(s3o.S3OParseError):
                s3o.read_s3o_bytes(bad)

    def test_piece_negative_counts(self) -> None:
        # numVertices at +12, vertexTableSize at +28, numchildren at +4
        for field_off in (4, 12, 28):
            bad = self.patched(self.root_off + field_off, "<i", -1)
            with self.assertRaises(s3o.S3OParseError):
                s3o.read_s3o_bytes(bad)

    def test_array_offsets_out_of_bounds(self) -> None:
        # vertices offset (+16), index table offset (+32)
        for field_off in (16, 32):
            bad = self.patched(self.root_off + field_off, "<i", len(self.raw) - 2)
            with self.assertRaises(s3o.S3OParseError):
                s3o.read_s3o_bytes(bad)

    def test_unterminated_strings(self) -> None:
        buf = bytearray(self.raw)
        # texture1 offset points at appended non-NUL byte
        off = len(buf)
        buf.extend(b"A")
        struct.pack_into("<i", buf, 44, off)
        with self.assertRaises(s3o.S3OParseError):
            s3o.read_s3o_bytes(bytes(buf))

        buf2 = bytearray(self.raw)
        name_off = len(buf2)
        buf2.extend(b"piece_without_nul")
        struct.pack_into("<i", buf2, self.root_off, name_off)
        with self.assertRaises(s3o.S3OParseError):
            s3o.read_s3o_bytes(bytes(buf2))

    def test_cycles_and_shared_pieces(self) -> None:
        model = make_small_model()
        child = s3o.S3OPiece(name="child", vertices=model.root.vertices, indices=[0, 1, 2])
        model.root.add_child(child)
        # also a second child
        model.root.add_child(s3o.S3OPiece(name="child2"))
        raw = bytearray(s3o.write_s3o_bytes(model))
        root_off = struct.unpack_from("<i", raw, 36)[0]
        fields = struct.unpack_from("<13i", raw, root_off)
        children_off = fields[2]
        first_child = struct.unpack_from("<i", raw, children_off)[0]
        # cycle: first child points to root
        cyc = bytearray(raw)
        struct.pack_into("<i", cyc, first_child + 8, children_off)
        # point the first child's children table at a new table appended at end
        new_table = len(cyc)
        cyc.extend(struct.pack("<i", root_off))
        struct.pack_into("<i", cyc, first_child + 4, 1)
        struct.pack_into("<i", cyc, first_child + 8, new_table)
        with self.assertRaises(s3o.S3OParseError):
            s3o.read_s3o_bytes(bytes(cyc))

        # shared: both root children point to the same piece offset
        shared = bytearray(raw)
        struct.pack_into("<i", shared, children_off + 4, first_child)
        with self.assertRaises(s3o.S3OParseError):
            s3o.read_s3o_bytes(bytes(shared))

    def test_too_many_pieces_limit(self) -> None:
        model = make_small_model()
        model.root.add_child(s3o.S3OPiece(name="child"))
        raw = s3o.write_s3o_bytes(model)
        with self.assertRaises(s3o.S3OParseError):
            s3o.read_s3o_bytes(raw, max_pieces=1)


class TestS3OConversionAndCLI(unittest.TestCase):
    def test_json_dict_roundtrip(self) -> None:
        data = {
            "texture1": "a.dds",
            "texture2": "b.dds",
            "radius": 2.0,
            "height": 3.0,
            "midpos": [1, 2, 3],
            "pieces": [
                {
                    "name": "root",
                    "offset": [0, 0, 0],
                    "vertices": [[0, 0, 0, 0, 1, 0, 0, 0], [1, 0, 0, 0, 1, 0, 1, 0], [0, 0, 1, 0, 1, 0, 0, 1]],
                    "indices": [0, 1, 2],
                    "children": [{"name": "child", "offset": [0, 1, 0]}],
                }
            ],
        }
        model = s3o.model_from_dict(data)
        self.assertEqual(model.pieces()[1].name, "child")
        self.assertEqual(model.pieces()[1].offset, (0.0, 1.0, 0.0))
        dumped = s3o.model_to_dict(model)
        model2 = s3o.model_from_dict(dumped)
        self.assertEqual(model, model2)

    def test_obj_conversion(self) -> None:
        obj = """# simple quad with two groups
            v 0 0 0
            v 1 0 0
            v 1 0 1
            v 0 0 1
            vt 0 0
            vt 1 0
            vt 1 1
            vt 0 1
            vn 0 1 0
            g plate
            f 1/1/1 2/2/1 3/3/1 4/4/1
            g box
            v 0 1 0
            v 1 1 0
            v 1 1 1
            f -3 -1 -2
        """
        model = s3o.obj_to_model(obj, texture1="t1", texture2="t2")
        self.assertEqual(model.root.name, "root")
        self.assertEqual([c.name for c in model.root.children], ["plate", "box"])
        plate, box = model.root.children
        self.assertEqual(len(plate.indices), 6)  # quad -> 2 triangles
        self.assertEqual(len(plate.vertices), 4)
        self.assertEqual(len(box.indices), 3)
        self.assertEqual(len(box.vertices), 3)  # no normals -> flat triangle, computed normal
        for v in box.vertices:
            self.assertAlmostEqual(v.ynormal, 1.0)
        self.assertEqual(model.texture1, "t1")

        with self.assertRaises(ValueError):
            s3o.obj_to_model("# no faces\nv 0 0 0\n")

    def test_cli_info_validate_roundtrip_convert(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            model_path = tmpdir / "cube.s3o"
            create_simple_s3o.write_simple_example(model_path, textures=False)

            res = run_cli("info", str(model_path))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("pieces: 1", res.stdout)
            self.assertIn("vertices: 24", res.stdout)

            res_info_json = run_cli("info", str(model_path), "--json")
            self.assertEqual(res_info_json.returncode, 0, res_info_json.stderr)
            info = json.loads(res_info_json.stdout)
            self.assertEqual(info["piece_count"], 1)
            self.assertEqual(info["vertex_count"], 24)

            res = run_cli("validate", str(model_path))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("OK", res.stdout)

            canonical = tmpdir / "canonical.s3o"
            res = run_cli("roundtrip", str(model_path), str(canonical))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("byte-identical=True", res.stdout)
            self.assertEqual(model_path.read_bytes(), canonical.read_bytes())

            obj_path = tmpdir / "tri.obj"
            obj_path.write_text("v 0 0 0\nv 1 0 0\nv 0 0 1\nf 1 2 3\n", encoding="utf-8")
            out_path = tmpdir / "tri.s3o"
            res = run_cli("convert", str(obj_path), str(out_path), "--tex1", "a.dds", "--tex2", "b.dds")
            self.assertEqual(res.returncode, 0, res.stderr)
            parsed = s3o.read_s3o(out_path)
            self.assertEqual(parsed.texture1, "a.dds")
            self.assertEqual(len(parsed.root.indices), 3)

            json_path = tmpdir / "model.json"
            json_path.write_text(
                json.dumps(
                    {
                        "texture1": "j1.dds",
                        "texture2": "j2.dds",
                        "vertices": [[0, 0, 0, 0, 1, 0, 0, 0], [1, 0, 0, 0, 1, 0, 1, 0], [0, 0, 1, 0, 1, 0, 0, 1]],
                        "indices": [0, 1, 2],
                        "name": "tri",
                    }
                ),
                encoding="utf-8",
            )
            out_json = tmpdir / "fromjson.s3o"
            res = run_cli("convert", str(json_path), str(out_json))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(s3o.read_s3o(out_json).texture1, "j1.dds")

            corrupt = tmpdir / "bad.s3o"
            corrupt.write_bytes(b"not an s3o")
            res = run_cli("validate", str(corrupt), "--json")
            self.assertNotEqual(res.returncode, 0)
            payload = json.loads(res.stdout)
            self.assertFalse(payload["ok"])
            self.assertIn("parse_error", payload)

    def test_examples_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            cube = tmpdir / "cube.s3o"
            res = subprocess.run(
                [sys.executable, str(EXAMPLES_DIR / "create_simple_s3o.py"), str(cube)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(cube.exists())
            self.assertTrue((tmpdir / "cube_1.tga").exists())
            self.assertTrue((tmpdir / "cube_2.tga").exists())
            self.assertTrue(s3o.validate_s3o(s3o.read_s3o(cube)).ok)

            hier = tmpdir / "hier.s3o"
            res = subprocess.run(
                [sys.executable, str(EXAMPLES_DIR / "hierarchy_example.py"), str(hier), "--no-textures"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("barrel", res.stdout)
            parsed = s3o.read_s3o(hier)
            self.assertEqual([p.name for p in parsed.pieces()], ["base", "turret", "barrel", "antenna"])
            self.assertTrue(s3o.validate_s3o(parsed).ok)

            obj = tmpdir / "shape.obj"
            obj.write_text("v 0 0 0\nv 2 0 0\nv 2 2 0\nv 0 2 0\nf 1 2 3 4\n", encoding="utf-8")
            converted = tmpdir / "shape.s3o"
            res = subprocess.run(
                [
                    sys.executable,
                    str(EXAMPLES_DIR / "convert_example.py"),
                    str(obj),
                    str(converted),
                    "--tex1",
                    "x1.dds",
                    "--tex2",
                    "x2.dds",
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            parsed = s3o.read_s3o(converted)
            self.assertEqual(len(parsed.root.indices), 6)
            self.assertEqual(parsed.texture1, "x1.dds")


class TestCppReader(unittest.TestCase):
    @unittest.skipUnless(shutil.which("g++"), "g++ not available")
    def test_cpp_reader_compiles_and_validates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            binary = tmpdir / "s3o_reader"
            compile_res = subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O2",
                    "-Wall",
                    "-Wextra",
                    str(TOOLS_DIR / "s3o_reader.cpp"),
                    "-o",
                    str(binary),
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.assertEqual(compile_res.returncode, 0, compile_res.stderr)

            model_path = tmpdir / "cube.s3o"
            create_simple_s3o.write_simple_example(model_path, textures=False)
            res = subprocess.run([str(binary), str(model_path), "--dump"], capture_output=True, text=True, timeout=30)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("magic: \"Spring unit", res.stdout)
            self.assertIn("pieces: 1", res.stdout)
            self.assertIn("- base", res.stdout)
            self.assertIn("validation: OK", res.stdout)

            corrupted = tmpdir / "bad.s3o"
            corrupted.write_bytes(b"broken")
            res = subprocess.run([str(binary), str(corrupted)], capture_output=True, text=True, timeout=30)
            self.assertNotEqual(res.returncode, 0)


if __name__ == "__main__":
    unittest.main()
