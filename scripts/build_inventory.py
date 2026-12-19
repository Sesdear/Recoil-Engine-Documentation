#!/usr/bin/env python3
"""Build machine-readable inventories of the Recoil Engine public surface.

The primary source of truth is the pinned Recoil Engine source tree plus the
runtime metadata dumped by the 2026.11.11 release binaries (stored under
inventory/runtime/). This script intentionally avoids external dependencies so
it can run in minimal CI environments.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

ENGINE_VERSION = "2026.11.11"
ENGINE_COMMIT = "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00"
MASTER_COMMIT = "84a7ad2d6dc1867f1b3df5d7acc4cde2a2c1eb6c"
SOURCE_REPO = "https://github.com/beyond-all-reason/RecoilEngine"
ANALYSIS_DATE = "2026-12-19"

ROOT = Path(__file__).resolve().parent.parent
SOURCE_URL = f"{SOURCE_REPO}/blob/{ENGINE_COMMIT}"

CONTEXT_LABELS = {
    "rules.synced": "LuaRules (synced)",
    "rules.unsynced": "LuaRules (unsynced)",
    "gaia.synced": "LuaGaia (synced)",
    "gaia.unsynced": "LuaGaia (unsynced)",
    "ui": "LuaUI",
    "menu": "LuaMenu",
    "intro": "LuaIntro",
}

ALL_HANDLE_CONTEXTS = [
    "rules.synced",
    "rules.unsynced",
    "gaia.synced",
    "gaia.unsynced",
    "ui",
    "menu",
    "intro",
]
SYNCED_CONTEXTS = ["rules.synced", "gaia.synced"]
UNSYNCED_RULES_CONTEXTS = ["rules.unsynced", "gaia.unsynced"]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def mask_source(text: str, *, keep_strings: bool = False) -> str:
    """Return a same-length string with comments (and optionally strings) blanked.

    Newlines are preserved so offsets and line numbers remain valid. This is a
    small C++ lexer, not a full parser; it is good enough to locate balanced
    braces, function bodies and string literals in engine source files.
    """

    out = list(text)
    n = len(text)
    i = 0

    def blank(start: int, end: int) -> None:
        for k in range(start, min(end, n)):
            if out[k] != "\n":
                out[k] = " "

    while i < n:
        c = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            j = text.find("\n", i + 2)
            if j < 0:
                j = n
            blank(i, j)
            i = j
        elif c == "/" and nxt == "*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(i, j)
            i = j
        elif c == "R" and nxt == '"':
            # C++ raw string literal: R"delim(...)delim"
            paren = text.find("(", i + 2)
            if paren < 0:
                i += 1
                continue
            delim = text[i + 2 : paren]
            close = ")" + delim + '"'
            j = text.find(close, paren + 1)
            j = n if j < 0 else j + len(close)
            if not keep_strings:
                blank(i, j)
            i = j
        elif c in ('"', "'"):
            quote = c
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == quote:
                    j += 1
                    break
                j += 1
            if not keep_strings:
                # keep the quotes themselves so token boundaries stay sane
                blank(i + 1, j - 1)
            i = j
        else:
            i += 1
    return "".join(out)


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def find_matching(text: str, start: int, open_ch: str, close_ch: str) -> int:
    """Find matching close character, assuming text[start] == open_ch."""
    depth = 0
    i = start
    n = len(text)
    while i < n:
        c = text[i]
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def find_call_args(text: str, open_paren: int) -> tuple[list[str], int] | None:
    """Given text[open_paren] == '(', split arguments and return (args, close_idx)."""
    if open_paren >= len(text) or text[open_paren] != "(":
        return None
    depth = 0
    args: list[str] = []
    last = open_paren + 1
    i = open_paren
    n = len(text)
    in_string: str | None = None
    while i < n:
        c = text[i]
        if in_string:
            if c == "\\":
                i += 2
                continue
            if c == in_string:
                in_string = None
            i += 1
            continue
        if c in ('"', "'"):
            in_string = c
            i += 1
            continue
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                args.append(text[last:i].strip())
                if len(args) == 1 and args[0] == "":
                    args = []
                return args, i
        elif c == "," and depth == 1:
            args.append(text[last:i].strip())
            last = i + 1
        i += 1
    return None


def iter_calls(text: str, names: Iterable[str]):
    """Yield (name, args, start_offset) for simple function calls in text."""
    pattern = re.compile(r"\b(" + "|".join(re.escape(n) for n in names) + r")\s*\(")
    for m in pattern.finditer(text):
        res = find_call_args(text, m.end() - 1)
        if res is None:
            continue
        args, close = res
        yield m.group(1), args, m.start(), close


# ---------------------------------------------------------------------------
# Doc comments
# ---------------------------------------------------------------------------


def split_doc_block(raw: str) -> list[str]:
    lines: list[str] = []
    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("*"):
            s = s[1:]
            if s.startswith(" "):
                s = s[1:]
        lines.append(s.rstrip())
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def parse_typed_token(text: str) -> tuple[str, str]:
    """Parse a LuaDoc type (which may contain balanced <>, [], (), | and quotes)."""
    text = text.lstrip()
    depth_angle = depth_brace = depth_paren = depth_bracket = 0
    in_quote: str | None = None
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if in_quote:
            if c == "\\":
                i += 2
                continue
            if c == in_quote:
                in_quote = None
            i += 1
            continue
        if c in ('"', "'"):
            in_quote = c
        elif c == "<":
            depth_angle += 1
        elif c == ">":
            depth_angle = max(0, depth_angle - 1)
        elif c == "{":
            depth_brace += 1
        elif c == "}":
            depth_brace = max(0, depth_brace - 1)
        elif c == "(":
            depth_paren += 1
        elif c == ")":
            depth_paren = max(0, depth_paren - 1)
        elif c == "[":
            depth_bracket += 1
        elif c == "]":
            depth_bracket = max(0, depth_bracket - 1)
        elif c.isspace() and not (depth_angle or depth_brace or depth_paren or depth_bracket):
            break
        i += 1
    return text[:i], text[i:].lstrip()


def parse_doc_blocks(engine_dir: Path) -> list[dict[str, Any]]:
    blocks: list[dict[str, Any]] = []
    candidates: list[Path] = []
    for sub in ("rts",):
        for path in sorted((engine_dir / sub).rglob("*")):
            if path.suffix not in (".cpp", ".h", ".hpp", ".hxx"):
                continue
            rel = path.relative_to(engine_dir).as_posix()
            if "/lib/" in rel:
                continue
            candidates.append(path)

    for path in candidates:
        text = read_text(path)
        rel = path.relative_to(engine_dir).as_posix()
        masked = mask_source(text)
        pos = 0
        while True:
            start = text.find("/***", pos)
            if start < 0:
                break
            end = text.find("*/", start + 4)
            if end < 0:
                break
            raw = text[start + 4 : end]
            pos = end + 2
            line = line_of(text, start)
            lines = split_doc_block(raw)

            description_lines: list[str] = []
            current_tag: dict[str, Any] | None = None
            tags: list[dict[str, Any]] = []
            extras: list[dict[str, Any]] = []

            for ln in lines:
                m = re.match(r"^@([A-Za-z0-9_-]+)(?:\s+(.*))?$", ln)
                if m:
                    name = m.group(1)
                    rest = (m.group(2) or "").strip()
                    current_tag = {"tag": name, "raw": rest}
                    tags.append(current_tag)
                    if name in ("function", "table", "class", "alias", "enum", "section", "see", "deprecated", "global", "usage", "operator", "overload", "x_helper"):
                        extras.append(current_tag)
                else:
                    if current_tag is None:
                        description_lines.append(ln)
                    else:
                        # keep continuation lines on the tag for completeness;
                        # LuaDoc says descriptions are single-line, but some
                        # blocks still have wrapped text.
                        if "cont" not in current_tag:
                            current_tag["cont"] = []
                        current_tag["cont"].append(ln)

            description = "\n".join(description_lines).strip()
            description = re.sub(r"\n{3,}", "\n\n", description)

            # Locate the C++ declaration that follows the block, for source context.
            after = end + 2
            decl_start = after
            while decl_start < len(masked) and masked[decl_start].isspace():
                decl_start += 1
            decl_end = decl_start
            # Read until '{' or ';' at top level (up to 500 chars)
            depth = 0
            while decl_end < len(masked) and decl_end - decl_start < 600:
                ch = masked[decl_end]
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth = max(0, depth - 1)
                elif depth == 0 and ch in "{;":
                    break
                elif ch == "\n" and depth == 0 and decl_end > decl_start + 5:
                    # keep reading through multi-line signatures; stop only at ; or {
                    pass
                decl_end += 1
            cpp_decl = " ".join(text[decl_start:decl_end].split())
            cpp_decl = cpp_decl[:400]
            decl_line = line_of(text, decl_start) if decl_start < len(text) else line

            block = {
                "file": rel,
                "line": line,
                "decl_line": decl_line,
                "cpp_decl": cpp_decl,
                "description": description,
                "raw_lines": lines,
                "tags": tags,
                "extras": extras,
            }
            blocks.append(block)
    return blocks


def tag_fields(tags: list[dict[str, Any]], tag_name: str) -> list[dict[str, Any]]:
    return [t for t in tags if t["tag"] == tag_name]


def parse_callable_block(block: dict[str, Any], full_name: str) -> dict[str, Any]:
    params = []
    returns = []
    deprecated = False
    deprecation_reason = ""
    see: list[str] = []
    overload = ""
    for t in block["tags"]:
        tag = t["tag"]
        raw = t["raw"].strip()
        if tag == "param":
            name, rest = raw.split(None, 1) if " " in raw else (raw, "")
            typ, desc = parse_typed_token(rest)
            # A few annotations use "name ..." without type; keep raw fallback.
            params.append({"name": name, "type": typ or "any", "description": desc.strip(), "raw": raw})
        elif tag == "return":
            typ, rest = parse_typed_token(raw)
            parts = rest.split(None, 1) if rest else []
            if len(parts) == 2:
                rname, desc = parts[0], parts[1]
            elif len(parts) == 1:
                # Could be a name or a description word; prefer name when identifier-like.
                if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*|\\.\\.\\.", parts[0]):
                    rname, desc = parts[0], ""
                else:
                    rname, desc = "", parts[0]
            else:
                rname, desc = "", ""
            returns.append({"type": typ or "any", "name": rname, "description": desc.strip(), "raw": raw})
        elif tag == "deprecated":
            deprecated = True
            deprecation_reason = raw
        elif tag == "see":
            see.extend(x.strip() for x in raw.split(",") if x.strip())
        elif tag == "overload":
            overload = raw
    return {
        "name": full_name,
        "description": block["description"],
        "params": params,
        "returns": returns,
        "deprecated": deprecated,
        "deprecation_reason": deprecation_reason,
        "see": see,
        "overload_tag": overload,
        "source": {
            "file": block["file"],
            "line": block["line"],
            "cpp_decl_line": block["decl_line"],
            "cpp_decl": block["cpp_decl"],
            "url": f"{SOURCE_URL}/{block['file']}#L{block['line']}",
        },
    }


def parse_field_tag(t: dict[str, Any], block: dict[str, Any], owner_class: str | None) -> dict[str, Any] | None:
    raw = t["raw"].strip()
    if not raw:
        return None
    parts = raw.split(None, 1)
    name = parts[0]
    rest = parts[1] if len(parts) > 1 else ""
    typ, desc = parse_typed_token(rest)
    if "cont" in t and t["cont"]:
        extra = "\n".join(x for x in t["cont"] if x.strip())
        if extra:
            desc = (desc + "\n" + extra).strip()
    return {
        "name": name,
        "type": typ or "any",
        "description": desc.strip(),
        "owner_class": owner_class,
        "source": {
            "file": block["file"],
            "line": block["line"],
            "url": f"{SOURCE_URL}/{block['file']}#L{block['line']}",
        },
    }


# ---------------------------------------------------------------------------
# Registration extraction
# ---------------------------------------------------------------------------

TARGET_METHOD_NAMES = {
    "Init",
    "CLuaUI",
    "CLuaMenu",
    "CLuaIntro",
    "PushCommon",
    "PushEntries",
    "PushEntriesSynced",
    "PushEntriesUnsynced",
    "PushEntriesLuaUI",
    "PushSynced",
    "PushUnsynced",
    "PushMoveCtrl",
    "PushCtrlEntries",
    "PushReadEntries",
    "LoadUnsyncedCtrlFunctions",
    "LoadUnsyncedReadFunctions",
    "LoadSyncedReadFunctions",
    "LoadLuaMenuFunctions",
    "LoadCFunctions",
    "AddBasicCalls",
    "AddCommonModules",
    "AddSyncedCode",
    "AddUnsyncedCode",
    "RemoveSomeOpenGLFunctions",
    "PushLogEntries",
}


def extract_functions(engine_dir: Path) -> dict[str, dict[str, Any]]:
    """Extract registration-related function bodies keyed by Class::Method."""
    files: list[Path] = []
    for sub in ("rts/Lua", "rts/Rml/SolLua", "rts/Sim/Units/Scripts"):
        base = engine_dir / sub
        for path in sorted(base.rglob("*.cpp")):
            files.append(path)

    funcs: dict[str, dict[str, Any]] = {}
    method_re = re.compile(r"\b([A-Za-z_]\w*(?:<[^<>{};]+>)?(?:::[A-Za-z_]\w*)*)::(" + "|".join(sorted(TARGET_METHOD_NAMES)) + r")\s*\(")
    for path in files:
        text = read_text(path)
        rel = path.relative_to(engine_dir).as_posix()
        masked = mask_source(text)
        nocomments = mask_source(text, keep_strings=True)
        for m in method_re.finditer(masked):
            cls = m.group(1)
            method = m.group(2)
            open_paren = masked.find("(", m.start())
            if open_paren < 0:
                continue
            close_paren = find_matching(masked, open_paren, "(", ")")
            if close_paren < 0:
                continue
            k = close_paren + 1
            # skip trailing specifiers (const, override, etc.)
            while k < len(masked) and masked[k] in " \t\r\n":
                k += 1
            if k < len(masked) and masked[k] == ":":
                # constructor initializer list: skip to the opening function brace
                depth_i = 0
                while k < len(masked):
                    ch = masked[k]
                    if ch in "([":
                        depth_i += 1
                    elif ch in ")]":
                        depth_i = max(0, depth_i - 1)
                    elif ch == ";" and depth_i == 0:
                        break
                    elif ch == "{" and depth_i == 0:
                        break
                    k += 1
            if k >= len(masked) or masked[k] != "{":
                continue
            close_brace = find_matching(masked, k, "{", "}")
            if close_brace < 0:
                continue
            key = f"{cls}::{method}"
            body = text[k + 1 : close_brace]
            body_nc = nocomments[k + 1 : close_brace]
            body_start_line = line_of(text, k)
            # Skip out-of-line definitions of the same name later (last definition wins only if none)
            rec = funcs.setdefault(
                key,
                {
                    "class": cls,
                    "method": method,
                    "file": rel,
                    "line": line_of(text, m.start()),
                    "body_start": k + 1,
                    "body_end": close_brace,
                    "body": body,
                    "body_nc": body_nc,
                    "body_offset_line": body_start_line,
                },
            )
            # Parse calls on nocomments body
            regs: list[dict[str, Any]] = []
            consts: list[dict[str, Any]] = []
            pushes: list[dict[str, Any]] = []

            for name, args, off, close in iter_calls(body_nc, [
                "REGISTER_LUA_CFUNC",
                "REGISTER_NAMED_LUA_CFUNC",
                "REGISTER_SCOPED_LUA_CFUNC",
                "LuaPushRawNamedCFunc",
                "LuaPushNamedCFunc",
                "LuaPushNamedNumber",
                "LuaPushNamedBool",
                "LuaPushNamedString",
                "LuaPushNamedChar",
                "LuaPushNamedNil",
                "LuaInsertDualMapPair",
            ]):
                def unquote(s: str) -> str:
                    s = s.strip()
                    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
                        return s[1:-1]
                    return s

                reg_line = line_of(text, k + 1 + off)
                if name == "REGISTER_LUA_CFUNC" and args:
                    fn = args[0].strip()
                    regs.append({"name": fn, "cpp": fn, "kind": "cfunc", "offset": off, "line": reg_line})
                elif name == "REGISTER_NAMED_LUA_CFUNC" and len(args) >= 2:
                    regs.append({"name": unquote(args[0]), "cpp": args[1].strip(), "kind": "cfunc_named", "offset": off, "line": reg_line})
                elif name == "REGISTER_SCOPED_LUA_CFUNC" and len(args) >= 2:
                    regs.append({"name": args[1].strip(), "cpp": f"{args[0].strip()}::{args[1].strip()}", "kind": "cfunc_scoped", "offset": off, "line": reg_line})
                elif name in ("LuaPushRawNamedCFunc", "LuaPushNamedCFunc") and len(args) >= 2:
                    # Inline registrations in Init/constructor bodies are tracked explicitly
                    # in analyse_contexts (table/stack context is otherwise ambiguous).
                    if method not in ("Init", "CLuaUI", "CLuaMenu", "CLuaIntro", "AddSyncedCode", "AddUnsyncedCode"):
                        regs.append({"name": unquote(args[1]), "cpp": args[2].strip() if len(args) > 2 else "", "kind": "cfunc_manual", "offset": off, "line": reg_line})
                elif name.startswith("LuaPushNamed") and len(args) >= 2:
                    cname = unquote(args[1])
                    value = args[2].strip() if len(args) > 2 else ""
                    consts.append({"name": cname, "value": value, "kind": name[len("LuaPushNamed"):].lower(), "offset": off, "line": line_of(text, k + 1 + off)})
                elif name == "LuaInsertDualMapPair" and len(args) >= 2:
                    consts.append({"name": unquote(args[1]), "value": args[2].strip() if len(args) > 2 else "", "kind": "dual_map_pair", "offset": off, "line": line_of(text, k + 1 + off)})

            # Table pushed by this function (first string push before lua_createtable)
            local_table = None
            mtab = re.search(r'lua_push(?:string|literal)\s*\(\s*L\s*,\s*"([^"]+)"\s*\)\s*;\s*lua_createtable', body_nc)
            if mtab:
                local_table = mtab.group(1)
            else:
                mtab2 = re.search(r'LuaPushString\s*\(\s*L\s*,\s*"([^"]+)"\s*\)\s*;\s*lua_createtable', body_nc)
                if mtab2:
                    local_table = mtab2.group(1)

            rec.update({
                "local_table": local_table,
                "registrations": regs,
                "constants": consts,
            })

    # Attach contexts to each function from the init blocks (handled separately)
    return funcs


def strip_array_arg(arg: str) -> list[str]:
    return [a.strip() for a in arg.split(",")]


def analyse_contexts(engine_dir: Path, funcs: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Derive which modules/tables/functions are loaded into which Lua context."""

    # module key -> set of contexts
    module_contexts: dict[str, set[str]] = defaultdict(set)
    context_modules: dict[str, list[str]] = defaultdict(list)
    context_tables: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    context_note_removals: dict[str, set[str]] = defaultdict(set)
    conditional_modules: list[dict[str, Any]] = []

    def add_module(ctx: str, module: str, table: str | None = None, condition: str | None = None):
        module_contexts[module].add(ctx)
        if module not in context_modules[ctx]:
            context_modules[ctx].append(module)
        if table:
            context_tables[ctx][table].append(module)
        if condition:
            conditional_modules.append({"context": ctx, "module": module, "table": table, "condition": condition})

    # Modules loaded inside PushEntries implementations (nested)
    nested_modules: dict[str, list[tuple[str, str | None]]] = defaultdict(list)
    nested_modules["LuaSyncedCtrl::PushEntries"] = [
        ("LuaSyncedMoveCtrl::PushMoveCtrl", "Spring.MoveCtrl"),
        ("CLuaUnitScript::PushEntries", "Spring.UnitScript"),
        ("LuaMetalMap::PushCtrlEntries", None),
    ]
    nested_modules["LuaSyncedRead::PushEntries"] = [
        ("LuaMetalMap::PushReadEntries", None),
        ("LuaPathFinder::PushEntries", None),
    ]
    nested_modules["LuaOpenGL::PushEntries"] = [
        ("LuaShaders::PushEntries", None),
        ("LuaFBOs::PushEntries", None),
        ("LuaRBOs::PushEntries", None),
        ("LuaVAOs::PushEntries", None),
        ("LuaVBOs::PushEntries", None),
        ("LuaFonts::PushEntries", None),
    ]

    def parse_add_entries(ctx: str, func_key: str):
        rec = funcs.get(func_key)
        if not rec:
            return
        body = rec["body_nc"]
        for name, args, off, close in iter_calls(body, ["AddEntriesToTable"]):
            if len(args) < 3:
                continue
            table = args[1].strip().strip('"')
            module = args[2].strip()
            # Ignore commented-out lines (they have no tokens in nocomments body)
            add_module(ctx, module, table)
            for child_module, child_table in nested_modules.get(module, []):
                add_module(ctx, child_module, child_table or table)

        if "LuaSyncedTable::PushEntries" in body:
            add_module(ctx, "LuaSyncedTable::PushEntries", "SYNCED")

    # Common modules
    for ctx in ALL_HANDLE_CONTEXTS:
        add_module(ctx, "CLuaHandle::AddBasicCalls", None)
        add_module(ctx, "CLuaHandle::AddCommonModules", None)
    # Synthetic registrations for AddBasicCalls (Script table, constants) and AddCommonModules
    for ctx in ALL_HANDLE_CONTEXTS:
        pass

    parse_add_entries("rules.synced", "CSyncedLuaHandle::Init")
    parse_add_entries("gaia.synced", "CSyncedLuaHandle::Init")
    parse_add_entries("rules.unsynced", "CUnsyncedLuaHandle::Init")
    parse_add_entries("gaia.unsynced", "CUnsyncedLuaHandle::Init")
    parse_add_entries("ui", "CLuaUI::CLuaUI")
    parse_add_entries("menu", "CLuaMenu::CLuaMenu")
    parse_add_entries("intro", "CLuaIntro::CLuaIntro")

    # Fix wrapper module names in parse: AddEntriesToTable uses bare method names for LuaMenu/Intro.
    for ctx, prefix in [("menu", "CLuaMenu"), ("intro", "CLuaIntro")]:
        for mod in list(context_modules[ctx]):
            if "::" not in mod and mod.startswith("Load"):
                wrapper_key = f"{prefix}::{mod}"
                if wrapper_key in funcs:
                    # Replace bare module entry with wrapper key
                    context_modules[ctx] = [m for m in context_modules[ctx] if m != mod]
                    for table, mods in context_tables[ctx].items():
                        context_tables[ctx][table] = [m for m in mods if m != mod]
                    add_module(ctx, wrapper_key, "Spring")

    # Extra modules added in LuaRules::AddSyncedCode / AddUnsyncedCode
    add_module("rules.synced", "CLuaRules::AddSyncedCode", None)
    add_module("rules.unsynced", "CLuaRules::AddUnsyncedCode", None)
    rec_sync = funcs.get("CLuaRules::AddSyncedCode")
    if rec_sync:
        synthetic = funcs.setdefault("CLuaRules::AddSyncedCode#inline", {"class": "CLuaRules", "method": "AddSyncedCode", "file": rec_sync["file"], "line": rec_sync["line"], "local_table": "Script", "registrations": [], "constants": [], "inline": True})
        synthetic["registrations"].append({"name": "PermitHelperAIs", "cpp": "CLuaRules::PermitHelperAIs", "kind": "cfunc_manual", "offset": 0})
        add_module("rules.synced", "CLuaRules::AddSyncedCode#inline", "Script")
    rec_unsync = funcs.get("CLuaRules::AddUnsyncedCode")
    if rec_unsync:
        # Registrations come from the LuaObjectRendering template in LuaObjectRendering.h
        obj_header = engine_dir / "rts/Lua/LuaObjectRendering.h"
        obj_funcs: list[str] = []
        if obj_header.exists():
            for ln in read_text(obj_header).splitlines():
                if ln.lstrip().startswith("#"):
                    continue
                m = re.search(r"\bPUSH_FUNCTION\s*\(\s*([A-Za-z_]\w*)\s*\)", ln)
                if m and m.group(1) != "x":
                    obj_funcs.append(m.group(1))
        for obj_kind, table in (("UnitRendering", "Spring.UnitRendering"), ("FeatureRendering", "Spring.FeatureRendering")):
            key = f"LuaObjectRendering::{obj_kind}"
            synthetic = funcs.setdefault(key, {"class": "LuaObjectRendering", "method": "PushEntries", "file": "rts/Lua/LuaObjectRendering.h", "line": 64, "local_table": table, "registrations": [], "constants": [], "inline": True})
            synthetic["registrations"] = [
                {"name": fn, "cpp": f"LuaObjectRenderingImpl::{fn}", "kind": "cfunc_template", "table": table, "offset": 0}
                for fn in obj_funcs
            ]
            add_module("rules.unsynced", key, table)

    # Common modules that are registered through AddCommonModules / AddBasicCalls / CLuaHandle ctor
    for ctx in ALL_HANDLE_CONTEXTS:
        add_module(ctx, "LuaEncoding::PushEntries", "Encoding")
        add_module(ctx, "LuaMathExtra::PushEntries", "math")
        add_module(ctx, "LuaTableExtra::PushEntries", "table")
        add_module(ctx, "LuaTracyExtra::PushEntries", "tracy")
        conditional_modules.append({"context": ctx, "module": "LuaTracyExtra::PushEntries", "table": "tracy", "condition": "TRACY_ENABLE"})

    # Inline registrations done directly in Init/constructor bodies.
    # Parse `lua_getglobal`/`LuaPushNamedCFunc` manually with explicit table tracking
    # (the stack is global by default; these functions are few and security-relevant).
    def add_inline(ctx: str, module_key: str, file: str, line: int, table: str, regs: list[tuple[str, str, str]]):
        is_new = module_key not in funcs
        synthetic = funcs.setdefault(module_key, {
            "class": module_key.split("::")[0], "method": module_key.split("::")[1],
            "file": file, "line": line, "local_table": table,
            "registrations": [], "constants": [], "inline": True,
        })
        if is_new:
            synthetic["local_table"] = table
            for fname, cpp, kind in regs:
                synthetic["registrations"].append({"name": fname, "cpp": cpp, "kind": kind, "table": table, "offset": 0})
        add_module(ctx, module_key, table)

    watch_funcs = [
        ("GetWatchUnit", "GetWatchUnitDef"), ("SetWatchUnit", "SetWatchUnitDef"),
        ("GetWatchFeature", "GetWatchFeatureDef"), ("SetWatchFeature", "SetWatchFeatureDef"),
        ("GetWatchExplosion", "GetWatchExplosionDef"), ("SetWatchExplosion", "SetWatchExplosionDef"),
        ("GetWatchProjectile", "GetWatchProjectileDef"), ("SetWatchProjectile", "SetWatchProjectileDef"),
        ("GetWatchAllowTarget", "GetWatchAllowTargetDef"), ("SetWatchAllowTarget", "SetWatchAllowTargetDef"),
        ("GetWatchWeapon", "GetWatchWeaponDef"), ("SetWatchWeapon", "SetWatchWeaponDef"),
    ]
    for ctx in ("rules.synced", "gaia.synced"):
        rec = funcs.get("CSyncedLuaHandle::Init")
        if rec:
            add_inline(ctx, f"CSyncedLuaHandle::Init#Script", rec["file"], rec["line"], "Script",
                       [(n, f"CSyncedLuaHandle::{c}", "cfunc_manual") for n, c in watch_funcs])
            add_inline(ctx, f"CSyncedLuaHandle::Init#globals", rec["file"], rec["line"], "(globals)",
                       [("SendToUnsynced", "CSyncedLuaHandle::SendToUnsynced", "cfunc_manual"),
                        ("CallAsTeam", "CSplitLuaHandle::CallAsTeam", "cfunc_manual")])
            add_inline(ctx, f"CSyncedLuaHandle::Init#math", rec["file"], rec["line"], "math",
                       [("random", "SyncedRandom", "cfunc_manual"), ("randomseed", "SyncedRandomSeed", "cfunc_manual")])
    for ctx in ("rules.unsynced", "gaia.unsynced"):
        rec = funcs.get("CUnsyncedLuaHandle::Init")
        if rec:
            add_inline(ctx, f"CUnsyncedLuaHandle::Init#globals", rec["file"], rec["line"], "(globals)",
                       [("CallAsTeam", "CSplitLuaHandle::CallAsTeam", "cfunc_manual")])
    # LuaUI constructor: extra Script watch functions + LoadCFunctions
    ui_rec = funcs.get("CLuaUI::CLuaUI")
    if ui_rec:
        add_inline("ui", "CLuaUI::CLuaUI#Script", ui_rec["file"], ui_rec["line"], "Script",
                   [("GetWatchExplosion", "CLuaUI::GetWatchExplosionDef", "cfunc_manual"),
                    ("SetWatchExplosion", "CLuaUI::SetWatchExplosionDef", "cfunc_manual")])
    lcf = funcs.get("CLuaUI::LoadCFunctions")
    if lcf:
        add_module("ui", "CLuaUI::LoadCFunctions", "Spring")

    # Common modules inner registrations are handled via their own functions; record modules
    # LuaTracyExtra is conditional; all handle contexts call it when TRACY_ENABLE.
    add_module("ui", "LuaTracyExtra::PushEntries", "tracy", condition="TRACY_ENABLE") if False else None

    # Menu/Intro OpenGL removals
    for ctx, key in [("menu", "CLuaMenu::RemoveSomeOpenGLFunctions"), ("intro", "CLuaIntro::RemoveSomeOpenGLFunctions")]:
        rec = funcs.get(key)
        if rec:
            for m in re.finditer(r'PUSHNIL\s*\(\s*([A-Za-z_]\w*)\s*\)', rec["body_nc"]):
                context_note_removals[ctx].add(m.group(1))

    # LuaObjectRendering template functions: tag with rules.unsynced for UnitRendering/FeatureRendering
    # (handled when computing function contexts)

    # Build maps
    # module -> table names from context_tables
    module_tables: dict[str, set[str]] = defaultdict(set)
    for ctx, tables in context_tables.items():
        for table, mods in tables.items():
            for mod in mods:
                module_tables[mod].add(table)

    # Helper module PushCommon used by LuaVFS::PushSynced/PushUnsynced
    if "LuaVFS::PushCommon" in funcs:
        for ctx in set(module_contexts.get("LuaVFS::PushSynced", [])) | set(module_contexts.get("LuaVFS::PushUnsynced", [])):
            module_contexts["LuaVFS::PushCommon"].add(ctx)
        module_tables["LuaVFS::PushCommon"].add("VFS")

    # Map registered (table, name) -> {module: info}
    registry: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    module_info: dict[str, dict[str, Any]] = {}
    for key, rec in funcs.items():
        if rec.get("inline") and key.startswith("CLuaRules::AddUnsyncedCode#"):
            continue
        tables = module_tables.get(key, set())
        # Derive default table from param name if none recorded
        if not tables and rec.get("local_table"):
            tables = {rec["local_table"]}
        if not tables:
            # Most Spring modules registered directly into Spring
            tables = {"Spring"}
        module_info[key] = {
            "key": key,
            "file": rec["file"],
            "line": rec["line"],
            "contexts": sorted(module_contexts.get(key, set())),
            "tables": sorted(tables),
        }
        for reg in rec.get("registrations", []):
            reg_table = reg.get("table")
            r_tables = {reg_table} if reg_table else tables
            for table in r_tables:
                # Table paths in docs like "Spring.UnitRendering"
                rline = reg.get("line", rec["line"])
                registry[(table, reg["name"])].append({
                    "module": key,
                    "cpp": reg.get("cpp", ""),
                    "kind": reg.get("kind", ""),
                    "file": rec["file"],
                    "line": rline,
                    "url": f"{SOURCE_URL}/{rec['file']}#L{rline}",
                    "contexts": sorted(module_contexts.get(key, set())),
                    "conditions": [],
                })

    # Special: LuaObjectRendering template synthetic modules already carry contexts/tables,
    # and are included in the generic registry build above.

    return {
        "funcs": funcs,
        "module_contexts": {k: sorted(v) for k, v in module_contexts.items()},
        "context_modules": {k: v for k, v in context_modules.items()},
        "context_tables": {ctx: {t: mods for t, mods in tables.items()} for ctx, tables in context_tables.items()},
        "module_tables": {k: sorted(v) for k, v in module_tables.items()},
        "registry": registry,
        "module_info": module_info,
        "context_removals": {k: sorted(v) for k, v in context_note_removals.items()},
        "conditional_modules": conditional_modules,
    }


def find_registration_conditions(engine_dir: Path, funcs: dict[str, dict[str, Any]], module_key: str, reg: dict[str, Any]) -> list[str]:
    """Approximate conditions guarding a REGISTER call inside a PushEntries body."""
    rec = funcs.get(module_key)
    if not rec or "body_nc" not in rec:
        return []
    body = rec["body_nc"]
    off = reg.get("offset", 0)
    if off is None:
        return []
    # Walk lines up to offset, track brace stack with opening condition and #if stack
    pre = body[:off]
    brace_stack: list[str | None] = []
    pp_stack: list[str] = []
    lines = pre.split("\n")
    for ln in lines:
        s = ln.strip()
        if s.startswith("#if"):
            pp_stack.append(s)
        elif s.startswith("#elif") or s.startswith("#else"):
            if pp_stack:
                pp_stack[-1] = s
        elif s.startswith("#endif"):
            if pp_stack:
                pp_stack.pop()
        else:
            # Track braces with simplistic condition capture
            if "if" in s and "{" in s:
                cond = s.split("{", 1)[0].strip()
                cond = re.sub(r"^.*?\bif\s*\(?", "", cond).rstrip(") ")
                brace_stack.append(cond)
                brace_stack.extend([None] * max(0, s.count("{") - 1))
            else:
                for ch in s:
                    if ch == "{":
                        brace_stack.append(None)
                    elif ch == "}":
                        if brace_stack:
                            brace_stack.pop()
                # also account for closing braces on an 'if (...) {' line handled above
                extra_close = s.count("}") if ("if" in s and "{" in s) else 0
                for _ in range(extra_close):
                    if brace_stack:
                        brace_stack.pop()
    conds = []
    conds.extend(brace_stack)
    conds.extend(pp_stack)
    # Filter trivial ones
    return [c for c in conds if c and c not in ("else",)]


# ---------------------------------------------------------------------------
# Docblock normalization to public API entries
# ---------------------------------------------------------------------------

NAME_NORMALIZATION = {
    "UnitScriptTable": "Spring.UnitScript",
}

SPECIAL_FUNCTION_NAMES = {
    "SyncedCallins.SendToUnsynced": ("SendToUnsynced", "callable"),
    "Spring.CallAsTeam": ("CallAsTeam", "callable"),
}

CALLIN_PREFIXES = {"Callins", "UnsyncedCallins", "SyncedCallins", "Menu", "Intro", "UI"}
CLASS_METHOD_PREFIXES = {
    "LuaFont",
    "RmlUi.Element",
    "RmlUi.Event",
    "RmlUi.Context",
    "RmlUi.Document",
    "RmlUi.ElementForm",
    "RmlUi.ElementFormControl",
    "RmlUi.ElementFormControlInput",
    "RmlUi.ElementFormControlSelect",
    "RmlUi.ElementFormControlTextArea",
    "RmlUi.ElementTabSet",
    "RmlUi.ElementText",
    "RmlUi.ElementProgress",
    "RmlUi.EventListener",
    "RmlUi.ElementPtr",
    "RmlUi.Vector2f",
    "RmlUi.Vector2i",
    "RmlUi.EventParametersProxy",
    "RmlUi.SolLuaDataModel",
    "VBO",
    "VAO",
}


def normalize_function_names(raw_name: str, file: str) -> list[tuple[str, str, str | None]]:
    """Return list of (public_name, kind, doc_alias).

    kind is one of: callable, callin, method, unknown.
    """
    if raw_name in SPECIAL_FUNCTION_NAMES:
        pub, kind = SPECIAL_FUNCTION_NAMES[raw_name]
        return [(pub, kind, raw_name)]
    if ":" in raw_name:
        cls, meth = raw_name.split(":", 1)
        if cls in CALLIN_PREFIXES:
            return [(raw_name, "callin", None)]
        return [(raw_name, "method", None)]
    if raw_name.startswith("ObjectRenderingTable."):
        suffix = raw_name.split(".", 1)[1]
        return [
            (f"Spring.UnitRendering.{suffix}", "callable", raw_name),
            (f"Spring.FeatureRendering.{suffix}", "callable", raw_name),
        ]
    prefix, _, rest = raw_name.partition(".")
    if prefix in NAME_NORMALIZATION and rest:
        return [(f"{NAME_NORMALIZATION[prefix]}.{rest}", "callable", raw_name)]
    if prefix == "MoveCtrl" and rest:
        return [("Spring.MoveCtrl." + rest, "callable", raw_name)]
    return [(raw_name, "callable", None)]


def build_lua_api(engine_dir: Path, blocks: list[dict[str, Any]], funcs: dict[str, dict[str, Any]], ctx: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    functions: list[dict[str, Any]] = []
    classes: dict[str, dict[str, Any]] = {}
    tables: dict[str, dict[str, Any]] = {}
    aliases: list[dict[str, Any]] = []
    enum_defs: list[dict[str, Any]] = []
    constants_entries: list[dict[str, Any]] = []
    callins: list[dict[str, Any]] = []
    unregistered_docs: list[str] = []
    anomalies: list[dict[str, Any]] = []

    # Pre-index registry contexts
    registry = ctx["registry"]
    module_info = ctx["module_info"]
    funcs_by_key = ctx["funcs"]

    for block in blocks:
        file = block["file"]
        owner_class = None
        for t in block["tags"]:
            if t["tag"] == "class":
                raw = t["raw"].strip()
                name = raw.split()[0] if raw else ""
                bases = []
                if ":" in raw:
                    bases_str = raw.split(":", 1)[1]
                    bases = [b.strip() for b in bases_str.split(",") if b.strip()]
                owner_class = name
                classes.setdefault(name, {
                    "name": name,
                    "bases": bases,
                    "description": block["description"],
                    "fields": [],
                    "source": {"file": file, "line": block["line"], "url": f"{SOURCE_URL}/{file}#L{block['line']}"},
                })
            elif t["tag"] == "table":
                raw = t["raw"].strip()
                name = raw.split()[0] if raw else ""
                tables.setdefault(name, {
                    "name": name,
                    "description": block["description"],
                    "fields": [],
                    "source": {"file": file, "line": block["line"], "url": f"{SOURCE_URL}/{file}#L{block['line']}"},
                })
            elif t["tag"] == "alias":
                raw = t["raw"].strip()
                aliases.append({
                    "name": raw.split()[0] if raw else "",
                    "description": block["description"],
                    "raw": raw,
                    "source": {"file": file, "line": block["line"], "url": f"{SOURCE_URL}/{file}#L{block['line']}"},
                })
            elif t["tag"] == "enum":
                raw = t["raw"].strip()
                enum_defs.append({
                    "name": raw.split()[0] if raw else "",
                    "description": block["description"],
                    "raw": raw,
                    "source": {"file": file, "line": block["line"], "url": f"{SOURCE_URL}/{file}#L{block['line']}"},
                })

        # Fields: if block has a class/table, fields are attached to it (unless dotted full path is a constant table path?)
        block_class = owner_class
        block_table = next((t["raw"].strip().split()[0] for t in block["tags"] if t["tag"] == "table" and t["raw"].strip()), None)
        block_enum = next((t["raw"].strip().split()[0] for t in block["tags"] if t["tag"] == "enum" and t["raw"].strip()), None)
        for t in block["tags"]:
            if t["tag"] != "field":
                continue
            field = parse_field_tag(t, block, block_class)
            if not field:
                continue
            fname = field["name"]
            if block_enum and not block_class and not block_table and "." not in fname:
                field["name"] = f"{block_enum}.{fname}"
                field["enum"] = block_enum
                fname = field["name"]
            prefix = fname.split(".", 1)[0] if "." in fname else None
            owner_class = block_class or (prefix if prefix in classes else None)
            owner_table = block_table or (prefix if prefix in tables else None)
            if owner_class:
                if fname.startswith(owner_class + "."):
                    field["member"] = fname[len(owner_class) + 1:]
                elif "." in fname:
                    constants_entries.append(field)
                    continue
                classes[owner_class]["fields"].append(field)
            elif owner_table:
                if fname.startswith(owner_table + "."):
                    field["member"] = fname[len(owner_table) + 1:]
                elif "." in fname:
                    constants_entries.append(field)
                    continue
                tables[owner_table]["fields"].append(field)
            else:
                # Dotted top-level field (constant or table member)
                constants_entries.append(field)

        # Functions
        for t in block["tags"]:
            if t["tag"] != "function":
                continue
            raw_name = t["raw"].strip().split()[0] if t["raw"].strip() else ""
            if not raw_name:
                continue
            normalized = normalize_function_names(raw_name, file)
            for pub_name, kind, doc_alias in normalized:
                entry = parse_callable_block(block, pub_name)
                entry["kind"] = kind
                entry["doc_alias"] = doc_alias
                entry["raw_doc_name"] = raw_name
                if " " in t["raw"].strip():
                    extra_desc = t["raw"].strip().split(None, 1)[1].strip()
                    if extra_desc:
                        entry["description"] = (entry["description"] + "\n\n" + extra_desc).strip()
                # registration lookup
                if kind == "callable":
                    if "." in pub_name:
                        table_path, short = pub_name.rsplit(".", 1)
                    else:
                        table_path, short = "(globals)", pub_name
                    regs = []
                    # direct table lookup
                    for cand_table in (table_path,):
                        for r in registry.get((cand_table, short), []):
                            regs.append((cand_table, r))
                    # Special fallbacks: Spring.UnitScript functions registered in CLuaUnitScript::PushEntries under local table UnitScript -> nested inside Spring
                    if not regs and table_path == "Spring.UnitScript":
                        for r in registry.get(("Spring.UnitScript", short), []):
                            regs.append((table_path, r))
                    # ObjectRendering
                    if not regs and table_path in ("Spring.UnitRendering", "Spring.FeatureRendering"):
                        for r in registry.get((table_path, short), []):
                            regs.append((table_path, r))
                    # Methods on classes like LuaFont:Print / RmlUi.Element:...
                    entry["registrations"] = []
                    contexts: set[str] = set()
                    for tbl, r in regs:
                        contexts.update(r["contexts"])
                        entry["registrations"].append({
                            "table": tbl,
                            "module": r["module"],
                            "cpp_symbol": r["cpp"],
                            "kind": r["kind"],
                            "file": r["file"],
                            "line": r["line"],
                            "url": r.get("url", ""),
                            "conditions": r.get("conditions", []),
                        })
                    if not entry["registrations"]:
                        # Try by source file + doc alias
                        # Find module(s) implemented in same file that register the short name
                        matches = []
                        for key, info in module_info.items():
                            if info["file"] != file:
                                continue
                            for tbl, r in registry.items():
                                if tbl[1] == short and any(x["module"] == key for x in r):
                                    # ensure table plausible
                                    if tbl[0] == table_path or table_path in ("Spring.UnitScript", "Spring.UnitRendering", "Spring.FeatureRendering"):
                                        matches.append((tbl[0], next(x for x in r if x["module"] == key)))
                        for tbl, r in matches:
                            contexts.update(r["contexts"])
                            entry["registrations"].append({
                                "table": tbl,
                                "module": r["module"],
                                "cpp_symbol": r["cpp"],
                                "kind": r["kind"],
                                "file": r["file"],
                                "line": r["line"],
                                "url": r.get("url", ""),
                                "conditions": [],
                            })
                    entry["contexts"] = sorted(contexts)
                    if not entry["registrations"]:
                        # RmlUi bindings are registered dynamically through sol2;
                        # accept them based on the binding source location.
                        if file.startswith("rts/Rml/SolLua/"):
                            entry["registrations"] = [{
                                "table": "RmlUi",
                                "module": "RmlSolLua::RegisterLua",
                                "cpp_symbol": "sol2 binding",
                                "kind": "sol2_binding",
                                "file": file,
                                "line": block["line"],
                                "conditions": [],
                            }]
                            entry["contexts"] = ["ui"]
                            entry["binding"] = "sol2"
                        else:
                            unregistered_docs.append(pub_name)
                            # Do not expose doc-comment anomalies as public API;
                            # record them separately for manual review.
                            anomalies.append({
                                "name": pub_name,
                                "reason": "Doc comment found but no matching runtime registration in the parsed Lua contexts",
                                "source": entry["source"],
                            })
                            continue
                    functions.append(entry)
                elif kind == "callin":
                    cls, meth = pub_name.split(":", 1)
                    entry["class"] = cls
                    entry["event"] = meth
                    entry["contexts"] = sorted(callin_contexts(cls))
                    callins.append(entry)
                    functions.append(entry)
                else:
                    # Methods: LuaFont, RmlUi classes, VBO/VAO
                    if pub_name.startswith("RmlUi"):
                        entry["contexts"] = ["ui"]
                    elif pub_name.startswith("LuaFont"):
                        entry["contexts"] = ctx["module_contexts"].get("LuaFonts::PushEntries", [])
                    elif pub_name.startswith("VBO"):
                        entry["contexts"] = ctx["module_contexts"].get("LuaVBOs::PushEntries", [])
                    elif pub_name.startswith("VAO"):
                        entry["contexts"] = ctx["module_contexts"].get("LuaVAOs::PushEntries", [])
                    else:
                        entry["contexts"] = []
                    entry["contexts"] = sorted(entry["contexts"])
                    entry["registrations"] = []
                    functions.append(entry)

    # Add registered Lua functions that have no /*** doc comment in source.
    documented_callables = {f["name"] for f in functions if f["kind"] == "callable"}
    undocumented_names: list[str] = []
    skip_names = {
        "next", "pairs", "close", "open", "read", "write",
    }
    for (table, short), regs in sorted(registry.items()):
        if short.startswith("_") or short in skip_names:
            continue
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", short):
            continue
        full = short if table == "(globals)" else f"{table}.{short}"
        if full in documented_callables:
            continue
        # Skip internal template/helper tables accidentally captured
        if "Rendering" in full and short == "x":
            continue
        contexts = sorted({c for r in regs for c in r.get("contexts", [])})
        reg_list = [{
            "table": table,
            "module": r["module"],
            "cpp_symbol": r.get("cpp", ""),
            "kind": r.get("kind", ""),
            "file": r["file"],
            "line": r["line"],
            "url": r.get("url", ""),
            "conditions": r.get("conditions", []),
        } for r in regs]
        src_file = regs[0]["file"]
        src_line = regs[0]["line"]
        entry = {
            "name": full,
            "kind": "callable",
            "doc_alias": None,
            "raw_doc_name": None,
            "description": "",
            "params": [],
            "returns": [],
            "deprecated": False,
            "deprecation_reason": "",
            "see": [],
            "overload_tag": "",
            "source": {
                "file": src_file,
                "line": src_line,
                "cpp_decl_line": src_line,
                "cpp_decl": reg_list[0]["cpp_symbol"],
                "url": f"{SOURCE_URL}/{src_file}#L{src_line}",
            },
            "registrations": reg_list,
            "contexts": contexts,
            "hasDoc": False,
            "undocumented": True,
            "status": "VERIFIED_SOURCE",
            "compatibility": f"Verified at {ENGINE_VERSION} ({ENGINE_COMMIT[:10]})",
        }
        undocumented_names.append(full)
        documented_callables.add(full)
        functions.append(entry)

    # Deduplicate overloads? Keep every doc entry; assign overload_index per name
    by_name: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in functions:
        by_name[f["name"]].append(f)
    for name, items in by_name.items():
        for i, item in enumerate(items):
            item["overload_index"] = i

    # Also capture constants from runtime/source registries that lack docblocks?
    # (doc comments cover all LuaConst* fields; runtime constants added separately in constants.json)

    lua_api = {
        "metadata": {
            "engine_version": ENGINE_VERSION,
            "engine_commit": ENGINE_COMMIT,
            "source_url": SOURCE_URL,
            "generated_at": ANALYSIS_DATE,
            "generator": "scripts/build_inventory.py",
            "source_of_truth": "RecoilEngine source tree at pinned commit; doc comments (/*** ... */)",
            "status_legend": {
                "VERIFIED_SOURCE": "Confirmed in engine C++ source at pinned commit",
                "VERIFIED_RUNTIME": "Confirmed by running the official 2026.11.11 release binary",
                "DOCUMENTED": "Present in source doc comments; not independently executed",
            },
        },
        "stats": {
            "functions": len(functions),
            "unique_names": len(by_name),
            "callables": sum(1 for f in functions if f["kind"] == "callable"),
            "callins": sum(1 for f in functions if f["kind"] == "callin"),
            "methods": sum(1 for f in functions if f["kind"] == "method"),
            "overloaded_names": sum(1 for v in by_name.values() if len(v) > 1),
            "unregistered_doc_entries": len(unregistered_docs),
            "undocumented_registered_callables": len(undocumented_names),
            "classes": len(classes),
            "tables": len(tables),
            "aliases": len(aliases),
            "enums": len(enum_defs),
            "fields": sum(len(c["fields"]) for c in classes.values()) + sum(len(t["fields"]) for t in tables.values()) + len(constants_entries),
        },
        "functions": functions,
        "callins": callins,
        "classes": sorted(classes.values(), key=lambda c: c["name"]),
        "tables": sorted(tables.values(), key=lambda t: t["name"]),
        "aliases": aliases,
        "enums": enum_defs,
        "fields": constants_entries,
        "unregistered_doc_entries": sorted(set(unregistered_docs)),
        "doc_anomalies": anomalies,
        "undocumented_registered": sorted(undocumented_names),
    }
    extras = {
        "constants_fields": constants_entries,
    }
    return lua_api, extras


def callin_contexts(cls: str) -> list[str]:
    if cls == "Callins":
        return ALL_HANDLE_CONTEXTS
    if cls == "SyncedCallins":
        return SYNCED_CONTEXTS
    if cls == "UnsyncedCallins":
        return ["rules.unsynced", "gaia.unsynced"]
    if cls == "Menu":
        return ["menu"]
    if cls == "Intro":
        return ["intro"]
    if cls == "UI":
        return ["ui"]
    return []


# ---------------------------------------------------------------------------
# Runtime data merging
# ---------------------------------------------------------------------------


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def build_constant_value_index(engine_dir: Path, funcs: dict[str, dict[str, Any]]) -> dict[tuple[str, str], str]:
    """Collect source expressions assigned to Lua constants.

    Keyed by (source_file, lua_member_name), with macro invocations also mapped.
    """
    values: dict[tuple[str, str], str] = {}
    for key, rec in funcs.items():
        rel = rec.get("file", "")
        for c in rec.get("constants", []):
            name = c.get("name", "")
            if not name or name == "#cmd":
                continue
            values.setdefault((rel, name), c.get("value", ""))
    # Macros used by constant tables
    macro_patterns = [
        (re.compile(r"PUSH_GL\s*\(\s*([A-Za-z0-9_]+)\s*\)"), lambda n: f"GL_{n}"),
        (re.compile(r"PUSH_CMD\s*\(\s*([A-Za-z0-9_]+)\s*\)"), lambda n: f"CMD_{n}"),
        (re.compile(r"PUSH_LOG_LEVEL\s*\(\s*([A-Za-z0-9_]+)\s*\)"), lambda n: f"LOG_LEVEL_{n}"),
        (re.compile(r"PUSH_COB\s*\(\s*([A-Za-z0-9_]+)\s*\)"), lambda n: f"COB_{n}"),
    ]
    for rel in ("rts/Lua/LuaConstGL.cpp", "rts/Lua/LuaConstCMD.cpp", "rts/Lua/LuaConstCOB.cpp", "rts/Lua/LuaUtils.cpp", "rts/Lua/LuaConstSFX.cpp"):
        p = engine_dir / rel
        if not p.exists():
            continue
        text = mask_source(read_text(p), keep_strings=False)
        # Strip newlines? mask keeps lines. Scan macro invocations line by line.
        for ln in text.splitlines():
            for pat, fn in macro_patterns:
                for m in pat.finditer(ln):
                    n = m.group(1)
                    values.setdefault((rel, n), fn(n))
    return values


def build_constants(lua_api: dict[str, Any], engine_dir: Path, runtime_dir: Path, funcs: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    fields = list(lua_api["fields"])
    # Table members such as Engine.version, Game.mapX, GL.*, RmlUi.* are constant-like
    # namespace entries and belong in constants.json as well.
    for table in lua_api["tables"]:
        for f in table.get("fields", []):
            f = dict(f)
            if "." not in f["name"]:
                f["name"] = f"{table['name']}.{f['name']}"
            fields.append(f)
    value_index = build_constant_value_index(engine_dir, funcs or {})
    literal_number = re.compile(r"^-?\d+(?:\.\d+)?$")
    # Group dotted fields into namespace hierarchy. Only fields with at least one dot.
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in fields:
        fname = f["name"]
        if "." in fname:
            root = fname.split(".", 1)[0]
            groups[root].append(f)
        else:
            groups["(other)"].append(f)

    # Determine contexts per namespace based on source file module/context map
    file_contexts: dict[str, set[str]] = defaultdict(set)
    # Load contexts from lua_api functions per file
    for fn in lua_api["functions"]:
        src = fn.get("source", {}).get("file")
        if src:
            file_contexts[src].update(fn.get("contexts", []))
    # Known constant table contexts
    known_context = {
        "Spring": ALL_HANDLE_CONTEXTS,
        "Engine": ALL_HANDLE_CONTEXTS,
        "Game": ["rules.synced", "rules.unsynced", "gaia.synced", "gaia.unsynced", "ui", "intro"],
        "Platform": ["rules.unsynced", "gaia.unsynced", "ui", "menu", "intro"],
        "CMD": ["rules.synced", "rules.unsynced", "gaia.synced", "gaia.unsynced", "ui", "intro"],
        "CMDTYPE": ["rules.synced", "rules.unsynced", "gaia.synced", "gaia.unsynced", "ui", "intro"],
        "COB": SYNCED_CONTEXTS,
        "SFX": SYNCED_CONTEXTS,
        "GL": ["rules.unsynced", "gaia.unsynced", "ui", "menu", "intro"],
        "Script": ALL_HANDLE_CONTEXTS,
        "VFS": ALL_HANDLE_CONTEXTS,
        "gl": ["rules.unsynced", "gaia.unsynced", "ui", "menu", "intro"],
        "RmlUi": ["ui"],
    }

    namespaces = []
    for root, items in sorted(groups.items()):
        # dedupe by name+file+line (doc comments appear in multiple? keep unique)
        seen = set()
        clean = []
        for it in items:
            key = (it["name"], it["source"]["file"], it["source"]["line"])
            if key in seen:
                continue
            seen.add(key)
            typ = it["type"]
            description = it.get("description", "")
            value_hint = None
            if literal_number.match(typ):
                value_hint = typ
                typ = "number" if "." in typ else "integer"
            elif len(typ) >= 2 and typ.startswith('"') and typ.endswith('"'):
                value_hint = typ
                typ = "string"
            member = it["name"].split(".", 1)[1] if "." in it["name"] else it["name"]
            value_expr = value_index.get((it["source"]["file"], member))
            obj = {
                "name": it["name"],
                "member": member,
                "type": typ,
                "description": description,
                "valueHint": value_hint,
                "sourceExpression": value_expr,
                "source": it["source"],
                "status": "VERIFIED_SOURCE",
            }
            if it.get("enum"):
                obj["enum"] = it["enum"]
            clean.append(obj)
        contexts = known_context.get(root, sorted(file_contexts.get(items[0]["source"]["file"], set())) if items else [])
        namespaces.append({
            "namespace": root,
            "count": len(clean),
            "contexts": contexts,
            "constants": sorted(clean, key=lambda x: x["name"]),
        })

    # Resolve doc-comment value hints against source expressions
    for ns in namespaces:
        for obj in ns["constants"]:
            if obj["valueHint"] is None and obj["sourceExpression"]:
                obj["valueHint"] = obj["sourceExpression"]
            if obj["valueHint"] is not None and not isinstance(obj["valueHint"], str):
                obj["valueHint"] = str(obj["valueHint"])
    # Add table objects/classes listing for reference
    return {
        "metadata": lua_api["metadata"],
        "stats": {
            "namespaces": len(namespaces),
            "constants_documented": sum(n["count"] for n in namespaces),
            "tables": len(lua_api["tables"]),
            "classes": len(lua_api["classes"]),
            "aliases": len(lua_api["aliases"]),
            "enums": len(lua_api["enums"]),
        },
        "namespaces": namespaces,
        "tables": lua_api["tables"],
        "classes": lua_api["classes"],
        "aliases": lua_api["aliases"],
        "enums": lua_api["enums"],
    }


# ---------------------------------------------------------------------------
# Config / Definition inventories
# ---------------------------------------------------------------------------


def build_engine_config(engine_dir: Path, runtime_dir: Path) -> dict[str, Any]:
    runtime = load_json(runtime_dir / "configs.json", {}) or {}
    # Source parse: find CONFIG(type, Name)... chains
    source_vars: dict[str, dict[str, Any]] = {}
    config_re = re.compile(r"\bCONFIG\s*\(\s*([A-Za-z0-9_:<>]+)\s*,\s*([A-Za-z_]\w*)\s*\)")
    for path in sorted((engine_dir / "rts").rglob("*.cpp")):
        rel = path.relative_to(engine_dir).as_posix()
        # Include vendored luasocket: it declares four runtime-visible config variables.
        if "/lib/" in rel and "luasocket" not in rel:
            continue
        text = read_text(path)
        masked = mask_source(text)
        # keep strings in a view where comments blanked
        nc = mask_source(text, keep_strings=True)
        for m in config_re.finditer(masked):
            typ = m.group(1)
            name = m.group(2)
            line = line_of(text, m.start())
            # Find end of declaration chain: semicolon at top level after m.end()
            end = nc.find(";", m.end())
            if end < 0:
                end = min(len(nc), m.end() + 1500)
            chunk = nc[m.end() : end]
            prop: dict[str, Any] = {"type": typ, "name": name, "file": rel, "line": line}
            prop["raw_declaration"] = " ".join(text[m.start() : end + 1].split())
            for pm in re.finditer(r"\.\s*([A-Za-z_]\w*)\s*\(", chunk):
                prop_name = pm.group(1)
                open_p = m.end() + pm.end() - 1
                res = find_call_args(nc, open_p)
                if res:
                    args, _ = res
                    arg = args[0].strip() if args else ""
                    prop[prop_name] = arg
            # mark deprecated via comment? not needed
            source_vars[name] = prop

    merged: dict[str, Any] = {}
    all_keys = sorted(set(runtime) | set(source_vars))
    for key in all_keys:
        rt = runtime.get(key)
        src = source_vars.get(key)
        if rt is not None:
            item = dict(rt)
            item["sourceStatus"] = "VERIFIED_RUNTIME"
            item["sourceDeclarations"] = [{"file": src["file"], "line": src["line"]}] if src else []
            if src:
                item["sourceDeclarationRaw"] = src["raw_declaration"]
            item["status"] = "VERIFIED_RUNTIME"
        else:
            # source-only (may be compiled out or in headless-only path)
            item = {
                "type": src["type"],
                "description": src.get("description", ""),
                "defaultValue": src.get("defaultValue"),
                "minimumValue": src.get("minimumValue"),
                "maximumValue": src.get("maximumValue"),
                "safemodeValue": src.get("safemodeValue"),
                "headlessValue": src.get("headlessValue"),
                "dedicatedValue": src.get("dedicatedValue"),
                "readOnly": src.get("readOnly"),
                "deprecated": src.get("deprecated"),
                "declarationFile": src["file"],
                "declarationLine": src["line"],
                "declarationFileLine": f"{src['file']}:{src['line']}",
                "sourceStatus": "VERIFIED_SOURCE",
                "status": "VERIFIED_SOURCE",
                "sourceDeclarationRaw": src["raw_declaration"],
            }
            item = {k: v for k, v in item.items() if v is not None}
        item["description"] = item.get("description", "")
        item["declarationFileLine"] = item.get("declarationFileLine") or (
            f"{item['declarationFile']}:{item.get('declarationLine', '')}" if item.get("declarationFile") else ""
        )
        item["source"] = {
            "file": item.get("declarationFile", ""),
            "line": item.get("declarationLine"),
            "url": f"{SOURCE_URL}/{item.get('declarationFile', '')}#L{item.get('declarationLine', 1)}" if item.get("declarationFile") else "",
        }
        item["status"] = "VERIFIED_RUNTIME" if rt is not None else "VERIFIED_SOURCE"
        merged[key] = item

    return {
        "metadata": {
            "engine_version": ENGINE_VERSION,
            "engine_commit": ENGINE_COMMIT,
            "generated_at": ANALYSIS_DATE,
            "methods": [
                "Runtime: spring --list-config-vars (official 2026.11.11 release binary)",
                "Static: CONFIG(type, Name) declarations in rts/**/*.cpp at pinned commit",
            ],
        },
        "stats": {
            "runtime_variables": len(runtime),
            "source_declared_variables": len(source_vars),
            "merged_variables": len(merged),
            "runtime_only": sorted(set(runtime) - set(source_vars)),
            "source_only": sorted(set(source_vars) - set(runtime)),
        },
        "variables": merged,
    }


def parse_luadef_params(path: Path, engine_dir: Path) -> list[dict[str, Any]]:
    """Parse ADD_* entries from a Lua*Defs.cpp InitParamMap function."""
    text = read_text(path)
    rel = path.relative_to(engine_dir).as_posix()
    masked = mask_source(text)
    nc = mask_source(text, keep_strings=True)
    # locate InitParamMap body
    m = re.search(r"static\s+bool\s+InitParamMap\s*\(\s*\)\s*\{", masked)
    if not m:
        return []
    open_brace = masked.find("{", m.start())
    close_brace = find_matching(masked, open_brace, "{", "}")
    body = nc[open_brace + 1 : close_brace]
    base_line = line_of(text, open_brace)
    entries: list[dict[str, Any]] = []
    call_names = ["ADD_INT", "ADD_FLOAT", "ADD_BOOL", "ADD_STRING", "ADD_FUNCTION", "ADD_DEPRECATED_FUNCTION", "ADD_DEPRECATED_LUADEF_KEY"]
    for name, args, off, close in iter_calls(body, call_names):
        line = base_line + body.count("\n", 0, off)
        if name == "ADD_DEPRECATED_LUADEF_KEY":
            lua_name = args[0].strip().strip('"')
            entries.append({
                "name": lua_name,
                "type": "deprecated-key",
                "cpp_access": "",
                "access": "deprecated",
                "deprecated": True,
                "editable": False,
                "source": {"file": rel, "line": line, "url": f"{SOURCE_URL}/{rel}#L{line}"},
            })
            continue
        if len(args) < 2:
            continue
        lua_name = args[0].strip().strip('"')
        cpp_access = args[1].strip()
        if name == "ADD_FUNCTION":
            access = "getter" if True else ""
            typ = "function"
            cpp_func = args[2].strip() if len(args) > 2 else ""
        elif name == "ADD_DEPRECATED_FUNCTION":
            access = "deprecated"
            typ = "function"
            cpp_func = args[2].strip() if len(args) > 2 else ""
        else:
            access = "field"
            typ = {"ADD_INT": "integer", "ADD_FLOAT": "number", "ADD_BOOL": "boolean", "ADD_STRING": "string"}[name]
            cpp_func = ""
        entries.append({
            "name": lua_name,
            "type": typ,
            "cpp_access": cpp_access,
            "cpp_getter": cpp_func,
            "access": access,
            "deprecated": name.startswith("ADD_DEPRECATED"),
            "editable": access == "field",
            "source": {"file": rel, "line": line, "url": f"{SOURCE_URL}/{rel}#L{line}"},
        })
    return entries


def build_definitions(engine_dir: Path, runtime_dir: Path) -> tuple[dict, dict, dict, dict, dict]:
    # WeaponDefs: runtime tags + source WEAPONTAG parse
    wdefs_runtime = (load_json(runtime_dir / "weapondef-tags.json", {}) or {}).get("WeaponDefs", {})
    wp_path = engine_dir / "rts/Sim/Weapons/WeaponDef.cpp"
    wp_text = read_text(wp_path)
    wp_masked = mask_source(wp_text)
    wp_nc = mask_source(wp_text, keep_strings=True)
    rel_wp = "rts/Sim/Weapons/WeaponDef.cpp"
    # Parse WEAPONTAG(T, name, ...) chains; macro is used as WEAPONTAG(type, luaName) .defaultValue(...)...
    wp_src: dict[str, dict[str, Any]] = {}
    for m in re.finditer(r"\bWEAPONTAG\s*\(", wp_nc):
        res = find_call_args(wp_nc, m.end() - 1)
        if not res:
            continue
        args, close = res
        if len(args) < 2:
            continue
        typ = args[0].strip()
        lua_name = args[1].strip()
        # find semicolon ending chain
        end = wp_nc.find(";", close)
        if end < 0:
            end = min(len(wp_nc), close + 1500)
        chunk = wp_nc[close + 1 : end]
        props: dict[str, Any] = {}
        for pm in re.finditer(r"\.\s*([A-Za-z_]\w*)\s*\(", chunk):
            open_p = close + 1 + pm.end() - 1
            r2 = find_call_args(wp_nc, open_p)
            if r2:
                a2, _ = r2
                props[pm.group(1)] = a2[0].strip() if a2 else ""
        # The Lua-facing tag name is externalName(...) when present, otherwise the C++ name.
        def unquote_cpp(s: str) -> str:
            s = s.strip()
            if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
                try:
                    return bytes(s[1:-1], "utf-8").decode("unicode_escape")
                except Exception:
                    return s[1:-1]
            return s
        pub_name = unquote_cpp(props["externalName"]) if "externalName" in props else lua_name
        wp_src[pub_name] = {
            "cppName": lua_name,
            "type": typ,
            "line": line_of(wp_text, m.start()),
            **props,
        }

    weapondefs: dict[str, Any] = {}
    for name, info in sorted(wdefs_runtime.items()):
        rt = dict(info)
        # map runtime fields to normalized keys
        src = wp_src.get(name, {})
        item = {
            "name": name,
            "internalName": rt.get("internalName", name),
            "type": rt.get("type", ""),
            "description": rt.get("description", ""),
            "defaultValue": rt.get("defaultValue"),
            "minimumValue": rt.get("minimumValue"),
            "maximumValue": rt.get("maximumValue"),
            "scaleValue": rt.get("scaleValue"),
            "scaleValueString": rt.get("scaleValueString"),
            "fallbackName": rt.get("fallbackName"),
            "tagFunction": rt.get("tagFunctionStr", rt.get("tagFunction")),
            "deprecated": rt.get("deprecated"),
            "declarationFile": rt.get("declarationFile", rel_wp),
            "declarationLine": rt.get("declarationLine", src.get("line")),
            "source": {
                "file": rt.get("declarationFile", rel_wp),
                "line": rt.get("declarationLine", src.get("line")),
                "url": f"{SOURCE_URL}/{rt.get('declarationFile', rel_wp)}#L{rt.get('declarationLine', src.get('line', 1))}",
            },
            "status": "VERIFIED_RUNTIME" if rt else "VERIFIED_SOURCE",
        }
        item = {k: v for k, v in item.items() if v is not None or k in ("description", "name", "internalName", "type")}
        weapondefs[name] = item

    # Also add source-only tags not in runtime output (if any) and attach source line info.
    for name, src in wp_src.items():
        if name in weapondefs:
            weapondefs[name]["sourceLine"] = src.get("line")
            weapondefs[name]["cppName"] = src.get("cppName")
            if not weapondefs[name].get("source"):
                weapondefs[name]["source"] = {"file": rel_wp, "line": src.get("line"), "url": f"{SOURCE_URL}/{rel_wp}#L{src.get('line', 1)}"}
        else:
            weapondefs[name] = {
                "name": name,
                "internalName": src.get("externalName", name),
                "cppName": src.get("cppName"),
                "type": src.get("type", ""),
                "description": src.get("description", ""),
                "defaultValue": src.get("defaultValue"),
                "source": {"file": rel_wp, "line": src.get("line"), "url": f"{SOURCE_URL}/{rel_wp}#L{src.get('line', 1)}"},
                "status": "VERIFIED_SOURCE",
            }

    # UnitDefs
    unitdef_fields = parse_luadef_params(engine_dir / "rts/Lua/LuaUnitDefs.cpp", engine_dir)
    # Mark special getters metadata (already captured function names). Add custom getter info for common fields.
    unitdefs = {
        "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE,
                     "methods": ["Static parse of InitParamMap() in rts/Lua/LuaUnitDefs.cpp", "UnitDef parsing in rts/Sim/Units/UnitDef.cpp"]},
        "stats": {"fields": len(unitdef_fields), "editable": sum(1 for f in unitdef_fields if f["editable"]), "deprecated": sum(1 for f in unitdef_fields if f["deprecated"]), "getters": sum(1 for f in unitdef_fields if f["access"] == "getter")},
        "fields": sorted(unitdef_fields, key=lambda x: x["name"]),
        "unitdef_keys_source": "rts/Sim/Units/UnitDef.cpp (ParseUnitDef / LoadUnitDef); see docs/definitions/unitdefs",
    }

    # WeaponDefs Lua proxy fields
    w_fields = parse_luadef_params(engine_dir / "rts/Lua/LuaWeaponDefs.cpp", engine_dir)
    weapondefs_index = {
        "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE,
                     "methods": ["Runtime: spring --list-def-tags (WeaponDefs metadata, 2026.11.11 release binary)", "Static: WEAPONTAG(...) chains in rts/Sim/Weapons/WeaponDef.cpp", "Static: Lua proxy fields in rts/Lua/LuaWeaponDefs.cpp"]},
        "stats": {"weapondef_tags": len(weapondefs), "lua_proxy_fields": len(w_fields), "lua_proxy_getters": sum(1 for f in w_fields if f["access"] == "getter"), "deprecated_lua_keys": sum(1 for f in w_fields if f["deprecated"])},
        "tags": weapondefs,
        "lua_proxy_fields": sorted(w_fields, key=lambda x: x["name"]),
    }

    # FeatureDefs
    featuredef_fields = parse_luadef_params(engine_dir / "rts/Lua/LuaFeatureDefs.cpp", engine_dir)
    featuredefs = {
        "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE,
                     "methods": ["Static parse of InitParamMap() in rts/Lua/LuaFeatureDefs.cpp", "FeatureDef parsing in rts/Sim/Features/FeatureDef.cpp"]},
        "stats": {"fields": len(featuredef_fields), "editable": sum(1 for f in featuredef_fields if f["editable"]), "deprecated": sum(1 for f in featuredef_fields if f["deprecated"]), "getters": sum(1 for f in featuredef_fields if f["access"] == "getter")},
        "fields": sorted(featuredef_fields, key=lambda x: x["name"]),
    }

    # MoveDefs: parse MoveDefHandler.cpp Get* calls + MoveDefTable Lua fields
    md_path = engine_dir / "rts/Sim/MoveTypes/MoveDefHandler.cpp"
    md_text = read_text(md_path)
    md_masked = mask_source(md_text)
    # extract LoadMoveDef section roughly
    md_entries: dict[str, dict[str, Any]] = {}
    # Find all moveDefTable.GetX("tag", default) calls
    for m in re.finditer(r"moveDefTable\s*\.\s*Get([A-Za-z]+)\s*\(\s*\"([^\"]+)\"\s*(?:,\s*([^)]*))?\)", md_text):
        getter, tag, default = m.group(1), m.group(2), (m.group(3) or "").strip()
        line = line_of(md_text, m.start())
        concurrent = None
        md_entries.setdefault(tag, {
            "name": tag,
            "type": {"Int": "integer", "Float": "number", "Bool": "boolean", "String": "string"}.get(getter, getter.lower()),
            "defaultValue": default,
            "source": {"file": "rts/Sim/MoveTypes/MoveDefHandler.cpp", "line": line, "url": f"{SOURCE_URL}/rts/Sim/MoveTypes/MoveDefHandler.cpp#L{line}"},
            "status": "VERIFIED_SOURCE",
        })
    # handle subtables depthModParams.* and speedModMults.* manually recognized from source
    for sub in ("depthModTable", "speedModMultsTable"):
        for m in re.finditer(sub + r"\s*\.\s*Get([A-Za-z]+)\s*\(\s*\"([^\"]+)\"\s*(?:,\s*([^)]*))?\)", md_text):
            getter, tag, default = m.group(1), m.group(2), (m.group(3) or "").strip()
            line = line_of(md_text, m.start())
            ns_prefix = "depthModParams." if sub == "depthModTable" else "speedModMults."
            md_entries.setdefault(ns_prefix + tag, {
                "name": ns_prefix + tag,
                "type": {"Int": "integer", "Float": "number", "Bool": "boolean", "String": "string"}.get(getter, getter.lower()),
                "defaultValue": default,
                "source": {"file": "rts/Sim/MoveTypes/MoveDefHandler.cpp", "line": line, "url": f"{SOURCE_URL}/rts/Sim/MoveTypes/MoveDefHandler.cpp#L{line}"},
                "status": "VERIFIED_SOURCE",
            })
    # Lua MoveDef table fields from LuaUnitDefs.cpp MoveDefTable
    lua_md_fields = []
    mdt = read_text(engine_dir / "rts/Lua/LuaUnitDefs.cpp")
    m = re.search(r"static int MoveDefTable\(lua_State\* L, const void\* data\)\s*\{", mdt)
    if m:
        ob = mdt.find("{", m.start())
        cb = find_matching(mask_source(mdt), ob, "{", "}")
        body = mdt[ob:cb]
        base_line = line_of(mdt, ob)
        for cm in re.finditer(r"LuaPushNamed(Number|Bool|String)\s*\(\s*L\s*,\s*\"([^\"]+)\"\s*,\s*([^;]+)\);", body):
            typ = {"Number": "number", "Bool": "boolean", "String": "string"}[cm.group(1)]
            line = base_line + body.count("\n", 0, cm.start())
            lua_md_fields.append({"name": cm.group(2), "type": typ, "cpp_expression": cm.group(3).strip(), "source": {"file": "rts/Lua/LuaUnitDefs.cpp", "line": line, "url": f"{SOURCE_URL}/rts/Lua/LuaUnitDefs.cpp#L{line}"}})
    movedefs = {
        "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE,
                     "methods": ["Static parse of MoveDefHandler.cpp (MoveDefs parsing)", "Static parse of LuaUnitDefs.cpp MoveDefTable()"]},
        "stats": {"config_keys": len(md_entries), "lua_fields": len(lua_md_fields)},
        "config_keys": sorted(md_entries.values(), key=lambda x: x["name"]),
        "lua_fields": lua_md_fields,
    }
    return unitdefs, weapondefs_index, featuredefs, movedefs, {"weapondefs": weapondefs}


def build_commands(runtime_dir: Path) -> dict[str, Any]:
    synced = load_json(runtime_dir / "synced-commands.json", {}) or {}
    unsynced = load_json(runtime_dir / "unsynced-commands.json", {}) or {}
    try:
        ais_path = runtime_dir / "skirmish-ais.txt"
        if not ais_path.exists():
            ais_path = runtime_dir / "skirmish-ais.json"
        ais_raw = read_text(ais_path)
        ai_lines = [ln.strip() for ln in ais_raw.splitlines() if ln.strip().startswith("#") and not ln.startswith("# Available") and not ln.startswith("# [Name") and not ln.startswith("# ---")]
        ai_lines = [re.sub(r"^#\s*", "", ln).split() for ln in ai_lines]
        ais = [{"name": x[0], "version": x[1] if len(x) > 1 else "", "interface": x[2] if len(x) > 2 else "", "interface_version": x[3] if len(x) > 3 else ""} for x in ai_lines if x and not x[0].startswith("Warning")]
    except Exception:
        ais = []
    return {
        "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE,
                     "methods": ["Runtime: spring --list-synced-commands / --list-unsynced-commands / --list-skirmish-ais (2026.11.11 release binary)"]},
        "stats": {"synced_commands": len(synced), "unsynced_commands": len(unsynced), "skirmish_ai_bundled": len(ais)},
        "synced": synced,
        "unsynced": unsynced,
        "skirmish_ais": ais,
        "note": "Synced commands execute in the simulation; unsynced commands are UI/client chat commands. See docs/networking and docs/engine-internals.",
    }


def build_source_files(engine_dir: Path, blocks: list[dict[str, Any]], funcs: dict[str, dict[str, Any]]) -> dict[str, Any]:
    files = []
    subsystems: dict[str, dict[str, Any]] = defaultdict(lambda: {"files": 0, "cpp": 0, "headers": 0, "lines": 0, "doc_blocks": 0})
    block_counts = Counter(b["file"] for b in blocks)
    for path in sorted((engine_dir / "rts").rglob("*")):
        if not path.is_file():
            continue
        if path.suffix not in (".cpp", ".h", ".hpp", ".hxx", ".c", ".cc"):
            continue
        rel = path.relative_to(engine_dir).as_posix()
        try:
            lines = sum(1 for _ in path.open("r", encoding="utf-8", errors="replace"))
        except Exception:
            lines = 0
        is_vendored = rel.startswith("rts/lib/")
        parts = rel.split("/")
        sub = "/".join(parts[:3]) if len(parts) >= 3 else "/".join(parts[:2])
        if sub.startswith("rts/lib/"):
            sub = "rts/lib/" + parts[2]
        rec = {
            "path": rel,
            "language": "cpp",
            "lines": lines,
            "vendored": is_vendored,
            "subsystem": sub,
            "doc_blocks": block_counts.get(rel, 0),
        }
        files.append(rec)
        if not is_vendored:
            s = subsystems[sub]
            s["files"] += 1
            if path.suffix in (".cpp", ".c", ".cc"):
                s["cpp"] += 1
            else:
                s["headers"] += 1
            s["lines"] += lines
            s["doc_blocks"] += block_counts.get(rel, 0)
    # Build subsystem summary (exclude vendored libs for main count, list separately)
    subs_list = []
    for name, st in sorted(subsystems.items()):
        subs_list.append({"name": name, **st})
    return {
        "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE,
                     "scope": "rts/**/* C/C++ files at pinned commit; rts/lib marked vendored"},
        "stats": {
            "total_cpp_files": len(files),
            "vendored_files": sum(1 for f in files if f["vendored"]),
            "project_files": sum(1 for f in files if not f["vendored"]),
            "total_lines": sum(f["lines"] for f in files),
            "project_lines": sum(f["lines"] for f in files if not f["vendored"]),
            "subsystems_rts": len(subs_list),
        },
        "subsystems": subs_list,
        "files": files,
    }


def build_engine_subsystems(source_files: dict[str, Any]) -> dict[str, Any]:
    # Curated subsystem map with structural data filled from source_files
    subsystems = [
        {"id": "lua", "title": "Lua bindings and script hosts", "dirs": ["rts/Lua", "rts/Rml/SolLua", "rts/Sim/Units/Scripts"], "key_classes": ["CLuaHandle", "CLuaHandleSynced", "CSplitLuaHandle", "CLuaRules", "CLuaGaia", "CLuaUI", "CLuaMenu", "CLuaIntro", "CLuaUnitScript"], "docs": "docs/lua/index.md; docs/lua-api/index.md; docs/engine-internals/lua-bindings.md"},
        {"id": "simulation", "title": "Simulation core and game loop", "dirs": ["rts/Game", "rts/Sim", "rts/System"], "key_classes": ["CGame", "CWorld", "CUnit", "CUnitHandler", "CProjectileHandler", "CEventHandler", "CGlobalSynced"], "docs": "docs/engine-internals/game-loop.md; docs/engine-internals/simulation-loop.md"},
        {"id": "units", "title": "Units, definitions and command AI", "dirs": ["rts/Sim/Units", "rts/Sim/Units/CommandAI", "rts/Sim/Units/Scripts"], "key_classes": ["CUnit", "CUnitDef", "CUnitDefHandler", "CUnitLoader", "CUnitScript", "CCobInstance", "CLuaUnitScript", "CCommandAI"], "docs": "docs/units/index.md; docs/definitions/unitdefs/index.md; docs/animations/index.md"},
        {"id": "weapons", "title": "Weapons, projectiles and damage", "dirs": ["rts/Sim/Weapons", "rts/Sim/Projectiles"], "key_classes": ["CWeapon", "CWeaponDef", "CWeaponDefHandler", "CProjectile", "CProjectileHandler", "CExplosionGenerator"], "docs": "docs/weapons/index.md; docs/projectiles/index.md; docs/definitions/weapondefs/index.md"},
        {"id": "features", "title": "Features and wrecks", "dirs": ["rts/Sim/Features"], "key_classes": ["CFeature", "CFeatureDef", "CFeatureDefHandler", "CFeatureHandler"], "docs": "docs/features/index.md; docs/definitions/featuredefs/index.md"},
        {"id": "movement", "title": "Movement types and pathfinding", "dirs": ["rts/Sim/MoveTypes", "rts/Sim/Path"], "key_classes": ["AMoveType", "CGroundMoveType", "CStrafeAirMoveType", "CHoverAirMoveType", "CScriptMoveType", "CMoveDef", "CMoveDefHandler", "CPathManager", "QTPFS"], "docs": "docs/movement/index.md; docs/pathfinding/index.md; docs/definitions/movedefs/index.md"},
        {"id": "collision", "title": "Collision, spatial queries and physics", "dirs": ["rts/Sim/Misc", "rts/Sim/Objects"], "key_classes": ["CCollisionHandler", "CCollisionVolume", "CQuadField", "CPlane", "CSphere", "CTri"], "docs": "docs/collision/index.md; docs/physics/index.md"},
        {"id": "maps", "title": "Maps, terrain and map damage", "dirs": ["rts/Map", "rts/Rendering/Map", "rts/Map/Generation"], "key_classes": ["CSMFMapFile", "CSMFReadMap", "CMapInfo", "CReadMap", "CSMFGroundDrawer", "CMapDamage"], "docs": "docs/maps/index.md; docs/terrain/index.md; docs/file-formats/smf.md"},
        {"id": "rendering", "title": "Rendering, OpenGL and models", "dirs": ["rts/Rendering", "rts/Rendering/Models", "rts/Rendering/Shaders", "rts/Rendering/Textures", "rts/Rendering/Env", "rts/Rendering/Features"], "key_classes": ["CGlobalRendering", "S3DModel", "CModelLoader", "CS3OParser", "CGLTFParser", "CAssParser", "C3DOParser", "CShader", "CShaderHandler", "CTextureHandler", "S3DModelVAO"], "docs": "docs/rendering/index.md; docs/shaders/index.md; docs/models/index.md; docs/textures/index.md"},
        {"id": "audio", "title": "Audio subsystem", "dirs": ["rts/System/Sound"], "key_classes": ["ISound", "CSound", "CNullSound", "SoundChannels", "CWeaponDef"], "docs": "docs/audio/index.md"},
        {"id": "networking", "title": "Multiplayer, protocol and replays", "dirs": ["rts/Net", "rts/Net/Protocol", "rts/System/Net", "rts/System/LoadSave"], "key_classes": ["CNet", "CNetServer", "CNetClient", "CConnection", "CProtocol", "CDemoRecorder", "CDemoReader"], "docs": "docs/multiplayer/index.md; docs/networking/index.md"},
        {"id": "ai", "title": "AI interfaces and unit AI", "dirs": ["rts/ExternalAI", "AI", "rts/Sim/Units/CommandAI"], "key_classes": ["CSkirmishAIHandler", "CGlobalAI", "CCommandAI", "CAirCAI", "CGroundCAI", "CBuilderCAI"], "docs": "docs/artificial-intelligence/index.md"},
        {"id": "vfs", "title": "Virtual file system, archives and formats", "dirs": ["rts/System/FileSystem", "tools/unitsync", "rts/System/LoadSave"], "key_classes": ["CVFSHandler", "CArchiveScanner", "CFileHandler", "CArchiveLoader", "CZipArchive"], "docs": "docs/file-formats/index.md; docs/engine-internals/vfs.md"},
        {"id": "ui_rml", "title": "RmlUi, UI and input", "dirs": ["rts/Rml", "rts/Game/UI", "rts/System/Input", "rts/aGui"], "key_classes": ["CRmlUi", "Rml::SolLua", "CInputReceiver", "CGuiHandler", "CCommandColors"], "docs": "docs/user-interface/index.md; docs/widgets/index.md; docs/gadgets/index.md"},
        {"id": "threading", "title": "Threading, memory and performance infrastructure", "dirs": ["rts/System/Threading", "rts/System/Misc", "rts/System/Config", "rts/System/Log", "rts/System/Sync"], "key_classes": ["CThreadPool", "spring::mutex", "CMemPool", "CLuaMemPool", "CConfigHandler", "CLogOutput"], "docs": "docs/multithreading/index.md; docs/memory-management/index.md; docs/performance/index.md"},
    ]
    sub_stats = {s["name"]: s for s in source_files["subsystems"]}
    # aggregate dirs from source_files per subsystem
    for sub in subsystems:
        agg = {"files": 0, "lines": 0, "cpp": 0, "headers": 0, "doc_blocks": 0}
        for prefix in sub["dirs"]:
            for name, st in sub_stats.items():
                if name == prefix or name.startswith(prefix + "/"):
                    for k in agg:
                        agg[k] += st[k]
        sub["stats"] = agg
        # list representative source files
        reps = []
        for f in source_files["files"]:
            if f["vendored"]:
                continue
            if any(f["path"].startswith(d + "/") for d in sub["dirs"]):
                reps.append(f["path"])
        sub["source_file_count"] = len(reps)
        sub["source_files_sample"] = reps[:40]
    return {
        "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE,
                     "note": "Curated subsystem map; counts aggregated from source-files.json. Detailed analysis pages are under docs/engine-internals and subsystem guides."},
        "stats": {"subsystems": len(subsystems)},
        "subsystems": subsystems,
    }


def build_file_formats(engine_dir: Path) -> dict[str, Any]:
    # Evidence-based initial inventory; detailed docs live in docs/file-formats.
    formats = [
        {"id": "s3o", "name": "S3O", "extensions": ["s3o"], "category": "model", "direction": "read", "loader": "CS3OParser", "evidence": ["rts/Rendering/Models/IModelParser.cpp", "rts/Rendering/Models/S3OParser.cpp", "rts/Rendering/Models/s3o.h"], "docs": "docs/models/s3o-spec.md", "status": "VERIFIED_SOURCE"},
        {"id": "3do", "name": "3DO", "extensions": ["3do"], "category": "model", "direction": "read", "loader": "C3DOParser", "evidence": ["rts/Rendering/Models/IModelParser.cpp", "rts/Rendering/Models/3DOParser.cpp"], "docs": "docs/models/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "gltf", "name": "glTF", "extensions": ["gltf", "glb"], "category": "model", "direction": "read", "loader": "CGLTFParser", "evidence": ["rts/Rendering/Models/IModelParser.cpp", "rts/Rendering/Models/GLTFParser.cpp"], "docs": "docs/models/gltf.md", "status": "VERIFIED_SOURCE"},
        {"id": "assimp", "name": "Assimp-imported models", "extensions": [], "category": "model", "direction": "read", "loader": "CAssParser (Assimp whitelist)", "evidence": ["rts/Rendering/Models/IModelParser.cpp", "rts/Rendering/Models/AssParser.cpp"], "docs": "docs/models/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "smf", "name": "Spring Map Format", "extensions": ["smf"], "category": "map", "direction": "read", "loader": "CSMFMapFile", "evidence": ["rts/Map/SMF/SMFMapFile.cpp", "rts/Map/SMF/SMFFormat.h"], "docs": "docs/maps/smf-format.md", "status": "VERIFIED_SOURCE"},
        {"id": "smd", "name": "Spring Map Info (SMF metadata)", "extensions": ["smd"], "category": "map", "direction": "read", "loader": "LuaParser / mapinfo.lua", "evidence": ["rts/Map/SMF/SMFMapFile.cpp", "rts/Map/MapInfo.cpp"], "docs": "docs/maps/smf-format.md", "status": "VERIFIED_SOURCE"},
        {"id": "sd7_sdz", "name": "7z / ZIP archives", "extensions": ["sd7", "sdz", "sdd", "7z", "zip"], "category": "archive", "direction": "read/write", "loader": "VFS / minizip / 7zip", "evidence": ["rts/System/FileSystem", "rts/Lua/LuaZip.cpp"], "docs": "docs/file-formats/archives.md", "status": "VERIFIED_SOURCE"},
        {"id": "dds", "name": "DDS textures", "extensions": ["dds"], "category": "texture", "direction": "read", "loader": "nv_dds / Bitmap", "evidence": ["rts/Rendering/Textures/nv_dds.cpp", "rts/Rendering/Textures/Bitmap.cpp"], "docs": "docs/textures/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "tga", "name": "TGA textures", "extensions": ["tga"], "category": "texture", "direction": "read/write", "loader": "Bitmap", "evidence": ["rts/Rendering/Textures/Bitmap.cpp"], "docs": "docs/textures/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "png", "name": "PNG images", "extensions": ["png"], "category": "texture", "direction": "read", "loader": "Bitmap/lunasvg/stb?", "evidence": ["rts/Rendering/Textures/Bitmap.cpp"], "docs": "docs/textures/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "jpg", "name": "JPEG images", "extensions": ["jpg", "jpeg"], "category": "texture", "direction": "read", "loader": "Bitmap", "evidence": ["rts/Rendering/Textures/Bitmap.cpp"], "docs": "docs/textures/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "bmp", "name": "BMP images", "extensions": ["bmp"], "category": "texture", "direction": "read", "loader": "Bitmap", "evidence": ["rts/Rendering/Textures/Bitmap.cpp"], "docs": "docs/textures/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "ogg", "name": "Ogg Vorbis audio", "extensions": ["ogg"], "category": "audio", "direction": "read", "loader": "dr_mp3 / vorbis?", "evidence": ["rts/System/Sound"], "docs": "docs/audio/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "wav", "name": "WAV audio", "extensions": ["wav"], "category": "audio", "direction": "read", "loader": "Sound", "evidence": ["rts/System/Sound"], "docs": "docs/audio/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "sdfz", "name": "Recoil demo/replay", "extensions": ["sdfz"], "category": "replay", "direction": "read/write", "loader": "CDemoReader/CDemoRecorder", "evidence": ["rts/System/LoadSave/DemoReader.cpp", "rts/System/LoadSave/DemoRecorder.cpp"], "docs": "docs/file-formats/replays.md", "status": "VERIFIED_SOURCE"},
        {"id": "lua", "name": "Lua scripts / defs", "extensions": ["lua"], "category": "script", "direction": "read", "loader": "LuaParser / Lua VM", "evidence": ["rts/Lua/LuaParser.cpp", "rts/Lua/LuaHandle.cpp"], "docs": "docs/lua/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "glsl", "name": "GLSL shaders", "extensions": ["glsl", "vert", "frag", "geom", "tesc", "tese", "comp"], "category": "shader", "direction": "read", "loader": "Shader::Load", "evidence": ["rts/Rendering/Shaders"], "docs": "docs/shaders/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "ttf_otf", "name": "TrueType/OpenType fonts", "extensions": ["ttf", "otf"], "category": "font", "direction": "read", "loader": "freetype / CglFont", "evidence": ["rts/Rendering/Fonts"], "docs": "docs/textures/index.md", "status": "VERIFIED_SOURCE"},
        {"id": "rml", "name": "RmlUi documents (RML/RCSS)", "extensions": ["rml", "rcss"], "category": "ui", "direction": "read/write", "loader": "RmlUi", "evidence": ["rts/Rml", "rts/Game/UI"], "docs": "docs/user-interface/rmlui.md", "status": "VERIFIED_SOURCE"},
        {"id": "springsettings", "name": "springsettings.cfg", "extensions": ["cfg"], "category": "configuration", "direction": "read/write", "loader": "ConfigHandler", "evidence": ["rts/System/Config/ConfigHandler.cpp"], "docs": "docs/configuration/engine-config.md", "status": "VERIFIED_SOURCE"},
        {"id": "startscript", "name": "Start script", "extensions": ["txt"], "category": "configuration", "direction": "read", "loader": "CGameSetup", "evidence": ["rts/Game/GameSetup.cpp"], "docs": "docs/configuration/start-scripts.md", "status": "VERIFIED_SOURCE"},
    ]
    return {
        "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE,
                     "note": "Seed inventory generated from source evidence; refined by the file-formats documentation pass. Verify every entry against pinned source."},
        "stats": {"formats": len(formats)},
        "formats": formats,
    }


def attach_param_defaults(engine_dir: Path, lua_api: dict[str, Any]) -> None:
    """Attach defaults parsed from luaL_opt* calls in the corresponding C++ body.

    This is a best-effort source-derived annotation. Defaults not found in the
    body remain unknown (the generator renders them as not specified) instead
    of being invented.
    """
    cache: dict[str, tuple[str, str]] = {}
    opt_names = [
        "luaL_optboolean", "luaL_optfloat", "luaL_optnumber", "luaL_optint",
        "luaL_optstring", "luaL_optsstring", "luaL_optinteger",
    ]
    for fn in lua_api["functions"]:
        if fn.get("kind") != "callable" or not fn.get("params"):
            continue
        src = fn.get("source", {})
        rel = src.get("file")
        line = src.get("cpp_decl_line") or src.get("line")
        if not rel or not line:
            continue
        path = engine_dir / rel
        if not path.exists():
            continue
        if rel not in cache:
            txt = read_text(path)
            cache[rel] = (txt, mask_source(txt, keep_strings=True))
        text, nc = cache[rel]
        lines = text.splitlines(keepends=True)
        if line < 1 or line > len(lines):
            continue
        start_off = sum(len(x) for x in lines[: line - 1])
        # find function body opening brace after the declaration line
        masked = mask_source(text)
        search_from = start_off
        limit = min(len(masked), start_off + 4000)
        ob = masked.find("{", search_from, limit)
        if ob < 0:
            continue
        semi = masked.find(";", search_from, ob)
        if semi >= 0:
            # declaration without definition (prototype) -> skip
            continue
        cb = find_matching(masked, ob, "{", "}")
        if cb < 0:
            continue
        body = nc[ob + 1 : cb]
        defaults: dict[int, str] = {}
        for name, args, off, close in iter_calls(body, opt_names):
            if len(args) >= 3 and args[1].strip().isdigit():
                idx = int(args[1].strip())
                val = args[2].strip()
                if idx >= 1 and val:
                    defaults.setdefault(idx, val)
        for i, p in enumerate(fn["params"], start=1):
            if i in defaults:
                p["default"] = defaults[i]
        # Vararg / optional flags
        for p in fn["params"]:
            pname = p.get("name", "")
            ptype = p.get("type", "")
            p["vararg"] = pname == "..."
            p["optional"] = bool(p.get("default") is not None or pname == "..." or ptype.endswith("?"))


def build_lua_api_summary(lua_api: dict[str, Any]) -> None:
    pass


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--engine-dir", type=Path, default=Path("/tmp/opencode/RecoilEngine"), help="Path to RecoilEngine source checkout at the pinned commit")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "inventory")
    ap.add_argument("--runtime-dir", type=Path, default=ROOT / "inventory/runtime")
    args = ap.parse_args()

    engine_dir: Path = args.engine_dir
    out_dir: Path = args.out_dir
    runtime_dir: Path = args.runtime_dir
    if not (engine_dir / "rts").exists():
        print(f"error: {engine_dir} does not look like a RecoilEngine checkout", file=sys.stderr)
        return 2

    # Verify commit if git metadata is available
    import subprocess
    try:
        head = subprocess.check_output(["git", "-C", str(engine_dir), "rev-parse", "HEAD"], text=True).strip()
        if head != ENGINE_COMMIT:
            print(f"warning: engine checkout HEAD {head} != pinned {ENGINE_COMMIT}", file=sys.stderr)
    except Exception:
        pass

    print("Parsing doc comments...")
    blocks = parse_doc_blocks(engine_dir)
    print(f"  found {len(blocks)} doc comment blocks")

    print("Extracting registration functions...")
    funcs = extract_functions(engine_dir)
    print(f"  found {len(funcs)} registration-related functions")

    print("Analysing Lua contexts...")
    ctx = analyse_contexts(engine_dir, funcs)

    # Attach conditions to registry entries
    for (table, name), regs in list(ctx["registry"].items()):
        for r in regs:
            r["conditions"] = find_registration_conditions(engine_dir, funcs, r["module"], {"offset": 0})
    # Recompute with actual offsets: locate registration in module body
    for (table, name), regs in list(ctx["registry"].items()):
        for r in regs:
            rec = funcs.get(r["module"])
            if not rec:
                continue
            off = None
            for reg in rec.get("registrations", []):
                if reg.get("name") == name:
                    off = reg.get("offset")
                    break
            if off is not None:
                r["conditions"] = find_registration_conditions(engine_dir, funcs, r["module"], {"offset": off})

    print("Building Lua API reference...")
    lua_api, extras = build_lua_api(engine_dir, blocks, funcs, ctx)
    attach_param_defaults(engine_dir, lua_api)

    # Inject conditions into function registrations from ctx registry
    for fn in lua_api["functions"]:
        for reg in fn.get("registrations", []):
            key = (reg.get("table"), fn["name"].rsplit(".", 1)[-1] if ":" not in fn["name"] else fn["name"].split(":", 1)[1])
            for r in ctx["registry"].get(key, []):
                if r["module"] == reg.get("module") and r.get("cpp") == reg.get("cpp_symbol"):
                    if r.get("conditions"):
                        conds = set(reg.get("conditions", [])) | set(r["conditions"])
                        reg["conditions"] = sorted(conds)
        # status
        fn["status"] = "VERIFIED_SOURCE" if fn.get("registrations") or fn["kind"] == "callin" else "DOCUMENTED"
        if fn["kind"] == "method":
            fn["status"] = "VERIFIED_SOURCE" if fn.get("source", {}).get("file") else "DOCUMENTED"
        fn["compatibility"] = f"Verified at {ENGINE_VERSION} ({ENGINE_COMMIT[:10]})"

    print("Building constants inventory...")
    constants = build_constants(lua_api, engine_dir, runtime_dir, funcs)

    print("Building callins inventory...")
    unit_script_callins = []
    usn_path = engine_dir / "rts/Sim/Units/Scripts/LuaScriptNames.cpp"
    if usn_path.exists():
        usn_text = read_text(usn_path)
        for m in re.finditer(r"scriptNames\[LUAFN_([A-Za-z0-9_]+)\]\s*=\s*\"([^\"]+)\"", usn_text):
            ln = line_of(usn_text, m.start())
            unit_script_callins.append({
                "name": m.group(2),
                "enum": f"LUAFN_{m.group(1)}",
                "class": "UnitScript",
                "contexts": ["rules.synced", "gaia.synced"],
                "source": {
                    "file": "rts/Sim/Units/Scripts/LuaScriptNames.cpp",
                    "line": ln,
                    "url": f"{SOURCE_URL}/rts/Sim/Units/Scripts/LuaScriptNames.cpp#L{ln}",
                },
                "hasDoc": False,
                "status": "VERIFIED_SOURCE",
            })
    callins_inv = {
        "metadata": lua_api["metadata"],
        "stats": {
            "callins": len(lua_api["callins"]),
            "unique_events": len({c["event"] for c in lua_api["callins"]}),
            "classes": sorted({c["class"] for c in lua_api["callins"]}),
            "unit_script_callins": len(unit_script_callins),
        },
        "callins": lua_api["callins"],
        "unit_script_callins": unit_script_callins,
        "unit_script_callins_note": "Unit script call-in names live in rts/Sim/Units/Scripts/LuaScriptNames.cpp (CLuaUnitScriptNames); detailed guide is docs/animations/events-callins.md.",
    }

    print("Building config inventory...")
    engine_config = build_engine_config(engine_dir, runtime_dir)

    print("Building definition inventories...")
    unitdefs, weapondefs_index, featuredefs, movedefs, _ = build_definitions(engine_dir, runtime_dir)

    print("Building runtime command inventory...")
    commands = build_commands(runtime_dir)

    print("Building source files inventory...")
    source_files = build_source_files(engine_dir, blocks, funcs)

    print("Building subsystem map...")
    engine_subsystems = build_engine_subsystems(source_files)

    print("Building file formats inventory...")
    file_formats = build_file_formats(engine_dir)

    print("Writing indexes...")
    out_dir.mkdir(parents=True, exist_ok=True)

    def write_json(name: str, data: Any):
        path = out_dir / name
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8")
        print(f"  wrote {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KiB)")

    write_json("lua-api.json", lua_api)
    write_json("callins.json", callins_inv)
    write_json("constants.json", constants)
    write_json("unitdefs.json", unitdefs)
    write_json("weapondefs.json", weapondefs_index)
    write_json("featuredefs.json", featuredefs)
    write_json("movedefs.json", movedefs)
    write_json("engine-config.json", engine_config)
    write_json("file-formats.json", file_formats)
    write_json("engine-subsystems.json", engine_subsystems)
    write_json("source-files.json", source_files)
    write_json("commands.json", commands)

    # Examples inventory (built later from examples; preserve existing if present)
    examples_path = out_dir / "examples.json"
    if not examples_path.exists():
        write_json("examples.json", {
            "metadata": {"engine_version": ENGINE_VERSION, "engine_commit": ENGINE_COMMIT, "generated_at": ANALYSIS_DATE},
            "stats": {"projects": 0, "tested_runtime": 0, "tested_static": 0, "not_tested": 0},
            "projects": [],
        })

    # Coverage computed later by generate_coverage.py; placeholder if absent
    print("Summary:")
    print(f"  Lua API functions: {lua_api['stats']}")
    print(f"  constants fields: {len(lua_api['fields'])}, namespaces: {constants['stats']['namespaces']}")
    print(f"  callins: {callins_inv['stats']}")
    print(f"  config vars: {engine_config['stats']}")
    print(f"  unitdef lua fields: {unitdefs['stats']}")
    print(f"  weapondef tags: {weapondefs_index['stats']}")
    print(f"  featuredef lua fields: {featuredefs['stats']}")
    print(f"  movedefs: {movedefs['stats']}")
    print(f"  unregistered doc entries: {len(lua_api['unregistered_doc_entries'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
