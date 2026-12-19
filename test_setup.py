import tempfile
import unittest
from pathlib import Path
import setup_pinlens as setup

CMD = [r"C:\Users\A B\pinlens.exe", "--serve"]
FILES = {
    "claude": '{"accounts": {"name":"one"}, "mcpServers":{"keep":{"command":"a"}}}',
    "qwen": '{"theme":"dark","mcpServers":{}}',
    "opencode": '{// stays\n"other":{"mcp":{}}, "mcp":{/* preserve */ "test": 1,},}',
    "codex": '# preserve\n[mcp_servers.keep]\ncommand="keep"\n',
    "goose": "# theme\nextensions:\n  keep:\n    enabled: true\nmodel: other\n",
}


class Installer(unittest.TestCase):
    def test_merge_backup_repeat(self):
        for name, raw in FILES.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                p = Path(folder) / "file"
                p.write_bytes(raw.encode())
                setup.apply(name, p, CMD, True)
                self.assertEqual(list(p.parent.iterdir()), [p])
                setup.apply(name, p, CMD)
                self.assertEqual(next(p.parent.glob("*.bak")).read_bytes(), raw.encode())
                edited = p.read_bytes()
                self.assertIn(b"keep" if "keep" in raw else b"pinlens", edited)
                if "preserve" in raw:
                    self.assertIn(b"preserve", edited)
                self.assertEqual(setup.apply(name, p, CMD), "already configured")
                with self.assertRaises(FileExistsError):
                    setup.apply(name, p, ["different"])
                self.assertEqual(edited, p.read_bytes())
                self.assertEqual(len(list(p.parent.glob("*.bak"))), 1)

    def test_new_profiles(self):
        for name in FILES:
            self.assertIsNone(setup.plan(name, setup.plan(name, "", CMD), CMD))

    def test_reject_invalid(self):
        for name, value in [("claude", '{"x":1,"x":2}'), ("codex", "[bad"),
                            ("goose", "extensions: []"), ("qwen", "{oops")]:
            with self.assertRaises(ValueError):
                setup.plan(name, value, CMD)

    def test_flow_yaml(self):
        self.assertIn("pinlens", setup.plan("goose", "extensions: {}\n", CMD))

    def test_previous_installer_upgrade(self):
        for name, raw in FILES.items():
            for before, after in [
                ([str(Path.home()/".pinlens"/("a"*16)/"pinlens"), "--serve"],
                 [str(Path.home()/".pinlens"/("b"*16)/"pinlens"), "--serve"]),
                (["uvx", "--from", "git+https://github.com/Thecoder201061/pinlens-mcp.git@v1.0.1", "pinlens"],
                 ["uvx", "--from", "git+https://github.com/Thecoder201061/pinlens-mcp.git@v2.0.0", "pinlens"])
            ]:
                old = setup.plan(name, raw, before)
                new = setup.plan(name, old, after)
                self.assertIsNone(setup.plan(name, new, after))
