"""Run python -m examples.build_design from the repository root."""
import json
import os
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw, ImageFont
from pinlens import extract_design_dna, build_design_blueprint


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    # This small portrait reference is generated entirely offline.
    poster = Image.new("RGB", (400, 500), "#F8EDCF")
    draw = ImageDraw.Draw(poster)
    draw.ellipse((70, 140, 370, 440), fill="#EC4826")
    draw.ellipse((150, 220, 290, 360), fill="#F1BB49")
    regions = []
    for role, text, size, y in [("headline", "ORBIT", 76, 12), ("body", "SOLAR STUDIES", 20, 96)]:
        font = ImageFont.load_default(size=size)
        draw.text((32, y), text, font=font, fill="#20211C")
        x, top, right, bottom = draw.textbbox((32, y), text, font=font)
        regions.append(dict(label=role, role=role, box=[x/400, top/500, (right-x)/400, (bottom-top)/500]))
    poster.save(output / "reference.png")
    with patch.dict(os.environ, PINLENS_IMAGE_DIR=str(output.resolve())):
        dna = extract_design_dna("reference.png", regions, colors=8)
    plan = build_design_blueprint(dna, accent="#EC4826")
    for name, value in [("dna", dna), ("blueprint", plan)]:
        (output / f"{name}.json").write_text(json.dumps(value, indent=2), encoding="utf-8")
    # Transfer hierarchy to a schedule with new copy and a different structure.
    page = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Field Notes · Studio programme</title><style>
""" + plan["css"] + """
*{box-sizing:border-box} body{margin:0;background:var(--surface);color:var(--ink);
font:var(--body)/1.55 system-ui,sans-serif} main{max-width:80rem;margin:auto;padding:var(--gutter)}
header,li{border-top:2px solid;display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;padding:1rem 0}
h1{font-size:var(--display);line-height:1.03;letter-spacing:-.04em;overflow-wrap:anywhere}
article{margin:calc(8 * var(--space)) 0;display:grid;gap:2rem}
a{display:inline-block;background:var(--accent);color:var(--on-accent);border:2px solid var(--ink);
padding:.8rem 1rem;font-weight:bold}a:focus-visible{outline:3px solid var(--ink);outline-offset:4px}
ul{padding:0} @media(min-width:48rem){article{grid-template-columns:3fr 2fr;align-items:end}}
</style><main><header><b>FIELD NOTES</b><span>Studio programme / 01</span></header>
<article><h1>Make a city out of paper.</h1><div><p>A Saturday print workshop in Bengaluru.
Bring a sketchbook. We supply the ink and paper.</p><a href="#sessions">Explore sessions ↓</a></div></article>
<section id="sessions" tabindex="-1"><h2>Saturday sessions</h2><ul>
<li><b>Street lettering</b><span>10 AM</span></li><li><b>Cut and fold</b><span>2 PM</span></li>
</ul></section></main></html>"""
    (output / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    from tempfile import mkdtemp
    destination = Path(mkdtemp(prefix="pinlens-study-"))
    build(destination)
    print((destination / "index.html").as_uri())
