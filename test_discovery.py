import json
import unittest
from unittest.mock import patch
from PIL import Image
import pinlens as p
import discovery as d


def mock_source(url, params):
    if "clevelandart" in url:
        return {"data": [{"title":"Study", "share_license_status":"CC0", "url":"https://www.clevelandart.org/art/1",
                          "images":{"web":{"url":"https://openaccess-cdn.clevelandart.org/1/1_web.jpg"}}}]}
    if "nasa" in url:
        return {"collection":{"items":[{"data":[{"nasa_id":"123","title":"Orbit"}],
                    "links":[{"rel":"preview","href":"https://images-assets.nasa.gov/image/123/123~thumb.jpg"}]}]}}
    if "artic.edu" in url:
        return {"data": [{"id": 1, "image_id": "aa-bb", "title": "Print", "is_public_domain": True},
                         {"id": 2, "image_id": "aa-bc", "title": "Other", "is_public_domain": False}]}
    image = {"mime": "image/jpeg", "descriptionurl": "https://commons.wikimedia.org/wiki/File:X.jpg",
             "url": "https://upload.wikimedia.org/wikipedia/commons/a/a1/X.jpg",
             "extmetadata": {"Artist": {"value": "<b>Studio</b>"}}}
    return {"query": {"pages": [{"title": "File:X.jpg", "imageinfo": [image]}]}}


class Discovery(unittest.TestCase):
    @patch("discovery.fetch", mock_source)
    def test_credit(self):
        result = p.search_references("print")
        self.assertEqual([x["provider"] for x in result["items"]], ["cleveland", "nasa"])
        self.assertEqual(p.search_references("print", "commons")["items"][0]["creator"], "Studio")
        self.assertEqual(len(p.search_references("print", "artic")["items"]), 1)

    @patch("discovery.fetch", mock_source)
    def test_partial_board(self):
        with patch("pinlens.load_rgb", side_effect=[ValueError(), (Image.new("RGB",(80,80)),80,80)]):
            data, preview = p.build_moodboard("print")
        info = json.loads(data)
        self.assertEqual(info["shown"], 1)
        self.assertEqual(info["credits"][0]["provider"], "nasa")
        self.assertEqual(len(info["skipped"]), 1)
        self.assertTrue(preview.data)

    def test_rank(self):
        def fake(source):
            return Image.new("RGB", (80,80), source), 80,80
        with patch("pinlens.load_rgb", fake):
            result = p.rank_visual_matches("red", ["blue","red","red"])
        self.assertEqual(len(result["ranked"]), 2)
        self.assertEqual(result["ranked"][0]["similarity"], 1)
        self.assertEqual(result["ranked"][0]["source"], "red")

    def test_hosts(self):
        for url in ["https://upload.wikimedia.org.evil.com/wikipedia/commons/a/aa/X.jpg",
                    "https://www.artic.edu/iiif/2/../admin", "http://localhost"]:
            self.assertFalse(p.allowed(url))

    @patch("discovery.fetch", side_effect=ValueError())
    def test_empty(self, _):
        result = json.loads(p.build_moodboard("print")[0])
        self.assertEqual(result["shown"], 0)
        self.assertEqual(result["providers"]["nasa"], "unavailable")
