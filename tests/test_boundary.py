import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import boundary

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "curl.toml"
RULES = """
[require]
version = '\\d+\\.\\d+'
[[rule]]
id = "config-trusted"
statement = "Config files are trusted."
source = "SECURITY.md"
quote = "Config files are   trusted input."
ask = "Can this happen without editing the config file?"
all = ['config file', 'overwrite']
"""


class BoundaryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.rules = self.write("rules.toml", RULES)

    def write(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def run_tool(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = boundary.main(list(args))
        return code, out.getvalue() + err.getvalue()

    def check(self, text):
        return self.run_tool("check", self.rules, self.write("report.md", text))

    def test_match_shows_rule_and_question(self):
        code, output = self.check("In 1.2 a Config File can OVERWRITE data")
        self.assertEqual(code, 1)
        self.assertIn("POSSIBLY ALREADY ALLOWED  [config-trusted]", output)
        self.assertIn("without editing the config file?", output)

    def test_every_pattern_is_needed(self):
        code, output = self.check("In 1.2 a config file is read")
        self.assertEqual(code, 0)
        self.assertIn("does not mean the report is valid", output)

    def test_missing_information(self):
        code, output = self.check("nothing useful")
        self.assertEqual(code, 1)
        self.assertIn("MISSING INFORMATION: version", output)

    def test_verify_notices_changed_docs(self):
        self.write("SECURITY.md", "Config files are trusted\ninput.")
        self.assertEqual(self.run_tool("verify", self.rules, str(self.folder))[0], 0)
        self.write("SECURITY.md", "Config files are untrusted input.")
        code, output = self.run_tool("verify", self.rules, str(self.folder))
        self.assertEqual(code, 1)
        self.assertIn("BROKEN  [config-trusted]", output)

    def test_bad_rules_are_an_error(self):
        for text in ("", "[[rule]]\nid = 'x'\n", RULES.replace("'overwrite'", "'('")):
            code, output = self.run_tool("check", self.write("bad.toml", text), self.rules)
            self.assertEqual(code, 2, output)

    def test_example_report(self):
        code, output = self.run_tool("check", str(EXAMPLE), str(EXAMPLE.with_name("report.md")))
        self.assertEqual(code, 1)
        self.assertIn("[crlf-in-input]", output)
        self.assertNotIn("MISSING INFORMATION", output)

    def test_own_rules_match_own_docs(self):
        root = EXAMPLE.parent.parent
        self.assertEqual(self.run_tool("verify", str(root / "boundary.toml"), str(root))[0], 0)

    def test_example_rules_load(self):
        self.assertEqual(len(boundary.load_rules(EXAMPLE)["rule"]), 5)
