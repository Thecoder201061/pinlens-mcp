import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

import design_engine as engine
import studio_review as review
import visual_debug as debug


class Pipeline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ,PINLENS_STUDIO_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        self.ref = engine.study("test","Research","local.png","Private title","Aligned left.",
            "Preserve the date rail.",[dict(label="Private text",role="headline",box=[.08,.1,.8,.15]),
            dict(label="intro",role="body",lines=2,box=[.08,.3,.5,.1])],
            "https://example.org/private",lambda _: (Image.new("RGB",(600,400),"white"),1200,800))
        self.target = review.propose("test","Designer","Festival",[self.ref["id"]],"Stack content.",
            "Make the date visible.","Long venue","Test wrapping","#ffffff","#121212","#ea4612",
            dict(headline="Print & play",summary="</script><script>alert(1)</script>",action="Find a session",
                 section="Programme",detail="Saturday morning."))["id"]

    def test_evidence_and_report(self):
        self.assertEqual(self.ref["evidence"]["gaps"][0]["pixels"],40)
        model=engine.model("test",self.target)
        self.assertEqual(engine.scale(model),(3,self.ref["id"]))
        html=engine.presentation(model)
        self.assertNotIn("private",html.lower())
        self.assertNotIn("<script>",html)
        self.assertIn("Print &amp; play",html)
        self.assertIn("Aligned left.",html)
        self.assertIn("PENDING",html)
        self.assertIn("80% of width",html)

    def test_approval(self):
        self.assertNotIn("html",engine.compile_design("test",self.target))
        key=review.decide("test",self.target,"approved","Private note",0)
        product=engine.compile_design("test",self.target)
        self.assertIn("--display",product["css"])
        self.assertIn("Find a session",product["html"])
        self.assertNotIn("Private note",engine.presentation(engine.model("test",self.target)))
        self.assertEqual(product["spec"]["typography_source"],self.ref["id"])
        self.assertEqual(debug.lab(product["html"]).count("</script>"),1)
        review.decide("test",self.target,"withdrawn","",key["id"])
        self.assertNotIn("html",engine.compile_design("test",self.target))

    def test_rule_retrieval(self):
        self.assertEqual(engine.knowledge("spacing grid")["rules"][0]["id"],"proximity")
        self.assertFalse(engine.knowledge("unrelated")["rules"])
        self.assertTrue(all(r["boundary"] and r["test"] for r in engine.knowledge("")["rules"]))

    def test_local_only(self):
        self.assertEqual(debug.local_origin("http://127.0.0.1:3000/hero"),"http://127.0.0.1:3000")
        for bad in ["https://example.org","http://127.0.0.1:80","http://127.0.0.1:8000@host","file:///etc"]:
            with self.assertRaises(ValueError):
                debug.local_origin(bad)

    def test_regressions(self):
        base=dict(issues=[dict(rule="reflow",selector="body")],truncated=False,unknown_backgrounds=0)
        clean=dict(base,issues=[])
        self.assertEqual(debug.assess(base,clean)["recommendation"],"inspect trial")
        self.assertEqual(debug.assess(base,dict(clean,truncated=True))["recommendation"],"keep baseline")
        self.assertEqual(debug.assess(clean,base)["recommendation"],"keep baseline")

    @unittest.skipUnless(shutil.which("node"),"Requires Node for scripted DOM fixture")
    def test_debugger_script(self):
        js = "const inspect="+debug.INSPECT+", trial="+debug.TRIAL+""";
        let fixed=false
        const elem={parentElement:{children:[]},tagName:'BUTTON',matches:q=>q.startsWith('button'),
          scrollWidth:12,clientWidth:12,childNodes:[{nodeType:3,textContent:'Go'}],
          getBoundingClientRect:()=>({width:12,height:fixed?24:12,left:0,right:fixed?300:360})}
        const body={querySelectorAll:()=>[elem],children:[elem]}
        elem.parentElement=body
        const doc={body,documentElement:{clientWidth:320,scrollWidth:350},createElement:()=>({}),
          head:{append:s=>{if(s.textContent.includes('max-width'))fixed=true}},
          defaultView:{getComputedStyle:()=>({opacity:'1',filter:'none',mixBlendMode:'normal',backgroundImage:'none',
          backgroundColor:'rgb(255, 255, 255)',color:'rgb(230, 230, 230)',fontSize:'16px'})}}
        const first=inspect(doc)
        trial(doc,first)
        console.log(JSON.stringify([first,inspect(doc)]))
        """
        a,b=json.loads(subprocess.check_output(["node","-e",js]))
        self.assertEqual({i["rule"] for i in a["issues"]},{"reflow","overflow","target","contrast"})
        self.assertNotIn("overflow",[i["rule"] for i in b["issues"]])
        self.assertIn("contrast",[i["rule"] for i in b["issues"]])
