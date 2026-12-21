"""Streaming, non-reconstructive observations. No model weights or network needed."""

from __future__ import annotations

from array import array
from collections import Counter, deque
import math
import re
import statistics
import sys
from urllib.parse import urlsplit, parse_qs

from PIL import Image, ImageChops, ImageStat
from design_dna import palette


def youtube_url(raw: str) -> str:
    """A citation only. Never fetch arbitrary URLs or retain tracking parameters."""
    u = urlsplit(raw.strip())
    host = u.netloc.lower()
    path = u.path.strip("/").split("/")
    key = ""
    if u.scheme == "https":
        if host == "youtu.be" and len(path) == 1:
            key = path[0]
        elif host in {
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "music.youtube.com",
        }:
            if path == ["watch"]:
                key = parse_qs(u.query).get("v", [""])[0]
            elif len(path) == 2 and path[0] in ("shorts", "embed", "live"):
                key = path[1]
    if not re.fullmatch(r"[a-zA-Z0-9_-]{11}", key):
        raise ValueError("Paste an HTTPS YouTube watch, Shorts, live or youtu.be link.")
    return "https://www.youtube.com/watch?v=" + key


def clock(seconds):
    mins, sec = divmod(int(seconds), 60)
    return f"{mins:02d}:{sec:02d}"


def dbfs(level):
    # A display floor avoids serialising -Infinity for digital silence.
    return round(20 * math.log10(max(1e-5, level / 32768)), 1)


class Sound:
    """20 ms energy envelope on signed 16-bit mono samples, with a short history."""

    def __init__(self):
        self.previous = -100
        self.last_hit = -1
        self.total = self.quiet = self.hot = self.hits = 0
        self.high = -100
        self.quiet_run = self.longest_quiet = 0.0
        self.longest_end = None
        self.loudest_at = None

    def measure(self, raw: bytes, end: float, rate=12000):
        if not raw:
            return None
        if len(raw) % 2 or len(raw) > 4 * rate:
            raise ValueError("Expected up to two seconds of 16-bit mono PCM.")
        samples = array("h")
        samples.frombytes(raw)
        if sys.byteorder == "big":
            samples.byteswap()
        n = max(1, rate // 50)
        energy = peak = hot = 0
        attacks = []
        for i in range(0, len(samples), n):
            block = samples[i : i + n]
            power = sum(v * v for v in block)
            energy += power
            level = dbfs(math.sqrt(power / len(block)))
            pos = max(0, end - (len(samples) - i) / rate)
            block_peak = max(map(abs, block))
            if dbfs(block_peak) > max(self.high, dbfs(peak)):
                self.loudest_at = round(pos, 3)
            peak = max(peak, block_peak)
            hot += sum(abs(v) >= 32760 for v in block)
            self.total += len(block) / rate
            if level <= -48:
                self.quiet += len(block) / rate
                self.quiet_run += len(block) / rate
                if self.quiet_run > self.longest_quiet:
                    self.longest_quiet = self.quiet_run
                    self.longest_end = round(pos + len(block) / rate, 3)
            else:
                self.quiet_run = 0
            if (
                level >= -32
                and level - self.previous >= 10
                and pos - self.last_hit >= 0.15
            ):
                attacks.append(round(pos, 3))
                self.last_hit = pos
                self.hits += 1
            self.previous = level
        self.hot += hot
        self.high = max(self.high, dbfs(peak))
        return dict(
            rms=dbfs(math.sqrt(energy / len(samples))),
            peak=dbfs(peak),
            attacks=attacks,
            near_full_scale=hot,
        )

    def summary(self):
        if not self.total:
            return None
        return dict(
            seconds=round(self.total, 2),
            quiet_pct=round(100 * self.quiet / self.total, 1),
            peak=self.high,
            peak_at=self.loudest_at,
            attacks=self.hits,
            near_full_scale=self.hot,
            longest_quiet_s=round(self.longest_quiet, 3),
            quiet_end=self.longest_end,
        )


def vision(rgb, before):
    """Low resolution comparisons. A global change is a candidate, never proof of a cut."""
    small = rgb.resize((96, 54), Image.Resampling.BOX)
    light = small.convert("L")
    y = ImageStat.Stat(light).mean[0]
    distance = changed = 0
    region = None
    cut = False
    if before is not None:
        diff = ImageChops.difference(before, small)
        mag = ImageChops.lighter(
            ImageChops.lighter(diff.getchannel(0), diff.getchannel(1)),
            diff.getchannel(2),
        )
        distance = ImageStat.Stat(mag).mean[0]
        changed = 100 * sum(mag.histogram()[30:]) / (96 * 54)
        cells = list(mag.resize((3, 3), Image.Resampling.BOX).tobytes())
        if changed > 1:
            j = cells.index(max(cells))
            region = (
                ("upper", "middle", "lower")[j // 3]
                + " "
                + ("left", "centre", "right")[j % 3]
            )
        cut = distance >= 46 and changed >= 53
    edge = ImageChops.difference(light, ImageChops.offset(light, 1, 0))
    vertical = ImageChops.difference(light, ImageChops.offset(light, 0, 1))
    density = (
        100
        * sum(ImageChops.lighter(edge, vertical).crop((1, 1, 96, 54)).histogram()[38:])
        / (95 * 53)
    )
    colors = [entry["hex"] for entry in palette(small, 5)]
    return small, dict(
        width=rgb.width,
        height=rgb.height,
        colors=colors,
        luminance=round(y * 100 / 255),
        edges=round(density, 1),
        changed=round(changed, 1),
        region=region,
        cut=cut,
    )


# Match only named UI subjects. Do not retain or quote caption text.
TOPICS = [
    (
        "Typography",
        r"\b(fonts?|typography|headlines?|typeface|kerning|line.height|tracking)\b|फ़ॉन्ट|फॉन्ट",
        "Compare headline and body sizes at two widths. Verify wrapping and text zoom.",
    ),
    (
        "Layout",
        r"\b(grids?|spacing|columns?|padding|alignment|margins?|gutters?|layout)\b|लेआउट",
        "Identify a repeated edge and gap before turning either into a spacing token.",
    ),
    (
        "Colour",
        r"\b(colou?rs?|hue|palette|contrast|saturation|dark mode)\b|रंग",
        "Separate the action colour from decorative accents. Test label contrast against the final fill.",
    ),
    (
        "Motion",
        r"\b(motion|transition|ease|easing|animat\w*|keyframes?|stagger|spring)\b|एनीमेशन",
        "Describe the start and end states. Check the handoff again with reduced motion.",
    ),
    (
        "Navigation",
        r"\b(navigation|breadcrumbs?|tabs?|menu|sidebar|search bar)\b",
        "Trace the current location and the next action. Test the same path by keyboard.",
    ),
    (
        "Feedback",
        r"\b(buttons?|loading|errors?|success|onboarding|forms?|validation|empty state)\b",
        "Show the action, pending state and recovery path. Keep feedback visible without sound.",
    ),
    (
        "Accessibility",
        r"\b(accessib\w*|focus|keyboard|screen reader|aria)\b",
        "Verify focus order and labels in a working implementation before adopting the pattern.",
    ),
]


def topics(text):
    return [name for name, pattern, _ in TOPICS if re.search(pattern, text, re.I)]


class Recurrence:
    """Online clustering of coarse colour grids. Forget prototypes on stop.

    Each candidate must survive two observations. Retain eight recent clusters
    and cap their weights so that gradual changes in a scene can be followed.
    IDs refer to clusters, never to a recognised person, app or brand.
    """

    def __init__(self):
        self.bank = {}
        self.current = self.pending = None
        self.serial = 0

    def detect(self, small, t):
        vec = small.resize((8, 6), Image.Resampling.BOX).tobytes()
        distance, idx = min(
            (
                (sum(abs(a - b) for a, b in zip(vec, data[0])) / len(vec), i)
                for i, data in self.bank.items()
            ),
            default=(float("inf"), None),
        )
        if distance > 19:
            if len(self.bank) >= 8:
                oldest = min(self.bank, key=lambda k: self.bank[k][2])
                del self.bank[oldest]
            self.serial += 1
            idx = self.serial
            self.bank[idx] = [vec, 0, t, False]
        centroid, count, last, confirmed = self.bank[idx]
        k = min(count, 7)
        avg = bytes(round((a * k + b) / (k + 1)) for a, b in zip(centroid, vec))
        returned = None
        if self.pending == idx and self.current != idx:
            if confirmed and self.current is not None:
                returned = self.entered
            self.current = idx
            confirmed = True
        if self.pending != idx:
            self.entered = last
        self.pending = idx
        self.bank[idx] = [avg, count + 1, t, confirmed]
        return idx, returned


def candidates(text):
    """Only retain bounded property and unit pairs, never a subtitle or executable CSS."""
    values = []
    units = {
        "pixels": "px",
        "pixel": "px",
        "milliseconds": "ms",
        "millisecond": "ms",
        "seconds": "s",
        "second": "s",
    }
    for match in re.finditer(
        r"\b(font size|line height|letter spacing|padding|gap|gutter|margin|radius|duration|delay|transition)"
        r"(?:\s+(?:of|is|to|at|about|around))?[\s:=]{1,6}"
        r"(\d{1,4}(?:\.\d{1,3})?)\s*(pixels?|px|rem|em|milliseconds?|ms|seconds?|s)\b",
        text.lower(),
    ):
        prop, value, unit = match.groups()
        unit = units.get(unit, unit)
        duration = prop in {"duration", "delay", "transition"}
        if duration != (unit in {"ms", "s"}):
            continue
        if float(value) > (
            10000
            if unit == "ms"
            else 10 if unit == "s" else 128 if unit in {"em", "rem"} else 1024
        ):
            continue
        word = f"{prop} {float(value):g}{unit}"
        if word not in values:
            values.append(word)
        if len(values) == 3:
            break
    return values


def lesson(row):
    if row.get("candidates"):
        return (
            "The caption mentions "
            + ", ".join(row["candidates"])
            + ". Check which component it describes before adopting the value."
        )
    if row.get("return_to") is not None:
        return f"A similar colour layout appeared near {clock(row['return_to'])}. Compare the navigation, focus and scroll position on return."
    if row["topics"]:
        return next(tip for name, _, tip in TOPICS if name == row["topics"][0])
    v, a = row["visual"], row["audio"]
    if v and v["cut"]:
        if a and a["attacks"]:
            return "The picture changed during a sound attack. Check that the new state also reads on mute."
        return "Compare the frames around this change. Keep one visual anchor in place while the view changes."
    if v and v["changed"] >= 3 and v["region"]:
        return (
            "Inspect the "
            + v["region"]
            + " first. Test whether the movement guides attention to the intended action."
        )
    if a and a["near_full_scale"]:
        return "Inspect the peak before reusing this timing. Check the interaction at a lower playback level."
    if a and a["attacks"]:
        return "Check what changed at the sound attack. Add a visible response if the action depends on audio."
    if v and v["edges"] > 14:
        return "This frame has many hard edges. Check whether the primary action still stands out at phone width."
    if v:
        return "Review the dominant surface and verify the role of each accent on a real component."
    return "Compare the duration of quiet intervals with the time needed to read the instructions."


class Observer:
    """Constant-size media state. Retains measurements, never a recording."""

    def __init__(self, source, url=""):
        self.source = source
        self.url = youtube_url(url) if source == "youtube" else ""
        self.previous = None
        self.sound = Sound()
        self.memory = Recurrence()
        self.paired = 0
        self.returns = 0
        self.last = None
        self.cuts = 0
        self.last_cut = None
        self.spans = deque(maxlen=64)
        self.moments = deque(maxlen=32)
        self.seen = Counter()
        self.events = Counter()
        self.last_values = []
        self.seq = 0

    def discard_visuals(self):
        self.previous = None
        self.memory = Recurrence()

    def sample(self, t, rgb=None, pcm=b"", caption="", rate=12000):
        if not math.isfinite(t) or not 0 <= t <= 604800:
            raise ValueError("Invalid sample time.")
        if rgb is None and not pcm:
            raise ValueError("No audio or video samples received.")
        delta = None if self.last is None else t - self.last
        gap = delta is not None and (delta <= 0 or delta > 2.5)
        if gap:
            self.discard_visuals()
            self.last_cut = None
            self.sound.previous = -100
            self.sound.last_hit = -1
            self.sound.quiet_run = 0
        v = None
        returned = None
        if rgb is not None:
            self.previous, v = vision(rgb, self.previous)
            v["cluster"], returned = self.memory.detect(self.previous, t)
            if returned is not None:
                self.returns += 1
            if v["cut"]:
                self.cuts += 1
                if self.last_cut is not None:
                    self.spans.append(t - self.last_cut)
                self.last_cut = t
        if not pcm:
            self.sound.quiet_run = 0
        audio = self.sound.measure(pcm, t, rate)
        if v and v["cut"] and audio and audio["attacks"]:
            self.paired += 1
        cues = topics(caption)
        values = candidates(caption)
        self.seq += 1
        kind = "Sample"
        if gap:
            kind = "Time jump"
        elif v and v["cut"]:
            kind = "Scene change"
        elif self.last is None:
            kind = "Opening"
        elif returned is not None:
            kind = "Possible return"
        elif (values and values != self.last_values) or any(
            c not in self.seen for c in cues
        ):
            kind = "Caption cue"
        elif audio and audio["attacks"]:
            kind = "Sound attack"
        elif v and v["changed"] >= 12:
            kind = "Movement"
        self.seen.update(cues)
        self.last_values = values
        self.last = t
        row = dict(
            id=self.seq,
            time=round(t, 3),
            kind=kind,
            topics=cues,
            visual=v,
            audio=audio,
            return_to=returned,
            candidates=values,
        )
        row["lesson"] = lesson(row)
        if self.url:
            row["citation"] = self.url + "&t=" + str(int(t)) + "s"
        self.events[kind] += 1
        if (
            kind not in ("Sample", "Movement")
            or not self.moments
            or t - self.moments[-1]["time"] >= 4
        ):
            self.moments.append(row)
        return row

    def summary(self):
        findings = []
        if self.returns:
            findings.append(
                f"{self.returns} possible returns to a familiar layout. Verify which state should persist."
            )
        if self.paired:
            findings.append(
                f"{self.paired} of {self.cuts} large changes shared a sample with a sound attack. Verify the feedback with sound off."
            )
        if self.sound.hot:
            findings.append(
                f"{self.sound.hot} samples reached near full scale. Check for distortion in the original."
            )
        if self.spans:
            findings.append(
                f"Typical interval between large changes is {statistics.median(self.spans):.1f} s. Test if key labels are readable at this pace."
            )
        if self.sound.longest_quiet >= 0.5:
            findings.append(
                f"Longest quiet interval was {self.sound.longest_quiet:.1f} s, ending near {clock(self.sound.longest_end)}."
            )
        return dict(
            samples=self.seq,
            cuts=self.cuts,
            paired=self.paired,
            returns=self.returns,
            findings=findings,
            median_cut_gap=(
                round(statistics.median(self.spans), 2) if self.spans else None
            ),
            topics=[key for key, _ in self.seen.most_common()],
            audio=self.sound.summary(),
            jumps=self.events["Time jump"],
        )
