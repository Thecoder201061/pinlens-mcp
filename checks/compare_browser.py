"""Review, approve and reload a mixed design in a disposable local board."""

import os, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pinroom

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    os.environ["PINLENS_UI_DIR"] = tmp
    b = pw.chromium.launch(
        executable_path=os.environ["CHROMIUM"], args=["--no-sandbox", "--disable-gpu"]
    )
    t = b.new_page(viewport={"width": 1440, "height": 970})
    t.set_default_timeout(6500)
    t.on("pageerror", lambda e: print("Browser error", str(e)[:150]))
    t.on("console", lambda m: print(m.text[:150]) if m.type == "error" else None)
    t.goto(pinroom.start("lab")["private_url"])
    t.click("#sample")
    t.wait_for_selector("article")
    t.click("#compare")
    t.wait_for_selector("#pick-accent")

    def pick(role, idx):
        t.select_option("#pick-" + role, index=idx)
        t.wait_for_selector("#approve37:enabled")

    pick("surface", 6)
    pick("accent", 3)
    pick("type", 1)
    pick("motion", 2)
    t.fill(
        "#why37",
        "Keep the editorial headline and use a bright action on the dark surface.",
    )
    frame = t.frame_locator("#mock37")
    frame.locator("h1").wait_for()

    def bg():
        return frame.locator("body").evaluate(
            "el=>getComputedStyle(el).backgroundColor"
        )

    print(bg(), t.inner_text("#ratings37"), t.inner_text("#diff37"))
    assert bg() == "rgb(21, 43, 38)"
    if os.environ.get("PROOF"):
        t.screenshot(path=os.environ["PROOF"])
    t.click("#default37")
    frame.locator("h1").wait_for()
    assert bg() == "rgb(246, 244, 237)"
    assert t.is_disabled("#approve37")
    t.click("#mix37")
    t.click("#small37")
    assert t.locator("#mock37").evaluate("el=>el.offsetWidth") == 390
    t.click("#approve37")
    t.wait_for_selector("#view")
    root = Path(tmp) / "lab"
    assert len(list(root.iterdir())) == 2
    assert "--bg:#152b26" in (root / "preview.html").read_text()
    assert "editorial headline" in (root / "design.md").read_text()
    t.reload()
    t.wait_for_selector("article")
    t.set_viewport_size({"width": 390, "height": 844})
    t.click("#compare")
    t.wait_for_selector("#pick-surface")
    assert t.input_value("#pick-surface")
    assert t.locator("#comparePanel").evaluate("el=>el.scrollWidth<=el.clientWidth")
    t.click("#resetPicks")
    t.wait_for_selector("#approve37:enabled")
    t.click("#approve37")
    t.wait_for_selector("#comparePanel", state="hidden")
    assert "--bg:#f6f4ed" in (root / "preview.html").read_text()
    print("PASS compare / phone / approval / reload / reset")
    b.close()
