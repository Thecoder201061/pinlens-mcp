"""Browser-side layout inspection plus opt-in Playwright checks for a configured local app."""
import io
import json
import os
import re
from urllib.parse import urlsplit
from PIL import Image

from design_engine import compile_design
from studio import add

WIDTHS = (320, 768, 1440)
INSPECT = r"""(doc)=>{
 const view=doc.defaultView, width=doc.documentElement.clientWidth, issues=[]
 const nodes=Array.from(doc.body.querySelectorAll('*')).slice(0,2000)
 function path(el){
  let steps=[]
  while(el&&el!==doc.body){
   const index=Array.from(el.parentElement.children).indexOf(el)+1
   steps.unshift(':nth-child('+index+')');el=el.parentElement
  }
  return 'body > '+steps.join(' > ')
 }
 const push=(el,rule,detail,fix,css='')=>{
  if(issues.length<100)issues.push({selector:el===doc.body?'body':path(el),rule,detail,fix,css})
 }
 function rgb(value){
  const m=value.match(/^rgb\((\d+),\s*(\d+),\s*(\d+)\)$/)
  return m?m.slice(1).map(Number):null
 }
 function light(color){
  return color.reduce((sum,c,i)=>{
   const n=c/255
   return sum+[.2126,.7152,.0722][i]*(n<=.04045?n/12.92:((n+.055)/1.055)**2.4)
  },0)
 }
 function background(el){
  let bg=null
  for(let p=el;p;p=p.parentElement){
   const s=view.getComputedStyle(p)
   if(s.opacity!=='1'||s.filter!=='none'||s.mixBlendMode!=='normal')return null
   if(bg)continue
   if(s.backgroundImage!=='none')return null
   bg=rgb(s.backgroundColor)
   if(!bg&&s.backgroundColor!=='rgba(0, 0, 0, 0)')return null
  }
  return bg
 }
 if(doc.documentElement.scrollWidth>width+1)
  push(doc.body,'reflow','Page exceeds viewport by '+(doc.documentElement.scrollWidth-width)+'px','Find the widest child before changing page overflow.')
 let unknown=0
 for(const el of nodes){
  const r=el.getBoundingClientRect(),s=view.getComputedStyle(el)
  if(s.visibility==='hidden'||s.display==='none'||s.opacity==='0')continue
  if(el.tagName==='IMG'&&el.complete&&!el.naturalWidth)push(el,'broken-image','Image could not load','Check the asset path and response.')
  if(!r.width||!r.height)continue
  if(r.right>width+1||r.left< -1)
   push(el,'overflow','Horizontal bounds '+Math.round(r.left)+'…'+Math.round(r.right)+'px','Inspect fixed widths and flex minimums. Verify intentional bleed.',
   'min-width:0!important;max-width:100%!important;box-sizing:border-box!important;overflow-wrap:anywhere!important')
  if((['hidden','clip'].includes(s.overflowX)&&el.scrollWidth>el.clientWidth+1)||
     (['hidden','clip'].includes(s.overflowY)&&el.scrollHeight>el.clientHeight+1))
   push(el,'clipped','Content exceeds a clipped box','Check intentional cropping and text truncation before resizing.')
  if(el.matches('img:not([alt])'))push(el,'image','Missing alt attribute','Supply meaningful alt or explicit empty alt for decoration.')
  if(el.matches('button,a[href],input,select,textarea,[role=button]')&&(r.width<24||r.height<24))
   push(el,'target','Hit area '+Math.round(r.width)+' × '+Math.round(r.height),'Review spacing and inline exceptions.',
     el.matches('button,[role=button]')?'min-height:24px!important;min-width:24px!important':'')
  if(!Array.from(el.childNodes).some(n=>n.nodeType===3&&n.textContent.trim()))continue
  const fg=rgb(s.color),bg=background(el)
  if(!fg||!bg){unknown++;continue}
  const a=light(fg),b=light(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05)
  const size=parseFloat(s.fontSize), limit=size>=24||(size>=56/3&&parseInt(s.fontWeight)>=700)?3:4.5
  if(ratio<limit)push(el,'contrast',ratio.toFixed(3)+':1 below '+limit+':1','Adjust the semantic text colour and verify all states.')
 }
 return {width,issues,unknown_backgrounds:unknown,truncated:issues.length>=100||doc.body.querySelectorAll('*').length>2000}
}"""

# Never accept selectors or CSS from user-supplied reports. Changes live only in an isolated frame.
TRIAL = r"""(doc,report)=>{
 const style=doc.createElement('style')
 style.textContent=report.issues.filter(x=>x.css).map(x=>x.selector+'{'+x.css+'}').join('\n')
 doc.head.append(style)
 return style
}"""


def lab(html):
    # Only compiler-generated markup is used as srcdoc. No arbitrary scripts are accepted.
    content=json.dumps(html).replace("<","\\u003c")
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PinLens · Layout checks</title><style>
body{margin:4vw;background:#f6f5ed;color:#18352f;font:1rem/1.55 system-ui}h1{font:2.5rem Georgia}
section{background:white;border-radius:14px;padding:1.2rem;margin:1rem 0}div{overflow:auto}iframe{border:0;height:650px}
p{overflow-wrap:anywhere}button{background:#17483e;color:white;padding:.8rem;border:0;border-radius:9px}
</style><h1>Layout checks</h1><p>Review candidate issues at three sizes. The trial changes this preview only.
Check the real page with a keyboard and inspect images manually.</p><main></main><script>
const inspect="""+INSPECT+""",trial="""+TRIAL+""",source="""+content+"""
function text(parent,tag,value){let node=document.createElement(tag);node.textContent=value;parent.append(node);return node}
for(const width of [320,768,1440]){
 const panel=text(document.querySelector('main'),'section','')
 text(panel,'h2',width+' px')
 const report=text(panel,'article','Measuring…'),button=text(panel,'button','Try layout fixes')
 const frame=text(text(panel,'div',''),'iframe','');frame.width=width;frame.title='Design at '+width+' pixels'
 button.disabled=true
 frame.onload=async()=>{
  const doc=frame.contentDocument;await doc.fonts.ready
  let style=null
  const baseline=inspect(doc)
  function render(r){
   report.replaceChildren()
   text(report,'p',r.issues.length+' flags · '+r.unknown_backgrounds+' text backgrounds need review'+(r.truncated?' · partial scan':''))
   for(const item of r.issues)text(report,'p',item.rule+' / '+item.selector+' — '+item.detail+'. '+item.fix)
   if(style)text(report,'p','Baseline '+baseline.issues.length+' flags. Check for regressions before editing source.')
  }
  render(baseline);button.disabled=!baseline.issues.some(i=>i.css)
  if(button.disabled)button.textContent='No automatic fixes suggested'
  button.onclick=()=>{
   if(style){style.remove();style=null}else style=trial(doc,baseline)
   button.textContent=style?'Undo trial':'Try layout fixes'
   render(inspect(doc))
  }
 }
 frame.srcdoc=source
}
</script></html>"""


def local_origin(value):
    if not re.fullmatch(r"http://127[.]0[.]0[.]1:[1-9][0-9]{0,4}(?:/[a-zA-Z0-9_./-]*)?",value):
        raise ValueError("Set PINLENS_AUDIT_URL to a trusted http://127.0.0.1:PORT/path on the server.")
    parts=urlsplit(value)
    if not parts.port or parts.port < 1024:
        raise ValueError("Use a development port from 1024 to 65535.")
    return parts.scheme+"://"+parts.netloc


def assess(before, after):
    def keys(report):
        return {(x["rule"],x["selector"]) for x in report["issues"]}
    fixed=keys(before)-keys(after)
    added=keys(after)-keys(before)
    incomplete=before["truncated"] or after["truncated"] or after["unknown_backgrounds"]>before["unknown_backgrounds"]
    return dict(fixed=sorted(fixed),introduced=sorted(added),
                recommendation="inspect trial" if fixed and not added and not incomplete else "keep baseline")


def audit(board,target,local_app=False,capture=False):
    url=os.environ.get("PINLENS_AUDIT_URL","") if local_app else ""
    origin=local_origin(url) if local_app else ""
    product=compile_design(board,target)
    if "html" not in product:
        return product
    try:
        from playwright.sync_api import sync_playwright, Error
    except ImportError:
        return {"status":"browser_unavailable","next":"Open debug.html in the approved ZIP or install the browser extra."}
    reports=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            for width in WIDTHS:
                context=browser.new_context(viewport={"width":width,"height":900},reduced_motion="reduce",
                                            service_workers="block",accept_downloads=False)
                def allow(route):
                    request=route.request
                    if origin and request.url.startswith(origin+"/") and request.method in ("GET","HEAD"):
                        route.continue_()
                    else:
                        route.abort()
                context.route("**/*",allow)
                context.route_web_socket("**/*",lambda ws:ws.close())
                page=context.new_page()
                page.set_default_timeout(10000)
                if origin:
                    response=page.goto(url,wait_until="load")
                    if not response or not response.ok:
                        return {"status":"app_unavailable","viewport":width}
                else:
                    page.set_content(product["html"])
                page.add_style_tag(content="*{animation:none!important;transition:none!important}")
                page.evaluate("()=>Promise.race([document.fonts.ready.then(()=>true),new Promise(r=>setTimeout(r,2000))])")
                before=page.evaluate("()=>("+INSPECT+")(document)")
                preview = None
                if capture:
                    with Image.open(io.BytesIO(page.screenshot(type="png",animations="disabled"))) as shot:
                        preview = add(board,"Visual debugger","reference",f"Baseline at {width}px",
                                      "Viewport screenshot before trial CSS",meta={"related":target},image=shot)
                # Each new context is discarded. Never write trial CSS to the user's source tree.
                page.evaluate("r=>{("+TRIAL+")(document,r)}",before)
                after=page.evaluate("()=>("+INSPECT+")(document)")
                reports.append(dict(width=width,screenshot=preview,baseline=before,trial=after,**assess(before,after)))
                context.close()
            browser.close()
    except (Error, OSError) as exc:
        return {"status":"browser_error","error":type(exc).__name__,
                "next":"Check Chromium installation, page load and local server. Use debug.html for the prototype."}
    summary="\n".join(f"{r['width']}px · {len(r['baseline']['issues'])} flags → {len(r['trial']['issues'])} · {r['recommendation']}" for r in reports)
    key=add(board,"Visual debugger","critique","Local app audit" if origin else "Prototype audit",
            summary,meta={"related":target})
    return dict(status="measured",card=key,reports=reports,scope="local app" if origin else "prototype")


def register(mcp):
    @mcp.tool()
    def audit_rendered_design(board:str,target:int,local_app:bool=False,capture:bool=False) -> dict[str,object]:
        """Audit an approved prototype or the trusted PINLENS_AUDIT_URL app with optional Playwright.
        Measures DOM issues at three widths and tries isolated layout repairs without changing source files.
        Enable capture only to share non-sensitive baseline previews on the local board."""
        return audit(board,target,local_app,capture)
