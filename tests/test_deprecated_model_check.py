import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import deprecated_model_check as dmc


class TestDeprecatedModelCheck(unittest.TestCase):
    def make_repo(self, files):
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name)
        for name, content in files.items():
            p = root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
        self.addCleanup(tmp.cleanup)
        return root

    def test_finds_deprecated_id_with_line_number(self):
        root = self.make_repo({"app.py": 'MODEL = "gpt-4o"\n'})
        f = dmc.scan(root)
        self.assertEqual(len(f), 1)
        self.assertEqual((f[0]["file"], f[0]["line"], f[0]["model"]), ("app.py", 1, "gpt-4o"))

    def test_boundary_gpt4o_mini_not_matched(self):
        root = self.make_repo({"app.py": 'MODEL = "gpt-4o-mini"\n'})
        self.assertEqual(dmc.scan(root), [])

    def test_boundary_gpt51_not_matched_as_gpt5(self):
        root = self.make_repo({"app.py": 'MODEL = "gpt-5.1"\n'})
        models = [x["model"] for x in dmc.scan(root)]
        self.assertEqual(models, ["gpt-5.1"])

    def test_clean_repo_no_findings(self):
        root = self.make_repo({"app.py": 'MODEL = "some-current-model"\n'})
        self.assertEqual(dmc.scan(root), [])

    def test_skips_git_and_binary(self):
        root = self.make_repo({".git/config": "gpt-4o\n", "img.png": "gpt-4o\n"})
        self.assertEqual(dmc.scan(root), [])

    def test_exit_codes(self):
        root = self.make_repo({"a.py": 'M="o3"\n'})
        self.assertEqual(dmc.main([str(root)]), 1)
        clean = self.make_repo({"a.py": 'M="fine"\n'})
        self.assertEqual(dmc.main([str(clean)]), 0)
        self.assertEqual(dmc.main(["/nonexistent-xyz"]), 2)

    def test_json_output(self):
        root = self.make_repo({"c.yaml": "m: gpt-5-mini\n"})
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            dmc.main([str(root), "--json"])
        data = json.loads(buf.getvalue())
        self.assertEqual(data["findings"][0]["model"], "gpt-5-mini")
        self.assertEqual(data["findings"][0]["status"], "removed")

    def test_demo_repo_findings(self):
        root = Path(__file__).parent.parent / "examples" / "demo-repo"
        f = dmc.scan(root)
        models = sorted({x["model"] for x in f})
        self.assertEqual(models, ["claude-sonnet-4-5-20250929", "gemini-2.5-pro",
                                  "gpt-4.1", "gpt-4o", "gpt-5-mini", "gpt-5.1",
                                  "gpt-5.3-codex", "gpt-5.3-codex-spark", "o3"])

    def test_retired_claude_alias(self):
        root = self.make_repo({"a.py": 'M = "claude-sonnet-4-5"\n'})
        f = dmc.scan(root)
        self.assertEqual([(x["model"], x["status"]) for x in f], [("claude-sonnet-4-5", "retired")])

    def test_rerouted_gemini_flash(self):
        root = self.make_repo({"c.yaml": "m: gemini-2.5-flash\n"})
        f = dmc.scan(root)
        self.assertEqual([(x["model"], x["status"]) for x in f], [("gemini-2.5-flash", "rerouted")])

    def test_boundary_flash_lite_not_matched(self):
        root = self.make_repo({"c.yaml": "m: gemini-2.5-flash-lite\n"})
        self.assertEqual(dmc.scan(root), [])


if __name__ == "__main__":
    unittest.main()
