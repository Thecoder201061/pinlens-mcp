import argparse, threading
from . import start, HERE

p = argparse.ArgumentParser()
p.add_argument("board", nargs="?", default="studio")
p.add_argument("--no-open", action="store_true")
args = p.parse_args()
print("Choose Live in the canvas to study a tab or local file. No extension is needed for Live.")
print("Optional Chrome style sampler - load unpacked from", HERE / "extension")
print("Private canvas", start(args.board, not args.no_open)["private_url"], flush=True)
try:
    threading.Event().wait()
except KeyboardInterrupt:
    pass
