import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image

import pinlens as p


class Tests(unittest.TestCase):
    def test_plan(self):
        rows = p.plan_search("tea & coffee", "box", "Swiss")["searches"]
        self.assertEqual(len(rows), 7)
        self.assertIn("tea+%26+coffee", rows[0]["url"])

    def test_contrast(self):
        self.assertEqual(p.check_contrast("#FFFFFF", "#000000")["ratio"], 21)
        self.assertFalse(p.check_contrast("#777777", "#FFFFFF")["normal_text_AA"])
        self.assertTrue(p.check_contrast("#767676", "#FFFFFF")["normal_text_AA"])

    def test_hosts(self):
        for host in ["i.pinimg.com.evil.org", "i.pinimg.com@localhost", "localhost"]:
            self.assertFalse(p.allowed("https://" + host + "/x.jpg"))

    def test_escape(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, PINLENS_IMAGE_DIR=folder):
            (Path(folder) / "leak.png").symlink_to(Path(__file__).resolve())
            with self.assertRaises(ValueError):
                p.read_image("leak.png")

    @patch.dict(os.environ, PINTEREST_ACCESS_TOKEN="fixture")
    @patch("pinlens.httpx.get")
    def test_search(self, get):
        url = "https://i.pinimg.com/736x/test.jpg"
        get.return_value = httpx.Response(200, json={"items": [
            {"id": "123", "media": {"images": {"736x": {"url": url, "width": 736}}}}
        ], "bookmark": "next"})
        result = p.search_pins("layout", country="in")
        self.assertEqual(result["items"][0]["image"], url)
        self.assertEqual(get.call_args.kwargs["params"]["country_code"], "IN")
        self.assertTrue(get.call_args.args[0].endswith("/search/partner/pins"))
        p.search_pins("layout", "mine", bookmark=result["bookmark"])
        self.assertEqual(get.call_args.kwargs["params"]["bookmark"], "next")
        self.assertTrue(get.call_args.args[0].endswith("/search/pins"))
        for code in (401, 403, 429):
            get.return_value = httpx.Response(code)
            self.assertEqual(p.search_pins("x")["http"], code)


class Wire(unittest.IsolatedAsyncioTestCase):
    async def test_stdio(self):
        with tempfile.TemporaryDirectory() as folder:
            im = Image.new("RGB", (100, 100), "black")
            im.paste("white", (0, 0, 25, 100))
            im.save(Path(folder) / "sample.png")
            params = StdioServerParameters(command=sys.executable, args=["-m", "pinlens"],
                     env={"PINLENS_STUDIO_DIR": folder, "PINLENS_IMAGE_DIR": folder, "PINTEREST_ACCESS_TOKEN": ""})
            async with stdio_client(params) as (r, w), ClientSession(r, w) as client:
                await client.initialize()
                self.assertEqual(len((await client.list_tools()).tools), 28)
                async def read_guide(**args):
                    response = await client.call_tool("design_skill", args)
                    self.assertFalse(response.isError)
                    return response.structuredContent

                index = await read_guide(name="design-dna", section="index")
                slug = "mobile-event-heading"
                self.assertIn(slug, [s["id"] for s in index["sections"]])
                snippet = await read_guide(name="design-dna", section=slug)
                self.assertTrue(snippet["instructions"].startswith("## Mobile event heading"))
                core = await read_guide(name="design-dna", section="core")
                self.assertNotIn("## Calibration workshop", core["instructions"])
                matches = await read_guide(query="mobile event heading")
                self.assertIn(slug, [s["section"] for s in matches["matches"]])
                for agent in ("Layout","Colour"):
                    posted = await client.call_tool("studio_post", dict(board="atlas", agent=agent,
                        kind="reference", title="Test", image="sample.png"))
                    self.assertFalse(posted.isError)
                routes = await client.call_tool("studio_directions", dict(board="atlas",
                                                 brief="Poster", ids=[1,2]))
                self.assertEqual(len(routes.structuredContent["directions"]), 3)
                feed = await client.call_tool("studio_read", dict(board="atlas"))
                self.assertEqual(feed.structuredContent["cursor"], 5)
                concept = await client.call_tool("studio_propose", dict(board="atlas", agent="Lead",
                    title="Calendar", inputs=[1,2], layout="Two columns", rationale="Align dates",
                    risk="Wrapping", test="Check phone", surface="#ffffff", ink="#121212", accent="#443300"))
                route = concept.structuredContent["id"]
                rev = await client.call_tool("studio_revision", dict(board="atlas", direction=route,
                    agent="Web", title="Desktop", image="sample.png", note="Desktop render"))
                hand = await client.call_tool("studio_handoff", dict(board="atlas", target=rev.structuredContent["id"]))
                self.assertEqual(hand.structuredContent["review"]["status"], "pending")
                for tool,args in [
                    ("design_knowledge",dict(query="reflow")),
                    ("studio_extract",dict(board="atlas",agent="Lead",image="sample.png",title="Study",
                                           observation="Two rectangular fields",transfer="Use a left rail")),
                    ("compile_design_system",dict(board="atlas",target=route)),
                    ("audit_rendered_design",dict(board="atlas",target=route))]:
                    reply=await client.call_tool(tool,args)
                    self.assertFalse(reply.isError,tool)
                    if "target" in args:
                        self.assertEqual(reply.structuredContent["review"]["status"],"pending")
                auto = await client.call_tool("suggest_regions", {"source": "sample.png"})
                self.assertEqual(auto.content[1].type, "image")
                self.assertEqual(json.loads(auto.content[0].text)["ocr"]["status"], "off")
                dna = await client.call_tool("extract_design_dna", {"source": "sample.png", "regions": [{"label": "A", "role": "headline", "box": [0, 0, .5, .5]}]})
                self.assertFalse(dna.isError)
                plan_dna = await client.call_tool("build_design_blueprint", {"dna": dna.structuredContent})
                self.assertFalse(plan_dna.isError)
                self.assertIn("--display", plan_dna.structuredContent["css"])
                plan = await client.call_tool("plan_search", dict(subject="tea", format="box", style="ink"))
                self.assertFalse(plan.isError)
                search = await client.call_tool("search_pins", {"query": "tea"})
                self.assertEqual(search.structuredContent["status"], "link_only")
                result = await client.call_tool("inspect_reference", {"source": "sample.png"})
                self.assertFalse(result.isError, str(result.content[0])[:200])
                self.assertEqual(result.content[1].type, "image")
                self.assertEqual(json.loads(result.content[0].text)["palette"][0],
                                 {"hex": "#000000", "percent": 75})
                pair = await client.call_tool("check_contrast", dict(foreground="#000000", background="#FFFFFF"))
                self.assertEqual(pair.structuredContent["ratio"], 21)
                for name, args in [
                    ("design_skill", {"name": "type-direction"}),
                    ("layout_map", {"source": "sample.png"}),
                    ("get_pin", {"pin_id": "123"}),
                    ("compare_references", {"sources": ["sample.png", "sample.png"]}),
                    ("audit_palette", {"colors": ["#000000", "#ffffff"]}),
                    ("export_tokens", {"surface": "#ffffff", "ink": "#000000",
                                       "accent": "#000000", "on_accent": "#ffffff"}),
                ]:
                    response = await client.call_tool(name, args)
                    self.assertFalse(response.isError, name)
                prompt = await client.get_prompt("reference_brief", {"project": "Poster"})
                self.assertIn("Poster", prompt.messages[0].content.text)


class Studio(unittest.TestCase):
    def test_tools(self):
        self.assertEqual(len(p.design_skill()["skills"]), 15)
        for name in p.design_skill()["skills"]:
            self.assertIn("name: " + name, p.design_skill(name)["instructions"])
        self.assertEqual(len(p.audit_palette(["#ffffff", "#000000", "#ff0000"])["pairs"]), 3)
        with self.assertRaises(ValueError):
            p.export_tokens("#aaaaaa", "#111111", "red", "#aaaaaa")
        self.assertIn("button", p.export_tokens("#000000", "#ffffff", "#ffffff", "#eeeeee")["avoid_normal_text"])

    def test_map_and_contact(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, PINLENS_IMAGE_DIR=folder):
            im = Image.new("RGB", (120, 120), "black")
            im.paste("white", (0, 0, 20, 20))
            im.save(Path(folder) / "a.png")
            self.assertGreater(p.layout_map("a.png")["quiet_first"][-1]["variation"], 0)
            meta, sheet = p.compare_references(["a.png", "a.png"])
            self.assertEqual(json.loads(meta)["review_pairs"][0]["dhash_distance"], 0)
            self.assertTrue(sheet.data.startswith(b"\xff\xd8"))

    @patch.dict(os.environ, PINTEREST_ACCESS_TOKEN="")
    def test_pin_link(self):
        self.assertEqual(p.get_pin("12")["status"], "link_only")
        with self.assertRaises(ValueError):
            p.get_pin("../")

    def test_poster_accent_survives_antialiasing(self):
        from PIL import ImageDraw
        im = Image.new("RGB", (400, 500), "#F8EDCF")
        draw = ImageDraw.Draw(im)
        draw.ellipse((94, 148, 410, 464), "#EC4826")
        draw.ellipse((0, 187, 360, 547), "#20211C")
        draw.rectangle((0, 367, 360, 500), "#20211C")
        for r in range(82, 171, 11):
            draw.arc((180-r, 367-r, 180+r, 367+r), 180, 360, fill="#F8EDCF", width=6)
        draw.ellipse((116, 303, 244, 431), "#F1BB49")
        report = json.loads(p.describe(im, 400, 500, "test", 6)[0])
        values = [bytes.fromhex(c["hex"][1:]) for c in report["palette"]]
        self.assertTrue(any(r > 215 and g < 100 and b < 65 for r, g, b in values))
