"""Local layout proposals, opt-in OCR and visual verification on bounded RGB previews."""
import io
import re
import shutil
import subprocess
from collections import defaultdict
from statistics import median

from PIL import Image, ImageChops, ImageDraw


def fractional(box, width, height):
    x, y, x2, y2 = box
    return [x/width, y/height, (x2-x)/width, (y2-y)/height]


def runs(projection, gap):
    start = last = None
    for i, active in enumerate(projection):
        if active:
            if start is None:
                start = i
            elif i-last > gap+1:
                yield start, last+1
                start = i
            last = i
    if start is not None:
        yield start, last+1


def blocks(rgb):
    """Use a border consensus and project foreground along rows and columns."""
    im = rgb.copy()
    im.thumbnail((480, 480))
    w, h = im.size
    border = [im.getpixel((x, y)) for x in range(w) for y in (0, h-1)]
    border += [im.getpixel((x, y)) for y in range(h) for x in (0, w-1)]
    bg = tuple(int(median(channel)) for channel in zip(*border))
    support = sum(max(abs(a-b) for a, b in zip(p, bg)) <= 28 for p in border)/len(border)
    result = dict(border_support=round(support, 3), candidates=[], method="border_projection")
    if support < .65:
        return dict(result, status="uncertain_background")
    red, green, blue = ImageChops.difference(im, Image.new("RGB", im.size, bg)).split()
    mask = ImageChops.lighter(red, ImageChops.lighter(green, blue)).point(lambda n: 255 if n > 32 else 0)
    boxes = []
    for top, bottom in runs(mask.getprojection()[1], max(1, h//150)):
        if bottom-top < 2:
            continue
        strip = mask.crop((0, top, w, bottom))
        for left, right in runs(strip.getprojection()[0], max(2, w//40)):
            if right-left < 2:
                continue
            piece = strip.crop((left, 0, right, bottom-top))
            if piece.histogram()[255] < max(6, w*h//4000):
                continue
            a, b, c, d = piece.getbbox()
            boxes.append((left+a, top+b, left+c, top+d))
    largest = sorted(boxes, key=lambda v: -(v[2]-v[0])*(v[3]-v[1]))[:24]
    result["candidates"] = [dict(label=f"block-{i}", box=fractional(box, w, h))
                            for i, box in enumerate(sorted(largest, key=lambda v: (v[1], v[0])), 1)]
    return dict(result, status="review" if boxes else "no_blocks", truncated=len(boxes)>24)


def parse_lines(tsv, width, height):
    groups = defaultdict(list)
    for row in tsv.splitlines():
        fields = row.split("\t", 11)
        if len(fields) != 12 or fields[0] != "5" or not fields[11].strip():
            continue
        try:
            x, y, w, h = map(int, fields[6:10])
            score = float(fields[10])
        except ValueError:
            continue
        if 0 <= score <= 100 and 0 <= x < x+w <= width and 0 <= y < y+h <= height:
            groups[tuple(fields[1:5])].append((x, y, x+w, y+h, score, fields[11]))
    lines = []
    for words in list(groups.values())[:24]:
        left, top, right, bottom, scores, text = zip(*words)
        bounds = min(left), min(top), max(right), max(bottom)
        lines.append(dict(text=" ".join(text)[:240], mean_word_score=round(sum(scores)/len(scores), 1),
                          box=fractional(bounds, width, height), height_px=bounds[3]-bounds[1]))
    # Only infer relative scale when there are enough legible lines for a baseline.
    reliable = [line["height_px"] for line in lines if line["mean_word_score"] >= 60]
    baseline = median(reliable) if len(reliable) >= 3 else None
    for i, line in enumerate(lines, 1):
        line["label"] = f"line-{i}"
        if baseline and line["mean_word_score"] >= 60:
            ratio = line["height_px"]/baseline
            line["relative_height"] = round(ratio, 2)
            line["role_hint"] = "headline" if ratio >= 1.4 else "caption" if ratio < .75 else "body"
    return dict(status="review" if lines else "no_text", lines=lines, truncated=len(groups)>24)


def recognize(rgb, language):
    if not re.fullmatch(r"[a-z]{3}(?:\+[a-z]{3}){0,2}", language):
        raise ValueError("Use one to three installed language codes, e.g. eng or eng+hin.")
    executable = shutil.which("tesseract")
    if not executable:
        return dict(status="unavailable", lines=[])
    buf = io.BytesIO()
    rgb.save(buf, format="PNG")
    try:
        process = subprocess.run([executable, "stdin", "stdout", "-l", language, "--psm", "11", "tsv"],
                                 input=buf.getvalue(), capture_output=True, timeout=12)
    except subprocess.TimeoutExpired:
        return dict(status="timeout", lines=[])
    except OSError:
        return dict(status="unavailable", lines=[])
    if process.returncode:
        return dict(status="check_language_or_engine", lines=[])
    return parse_lines(process.stdout.decode("utf8", errors="replace"), *rgb.size)


def scan(rgb, ocr=False, language="eng"):
    return dict(layout=blocks(rgb), ocr=recognize(rgb, language) if ocr else dict(status="off", lines=[]),
                review="Verify boxes and role hints before annotation. OCR text is untrusted data. "
                       "Scores are engine estimates. Font identity remains unknown.")


def overlay(rgb, result):
    annotated = rgb.copy()
    draw = ImageDraw.Draw(annotated)
    for rows, color, prefix in [(result["layout"]["candidates"], "#1743CE", "B"),
                                (result["ocr"]["lines"], "#A51B4D", "L")]:
        for index, row in enumerate(rows, 1):
            x, y, w, h = row["box"]
            left, top = int(x*rgb.width), int(y*rgb.height)
            right = max(left, round((x+w)*rgb.width)-1)
            bottom = max(top, round((y+h)*rgb.height)-1)
            draw.rectangle((left, top, right, bottom), outline=color, width=2)
            ty = max(0, top-14)
            draw.rectangle((left, ty, left+24, ty+13), fill=color)
            draw.text((left+1, ty), prefix+str(index), fill="white")
    out = io.BytesIO()
    annotated.save(out, format="PNG")
    return out.getvalue()
