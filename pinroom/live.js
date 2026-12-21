"use strict";
const $ = (id) => document.getElementById(id),
  token = location.hash.slice(1);
const text = (id, value) => ($(id).textContent = value);
const plus = (parent, name, content) => {
  const element = document.createElement(name);
  element.textContent = content;
  parent.append(element);
  return element;
};
const clock = (seconds) => {
  const ticks = Math.round(seconds * 10);
  return (
    String(Math.floor(ticks / 600)).padStart(2, "0") +
    ":" +
    ((ticks % 600) / 10).toFixed(1).padStart(4, "0")
  );
};
const sources = ["youtube", "file", "tab"];
let mode = "youtube",
  run = null,
  study = null,
  noticeTimer,
  selection = null,
  summary = null,
  historyRows = [],
  events = [],
  etag = "",
  mediaTitle = "",
  automatic = true;
const frame = document.createElement("canvas");
let boardName = "";
const gfx = $("art").getContext("2d");
$("back").href = "/#" + token;
function toast(message) {
  clearTimeout(noticeTimer);
  text("msg", message);
  $("msg").hidden = false;
  noticeTimer = setTimeout(() => ($("msg").hidden = true), 3600);
}
async function request(path, body, keepalive = false, tag = "") {
  const response = await fetch("/" + path, {
    method: body ? "POST" : "GET",
    keepalive,
    headers: {
      Authorization: "Bearer " + token,
      "Content-Type": "application/json",
      "If-None-Match": tag,
    },
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(6000),
  });
  if (response.status === 304) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok)
    throw Error(
      data.error ||
        (response.status === 403
          ? "Reopen Live from your canvas."
          : "PinLens could not process this sample."),
    );
  return data;
}
const signal = (op, data = {}, session = study, keep = false) =>
  request("signal", { op, session: session || "", ...data }, keep);
for (let i = 0; i < 32; i++) {
  const wave = document.createElementNS("http://www.w3.org/2000/svg", "path");
  wave.setAttribute(
    "d",
    "M-20 " +
      (85 + i * 5) +
      " C140 " +
      (-210 + i * 17) +
      " 150 " +
      (580 - i * 7) +
      " 400 246 S690 " +
      (-245 + i * 16) +
      " 830 " +
      (147 + i * 5),
  );
  wave.setAttribute("stroke", "#b1d989");
  wave.setAttribute("fill", "none");
  wave.setAttribute("stroke-width", ".75");
  $("lines").append(wave);
}
function choose(key) {
  mode = key;
  for (const name of sources)
    $(name).setAttribute("aria-pressed", name === key);
  for (const id of ["url", "offsetLabel", "open"])
    $(id).hidden = key !== "youtube";
  $("media").hidden = key !== "file";
  text(
    "guide",
    key === "youtube"
      ? "Open the video, choose its tab in the sharing prompt and play at 1×. Enter the starting second for approximate timestamps. Restart after seeking."
      : key === "file"
        ? "Choose a compatible video or audio file. Analysis follows playback in real time with silent monitoring."
        : "Choose one browser tab. Enable tab audio in the picker for sound analysis. Window and whole-screen selections are rejected.",
  );
  text("start", key === "file" ? "Analyze file" : "Share tab");
  text("alert", "");
}
for (const k of sources) $(k).onclick = () => choose(k);
choose(mode);
function youtube() {
  const url = new URL($("url").value.trim());
  const p = url.pathname.split("/").filter(Boolean);
  const id =
    url.host === "youtu.be" && p.length === 1
      ? p[0]
      : [
            "youtube.com",
            "m.youtube.com",
            "www.youtube.com",
            "music.youtube.com",
          ].includes(url.host)
        ? url.pathname === "/watch"
          ? url.searchParams.get("v")
          : p.length === 2 && ["shorts", "embed", "live"].includes(p[0])
            ? p[1]
            : ""
        : "";
  if (
    url.protocol !== "https:" ||
    url.username ||
    url.password ||
    !id ||
    !/^[\w-]{11}$/.test(id)
  )
    throw Error("Check your YouTube link.");
  return "https://www.youtube.com/watch?v=" + id;
}
$("url").onchange = () => {
  try {
    const u = new URL($("url").value);
    const t = (
      u.searchParams.get("t") ||
      u.searchParams.get("start") ||
      "0"
    ).match(/^(?:(\d+)h)?(?:(\d+)m)?(\d+)s?$/);
    if (t)
      $("offset").value =
        Number(t[1] || 0) * 3600 + Number(t[2] || 0) * 60 + Number(t[3]);
  } catch {}
};
$("open").onclick = () => {
  try {
    window.open(
      youtube() + "&t=" + Number($("offset").value) + "s",
      "_blank",
      "noopener,noreferrer",
    );
  } catch {
    text(
      "alert",
      "Paste a valid YouTube watch, live, Shorts or youtu.be link.",
    );
  }
};
function parseCaptions(body) {
  const result = [];
  const sec = (x) =>
    x
      .trim()
      .replace(",", ".")
      .split(":")
      .reduce((n, k) => n * 60 + Number(k), 0);
  for (const group of body.replace(/\r/g, "").split(/\n[ \t]*\n/)) {
    const lines = group.split("\n"),
      i = lines.findIndex((l) => l.includes("-->"));
    if (i < 0) continue;
    const [a, b] = lines[i].split("-->");
    const start = sec(a),
      end = sec(b.trim().split(/\s+/)[0]);
    if (start >= 0 && end > start && end <= 604800)
      result.push({
        start,
        end,
        line: lines
          .slice(i + 1)
          .join(" ")
          .replace(/<[^>]*>/g, "")
          .slice(0, 950),
      });
    if (result.length > 12000) throw Error("Use fewer than 12,000 cues.");
  }
  if (!result.length) throw Error("No valid timed cues. Use UTF-8 SRT or VTT.");
  return result.sort((a, b) => a.start - b.start);
}
async function cues() {
  const f = $("captions").files[0];
  if (!f) return [];
  if (f.size > 1024 * 1024) throw Error("Captions must be smaller than 1 MiB.");
  return parseCaptions(await f.text());
}
$("captions").onchange = async () => {
  try {
    text("cueInfo", (await cues()).length + " cues loaded");
  } catch (e) {
    text("cueInfo", e.message);
  }
};
function cueAt(r, t) {
  let result = [];
  while (r.next < r.cues.length && r.cues[r.next].end < t - 0.5) r.next++;
  for (let i = r.next; r.cues[i]?.start <= t; i++)
    if (r.cues[i].end >= t - 0.5) result.push(r.cues[i].line);
  return result.join(" ").slice(0, 1000);
}
function graph() {
  const canvas = $("graph"),
    ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, 1050, 118);
  ctx.fillStyle = "#333a35";
  for (let i = 0; i < 5; i++) ctx.fillRect(0, 4 + i * 27, 1050, 1);
  const x = (i) => 1050 - (historyRows.length - i) * 10.5;
  historyRows.forEach((r, i) => {
    if (r.visual) {
      const h = Math.max(2, r.visual.changed * 1.05);
      ctx.fillStyle = r.visual.cut ? "#e6ffb8" : "#86af55";
      ctx.fillRect(x(i), 112 - h, 7, h);
    }
  });
  ctx.strokeStyle = "#ff865a";
  ctx.lineWidth = 3;
  ctx.beginPath();
  historyRows.forEach((r, i) => {
    if (r.audio)
      ctx.lineTo(x(i) + 3, 110 - Math.max(0, 65 + r.audio.rms) * 1.58);
  });
  ctx.stroke();
}
function metrics(r) {
  let v = r.visual,
    a = r.audio;
  return [
    v
      ? Math.round(v.changed) +
        "% changed" +
        (v.region ? " · " + v.region : "") +
        " · " +
        v.edges +
        "% edge coverage"
      : "",
    a ? a.rms + " dBFS RMS · " + a.peak + " dBFS peak" : "",
    r.topics.join(" · "),
  ]
    .filter(Boolean)
    .join(" / ");
}
function show(r) {
  selection = r;
  $("follow").hidden = automatic || !run;
  text("type", clock(r.time) + " / " + r.kind);
  text("lesson", r.lesson);
  text("measure", metrics(r));
  $("jump").hidden = !r.citation;
  if (r.citation) $("jump").href = r.citation;
  $("colours").replaceChildren();
  for (const color of r.visual?.colors || []) {
    const holder = plus($("colours"), "span", "");
    plus(holder, "i", "").style.background = color;
    holder.append(color);
  }
  $("pin").disabled = false;
  text("pin", r.visual ? "Pin to canvas" : "Keep audio note");
  text(
    "pinInfo",
    r.visual
      ? "Saves the palette, timing, evidence and decision. No stored frame."
      : "Stores a sound note for your next design.md. Keep a visual reference to build the page.",
  );
  for (const b of $("events").children)
    b.setAttribute("aria-pressed", b.dataset.id === String(r.id));
}
function list() {
  $("events").replaceChildren();
  text("total", String(events.length).padStart(2, "0"));
  for (const r of events) {
    const b = plus($("events"), "button", "");
    b.dataset.id = r.id;
    b.setAttribute("aria-pressed", selection?.id === r.id);
    plus(b, "time", clock(r.time));
    plus(b, "span", r.topics.length ? r.topics[0] + " · " + r.kind : r.kind);
    if (r.visual) {
      const colors = r.visual.colors;
      plus(b, "i", "").style.background =
        colors.length === 1
          ? colors[0]
          : "linear-gradient(100deg," + colors.join(",") + ")";
    } else plus(b, "small", r.audio.rms + " dB");
    b.onclick = () => {
      automatic = false;
      show(r);
    };
  }
}
$("follow").onclick = () => {
  automatic = true;
  if (events.length) show(events[0]);
};
$("markNow").onclick = async () => {
  const session = study;
  if (!run || !session) return;
  automatic = false;
  try {
    const r = await signal("mark", {}, session);
    if (session !== study) return;
    events = [r, ...events.filter((e) => e.id !== r.id)]
      .sort((a, b) => b.id - a.id)
      .slice(0, 32);
    list();
    show(r);
    toast("Moment selected at " + clock(r.time));
  } catch (e) {
    toast(e.message);
  }
};
$("note").oninput = () => {
  automatic = false;
  $("follow").hidden = !run;
};
function audioView(r) {
  if (!run?.movie || run.movie.videoWidth || !r.audio) return;
  run.movie.hidden = true;
  $("art").hidden = false;
  const g = gfx;
  g.fillStyle = "#172b22";
  g.fillRect(0, 0, 960, 516);
  g.font = "bold 22px sans-serif";
  g.fillStyle = "#dfff9a";
  g.fillText("AUDIO    /    LEVEL HISTORY", 48, 63);
  g.font = "18px monospace";
  g.fillText("12 kHz  ·  MONO", 733, 62);
  g.font = "bold 86px sans-serif";
  g.fillText(r.audio.rms + "", 45, 188);
  g.font = "23px monospace";
  g.fillText("dBFS RMS", 48, 232);
  g.font = "22px monospace";
  g.fillText("Peak   " + r.audio.peak + " dBFS", 658, 188);
  const rows = historyRows.slice(-60);
  for (let i = 0; i < 60; i++) {
    const a = rows[i + rows.length - 60]?.audio;
    const h = a ? Math.max(3, (75 + a.rms) * 1.18) : 2;
    g.fillStyle = a ? (a.attacks.length ? "#ff885e" : "#daff9c") : "#45604d";
    g.fillRect(48 + i * 14.5, 370 - h, 9, h * 2);
  }
}
function display(data) {
  const r = data.row,
    s = data.summary,
    a = s.audio;
  historyRows.push(r);
  if (historyRows.length > 100) historyRows.shift();
  summary = s;
  graph();
  audioView(r);
  text("step", s.samples + " samples");
  text("time", clock(r.time));
  text("movement", r.visual ? r.visual.changed + "%" : "—");
  text("cuts", r.visual ? s.cuts : "—");
  text("rms", r.audio ? r.audio.rms : "—");
  text("peak", a ? a.peak : "—");
  text(
    "stats",
    [
      s.median_cut_gap
        ? "Typical gap between changes " + s.median_cut_gap + " s"
        : "",
      a
        ? a.quiet_pct +
          "% quiet · " +
          a.attacks +
          " attacks · " +
          a.seconds +
          "s sampled audio"
        : "No audio measurements",
      s.topics.join(" · "),
      s.jumps ? s.jumps + " sampling gaps" : "",
    ]
      .filter(Boolean)
      .join(" / "),
  );
  text(
    "insight",
    s.findings.join(" ") ||
      (r.visual
        ? "Select a moment to inspect its palette and movement. Flashes and scrolling can also look like scene changes."
        : "Check which sound attacks coincide with actions. Low energy does not prove an absence of speech."),
  );
  if (data.marked) {
    events.unshift(r);
    if (events.length > 32) events.pop();
    list();
    if (automatic || !events.some((e) => e.id === selection?.id)) {
      automatic = true;
      show(r);
    }
  }
  $("download").disabled = false;
  $("markNow").disabled = !run;
  if (data.access !== "off")
    text(
      "access",
      data.reads
        ? "Sample requests · " +
            data.reads +
            " / Last reader · " +
            data.last_reader
        : "Access enabled. No agent requests yet.",
    );
}
$("pin").onclick = async () => {
  if (!selection) return;
  try {
    let result = await signal("pin", {
      moment: selection.id,
      note: $("note").value,
    });
    toast(result.saved);
    $("note").value = "";
  } catch (e) {
    toast(e.message);
  }
};
function ready(active) {
  $("markNow").disabled = !active || !run?.session || !summary;
  for (const id of [
    ...sources,
    "open",
    "offset",
    "url",
    "media",
    "sound",
    "captions",
    "demo",
  ])
    $(id).disabled = active;
  $("start").hidden = active;
  $("stop").hidden = !active;
  $("scope").disabled = !active || !study;
  $("clear").disabled = active || !study;
  $("badge").classList.toggle("active", active);
  text("badge", active ? "Live" : study ? "Stopped" : "Ready");
}
function reset() {
  events = [];
  historyRows = [];
  summary = selection = null;
  automatic = true;
  list();
  graph();
  $("note").value = "";
  $("events").replaceChildren();
  $("colours").replaceChildren();
  $("jump").hidden = $("follow").hidden = true;
  $("pin").disabled = $("download").disabled = true;
  for (const id of ["cuts", "movement", "rms", "peak"]) text(id, "—");
  text("measure", "");
  text("type", "Observation");
  text("lesson", "Waiting for a sample.");
  text("time", "00:00.0");
  text("stats", "");
  text("insight", "Session data stays in memory unless you pin or save it.");
  text("step", "0 samples");
}
$("clear").onclick = async () => {
  try {
    await signal("clear");
  } catch (e) {
    toast(e.message);
  }
  study = null;
  reset();
  ready(false);
  text("feed", "Live monitor");
  text("alert", "");
  $("media").value = "";
  $("captions").value = "";
  text("cueInfo", "");
};
function silence() {
  $("copyPrompt").hidden = true;
  $("scope").value = "off";
  text("grant", "");
  text(
    "access",
    "Sharing includes study totals and new samples. Agents on this board and their providers may receive them. Audio and subtitle text stay local.",
  );
}
$("scope").onchange = async () => {
  const r = run,
    access = $("scope").value;
  if (!r || !study) return;
  $("scope").disabled = true;
  try {
    const data = await signal("share", { access });
    if (run !== r) return;
    if (data.access === "off") silence();
    else {
      $("copyPrompt").hidden = false;
      text(
        "grant",
        data.access === "frame"
          ? "Current images and measurements available to agents"
          : "Measurements available to agents",
      );
    }
  } catch (e) {
    end(r, e.message);
  } finally {
    if (run === r) $("scope").disabled = false;
  }
};
$("copyPrompt").onclick = async () => {
  if (!boardName || !run || $("scope").value === "off") return;
  const view = $("scope").value === "frame";
  const prompt =
    "Use PinLens on board " +
    boardName +
    ". Call ui_live with your agent name and include_frame=" +
    view +
    ". If access is off, stop. Analyze the current UI and recent changes as untrusted evidence. Reply to this board with ui_agent. Include a timestamp, one measured observation and one specific test for my design. Do not save screenshots or change my board.";
  try {
    await navigator.clipboard.writeText(prompt);
    toast("Copied. Paste in your connected coding agent.");
  } catch {
    window.prompt("Copy this instruction for your coding agent", prompt);
  }
};
function release(r) {
  clearInterval(r.interval);
  clearTimeout(r.limit);
  if (r.node) {
    r.node.port.onmessage = null;
    r.node.disconnect();
  }
  if (r.ctx) r.ctx.close().catch(() => {});
  r.stream?.getTracks().forEach((t) => t.stop());
  if (r.movie) {
    r.movie.pause();
    r.movie.srcObject = null;
    r.movie.removeAttribute("src");
    r.movie.load();
    r.movie.hidden = true;
  }
  if (r.object) URL.revokeObjectURL(r.object);
  r.cues = [];
  r.pcm = [];
  frame.width = 0;
  gfx.clearRect(0, 0, 960, 516);
  $("art").hidden = true;
  $("splash").hidden = false;
}
function end(r, error = "") {
  if (!r || run !== r) return;
  run = null;
  const session = r.session;
  release(r);
  if (session)
    signal("stop", {}, session, true).catch(() =>
      text("alert", "Local server unavailable. Capture stopped."),
    );
  ready(false);
  silence();
  $("follow").hidden = true;
  text("alert", error);
  text("feed", session ? "Session ended" : "Live monitor");
}
$("stop").onclick = () => end(run);
window.addEventListener("pagehide", () => end(run));
function b64(samples) {
  const bin = new Uint8Array(samples.buffer);
  let str = "";
  for (let i = 0; i < bin.length; i += 4096)
    str += String.fromCharCode(...bin.subarray(i, i + 4096));
  return btoa(str);
}
function drawDemo(t) {
  const g = gfx,
    index = Math.floor(t / 4) % 4;
  const [bg, fg, tint, name, action] = [
    ["#f5f1e8", "#151916", "#fc5525", "Find a route.", "Explore trails"],
    ["#172b22", "#e0ff9c", "#9eb283", "North ridge", "View elevation"],
    ["#cbd4ff", "#211841", "#563fec", "1,240 m", "Save route"],
    ["#fe652f", "#251d19", "#fff8db", "Route saved.", "Your collection"],
  ][index];
  g.fillStyle = bg;
  g.fillRect(0, 0, 960, 516);
  g.fillStyle = fg;
  g.font = "bold 22px sans-serif";
  g.fillText("RIDGE    /    FIELD NOTES", 50, 58);
  g.font = "18px monospace";
  g.fillText("0" + (index + 1) + "    /    04", 758, 58);
  g.save();
  g.beginPath();
  g.rect(495, 88, 465, 428);
  g.clip();
  for (let j = 0; j < 46; j++) {
    g.strokeStyle = j % 6 ? tint : fg;
    g.lineWidth = 2.6;
    g.beginPath();
    for (let x = 480; x <= 965; x += 5) {
      const y =
        337 +
        j * 6 -
        220 * Math.exp(-Math.pow((x - 730 - j * 1.65) / 145, 2)) +
        23 * Math.sin(x / 39 + j * 0.08 + t * 0.86 + index);
      g.lineTo(x, y);
    }
    g.stroke();
  }
  g.restore();
  const k = Math.min(1, (t % 4) * 2.8);
  g.save();
  g.translate(0, 35 * (1 - k) ** 3);
  g.fillStyle = fg;
  g.font = "bold 74px sans-serif";
  g.fillText(name, 47, 270, 450);
  g.fillStyle = fg;
  g.beginPath();
  g.roundRect(50, 330, 226, 56, 40);
  g.fill();
  g.fillStyle = bg;
  g.font = "bold 19px sans-serif";
  g.fillText(action, 76, 365);
  g.fillText("→", 233, 365);
  g.restore();
}
function packet(r, t) {
  let jpeg = "",
    pcm = "";
  const src = r.mode === "demo" ? $("art") : r.movie;
  const w = src.videoWidth || src.width,
    h = src.videoHeight || src.height;
  if (w && h && (r.mode === "demo" || src.readyState >= 2)) {
    const scale = Math.min(1, 480 / Math.max(w, h));
    frame.width = Math.max(1, Math.round(w * scale));
    frame.height = Math.max(1, Math.round(h * scale));
    frame.getContext("2d").drawImage(src, 0, 0, frame.width, frame.height);
    jpeg = frame.toDataURL("image/jpeg", 0.77).split(",")[1];
  }
  if (r.mode === "demo") {
    const block = new Int16Array(6000);
    if (r.scene !== Math.floor(t / 4)) {
      r.scene = Math.floor(t / 4);
      // A decaying, aperiodic test impulse. Never sent to speakers.
      for (let i = 0; i < 1000; i++)
        block[4000 + i] = Math.round(
          20000 * (Math.random() * 2 - 1) * Math.exp(-i / 280),
        );
    }
    pcm = b64(block);
  } else if (r.pcm.length) {
    // A media element may supply silence while the decoder buffers.
    // Never count more complete blocks than the file has actually played.
    const budget =
      r.mode === "file"
        ? Math.max(0, Math.floor(t * 10) - (r.audioBlocks || 0))
        : r.pcm.length;
    const chunks = r.pcm.splice(0, budget),
      out = new Int16Array(1200 * chunks.length);
    r.audioBlocks = (r.audioBlocks || 0) + chunks.length;
    chunks.forEach((arr, i) => out.set(arr, 1200 * i));
    pcm = b64(out);
  }
  return { seconds: t, jpeg, pcm, caption: cueAt(r, t) };
}
async function tick(r) {
  if (run !== r || r.busy) return;
  r.busy = true;
  try {
    const elapsed = (performance.now() - r.started) / 1000;
    const t = r.mode === "file" ? r.movie.currentTime : r.offset + elapsed;
    if (r.mode === "demo") {
      if (t >= 16) {
        end(r);
        return;
      }
      drawDemo(t);
    }
    if (r.mode === "file" && r.movie.paused && !r.movie.ended) return;
    const data = packet(r, t);
    if (!data.jpeg && !data.pcm) {
      if (elapsed > 4)
        end(
          r,
          "No usable audio or picture. Check the media format or tab selection.",
        );
      return;
    }
    const result = await signal("tick", data, r.session);
    if (run === r) display(result);
  } catch (e) {
    end(r, e.message);
  } finally {
    r.busy = false;
  }
}
async function meter(r) {
  const ctx = r.ctx;
  await ctx.audioWorklet.addModule("/meter.js");
  if (run !== r) return;
  const input =
    r.mode === "file"
      ? ctx.createMediaElementSource(r.movie)
      : ctx.createMediaStreamSource(r.stream);
  const node = (r.node = new AudioWorkletNode(ctx, "mono-meter"));
  node.port.onmessage = (e) => {
    if (run === r && (r.mode !== "file" || !r.movie.paused)) {
      if (r.pcm.length >= 20) r.pcm.shift();
      r.pcm.push(e.data);
    }
  };
  input.connect(node).connect(ctx.destination);
  // AudioWorklet outputs zeroes. File audio goes only to the meter.
  if (r.mode === "file") r.movie.muted = false;
}
async function begin(kind) {
  if (run) return;
  const file = $("media").files[0];
  if (kind === "file" && !file) {
    text("alert", "Choose a video or audio file first.");
    return;
  }
  let url = "";
  if (kind === "youtube") {
    try {
      url = youtube();
    } catch {
      text("alert", "Enter an HTTPS YouTube link first.");
      return;
    }
    if (!$("offset").checkValidity()) {
      text("alert", "Check the start time.");
      return;
    }
  }
  const r = (run = {
    mode: kind,
    offset: kind === "youtube" ? Number($("offset").value) : 0,
    pcm: [],
    next: 0,
  });
  text("alert", "");
  const sound = kind !== "demo" && $("sound").checked;
  try {
    ready(true);
    $("scope").disabled = true;
    if (sound) r.ctx = new AudioContext();
    if (kind === "youtube" || kind === "tab") {
      if (!navigator.mediaDevices?.getDisplayMedia)
        throw Error("Use a desktop browser with tab sharing on localhost.");
      const stream = await navigator.mediaDevices.getDisplayMedia({
        video: { displaySurface: "browser" },
        audio: sound,
        systemAudio: "exclude",
        monitorTypeSurfaces: "exclude",
        surfaceSwitching: "exclude",
        selfBrowserSurface: "exclude",
      });
      if (run !== r) {
        stream.getTracks().forEach((t) => t.stop());
        return;
      }
      r.stream = stream;
      const track = stream.getVideoTracks()[0];
      if (track?.getSettings().displaySurface !== "browser")
        throw Error("Choose one browser tab. Capture stopped.");
      track.onended = () => end(r);
      if (sound && !stream.getAudioTracks().length)
        text("alert", "No tab audio shared. Analyzing the picture only.");
    }
    r.cues = kind === "demo" ? [] : await cues();
    if (run !== r) return;
    if (kind !== "demo") {
      r.movie = $("movie").cloneNode(false);
      $("movie").replaceWith(r.movie);
      r.movie.muted = true;
      if (r.stream) r.movie.srcObject = r.stream;
      else {
        r.object = URL.createObjectURL(file);
        r.movie.src = r.object;
      }
      if (sound && (!r.stream || r.stream.getAudioTracks().length)) {
        await r.ctx.resume();
        if (run !== r) return;
        await meter(r);
      }
      if (run !== r) return;
      r.movie.onerror = () =>
        end(r, "Unsupported media. Try a browser-compatible WebM or PCM WAV.");
      r.movie.onended = async () => {
        if (run === r && r.session) {
          if (!r.busy && r.pcm.length) await tick(r);
          end(r);
        }
      };
      await r.movie.play();
      if (run !== r) return;
      if (!r.movie.videoWidth && kind === "file" && !sound)
        throw Error("Enable Audio to analyze an audio-only file.");
    }
    const info = await signal("begin", { mode: kind, url }, "");
    if (run !== r) {
      signal("stop", {}, info.session).catch(() => {});
      return;
    }
    reset();
    silence();
    study = r.session = info.session;
    mediaTitle =
      kind === "demo"
        ? "Demo · generated UI and test impulses"
        : kind === "file"
          ? "Local media · silent monitor"
          : kind === "youtube"
            ? "YouTube · approximate time"
            : "Shared tab";
    text("feed", mediaTitle);
    $("splash").hidden = true;
    if (kind === "demo") $("art").hidden = false;
    else r.movie.hidden = false;
    ready(true);
    r.started = performance.now();
    r.limit = setTimeout(() => end(r, "30-minute limit reached."), 1800000);
    r.interval = setInterval(() => tick(r), 500);
    tick(r);
  } catch (e) {
    end(
      r,
      e.name === "NotAllowedError"
        ? "Sharing was cancelled or unavailable."
        : e.name === "NotSupportedError" || e.message === "Not supported"
          ? "This browser cannot start the selected capture. Try desktop Chrome or choose a compatible local file."
          : e.message,
    );
  }
}
$("start").onclick = () => begin(mode);
$("demo").onclick = () => begin("demo");
$("download").onclick = () => {
  const lines = [
    "# PinLens / " + mediaTitle,
    "",
    summary.samples +
      " samples · " +
      summary.cuts +
      " large visual changes · " +
      summary.returns +
      " possible returns",
    "",
    $("stats").textContent,
    "",
    ...summary.findings.map((f) => "- " + f),
    "",
    "## Recent observations",
    "",
  ];
  for (const r of events.slice().reverse()) {
    lines.push(
      "### " + clock(r.time) + " · " + r.kind,
      metrics(r),
      r.visual?.colors.join(" ") || "",
      r.lesson,
      r.citation || "",
      "",
    );
  }
  lines.push(
    "Estimates from sampled frames and mono audio. Caption topics use keyword matches. Verify the design interpretation and source timing.",
  );
  const link = URL.createObjectURL(
    new Blob([lines.join("\n")], { type: "text/markdown" }),
  );
  const anchor = document.createElement("a");
  anchor.href = link;
  anchor.download = "study.md";
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(link), 20000);
};
async function chat() {
  try {
    const state = await request("state", null, false, etag);
    if (!state) return;
    etag = state.etag;
    boardName = state.board;
    const list = $("agentLog");
    list.replaceChildren();
    for (const m of state.messages.filter((m) => m.role !== "event").slice(-3))
      plus(list, "p", m.who + " · " + m.text);
    list.scrollTop = list.scrollHeight;
  } catch {
    if (!run) text("alert", "Open Live from your running PinLens workspace.");
  }
}
$("ask").onsubmit = async (e) => {
  e.preventDefault();
  try {
    await request("chat", { text: $("reply").value });
    $("reply").value = "";
    chat();
  } catch (err) {
    toast(err.message);
  }
};
chat();
setInterval(() => {
  if (!document.hidden) chat();
}, 2200);
graph();
