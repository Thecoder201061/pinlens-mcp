"""Run with python -m pinroom.wav path/to/clip.wav. No recording is produced."""

from array import array
from pathlib import Path
import argparse, json, sys, wave
from .signals import Sound


def analyze(path):
    with wave.open(str(path), "rb") as src:
        rate, n = src.getframerate(), src.getnchannels()
        if src.getsampwidth() != 2 or n not in (1, 2) or not 8000 <= rate <= 192000:
            raise ValueError("Use 16-bit mono or stereo PCM WAV at 8–192 kHz.")
        channels = [Sound() for _ in range(n)]
        total = 0
        while data := src.readframes(rate // 2):
            if len(data) % (2 * n):
                raise ValueError("Truncated PCM.")
            total += len(data) // (2 * n)
            for i, channel in enumerate(channels):
                channel.measure(
                    data if n == 1 else array("h", data)[i::n].tobytes(),
                    total / rate,
                    rate,
                )
        if total == 0 or total != src.getnframes():
            raise ValueError("Empty or truncated WAV.")
        return dict(rate=rate, channels=[c.summary() for c in channels])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("path", type=Path)
    try:
        print(json.dumps(analyze(cli.parse_args().path), indent=2))
    except (ValueError, EOFError, wave.Error, OSError) as err:
        cli.error(str(err))
