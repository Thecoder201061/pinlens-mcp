"""Self-contained viewer. External reference text is inserted only as text nodes."""
HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>PinLens Studio</title><style>
*{box-sizing:border-box}body{margin:0;font:14px system-ui,sans-serif;color:#192e2a;background:#f6f5ed}
header,nav,.row{display:flex;align-items:center;gap:12px}header{height:68px;background:white;border-bottom:1px solid #d6dcd4;padding:0 22px}
strong{font-size:19px;letter-spacing:-.8px}#logo{font:bold 21px Georgia;padding:6px 11px;border-radius:12px;background:#135849;color:#d7fc8a}
#board{color:#52685e;overflow:hidden;text-overflow:ellipsis}button{cursor:pointer;font:inherit;font-weight:600;padding:9px 13px;border:1px solid #d8ded7;background:white;color:inherit;border-radius:9px}
button:hover,button:focus-visible{background:#e3f3dc}#status{margin-left:auto;white-space:nowrap;color:#166450;font-size:12px}
#stage{position:absolute;inset:68px 306px 0 0;overflow:hidden;background-image:radial-gradient(#c4ccc1 1px,transparent 1px);background-size:20px 20px;touch-action:none;cursor:grab}
#world{transform-origin:0 0;position:absolute}article{width:274px;height:326px;padding:15px;position:absolute;background:white;border-radius:16px;box-shadow:0 4px 12px #2435270c;border:1px solid #d9ddd2;user-select:none;overflow:hidden}
article:hover,article:focus-visible{outline:2px solid #508770}article img{width:100%;height:144px;object-fit:contain;border-radius:8px;background:#f3f4ef}
article b,small{font:bold 11px ui-monospace,monospace;letter-spacing:1px;text-transform:uppercase;color:#356858}
article b{display:block;margin-bottom:10px}article h3{font-size:17px;line-height:1.22;margin:9px 0;max-height:42px;overflow:hidden}
article p{font-size:13px;margin:6px 0;white-space:pre-line;line-height:1.45}
article footer{position:absolute;bottom:0;left:0;width:100%;padding:12px 15px;background:inherit;border-top:1px solid #15271616;font-size:12px;font-weight:600}
article .copy{max-height:207px;overflow:hidden}.direction{background:#184e43;color:#fff}.direction b{color:#cdf690}.direction .copy{max-height:170px}
.task,.idea{background:#f7e7a6}.blocked,.critique{background:#ffded1}.bars{display:flex;border-radius:6px;overflow:hidden;height:18px;margin:7px 0}.bars i{flex:1}
aside{position:absolute;right:0;top:68px;bottom:0;width:306px;padding:22px;background:white;overflow:auto;border-left:1px solid #d9ddd2}
aside h2{font-size:17px;margin:0 0 16px}aside button{display:block;text-align:left;white-space:pre-line;border:0;border-bottom:1px solid #eee;border-radius:0;width:100%;font-size:13px;padding:14px 3px;line-height:1.6}
aside button span{display:block;color:#58736a;font-weight:400;font-size:12px}aside p{white-space:pre-line;line-height:1.6}
#detail{border-bottom:1px solid #cad3cb;margin-bottom:22px;padding-bottom:14px}#detail img{width:100%}a{color:#156452}
nav{position:absolute;bottom:20px;left:50%;transform:translateX(-50%);padding:6px;background:white;border:1px solid #ccd7cf;box-shadow:0 4px 18px #18392215;border-radius:14px;gap:4px;cursor:auto}
nav button{border:0}#percent{width:50px;text-align:center;font-size:12px}#empty{position:absolute;left:12%;top:20%;max-width:72%;pointer-events:none}
h1{font:normal clamp(34px,5vw,70px)/1.04 Georgia;letter-spacing:-2px;margin:14px 0}#empty p{line-height:1.7;max-width:400px}
#empty,article,aside{overflow-wrap:anywhere}#toggle{font-size:12px}body.closed aside{display:none}body.closed #stage{right:0}
@media(max-width:800px){#stage{right:0}aside{max-width:88vw;box-shadow:-10px 0 50px #223d281c}header{padding:0 10px;gap:7px}strong{font-size:16px}#logo{display:none}#status{font-size:10px}}
.review{border-top:1px solid #c7d2c9;padding:16px 0}.review textarea{margin-top:10px;border:1px solid #bdc8c3;border-radius:8px;min-height:72px;padding:9px;resize:vertical;width:100%;font:inherit}
.review button{padding:10px 12px;text-align:center;background:#eef2ed;margin-top:6px;border-radius:8px}
.review .primary{background:#155c47;color:white}.review button:hover{background:#d6eda9;color:#13261f}
.compare{position:relative}.compare img{display:block}.compare img+img{position:absolute;top:0;left:0}aside input{width:100%;accent-color:#155c47}
article[data-review=approved] footer{background:#cbf198;color:#13261f}
article[data-review=changes_requested] footer{background:#ffd8bf;color:#452513}
</style></head><body>
<header><span id="logo">P</span><strong>PinLens</strong><span>/</span><span id="board">Studio</span><span id="status">Connecting</span><button id="toggle">Activity</button></header>
<main id="stage"><div id="empty"><small>Research workspace</small><h1>Start with a question.</h1><p>Ask your connected agent to call studio_research or studio_post using the board name above. Drag cards to arrange them. Scroll to zoom and drag the background to pan.</p></div>
<div id="world"></div><nav><button id="minus" aria-label="Zoom out">−</button><span id="percent">100%</span><button id="plus" aria-label="Zoom in">+</button><button id="fit">Fit</button><button id="reset">Arrange</button></nav></main>
<aside><section id="detail" hidden></section><h2>Activity</h2><div id="log"></div></aside>
<script>
const el=id=>document.getElementById(id), stage=el('stage'),world=el('world'), token=location.hash.slice(1)
const create=(tag,value,parent)=>{const e=document.createElement(tag);if(value!=null)e.textContent=value;parent.append(e);return e}
const cards=[], small=()=>innerWidth<=800
let tx=32,ty=35,z=1,cursor=0,key='',drag=null,layer=1
if(small()) document.body.classList.add('closed')
el('toggle').onclick=()=>document.body.classList.toggle('closed')
async function get(path){const res=await fetch(path,{headers:{Authorization:'Bearer '+token}});if(!res.ok)throw Error('offline');return res}
function view(){world.style.transform='translate('+tx+'px,'+ty+'px) scale('+z+')';stage.style.backgroundPosition=tx+'px '+ty+'px';stage.style.backgroundSize=20*z+'px '+20*z+'px';el('percent').textContent=Math.round(z*100)+'%'}
function zoom(f,x=stage.clientWidth/2,y=stage.clientHeight/2){let n=Math.min(3,Math.max(.015,z*f));tx=x-(x-tx)*n/z;ty=y-(y-ty)*n/z;z=n;view()}
stage.onwheel=e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0015),e.clientX,e.clientY-stage.offsetTop)}
el('minus').onclick=()=>zoom(.8);el('plus').onclick=()=>zoom(1.25)
function place(c){c.node.style.left=c.x+'px';c.node.style.top=c.y+'px'}
function arrange(c,i){const cols=Math.max(1,Math.floor((stage.clientWidth-32)/298));c.x=i%cols*298;c.y=Math.floor(i/cols)*350;place(c)}
function save(c){try{localStorage.setItem(key+c.id,JSON.stringify([c.x,c.y]))}catch{}}
function fit(){if(!cards.length)return;let xs=cards.map(c=>c.x),ys=cards.map(c=>c.y),x=Math.min(...xs),y=Math.min(...ys)
z=Math.max(.015,Math.min(1,(stage.clientWidth-48)/(Math.max(...xs)-x+274),(stage.clientHeight-104)/(Math.max(...ys)-y+326)))
tx=24-x*z;ty=24-y*z;view()}
el('fit').onclick=fit;el('reset').onclick=()=>{cards.forEach((c,i)=>{arrange(c,i);save(c)});fit()}
stage.onpointerdown=e=>{if(e.target.closest('nav')||drag)return;const a=e.target.closest('article'),c=a&&a.card
if(c)a.style.zIndex=++layer;drag={id:e.pointerId,c,x:e.clientX,y:e.clientY,u:c?c.x:tx,v:c?c.y:ty};stage.setPointerCapture(e.pointerId)}
stage.onpointermove=e=>{if(!drag||drag.id!==e.pointerId)return;const {x,y,c,u,v}=drag,dx=e.clientX-x,dy=e.clientY-y
if(c){c.x=u+dx/z;c.y=v+dy/z;place(c)}else{tx=u+dx;ty=v+dy;view()}}
stage.onpointerup=e=>{if(!drag||drag.id!==e.pointerId)return;const {c,x,y}=drag;drag=null;if(c){save(c);if(Math.hypot(e.clientX-x,e.clientY-y)<5)inspect(c)}}
stage.onpointercancel=()=>drag=null
const reviews=new Map()
function mark(target,status){
 const item=cards.find(c=>c.id===target)
 if(item){item.node.dataset.review=status;item.node.querySelector('footer').textContent=item.agent+' · '+status.replace('_',' ')}
}
function review(c,box){
 const present=create('button','Open client presentation ↗',box)
 present.className='primary'
 present.onclick=async()=>{
  const tab=window.open('about:blank','_blank')
  if(tab)tab.opener=null
  try{
   const url=URL.createObjectURL(await (await get('/present/'+c.id)).blob())
   if(tab)tab.location.replace(url)
   else{const a=document.createElement('a');a.href=url;a.download='review-'+c.id+'.html';a.click()}
   setTimeout(()=>URL.revokeObjectURL(url),60000)
  }catch{if(tab)tab.close();present.textContent='Could not load. Retry'}
 }
 const prev=reviews.get(c.id), expected=prev?.id||0
 const status=prev?.meta.status||'pending'
 const group=create('section',null,box);group.className='review'
 create('small','Review #'+c.id+' / '+status.replace('_',' '),group)
 if(prev?.detail)create('p',prev.detail,group)
 if(status==='approved'){
  const download=create('button','Download handoff ZIP ↓',group)
  download.className='primary'
  download.onclick=async()=>{
   try{
    const res=await get('/export/'+c.id),a=document.createElement('a')
    a.href=URL.createObjectURL(await res.blob());a.download='pinlens-'+c.id+'.zip';a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),30000)
   }catch{msg.textContent='Export unavailable. Reopen the card to check approval.'}
  }
 }
 const note=create('textarea',null,group);note.placeholder='Feedback for the next pass';note.maxLength=600
 note.setAttribute('aria-label','Review notes')
 const msg=create('p','',group);msg.setAttribute('role','status')
 const actions=[['approved','Approve design'],['changes_requested','Request changes']]
 if(status==='approved')actions.push(['withdrawn','Withdraw approval'])
 for(const [value,label] of actions){
  const button=create('button',label,group)
  if(value==='approved')button.className='primary'
  button.onclick=async()=>{
   if(value==='changes_requested'&&!note.value.trim()){msg.textContent='Describe the change first.';return}
   button.disabled=true
   try{
    const res=await fetch('/review',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},
      body:JSON.stringify({target:c.id,expected,status:value,note:note.value})})
    if(!res.ok){msg.textContent=res.status===409?'Another review arrived. Reopen this card.':'Review was not saved.';return}
    const result=await res.json()
    reviews.set(c.id,{id:result.id,meta:result,detail:note.value});mark(c.id,value)
    if(group.isConnected)inspect(c)
   }catch{msg.textContent='Disconnected. Reopen this card to verify.'}
   finally{button.disabled=false}
  }
 }
}
function comparison(c,box){
 const frame=create('div',null,box);frame.className='compare'
 const old=create('img',null,frame),now=create('img',null,frame)
 old.alt='Earlier version';now.alt='New version'
 for(const [img,id] of [[old,c.meta.previous],[now,c.id]]){
  get('/image/'+id).then(r=>r.blob()).then(blob=>{
    const url=URL.createObjectURL(blob);img.onload=()=>URL.revokeObjectURL(url);img.src=url
  }).catch(()=>img.alt='Preview unavailable')
 }
 const slider=create('input',null,box);slider.type='range';slider.value=50;slider.setAttribute('aria-label','Reveal new screenshot')
 slider.oninput=()=>now.style.clipPath='inset(0 '+(100-slider.value)+'% 0 0)'
 slider.oninput()
 create('p','New on left · Earlier on right\n'+c.meta.diff.changed_percent+'% of sampled pixels changed. This measures difference, not quality.',box)
}
function inspect(c){document.body.classList.remove('closed');const box=el('detail');box.hidden=false;box.replaceChildren()
create('small',c.agent+' / #'+c.id,box);create('h3',c.title,box);if(c.meta.diff)comparison(c,box);else if(c.img&&c.img.src)create('img',null,box).src=c.img.src
create('p',c.detail,box);if(c.meta.palette)create('p',c.meta.palette.map(s=>s.hex+' · '+s.percent+'%').join('\n'),box)
if(c.meta.related)create('p','Related to #'+c.meta.related,box)
if(c.source && /^https:\/\//i.test(c.source)){let a=create('a','Open source ↗',box);a.href=c.source;a.target='_blank';a.rel='noopener noreferrer'}
if(c.kind==='direction'||c.kind==='revision')review(c,box)
create('button','Close details',box).onclick=()=>box.hidden=true;box.parentElement.scrollTop=0}
function add(c){const log=el('log'),b=create('button',c.title,log);log.prepend(b);create('span',c.agent+' · '+c.kind+' · '+new Date(c.at*1000).toLocaleTimeString(),b)
b.onclick=()=>{if(c.node){z=1;tx=32-c.x;ty=32-c.y;view()}inspect(c)}
if(c.kind==='review'){
 const target=c.meta.related
 if((reviews.get(target)?.id||0)<c.id){reviews.set(target,c);mark(target,c.meta.status)}
 return
}
if(['progress','claim','done'].includes(c.kind)&&!c.image)return
el('empty').hidden=true;let a=c.node=create('article',null,world);a.card=c;a.tabIndex=0;a.className=c.kind;a.onkeydown=e=>{if(e.key==='Enter')inspect(c)}
arrange(c,cards.length);try{let pos=JSON.parse(localStorage.getItem(key+c.id));if(pos&&pos.every(Number.isFinite)){[c.x,c.y]=pos;place(c)}}catch{}
cards.push(c);create('b','#'+c.id+' / '+c.kind+(c.meta.preferred?' · goal match':''),a)
if(c.image){c.img=create('img',null,a);c.img.draggable=false;c.img.alt=c.title;get('/image/'+c.id).then(r=>r.blob()).then(blob=>c.img.src=URL.createObjectURL(blob)).catch(()=>c.img.alt='Preview unavailable')}
const colors=c.meta.palette?c.meta.palette.map(s=>s.hex):c.meta.surface?[c.meta.surface,c.meta.ink,c.meta.accent]:[]
if(colors.length){let bar=create('div',null,a);bar.className='bars';for(let color of colors)create('i',null,bar).style.backgroundColor=color}
create('h3',c.title,a);if(!c.image)create('p',c.detail,a).className='copy';create('footer',c.agent,a)}
async function poll(){let more=false;try{let data=await (await get('/feed/'+cursor)).json();key='pinlens:'+data.board+':';el('board').textContent=data.board
for(const c of data.cards){add(c);cursor=c.id}more=data.more;el('status').textContent='● Live · '+cursor}
catch{el('status').textContent='Disconnected'}setTimeout(poll,more?50:1400)}
view();poll()
</script></body></html>"""
