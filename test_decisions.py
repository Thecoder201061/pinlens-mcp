import os, tempfile, unittest, json
from pathlib import Path
from unittest.mock import patch
import pinroom as r
from pinroom.decisions import options
from pinroom.render import spec


class Decisions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, PINLENS_UI_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        r.update("test", "sample", dict(rev=0))
        self.base = self.load()
        self.a, self.b, self.c = [c["id"] for c in self.base["cards"]]
        self.picks = dict(
            surface=self.b + "/0",
            accent=self.a + "/2",
            type=self.a + "/css0",
            motion=self.c + "/css0",
        )

    def load(self):
        with r.transaction("test") as s:
            return r.compact(s)

    def run_review(self, op="compare", picks=None):
        return r.update(
            "test",
            op,
            dict(
                rev=self.base["rev"],
                brief=self.base["brief"],
                review=dict(
                    picks=self.picks if picks is None else picks,
                    reason="Check the button",
                ),
            ),
        )

    def test_preview_is_read_only(self):
        out = self.run_review()
        self.assertEqual(self.base, self.load())
        self.assertFalse((r.home() / "test").exists())
        self.assertIn("--bg:#152b26", out["html"])
        self.assertIn("--bg:#f6f4ed", out["original"])
        self.assertEqual(out["changes"]["motion"], [180, 240])
        self.assertGreaterEqual(out["proposed"]["bodyContrast"], 4.5)
        self.assertGreaterEqual(out["proposed"]["actionContrast"], 4.5)
        self.assertTrue(out["proposed"]["repairs"])

    def test_approve_and_rebuild(self):
        out = self.run_review()
        result = self.run_review("approve")
        md, page = map(Path, result["files"])
        self.assertIn(out["html"], page.read_text(encoding="utf8"))
        self.assertIn("Check the button", md.read_text(encoding="utf8"))
        self.assertEqual(self.load()["review"]["picks"], self.picks)
        with self.assertRaises(ValueError):
            self.run_review("approve", {})
        r.update("test", "build", dict(rev=result["rev"], brief=self.base["brief"]))
        self.assertIn(out["html"], page.read_text(encoding="utf8"))

    def test_exclude_invalidation(self):
        rev = self.run_review("approve")["rev"]
        r.update("test", "exclude", dict(id=self.b, rev=rev))
        s = self.load()
        self.assertNotIn("surface", s["review"]["picks"])
        self.assertEqual(spec(s)["motion"], 240)
        self.assertFalse(s["built"])
        self.assertEqual(s["review"]["reason"], "")
        r.update("test", "remove", dict(id=self.c, rev=s["rev"]))
        self.assertNotIn("motion", self.load()["review"]["picks"])

    def test_reject_arbitrary_input(self):
        for bad in [
            dict(surface="red"),
            dict(type=self.b + "/0"),
            dict(motion="100ms"),
            dict(invalid=self.a + "/0"),
        ]:
            with self.assertRaises(ValueError):
                self.run_review("approve", bad)
        self.assertEqual(self.load(), self.base)

    def test_caption_units(self):
        card = self.base["cards"][0]
        card["study"] = dict(
            candidates=[
                "duration 0.35s",
                "gap 24px",
                "radius 500px",
                "gap 8s",
                "padding 1rem",
            ]
        )
        candidates = options([card])
        self.assertEqual(candidates["motion"][self.a + "/cue0"]["patch"]["motion"], 350)
        self.assertEqual(candidates["gap"][self.a + "/cue1"]["patch"]["gap"], 24)
        self.assertFalse(candidates["radius"])
        self.assertFalse(candidates["inset"])
        self.assertEqual(len(candidates["gap"]), 1)
