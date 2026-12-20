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


class AutoInstall(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        import os
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.home = Path(root.name) / "User One"
        self.home.mkdir()
        for mock in (patch.dict(os.environ, {"HOME":str(self.home), "USERPROFILE":str(self.home)}, clear=True),
                     patch("setup_pinlens.shutil.which", return_value=None)):
            mock.start()
            self.addCleanup(mock.stop)
        self.cmd = [str(self.home/"uv"), "run", "--no-config", "--no-project", "--with",
                    setup.REPO+"a"*40, "python", "-I", "-m", "pinlens"]

    def test_upgrade_and_repeat_every_format(self):
        for name in setup.CLIENTS:
            with self.subTest(client=name):
                previous = setup.plan(name, FILES.get(name,""), ["uvx","--from",setup.REPO+"v2.0.0","pinlens"])
                updated = setup.plan(name, previous, self.cmd)
                self.assertIn("a"*40, updated)
                self.assertIsNone(setup.plan(name,updated,self.cmd))
                self.assertIn("b"*40,setup.plan(name,updated,[v.replace("a"*40,"b"*40) for v in self.cmd]))

    def test_discovery_and_profiles(self):
        self.assertEqual(list(setup.targets()),[])
        paths = setup.profiles()
        for p in paths.values():
            p.parent.mkdir(parents=True,exist_ok=True)
            p.touch()
        for identifier,filename in setup.EXTENSIONS.values():
            (paths["vscode"].parent/"globalStorage"/identifier/"settings").mkdir(parents=True)
        profile = paths["vscode"].parent/"profiles/custom/mcp.json"
        profile.parent.mkdir(parents=True)
        profile.write_text('{// preserve\n"servers":{"keep":{}},}')
        detected = list(setup.targets())
        self.assertEqual(set(setup.CLIENTS), {k for k,p in detected})
        self.assertIn(("vscode",profile),detected)
        for client,path in detected:
            self.assertEqual(setup.apply(client,path,self.cmd,True),"would configure")
            setup.apply(client,path,self.cmd)
            self.assertEqual(setup.apply(client,path,self.cmd),"already configured")
        self.assertIn("// preserve",profile.read_text())

    def test_client_schemas(self):
        import json
        for name, key in [("vscode","servers"),("zed","context_servers"),("cursor","mcpServers"),
                          ("gemini","mcpServers"),("copilot","mcpServers")]:
            obj=json.loads(setup.plan(name,"",self.cmd))[key]["pinlens"]
            self.assertEqual([obj["command"],*obj["args"]],self.cmd)
            if name=="vscode":
                self.assertEqual(obj["type"],"stdio")
            if name=="copilot":
                self.assertEqual(obj["tools"],["*"])

    def test_partial_conflict(self):
        from unittest.mock import patch
        from contextlib import redirect_stdout
        import io
        paths=setup.profiles()
        custom='{"mcpServers":{"pinlens":{"command":"custom"}}}'
        for name in ("cursor","gemini"):
            paths[name].parent.mkdir(parents=True)
            paths[name].write_text(custom if name=="cursor" else "{}")
        with patch("sys.argv",["setup"]),redirect_stdout(io.StringIO()):
            self.assertEqual(setup.main(),1)
        self.assertEqual(paths["cursor"].read_text(),custom)
        self.assertIn("pinlens",paths["gemini"].read_text())
        self.assertFalse(paths["antigravity"].exists())

    def test_vcs_pin(self):
        from unittest.mock import patch
        import json
        with patch("importlib.metadata.distribution") as dist:
            dist.return_value.read_text.return_value=json.dumps({
                "url":setup.REPO[4:-1], "vcs_info":{"commit_id":"d"*40}})
            self.assertEqual(setup.release_source(),setup.REPO+"d"*40)
