"use strict";
const $ = (id) => document.getElementById(id),
  stage = $("stage"),
  world = $("world"),
  token = location.hash.slice(1);
let state,
  selected,
  drag,
  scale = 1,
  x = 0,
  y = 0,
  timer,
  dirty = false,
  layer = 1,
  busy = false;
const make = (tag, parent, text = "", cls = "") => {
  const e = document.createElement(tag);
  e.textContent = text;
  e.className = cls;
  parent.append(e);
  return e;
};
function say(text) {
  clearTimeout(timer);
  $("notify").textContent = text;
  $("notify").hidden = false;
  timer = setTimeout(() => ($("notify").hidden = true), 3600);
}
async function req(path, data, etag) {
  const r = await fetch("/" + path, {
    method: data ? "POST" : "GET",
    headers: {
      Authorization: "Bearer " + token,
      "Content-Type": "application/json",
      ...(etag ? { "If-None-Match": etag } : {}),
    },
    body: data ? JSON.stringify(data) : undefined,
  });
  if (r.status === 304) return null;
  if (!r.ok)
    throw Error(
      r.status === 403
        ? "Open your private canvas link again."
        : (await r.json().catch(() => ({}))).error || "Refresh the board.",
    );
  return path.includes(".") ? r.blob() : r.json();
}
async function act(path, body = {}) {
  try {
    const r = await req(path, { rev: state.rev, ...body });
    if (path === "build") dirty = false;
    await read(true);
    return r;
  } catch (e) {
    say(e.message);
    return null;
  }
}
function tab(id) {
  document.body.classList.add("open");
  for (const b of document.querySelectorAll("[data-tab]")) {
    let yes = b.dataset.tab === id;
    b.classList.toggle("active", yes);
    $(b.dataset.tab).hidden = !yes;
  }
  if (id === "talk") $("thread").scrollTop = $("thread").scrollHeight;
}
document
  .querySelectorAll("[data-tab]")
  .forEach((b) => (b.onclick = () => tab(b.dataset.tab)));
$("toggle").onclick = () => document.body.classList.toggle("open");
$("build").onclick = () => tab("form");
$("connect").onclick = $("add").onclick = async () => {
  try {
    $("pairlink").value = (await req("pair")).link;
    $("pair").showModal();
  } catch (e) {
    say(e.message);
  }
};
$("close").onclick = () => $("pair").close();
$("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText($("pairlink").value);
    $("copy").textContent = "Copied ✓";
  } catch {
    $("pairlink").type = "text";
    $("pairlink").select();
  }
};
$("sample").onclick = () => act("sample");
function view() {
  world.style.transform =
    "translate(" + x + "px," + y + "px) scale(" + scale + ")";
  stage.style.backgroundSize = 22 * scale + "px " + 22 * scale + "px";
  stage.style.backgroundPosition = x + "px " + y + "px";
  $("percent").textContent = Math.round(scale * 100) + "%";
}
function zoom(r, a = stage.clientWidth / 2, b = stage.clientHeight / 2) {
  let z = Math.max(0.025, Math.min(4, scale * r));
  x = a - ((a - x) * z) / scale;
  y = b - ((b - y) * z) / scale;
  scale = z;
  view();
}
stage.onwheel = (e) => {
  e.preventDefault();
  zoom(Math.exp(-e.deltaY * 0.0015), e.clientX, e.clientY - stage.offsetTop);
};
$("minus").onclick = () => zoom(0.83);
$("plus").onclick = () => zoom(1.2);
function fit() {
  let cards = state.cards;
  if (!cards.length) return;
  let xs = cards.map((c) => c.x),
    ys = cards.map((c) => c.y),
    l = Math.min(...xs),
    t = Math.min(...ys),
    w = Math.max(...xs) - l + 290,
    h = Math.max(...ys) - t + 370;
  scale = Math.max(
    0.0005,
    Math.min(
      1.16,
      (stage.clientWidth - 52) / w,
      (stage.clientHeight - 155) / h,
    ),
  );
  x = stage.clientWidth / 2 - (l + w / 2) * scale;
  y = stage.clientHeight / 2 - (t + h / 2) * scale;
  view();
}
$("fit").onclick = fit;
$("reset").onclick = async () => {
  const cols = stage.clientWidth < 620 ? 1 : 3;
  for (let [i, c] of state.cards.entries())
    await req("move", {
      id: c.id,
      x: 55 + (i % cols) * 320,
      y: 75 + Math.floor(i / cols) * 400,
      rev: state.rev,
    });
  await read(true);
  fit();
};
function place(c) {
  let e = $(c.id);
  e.style.left = c.x + "px";
  e.style.top = c.y + "px";
}
stage.onpointerdown = (e) => {
  if (e.target.closest("button,#blank,.bar") || drag) return;
  const node = e.target.closest("article"),
    c = node && state.cards.find((c) => c.id === node.id);
  if (node) node.style.zIndex = ++layer;
  drag = {
    id: e.pointerId,
    c,
    a: e.clientX,
    b: e.clientY,
    u: c ? c.x : x,
    v: c ? c.y : y,
  };
  stage.setPointerCapture(e.pointerId);
};
stage.onpointermove = (e) => {
  if (!drag || drag.id !== e.pointerId) return;
  const { c, a, b, u, v } = drag,
    dx = e.clientX - a,
    dy = e.clientY - b;
  if (Math.hypot(dx, dy) > 4) drag.moved = true;
  if (c) {
    c.x = Math.round(u + dx / scale);
    c.y = Math.round(v + dy / scale);
    place(c);
  } else {
    x = u + dx;
    y = v + dy;
    view();
  }
};
stage.onpointercancel = () => {
  drag = null;
  read(true);
};
stage.onpointerup = (e) => {
  if (!drag || drag.id !== e.pointerId) return;
  let { c, moved } = drag;
  drag = null;
  if (c) {
    if (moved) act("move", { id: c.id, x: c.x, y: c.y });
    else inspect(c);
  }
};
function bar(box, c) {
  let b = make("div", box, "", "swatch");
  for (let color of c.colors) {
    let i = make("i", b);
    i.style.background = color;
    i.title = color;
  }
}
function inspect(c) {
  selected = c.id;
  tab("details");
  for (let e of world.children) e.classList.toggle("sel", e.id === selected);
  const box = $("details");
  box.replaceChildren();
  make("h2", box, c.title);
  make("small", box, c.kind + " · " + c.width + " × " + c.height);
  bar(box, c);
  make("code", box, c.colors.join("  "));
  if(c.study){
    const m=c.study
    make("h3",box,m.cue+" · "+m.seconds.toFixed(2)+" s")
    make("p",box,m.lesson)
    make("small",box,m.change+"% sampled pixels changed · "+m.edges+"% strong edges"+(m.peak==null?"":" · "+m.peak+" dBFS peak"))
    if(m.topics.length)make("p",box,"Caption themes · "+m.topics.join(", "))
    if(m.citation){
      const link=make("a",box,"Open YouTube near this moment ↗")
      link.href=m.citation;link.target="_blank";link.rel="noreferrer"
    }
  }
  const comparisons=state.cards.filter(other=>c.domain && other.domain===c.domain && other.width!==c.width)
  for (const other of comparisons){
    const deltas=[]
    for(const row of c.styles){
      const second=other.styles.find(r=>r.role===row.role)
      if(!second)continue
      const changes=["size","leading","padding","gap","layout"].filter(k=>row[k]!=null&&second[k]!=null&&row[k]!==second[k]).map(k=>k+" "+row[k]+" → "+second[k])
      if(changes.length)deltas.push(row.role+" · "+changes.join(", "))
    }
    if(deltas.length){
      make("h3",box,c.width+" → "+other.width+"px")
      make("small",box,"Same host. Verify these are the same screen.")
      for(const delta of deltas)make("p",box,delta)
    }
  }
  const boxes=c.styles.filter(s=>s.rect)
  if(boxes.length){
    make("h3",box,"Viewport map")
    const map=make("div",box)
    Object.assign(map.style,{position:"relative",aspectRatio:c.width+"/"+c.height,background:"#f3f3ef",overflow:"hidden",maxHeight:"320px"})
    for(const [i,s] of boxes.entries()){
      const [u,v,w,h]=s.rect,block=make("div",map,"")
      block.title=s.role
      Object.assign(block.style,{position:"absolute",left:u/c.width*100+"%",top:v/c.height*100+"%",width:w/c.width*100+"%",height:h/c.height*100+"%",background:"hsla("+i*60+",75%,55%,.22)",border:"1px solid hsl("+i*60+",65%,42%)"})
    }
  }
  for (let s of c.styles) {
    if(s.rect) make("p",box,s.layout+" · "+s.rect[2]+" × "+s.rect[3]+" · tracking "+s.tracking+"px · gap "+s.gap+"px · "+s.foreground+" / "+(s.background||"unknown")+" · "+s.easing+" · "+s.blur+"px blur"+(s.shadow?" · shadow":""))
    make("hr", box);
    make("b", box, s.role + " / " + s.family);
    make(
      "p",
      box,
      s.size +
        "px · " +
        s.weight +
        " · line " +
        (s.leading ? s.leading + "px" : "normal") +
        " · inset " +
        s.padding +
        "px · radius " +
        s.radius +
        "px · " +
        s.motion +
        "ms",
    );
  }
  if (c.styles.length) {
    make("hr", box);
    make("b", box, "Kinetic type test");
    const sample = make("input", box);
    sample.maxLength = 72;
    sample.value = "Find your focus";
    sample.setAttribute("aria-label", "Test text");
    const specimen = make("div", box, sample.value);
    const style = c.styles[0];
    Object.assign(specimen.style, {
      fontFamily: style.family + ", system-ui",
      fontSize: Math.min(62, Math.max(25, style.size)) + "px",
      fontWeight: style.weight,
      lineHeight: 1.14,
      margin: "14px 0",
    });
    sample.oninput = () => (specimen.textContent = sample.value);
    const speed = c.styles.find((v) => v.motion > 0)?.motion || 0;
    const play = make(
      "button",
      box,
      "Replay · " + (speed || 220) + "ms" + (speed ? "" : " (proposed)"),
    );
    play.onclick = () => {
      if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
        say("Reduced motion is enabled.");
        return;
      }
      specimen.animate(
        [
          {
            transform: "translateY(9px)",
            opacity: 0.2,
            letterSpacing: ".05em",
          },
          { transform: "translateY(0)", opacity: 1, letterSpacing: "0em" },
        ],
        { duration: speed || 220, easing: "ease-out" },
      );
    };
  }
  make("hr", box);
  let n = make("textarea", box);
  n.placeholder = "What to borrow or avoid";
  n.maxLength = 400;
  n.value = c.note;
  let row = make("div", box, "", "line");
  for (let [k, v] of [
    ["note", "Save note"],
    ["anchor", "Use as lead"],
    ["remove", "Remove"],
  ]) {
    make("button", row, v, k === "remove" ? "danger" : "").onclick =
      async () => {
        if (k === "remove" && !confirm("Remove this sample from the board?"))
          return;
        let ok = await act(k, { id: c.id, note: n.value });
        if (ok) say("Board updated");
      };
  }
}
function draw() {
  world.replaceChildren();
  const lead = state.cards.find((c) => c.keep);
  for (let [i, c] of state.cards.entries()) {
    let card = make(
      "article",
      world,
      "",
      "card" + (c.keep ? "" : " off") + (selected === c.id ? " sel" : ""),
    );
    card.id = c.id;
    card.tabIndex = 0;
    card.onkeydown = (e) => {
      if (e.key === "Enter" && e.target === card) inspect(c);
    };
    let top = make("div", card, "", "line");
    make("h3", top, c.title);
    make("span", top, "", "space");
    if (c === lead) make("span", top, "Lead", "tag");
    let a = make("div", card, "", "plate");
    a.style.background = c.colors[0];
    if (c.kind.startsWith("Image"))
      req("thumb/" + c.id)
        .then((r) => {
          let img = make("img", a);
          img.src = r.src;
          img.alt = c.title;
          img.draggable = false;
        })
        .catch(() => {});
    else {
      const rgb = c.colors[0]
        .slice(1)
        .match(/../g)
        .map((v) => parseInt(v, 16));
      a.style.color =
        rgb[0] * 0.3 + rgb[1] * 0.6 + rgb[2] * 0.1 > 145 ? "#141414" : "white";
      let s = c.styles[0];
      make("small", a, (s?.role || "styles").toUpperCase() + " / 0" + (i + 1));
      let aa = make("div", a, "Aa", "aa");
      aa.style.fontFamily =
        s?.family === "Georgia" ? "Georgia,serif" : s?.family || "system-ui";
      aa.style.fontWeight = s?.weight || 500;
      let svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("viewBox", "0 0 170 190");
      a.append(svg);
      for (let j = 0; j < 26; j++) {
        const el = document.createElementNS(
          svg.namespaceURI,
          i % 3 === 2 ? "rect" : "ellipse",
        );
        for (let [k, v] of Object.entries({
          x: 35,
          y: 34,
          width: 104,
          height: 104,
          rx: 22 + j * 1.7,
          ry: 82,
          cx: 102,
          cy: 98,
          transform: "rotate(" + (j * (i % 3 === 1 ? 12 : 5) + 20) + " 102 98)",
          fill: "none",
          stroke: c.colors[2] || "currentColor",
          "stroke-width": 1.45,
        }))
          el.setAttribute(k, v);
        svg.append(el);
      }
      make("small", a, (s?.family || "CSS") + (s ? " · " + s.size + "px" : ""));
    }
    bar(card, c);
    make("p", card, c.note || "Select to inspect or add a note.");
    let f = make("footer", card);
    make("small", f, c.kind + " · " + c.width + "px");
    make("button", f, c.keep ? "✓ Keep" : "Excluded").onclick = () =>
      act("keep", { id: c.id });
    place(c);
  }
}
async function read(force = false) {
  if ((busy || drag) && !force) return;
  let request = ++serial;
  try {
    let s = await req("state", null, force ? null : state?.etag);
    if (!s || request !== serial || drag) return;
    let old = state;
    state = s;
    $("connection").textContent = "Local · " + s.board;
    $("name").textContent = s.brief.name;
    $("presence").replaceChildren();
    make("i", $("presence"), "", "dot" + (s.online.length ? " live" : ""));
    make(
      "b",
      $("presence"),
      s.online.length
        ? s.online.join(", ") + " listening"
        : "Waiting for an agent",
    );
    if (force || JSON.stringify(old?.cards) !== JSON.stringify(s.cards)) {
      $("blank").hidden = !!s.cards.length;
      $("count").textContent =
        s.cards.filter((c) => c.keep).length +
        " kept / " +
        s.cards.length +
        " of 6 references";
      draw();
      if (s.cards.length !== old?.cards.length) fit();
      if (selected && !$(selected)) {
        $("details").textContent = "Select a reference to inspect its styles.";
        selected = null;
      }
    }
    if (!old || old.seq !== s.seq) {
      let thread = $("thread");
      thread.replaceChildren();
      if (!s.messages.length)
        make(
          "p",
          thread,
          "Ask your coding agent to call ui_agent on board “" + s.board + "”.",
          "dim",
        );
      for (let m of s.messages) {
        let block = make("div", thread, "", m.role);
        make(
          "small",
          block,
          m.who +
            " · " +
            new Date(m.at * 1000).toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            }),
        );
        make("p", block, m.text);
      }
      thread.scrollTop = thread.scrollHeight;
    }
    if (!dirty)
      for (let [k, v] of Object.entries(s.brief))
        $("brief").elements.namedItem(k).value = Array.isArray(v)
          ? v.join("\n")
          : v;
    $("out").hidden = !s.built;
  } catch (e) {
    $("connection").textContent = "Offline";
    $("presence").textContent = "Disconnected";
    if (force) say(e.message);
  }
}
let serial = 0;
$("composer").onsubmit = async (e) => {
  e.preventDefault();
  if (await act("chat", { text: $("chat").value })) $("chat").value = "";
};
$("chat").onkeydown = (e) => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    $("composer").requestSubmit();
  }
};
$("brief").oninput = () => (dirty = true);
$("brief").onsubmit = async (e) => {
  e.preventDefault();
  let brief = Object.fromEntries(new FormData(e.target));
  brief.items = brief.items
    .split("\n")
    .map((x) => x.trim())
    .filter(Boolean);
  if (await act("build", { brief })) {
    say("Design and preview ready");
    $("out").scrollIntoView({ block: "nearest" });
  }
};
for (let [id, path] of [
  ["view", "preview.html"],
  ["md", "design.md"],
  ["html", "preview.html"],
]) {
  $(id).onclick = async () => {
    let w = id === "view" && window.open("about:blank", "_blank");
    if (w) w.opener = null;
    try {
      let url = URL.createObjectURL(await req(path));
      if (w) w.location.replace(url);
      else {
        let a = document.createElement("a");
        a.href = url;
        a.download = path;
        a.click();
      }
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (e) {
      if (w) w.close();
      say(e.message);
    }
  };
}
view();
read(true);
$("rotate").onclick=async()=>{
  const r=await req("rotate",{})
  $("pairlink").value=r.link
  $("copy").textContent="Copy new link"
  say("Previous pairing revoked")
}
setInterval(()=>{if(!document.hidden)read()},900)
document.addEventListener("visibilitychange",()=>{if(!document.hidden)read(true)})

$("liveLab").onclick=()=>window.open("/live#"+token,"_blank","noopener,noreferrer")
