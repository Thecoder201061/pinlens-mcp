import json
import os
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from PIL import Image
import studio
from pinlens import check_contrast


class StudioTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, PINLENS_STUDIO_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)

    def test_claim_atomic(self):
        tasks = [studio.add("art","Lead","task",str(i)) for i in range(4)]
        with ThreadPoolExecutor(max_workers=8) as pool:
            result = list(pool.map(lambda i: studio.claim("art",str(i)), range(8)))
        self.assertEqual(sorted(x["id"] for x in result if "id" in x),tasks)
        self.assertEqual(len(studio.snapshot("art",4)["cards"]),4)
        self.assertEqual(studio.snapshot("other")["cards"],[])

    def test_no_unsafe_paths(self):
        with self.assertRaises(ValueError):
            studio.snapshot("../art")
        with self.assertRaises(ValueError):
            studio.add("art","Agent","idea","A",source="javascript:alert(1)")

    def test_live_http(self):
        server,url = studio.server("art")
        t=threading.Thread(target=server.serve_forever,daemon=True)
        t.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        root,token=url.split("#")
        with httpx.Client(base_url=root,trust_env=False) as client:
            self.assertIn("PinLens Studio",client.get("/").text)
            self.assertEqual(client.get("/feed/0").status_code,403)
            client.headers["Authorization"]="Bearer "+token
            self.assertEqual(client.get("/feed/0",headers={"Host":"bad.example"}).status_code,403)
            self.assertEqual(client.get("/feed/0").json()["cards"],[])
            studio.seed_demo("art",check_contrast)
            cards=client.get("/feed/0").json()["cards"]
            self.assertEqual(len(cards),6)
            self.assertTrue(cards[2]["meta"]["preferred"])
            self.assertEqual(len({c["meta"]["layout"] for c in cards[2:5]}),3)
            self.assertTrue(client.get("/image/1").content.startswith(b"\xff\xd8"))
            self.assertEqual(client.get("/image/3").status_code,404)
            self.assertEqual(len(client.get("/feed/5").json()["cards"]),1)
            with self.assertRaises(ValueError):
                studio.seed_demo("art",check_contrast)

    def test_concurrent_search_and_failure(self):
        barrier = threading.Barrier(2,timeout=4)
        def discover(query,provider,limit):
            barrier.wait()
            if query=="fail":
                raise ValueError("private detail")
            return dict(items=[dict(image="x",title="Example",source="https://example.org/print")],
                        providers={"nasa":"ok"})
        with patch("studio.discover",discover):
            r=studio.research("art",[studio.Lane(focus=q,query=q) for q in ["print","fail"]],
                              lambda _: (Image.new("RGB",(60,40)),60,40))
        self.assertEqual(len(r["results"][0]["cards"]),1)
        self.assertNotIn("private detail",json.dumps(r))
        self.assertIn("blocked",[c["kind"] for c in studio.snapshot("art")["cards"]])

    def test_directions_require_evidence(self):
        with self.assertRaises(ValueError):
            studio.directions("art","brief",[1,2],"clarity",check_contrast)
        self.assertEqual(studio.snapshot("art")["cards"],[])
