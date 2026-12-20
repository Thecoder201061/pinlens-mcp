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
        for i in (1, 2, 0):
            page.locator('.study-switch button').nth(i).click()
            assert page.locator('#compare').get_attribute('data-study') == str(i)
            assert page.evaluate('document.body.scrollWidth') <= w
    for ink in ('#EC4826','#20211C'):
        ratio = pinlens.check_contrast(ink,'#F8EDCF')['ratio']
        assert f"{ratio:.2f}:1" in page.locator('.proof').inner_text()
    page.emulate_media(reduced_motion="reduce")
    page.add_style_tag(content="#compare{padding:40px 58px;width:1280px;position:absolute;left:0;top:0;z-index:4;background:#f8f7f1;min-height:800px}.proof p{font-size:17px}")
    page.locator('#compare').screenshot(path='docs/comparison.png')
    browser.close()
from PIL import Image
frames = [Image.open(f"/tmp/tab{i}.png").convert("RGB") for i in range(3)]
frames[0].save("docs/demo.gif", append_images=frames[1:], save_all=True, duration=1800, loop=0)
