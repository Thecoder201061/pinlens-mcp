"""Exercise the real local page, AudioWorklet, file and synthetic tab flows in Chromium."""
from pathlib import Path
import os, sys, wave, struct, tempfile
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pinroom
from pinroom.live import observe

def wait_until(page, condition):
    for i in range(120):
        if page.evaluate("Boolean(" + condition + ")"):
            return
        page.wait_for_timeout(90)
    raise AssertionError(
        (condition, page.inner_text("#alert"), page.inner_text("#stats"))
    )


with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    os.environ["PINLENS_UI_DIR"] = tmp
    url = pinroom.start("lab")["private_url"]
    browser = pw.chromium.launch(
        executable_path=os.environ["CHROMIUM"], args=["--disable-gpu", "--no-sandbox"]
    )
    board = browser.new_page(viewport={"width": 1366, "height": 900})
    board.goto(url)
    with board.context.expect_page() as opened:
        board.click("#liveLab")
    page = opened.value
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_default_timeout(18000)
    page.wait_for_selector("#demo")
    page.click("#demo")
    wait_until(page, "summary && summary.samples>=2")
    assert observe("lab", "test", True)["status"] == "off"
    page.select_option("#scope", "metrics")
    wait_until(page, "!document.querySelector('#scope').disabled")
    assert not observe("lab", "test", True)["jpeg"]
    page.select_option("#scope", "frame")
    wait_until(page, "summary.cuts>0")
    report = observe("lab", "test", True)
    assert report["status"] == "frame" and report["jpeg"]
    assert report["summary"]["paired"] >= 1
    assert page.is_visible("#copyPrompt")
    page.click("#markNow")
    wait_until(page, "!automatic && selection!==null")
    page.fill("#note", "Compare the transition with sound off.")
    page.click("#pin")
    wait_until(
        page, "document.querySelector('#msg').textContent.includes('Added to canvas')"
    )
    page.click("#stop")
    page.wait_for_timeout(300)
    assert observe("lab", "test", True) == {"status": "off"}
    with pinroom.transaction("lab") as state:
        assert state["cards"][0]["study"]["source"] == "Demo"
        assert not state["cards"][0]["thumb"]
        values = dict(rev=state["rev"], brief=state["brief"])
    files = pinroom.update("lab", "build", values)["files"]
    assert "Compare the transition" in Path(files[0]).read_text(encoding="utf8")
    page.click("#clear")
    wait_until(page, "study===null")
    assert page.evaluate("events.length") == 0

    path = Path(tmp) / "local-test.wav"
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, 24000, 0, "NONE", "NONE"))
        f.writeframes((bytes(20000) + struct.pack("<h", 14000) * 2000) * 36)
    page.click("#file")
    page.set_input_files("#media", path)
    page.set_input_files(
        "#captions",
        dict(
            name="lesson.vtt",
            mimeType="text/vtt",
            buffer=b"WEBVTT\n\n00:00:00.000 --> 00:00:05.000\nPrivate subtitle horizontal padding and navigation",
        ),
    )
    page.click("#start")
    wait_until(page, "summary?.audio?.seconds>=1")
    audio = page.evaluate("summary")
    assert -12 < audio["audio"]["peak"] < -3 and "Layout" in audio["topics"], audio
    assert page.is_visible("#art")
    page.click("#pin")
    wait_until(
        page, "document.querySelector('#msg').textContent.includes('Audio note')"
    )
    page.click("#stop")
    wait_until(page, "!run")
    with page.expect_download() as d:
        page.click("#download")
    assert "Private subtitle" not in d.value.path().read_text(encoding="utf8")
    page.click("#clear")
    wait_until(page, "study===null")
    # A synthetic local canvas stream simulates the picker result. No browser or OS permission is granted.
    page.evaluate("""() => {
      window.surface='monitor'
      navigator.mediaDevices.getDisplayMedia=async options=>{
        window.constraints=options
        const canvas=document.createElement('canvas')
        canvas.width=320;canvas.height=200
        const context=canvas.getContext('2d')
        const s=canvas.captureStream(12)
        window.track=s.getVideoTracks()[0]
        track.getSettings=()=>({displaySurface:window.surface})
        let i=0;const id=setInterval(()=>{
          if(s.getVideoTracks()[0].readyState==='ended'){clearInterval(id);return}
          context.fillStyle=i++%20<10?'white':'navy'
          context.fillRect(0,0,320,200)
        },80)
        return s
      }
    }""")
    page.click("#tab")
    page.click("#start")
    wait_until(page, "window.track?.readyState==='ended'")
    assert "Choose one" in page.inner_text("#alert")
    page.evaluate("window.surface='browser'")
    page.click("#youtube")
    page.fill("#url", "https://youtu.be/abcdefghijk?t=2m2s&si=private")
    page.click("#start")
    wait_until(page, "summary?.samples>=2")
    assert page.evaluate("selection.citation").startswith(
        "https://www.youtube.com/watch?v=abcdefghijk&t=122s"
    )
    assert page.evaluate("constraints.systemAudio") == "exclude"
    assert "picture only" in page.inner_text("#alert")
    page.click("#stop")
    assert page.evaluate("track.readyState") == "ended"
    page.set_viewport_size(dict(width=390, height=844))
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors, errors
    browser.close()
    print(
        "Live browser checks passed. Demo, grants, revoke, pin, build, WAV, VTT, export, mocked picker, time offset, narrow layout."
    )
