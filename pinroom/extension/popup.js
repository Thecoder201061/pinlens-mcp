function sample() {
  const styles = [],
    counts = new Map(),
    seen = new Set();
  const hex=c=>{const m=c.match(/^rgb\((\d+), (\d+), (\d+)\)$/)
    return m ? "#"+m.slice(1).map(v=>Number(v).toString(16).padStart(2,"0")).join("") : ""}
  function add(c, n) {
    let m = c.match(/^rgb\((\d+), (\d+), (\d+)\)$/);
    if (m) {
      let hex =
        "#" +
        m
          .slice(1)
          .map((x) => (+x).toString(16).padStart(2, "0"))
          .join("");
      counts.set(hex, (counts.get(hex) || 0) + n);
    }
  }
  for (const [role, selector] of Object.entries({
    heading: "h1,h2,h3,[role=heading]",
    action: "button,[role=button]",
    navigation: "nav a",
    body: "p,li,main,body",
    label: "label,small",
    panel: "section,article,aside",
  })) {
    for (let e of [...document.querySelectorAll(selector)].slice(0, 100)) {
      const b = e.getBoundingClientRect(),
        s = getComputedStyle(e);
      if (
        !b.width ||
        !b.height ||
        b.bottom <= 0 ||
        b.top >= innerHeight ||
        b.right <= 0 ||
        b.left >= innerWidth ||
        s.visibility != "visible" ||
        s.opacity === "0"
      )
        continue;
      add(
        s.backgroundColor,
        Math.min(innerWidth, b.width) * Math.min(innerHeight, b.height),
      );
      add(s.color, role === "action" ? 5000 : 900);
      if (seen.has(role)) continue;
      const num = (v, m) => Math.max(0, Math.min(parseFloat(v) || 0, m));
      styles.push({
        role,
        rect:[b.left,b.top,b.width,b.height].map(Math.round),
        tracking:Math.max(-100,Math.min(100,parseFloat(s.letterSpacing)||0)),
        gap:num(s.columnGap,4096),
        foreground:hex(s.color),background:hex(s.backgroundColor),
        layout:["grid","flex","block","inline"].includes(s.display)?s.display:"other",
        shadow:s.boxShadow!=="none",
        blur:num((s.backdropFilter||"").split("blur(")[1],500),
        easing:["ease","linear","ease-in","ease-out","ease-in-out"].includes(s.transitionTimingFunction)?s.transitionTimingFunction:"custom",
        family:
          s.fontFamily
            .split(",")[0]
            .replace(/[^\p{L}\p{N} ._-]/gu, "")
            .slice(0, 80) || "system-ui",
        size: Math.max(1, num(s.fontSize, 512)),
        weight: Math.max(1, Math.round(num(s.fontWeight, 1000))),
        leading: num(s.lineHeight, 1024),
        radius: num(s.borderTopLeftRadius, 10000),
        padding: num(s.paddingLeft, 4096),
        motion: Math.round(
          Math.min(
            60,
            Math.max(
              num(s.transitionDuration, 60),
              num(s.animationDuration, 60),
            ),
          ) * 1000,
        ),
      });
      seen.add(role);
    }
  }
  const colors = [...counts]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map((x) => x[0]);
  return {
    domain: location.hostname,
    title: location.hostname.slice(0, 80),
    styles,
    colors,
    width: innerWidth,
    height: innerHeight,
  };
}
const $ = (id) => document.getElementById(id);
let data;
async function inspect() {
  $("link").value = (await chrome.storage.session.get("link")).link || "";
  let [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!/^https?:/.test(tab.url)) throw Error();
  let [frame] = await chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: sample,
  });
  data = frame.result;
  if (!data?.colors.length) throw Error();
  $("info").textContent = [
    data.domain + " · " + data.width + " × " + data.height,
    ...data.styles.map(
      (s) =>
        s.role +
        " · " +
        s.family +
        " " +
        s.size +
        "/" +
        (s.leading || "normal") +
        " · " +
        s.weight +
        " · " +
        s.padding +
        "px inset · " +
        s.radius +
        "px corner · " +
        s.motion +
        "ms · "+s.layout+" · "+s.rect.join(",")+"px · tracking "+s.tracking+" · gap "+s.gap+" · "+s.foreground+" / "+(s.background||"transparent or unknown")+" · "+s.easing+" · blur "+s.blur+(s.shadow?" · shadow":""),
    ),
  ].join("\n");
  for (let c of data.colors) {
    let i = document.createElement("i");
    i.style.background = c;
    i.title = c;
    $("chips").append(i);
  }
  const options=document.createElement("details")
  options.innerHTML="<summary>Choose measurements · palette stays shared</summary>"
  for(const row of data.styles){
    const label=document.createElement("label"),check=document.createElement("input")
    check.type="checkbox";check.style.width="auto";check.checked=true
    check.onchange=()=>row.skip=!check.checked
    label.append(check," "+row.role); options.append(label,document.createElement("br"))
  }
  $("chips").after(options)
  $("send").disabled = false;
}
inspect().catch(
  () =>
    ($("info").textContent =
      "Open an ordinary website and click PinLens again."),
);
$("forget").onclick = async () => {
  await chrome.storage.session.remove("link");
  $("link").value = "";
  $("status").textContent = "Pairing forgotten.";
};
$("send").onclick = async () => {
  const link = $("link").value.trim(),
    m = link.match(/^http:\/\/127\.0\.0\.1:(\d{1,5})\/#([\w-]{43})$/);
  if (!m) {
    $("status").textContent = "Copy the pairing link from your canvas.";
    return;
  }
  $("send").disabled = true;
  try {
    let r = await fetch("http://127.0.0.1:" + m[1] + "/capture", {
      method: "POST",
      redirect: "error",
      credentials: "omit",
      headers: {
        Authorization: "Bearer " + m[2],
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ ...data, styles:data.styles.filter(s=>!s.skip).map(({skip,...r})=>r), note: $("note").value }),
    });
    if (r.status === 403) throw Error();
    let obj = await r.json();
    if (!r.ok) {
      $("status").textContent = obj.error;
      return;
    }
    await chrome.storage.session.set({ link });
    $("status").textContent = obj.duplicate
      ? "Already on the canvas."
      : "Sent to the canvas.";
  } catch {
    $("status").textContent =
      "Check PinLens is running and copy a fresh pairing link.";
  } finally {
    $("send").disabled = false;
  }
};
