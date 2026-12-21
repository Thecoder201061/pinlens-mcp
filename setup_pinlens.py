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

REPO = "git+https://github.com/Thecoder201061/pinlens-mcp.git@"
EDITORS = {"vscode": "Code", "vscode-insiders": "Code - Insiders", "vscodium": "VSCodium"}
BINARIES = {
    "opencode": ("opencode",), "claude": ("claude",), "codex": ("codex",),
    "qwen": ("qwen",), "goose": ("goose",), "cursor": ("cursor", "cursor-agent"),
    "gemini": ("gemini",), "kiro": ("kiro", "kiro-cli"), "copilot": ("copilot",),
    "vscode": ("code",), "vscode-insiders": ("code-insiders",), "vscodium": ("codium",),
    "zed": ("zed",), "antigravity": ("antigravity", "agy"),
    "windsurf": ("windsurf",), "devin": ("devin",), "claude-desktop": (),
}
EXTENSIONS = {
    "cline": ("saoudrizwan.claude-dev", "cline_mcp_settings.json"),
    "roo": ("rooveterinaryinc.roo-cline", "mcp_settings.json"),
    "kilo": ("kilocode.kilo-code", "mcp_settings.json"),
}
CLIENTS = (*BINARIES, *EXTENSIONS)


def settings_root(home, cfg):
    if os.name == "nt":
        return Path(os.getenv("APPDATA") or home / "AppData/Roaming")
    if sys.platform == "darwin":
        return home / "Library/Application Support"
    return cfg


def profiles():
    home = Path.home()
    cfg = Path(os.getenv("XDG_CONFIG_HOME") or home / ".config")
    apps = settings_root(home, cfg)
    oc = cfg / "opencode"
    goose = apps / "Block/goose/config" if os.name == "nt" else cfg / "goose"
    zed = apps / "Zed" if os.name == "nt" else cfg / "zed"
    if sys.platform == "darwin" and (home / ".zed/settings.json").is_file():
        zed = home / ".zed"
    ag = home / ".gemini/config/mcp_config.json"
    legacy = home / ".gemini/antigravity/mcp_config.json"
    result = {
        "opencode": Path(os.getenv("OPENCODE_CONFIG") or oc / (
            "opencode.jsonc" if (oc / "opencode.jsonc").exists() else "opencode.json")),
        "claude": Path(os.getenv("CLAUDE_CONFIG_DIR") or home) / ".claude.json",
        "codex": Path(os.getenv("CODEX_HOME") or home / ".codex") / "config.toml",
        "qwen": home / ".qwen/settings.json",
        "goose": goose / "config.yaml",
        "cursor": home / ".cursor/mcp.json",
        "gemini": home / ".gemini/settings.json",
        "kiro": home / ".kiro/settings/mcp.json",
        "copilot": Path(os.getenv("COPILOT_HOME") or home / ".copilot") / "mcp-config.json",
        "zed": zed / "settings.json",
        "antigravity": legacy if legacy.is_file() and not ag.exists() else ag,
        "windsurf": home / ".codeium/windsurf/mcp_config.json",
        "devin": (apps if os.name == "nt" else cfg) / "devin/mcp_config.json",
        "claude-desktop": apps / "Claude/claude_desktop_config.json",
    }
    for client, folder in EDITORS.items():
        result[client] = apps / folder / "User/mcp.json"
    return result


def targets(selected=None):
    paths = profiles()
    home = Path.home()
    extra = {
        "claude": paths["claude"].parent / ".claude",
        "kiro": home / ".kiro",
        "antigravity": home / ".gemini/antigravity",
        "gemini": home / ".gemini/GEMINI.md",
    }
    for client, path in paths.items():
        marker = extra.get(client, path.parent)
        if client == "claude" and os.getenv("CLAUDE_CONFIG_DIR"):
            marker = path.parent
        detected = path.is_file() or marker.exists() or any(shutil.which(b) for b in BINARIES[client])
        if client in ("cursor", "windsurf"):
            detected |= (paths["vscode"].parents[2] / client.capitalize() / "User").is_dir()
        if (selected and client in selected) or (not selected and detected):
            yield client, path
    # Only touch existing extension settings folders. An editor alone does not imply an extension.
    for host in [*EDITORS, "cursor", "windsurf"]:
        if host in EDITORS:
            user = paths[host].parent
        else:
            user = paths["vscode"].parents[2] / host.capitalize() / "User"
        stores = [user]
        if (user/"profiles").is_dir():
            stores.extend(p for p in sorted((user/"profiles").glob("*")) if p.is_dir() and not p.is_symlink())
        for root in stores:
            if host in EDITORS and root != user and (root/"mcp.json").is_file():
                if not selected or host in selected:
                    yield host, root/"mcp.json"
            for client, (identifier, filename) in EXTENSIONS.items():
                path = root/"globalStorage"/identifier/"settings"/filename
                if (not selected or client in selected) and (path.is_file() or path.parent.is_dir()):
                    yield client, path


def release_source():
    # uv writes the resolved Git commit into PEP 610 metadata for VCS installs.
    from importlib import metadata
    try:
        record = json.loads(metadata.distribution("pinlens-mcp").read_text("direct_url.json") or "{}")
        commit = record.get("vcs_info", {}).get("commit_id", "")
        if re.fullmatch("[a-f0-9]{40}", commit) and record.get("url","").removesuffix(".git") == REPO[4:-5]:
            return REPO + commit
    except (metadata.PackageNotFoundError, AttributeError, ValueError, TypeError):
        pass
    return REPO + "v3.7.0"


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


def upgrade_launcher(client, original, previous, entry):
    """Replace only recognized installer fields. The caller validates the full parsed document."""
    if previous.keys() != entry.keys():
        return original
    fields = {"command", "args", "cmd"}
    if any(previous[k] != entry[k] for k in previous if k not in fields):
        return original
    if client == "goose":
        root = yaml.compose(original, Loader=yaml.SafeLoader)
        for name in ("extensions", "pinlens"):
            root = next(v for k, v in root.value if k.value == name)
        changes = []
        for k, v in root.value:
            if k.value not in fields:
                continue
            start, end = v.start_mark.index, v.end_mark.index
            value = json.dumps(entry[k.value])
            if isinstance(v, yaml.SequenceNode) and not v.flow_style:
                start = original.index(":", k.end_mark.index, start) + 1
                value = " " + value + "\n" + " " * v.end_mark.column
            changes.append((start, end, value))
    elif client == "codex":
        start = re.search(r"(?m)^\[mcp_servers\.pinlens\]\s*$", original)
        if not start:
            return original
        changes = []
        for k in fields & previous.keys():
            value = json.dumps(previous[k], ensure_ascii=False)
            i = original.find(value, start.end())
            if i == -1:
                return original
            changes.append((i,i+len(value),json.dumps(entry[k], ensure_ascii=False)))
    else:
        decoder = json.JSONDecoder()
        masked = clean_jsonc(original)
        for match in re.finditer(r'"pinlens"\s*:\s*(?=\{)', masked):
            i = match.end()
            value, end = decoder.raw_decode(masked, i)
            if value == previous:
                return original[:i] + json.dumps(entry) + original[end:]
        return original
    for i,j,replacement in sorted(changes, reverse=True):
        original = original[:i]+replacement+original[j:]
    return original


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
        if client in EDITORS:
            key, entry = "servers", dict(type="stdio", **entry)
        elif client == "zed":
            key = "context_servers"
        elif client == "copilot":
            entry = dict(type="local", tools=["*"], **entry)
        elif client == "opencode":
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
            if command[1:2] == ["run"] and "--with" in command:
                new_url = command[command.index("--with")+1]
                old_args = (previous.get("command", [])[1:] if client == "opencode"
                            else previous.get("args"))
                if isinstance(old_args, list) and isinstance(exe, str):
                    for old_url in old_args:
                        if not isinstance(old_url, str) or not old_url.startswith(REPO):
                            continue
                        if not re.fullmatch(r"(?:v1[.]0[.]1|v2[.][01][.]0|v3[.]7[.]0|feature/design-dna|[0-9a-f]{40})",
                                            old_url[len(REPO):]):
                            continue
                        if old_args == ["--from", old_url, "pinlens"] and Path(exe).stem.lower() == "uvx":
                            candidate = upgrade_launcher(client, original, previous, entry)
                            if parse(candidate) == {**obj, key: {**siblings, "pinlens": entry}}:
                                return candidate
                        if (Path(new_url).is_absolute() and Path(exe).stem.lower()=="uv"
                                and old_args == ["run","--no-config","--no-project","--python","3.12","--with",old_url,"python","-I","-m","pinlens"]):
                            candidate = upgrade_launcher(client, original, previous, entry)
                            if parse(candidate) == {**obj, key: {**siblings, "pinlens": entry}}:
                                return candidate
                        changes.append((old_url, new_url))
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
    if "--ui-local" in sys.argv:
        root=Path(__file__).resolve().parent
        if not (root/"pinroom"/"room.js").is_file() or not (root/"pyproject.toml").is_file() or not shutil.which("uv"):
            raise ValueError("Run the local installer in the extracted UI project with uv available.")
        return [shutil.which("uv"), "run", "--no-config", "--no-project", "--python", "3.12", "--with", str(root), "python", "-I", "-m", "pinlens"]

    if not getattr(sys, "frozen", False):
        launcher = shutil.which("uv")
        if launcher:
            return [launcher, "run", "--no-config", "--no-project", "--python", "3.12", "--with", release_source(),
                    "python", "-I", "-m", "pinlens"]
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
    parser.add_argument("--ui-local",action="store_true",help="Bind to the extracted UI source folder")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--client", action="append", choices=CLIENTS,
                        help="Only configure selected clients. Extensions need existing settings folders.")
    options = parser.parse_args()
    destinations = list(targets(options.client))
    missing = set(options.client or []) - {name for name, _ in destinations}
    for name in sorted(missing):
        print(f"{name}: skipped (no extension settings folder detected)")
    if not destinations:
        print("No profiles detected. Use --client NAME to select one.")
        return 1
    command = server_command(options.dry_run)
    failed = bool(missing)
    for name, path in destinations:
        try:
            result = apply(name, path, command, options.dry_run)
        except FileExistsError:
            result, failed = "skipped (existing PinLens entry differs)", True
        except (ValueError, OSError, yaml.YAMLError, TypeError, StopIteration, RecursionError):
            result, failed = "skipped (check file format, permissions or concurrent changes)", True
        print(f"{name}: {result} — {path}")
    print(f"Checked {len(destinations)} profile(s).")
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
