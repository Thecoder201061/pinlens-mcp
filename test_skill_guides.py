"""Replay documented examples offline. Never execute code from Markdown."""
import asyncio
import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

import design_engine
import pinlens as p
import studio
import studio_review
import visual_debug
from playbooks import GUIDES


def blocks(body, language):
    return re.findall(r"```" + language + r"\n(.*?)\n```", body, re.S)


def cases(name):
    workshop = GUIDES[name].split("## Calibration workshop", 1)[1]
    for title, body in p.guide_sections(workshop).values():
        data = [json.loads(s) for s in blocks(body, "json")]
        if data:
            yield title, data


class Manuals(unittest.TestCase):
    def test_sections(self):
        guides = {f.parent.name: f.read_text(encoding="utf8")
                  for f in Path(__file__).with_name("skills").glob("*/SKILL.md")}
        self.assertEqual(set(guides), set(p.design_skill()["skills"]))
        for name, body in guides.items():
            self.assertTrue(body == p.design_skill(name)["instructions"], name)
            for code in blocks(body, "python"):
                compile(code, name, "exec")
            for data in blocks(body, "json"):
                json.loads(data)
            index = p.design_skill(name, "index")["sections"]
            self.assertTrue(index)
            for entry in index:
                section = p.design_skill(name, entry["id"])["instructions"]
                self.assertTrue(section.startswith("## " + entry["title"]))
                self.assertEqual(len(section.splitlines()), entry["lines"])
            self.assertNotIn("## Calibration workshop", p.design_skill(name,"core")["instructions"])

    def test_navigation(self):
        sample = "## A\n```python\n## Hidden\n```\n## A\n~~~\n## Hidden\n~~~"
        self.assertEqual(list(p.guide_sections(sample)), ["a", "a-2"])
        hits = p.design_skill(query="CONTRAST")
        self.assertGreater(hits["total"], 20)
        self.assertEqual(len(hits["matches"]), 20)
        self.assertTrue(p.design_skill("design-dna", query="event mobile")["matches"])
        for args in [dict(section="core"), dict(query="!"), dict(query="a"*161),
                     dict(name="design-dna",section="unknown"),
                     dict(name="design-dna",section="core",query="test")]:
            with self.assertRaises(ValueError):
                p.design_skill(**args)

    def test_contracts(self):
        tools = {t.name: set(t.inputSchema["properties"]) for t in asyncio.run(p.mcp.list_tools())}
        covered = set()
        for name, body in GUIDES.items():
            contract = p.guide_sections(body)["tool-contracts"][1]
            for part in contract.split("\n### ")[1:]:
                tool = part.splitlines()[0]
                fields = re.findall(r"^\| `(\w+)` \|", part, re.M)
                self.assertEqual(set(fields), tools[tool], (name, tool))
                covered.add(tool)
        self.assertEqual(covered, set(tools))


class Workshops(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env = patch.dict(os.environ, PINLENS_STUDIO_DIR=folder.name, PINLENS_IMAGE_DIR=folder.name)
        env.start()
        self.addCleanup(env.stop)
        for file, base, patches in [
            ("day", "#FFF8EC", [("#192725",(0,200,400,400)), ("#F4B547",(0,0,40,400))]),
            ("paper", "white", []), ("fog", "#DDDDDD", [("#EEEEEE",(0,200,400,400))]),
            ("spot", "white", [("#ED0000",(200,200,204,204))]),
        ]:
            im = Image.new("RGB", (400,400), base)
            for color, box in patches:
                im.paste(color, box)
            im.save(Path(folder.name) / (file + ".png"))

    def check_fields(self, actual, expected):
        self.assertEqual(json.loads(json.dumps({k: actual[k] for k in expected})), expected)

    def test_measurements(self):
        for name in ("design-dna", "type-direction"):
            for title, (args, expected) in cases(name):
                with self.subTest(title=title):
                    dna = p.extract_design_dna(**args)
                    plan = p.build_design_blueprint(dna)
                    if "heights" in expected:
                        plan["heights"] = [dict(role=r["role"], line_count=r["lines"],
                            box_height=r["size_px"][1], height_per_line_px=r["height_per_line_px"])
                            for r in dna["annotated"]["regions"]]
                        self.check_fields(plan, expected)
                    else:
                        self.check_fields(plan, expected["proposal"])
                        if "geometry" in expected:
                            annotated = dna["annotated"]
                            self.check_fields(annotated, expected["geometry"])
                            self.assertEqual([r["height_per_line_px"] for r in annotated["regions"]],
                                             expected["line_heights_px"])
                        else:
                            self.assertEqual(dna["palette"], expected["samples"])
                            self.assertEqual(dna["cells_quiet_to_busy"][0], expected["quietest"])
        for title, (args, expected) in cases("evidence-extraction"):
            facts = design_engine.study(**args, source="", load=p.load_rgb)["evidence"]
            facts["sizes"] = {r["label"]: r["size_px"] for r in facts["boxes"]}
            self.check_fields(facts, expected)

    def test_decisions(self):
        for title, (args, expected) in cases("palette-engineering"):
            self.check_fields(p.export_tokens(**args), expected)
        for title, (args, expected, board) in cases("board-curation"):
            self.assertEqual({s["goal"]:s["query"] for s in p.plan_search(**args)["searches"]}, expected)
        for title, (args, expected) in cases("visual-debugger"):
            self.check_fields(visual_debug.assess(args["baseline"], args["trial"]), expected)
        for title, (args, discussion) in cases("client-presentation"):
            studio_review.PageCopy.model_validate(args)

    def test_compilation(self):
        studio.seed_demo("atlas", p.check_contrast)
        ids = []
        for title, (args, expected) in cases("creative-reasoning"):
            result = studio_review.propose(**args)
            result["body_check"] = p.check_contrast(args["ink"], args["surface"])
            self.check_fields(result, expected)
            ids.append(result["id"])
        for target, (title, (args, expected)) in zip(ids, cases("design-compilation"), strict=True):
            self.assertEqual(target, args["target"])
            studio_review.decide("atlas", target, "approved", "Temporary fixture", 0)
            self.check_fields(design_engine.compile_design(**args)["spec"], expected)
