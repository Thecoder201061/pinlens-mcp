import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from design_dna import extract
from examples.build_design import build
from pinlens import build_design_blueprint as plan


class DesignDNA(unittest.TestCase):
    def test_measurements(self):
        frame = Image.new("RGB", (100, 100), "#F8EDCF")
        frame.paste("#F1BB49", (0, 0, 1, 1))
        boxes = [dict(role="headline", label="A", box=[.08, .1, .7, .4], lines=2),
                 dict(role="body", label="B", box=[.08, .6, .6, .05])]
        dna = extract(frame, 1000, 1000, boxes, 6)
        self.assertEqual(dna["palette"][1], dict(hex="#F1BB49", percent=.01))
        self.assertIn(["A", "B", "left"], dna["annotated"]["aligned_within_one_percent"])
        self.assertEqual(dna["annotated"]["pair_gaps"][0]["pixels"], 100)
        result = plan(dna)
        self.assertEqual((result["display_rem"], result["gutter_vw"]), (4, 8))
        self.assertIn("#000000", result["added_colors"])

    def test_monochrome_and_bad_override(self):
        dna = extract(Image.new("RGB", (1, 1), "#747474"), 1, 1, [], 2)
        result = plan(dna, accent="#747474")
        self.assertTrue(result["needs_control_outline"])
        self.assertIsNone(result["type_ratio_observed"])
        self.assertEqual(result["avoid_normal_text"], ["accent_on_surface"])
        with self.assertRaises(ValueError):
            plan(dna, surface="#000000;}body{")

    def test_bad_inputs(self):
        frame = Image.new("RGB", (5, 5))
        good = dict(label="A", role="image", box=[0, 0, 1, 1])
        for boxes in [[good, good], [dict(good, box=[0, .9, 1, .2])],
                      [dict(good, lines=0)], [dict(good, box=[0, 0, float("nan"), 1])]]:
            with self.assertRaises(ValueError):
                extract(frame, 5, 5, boxes, 3)
        with self.assertRaises(ValueError):
            plan({})

    def test_page(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            build(root)
            blueprint = json.loads((root / "blueprint.json").read_text())
            self.assertIn(blueprint["css"], (root / "index.html").read_text(encoding="utf-8"))
            for role in ("body", "button"):
                self.assertTrue(blueprint["contrast"][role]["normal_text_AA"])
