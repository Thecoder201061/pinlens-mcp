import io
import subprocess
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw, ImageFont
from local_vision import blocks, overlay, parse_lines, recognize, scan
from design_dna import geometry


class LocalVision(unittest.TestCase):
    def setUp(self):
        self.im = Image.new("RGB", (200, 100), "white")
        self.im.paste("black", (10, 10, 70, 25))
        self.im.paste("blue", (90, 10, 190, 25))
        self.im.paste("green", (10, 60, 120, 90))

    def test_blocks_and_preview(self):
        with patch("local_vision.subprocess.run") as run:
            report = scan(self.im)
            run.assert_not_called()
        rows = report["layout"]["candidates"]
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["box"], [.05, .1, .3, .15])
        self.assertEqual(Image.open(io.BytesIO(overlay(self.im, report))).size, self.im.size)
        self.assertEqual(self.im.getpixel((10, 10)), (0, 0, 0))
        self.assertEqual(len(geometry([dict(r, role="image") for r in rows], 200, 100)["regions"]), 3)

    def test_abstain(self):
        self.assertEqual(blocks(Image.new("RGB", (1, 1)))["status"], "no_blocks")
        self.im.paste("black", (0, 0, 100, 100))
        self.assertEqual(blocks(self.im)["status"], "uncertain_background")

    def test_ocr_errors(self):
        with patch("local_vision.shutil.which", return_value=None):
            self.assertEqual(scan(self.im, True)["ocr"]["status"], "unavailable")
        with self.assertRaises(ValueError):
            recognize(self.im, "../eng")
        with patch("local_vision.shutil.which", return_value="tesseract"), patch(
                "local_vision.subprocess.run", side_effect=subprocess.TimeoutExpired("ocr", 12)):
            self.assertEqual(recognize(self.im, "eng")["status"], "timeout")

    def test_type_hints(self):
        rows = [f"5 1 1 1 {i} 1 5 {i*20} 25 {h} {score} Word".replace(" ", "\t")
                for i, (h, score) in enumerate([(18, 90), (10, 91), (10, 85), (7, 12)])]
        lines = parse_lines("\n".join(rows), 200, 100)["lines"]
        self.assertEqual(lines[0]["role_hint"], "headline")
        self.assertNotIn("role_hint", lines[3])

    def test_local_english_if_available(self):
        im = Image.new("RGB", (800, 500), "white")
        draw = ImageDraw.Draw(im)
        for y, size, label in [(20, 70, "FIELD NOTES"), (160, 32, "Studio workshop"),
                               (230, 32, "Saturday session")]:
            draw.text((40, y), label, fill="black", font=ImageFont.load_default(size=size))
        result = recognize(im, "eng")
        if result["status"] in ("unavailable", "check_language_or_engine"):
            self.skipTest("Local English OCR unavailable")
        self.assertIn("FIELD NOTES", [row["text"] for row in result["lines"]])
