"""Build a fictional client presentation without network access or a decision."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
from unittest.mock import patch

from PIL import Image, ImageDraw, ImageFont

from design_engine import model, presentation, study
from pinlens import check_contrast, load_rgb
from studio import seed_demo
from studio_review import propose


def sample():
    with TemporaryDirectory() as root, patch.dict(os.environ, PINLENS_STUDIO_DIR=root, PINLENS_IMAGE_DIR=root):
        seed_demo("festival",check_contrast)
        page = Image.new("RGB",(900,520),"#F5EAD4")
        pen = ImageDraw.Draw(page)
        boxes = []
        for role,label,size,y in [("headline","Print together",96,44),("body","Saturday morning",32,200)]:
            font = ImageFont.load_default(size=size)
            pen.text((68,y),label,fill="#133D35",font=font)
            x,t,r,b = pen.textbbox((68,y),label,font=font)
            boxes.append(dict(label=role,role=role,box=[x/900,t/520,(r-x)/900,(b-t)/520]))
        page.save(Path(root)/"poster.png")
        ref = study("festival","Studio","poster.png","Type study",
                    "The title and date start on the same vertical line. The title is much larger.",
                    "Keep the venue directly below the time, even when it wraps onto a second line.",
                    boxes,"",load_rgb)
        key = propose("festival","Studio","Ink in Orbit",[1,2,ref["id"]],
                      "A mobile programme for a Bengaluru print festival. Lead with the next session and keep its time and venue together.",
                      "The dark green carries the information. A single orange marker connects the featured session to the printmaking theme.",
                      "A long workshop name could push the time below the first screen.",
                      "At 320 pixels wide, can a visitor find the time and venue without scrolling sideways?",
                      "#F5EAD4","#133D35","#EC5934",
                      dict(headline="Make a city out of paper.",summary="A sample programme for a fictional festival in Bengaluru.",
                           action="Find the first workshop",section="Saturday · 10 am",
                           detail="Cut and fold · The Print Room, Bengaluru. Bring a sketchbook. Paper and ink are provided."))["id"]
        return presentation(model("festival",key))


if __name__ == "__main__":
    path=Path(mkdtemp(prefix="pinlens-client-"))/"Ink-in-Orbit.html"
    path.write_text(sample(),encoding="utf-8")
    print(path.as_uri())
