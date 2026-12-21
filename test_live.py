"""Offline tests using generated colours, digital silence and short transients."""

from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import tempfile, struct, wave, base64, io, json, os, time
from PIL import Image
from pinroom.signals import Observer, Sound, youtube_url, topics, candidates
from pinroom import transaction, update, home
from pinroom.live import Live, decode_image, route
from pinroom.wav import analyze
from pinroom.watch import follow


def image(col="navy", w=160):
    fp = io.BytesIO()
    Image.new("RGB", (w, 90), col).save(fp, "JPEG")
    return base64.b64encode(fp.getvalue()).decode()


quiet = bytes(6000)
hit = struct.pack("<h", 32767) * 240 + bytes(5520)
url = "https://youtu.be/abcdefghijk?si=private&t=123"


class Signals(TestCase):
    def test_caption_design_values(self):
        self.assertEqual(
            candidates(
                "Set padding to 12 pixels and font size: 1.25rem. Delay of 180 milliseconds."
            ),
            ["padding 12px", "font size 1.25rem", "delay 180ms"],
        )
        self.assertEqual(
            candidates("delay 400px, padding 3s, radius 5000px, address 56000"), []
        )
        study = Observer("file")
        study.sample(0.1, pcm=hit, caption="margin of 14px")
        row = study.sample(0.6, pcm=quiet, caption="margin of 22px")
        self.assertEqual(row["kind"], "Caption cue")
        self.assertIn("margin 22px", row["lesson"])
        self.assertNotIn("margin of", str(row))

    def test_clean_url(self):
        urls = (
            url,
            "https://youtube.com/shorts/abcdefghijk",
            "https://m.youtube.com/watch?v=abcdefghijk",
            "https://www.youtube.com/live/abcdefghijk?feature=share",
        )
        for link in urls:
            self.assertEqual(
                youtube_url(link), "https://www.youtube.com/watch?v=abcdefghijk"
            )
        for link in [
            "https://youtube.com@fake.com/watch?v=abcdefghijk",
            "http://youtu.be/abcdefghijk",
            "https://youtu.be/wrong",
            "https://youtube.com.evil/watch?v=abcdefghijk",
            "file:///tmp/",
        ]:
            with self.assertRaises(ValueError):
                youtube_url(link)
        self.assertEqual(
            topics("Look at रंग and fonts and the new sidebar."),
            ["Typography", "Colour", "Navigation"],
        )

    def test_meter(self):
        meter = Sound()
        self.assertEqual(meter.measure(quiet, 0.25)["rms"], -100)
        self.assertEqual(meter.measure(hit, 0.5)["attacks"], [0.25])
        self.assertEqual(meter.summary()["near_full_scale"], 240)
        self.assertEqual(meter.summary()["quiet_pct"], 96)
        self.assertEqual(meter.summary()["longest_quiet_s"], 0.25)
        self.assertEqual(meter.summary()["peak_at"], 0.25)
        self.assertEqual(meter.summary()["peak"], 0)
        for bad in (b"?", bytes(48002)):
            with self.assertRaises(ValueError):
                meter.measure(bad, 1)

    def test_file(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "clip.wav"
            with wave.open(str(path), "wb") as f:
                f.setparams((2, 2, 12000, 0, "NONE", "NONE"))
                f.writeframes(struct.pack("<hh", 0, -32768) * 6200)
            left, right = analyze(path)["channels"]
            self.assertEqual(left["quiet_pct"], 100)
            self.assertEqual(right["quiet_pct"], 0)
            self.assertEqual(right["near_full_scale"], 6200)
            with wave.open(str(path), "wb") as f:
                f.setparams((2, 1, 12000, 0, "NONE", "NONE"))
                f.writeframes(bytes(120))
            with self.assertRaises(ValueError):
                analyze(path)

    def test_learn_return(self):
        study = Observer("youtube", url)
        dark, light = [Image.new("RGB", (60, 40), x) for x in ("#101020", "#ffeeee")]
        rows = [
            study.sample(10 + i * 0.5, frame, hit if i == 2 else quiet)
            for i, frame in enumerate((dark, dark, light, light, dark, dark))
        ]
        self.assertEqual(rows[2]["kind"], "Scene change")
        self.assertEqual(rows[5]["kind"], "Possible return")
        self.assertEqual(rows[5]["return_to"], 10.5)
        self.assertEqual(
            rows[2]["citation"], "https://www.youtube.com/watch?v=abcdefghijk&t=11s"
        )
        summary = study.summary()
        self.assertEqual(summary["paired"], 1)
        self.assertEqual(summary["median_cut_gap"], 1)
        self.assertEqual(summary["returns"], 1)
        self.assertEqual(study.sample(70, light)["kind"], "Time jump")
        self.assertEqual(study.summary()["cuts"], 2)
        self.assertEqual(
            study.sample(71, light, caption="padding and alignment")["topics"],
            ["Layout"],
        )
        for i in range(150):
            study.sample(72 + i * 0.5, dark if i % 2 else light)
        self.assertEqual(len(study.moments), 32)
        self.assertLessEqual(len(study.spans), 64)
        self.assertLessEqual(len(study.memory.bank), 8)

    def test_reject_invalid(self):
        for bad in ("aW1hZ2U=", image(w=481)):
            with self.assertRaises(ValueError):
                decode_image(bad)
        s = Observer("tab")
        with self.assertRaises(ValueError):
            s.sample(0.1)
        with self.assertRaises(ValueError):
            s.sample(float("nan"), pcm=hit)
        with self.assertRaises(ValueError):
            Live("studio").apply(dict(op="begin", mode="youtube", url=""))

    def test_follow(self):
        item = dict(id=1, kind="Opening")
        enabled = dict(status="metrics", recent=[item])
        with (
            patch(
                "pinroom.watch.observe",
                side_effect=[enabled, enabled, {"status": "off"}],
            ),
            patch("pinroom.watch.time.sleep"),
        ):
            self.assertEqual(list(follow("studio")), [item])


class Grant(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, PINLENS_UI_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        with transaction("case"):
            pass
        self.live = Live("case")
        self.addCleanup(self.live.stop)
        self.id = self.live.apply(dict(op="begin", mode="youtube", url=url))["session"]

    def act(self, op, **kw):
        return self.live.apply(dict(op=op, session=self.id, **kw))

    def test_access(self):
        l = self.live
        with self.assertRaises(ValueError):
            l.apply(dict(op="begin"))
        with self.assertRaises(ValueError):
            l.apply(dict(op="tick", session="wrong", jpeg=image()))
        self.act("tick", jpeg=image())
        self.assertIsNone(l.inspect("", "agent", True))
        self.act("share", access="metrics")
        key = "Bearer " + l.key
        self.assertIsNone(l.inspect(key, "agent", True)["latest"])
        self.act("tick", jpeg=image(), seconds=0.5)
        self.assertEqual(self.act("mark")["kind"], "Marked")
        self.assertEqual(self.act("mark")["id"], 2)
        self.assertEqual(len(l.observer.moments), 2)
        self.assertIsNone(l.inspect(key, "agent", True)["jpeg"])
        self.act("share", access="frame")
        self.assertIsNone(l.inspect(key, "agent", True))
        second = "Bearer " + l.key
        self.assertIsNone(l.inspect(second, "agent", True)["jpeg"])
        self.act("tick", jpeg=image(), seconds=1)
        self.assertTrue(l.inspect(second, "agent", True)["jpeg"])
        self.assertIsNone(l.inspect(second, "agent", False)["jpeg"])
        self.act("stop")
        self.assertIsNone(l.inspect(second, "agent", True))
        self.assertIsNone(route("case", "read"))
        self.assertEqual(len(l.observer.memory.bank), 0)
        self.assertIsNone(l.frame)
        self.act("clear")
        with self.assertRaises(ValueError):
            self.act("pin", moment=1)

    def test_expire(self):
        self.act("share", access="frame")
        key = "Bearer " + self.live.key
        self.live.seen = time.monotonic() - 10
        self.assertIsNone(self.live.inspect(key, "agent", True))
        with self.assertRaises(ValueError):
            self.act("tick", jpeg=image())
        self.assertFalse(self.live.active)

    def test_evidence(self):
        text = "sensitive-text layout and contrast"
        im = image()
        raw = base64.b64encode(quiet + hit).decode()
        self.act("tick", jpeg=im, seconds=22, caption=text)
        self.act("tick", pcm=raw, seconds=22.5)
        self.act("stop")
        self.act("pin", moment=2, note="Check feedback.")
        first = self.act("pin", moment=1, note="Check focus.")
        self.assertFalse(first["duplicate"])
        self.assertTrue(self.act("pin", moment=1)["duplicate"])
        with transaction("case") as s:
            payload = dict(brief=s["brief"], rev=s["rev"])
        md, page = map(Path, update("case", "build", payload)["files"])
        body = md.read_text()
        self.assertIn("&t=22s", body)
        self.assertIn("Layout, Colour", body)
        self.assertIn("Check feedback.", body)
        self.assertIn("Check focus.", body)
        self.assertEqual(len(list(page.parent.iterdir())), 2)
        for secret in (im[:100], raw[-120:], "sensitive-text", "si=private"):
            self.assertNotIn(secret, body)
            self.assertNotIn(secret.encode(), (home() / "rooms.sqlite3").read_bytes())
