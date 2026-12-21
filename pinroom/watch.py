"""Follow a consented Live study from Python. No frames, credentials or recording."""

import argparse
import time
from .live import observe


def follow(board, seconds=60):
    """Yield new, bounded observations. Stop immediately on a revoked grant."""
    end = time.monotonic() + seconds
    cursor = 0
    while time.monotonic() < end:
        report = observe(board, "PinLens Python monitor", False)
        if report["status"] == "off":
            return
        for moment in report["recent"]:
            if moment["id"] > cursor:
                cursor = moment["id"]
                yield moment
        time.sleep(0.55)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--board", default="studio")
    cli.add_argument("--seconds", default=60, type=int)
    args = cli.parse_args()
    if not 1 <= args.seconds <= 1800:
        cli.error("Use 1 to 1800 seconds.")
    print("Watching new markers while Live sharing is enabled.", flush=True)
    try:
        for item in follow(args.board, args.seconds):
            print(f"{item['time']:8.2f}s  {item['kind']}  {item['lesson']}", flush=True)
    except KeyboardInterrupt:
        pass
    print(
        "Monitor ended. Check Live → Coding agent access if you expected more markers."
    )


if __name__ == "__main__":
    main()
