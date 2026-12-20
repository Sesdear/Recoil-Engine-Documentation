#!/usr/bin/env python3
"""Unit tests for documentation tooling (inventory parser helpers, compare_versions)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_script(name: str):
    path = ROOT / "scripts" / name
    spec = importlib.util.spec_from_file_location("recoil_docs_" + name.replace(".py", ""), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestBuildInventoryHelpers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bi = load_script("build_inventory.py")

    def test_mask_source_keeps_length_and_newlines(self):
        src = 'int a = 1; // comment\n/* block\ncomment */ const char* s = "x//y";\n'
        masked = self.bi.mask_source(src)
        self.assertEqual(len(masked), len(src))
        self.assertEqual(masked.count("\n"), src.count("\n"))
        self.assertNotIn("comment", masked)
        self.assertNotIn("x//y", masked)
        self.assertIn("int a = 1;", masked)

    def test_mask_source_keep_strings(self):
        src = 'foo("bar"); // baz\n'
        masked = self.bi.mask_source(src, keep_strings=True)
        self.assertIn('"bar"', masked)
        self.assertNotIn("baz", masked)

    def test_parse_typed_token_complex(self):
        typ, rest = self.bi.parse_typed_token("table<string, integer>? description here")
        self.assertEqual(typ, "table<string, integer>?")
        self.assertEqual(rest, "description here")
        typ, rest = self.bi.parse_typed_token('"$explosions"|"$groundfx" desc')
        self.assertEqual(typ, '"$explosions"|"$groundfx"')
        self.assertEqual(rest, "desc")

    def test_find_call_args(self):
        res = self.bi.find_call_args('f(a, "b,c", g(1, 2))', 1)
        self.assertIsNotNone(res)
        args, close = res
        self.assertEqual(args, ["a", '"b,c"', "g(1, 2)"])

    def test_split_chunks(self):
        gd = load_script("generate_docs.py")
        chunks = gd.split_chunks(list(range(10)), 4)
        self.assertEqual([len(c) for c in chunks], [4, 4, 2])
        self.assertEqual([x for c in chunks for x in c], list(range(10)))
        chunks2 = gd.split_chunks([], 4)
        self.assertEqual(chunks2, [])

    def test_normalize_function_names(self):
        self.assertEqual(self.bi.normalize_function_names("UnitScriptTable.Move", "x")[0][0], "Spring.UnitScript.Move")
        self.assertEqual(self.bi.normalize_function_names("MoveCtrl.Enable", "x")[0][0], "Spring.MoveCtrl.Enable")
        self.assertEqual(self.bi.normalize_function_names("Callins:GameFrame", "x")[0][1], "callin")
        self.assertEqual(self.bi.normalize_function_names("ObjectRenderingTable.Debug", "x")[0][0], "Spring.UnitRendering.Debug")
        self.assertEqual(self.bi.normalize_function_names("Spring.CallAsTeam", "x")[0][0], "CallAsTeam")


class TestGenerateDocsRendering(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gd = load_script("generate_docs.py")

    def test_function_entry_separates_sections_and_sources(self):
        fn = {
            "name": "Spring.Example", "kind": "callable", "overload_index": 0,
            "params": [{"name": "unitID", "type": "number", "description": "ID юнита"}],
            "returns": [{"type": "boolean", "name": "ok", "description": ""}],
            "contexts": ["rules.synced"], "status": "VERIFIED_SOURCE",
            "description": "Проверяет юнита.",
            "source": {"file": "rts/Lua/Example.cpp", "line": 10, "url": "https://example.invalid/Example.cpp#L10"},
        }
        text = self.gd.render_function_entry(fn)
        for heading in ("#### Сигнатура", "#### Аргументы", "#### Возвращаемые значения",
                        "#### Контекст выполнения", "#### Практический пример"):
            self.assertIn(heading, text)
        self.assertIn('??? info "Технические подробности и источники"', text)
        self.assertIn("local ok = Spring.Example(unitID)", text)

    def test_method_and_callin_examples(self):
        method = {
            "name": "LuaFont:Print", "kind": "method", "overload_index": 0,
            "params": [{"name": "text", "type": "string"}, {"name": "x", "type": "number"}],
            "returns": [], "contexts": ["ui"], "status": "VERIFIED_SOURCE",
        }
        self.assertIn("object:Print(text, x)", "\n".join(self.gd.lua_call_example(method)))
        callin = {
            "name": "Callins:GameFrame", "event": "GameFrame", "kind": "callin",
            "class": "Callins", "overload_index": 0,
            "params": [{"name": "frame", "type": "number"}],
            "returns": [], "contexts": ["rules.synced"], "status": "VERIFIED_SOURCE",
        }
        example = "\n".join(self.gd.lua_call_example(callin))
        self.assertIn("function handler:GameFrame(frame)", example)


class TestCompareVersions(unittest.TestCase):
    def test_compare_tiny_inventories(self):
        with tempfile.TemporaryDirectory() as td:
            old = Path(td) / "old"
            new = Path(td) / "new"
            old.mkdir()
            new.mkdir()

            def write(d, lua_api, config):
                (d / "lua-api.json").write_text(json.dumps(lua_api), encoding="utf-8")
                (d / "callins.json").write_text(json.dumps({"callins": []}), encoding="utf-8")
                (d / "engine-config.json").write_text(json.dumps({"variables": config}), encoding="utf-8")
                (d / "weapondefs.json").write_text(json.dumps({"tags": {}}), encoding="utf-8")

            base_fn = {
                "name": "Spring.Foo", "overload_index": 0, "contexts": ["rules.synced"],
                "params": [{"name": "a", "type": "integer"}], "returns": [{"type": "boolean"}],
            }
            write(old,
                  {"metadata": {"engine_commit": "aaa"}, "functions": [base_fn]},
                  {"VarA": {"defaultValue": 1, "type": "int"}})
            new_fn = dict(base_fn)
            new_fn["params"] = [{"name": "a", "type": "integer"}, {"name": "b", "type": "boolean"}]
            new_fn["contexts"] = ["rules.synced", "ui"]
            write(new,
                  {"metadata": {"engine_commit": "bbb"}, "functions": [new_fn, {
                      "name": "Spring.Bar", "overload_index": 0, "contexts": ["ui"],
                      "params": [], "returns": [],
                  }]},
                  {"VarA": {"defaultValue": 2, "type": "int"}, "VarB": {"defaultValue": True, "type": "bool"}})
            out = Path(td) / "diff.json"
            res = subprocess.run(
                [sys.executable, str(ROOT / "scripts/compare_versions.py"), "--old", str(old), "--new", str(new), "--json", str(out)],
                capture_output=True, text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            diff = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(diff["summary"]["lua_added"], 1)
            self.assertEqual(diff["summary"]["lua_changed_signature"], 1)
            self.assertEqual(diff["summary"]["lua_changed_contexts"], 1)
            self.assertEqual(diff["summary"]["config_added"], 1)
            self.assertEqual(diff["summary"]["config_changed"], 1)


if __name__ == "__main__":
    unittest.main()
