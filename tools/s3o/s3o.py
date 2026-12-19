#!/usr/bin/env python3
"""Reader, writer, validator and small helpers for Recoil's S3O model format.

The binary layout follows the pinned RecoilEngine sources (tag 2026.11.11):
  rts/Rendering/Models/s3o.h
  rts/Rendering/Models/S3OParser.cpp
  rts/Rendering/Models/S3OParser.h

All integers/floats in the file are little-endian.  This module has no third-party
dependencies and keeps strings as UTF-8 (with surrogateescape for arbitrary bytes).
"""

from __future__ import annotations

import json
import math
import os
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Iterator, Sequence

MAGIC = b"Spring unit\x00"
HEADER_SIZE = 52
PIECE_SIZE = 52
VERTEX_SIZE = 32

PRIM_TRIANGLES = 0
PRIM_TRIANGLE_STRIP = 1
PRIM_QUADS = 2
PRIMITIVE_NAMES = {
    PRIM_TRIANGLES: "triangles",
    PRIM_TRIANGLE_STRIP: "triangle_strip",
    PRIM_QUADS: "quads",
}
INDEX_END = 0xFFFFFFFF  # -1 in the engine's int32 view, strip terminator

# From rts/Rendering/Models/3DModelDefs.hpp
MAX_MODEL_OBJECTS = 3840
AVG_MODEL_PIECES = 16
MAX_PIECES_PER_MODEL = 65535 - 1  # uint16 max - 1
INITIAL_PIECE_POOL_SIZE = MAX_MODEL_OBJECTS * AVG_MODEL_PIECES  # 61440

_HEADER_FMT = "<12si5f4i"
_PIECE_FMT = "<10i3f"
_VERTEX_FMT = "<8f"


class S3OError(Exception):
    """Base exception for S3O tooling."""


class S3OParseError(S3OError):
    """Raised when a byte stream is not a structurally valid S3O file."""


@dataclass
class S3OVertex:
    xpos: float = 0.0
    ypos: float = 0.0
    zpos: float = 0.0
    xnormal: float = 0.0
    ynormal: float = 1.0
    znormal: float = 0.0
    texu: float = 0.0
    texv: float = 0.0

    @property
    def pos(self) -> tuple[float, float, float]:
        return (self.xpos, self.ypos, self.zpos)

    @pos.setter
    def pos(self, value: Sequence[float]) -> None:
        self.xpos, self.ypos, self.zpos = (float(value[0]), float(value[1]), float(value[2]))

    @property
    def normal(self) -> tuple[float, float, float]:
        return (self.xnormal, self.ynormal, self.znormal)

    @normal.setter
    def normal(self, value: Sequence[float]) -> None:
        self.xnormal, self.ynormal, self.znormal = (
            float(value[0]),
            float(value[1]),
            float(value[2]),
        )

    @property
    def uv(self) -> tuple[float, float]:
        return (self.texu, self.texv)

    @uv.setter
    def uv(self, value: Sequence[float]) -> None:
        self.texu, self.texv = (float(value[0]), float(value[1]))

    @classmethod
    def from_values(cls, values: Sequence[float]) -> "S3OVertex":
        """Create from [x,y,z, nx,ny,nz, u,v] (an object/8-tuple is also accepted)."""
        if len(values) != 8:
            raise ValueError(f"vertex needs 8 numbers, got {len(values)}")
        return cls(*(float(v) for v in values))

    def pack(self) -> bytes:
        return struct.pack(
            _VERTEX_FMT,
            self.xpos,
            self.ypos,
            self.zpos,
            self.xnormal,
            self.ynormal,
            self.znormal,
            self.texu,
            self.texv,
        )

    @classmethod
    def unpack(cls, data: bytes, offset: int) -> "S3OVertex":
        return cls(*struct.unpack_from(_VERTEX_FMT, data, offset))


@dataclass
class S3OPiece:
    name: str = ""
    vertices: list[S3OVertex] = field(default_factory=list)
    indices: list[int] = field(default_factory=list)
    primitive_type: int = PRIM_TRIANGLES
    vertex_type: int = 0
    collision_data: int = 0
    xoffset: float = 0.0
    yoffset: float = 0.0
    zoffset: float = 0.0
    children: list["S3OPiece"] = field(default_factory=list)
    source_offset: int | None = field(default=None, compare=False, repr=False)

    @property
    def offset(self) -> tuple[float, float, float]:
        return (self.xoffset, self.yoffset, self.zoffset)

    @offset.setter
    def offset(self, value: Sequence[float]) -> None:
        self.xoffset, self.yoffset, self.zoffset = (
            float(value[0]),
            float(value[1]),
            float(value[2]),
        )

    def add_child(self, child: "S3OPiece") -> "S3OPiece":
        self.children.append(child)
        return child

    def iter_preorder(self) -> Iterator["S3OPiece"]:
        yield self
        for child in self.children:
            yield from child.iter_preorder()

    def get_name(self) -> str:
        return self.name

    def find(self, name: str) -> "S3OPiece | None":
        for piece in self.iter_preorder():
            if piece.name == name:
                return piece
        return None

    def __str__(self) -> str:
        return (
            f"Piece({self.name!r}, v={len(self.vertices)}, i={len(self.indices)}, "
            f"prim={PRIMITIVE_NAMES.get(self.primitive_type, self.primitive_type)}, "
            f"offset=({self.xoffset:g}, {self.yoffset:g}, {self.zoffset:g}))"
        )


@dataclass
class S3OHeader:
    magic: bytes = MAGIC
    version: int = 0
    radius: float = 0.0
    height: float = 0.0
    midx: float = 0.0
    midy: float = 0.0
    midz: float = 0.0
    root_piece: int = field(default=0, compare=False, repr=False)
    collision_data: int = 0
    texture1: int = field(default=0, compare=False, repr=False)
    texture2: int = field(default=0, compare=False, repr=False)

    @property
    def midpos(self) -> tuple[float, float, float]:
        return (self.midx, self.midy, self.midz)

    @midpos.setter
    def midpos(self, value: Sequence[float]) -> None:
        self.midx, self.midy, self.midz = (
            float(value[0]),
            float(value[1]),
            float(value[2]),
        )


@dataclass
class S3OModel:
    header: S3OHeader = field(default_factory=S3OHeader)
    root: S3OPiece = field(default_factory=lambda: S3OPiece(name="base"))
    texture1: str = ""
    texture2: str = ""

    @property
    def version(self) -> int:
        return self.header.version

    @version.setter
    def version(self, value: int) -> None:
        self.header.version = int(value)

    @property
    def radius(self) -> float:
        return self.header.radius

    @radius.setter
    def radius(self, value: float) -> None:
        self.header.radius = float(value)

    @property
    def height(self) -> float:
        return self.header.height

    @height.setter
    def height(self, value: float) -> None:
        self.header.height = float(value)

    @property
    def midpos(self) -> tuple[float, float, float]:
        return self.header.midpos

    @midpos.setter
    def midpos(self, value: Sequence[float]) -> None:
        self.header.midpos = value

    def pieces(self) -> list[S3OPiece]:
        """Flattened DFS pre-order piece list (same order as S3DModel::FlattenPieceTree)."""
        return list(self.root.iter_preorder())

    def piece_map(self) -> dict[str, int]:
        """Name -> flattened index; duplicate names keep the first index."""
        result: dict[str, int] = {}
        for i, piece in enumerate(self.pieces()):
            result.setdefault(piece.name, i)
        return result

    def find_piece(self, name: str) -> S3OPiece | None:
        return self.root.find(name)

    def bounds(self) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
        """Axis-aligned bounds in model space, mirroring S3OParser.cpp."""
        mins = [math.inf, math.inf, math.inf]
        maxs = [-math.inf, -math.inf, -math.inf]
        any_vertices = False

        def visit(piece: S3OPiece, parent_goffset: tuple[float, float, float]) -> None:
            nonlocal any_vertices
            goffset = (
                piece.xoffset + parent_goffset[0],
                piece.yoffset + parent_goffset[1],
                piece.zoffset + parent_goffset[2],
            )
            for v in piece.vertices:
                any_vertices = True
                mins[0] = min(mins[0], v.xpos + goffset[0])
                mins[1] = min(mins[1], v.ypos + goffset[1])
                mins[2] = min(mins[2], v.zpos + goffset[2])
                maxs[0] = max(maxs[0], v.xpos + goffset[0])
                maxs[1] = max(maxs[1], v.ypos + goffset[1])
                maxs[2] = max(maxs[2], v.zpos + goffset[2])
            for child in piece.children:
                visit(child, goffset)

        visit(self.root, (0.0, 0.0, 0.0))
        if not any_vertices:
            # Engine keeps DEF_MIN_SIZE/DEF_MAX_SIZE when there is no geometry; expose 0-size box.
            return ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
        return (tuple(mins), tuple(maxs))  # type: ignore[return-value]

    def calc_draw_radius(self) -> float:
        mins, maxs = self.bounds()
        return 0.5 * math.sqrt(sum((maxs[i] - mins[i]) ** 2 for i in range(3)))

    def calc_draw_height(self) -> float:
        mins, maxs = self.bounds()
        return maxs[1] - mins[1]

    def effective_radius(self) -> float:
        return self.header.radius if self.header.radius > 0.01 else self.calc_draw_radius()

    def effective_height(self) -> float:
        return self.header.height if self.header.height > 0.01 else self.calc_draw_height()


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------


def _encode_cstr(value: str) -> bytes:
    if "\x00" in value:
        raise ValueError(f"S3O string contains NUL: {value!r}")
    return value.encode("utf-8", errors="surrogateescape") + b"\x00"


def _decode_cstr(raw: bytes) -> str:
    return raw.decode("utf-8", errors="surrogateescape")


def _read_cstr(buf: bytes, offset: int, what: str) -> str:
    if not (0 <= offset < len(buf)):
        raise S3OParseError(f"{what}: string offset {offset} out of bounds (file size {len(buf)})")
    end = buf.find(b"\x00", offset)
    if end < 0:
        raise S3OParseError(f"{what}: unterminated string at offset {offset}")
    return _decode_cstr(buf[offset:end])


def _check_range(buf: bytes, offset: int, size: int, what: str) -> None:
    if offset < 0 or size < 0 or offset > len(buf) - size:
        raise S3OParseError(
            f"{what}: range [{offset}, {offset + size}) out of bounds (file size {len(buf)})"
        )


def flatten_pieces(model_or_root: S3OModel | S3OPiece) -> list[S3OPiece]:
    root = model_or_root.root if isinstance(model_or_root, S3OModel) else model_or_root
    return list(root.iter_preorder())


def piece_map(model_or_root: S3OModel | S3OPiece) -> dict[str, int]:
    if isinstance(model_or_root, S3OModel):
        return model_or_root.piece_map()
    result: dict[str, int] = {}
    for i, piece in enumerate(flatten_pieces(model_or_root)):
        result.setdefault(piece.name, i)
    return result


def global_offsets(model_or_root: S3OModel | S3OPiece) -> dict[int, tuple[float, float, float]]:
    """Map id(piece) to accumulated model-space translation (S3O has no rotation/scale)."""
    root = model_or_root.root if isinstance(model_or_root, S3OModel) else model_or_root
    result: dict[int, tuple[float, float, float]] = {}

    def visit(piece: S3OPiece, parent: tuple[float, float, float]) -> None:
        current = (
            parent[0] + piece.xoffset,
            parent[1] + piece.yoffset,
            parent[2] + piece.zoffset,
        )
        result[id(piece)] = current
        for child in piece.children:
            visit(child, current)

    visit(root, (0.0, 0.0, 0.0))
    return result


def reparent_piece(model_or_root: S3OModel | S3OPiece, child: S3OPiece, new_parent: S3OPiece) -> None:
    """Move child under new_parent while preserving its model-space position.

    S3O stores only parent-relative translations (no rotations/scales), so keeping the
    accumulated translation equal is enough:
        new_local = child_global - new_parent_global
    Raises ValueError for invalid moves (self/descendant/not found).
    """
    root = model_or_root.root if isinstance(model_or_root, S3OModel) else model_or_root
    if child is root:
        raise ValueError("cannot reparent the root piece")
    if child is new_parent:
        raise ValueError("cannot parent a piece to itself")
    if any(p is new_parent for p in child.iter_preorder()):
        raise ValueError("cannot parent a piece to one of its descendants")

    offsets = global_offsets(root)
    old_parent: S3OPiece | None = None

    def find_parent(node: S3OPiece) -> S3OPiece | None:
        for c in node.children:
            if c is child:
                return node
            found = find_parent(c)
            if found is not None:
                return found
        return None

    old_parent = find_parent(root)
    if old_parent is None:
        raise ValueError("child piece is not part of the tree")
    if new_parent not in root.iter_preorder():
        raise ValueError("new_parent is not part of the tree")
    if old_parent is new_parent:
        return

    old_parent.children.remove(child)
    new_parent.children.append(child)
    cg = offsets[id(child)]
    ng = offsets[id(new_parent)]
    child.xoffset = cg[0] - ng[0]
    child.yoffset = cg[1] - ng[1]
    child.zoffset = cg[2] - ng[2]


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------


def read_s3o_bytes(
    data: bytes | bytearray | memoryview,
    *,
    max_pieces: int = MAX_PIECES_PER_MODEL,
    check_magic: bool = True,
) -> S3OModel:
    """Parse S3O bytes into an S3OModel.

    The parser is strict about structural integrity (offsets, counts, strings,
    cycles/shared piece offsets) so corrupted files raise S3OParseError instead
    of silently reading out of bounds.  Engine semantics such as header version
    checking are intentionally left to validate_s3o().
    """
    buf = bytes(data)
    if len(buf) < HEADER_SIZE:
        raise S3OParseError(f"truncated header: {len(buf)} bytes, need {HEADER_SIZE}")

    (
        magic,
        version,
        radius,
        height,
        midx,
        midy,
        midz,
        root_piece,
        collision_data,
        texture1_off,
        texture2_off,
    ) = struct.unpack_from(_HEADER_FMT, buf, 0)

    if check_magic and magic != MAGIC:
        raise S3OParseError(f"bad magic {magic!r}, expected {MAGIC!r}")
    if root_piece < 0:
        raise S3OParseError(f"negative root piece offset {root_piece}")

    texture1 = "" if texture1_off == 0 else _read_cstr(buf, texture1_off, "texture1")
    texture2 = "" if texture2_off == 0 else _read_cstr(buf, texture2_off, "texture2")

    seen_offsets: set[int] = set()
    num_parsed = 0

    def parse_node(offset: int) -> tuple[S3OPiece, list[int]]:
        nonlocal num_parsed
        if offset in seen_offsets:
            raise S3OParseError(f"piece offset {offset} is referenced more than once (cycle or shared piece)")
        if offset < 0 or offset > len(buf) - PIECE_SIZE:
            raise S3OParseError(f"piece offset {offset} out of bounds (file size {len(buf)})")
        seen_offsets.add(offset)
        num_parsed += 1
        if num_parsed > max_pieces:
            raise S3OParseError(f"too many pieces (> {max_pieces})")

        (
            name_off,
            num_children,
            children_off,
            num_vertices,
            vertices_off,
            vertex_type,
            primitive_type,
            vertex_table_size,
            vertex_table_off,
            piece_collision_data,
            xoffset,
            yoffset,
            zoffset,
        ) = struct.unpack_from(_PIECE_FMT, buf, offset)

        name = _read_cstr(buf, name_off, f"piece@{offset} name")
        if num_children < 0:
            raise S3OParseError(f"piece '{name}' has negative child count {num_children}")
        if num_vertices < 0:
            raise S3OParseError(f"piece '{name}' has negative vertex count {num_vertices}")
        if vertex_table_size < 0:
            raise S3OParseError(f"piece '{name}' has negative index count {vertex_table_size}")

        child_offsets: list[int] = []
        if num_children > 0:
            _check_range(buf, children_off, 4 * num_children, f"piece '{name}' children table")
            child_offsets = list(struct.unpack_from(f"<{num_children}i", buf, children_off))
            for c in child_offsets:
                if c < 0:
                    raise S3OParseError(f"piece '{name}' has negative child offset {c}")

        vertices: list[S3OVertex] = []
        if num_vertices > 0:
            _check_range(buf, vertices_off, VERTEX_SIZE * num_vertices, f"piece '{name}' vertices")
            vertices = [
                S3OVertex.unpack(buf, vertices_off + i * VERTEX_SIZE)
                for i in range(num_vertices)
            ]

        indices: list[int] = []
        if vertex_table_size > 0:
            _check_range(buf, vertex_table_off, 4 * vertex_table_size, f"piece '{name}' index table")
            indices = list(struct.unpack_from(f"<{vertex_table_size}I", buf, vertex_table_off))

        piece = S3OPiece(
            name=name,
            vertices=vertices,
            indices=indices,
            primitive_type=primitive_type,
            vertex_type=vertex_type,
            collision_data=piece_collision_data,
            xoffset=xoffset,
            yoffset=yoffset,
            zoffset=zoffset,
            source_offset=offset,
        )
        return piece, child_offsets

    root, root_child_offsets = parse_node(root_piece)

    # Iterative DFS keeps order and avoids Python recursion limits on corrupted deep chains.
    stack: list[tuple[S3OPiece, Iterator[int]]] = [(root, iter(root_child_offsets))]
    while stack:
        parent, children_iter = stack[-1]
        try:
            child_off = next(children_iter)
        except StopIteration:
            stack.pop()
            continue
        child_piece, grand_children = parse_node(child_off)
        parent.children.append(child_piece)
        stack.append((child_piece, iter(grand_children)))

    header = S3OHeader(
        magic=magic,
        version=version,
        radius=radius,
        height=height,
        midx=midx,
        midy=midy,
        midz=midz,
        root_piece=root_piece,
        collision_data=collision_data,
        texture1=texture1_off,
        texture2=texture2_off,
    )
    return S3OModel(header=header, root=root, texture1=texture1, texture2=texture2)


def read_s3o(
    source: str | os.PathLike[str] | bytes | bytearray,
    *,
    max_pieces: int = MAX_PIECES_PER_MODEL,
    check_magic: bool = True,
) -> S3OModel:
    """Read an S3O file path (or raw bytes) into an S3OModel."""
    if isinstance(source, (bytes, bytearray)):
        return read_s3o_bytes(source, max_pieces=max_pieces, check_magic=check_magic)
    path = Path(source)
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise S3OError(f"cannot read {path}: {exc}") from exc
    return read_s3o_bytes(data, max_pieces=max_pieces, check_magic=check_magic)


# ---------------------------------------------------------------------------
# Writer (canonical deterministic layout)
# ---------------------------------------------------------------------------


class _Writer:
    def __init__(self) -> None:
        self.data = bytearray()
        self.piece_offsets: dict[int, int] = {}
        self.child_array_offsets: dict[int, int] = {}
        self.vertex_offsets: dict[int, int] = {}
        self.index_offsets: dict[int, int] = {}
        self.name_offsets: dict[int, int] = {}

    def align(self, alignment: int = 4) -> None:
        while len(self.data) % alignment:
            self.data.append(0)

    def append(self, raw: bytes) -> int:
        off = len(self.data)
        self.data.extend(raw)
        return off


def write_s3o_bytes(model: S3OModel) -> bytes:
    """Serialize model into a canonical S3O byte layout.

    Layout produced:
      header (52) | piece structs | child offset tables | vertex blocks |
      index blocks | NUL-terminated strings (4-byte aligned starts).
    The output is deterministic and byte-identical for repeated writes of the same model.
    """
    pieces = flatten_pieces(model)
    if len(pieces) > MAX_PIECES_PER_MODEL:
        raise ValueError(f"too many pieces: {len(pieces)} > {MAX_PIECES_PER_MODEL}")
    if len(pieces) == 0:
        raise ValueError("model must have a root piece")

    w = _Writer()
    w.data.extend(b"\x00" * HEADER_SIZE)

    # 1. Piece structs
    for piece in pieces:
        w.align(4)
        w.piece_offsets[id(piece)] = w.append(b"\x00" * PIECE_SIZE)

    # 2. Children tables
    for piece in pieces:
        if piece.children:
            w.align(4)
            off = len(w.data)
            w.child_array_offsets[id(piece)] = off
            for child in piece.children:
                w.data.extend(struct.pack("<i", w.piece_offsets[id(child)]))

    # 3. Vertex blocks
    for piece in pieces:
        if piece.vertices:
            w.align(4)
            w.vertex_offsets[id(piece)] = len(w.data)
            for vertex in piece.vertices:
                w.data.extend(vertex.pack())

    # 4. Index blocks
    for piece in pieces:
        if piece.indices:
            w.align(4)
            w.index_offsets[id(piece)] = len(w.data)
            for index in piece.indices:
                value = int(index)
                if not (-(1 << 31) <= value <= 0xFFFFFFFF):
                    raise ValueError(f"index out of uint32 range: {index}")
                if value < 0:
                    value &= 0xFFFFFFFF
                w.data.extend(struct.pack("<I", value))

    # 5. Strings
    def add_string(value: str) -> int:
        w.align(4)
        off = len(w.data)
        w.data.extend(_encode_cstr(value))
        return off

    for piece in pieces:
        w.name_offsets[id(piece)] = add_string(piece.name)
    tex1_off = add_string(model.texture1) if model.texture1 else 0
    tex2_off = add_string(model.texture2) if model.texture2 else 0

    # 6. Fill piece structs
    for piece in pieces:
        struct.pack_into(
            _PIECE_FMT,
            w.data,
            w.piece_offsets[id(piece)],
            w.name_offsets[id(piece)],
            len(piece.children),
            w.child_array_offsets.get(id(piece), 0),
            len(piece.vertices),
            w.vertex_offsets.get(id(piece), 0),
            piece.vertex_type,
            piece.primitive_type,
            len(piece.indices),
            w.index_offsets.get(id(piece), 0),
            piece.collision_data,
            piece.xoffset,
            piece.yoffset,
            piece.zoffset,
        )

    # 7. Fill header
    struct.pack_into(
        _HEADER_FMT,
        w.data,
        0,
        MAGIC,
        model.header.version,
        model.header.radius,
        model.header.height,
        model.header.midx,
        model.header.midy,
        model.header.midz,
        w.piece_offsets[id(model.root)],
        model.header.collision_data,
        tex1_off,
        tex2_off,
    )
    return bytes(w.data)


def write_s3o(model: S3OModel, path: str | os.PathLike[str] | None = None) -> bytes:
    """Serialize model. If path is given, write the bytes to that file too."""
    raw = write_s3o_bytes(model)
    if path is not None:
        Path(path).write_bytes(raw)
    return raw


def roundtrip_bytes(data: bytes) -> bytes:
    """Parse and re-emit a canonical S3O byte stream."""
    return write_s3o_bytes(read_s3o_bytes(data))


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Issue:
    severity: str  # "error" | "warning" | "info"
    code: str
    message: str
    piece: str | None = None

    def format(self) -> str:
        where = f" [piece '{self.piece}']" if self.piece is not None else ""
        return f"{self.severity.upper()}: {self.code}{where}: {self.message}"


@dataclass
class ValidationReport:
    issues: list[Issue] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "warning"]

    @property
    def ok(self) -> bool:
        return not self.errors

    def __bool__(self) -> bool:
        return self.ok


def validate_s3o(model: S3OModel, *, strict: bool = False) -> ValidationReport:
    """Validate semantic constraints and engine quirks of an S3OModel."""
    report = ValidationReport()

    def add(severity: str, code: str, message: str, piece: S3OPiece | None = None) -> None:
        report.issues.append(Issue(severity, code, message, piece.name if piece else None))

    if model.header.magic != MAGIC:
        add("error", "bad_magic", f"magic is {model.header.magic!r}, expected {MAGIC!r}")
    if model.header.version != 0:
        add("warning", "version", f"version is {model.header.version}, documented value is 0 (engine ignores it)")
    if model.header.collision_data != 0:
        add("error", "collision_data", f"header collisionData must be 0, got {model.header.collision_data}")

    if not (math.isfinite(model.header.radius) and math.isfinite(model.header.height)):
        add("error", "header_nonfinite", "radius/height contains NaN or Inf")
    if model.header.radius <= 0.01:
        add("info", "radius_fallback", f"radius {model.header.radius} <= 0.01; engine computes {model.calc_draw_radius():.4f}")
    if model.header.height <= 0.01:
        add("info", "height_fallback", f"height {model.header.height} <= 0.01; engine computes {model.calc_draw_height():.4f}")
    if not model.texture1:
        add("warning", "no_texture1", "texture1 is empty; engine will create a dummy red texture")
    if not model.texture2:
        add("warning", "no_texture2", "texture2 is empty; engine will create a dummy texture (alpha 1 => opaque)")

    pieces = flatten_pieces(model)
    if len(pieces) > MAX_PIECES_PER_MODEL:
        add("error", "too_many_pieces", f"{len(pieces)} pieces > MAX_PIECES_PER_MODEL ({MAX_PIECES_PER_MODEL})")
    elif len(pieces) > INITIAL_PIECE_POOL_SIZE:
        add(
            "warning",
            "piece_pool",
            f"{len(pieces)} pieces exceed the initial global pool of {INITIAL_PIECE_POOL_SIZE} pieces; "
            "AllocPiece throws std::bad_alloc without resizing",
        )

    names: dict[str, int] = {}
    for piece in pieces:
        if not piece.name:
            add("warning", "empty_name", "piece has an empty name", piece)
        if piece.name in names:
            add("warning", "duplicate_name", f"duplicate name (first at flattened index {names[piece.name]})", piece)
        else:
            names[piece.name] = names.get(piece.name, len(names))
        if piece.name and len(piece.name.encode("utf-8", "surrogateescape")) > 64:
            add("info", "long_name", "piece name is longer than 64 bytes", piece)
        if piece.vertex_type != 0:
            add("warning", "vertex_type", f"vertexType is {piece.vertex_type}; engine ignores it and expects 0", piece)
        if piece.collision_data != 0:
            add("error", "piece_collision_data", f"piece collisionData must be 0, got {piece.collision_data}", piece)
        if piece.primitive_type not in PRIMITIVE_NAMES:
            add(
                "warning",
                "unknown_primitive",
                f"unknown primitiveType {piece.primitive_type}; engine leaves indices untouched and draws GL_TRIANGLES",
                piece,
            )

        for field_name in ("xoffset", "yoffset", "zoffset"):
            if not math.isfinite(getattr(piece, field_name)):
                add("error", "nonfinite_offset", f"{field_name} is not finite", piece)

        num_vertices = len(piece.vertices)
        nonfinite_pos = 0
        nonfinite_uv = 0
        bad_normals = 0
        for v in piece.vertices:
            if not all(math.isfinite(c) for c in (*v.pos, *v.normal, *v.uv)):
                if not all(math.isfinite(c) for c in v.pos):
                    nonfinite_pos += 1
                if not all(math.isfinite(c) for c in v.uv):
                    nonfinite_uv += 1
                if not all(math.isfinite(c) for c in v.normal):
                    bad_normals += 1
            else:
                nlen2 = v.xnormal * v.xnormal + v.ynormal * v.ynormal + v.znormal * v.znormal
                if nlen2 < 1e-12 or abs(nlen2 - 1.0) > 0.05:
                    bad_normals += 1
        if nonfinite_pos:
            add("error", "nonfinite_position", f"{nonfinite_pos} vertices contain NaN/Inf positions", piece)
        if nonfinite_uv:
            add("error", "nonfinite_uv", f"{nonfinite_uv} vertices contain NaN/Inf UVs", piece)
        if bad_normals:
            add(
                "warning",
                "bad_normals",
                f"{bad_normals} of {num_vertices} normals are non-finite, zero or not ~unit length "
                "(engine logs invalid normals; non-finite ones become zero in S3OParser)",
                piece,
            )

        n = len(piece.indices)
        if piece.primitive_type == PRIM_TRIANGLES:
            if n % 3 != 0:
                add("error", "triangle_count", f"triangle index count {n} is not a multiple of 3", piece)
            for idx in piece.indices:
                if idx == INDEX_END:
                    add("error", "strip_marker", "0xFFFFFFFF terminator is only meaningful for primitiveType=1", piece)
                    break
                if idx >= num_vertices:
                    add("error", "index_range", f"index {idx} out of range (numVertices={num_vertices})", piece)
                    break
        elif piece.primitive_type == PRIM_TRIANGLE_STRIP:
            if n < 3:
                add("warning", "strip_too_short", f"triangle strip has {n} indices (<3); engine clears geometry", piece)
            else:
                add(
                    "warning",
                    "strip_engine_bug",
                    "primitiveType=1 is affected by a bug in 2026.11.11 SS3OPiece::Trianglize: "
                    "newIndices is resized to 3*n before push_back and winding is not alternated; "
                    "prefer converting strips to triangles",
                    piece,
                )
            for idx in piece.indices:
                if idx == INDEX_END:
                    continue
                if idx >= num_vertices:
                    add("error", "index_range", f"index {idx} out of range (numVertices={num_vertices})", piece)
                    break
        elif piece.primitive_type == PRIM_QUADS:
            if n % 4 != 0:
                add("error", "quad_count", f"quad index count {n} is not a multiple of 4; engine clears geometry", piece)
            for idx in piece.indices:
                if idx == INDEX_END:
                    add("error", "quad_marker", "0xFFFFFFFF terminator is not valid for quads", piece)
                    break
                if idx >= num_vertices:
                    add("error", "index_range", f"index {idx} out of range (numVertices={num_vertices})", piece)
                    break
        else:
            for idx in piece.indices:
                if idx != INDEX_END and idx >= num_vertices:
                    add("error", "index_range", f"index {idx} out of range (numVertices={num_vertices})", piece)
                    break

        if n and num_vertices == 0:
            add("error", "indices_without_vertices", "piece has indices but no vertices", piece)
        if n == 0:
            add("info", "no_geometry", "piece has no draw indices (allowed for empty/pivot pieces)", piece)

    return report


def triangulate_indices(
    indices: Sequence[int],
    primitive_type: int,
    *,
    engine_compat: bool = False,
) -> list[int]:
    """Convert quad/strip indices to a triangle list.

    engine_compat=True mirrors Recoil 2026.11.11 SS3OPiece::Trianglize, including the
    strip bug (3*n zero indices prepended and no winding alternation).  Default mode
    returns correct triangles (strip winding alternates, strips split on 0xFFFFFFFF).
    Non-finite/count errors raise ValueError.
    """
    idx = [int(i) & 0xFFFFFFFF if int(i) < 0 else int(i) for i in indices]
    if primitive_type == PRIM_TRIANGLES:
        return idx
    if primitive_type == PRIM_QUADS:
        if len(idx) % 4 != 0:
            raise ValueError("quad index count must be a multiple of 4")
        out: list[int] = []
        for i in range(0, len(idx), 4):
            a, b, c, d = idx[i : i + 4]
            out.extend((a, b, c, a, c, d))
        return out
    if primitive_type == PRIM_TRIANGLE_STRIP:
        if engine_compat:
            if len(idx) < 3:
                return []
            out = [0] * (len(idx) * 3)
            for i in range(0, len(idx) - 2):
                if idx[i] == INDEX_END or idx[i + 1] == INDEX_END or idx[i + 2] == INDEX_END:
                    continue
                out.extend((idx[i], idx[i + 1], idx[i + 2]))
            return out
        out = []
        strip: list[int] = []
        for value in idx + [INDEX_END]:
            if value != INDEX_END:
                strip.append(value)
                continue
            if len(strip) >= 3:
                for i in range(len(strip) - 2):
                    if i % 2 == 0:
                        out.extend((strip[i], strip[i + 1], strip[i + 2]))
                    else:
                        out.extend((strip[i + 1], strip[i], strip[i + 2]))
            strip.clear()
        return out
    raise ValueError(f"unknown primitive type {primitive_type}")


# ---------------------------------------------------------------------------
# Simple JSON model construction
# ---------------------------------------------------------------------------


def model_from_dict(data: dict[str, Any]) -> S3OModel:
    """Build an S3OModel from a small JSON-like dictionary.

    Schema:
      {
        "texture1": "name.dds", "texture2": "name2.dds",
        "version": 0,
        "radius": 0.0, "height": 0.0, "midpos": [x, y, z],
        "pieces": [ { "name", "offset": [x,y,z], "primitive_type": 0,
                      "vertex_type": 0,
                      "vertices": [[x,y,z,nx,ny,nz,u,v], ...],
                      "indices": [...],
                      "children": [...] } ]  # one root piece
      }
    A top-level "vertices"/"indices" shorthand is accepted as a single root piece.
    """
    if not isinstance(data, dict):
        raise ValueError("model JSON must be an object")

    def parse_vertex(raw: Any) -> S3OVertex:
        if isinstance(raw, dict):
            return S3OVertex(
                xpos=float(raw.get("x", raw.get("xpos", 0.0))),
                ypos=float(raw.get("y", raw.get("ypos", 0.0))),
                zpos=float(raw.get("z", raw.get("zpos", 0.0))),
                xnormal=float(raw.get("nx", raw.get("xnormal", 0.0))),
                ynormal=float(raw.get("ny", raw.get("ynormal", 1.0))),
                znormal=float(raw.get("nz", raw.get("znormal", 0.0))),
                texu=float(raw.get("u", raw.get("texu", 0.0))),
                texv=float(raw.get("v", raw.get("texv", 0.0))),
            )
        return S3OVertex.from_values(raw)

    def parse_piece(raw: dict[str, Any]) -> S3OPiece:
        offset = raw.get("offset", (0.0, 0.0, 0.0))
        piece = S3OPiece(
            name=str(raw.get("name", "")),
            vertices=[parse_vertex(v) for v in raw.get("vertices", [])],
            indices=[int(i) for i in raw.get("indices", [])],
            primitive_type=int(raw.get("primitive_type", raw.get("primitiveType", PRIM_TRIANGLES))),
            vertex_type=int(raw.get("vertex_type", raw.get("vertexType", 0))),
            collision_data=int(raw.get("collision_data", raw.get("collisionData", 0))),
        )
        piece.offset = offset
        for child in raw.get("children", []):
            piece.children.append(parse_piece(child))
        return piece

    header = S3OHeader(
        version=int(data.get("version", 0)),
        radius=float(data.get("radius", 0.0)),
        height=float(data.get("height", 0.0)),
        collision_data=int(data.get("collision_data", 0)),
    )
    if "midpos" in data:
        header.midpos = data["midpos"]

    pieces_raw = data.get("pieces")
    if pieces_raw:
        if not isinstance(pieces_raw, list):
            raise ValueError("'pieces' must be a list")
        if len(pieces_raw) == 1:
            root = parse_piece(pieces_raw[0])
        else:
            # Multiple top-level entries become children of an empty root pivot.
            root = S3OPiece(name=str(data.get("root_name", "root")))
            for item in pieces_raw:
                root.children.append(parse_piece(item))
    else:
        root = parse_piece(data)

    return S3OModel(
        header=header,
        root=root,
        texture1=str(data.get("texture1", data.get("tex1", ""))),
        texture2=str(data.get("texture2", data.get("tex2", ""))),
    )


def model_from_json(path: str | os.PathLike[str]) -> S3OModel:
    with open(path, "r", encoding="utf-8") as fh:
        return model_from_dict(json.load(fh))


def model_to_dict(model: S3OModel) -> dict[str, Any]:
    def piece_to_dict(piece: S3OPiece) -> dict[str, Any]:
        return {
            "name": piece.name,
            "offset": list(piece.offset),
            "primitive_type": piece.primitive_type,
            "vertex_type": piece.vertex_type,
            "vertices": [list(v.pos) + list(v.normal) + list(v.uv) for v in piece.vertices],
            "indices": list(piece.indices),
            "children": [piece_to_dict(c) for c in piece.children],
        }

    return {
        "version": model.header.version,
        "radius": model.header.radius,
        "height": model.header.height,
        "midpos": list(model.header.midpos),
        "texture1": model.texture1,
        "texture2": model.texture2,
        "pieces": [piece_to_dict(model.root)],
    }


def obj_to_model(
    text: str,
    *,
    scale: float = 1.0,
    texture1: str = "",
    texture2: str = "",
    use_groups_as_pieces: bool = True,
    root_name: str = "root",
) -> S3OModel:
    """Very small Wavefront OBJ -> S3O converter.

    Supported: v, vt, vn, f (v, v/vt, v//vn, v/vt/vn, negative indices), g/o.
    Not supported: materials, textures inside OBJ, smoothing groups beyond authored
    normals, curves, lines, quads preserved as quads (they are triangulated with a
    fan), animations, transforms/scales inside OBJ.  Coordinates are kept as-is
    (OBJ is assumed Y-up, matching the engine model frame).
    """
    positions: list[tuple[float, float, float]] = []
    texcoords: list[tuple[float, float]] = []
    normals: list[tuple[float, float, float]] = []
    groups: list[tuple[str, list[list[tuple[int, int | None, int | None]]]]] = []
    current_name: str | None = None
    current_faces: list[list[tuple[int, int | None, int | None]]] = []
    explicit_groups = False

    def ensure_group(name: str) -> None:
        nonlocal current_name, current_faces
        if current_name == name:
            return
        if current_name is not None:
            groups.append((current_name, current_faces))
        current_name = name
        current_faces = []

    for line_no, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        tag = parts[0]
        try:
            if tag == "v":
                if len(parts) < 4:
                    raise ValueError("vertex needs at least 3 coordinates")
                positions.append(
                    (float(parts[1]) * scale, float(parts[2]) * scale, float(parts[3]) * scale)
                )
            elif tag == "vt":
                u = float(parts[1]) if len(parts) > 1 else 0.0
                v = float(parts[2]) if len(parts) > 2 else 0.0
                texcoords.append((u, v))
            elif tag == "vn":
                if len(parts) < 4:
                    raise ValueError("normal needs 3 components")
                normals.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif tag in ("g", "o"):
                explicit_groups = True
                name = " ".join(parts[1:]) if len(parts) > 1 else "default"
                ensure_group(name)
            elif tag == "f":
                if current_name is None:
                    ensure_group("mesh")
                if len(parts) < 4:
                    raise ValueError("face needs at least 3 vertices")
                face: list[tuple[int, int | None, int | None]] = []
                for token in parts[1:]:
                    comps = token.split("/")
                    vi = int(comps[0])
                    tti = int(comps[1]) if len(comps) > 1 and comps[1] else None
                    vni = int(comps[2]) if len(comps) > 2 and comps[2] else None
                    if vi <= 0:
                        vi = len(positions) + vi
                    else:
                        vi -= 1
                    if not (0 <= vi < len(positions)):
                        raise ValueError(f"vertex index {token} out of range")
                    if tti is not None:
                        tti = len(texcoords) + tti if tti < 0 else tti - 1
                        if not (0 <= tti < len(texcoords)):
                            raise ValueError(f"texcoord index {token} out of range")
                    if vni is not None:
                        vni = len(normals) + vni if vni < 0 else vni - 1
                        if not (0 <= vni < len(normals)):
                            raise ValueError(f"normal index {token} out of range")
                    face.append((vi, tti, vni))
                current_faces.append(face)
        except (ValueError, IndexError) as exc:
            raise ValueError(f"OBJ line {line_no}: {exc}") from exc

    if current_name is not None:
        groups.append((current_name, current_faces))
    groups = [(name, faces) for name, faces in groups if faces]
    if not groups:
        raise ValueError("OBJ contains no faces")

    def sub(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
        return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

    def cross(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

    def normalize(n: tuple[float, float, float]) -> tuple[float, float, float]:
        length = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
        if length < 1e-12 or not math.isfinite(length):
            return (0.0, 1.0, 0.0)
        return (n[0] / length, n[1] / length, n[2] / length)

    def build_group_piece(name: str, faces: list[list[tuple[int, int | None, int | None]]]) -> S3OPiece:
        piece = S3OPiece(name=name, primitive_type=PRIM_TRIANGLES)
        # Fast indexed path is used when every corner carries an authored normal.
        all_have_normals = all(all(vni is not None for _, _, vni in face) for face in faces)
        if all_have_normals:
            lookup: dict[tuple[int, int | None, int], int] = {}
            for face in faces:
                for i in range(1, len(face) - 1):
                    tri = (face[0], face[i], face[i + 1])
                    for vi, tti, vni in tri:
                        assert vni is not None
                        key = (vi, tti, vni)
                        index = lookup.get(key)
                        if index is None:
                            pos = positions[vi]
                            uv = texcoords[tti] if tti is not None else (0.0, 0.0)
                            nrm = normalize(normals[vni])
                            index = len(piece.vertices)
                            lookup[key] = index
                            piece.vertices.append(
                                S3OVertex(
                                    xpos=pos[0], ypos=pos[1], zpos=pos[2],
                                    xnormal=nrm[0], ynormal=nrm[1], znormal=nrm[2],
                                    texu=uv[0], texv=uv[1],
                                )
                            )
                        piece.indices.append(index)
        else:
            for face in faces:
                for i in range(1, len(face) - 1):
                    tri = (face[0], face[i], face[i + 1])
                    p0, p1, p2 = (positions[c[0]] for c in tri)
                    flat = normalize(cross(sub(p1, p0), sub(p2, p0)))
                    for ci, (vi, tti, vni) in enumerate(tri):
                        pos = positions[vi]
                        uv = texcoords[tti] if tti is not None else (0.0, 0.0)
                        nrm = normalize(normals[vni]) if vni is not None else flat
                        piece.indices.append(len(piece.vertices))
                        piece.vertices.append(
                            S3OVertex(
                                xpos=pos[0], ypos=pos[1], zpos=pos[2],
                                xnormal=nrm[0], ynormal=nrm[1], znormal=nrm[2],
                                texu=uv[0], texv=uv[1],
                            )
                        )
        return piece

    if len(groups) == 1 and not (use_groups_as_pieces and explicit_groups):
        root = build_group_piece(groups[0][0], groups[0][1])
    else:
        root = S3OPiece(name=root_name)
        for name, faces in groups:
            root.children.append(build_group_piece(name, faces))

    return S3OModel(header=S3OHeader(), root=root, texture1=texture1, texture2=texture2)
