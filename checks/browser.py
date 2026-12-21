from playwright.sync_api import sync_playwright
from pathlib import Path
import httpx, os, tempfile, json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pinroom
from urllib.parse import urlsplit

with tempfile.TemporaryDirectory() as temp, sync_playwright() as p:
    os.environ["PINLENS_UI_DIR"] = temp
    url = pinroom.start("chrome")["private_url"]
    b = p.chromium.launch(
        executable_path=os.environ["CHROMIUM"], args=["--no-sandbox", "--disable-gpu"]
    )
    t = b.new_page(viewport={"width": 1366, "height": 824})
    t.on("pageerror", lambda e: print(e))
    t.set_default_timeout(5000)
    t.goto(url)
    t.wait_for_selector("text=Waiting for an agent")
    t.click("#connect")
    previous=t.input_value("#pairlink")
    t.click("#rotate")
    t.wait_for_function("old=>document.querySelector(\"#pairlink\").value!==old",arg=previous)
    assert httpx.post(previous.split("/#")[0]+"/capture",headers={"Authorization":"Bearer "+previous.split("/#")[1]},json={},trust_env=False).status_code==403
    pair = t.input_value("#pairlink")
    t.click("#close")
    sample = b.new_page()
    sample.route(
        "https://ui.example/",
        lambda route: route.fulfill(
            content_type="text/html",
            body="""<style>body{background:#f9f9ed;color:#16251f}h1{font:500 65px/72px Georgia}button{font:600 18px Arial;background:#fe5a36;color:white;padding:10px 22px;border-radius:30px;transition:color .2s}</style><h1>Private example</h1><p>Unshared personal copy</p><button>Do something</button><input type=password value=secret>""",
        ),
    )
    sample.goto("https://ui.example/")
    js = Path("pinroom/extension/popup.js").read_text()
    result = sample.evaluate("()=>{" + js.split("const $")[0] + ";return sample()}")
    print(result)
    assert result["styles"][0]["size"] == 65 and result["styles"][1]["radius"] == 30
    assert "secret" not in str(result) and "personal" not in str(result)
    base, auth = pair.split("/#")
    response = httpx.post(
        base + "/capture",
        headers={"Authorization": "Bearer " + auth},
        json=result,
        trust_env=False,
    )
    assert response.status_code == 200, response.text
    t.wait_for_selector("article")
    t.locator(".aa").click()
    t.wait_for_selector("text=Viewport map")
    t.fill("#details textarea", "Use the curved action and generous heading.")
    t.get_by_text("Save note").click()
    t.wait_for_selector("text=Board updated")
    t.locator(".card button").click()
    t.wait_for_selector("text=Excluded")
    t.locator(".card button").click()
    t.wait_for_selector("text=✓ Keep")
    t.click("#build")
    t.click("#brief button")
    t.wait_for_selector("#view")
    assert "65px" in Path(temp, "chrome", "design.md").read_text()
    with t.expect_popup() as popup:
        t.click("#view")
    preview = popup.value
    preview.wait_for_selector("h1")
    assert preview.locator("h1").evaluate("e=>getComputedStyle(e).fontSize") == "65px"
    print(
        "PASS",
        [(f.name, f.stat().st_size) for f in Path(temp).rglob("*") if f.is_file()],
    )
    b.close()
