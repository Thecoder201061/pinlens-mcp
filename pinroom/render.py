"""Compile the validated model in the Markdown handoff, with no network dependencies."""

import json, os, tempfile
from html import escape as esc
from pathlib import Path


def clamp(x, a, b):
    return max(a, min(x, b))


from .decisions import Review, ROLES, compile_review


def spec(s):
    return compile_review(s, defaults(s), Review.model_validate(s.get("review", {})))


def defaults(s):
    from pinlens import check_contrast

    cards = [c for c in s["cards"] if c["keep"]]
    colors = list(dict.fromkeys(v for c in cards for v in c["colors"]))
    bg = colors[0]

    def ratio(a, b):
        return check_contrast(a, b)["ratio"]

    def ink(b):
        return next(
            (v for v in colors if ratio(v, b) >= 4.51),
            max(["#ffffff", "#000000"], key=lambda v: ratio(v, b)),
        )

    fg = ink(bg)

    def chroma(c):
        values = bytes.fromhex(c[1:])
        return max(values) - min(values)

    accent = max(
        [v for v in cards[0]["colors"] if v not in (bg, fg)] or [fg], key=chroma
    )
    on = ink(accent)
    styles = [r for c in cards for r in c["styles"]]

    def first(role):
        return next((r for r in styles if r["role"] == role), {})

    h, b, a, p = map(first, ["heading", "body", "action", "panel"])
    if a.get("background"):
        accent=a["background"]
        on=a.get("foreground") or ink(accent)
        if not check_contrast(on,accent)["normal_text_AA"]:
            on=ink(accent)
    def source(role):
        return next((c["id"] for c in cards if any(r["role"]==role for r in c["styles"])), "fallback")
    widths={}
    for c in cards:
        if c["domain"] and c["domain"]==cards[0]["domain"]:
            for row in c["styles"]:
                if row["role"]=="heading":
                    widths[c["width"]]=clamp(row["size"],32,84)
    fluid=None
    if len(widths)>1:
        lo,hi=min(widths),max(widths)
        if hi-lo>=200 and widths[lo]<widths[hi]:
            slope=(widths[hi]-widths[lo])/(hi-lo)
            fluid=f"clamp({widths[lo]}px, calc({round(widths[lo]-lo*slope,4)}px + {round(100*slope,5)}vw), {widths[hi]}px)"
    family = h.get("family", "system-ui")
    return dict(
        **s["brief"],
        surface=bg,
        fluid=fluid or f"clamp(32px,6vw,{clamp(h.get('size',60),32,84)}px)",
        tracking=clamp(h.get("tracking",0),-2,4),
        inset=clamp(a.get("padding",24),12,36),
        easing=a.get("easing") if a.get("easing") in ("ease","ease-in","ease-out","linear","ease-in-out") else "ease-out",
        sources={role:source(role) for role in ("heading","body","action","panel")},
        lead=cards[0]["id"],
        ink=fg,
        accent=accent,
        on=on,
        bodyContrast=ratio(bg, fg),
        actionContrast=ratio(accent, on),
        heading=clamp(h.get("size", 60), 32, 84),
        weight=h.get("weight", 600),
        family=family,
        body=clamp(b.get("size", 16), 16, 21),
        leading=round(
            clamp((b.get("leading") or 25) / max(1, b.get("size", 16)), 1.4, 1.8), 2
        ),
        radius=clamp(a.get("radius", 10), 0, 32),
        panel=clamp(p.get("radius", 16), 0, 32),
        gap=clamp(p.get("gap") or p.get("padding", 20), 12, 36),
        motion=clamp(next((r["motion"] for r in styles if r["motion"]), 220), 100, 450),
    )


def markdown(s):
    m = spec(s)
    clean = (
        lambda x: " ".join(x.split())
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("[", "\\[")
        .replace("`", "\\`")
    )
    lines = [
        "# " + clean(m["name"]),
        "",
        clean(m["goal"]),
        "",
        "## Research and decisions",
        "",
        "By default the first kept reference leads colour and the first example of each component supplies its style. Approved choices take priority. Exclusions do not contribute tokens.",
    ]
    for c in s["cards"]:
        lines.extend(
            [
                "",
                f"### {c['id']} · {'Keep' if c['keep'] else 'Exclude'} · {clean(c['title'])}",
                f"{c['kind']} · {c['domain'] or 'Local'} · {c['width']} × {c['height']} · "
                + " ".join(c["colors"]),
                "Design note — " + clean(c["note"] or "No interpretation supplied."),
            ]
        )
        if "study" in c:
            study=c["study"]
            lines.append(f"- {study['cue']} at {study['seconds']:.2f}s · {study['change']}% sampled pixels changed · {study['edges']}% edge coverage")
            if study["rms"] is not None:
                lines.append(f"- Mono RMS {study['rms']} dBFS · peak {study['peak']} dBFS")
            if study["topics"]: lines.append("- Caption themes — "+", ".join(study["topics"]))
            if study.get("candidates"): lines.append("- Unverified caption values — "+", ".join(study["candidates"]))
            if study["citation"]: lines.append("- Approximate source position — "+study["citation"])
            if c["keep"]: lines.append("- Check in prototype — "+study["lesson"])
        for r in c["styles"]:
            lines.append(
                f"- {r['role']} — {r['family']} {r['size']:g}px / {r['leading'] or 'normal'}, weight {r['weight']}, left padding {r['padding']:g}px, corner {r['radius']:g}px, motion {r['motion']:g}ms"
            )
            if r.get("rect"):
                x,y,w,h=r["rect"]
                lines.append(f"  - CSS viewport bounds [{x:g}, {y:g}, {w:g}, {h:g}] px · {r['layout']} · gap {r['gap']:g}px · tracking {r['tracking']:g}px · blur {r['blur']:g}px · shadow {r['shadow']} · transition {r['easing']}")
                if r["background"] and r["foreground"]:
                    from pinlens import check_contrast
                    check=check_contrast(r["foreground"],r["background"])
                    lines.append(f"  - {r['foreground']} on {r['background']} · {check['ratio']}:1 · normal text {'pass' if check['normal_text_AA'] else 'review'} for opaque colours")
                else:
                    lines.append("  - Contrast unknown. Check the composited background.")
    if s.get("sound_notes"):
        lines.extend(["","## Sound observations","Timing hypotheses only. Keep every state legible without audio."])
        for row in s["sound_notes"]:
            lines.append(f"- {row['source']} at {row['time']:.2f}s · RMS {row['rms']} dBFS · peak {row['peak']} dBFS · {clean(row['lesson'])} {clean(row['note'])}")
    if m["decisions"]:
        lines += ["","## Approved design choices","These choices override the defaults below. Caption values are proposals selected for this interface."]
        for role, item in m["decisions"].items():
            card=next(c for c in s["cards"] if c["id"]==item["source"])
            lines.append(f"- {ROLES[role]} — {clean(item['label'])} · {item['kind']} · {clean(card['title'])} ({card['id']})")
        if s["review"]["reason"]:
            lines.append("Rationale — "+clean(s["review"]["reason"]))
        lines.extend("- "+repair for repair in m["repairs"])
    lines += [
        "",
        "## Token sources",
        "Surface source "+m["lead"]+". Component sources before individual property overrides",
        *[f"- {role} — {ref}" for role,ref in m["sources"].items()],
        "## Responsive and interaction rules",
        f"Heading size `{m['fluid']}` · tracking {m['tracking']}px · action inset {m['inset']}px · easing {m['easing']}.",
        "Fluid interpolation is a proposal between same-host heading samples. Verify the screens represent the same component. Otherwise use a single lead capture.",
        "Keyboard users follow the primary link to the items and toggle each disclosure with Enter or Space. Disable entry motion when reduced motion is requested.",
        "## Proposed UI",
        f"{m['layout']} · {clean(m['action'])} · 1 column below 720px. Preserve reading order.",
        f"Body {m['body']:g}px × {m['leading']} on {m['surface']} in {m['ink']} ({m['bodyContrast']}:1). Heading {m['family']} up to {m['heading']:g}px.",
        f"Action {m['accent']} with {m['on']} ({m['actionContrast']}:1). Gap {m['gap']:g}px. Action radius {m['radius']:g}px. Reveal {m['motion']:g}ms with reduced motion fallback.",
        "Colour hypothesis — "
        + (
            "A vivid accent may draw attention to the main action."
            if max(bytes.fromhex(m["accent"][1:])) - min(bytes.fromhex(m["accent"][1:]))
            > 90
            else "Restrained chroma may leave more attention for content."
        )
        + " Test first-click accuracy with the intended audience.",
        "Computed families are CSS declarations. Font availability, exact glyphs, intent and emotional response are unverified. Screenshot colours are estimates.",
        "Check keyboard focus, 320px reflow, long labels, empty results and the main interaction before implementation.",
        "",
        "## Next iteration",
        clean(m["future"]),
        "",
        "## Preview model",
        "",
        "```json",
        json.dumps(m, ensure_ascii=False, indent=2).replace("<", "\\u003c"),
        "```",
        "",
    ]
    return "\n".join(lines)


def shape(i):
    return (
        '<svg viewBox="0 0 360 210" aria-hidden="true">'
        + "".join(
            f'<ellipse cx="{170+j*3}" cy="105" rx="{28+j*3}" ry="103" transform="rotate({j*7+i*33} 180 105)" fill="none" stroke="currentColor" stroke-width="1.5"/>'
            for j in range(25)
        )
        + "</svg>"
    )


SIGNATURE = '<!-- Generated by PinLens UI -->'

def render(md):
    model = json.loads(md.rsplit("\n```json\n", 1)[1].split("\n```")[0])
    m = {k: esc(str(v)) for k, v in model.items()}
    items = "".join(
        f'<details><summary>{shape(i)}<small>0{i+1} /</small> {esc(x)}</summary><p>{m["goal"]}</p></details>'
        for i, x in enumerate(model["items"])
    )
    fallback = (
        "serif"
        if m["family"].lower() in ("georgia", "times new roman", "serif")
        else "system-ui"
    )
    return f"""<!doctype html>{SIGNATURE}<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{m['name']} · Minimal preview</title>
<style>*{{box-sizing:border-box}}body{{--bg:{m['surface']};--fg:{m['ink']};--a:{m['accent']};--on:{m['on']};--g:{m['gap']}px;background:var(--bg);color:var(--fg);font:{m['body']}px/{m['leading']} system-ui;margin:auto;padding:0 6vw;max-width:1540px;overflow-wrap:anywhere}}
header,footer{{display:flex;align-items:center;justify-content:space-between;gap:1em;padding:22px 0;border-bottom:1px solid}}header b:before{{content:"";display:inline-block;width:16px;height:16px;margin-right:10px;background:var(--a);border:1px solid;border-radius:50%}}
small{{font:12px monospace;letter-spacing:.05em}}h1{{font: {m['weight']} {m['fluid']}/1.05 "{m['family']}",{fallback};letter-spacing:{m['tracking']}px;max-width:23ch;margin:0 0 28px;animation:enter {m['motion']}ms {m['easing']}}}
@keyframes enter{{from{{opacity:.2;transform:translateY(12px)}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}}}
.intro{{padding:clamp(36px,5vw,85px) 0}}a{{display:inline-block;background:var(--a);color:var(--on);border:1px solid var(--fg);text-decoration:none;padding:12px {m['inset']}px;border-radius:{m['radius']}px;font-weight:600}}
section{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--g);align-items:start}}summary{{cursor:pointer;font-weight:600;list-style:none}}summary:after{{content:' +'}}details[open] summary:after{{content:' −'}}svg{{display:block;width:100%;background:var(--a);color:var(--on);margin-bottom:12px;border-radius:{m['panel']}px}}details:nth-child(3n+2) svg{{background:var(--fg);color:var(--bg)}}details:nth-child(3n) svg{{background:var(--bg);color:var(--fg);border:1px solid}}
ellipse{{transition:rx {m['motion']}ms}}summary:hover ellipse,details[open] ellipse{{rx:61px}}:focus-visible{{outline:3px solid var(--fg);outline-offset:5px}}footer{{margin-top:54px;align-items:baseline;border-top:1px solid;border-bottom:none}}footer p{{max-width:60ch}}
.Workspace section{{display:block}}.Workspace details{{border-top:1px solid;padding:10px 0}}.Workspace svg{{display:inline-block;vertical-align:middle;width:90px;margin:0 20px 0 0}}
@media(min-width:720px){{.Landing main{{display:grid;grid-template-columns:1fr 1fr;gap:6vw;align-items:center;padding-top:3vw}}.Landing section{{grid-template-columns:1fr 1fr}}.Landing details:first-child{{grid-column:1/-1}}}}
@media(max-width:719px){{section{{grid-template-columns:1fr}}footer{{display:block}}header{{flex-wrap:wrap}}}}</style>
<body class="{m['layout']}"><header><b>{m['name']}</b><small>MINIMAL PREVIEW / 01</small></header><main><div class="intro"><h1>{m['goal']}</h1><a href="#items">{m['action']} ↓</a></div><section id="items" tabindex="-1">{items}</section></main><footer><b>What comes next</b><p>{m['future']}</p></footer></body></html>"""


def publish(folder, s):
    if folder.is_symlink():
        raise ValueError("Use a local project folder.")
    folder.mkdir(exist_ok=True, mode=0o700)
    md = folder / "design.md"
    html = folder / "preview.html"
    signature = SIGNATURE
    for f in (md, html):
        if f.is_symlink() or (
            f.exists() and signature not in f.read_text(encoding="utf8")[:100]
        ):
            raise ValueError(
                "Existing file is not a PinLens export. Pick a different board."
            )

    def write(f, text):
        with tempfile.NamedTemporaryFile(
            dir=folder, delete=False, mode="w", encoding="utf8"
        ) as tmp:
            tmp.write(text)
        try:
            os.replace(tmp.name, f)
        finally:
            Path(tmp.name).unlink(missing_ok=True)

    write(md, signature + "\n" + markdown(s))
    write(html, render(md.read_text(encoding="utf8")))
    return [str(md), str(html)]
