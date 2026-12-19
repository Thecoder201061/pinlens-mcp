"""Exercise the released server over stdio with public reference photos."""
import asyncio
import base64
import io
import json
from PIL import Image
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def run():
    server = StdioServerParameters(command="pinlens", args=[])
    async with stdio_client(server) as (r, w), ClientSession(r, w) as client:
        await client.initialize()
        for provider, query in [("nasa", "earth"), ("cleveland", "landscape")]:
            args = dict(provider=provider, query=query)
            search = await client.call_tool("search_references", {**args, "limit": 3})
            assert not search.isError and search.structuredContent["items"]
            board = await client.call_tool("build_moodboard", {**args, "count": 3})
            assert not board.isError
            info = json.loads(board.content[0].text)
            print(provider, "board size", info["shown"], "skipped", len(info["skipped"]))
            assert info["shown"] >= 2
            with Image.open(io.BytesIO(base64.b64decode(board.content[1].data))) as im:
                im.verify()
            urls = [x["image"] for x in info["credits"]]
            matches = await client.call_tool("rank_visual_matches", {"anchor":urls[0], "candidates":urls[1:]})
            assert not matches.isError and matches.structuredContent["ranked"]
            print(provider, "ranked", len(matches.structuredContent["ranked"]))


asyncio.run(run())
