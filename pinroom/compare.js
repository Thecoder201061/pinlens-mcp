"use strict";
(() => {
  const panel = $("comparePanel"),
    preview = $("mock37");
  let refs,
    review,
    rev,
    brief,
    model,
    seq = 0,
    phone = false,
    proposed = true;
  const status = (t) => ($("feedback37").textContent = t);
  function resize() {
    const frame = $("frame37"),
      width = phone ? 390 : 1200,
      scale = Math.min(1, frame.clientWidth / width);
    if (!scale) return;
    preview.style.width = width + "px";
    preview.style.height = Math.ceil(frame.clientHeight / scale) + "px";
    preview.style.transform = "scale(" + scale + ") translateX(-50%)";
  }
  new ResizeObserver(resize).observe($("frame37"));
  function compareSources() {
    const box = $("sourcePair");
    box.replaceChildren();
    const chosen = [];
    for (const [index, c] of refs.slice(0, 2).entries()) {
      const col = make("div", box, "");
      const select = make("select", col, "");
      select.setAttribute("aria-label", "Source " + (index ? "B" : "A"));
      for (const ref of refs) {
        const opt = make("option", select, ref.title);
        opt.value = ref.id;
      }
      select.value = c.id;
      const palette = make("div", col, "", "stripes"),
        detail = make("small", col, "");
      function paint() {
        const card = refs.find((x) => x.id === select.value),
          v = card.study;
        chosen[index] = card;
        palette.replaceChildren();
        for (const hex of card.colors) {
          const chip = make("i", palette, "");
          chip.style.background = hex;
          chip.title = hex;
        }
        detail.textContent = v
          ? [
              v.seconds.toFixed(2) + "s",
              v.change + "% changed",
              v.peak == null ? "" : v.peak + " dBFS",
              ...v.topics,
            ]
              .filter(Boolean)
              .join(" · ")
          : card.width + " × " + card.height + " · " + card.kind;
        if (chosen.length < 2) return;
        const [a, b] = chosen,
          parts = [];
        if (a.id === b.id) {
          $("delta37").textContent = "Select another source to compare.";
          return;
        }
        const common = a.colors.filter((c) =>
          b.colors.some((d) => c.toLowerCase() === d.toLowerCase()),
        );
        parts.push(common.length + " exact colour matches");
        if (a.study && b.study) {
          const delta = (v) => (v > 0 ? "+" : "") + v.toFixed(1);
          parts.push(
            "Edge coverage " + delta(b.study.edges - a.study.edges) + " points",
          );
          if (a.study.peak != null && b.study.peak != null)
            parts.push("Peak " + delta(b.study.peak - a.study.peak) + " dB");
        }
        for (const role of ["heading", "body"]) {
          const x = a.styles.find((r) => r.role === role),
            y = b.styles.find((r) => r.role === role);
          if (x && y) parts.push(role + " " + x.size + " → " + y.size + "px");
        }
        $("delta37").textContent = "A → B · " + parts.join(" · ");
      }
      select.onchange = paint;
      paint();
    }
    if (refs.length === 1)
      $("delta37").textContent = "Keep a second reference to compare.";
  }
  function show() {
    if (!model) return;
    const m = proposed ? model.proposed : model.baseline;
    preview.srcdoc = proposed ? model.html : model.original;
    const row = $("ratings37");
    row.replaceChildren();
    for (const item of [
      "Text " + m.bodyContrast.toFixed(2) + ":1",
      "Button " + m.actionContrast.toFixed(2) + ":1",
      m.gap + "px gap",
      m.motion + "ms reveal",
    ])
      make("span", row, item);
    const names = {
      surface: "Page",
      accent: "Action",
      body: "Body",
      weight: "Weight",
      gap: "Gap",
      motion: "Reveal",
      inset: "Padding",
      radius: "Radius",
      fluid: "Responsive size",
      heading: "Headline",
      family: "Typeface",
      easing: "Easing",
      tracking: "Tracking",
      leading: "Line height",
    };
    const diffs = Object.entries(model.changes)
      .filter(([k]) => names[k])
      .map(([k, [a, b]]) => {
        const unit =
          k === "motion"
            ? "ms"
            : [
                  "heading",
                  "gap",
                  "inset",
                  "radius",
                  "tracking",
                  "body",
                ].includes(k)
              ? "px"
              : "";
        return names[k] + " " + a + unit + " → " + b + unit;
      });
    $("diff37").textContent = proposed
      ? [...m.repairs, ...diffs].join(" · ") ||
        "Choose a source to see how it affects the design."
      : "Board defaults before your choices.";
    $("default37").setAttribute("aria-pressed", !proposed);
    $("mix37").setAttribute("aria-pressed", proposed);
    $("approve37").disabled = !proposed;
    status(
      proposed
        ? Object.keys(review.picks).length +
            " overrides · Approval writes design.md and preview.html"
        : "Switch to Proposed to approve.",
    );
    resize();
  }
  function controls() {
    const box = $("decisions");
    box.replaceChildren();
    for (const [name, title] of Object.entries(model.roles)) {
      const label = make("label", box, title),
        sel = make("select", label, "");
      sel.id = "pick-" + name;
      make("option", sel, "Board default").value = "";
      for (const [key, item] of Object.entries(model.options[name])) {
        const ref = refs.find((c) => c.id === item.source);
        make(
          "option",
          sel,
          item.label + " · " + ref.title + " · " + item.kind,
        ).value = key;
      }
      sel.disabled = !Object.keys(model.options[name]).length;
      sel.value = review.picks[name] || "";
      sel.onchange = () => {
        if (sel.value) review.picks[name] = sel.value;
        else delete review.picks[name];
        proposed = true;
        refresh();
      };
    }
  }
  async function refresh(first = false) {
    const ticket = ++seq;
    $("approve37").disabled = true;
    model = null;
    status("Calculating…");
    try {
      const result = await req("compare", { rev, brief, review });
      if (ticket !== seq || !panel.open) return;
      model = result;
      if (first) controls();
      show();
    } catch (err) {
      if (ticket === seq) status(err.message);
    }
  }
  $("compare").onclick = () => {
    if (!state) return;
    refs = state.cards.filter((c) => c.keep);
    if (!refs.length) {
      say("Keep a reference or try the sample board first.");
      return;
    }
    const form = $("brief");
    if (!form.checkValidity()) {
      tab("form");
      form.reportValidity();
      return;
    }
    brief = Object.fromEntries(new FormData(form));
    brief.items = brief.items
      .split("\n")
      .map((t) => t.trim())
      .filter(Boolean);
    rev = state.rev;
    review = structuredClone(state.review || {});
    review.picks ??= {};
    $("why37").value = review.reason || "";
    $("decisions").replaceChildren();
    $("ratings37").replaceChildren();
    $("diff37").textContent = "";
    preview.srcdoc = "";
    proposed = true;
    compareSources();
    panel.showModal();
    $("mixGrid").scrollTop = 0;
    refresh(true);
  };
  $("dismiss").onclick = () => panel.close();
  panel.onclose = () => {
    seq++;
    preview.srcdoc = "";
    model = null;
  };
  $("resetPicks").onclick = () => {
    review = { picks: {} };
    $("why37").value = "";
    proposed = true;
    refresh(true);
  };
  $("mix37").onclick = () => {
    proposed = true;
    show();
  };
  $("default37").onclick = () => {
    proposed = false;
    show();
  };
  for (const id of ["large37", "small37"])
    $(id).onclick = () => {
      phone = id === "small37";
      $("small37").setAttribute("aria-pressed", phone);
      $("large37").setAttribute("aria-pressed", !phone);
      resize();
    };
  $("approve37").onclick = async () => {
    if (!model || !proposed) return;
    $("approve37").disabled = true;
    try {
      review.reason = $("why37").value.trim();
      await req("approve", { rev, brief, review });
      dirty = false;
      panel.close();
      await read(true);
      tab("form");
      $("out").scrollIntoView({ block: "nearest" });
      say("Choices saved · Preview ready");
    } catch (err) {
      status(err.message);
    }
  };
})();
