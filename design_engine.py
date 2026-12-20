"""Local design guidance, reference evidence, and a responsive design compiler."""
import json
import re
from html import escape

from design_dna import Region, extract
from studio import database, add
from studio_review import card, handoff, last_review

WAI = "https://www.w3.org/WAI/WCAG22/Understanding/"
# Each entry gives a trigger, a concrete design intervention, a test and a boundary.
RULES = {
    "hierarchy": ("Reading order and emphasis", "heading title focal point priority scale attention",
        "Give one element the strongest scale or isolation. Keep the next action nearby.",
        "At thumbnail size identify the subject and next action without zooming.",
        "Visual prominence predicts an order. Ask viewers to verify it.", ""),
    "proximity": ("Grouping and rhythm", "spacing grid gutters margins proximity alignment gestalt",
        "Group related labels and values using a smaller internal gap than the gap between records.",
        "Remove dividers. Check whether dates still pair with the correct event.",
        "Optical adjustment may matter more than equal pixel distances.", ""),
    "typography": ("Type and language", "font weight tracking leading kerning script type typography",
        "Test the intended script and actual copy before choosing widths, weight and line height.",
        "Check long names, marks, numerals, fallback fonts and 200% zoom.",
        "Visible glyph height alone cannot establish font size or identity.", ""),
    "colour": ("Colour association", "colour color emotion mood psychology brand audience culture",
        "Separate hue from luminance. Compare the same layout with a neutral accent.",
        "Ask the intended audience what action they expect and what feels out of place.",
        "Emotion depends on context. Never label a palette universally premium or trustworthy.", ""),
    "contrast": ("Readable text", "contrast text accessibility legibility color colour",
        "Choose a solid backing and aim for 4.5:1 for normal text. Check large text separately at 3:1.",
        "Inspect the lowest-contrast area behind each label in each interactive state.",
        "Check actual rendered layers. Gradients and photos need manual sampling.", WAI+"contrast-minimum.html"),
    "meaning": ("Redundant cues", "color colour status error success accessible",
        "Pair colour with an explicit label, symbol or pattern.",
        "Can you distinguish every state in monochrome?",
        "Conventional colour associations differ by audience.", WAI+"use-of-color.html"),
    "reflow": ("Responsive layout", "mobile viewport clipping overflow wrapping reflow breakpoint",
        "Stack before content collides. Let flexible children shrink and long strings wrap.",
        "Check a 320 CSS pixel viewport and the first width at which wrapping changes.",
        "Some diagrams and tables inherently require two dimensions.", WAI+"reflow.html"),
    "target": ("Pointer targets", "tap button action touch controls size interactive",
        "Use comfortable padding around small controls and separate adjacent actions.",
        "Review hit areas below 24 by 24 CSS pixels and inspect their spacing.",
        "Spacing, inline and other exceptions need manual review.", WAI+"target-size-minimum.html"),
    "image": ("Image purpose", "photo alternative alt image illustration crop photography",
        "Describe the information or action of a meaningful image. Use empty alt for decoration.",
        "Hide images and check whether the task remains understandable.",
        "The same photo may be informative in one context and decorative in another.",
        "https://www.w3.org/WAI/tutorials/images/decision-tree/"),
    "material": ("Lighting and surface", "light grain material texture shadow reflection depth crop",
        "Locate the lightest edge and cast shadow. Test one light direction on a new subject.",
        "Compare flat and textured versions at final size, especially under text.",
        "Compression artifacts can look like grain. A single image cannot identify the exact light source.", ""),
    "composition": ("Balance and negative space", "asymmetric symmetry balance whitespace crop composition",
        "Counter a heavy image with a small isolated label. Preserve the subject's facing space.",
        "Replace the photo with its silhouette and inspect the resulting balance.",
        "A quiet region can be visually meaningful. Check it before placing text.", ""),
    "motion": ("Purposeful movement", "animation transition motion reduced interaction",
        "Use motion to clarify what changed. Keep content reachable without movement.",
        "Repeat the flow with reduced motion enabled and with a keyboard.",
        "A still reference gives no evidence about timing.", ""),
}


def knowledge(query):
    words = set(re.findall(r"[a-z0-9]+", query.lower()))
    ranked = []
    for key,(title, tags, action, test, limit, url) in RULES.items():
        score = len(words & set((key+" "+title.lower()+" "+tags).split()))
        if score or not query.strip():
            ranked.append(dict(id=key, title=title, action=action, test=test, boundary=limit,
                               source=url or "PinLens design heuristic", matches=score))
    return {"rules":sorted(ranked,key=lambda r:-r["matches"]), "topics":list(RULES)}


def study(board, agent, image, title, observation, transfer, regions, source, load):
    if not all(1 <= len(x.strip()) <= 450 for x in [observation,transfer]):
        raise ValueError("State an observation and proposed change in 1–450 characters each.")
    rgb,w,h = load(image)
    dna = extract(rgb,w,h,regions or [],6)
    geometry = dna["annotated"]
    facts = dict(original_px=[w,h], sample_px=dna["sample_px"], samples=dna["palette"],
                 boxes=geometry["regions"], guides=geometry["aligned_within_one_percent"][:12],
                 gaps=geometry["pair_gaps"][:12], observation=observation, transfer=transfer)
    key = add(board,agent,"reference",title,observation+"\n"+transfer,source,{"study":facts},rgb)
    return dict(id=key, evidence=facts, limits=dna["limits"])


def model(board,target):
    from pinlens import check_contrast, export_tokens
    with database(board) as db:
        db.execute("BEGIN")
        item = card(db,target,("direction","revision"))
        route = item if item["kind"]=="direction" else card(db,item["meta"]["direction"],("direction",))
        meta = route["meta"]
        decision = last_review(db,target)
        evidence = []
        for key in meta["inputs"]:
            row = card(db,key,("reference","idea","critique","revision","task","blocked","progress","done"))
            m = row["meta"]
            facts = m.get("study",{})
            evidence.append(dict(id=key, samples=facts.get("samples",m.get("palette",[])),
                observation=facts.get("observation",""), transfer=facts.get("transfer",""),
                guides=facts.get("guides",[]), boxes=facts.get("boxes",[]),
                dimensions=facts.get("original_px",[])))
    on = max(("#000000","#FFFFFF"),key=lambda c:check_contrast(c,meta["accent"])["ratio"])
    tokens = export_tokens(meta["surface"],meta["ink"],meta["accent"],on)
    return dict(copy=meta.get("copy",{}),target=target,title=route["title"],layout=meta["layout"],reason=meta["cue"],
                risk=meta["risk"],test=meta["test"],mode=meta.get("goal","custom"),
                revision=item["kind"]=="revision",status=decision["status"],evidence=evidence,**tokens)


def scale(data):
    """Use a single annotated reference for the ratio. Never mix screenshot scales."""
    for ref in data["evidence"]:
        heights = {}
        for box in ref["boxes"]:
            role = box["role"]
            if role in ("headline","body"):
                heights[role] = max(heights.get(role,0), box["box"][3]/box["lines"])
        if heights.get("body") and heights.get("headline"):
            ratio = heights["headline"]/heights["body"]
            return round(min(5,max(1.5,ratio)),2), ref["id"]
    return 3, None


def swatches(samples):
    return "".join(f'<div class="chip"><i style="background:{s["hex"]}"></i>'
                   f'<code>{s["hex"]}</code> {s["percent"]:.1f}%</div>' for s in samples)


BASE = """
*{box-sizing:border-box}body{margin:0;background:var(--surface);color:var(--ink);font:1rem/1.55 system-ui,sans-serif;overflow-wrap:anywhere}
main{max-width:76rem;margin:auto;padding:clamp(1rem,5vw,5rem)}
h1,h2,h3,p{margin:0}h1{font:normal var(--display)/1.03 Georgia,serif;letter-spacing:-.035em}
h2{font:normal 2rem/1.15 Georgia,serif}p{max-width:62ch}small{font:600 .8rem/1.5 monospace;letter-spacing:.09em}
header,section,footer{border-top:1px solid;padding:1.5rem 0;display:grid;gap:var(--gap)}
header{display:flex;justify-content:space-between;flex-wrap:wrap}
.grid{display:grid;gap:var(--gap);grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr))}
article{display:grid;gap:.8rem;align-content:start;min-width:0}
a{display:inline-block;background:var(--accent);color:var(--on-accent);font-weight:bold;
padding:.85rem 1.2rem;border:2px solid var(--ink);justify-self:start}
a:focus-visible{outline:3px solid var(--ink);outline-offset:4px}
.chips{display:flex;flex-wrap:wrap;gap:12px}.chip{font: .83rem/1.6 monospace;flex:1 1 120px}
i{display:block;height:3rem;border:1px solid var(--ink);border-radius:5px}
.motif{min-height:10rem;background:radial-gradient(circle at 68% 50%,var(--accent) 0 26%,transparent 26.5%),
repeating-linear-gradient(125deg,var(--ink) 0 2px,transparent 2px 14px)}
@media(min-width:48rem){.pair{grid-template-columns:minmax(0,3fr) minmax(0,2fr);align-items:center}
.impact .motif{min-height:22rem}.clarity .motif{min-height:6rem}.discovery .motif{background-size:33.33% 100%}}
@media print{article,section{break-inside:avoid}*{print-color-adjust:exact}}
"""


def stylesheet(data):
    cap,_ = scale(data)
    return data["css"]+"\n:root{--gap:clamp(1rem,3vw,2.5rem);--display:clamp(1.5rem,1rem + 5vw,"+str(cap)+"rem)}\n"+BASE


def page(data, content, css):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>'+escape(data["title"])+' · PinLens</title><style>'+css+
            '</style></head><body class="'+data["mode"]+'"><main>'+content+'</main></body></html>')


def presentation(data):
    # Explicit allowlist. Exclude source paths, screenshots, private notes, raw OCR and reviewer names.
    e = escape
    studies = []
    for ref in data["evidence"]:
        f = f'<article><small>STUDY {ref["id"]:02}</small>'
        if ref["samples"]:
            f += '<div class="chips">'+swatches(ref["samples"])+'</div>'
        if ref["dimensions"]:
            w,h = ref["dimensions"]
            f += f'<p>{w} × {h} px · {len(ref["boxes"])} marked regions</p>'
            if ref["boxes"]:
                f += f'<svg role="img" aria-label="Annotated layout" width="100%" height="165" viewBox="0 0 {w} {h}">'
                f += '<rect width="100%" height="100%" fill="none" stroke="currentColor"/>'
                for b in ref["boxes"]:
                    x,y,bw,bh=b["box"]
                    f += (f'<rect x="{x*w}" y="{y*h}" width="{bw*w}" height="{bh*h}" '
                          'fill="var(--accent)" fill-opacity=".25" stroke="currentColor" vector-effect="non-scaling-stroke"/>')
                f += '</svg>'
            for b in ref['boxes'][:4]:
                x,y,bw,bh=b['box']
                f += f'<p>{e(b["role"].capitalize())} · {bw:.0%} of width, {bh:.0%} of height · left edge {x:.0%}</p>'
            f += '<strong>What we noticed</strong><p>'+e(ref["observation"])+'</p>'
            f += '<strong>What we would change</strong><p>'+e(ref["transfer"])+'</p>'
        elif not ref["samples"]:
            f += '<p>Supporting discussion. No image measurements available.</p>'
        studies.append(f+'</article>')
    cap,src = scale(data)
    basis = f'Based on marked text in study {src}.' if src else 'Starting value for review. No comparable text regions were supplied.'
    roles = ''.join(f'<div class="chip"><i style="background:{color}"></i>{role} · {color}</div>'
                    for role,color in data["tokens"].items())
    warning = ("Use the accent for emphasis only. Keep small text in ink." if
               "accent_on_surface" in data["avoid_normal_text"] else "The accent also passes our normal text contrast check on the surface.")
    label = "Revision" if data["revision"] else "Direction"
    preview_note = "Review the actual screenshot on the original board. This report illustrates the direction." if data["revision"] else "The graphic above is a new colour study."
    preview = ""
    if data["copy"]:
        c = data["copy"]
        preview = f"""<section><small>IN CONTEXT / PROPOSED COPY</small>
        <h2 style="font-size:var(--display)">{e(c['headline'])}</h2><p>{e(c['summary'])}</p>
        <a href="#details">{e(c['action'])}</a><article id="details"><h3>{e(c['section'])}</h3><p>{e(c['detail'])}</p></article></section>"""
    return page(data, f"""<header><small>PINLENS / DESIGN REVIEW</small><small>{label.upper()} {data['target']} · {data['status'].upper().replace('_',' ')}</small></header>
<section class="pair"><article><h1>{e(data['title'])}</h1><p>{e(data['layout'])}</p></article><div class="motif" aria-hidden="true"></div></section>
<section><small>01 / EVIDENCE</small><h2>What informed the design</h2>
<p>Colour shares are estimates from previews. Outlines show selected regions. {preview_note}</p>
<div class="grid">{''.join(studies)}</div></section>
<section><small>02 / PROPOSAL</small><h2>Colour and type in use</h2><div class="chips">{roles}</div>
<p>Text contrast {data['contrast']['body']['ratio']:.2f}:1 · Button text {data['contrast']['button']['ratio']:.2f}:1. {warning}</p>
<p>Proposed headline limit {cap}× body size. {basis}</p><p>{e(data['reason'])}</p></section>
{preview}<section class="grid"><article><small>03 / TRADE-OFF</small><h2>What might go wrong</h2><p>{e(data['risk'])}</p></article>
<article><small>04 / VALIDATION</small><h2>What to test</h2><p>{e(data['test'])}</p></article></section>
<footer><h2>Is this the right direction?</h2><p>Review {label.lower()} #{data['target']} in Studio. Approve it or describe one change and the result you want. This document is a static snapshot.</p></footer>""", stylesheet(data))


def compile_design(board,target):
    data=model(board,target)
    decision=handoff(board,target)
    if decision["review"]["status"]!="approved":
        return dict(review=decision["review"],target=target)
    cap,src=scale(data)
    mode=data["mode"]
    columns="pair" if mode in ("impact","custom") else ""
    order = '<div class="motif" aria-hidden="true"></div>'
    copy = data["copy"] or dict(headline=data["title"],summary=data["layout"],action="Review the design",
                                section="What to check",detail=data["test"])
    c={k:escape(value) for k,value in copy.items()}
    body=f"""<header><small>{escape(data['title'])}</small><small>01</small></header>
<section class="{columns}"><article><h1>{c['headline']}</h1><p>{c['summary']}</p>
<a href="#next">{c['action']}</a></article>{order}</section>
<section id="next" tabindex="-1"><h2>{c['section']}</h2><p>{c['detail']}</p></section>"""
    css=stylesheet(data)
    topics = ["reflow","contrast","typography",{"impact":"composition","discovery":"proximity"}.get(mode,"hierarchy")]
    checks = [dict(id=topic, test=RULES[topic][3], limitation=RULES[topic][4]) for topic in topics]
    return dict(review=decision["review"],target=target,
                spec=dict(version=1,copy=copy,mode=mode,colors=data["tokens"],headline_cap_rem=cap,
                          typography_source=src,components=["header","hero","action","review"],
                          acceptance=decision["checks"],layout=data["layout"],guidance=checks),
                css=css,html=page(data,body,css))


def register(mcp,load):
    @mcp.tool()
    def design_knowledge(query: str="") -> dict[str,object]:
        """Search a local guide to design decisions, tests and limitations. Empty query lists all rules."""
        return knowledge(query)

    @mcp.tool()
    def studio_extract(board:str,agent:str,image:str,title:str,observation:str,transfer:str,
                       regions:list[Region]|None=None,source:str="") -> dict[str,object]:
        """Measure a reference and publish evidence. Observation and transfer text appear in client presentations."""
        return study(board,agent,image,title,observation,transfer,regions,source,load)

    @mcp.tool()
    def compile_design_system(board:str,target:int) -> dict[str,object]:
        """Compile an approved Studio target into a responsive HTML starter, CSS and design spec."""
        return compile_design(board,target)
