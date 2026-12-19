"""Optional live browser check. Run python -m examples.verify_browser after installing Chromium."""
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch

from playwright.sync_api import sync_playwright

import studio
from pinlens import check_contrast
from studio_review import decide
from visual_debug import INSPECT, TRIAL, audit, lab
from design_engine import compile_design, model, presentation


def verify():
    with TemporaryDirectory() as tmp, patch.dict(os.environ, PINLENS_STUDIO_DIR=tmp):
        studio.seed_demo("review",check_contrast)
        decide("review",3,"approved","Disposable test only",0)
        result=audit("review",3,capture=True)
        assert result["status"]=="measured", result
        assert all(r["screenshot"] for r in result["reports"])
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page()
            for width in (320,768,1440):
                page.set_viewport_size({"width":width,"height":900})
                page.set_content(presentation(model("review",3)))
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                assert page.locator("svg").count()==2
            page.set_content(lab(compile_design("review",3)["html"]))
            page.wait_for_function("Array.from(document.querySelectorAll('article')).filter(x=>x.textContent.includes('flags')).length===3")
            page.set_viewport_size({"width":320,"height":900})
            page.set_content('<!doctype html><body style="background:white"><div style="width:600px;color:#eee">Example</div>')
            before=page.evaluate("()=>("+INSPECT+")(document)")
            assert {"contrast","overflow","reflow"} <= {x["rule"] for x in before["issues"]}
            page.evaluate("r=>{("+TRIAL+")(document,r)}",before)
            after=page.evaluate("()=>("+INSPECT+")(document)")
            assert {"contrast"}=={x["rule"] for x in after["issues"]}
            browser.close()
    print("Checked report, lab, captures and isolated fixes at three sizes.")


if __name__=="__main__":
    verify()
