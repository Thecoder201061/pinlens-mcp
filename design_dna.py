"""Deterministic measurements and a proposed, editable web translation."""
from collections import Counter
from itertools import combinations
from math import isfinite
from typing import Literal

from PIL import Image, ImageStat
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Region(BaseModel):
    """Tight, visible bounds supplied by a person or vision agent."""
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    label: str = Field(min_length=1, max_length=60, pattern=r"^\S")
    role: Literal["headline", "body", "caption", "image", "action", "decoration"]
    box: tuple[float, float, float, float]
    lines: int = Field(default=1, ge=1, le=100)

    @model_validator(mode="after")
    def inside(self):
        x, y, w, h = self.box
        if min(x, y) < 0 or min(w, h) <= 0 or max(x+w, y+h) > 1+1e-12:
            raise ValueError("Use [left, top, width, height] fractions inside the image.")
        if self.role in ("image", "decoration") and self.lines != 1:
            raise ValueError("Only text can have multiple lines.")
        return self


def palette(rgb, count):
    # Preserve small flat accents when the full set fits the requested budget.
    flat = rgb.getcolors(count)
    if flat is None:
        indexed = rgb.quantize(colors=count, kmeans=1, dither=Image.Dither.NONE)
        flat = indexed.convert("RGB").getcolors(count)
    return [{"hex": "#%02X%02X%02X" % color, "percent": round(100*n/(rgb.width*rgb.height), 4)}
            for n, color in sorted(flat, key=lambda item: (-item[0], item[1]))]


def zones(rgb):
    gray = rgb.convert("L")
    cols, rows = min(4, rgb.width), min(4, rgb.height)
    cells = []
    for row in range(rows):
        for col in range(cols):
            x, y = col*rgb.width//cols, row*rgb.height//rows
            end_x, end_y = (col+1)*rgb.width//cols, (row+1)*rgb.height//rows
            stats = ImageStat.Stat(gray.crop((x, y, end_x, end_y)))
            cells.append(dict(row=row+1, column=col+1, mean_gray=round(stats.mean[0], 2),
                              variation=round(stats.stddev[0], 2)))
    cells.sort(key=lambda cell: cell["variation"])
    return cells


def geometry(regions, width, height):
    items = [Region.model_validate(item) for item in regions]
    if len(items) > 24 or len({r.label for r in items}) != len(items):
        raise ValueError("Supply at most 24 regions with unique labels.")
    measured, aligned, gaps = [], [], []
    for r in items:
        x, y, w, h = r.box
        item = dict(**r.model_dump(mode="json"), area_percent=round(w*h*100, 3),
                    size_px=[round(width*w, 2), round(height*h, 2)])
        if r.role not in ("image", "decoration"):
            item["height_per_line_px"] = round(height*h/r.lines, 4)
        measured.append(item)
    for a, b in combinations(items, 2):
        x, y, w, h = a.box
        u, v, s, t = b.box
        for edge, delta in (("left", x-u), ("right", x+w-u-s),
                            ("center_x", x+w/2-u-s/2), ("top", y-v), ("bottom", y+h-v-t)):
            if abs(delta) <= .01+1e-12:
                aligned.append([a.label, b.label, edge])
        dx, dy = max(x-u-s, u-x-w), max(y-v-t, v-y-h)
        # Only compare separated boxes whose projections overlap on the other axis.
        if dx*dy < 0 and max(dx, dy) > 1e-9:
            vertical = dy > 0
            gaps.append(dict(pair=[a.label, b.label], axis="y" if vertical else "x",
                             pixels=round(dy*height if vertical else dx*width, 2)))
    return dict(regions=measured, aligned_within_one_percent=aligned, pair_gaps=gaps)


def extract(rgb, width, height, regions, colors):
    if not 2 <= colors <= 10:
        raise ValueError("Choose 2–10 colours.")
    return dict(schema_version=1, original_px=[width, height], sample_px=list(rgb.size),
                aspect_ratio=round(width/height, 5), palette=palette(rgb, colors),
                cells_quiet_to_busy=zones(rgb), annotated=geometry(regions, width, height),
                limits=["White-backed preview colours are estimates. Cell variation is grayscale spread.",
                        "Boxes are caller annotations. Line heights are bounds, not font sizes.",
                        "Font identity, emotion, reading order and intended grid remain unverified."])


def propose(dna, contrast, export, surface=None, accent=None):
    if dna.get("schema_version") != 1:
        raise ValueError("Expected extract_design_dna version 1.")
    samples = dna.get("palette")
    if not isinstance(samples, list) or not 1 <= len(samples) <= 10:
        raise ValueError("Expected 1–10 palette entries.")
    colors = []
    for item in samples:
        if not isinstance(item, dict) or not isinstance(item.get("hex"), str):
            raise ValueError("Expected hex in each palette entry.")
        contrast(item["hex"], "#FFFFFF")
        colors.append(item["hex"].upper())
    surface = colors[0] if surface is None else surface.upper()
    contrast(surface, "#FFFFFF")

    def readable(bg):
        for color in colors:
            if contrast(color, bg)["normal_text_AA"]:
                return color
        return max(("#000000", "#FFFFFF"), key=lambda c: contrast(c, bg)["ratio"])

    ink = readable(surface)
    def chroma(color):
        channels = bytes.fromhex(color[1:])
        return max(channels)-min(channels)
    candidates = [c for c in colors if c not in (surface, ink)]
    accent = max(candidates, key=chroma, default=ink) if accent is None else accent.upper()
    contrast(accent, surface)
    result = export(surface, ink, accent, readable(accent))
    annotated = dna.get("annotated", {})
    if not isinstance(annotated, dict) or not isinstance(annotated.get("regions", []), list):
        raise ValueError("Expected annotated.regions array.")
    raw = annotated.get("regions", [])
    if len(raw) > 24 or not all(isinstance(r, dict) for r in raw):
        raise ValueError("Expected up to 24 annotated regions.")
    regions = [Region.model_validate({k: r[k] for k in Region.model_fields if k in r}) for r in raw]
    def tallest(role):
        return max((r.box[3]/r.lines for r in regions if r.role == role), default=0)
    title, body = tallest("headline"), tallest("body")
    ratio = title/body if title and body else None
    if ratio is not None and not isfinite(ratio):
        raise ValueError("Invalid type scale.")
    scale = round(min(5, max(1.5, ratio)), 2) if ratio else 3
    edges = Counter(round(r.box[0]*100) for r in regions if r.role != "decoration")
    shared = min((edge for edge, n in edges.items() if n >= 2), default=None)
    margin = max(4, min(10, shared)) if shared is not None else 6
    result.update(type_ratio_observed=ratio, display_rem=scale, gutter_vw=margin,
                  shared_left_percent=shared, added_colors=sorted(set(result["tokens"].values())-set(colors)),
                  needs_control_outline=not result["contrast"]["accent_on_surface"]["large_text_AA"],
                  layout="Stack on narrow screens. Test two columns at 48rem. Keep DOM reading order.",
                  status="Proposal only. Confirm colour roles, copy fit and real backgrounds in the target.")
    result["css"] = result["css"][:-1] + (
        f"  --gutter: clamp(1rem, {margin}vw, 7rem);\n"
        f"  --display: clamp(1.5rem, 1rem + 5vw, {scale}rem);\n"
        "  --space: 0.5rem;\n  --body: 1rem;\n}")
    return result
