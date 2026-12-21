import os, tempfile, unittest, json, asyncio, threading
from unittest.mock import patch
from pathlib import Path
import httpx
import pinroom as r
import pinlens
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import sys


class Rooms(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(
            os.environ,
            PINLENS_UI_DIR=tmp.name,
            PINLENS_IMAGE_DIR=str(Path("docs").resolve()),
        )
        env.start()
        self.addCleanup(env.stop)
        self.base, self.key = r.start("case")["private_url"].split("/#")
        self.auth = {"Authorization": "Bearer " + self.key}
        self.c = httpx.Client(base_url=self.base, trust_env=False)
        self.addCleanup(self.c.close)
        self.addCleanup(self.stop)

    def stop(self):
        server, _ = r.SERVERS.pop((r.home(), "case"))
        server.shutdown()
        server.server_close()

    def test_pair_and_bounds(self):
        self.assertEqual(self.c.get("/state").status_code, 403)
        self.assertEqual(
            self.c.get(
                "/state", headers={**self.auth, "Host": "evil.example"}
            ).status_code,
            403,
        )
        link = self.c.get("/pair", headers=self.auth).json()["link"]
        auth = {"Authorization": "Bearer " + link.split("#")[1]}
        self.assertEqual(self.c.get("/state", headers=auth).status_code, 403)
        self.assertEqual(
            self.c.post("/signal", headers=auth, json={"op": "begin"}).status_code, 403
        )
        self.assertEqual(
            self.c.get("/observe-image", headers=self.auth).status_code, 403
        )
        sample = json.loads((r.HERE / "sample.json").read_text())[0]

        def send(**kw):
            return self.c.post("/capture", headers=auth, json={**sample, **kw})

        self.assertEqual(send(cookies="forbidden").status_code, 400)
        self.assertEqual(send(colors=["bad"]).status_code, 400)
        self.assertFalse(send().json()["duplicate"])
        self.assertTrue(send().json()["duplicate"])
        for n in range(5):
            self.assertEqual(send(width=n + 1).status_code, 200)
        self.assertEqual(send(width=60).status_code, 400)
        for i in range(46):
            r.update("case", "chat", {"text": str(i)})
        with r.transaction("case") as s:
            self.assertEqual(len(s["messages"]), 40)
            self.assertEqual(len(s["cards"]), 6)

    def test_publish(self):
        r.update("case", "sample", {"rev": 0})
        with r.transaction("case") as s:
            b = s["brief"]
            key = s["cards"][0]["id"]
        b["name"] = "</title><script>alert(1)</script>"
        r.update("case", "keep", dict(rev=3, id=key))
        with self.assertRaises(ValueError):
            r.update("case", "build", dict(rev=3, brief=b))
        md, page = map(Path, r.update("case", "build", dict(rev=4, brief=b))["files"])
        self.assertIn("Exclude · Forma", md.read_text())
        self.assertIn("--bg:#152b26", page.read_text())
        self.assertNotIn("<script>", page.read_text())
        self.assertEqual(len(list(md.parent.iterdir())), 2)
        r.update("case", "build", dict(rev=5, brief=b))
        self.assertEqual(len(list(md.parent.iterdir())), 2)
        with self.assertRaises(ValueError):
            r.start("../unsafe")

    def test_agent(self):
        async def check():
            params = StdioServerParameters(
                command=sys.executable, args=["-m", "pinlens"], env=dict(os.environ)
            )
            async with (
                stdio_client(params) as (reader, writer),
                ClientSession(reader, writer) as c,
            ):
                await c.initialize()

                async def call(tool, **kw):
                    result = await c.call_tool("ui_" + tool, dict(board="case", **kw))
                    self.assertFalse(result.isError, str(result.content)[:200])
                    return result.structuredContent

                await call("room")
                from test_live import image

                def send(**kw):
                    result = self.c.post("/signal", headers=self.auth, json=kw)
                    result.raise_for_status()
                    return result.json()

                async def read():
                    result = await c.call_tool(
                        "ui_live", dict(board="case", agent="A", include_frame=True)
                    )
                    self.assertFalse(result.isError)
                    return json.loads(result.content[0].text), result.content[1:]

                session = send(op="begin", mode="tab")["session"]
                self.assertEqual((await read())[0]["status"], "off")
                send(op="share", session=session, access="metrics")
                send(op="tick", session=session, jpeg=image())
                metrics, frames = await read()
                self.assertEqual(metrics["latest"]["kind"], "Opening")
                self.assertFalse(frames)
                send(op="share", session=session, access="frame")
                send(op="tick", session=session, jpeg=image("orange"), seconds=0.5)
                report, frames = await read()
                self.assertEqual(report["latest"]["kind"], "Scene change")
                self.assertEqual(frames[0].mimeType, "image/jpeg")
                send(op="stop", session=session)
                self.assertEqual((await read())[0]["status"], "off")
                card = await call(
                    "capture", agent="A", image="preview.png", title="Test"
                )
                data = await call("agent", agent="A")
                options = await call("compare", rev=data["rev"])
                pick = next(iter(options["options"]["accent"]))
                prediction = await call(
                    "compare", rev=data["rev"], picks={"accent": pick}
                )
                self.assertEqual(
                    prediction["proposed"]["accent"],
                    options["options"]["accent"][pick]["label"],
                )
                unchanged = await call("agent", agent="A")
                self.assertEqual(unchanged["rev"], data["rev"])
                self.assertFalse(unchanged["review"])
                task = asyncio.create_task(
                    call("agent", agent="A", after=data["cursor"], wait=3)
                )
                await asyncio.sleep(0.4)
                self.assertIn(
                    "A", self.c.get("/state", headers=self.auth).json()["online"]
                )
                r.update("case", "chat", dict(text="Use compact spacing"))
                response = await task
                self.assertEqual(response["messages"][-1]["role"], "user")
                await call("agent", agent="A", reply="Updating spacing")
                edited = await call(
                    "edit",
                    agent="A",
                    operation="note",
                    note="Compact spacing",
                    card_id=card["id"],
                    rev=data["rev"],
                )
                result = await call("build", rev=edited["rev"], brief=data["brief"])
                self.assertIn("Compact spacing", Path(result["files"][0]).read_text())

        asyncio.run(check())
