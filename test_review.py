import io
import json
import os
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

import httpx
from PIL import Image

import studio
import studio_review as review
from pinlens import check_contrast


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, PINLENS_STUDIO_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        studio.seed_demo("atlas", check_contrast)

    def test_concurrent_and_withdrawn(self):
        def vote(i):
            try:
                return review.decide("atlas", 3, "approved", str(i), 0)["id"]
            except FileExistsError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            votes = list(pool.map(vote, [1, 2]))
        self.assertEqual(votes.count(None), 1)
        key = next(v for v in votes if v)
        review.decide("atlas", 3, "withdrawn", "", key)
        self.assertNotIn("css", review.handoff("atlas", 3))
        with self.assertRaises(ValueError):
            review.archive("atlas", 3)

    def test_change_bounds(self):
        before = Image.new("RGB", (10, 10))
        new = before.copy()
        new.putpixel((0, 0), (15, 0, 0))
        self.assertIsNone(review.compare(before, new)["bounds"])
        new.putpixel((2, 4), (0, 16, 0))
        self.assertEqual(review.compare(before, new)["bounds"], (2, 4, 3, 5))
        self.assertEqual(review.compare(before, new)["changed_percent"], 1)

    def test_revisions(self):
        def attach(image, previous=0, direction=3):
            return review.revision("atlas", direction, "Layout", "Phone", "local.png",
                                   "Test", previous, lambda _: (image.copy(), *image.size))
        first = Image.new("RGB", (100, 100))
        old = attach(first)["id"]
        review.decide("atlas", old, "approved", "Layout only", 0)
        first.paste("white", (0, 0, 10, 100))
        new = attach(first, old)
        self.assertEqual(new["diff"]["changed_percent"], 10)
        self.assertNotIn("css", review.handoff("atlas", new["id"]))
        self.assertEqual(review.handoff("atlas", old)["direction"], 3)
        with self.assertRaises(ValueError):
            attach(first, old, 4)
        with self.assertRaises(ValueError):
            attach(first.resize((200,100)), old)

    def test_proposal(self):
        args = ("atlas", "Lead", "Festival", [1, 2], "Columns", "Date hierarchy", "Clipping", "Test at 320")
        with self.assertRaises(ValueError):
            review.propose(*args, "#FFFFFF", "#EEEEEE", "#AA0000")
        key = review.propose(*args, "#FFFFFF", "#222222", "#F1F1F1")["id"]
        review.decide("atlas", key, "approved", "OK", 0)
        report = review.handoff("atlas", key)
        self.assertIn("accent_on_surface", report["avoid_normal_text"])
        self.assertEqual(len(report["sources"]), 2)
        self.assertTrue(report["contrast"]["button"]["normal_text_AA"])

    def test_http_roundtrip(self):
        server, url = studio.server("atlas")
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        root, token = url.split("#")
        with httpx.Client(base_url=root, trust_env=False) as client:
            data = dict(target=3, expected=0, status="approved", note="Phone review")
            self.assertEqual(client.post("/review", json=data).status_code, 403)
            client.headers["Authorization"] = "Bearer "+token
            self.assertEqual(client.get("/export/3").status_code, 409)
            self.assertIn("PENDING",client.get("/present/3").text)
            self.assertEqual(client.get("/present/1").status_code,404)
            self.assertEqual(client.post("/review",json=dict(data,target=1)).status_code,400)
            self.assertEqual(client.post("/review",json=dict(data,status="changes_requested",note="")).status_code,400)
            key = client.post("/review",json=data).json()["id"]
            self.assertEqual(client.post("/review",json=data).status_code,409)
            with ZipFile(io.BytesIO(client.get("/export/3").content)) as z:
                self.assertEqual(set(z.namelist()),{"tokens.css","design.json","implementation.txt","client-review.html",
                                                    "prototype.html","components.css","design-system.json","debug.html"})
                self.assertEqual(json.loads(z.read("design.json"))["review"]["id"],key)
                self.assertIn(b"--surface",z.read("tokens.css"))
            self.assertEqual(client.get("/export/4").status_code,409)
            change = dict(data, expected=key, status="changes_requested", note="Move date")
            self.assertEqual(client.post("/review",json=change).status_code,200)
            self.assertEqual(client.get("/export/3").status_code,409)
