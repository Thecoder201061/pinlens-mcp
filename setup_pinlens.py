"""Install PinLens in detected user profiles. No network or shell calls."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import tomllib
import yaml

CLIENTS = ("opencode", "claude", "codex", "qwen", "goose")


def profiles():
    home = Path.home()
    cfg = Path(os.getenv("XDG_CONFIG_HOME") or home / ".config")
    oc = cfg / "opencode"
    goose = cfg / "goose"
    if os.name == "nt":
        goose = Path(os.getenv("APPDATA") or home / "AppData/Roaming") / "Block/goose/config"
    return {
        "opencode": Path(os.getenv("OPENCODE_CONFIG") or oc / (
            "opencode.jsonc" if (oc / "opencode.jsonc").exists() else "opencode.json")),
        "claude": Path(os.getenv("CLAUDE_CONFIG_DIR") or home) / ".claude.json",
        "codex": Path(os.getenv("CODEX_HOME") or home / ".codex") / "config.toml",
        "qwen": home / ".qwen/settings.json",
        "goose": goose / "config.yaml",
    }


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate keys")
    return result


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        values = super().construct_mapping(node, deep)
        if len(values) != len(node.value):
            raise ValueError("Ambiguous mapping")
        return values


def clean_jsonc(s):
    # Mask comments and trailing commas without changing offsets or quoted strings.
    quoted = r'"(?:\\.|[^"\\])*"'
    def mask(m):
        return m[0] if m[0].startswith('"') else re.sub(r'[^\r\n]', ' ', m[0])
    s = re.sub(quoted + r'|//[^\r\n]*|/\*.*?\*/', mask, s, flags=re.S)
    return re.sub(quoted + r'|,(?=\s*[}\]])', mask, s)


def insert_json(text, key, entry, existing):
    masked = clean_jsonc(text)
    pos = masked.index("{") + 1
    if existing:
        decoder = json.JSONDecoder()
        while True:
            pos = re.compile(r"[\s,]*").match(masked, pos).end()
            name, pos = decoder.raw_decode(masked, pos)
            pos = re.compile(r"\s*:\s*").match(masked, pos).end()
            if name == key:
                pos += 1
                break
            _, pos = decoder.raw_decode(masked, pos)
    extra = json.dumps({"pinlens": entry} if existing else {key: {"pinlens": entry}}, indent=2)[1:-1]
    return text[:pos] + extra.rstrip() + ("," if masked[pos:].lstrip()[0] != "}" else "") + "\n" + text[pos:]


def insert_yaml(text, entry, existing):
    root = yaml.compose(text, Loader=yaml.SafeLoader)
    node = root
    if existing:
        node = next(v for k, v in root.value if k.value == "extensions")
    item = {"pinlens": entry}
    if not existing:
        item = {"extensions": item}
    if node is None:
        return text + "\n" + yaml.safe_dump(item)
    if node.flow_style:
        i = node.start_mark.index + 1
        return text[:i] + json.dumps(item)[1:-1] + (", " if node.value else "") + text[i:]
    i = node.start_mark.index
    indent = " " * node.start_mark.column
    block = yaml.safe_dump(item, sort_keys=False).replace("\n", "\n" + indent)
    return text[:i] + block + text[i:]


def plan(client, original, command):
    entry = {"command": command[0], "args": command[1:]}
    key = "mcpServers"
    if client == "codex":
        key, parse = "mcp_servers", tomllib.loads
    elif client == "goose":
        key = "extensions"
        entry = dict(name="pinlens", type="stdio", enabled=True, cmd=command[0],
                     args=command[1:], envs={}, timeout=300)
        def parse(s):
            obj = yaml.load(s, Loader=Loader)
            return {} if obj is None else obj
    else:
        if client == "opencode":
            key, entry = "mcp", {"type": "local", "command": command, "enabled": True}
        def parse(s):
            return json.loads(clean_jsonc(s), object_pairs_hook=unique)
        if not clean_jsonc(original).strip():
            original += "\n{}\n"
    obj = parse(original)
    if not isinstance(obj, dict) or not isinstance(obj.get(key, {}), dict):
        raise ValueError("Unsupported configuration")
    siblings = obj.get(key, {})
    if "pinlens" in siblings:
        if siblings["pinlens"] == entry:
            return None
        # Upgrade only a previous installer command. Preserve unrelated bytes.
        previous = siblings["pinlens"]
        if isinstance(previous, dict):
            exe = previous.get("cmd" if client == "goose" else "command")
            if client == "opencode" and isinstance(exe, list) and exe:
                exe = exe[0]
            changes = []
            if isinstance(exe, str) and command[1:] == ["--serve"]:
                before, after = Path(exe), Path(command[0])
                if (before.parent.parent == after.parent.parent == Path.home() / ".pinlens"
                        and before.name == after.name
                        and re.fullmatch("[0-9a-f]{16}", before.parent.name)):
                    changes.append((before.parent.name, after.parent.name))
            if command[1:2] == ["--from"] and len(command) == 4:
                changes.append((command[2].replace("@v2.0.0", "@v1.0.1"), command[2]))
            for old, updated in changes:
                candidate = original.replace(old, updated)
                if parse(candidate) == {**obj, key: {**siblings, "pinlens": entry}}:
                    return candidate
        raise FileExistsError("Different PinLens entry")
    if client == "codex":
        new = original + "\n[mcp_servers.pinlens]\n" + "".join(
            f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in entry.items())
    elif client == "goose":
        new = insert_yaml(original, entry, key in obj)
    else:
        new = insert_json(original, key, entry, key in obj)
    if parse(new) != {**obj, key: {**siblings, "pinlens": entry}}:
        raise ValueError("Unrelated settings would change")
    return new


def apply(client, path, command, preview=False):
    if not path.is_absolute() or path.is_symlink():
        raise ValueError("Unsafe path")
    exists = path.exists()
    old = path.read_bytes() if exists else b""
    new = plan(client, old.decode("utf-8-sig"), command)
    if new is None:
        return "already configured"
    if preview:
        return "would configure"
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    backup = None
    if exists:
        with tempfile.NamedTemporaryFile(prefix=path.name+".pinlens-", suffix=".bak",
                                         dir=path.parent, delete=False) as f:
            backup = Path(f.name)
            f.write(old)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
    try:
        temp.write_bytes(new.encode("utf-8-sig" if old.startswith(b"\xef\xbb\xbf") else "utf-8"))
        if path.is_symlink() or exists != path.exists() or (exists and path.read_bytes() != old):
            raise ValueError("Concurrent edit")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    return "configured" + (f" (backup {backup})" if backup else "")


def server_command(preview):
    if not getattr(sys, "frozen", False):
        launcher = shutil.which("uvx")
        if launcher:
            return [launcher, "--from", "git+https://github.com/Thecoder201061/pinlens-mcp.git@v2.0.0", "pinlens"]
        return [sys.executable, "-I", "-m", "pinlens"]
    import hashlib
    src = Path(sys.executable)
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    target = Path.home() / ".pinlens" / digest[:16] / ("pinlens.exe" if os.name == "nt" else "pinlens")
    if not preview:
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not target.exists():
            with target.open("xb") as out, src.open("rb") as inp:
                shutil.copyfileobj(inp, out)
            target.chmod(0o700)
        if target.is_symlink() or hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected file in PinLens directory")
    return [str(target), "--serve"]


def main():
    if sys.argv[1:2] == ["--serve"]:
        import pinlens
        del sys.argv[1]
        pinlens.main()
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--client", action="append", choices=CLIENTS,
                        help="Only configure selected client, creating missing settings. Repeatable.")
    options = parser.parse_args()
    targets = {k: p for k, p in profiles().items() if
               (k in options.client if options.client else p.exists() or shutil.which(k))}
    if not targets:
        print("No profiles detected. Use --client NAME to select one.")
        return 1
    command = server_command(options.dry_run)
    failed = False
    for name, path in targets.items():
        try:
            result = apply(name, path, command, options.dry_run)
        except FileExistsError:
            result, failed = "skipped (existing PinLens entry differs)", True
        except (ValueError, OSError, yaml.YAMLError, TypeError, StopIteration, RecursionError):
            result, failed = "skipped (check file format, permissions or concurrent changes)", True
        print(f"{name}: {result} — {path}")
    if not options.dry_run:
        print("Restart configured clients to load PinLens.")
    return int(failed)


if __name__ == "__main__":
    interactive = len(sys.argv) == 1 and getattr(sys, "frozen", False) and sys.stdin.isatty()
    status = main()
    if interactive:
        try:
            input("Press Enter to close.")
        except EOFError:
            pass
    raise SystemExit(status)
