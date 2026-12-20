"""Regression tests for presenting original project files in generated lessons."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.generate_projects_docs import example_source_blocks


class TestProjectCodeBlocks(unittest.TestCase):
    def test_docs_include_copyable_runtime_sources_not_build_tools(self):
        with TemporaryDirectory() as directory:
            project = Path(directory) / "01-demo"
            game = project / "scripts" / "part.lua"
            private = project / "tools" / "utility.lua"
            for path, content in (
                (game, "local text = '```'\n\treturn text\n"),
                (private, "do not render this utility"),
            ):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            rendered = "\n".join(example_source_blocks(project, [game, private]))
            self.assertIn('??? example "`scripts/part.lua`"', rendered)
            self.assertIn("    ````lua", rendered)
            self.assertIn("        return text", rendered)
            self.assertNotIn("utility.lua", rendered)
            self.assertNotIn(directory, rendered)

    def test_only_relative_files_are_displayed(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            external = root / "outside.lua"
            external.write_text("return true", encoding="utf-8")
            self.assertEqual(example_source_blocks(root / "01-demo", [external]), [])
