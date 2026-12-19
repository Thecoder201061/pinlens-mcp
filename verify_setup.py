"""Exercise the packaged installer and the copied server in a disposable home."""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(exe):
    params = StdioServerParameters(command=str(exe), args=["--serve"])
    async with stdio_client(params) as (r, w), ClientSession(r, w) as client:
        await client.initialize()
        assert len((await client.list_tools()).tools) == 24
        skills = await client.call_tool("design_skill", {})
        assert len(skills.structuredContent["skills"]) == 10


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "Test Profile"
    root.mkdir()
    env = dict(os.environ, HOME=str(root), USERPROFILE=str(root), APPDATA=str(root),
               XDG_CONFIG_HOME=str(root / ".config"), CODEX_HOME=str(root / ".codex"),
               CLAUDE_CONFIG_DIR=str(root), OPENCODE_CONFIG=str(root / "opencode.json"))
    cmd = [str(Path(sys.argv[1]).resolve())]
    for name in ("opencode", "claude", "codex", "qwen", "goose"):
        cmd += ["--client", name]
    def run(*args):
        return subprocess.check_output(cmd + list(args), env=env, text=True)
    assert run("--dry-run").count("would configure") == 5
    assert not (root / ".pinlens").exists()
    assert run().count(": configured") == 5
    assert run().count("already configured") == 5
    asyncio.run(check(next((root / ".pinlens").glob("*/*"))))
