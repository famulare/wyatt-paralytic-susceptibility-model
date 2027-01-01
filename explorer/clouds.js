// Keep assignments stable as studies are added. Give the strongest contrasts
// to studies sharing a panel. Labels describe the samples in these views.
const studyInk = {
  portugal: ["Portugal", "#1263b5"],
  xinjiang: ["Xinjiang", "#c24c0a"],
  al_apulia_1991_emigrant_sero: ["Apulia", "#a52872"],
  it_florence_2018_sero: ["Florence", "#007955"],
  ru_national_2007_2015_serosurveys: ["Russia", "#7552b6"],
  us_st_paul_1954_wpv3: ["St. Paul Island", "#9b7600"],
  mexico: ["Mexico", "#9e3951"],
  moscow: ["Moscow", "#8c204f"],
  hadera: ["Israel", "#937000"],
  cd_leopoldville_1958_1960_chat: ["Léopoldville", "#0089a3"],
  co_andes_1958_cox: ["Andes, Colombia", "#4f65c0"],
  de_frg_1978_1986_serosurvey: ["Germany · Maass", "#008063"],
  de_national_1993_2006_rki_serosurvey: ["Germany · KiGGS", "#6443a8"],
  jp_national_1961_1965_sabin_jlprc: ["Japan · 1961", "#cf5014"],
  jp_national_1971_2012_vapp: ["Japan · 2007", "#423840"],
  hu_national_1961_1991_mopv_vapp: ["Hungary", "#1c669b"],
  su_national_1958_1961_sabin_chumakov: ["USSR · 1959", "#bd501c"],
  br_saopaulo_1979_1981_wpv: ["São Paulo", "#006e56"],
  fr_national_1954_1961_wpv: ["France", "#8c204f"],
  global_who_monograph26_1900_1954_wpv: ["Canada", "#6547aa"],
  global_who_surveillance_1953_wpv: ["Israel · 1950–51", "#7552b6"],
  il_national_1952_1959_wpv: ["Israel · 1954–58", "#bd5012"],
  nl_national_1924_1956_wpv: ["Netherlands", "#1263b5"],
  pl_national_1959_1961_chat_fox: ["Poland", "#008063"],
};
let colorByStudy = true;

function ink(k) {
  return studyInk[k]?.[1] || "#285775";
}
function studyLegend(rows, id) {
  const keys = [...new Set(rows.filter((r) => id === r.p.cloud.panel).map((r) => r.k))];
  const label = (k) => studyInk[k]?.[0] || studies[k].info[0];
  return `<div class="studyKey" role="group" aria-label="Highlight a study">${keys
    .sort((a, b) => label(a).localeCompare(label(b)))
    .map(
      (k) =>
        `<button data-study="${esc(k)}" style="--study:${ink(k)}" aria-pressed="false">${esc(label(k))}</button>`,
    )
    .join("")}</div>`;
}

// Reuse study marks and their original point indices. Only reviewed cohorts link.
const cloudPages = {
  incidence: {
    title: "Annual polio incidence by age",
    topic: "residents",
    intro: "Cases reported per 100,000 residents in one year.",
    sections: [["Annual rates", ["paralytic", "clinical"]]],
    note: "Reporting practices and case definitions vary. The broader clinical series can include paralytic cases. Some populations appear as both totals and subgroups. For Israel in 1954–56 the table names the total population, but its totals match rates reported for Jewish residents alone.",
  },
  antibodies: {
    title: "Polio antibodies by age",
    topic: "prevalence",
    intro: "Percent testing positive or negative at each survey threshold.",
    sections: [
      ["Positive at 1:8", ["pos8-1", "pos8-2", "pos8-3"]],
      ["Positive at 1:4", ["pos4-1", "pos4-2", "pos4-3"]],
      ["Positive for all three types", ["all8", "all4"]],
      ["Negative at 1:4", ["neg4-1", "neg4-2", "neg4-3"]],
      ["Negative for all three types", ["none4"]],
    ],
    note: "Samples and assays differ. Portuguese national and regional estimates overlap. The German Maass surveys show two assay timings on the same sera at 1:4 serum dilution (1:8 after mixing).",
  },
};
const panelName = (id) =>
  ({
    clinical: "Clinical notifications",
    paralytic: "Paralytic cases",
    all8: "At 1:8",
    all4: "At 1:4",
    none4: "At 1:4",
  })[id] || "Type " + id.at(-1);
function cloudFor(p) {
  return p.cloud && (p.field === "reported_pct" ? "antibodies" : "incidence");
}
function cloudLink(p, i) {
  return "#compare/" + cloudFor(p) + "/" + p.id + "/" + (i + 1);
}
function cloudRows(name) {
  return figureRows().filter(({ p }) => cloudFor(p) === name);
}
function cloudCounts(rows) {
  const n = new Set(rows.map((r) => r.k)).size;
  return n + (n === 1 ? " study" : " studies") + " · " + rows.length + " series";
}
function cloudEntries(topic) {
  return entries(cloudPages)
    .filter(([, v]) => !topic || v.topic === topic)
    .map(
      ([name, v]) =>
        `<a class="entry" href="#compare/${name}"><span>${v.title}<small>${cloudCounts(cloudRows(name))}</small></span></a>`,
    )
    .join("");
}
function cloudPage(name) {
  const spec = cloudPages[name],
    rows = cloudRows(name);
  const options = rows.slice().sort((a, b) => a.p.cloud.label.localeCompare(b.p.cloud.label));
  const picker = spec.sections
    .map(([section, ids]) =>
      ids
        .map(
          (id) =>
            `<optgroup label="${section} · ${panelName(id)}">${options
              .filter((r) => r.p.cloud.panel === id)
              .map(({ p }) => `<option value="${p.id}">${esc(p.cloud.label)}</option>`)
              .join("")}</optgroup>`,
        )
        .join(""),
    )
    .join("");
  return (
    crumb(topicLink(spec.topic)) +
    `<div class="clouds${colorByStudy ? " byStudy" : ""}">
    <div class="eyebrow">Across studies · ${cloudCounts(rows)}</div><h1>${spec.title}</h1>
    <p class="intro">${spec.intro}</p>
    <div class="cloudTools">
    <div class="colorMode" role="group" aria-label="Color by">Color by
    <button aria-pressed="${colorByStudy}" data-mode="study">Study</button>
    <button aria-pressed="${!colorByStudy}" data-mode="single">Single color</button></div>
    <select aria-label="Highlight a series"><option value="">Highlight a series…</option>${picker}</select></div>
    <p class="cloudKey">Tap a dot for one series or a legend name for a study. Lines show age ranges. Arrows mark open ends.${name === "incidence" ? " Rates use a log scale, with zero shown separately." : ""}</p>
    ${spec.sections
      .map(
        ([section, ids]) => `<section><h2>${section}</h2>
      <div class="cloudGrid">${ids
        .map(
          (id) => `<article data-axis="${id}">
      <h3>${panelName(id)}</h3><small>${cloudCounts(rows.filter((r) => r.p.cloud.panel === id))}</small>
      <svg role="img" aria-label="${section}, ${panelName(id)} by age"></svg>
      ${studyLegend(rows, id)}</article>`,
        )
        .join("")}</div></section>`,
      )
      .join("")}
    <p>${spec.note}</p><div class="links"><a href="#figures">All figures</a>${topicLink(spec.topic)}</div>
    <div class="cloudRead" hidden></div></div>`
  );
}
function mountCloud(name, id, index) {
  const host = main.querySelector(".clouds"),
    rows = cloudRows(name).map(({ k, p }) => ({ k, p }));
  const picker = host.querySelector("select"),
    read = host.querySelector(".cloudRead");
  const rate = name === "incidence",
    spec = cloudPages[name];
  const panels = [...host.querySelectorAll("article")];
  let highlightedStudy = null;
  function focusStudy(key) {
    if (key) {
      read.hidden = false;
      read.innerHTML = `<div class="links"><strong><i class="readSwatch" style="--study:${ink(key)}"></i>${esc(studyInk[key]?.[0] || studies[key].info[0])}</strong>
        ${rows.filter((r) => r.k === key).length} series <button data-clear>Clear</button></div>`;
    } else if (highlightedStudy) read.hidden = true;
    highlightedStudy = key;
    host.classList.toggle("studyFocus", !!key);
    for (const button of host.querySelectorAll("[data-study]"))
      button.setAttribute("aria-pressed", String(key === button.dataset.study));
    for (const r of rows) {
      r.g.classList.toggle("emphasis", r.k === key);
      if (r.k === key) r.g.parentNode.append(r.g);
    }
  }
  for (const button of host.querySelectorAll("[data-study]")) {
    button.onclick = () => {
      const next = highlightedStudy === button.dataset.study ? null : button.dataset.study;
      pin(null);
      focusStudy(next);
    };
  }
  const modes = host.querySelectorAll("[data-mode]");
  for (const button of modes) {
    button.onclick = () => {
      colorByStudy = button.dataset.mode === "study";
      host.classList.toggle("byStudy", colorByStudy);
      for (const mode of modes) mode.setAttribute("aria-pressed", String(mode === button));
      if (!colorByStudy) focusStudy(null);
    };
  }
  let pinned,
    nearby = [],
    shown;
  const match = (a, b) => a.k === b.k && a.p.source === b.p.source && a.p.cloud.cohort === b.p.cloud.cohort;
  function display(m) {
    if (shown === m) return;
    shown = m;
    for (const r of rows) {
      const active = m && match(m.r, r);
      r.g.classList.toggle("selected", !!active);
      if (active) r.g.parentNode.append(r.g);
    }
    host.classList.toggle("picked", !!m);
    host.querySelector(".target")?.classList.remove("target");
    read.hidden = !m;
    if (!m) return;
    m.el.classList.add("target");
    const { k, p } = m.r,
      [, , y, age] = p.points[m.i];
    const axis = p.cloud.panel,
      section = spec.sections.find(([, ids]) => ids.includes(axis))[0];
    const pub = papers[p.source];
    const source = pub.authors_year.split(",")[0].replace(/\s*\(\d{4}\)$/, "");
    const origin = {
      converted: "converted units",
      calculated: "calculated",
      author_estimated: "authors’ estimate",
      digitized_from_figure_approx: "approximate",
    }[p.cloud.origin];
    const detail = rate ? panelName(axis) : section + " · " + panelName(axis);
    read.innerHTML = `<div><i class="readSwatch" style="--study:${ink(k)}"></i><strong>${esc(p.cloud.label)}</strong> · ${esc(source)} ${pub.year}</div>
      <div>${detail} · ${esc(age)} · <b>${y}${rate ? " per 100,000" : "%"}</b>${origin ? " · " + origin : ""}</div>
      <div class="links"><button data-step="-1" aria-label="Previous age" ${m.i ? "" : "disabled"}>−</button>
      <button data-step="1" aria-label="Next age" ${m.i + 1 === p.points.length ? "disabled" : ""}>+</button>
      ${nearby.length > 1 && m === pinned ? `<button data-next>Nearby ${nearby.indexOf(m) + 1}/${nearby.length}</button>` : ""}
      <a href="#study/${enc(k)}/${p.id}/${m.i + 1}">Study figure →</a><button data-clear>Clear</button></div>`;
  }
  function pin(m, neighbors = []) {
    if (highlightedStudy) focusStudy(null);
    pinned = m;
    nearby = neighbors;
    picker.value = m?.r.p.id || "";
    shown = undefined;
    display(m || null);
    history.replaceState(null, "", m ? cloudLink(m.r.p, m.i) : "#compare/" + name);
  }
  function locate(key, n) {
    const r = rows.find((r) => r.p.id === key);
    if (!r) return;
    return r.marks[n];
  }
  function jump(m) {
    pin(m);
    m?.el.closest("article").scrollIntoView({ block: "center" });
  }
  picker.onchange = () => jump(locate(picker.value, 0));
  read.onclick = (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.hasAttribute("data-clear")) pin(null);
    else if (b.hasAttribute("data-next")) pin(nearby[(nearby.indexOf(pinned) + 1) % nearby.length], nearby);
    else {
      const dir = +b.dataset.step;
      pin(shown.r.marks[shown.i + dir]);
      read.querySelector(`[data-step="${dir}"]`).focus({ preventScroll: true });
    }
  };

  function draw() {
    const last = pinned;
    if (!last && shown) display(null);
    for (const article of panels) {
      const axis = article.dataset.axis,
        svg = article.querySelector("svg");
      const series = rows.filter((r) => r.p.cloud.panel === axis);
      const width = svg.clientWidth,
        left = rate ? 46 : 38,
        end = width - 20;
      const maxAge = rate ? 90 : axis.startsWith("neg") || axis === "none4" ? 25 : 70;
      const x = (v) => left + ((end - left) * v) / maxAge;
      const y = (v) => (rate ? (v === 0 ? 234 : 206 - (Math.log10(v) + 2) * 30) : 234 - v * 2.16);
      const ticks = rate ? [0, 0.01, 0.1, 1, 10, 100, 1000, 10000] : [0, 20, 40, 60, 80, 100];
      const step = rate ? 15 : maxAge === 25 ? 5 : 10;
      let html = ticks
        .map(
          (v) =>
            `<path d="M${left},${y(v)}H${end}" stroke="var(--grid)"/><text x="${left - 6}" y="${y(v) + 4}" text-anchor="end">${v}${rate ? "" : "%"}</text>`,
        )
        .join("");
      for (let v = 0; v <= maxAge; v += step)
        html += `<text x="${x(v)}" y="254" text-anchor="middle">${v}</text>`;
      html += `<text x="${(left + end) / 2}" y="276" text-anchor="middle">Age (years)</text>`;
      const local = [];
      for (const r of series) {
        r.marks = [];
        html += "<g>";
        r.p.points.forEach(([, lo, v], i) => {
          const hi = r.p.ends[i],
            a = x(lo),
            b = y(v),
            cx = hi == null ? a : x((lo + hi) / 2);
          const m = { r, i, x: cx, y: b };
          local.push(m);
          r.marks.push(m);
          html += `<path d="M${a},${b}H${hi == null ? a + 12 : x(hi)}${hi == null ? "l-4,-4m4,4l-4,4" : ""}"/><circle cx="${cx}" cy="${b}" r="3"/>`;
        });
        html += "</g>";
      }
      svg.setAttribute("viewBox", `0 0 ${width} 284`);
      svg.innerHTML = html;
      svg.querySelectorAll("g").forEach((g, j) => {
        const r = series[j];
        r.g = g;
        g.style.setProperty("--study", ink(r.k));
        g.dataset.studyKey = r.k;
        g.querySelectorAll("circle").forEach((el, i) => (r.marks[i].el = el));
      });

      function nearest(e) {
        const rect = svg.getBoundingClientRect();
        const dist = (m) => Math.hypot(m.x + rect.left - e.clientX, m.y + rect.top - e.clientY);
        const hits = local.filter((m) => dist(m) < 22).sort((a, b) => dist(a) - dist(b));
        const first = hits.find((m) => m.r.k === highlightedStudy && dist(m) <= dist(hits[0]) + 4) || hits[0];
        if (!first) return [];
        return [first, ...local.filter((m) => m !== first && Math.hypot(m.x - first.x, m.y - first.y) < 5)];
      }
      svg.onclick = (e) => {
        const hits = nearest(e);
        pin(hits[0], hits);
        if (pinned && pinned.el.getBoundingClientRect().bottom > read.getBoundingClientRect().top - 10)
          article.scrollIntoView({ block: "center" });
      };
      svg.onpointermove = (e) => {
        if (!highlightedStudy && !pinned && e.pointerType === "mouse") display(nearest(e)[0]);
      };
      svg.onpointerleave = () => {
        if (!highlightedStudy) display(pinned);
      };
    }
    if (highlightedStudy) focusStudy(highlightedStudy);
    if (last) pin(locate(last.r.p.id, last.i));
  }
  draw();
  if (id) {
    const start = locate(id, index === undefined ? 0 : Number(index) - 1);
    if (start) jump(start);
    else picker.insertAdjacentHTML("beforebegin", "<p>This point is unavailable. Showing all series.</p>");
  }
  let width = host.clientWidth;
  const observer = new ResizeObserver(() => {
    if (!host.isConnected) observer.disconnect();
    else if (host.clientWidth !== width) {
      width = host.clientWidth;
      draw();
    }
  });
  observer.observe(host);
}
