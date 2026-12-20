from playwright.sync_api import sync_playwright
from pathlib import Path
import os,json
import pinlens
os.environ['PINLENS_IMAGE_DIR']='/tmp'
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1280,'height':800})
    page.on('pageerror',lambda e: print('ERROR',e))
    page.goto(Path('docs/index.html').resolve().as_uri())
    page.locator('.art svg').screenshot(path='/tmp/orbit.png')
    data=json.loads(pinlens.inspect_reference('orbit.png',6)[0])
    data['cell']=pinlens.layout_map('orbit.png')['quiet_first'][0]
    print(data)
    Path('docs/sample.js').write_text('const sample='+json.dumps(data)+';\n')
    page.reload()
    assert page.evaluate('sample.palette.length > 0')
    page.screenshot(path='docs/preview.png')
    for i,name in enumerate(['Palette','Layout','Contrast']):
        page.get_by_text(name, exact=True).first.click()
        page.locator('.studio').screenshot(path='/tmp/tab%d.png'%i)
    page.get_by_role("button", name="Cleveland").click()
    assert "landscape prints" in page.locator("#example").inner_text()
    page.get_by_role("button", name="Both").click()
    assert "both NASA and Cleveland" in page.locator("#example").inner_text()
    for w in [320,390,768,960,1280]:
        page.set_viewport_size({'width':w,'height':800})
        print(w,page.evaluate("document.body.scrollWidth"))
        assert page.evaluate("document.body.scrollWidth")<=w
        assert page.locator('.cards a').count()==15
    browser.close()
from PIL import Image
frames = [Image.open(f"/tmp/tab{i}.png").convert("RGB") for i in range(3)]
frames[0].save("docs/demo.gif", append_images=frames[1:], save_all=True, duration=1800, loop=0)
