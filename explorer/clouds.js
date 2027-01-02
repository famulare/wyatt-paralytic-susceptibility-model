// Keep assignments stable as studies are added. Give the strongest contrasts
// to studies sharing a panel. Labels describe the samples in these views.
const studyInk = {
  ...data.comparisons.studies,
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
  global_who_monograph26_1900_1954_wpv: ["WHO · Freyche & Nielsen", "#6547aa"],
  global_who_surveillance_1953_wpv: ["WHO · Freyche", "#7552b6"],
  il_national_1952_1959_wpv: ["Israel · 1954–58", "#bd5012"],
  nl_national_1924_1956_wpv: ["Netherlands", "#1263b5"],
  pl_national_1959_1961_chat_fox: ["Poland", "#008063"],
};
let colorMode = "study";
const cloudFilters = { regime: "", serotype: "", endemicity: "", hideCompilations: false };

const REGIME_INK = {
  WPV: "#1263b5",
  VAPP: "#c24c0a",
  cVDPV: "#7552b6",
  WPV_and_VAPP: "#a52872",
  WPV_and_cVDPV: "#0089a3",
  cVDPV_and_VAPP: "#9b7600",
  WPV_cVDPV_and_VAPP: "#423840",
  unknown_pre1949: "#666b73",
  unknown: "#8a9099",
};
const SERO_INK = {
  PV1: "#1263b5",
  PV2: "#c24c0a",
  PV3: "#007955",
  Sabin: "#a52872",
  Cox: "#9b7600",
  CHAT: "#0089a3",
  cVDPV1: "#6547aa",
  cVDPV2: "#7552b6",
  cVDPV3: "#bd501c",
  "iVDPV/aVDPV": "#8c204f",
  nOPV2: "#295958",
  Multiple: "#423840",
  "Untyped/Mixed": "#666b73",
};
const ENDEMIC_INK = {
  virgin_soil: "#a52872",
  hyperendemic: "#c24c0a",
  transitional: "#9b7600",
  controlled_ipv: "#1263b5",
  controlled_opv: "#007955",
  mixed_ipv_opv: "#0089a3",
  post_elimination: "#7552b6",
  Multiple: "#423840",
  unknown: "#666b73",
};
let lastCloudPage = "";

function _tokRe(pat) {
  return new RegExp("(?:^|[^A-Za-z0-9])(?:" + pat + ")(?:[^A-Za-z0-9]|$)", "i");
}
function normalizeSeroList(raw) {
  const s = String(raw || "").replace(/\bno\s+(?:type|pv)\s*[123]\b/gi, "");
  if (!s.trim()) return [];
  const b = [];
  if (_tokRe("nOPV2").test(s)) b.push("nOPV2");
  if (_tokRe("cVDPV\\s*1").test(s)) b.push("cVDPV1");
  if (_tokRe("cVDPV\\s*2").test(s)) b.push("cVDPV2");
  if (_tokRe("cVDPV\\s*3").test(s)) b.push("cVDPV3");
  if (_tokRe("[ia]VDPV\\s*[123]?").test(s)) b.push("iVDPV/aVDPV");
  if (_tokRe("Sabin[123]?|tOPV|bOPV|mOPV[123]?").test(s)) b.push("Sabin");
  if (_tokRe("Cox|Lederle|MEF[-_ ]?1").test(s)) b.push("Cox");
  if (_tokRe("CHAT|Koprowski|W[-_ ]?Fox").test(s)) b.push("CHAT");
  if (_tokRe("(?:W?PV|type\\s*)1").test(s)) b.push("PV1");
  if (_tokRe("(?:W?PV|type\\s*)2").test(s)) b.push("PV2");
  if (_tokRe("(?:W?PV|type\\s*)3").test(s)) b.push("PV3");
  return b.length ? b.sort() : ["Untyped/Mixed"];
}
function rowBioArrays(r) {
  const st = studies[r.k];
  const m = st?.meta || { regimes: ["unknown"], serotypes: ["Untyped/Mixed"], endemicity: ["unknown"] };
  const sm = r.p?.setting ? st?.settingMeta?.[r.p.setting] : null;
  if (!sm) return m;
  return {
    regimes: sm[0] ? [sm[0]] : m.regimes,
    serotypes: sm[1] ? normalizeSeroList(sm[1]) : m.serotypes,
    endemicity: sm[2] ? [sm[2]] : m.endemicity,
    compilation: m.compilation,
  };
}
function studyBioValue(k, mode, r) {
  const m = r ? rowBioArrays(r) : studies[k]?.meta;
  if (!m) return "unknown";
  if (mode === "regime") {
    const known = m.regimes.filter((v) => v && v !== "unknown");
    const list = known.length ? known : m.regimes;
    return list.length === 1 ? list[0] : list.join(" + ");
  }
  if (mode === "serotype") {
    return m.serotypes.length === 1 ? m.serotypes[0] : m.serotypes.length > 1 ? "Multiple" : "Untyped/Mixed";
  }
  if (mode === "endemicity") {
    const known = m.endemicity.filter((v) => v && v !== "unknown");
    const list = known.length ? known : m.endemicity;
    return list.length === 1 ? list[0] : list.length > 1 ? "Multiple" : "unknown";
  }
  return k;
}
function bioInk(mode, val) {
  if (mode === "regime") return REGIME_INK[val] || "#423840";
  if (mode === "serotype") return SERO_INK[val] || "#423840";
  if (mode === "endemicity") return ENDEMIC_INK[val] || "#423840";
  return "#285775";
}
function rowInk(r) {
  if (colorMode === "study") return ink(r.k);
  if (colorMode === "single") return "#285775";
  return bioInk(colorMode, studyBioValue(r.k, colorMode, r));
}
function csvCell(v) {
  if (v === null || v === undefined) return "";
  let s = String(v);
  // Neutralize formula-leading non-numeric text (e.g. "+5 anos") while leaving numbers untouched.
  if (typeof v !== "number" && /^[=+@\t\r]/.test(s) && !/^[+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(s)) {
    s = "'" + s;
  }
  return /[",\r\n]/.test(s) ? '"' + s.replaceAll('"', '""') + '"' : s;
}
function toCsv(headers, rows) {
  return [headers.map(csvCell).join(","), ...rows.map((r) => r.map(csvCell).join(","))].join("\r\n") + "\r\n";
}
function downloadCsv(filename, text) {
  const blob = new Blob([text], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function buildPanelCsv(name, axis, visibleRows) {
  const headers = [
    "page", "panel", "study", "evidence_unit_id", "source_id", "authors_year", "year",
    "setting_id", "viral_regime", "dominant_serotypes", "endemicity_class", "unit_type",
    "series_id", "series_label", "endpoint", "origin", "x_label", "x_lo", "x_hi",
    "y_value", "y_ci_lo", "y_ci_hi", "y_unit", "locator",
  ];
  const def = extraPanels[axis];
  const out = [];
  for (const r of visibleRows) {
    const p = r.p;
    const st = studies[r.k];
    const pub = papers[p.source] || {};
    const sm = st?.settingMeta?.[p.setting] || [];
    const regime = sm[0] || st?.meta?.regimes?.join(";") || "";
    const dominant = sm[1] || st?.meta?.dominant || "";
    const endemic = sm[2] || st?.meta?.endemicity?.join(";") || "";
    p.points.forEach((pt, i) => {
      const band = p.cloud.bands?.[i];
      const pos = p.cloud.positions?.[i];
      const xLo = band ? band[0] : (p.starts ? p.starts[i] : pt[1]);
      const xHi = band ? band[1] : (p.ends ? p.ends[i] : "");
      const xLab = p.flagship ? (pt[3] ?? pos ?? pt[1] ?? "") : (pos !== undefined ? pos : (pt[3] ?? pt[1] ?? ""));
      const b = p.bounds?.[i] || [];
      const ptOrigin = p.cloud.origins?.[i] || p.cloud.origin || "printed_verbatim";
      const ptLoc = p.cloud.locators?.[i] || p.locator || "";
      const ptEp = p.cloud.endpoints?.[i] || "";
      out.push([
        name, axis, r.k, st?.eu || "", p.source, pub.authors_year || "", pub.year || "",
        p.setting || "", regime, dominant, endemic, st?.kind || "",
        p.id, p.cloud.label, ptEp, ptOrigin, xLab, xLo ?? "", xHi ?? "",
        pt[2], b[0] ?? "", b[1] ?? "", def?.unit || p.unit || "", ptLoc,
      ]);
    });
  }
  return toCsv(headers, out);
}

function ink(k) {
  return studyInk[k]?.[1] || "#285775";
}
function studyLegend(rows, id) {
  const panelRows = rows.filter((r) => id === r.p.cloud.panel);
  if (colorMode === "regime" || colorMode === "serotype" || colorMode === "endemicity") {
    const cats = [...new Set(panelRows.map((r) => studyBioValue(r.k, colorMode, r)))].sort();
    return `<div class="studyKey bioKey" role="group" aria-label="Color key">${cats
      .map((c) => `<span class="bioChip"><i class="readSwatch" style="--study:${esc(bioInk(colorMode, c))}"></i>${esc(pretty(c))}</span>`)
      .join("")}</div>`;
  }
  const keys = [...new Set(panelRows.map((r) => r.k))];
  const label = (k) => studyInk[k]?.[0] || studies[k].info[0];
  const legend = `<div class="studyKey" role="group" aria-label="Highlight a study">${keys
    .sort((a, b) => label(a).localeCompare(label(b)))
    .map(
      (k) =>
        `<button data-study="${esc(k)}" style="--study:${esc(ink(k))}" aria-pressed="false">${esc(label(k))}</button>`,
    )
    .join("")}</div>`;
  return keys.length <= 8
    ? legend
    : `<details class="longLegend"><summary>Highlight a study · ${keys.length}</summary>${legend}</details>`;
}

// Reuse study marks and their original point indices. Only reviewed cohorts link.
const cloudPages = {
  incidence: {
    title: "Annual polio incidence by age",
    topic: "residents",
    intro: "Cases reported per 100,000 residents in one year.",
    sections: [["Annual rates", ["paralytic", "clinical"]]],
    note: "US dots without lines show approximate ages read from Thrupp’s curves. Reporting practices and case definitions vary. The broader clinical series can include paralytic cases. Some populations appear as both totals and subgroups. For Israel in 1954–56 the table names the total population, but its totals match rates reported for Jewish residents alone.",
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
Object.assign(cloudPages, data.comparisons.pages);
const panelName = (id) =>
  extraPanels[id]?.title ||
  {
    clinical: "Clinical notifications",
    paralytic: "Paralytic cases",
    all8: "At 1:8",
    all4: "At 1:4",
    none4: "At 1:4",
  }[id] ||
  "Type " + id.at(-1);
function cloudFor(p) {
  return p.cloud?.page || (p.cloud && (p.field === "reported_pct" ? "antibodies" : "incidence"));
}
function cloudLink(p, i) {
  return "#compare/" + cloudFor(p) + "/" + p.id + "/" + (i + 1);
}
// Mirror each reviewed report without changing the order of its source points.
const reportRows = data.reports.concat(data.originalPlans, data.sourceComparisons, data.flagshipComparisons || []).filter(r => r.cloud).map(r => ({
  k: r.study,
  p: {
    ...r, report: true,
    values: r.cloud.values ?? r.values,
    unit: r.cloud.unit ?? r.unit,
    points: r.flagship ? r.points : (r.cloud.values ?? r.values).map(([label, raw], i) => [i, r.cloud.bands?.[i][0] ?? i, Number(raw), label]),
    ends: r.flagship ? r.ends : r.cloud.bands?.map(b => b[1]),
  },
}));

// Preserve existing colors where possible. Only co-plotted studies need distinct inks.
function assignStudyColors() {
  const panels = new Map();
  function add(k, p) {
    if (!p.cloud) return;
    const id = p.cloud.panel;
    if (!panels.has(id)) panels.set(id, new Set());
    panels.get(id).add(k);
  }
  for (const [k, s] of Object.entries(data.studies)) for (const p of s.plots || []) add(k, p);
  for (const {k, p} of reportRows) add(k, p);
  const allPanelStudies = new Set();
  for (const group of panels.values()) for (const k of group) allPanelStudies.add(k);
  const assigned = new Set();
  const palette = ["#1263b5", "#c24c0a", "#007955", "#a52872", "#7552b6", "#9b7600", "#0089a3", "#423840"];
  for (const k of new Set([...Object.keys(studyInk), ...allPanelStudies])) {
    const used = new Set();
    for (const group of panels.values()) {
      if (group.has(k)) for (const peer of group) if (assigned.has(peer)) used.add(ink(peer));
    }
    const [name, current] = studyInk[k] || [data.studies[k].info[0]];
    let color = current && !used.has(current) ? current : palette.find(c => !used.has(c));
    for (let i = 1; !color; i++) {
      const candidate = `hsl(${(137 * i) % 360} 62% 36%)`;
      if (!used.has(candidate)) color = candidate;
    }
    studyInk[k] = [name, color];
    assigned.add(k);
  }
}
assignStudyColors();

function cloudRows(name) {
  return figureRows().concat(reportRows).filter(({ p }) => cloudFor(p) === name);
}
function cloudCounts(rows) {
  const n = new Set(rows.map((r) => r.k)).size;
  return n + (n === 1 ? " study" : " studies") + " · " + rows.length + " series";
}
let showSupplementalPages = false;
function comparisonIndex() {
  lastCloudPage = "";
  const nSupp = Object.values(cloudPages).filter((p) => p.supplemental).length;
  return (
    crumb("Across studies") +
    `<h1>Compare studies</h1><p class="intro">Tap a dot to trace a series back to its study. Reports can overlap, and one study can contribute many series.</p>` +
    (nSupp ? `<p class="cloudTools"><label class="suppToggle"><input type="checkbox" id="toggleSupp"${showSupplementalPages ? " checked" : ""}> Show sparse supplemental panels (${nSupp} pages from extracted readouts)</label></p>` : "") +
    `<div id="compareGroupsHost">${comparisonGroups()}</div>` +
    `<div class="links"><a href="#figures">All figures</a><a href="#series">Browse individual plots</a></div>`
  );
}
document.addEventListener("change", (e) => {
  if (e.target.id === "toggleSupp") {
    showSupplementalPages = e.target.checked;
    const host = document.getElementById("compareGroupsHost");
    if (host) host.innerHTML = comparisonGroups();
  }
});
function comparisonGroups() {
  const groups = [
    ["Flagship analyses", []],
    ["Incidence and cases by age", ["incidence", "outbreak-age", "case-age", "case-share", "individual"]],
    ["Reports over time", ["annual", "notifications", "periods", "season", "intervals"]],
    [
      "Case characteristics and outcomes",
      ["profiles", "types", "history", "exposure", "deaths-age", "deaths-year"],
    ],
    ["Antibodies", ["antibodies", "survey-age", "survey-types", "titer-age"]],
  ];
  for (const [name, page] of Object.entries(cloudPages)) {
    if (!page.group) continue;
    if (page.supplemental && !showSupplementalPages) continue;
    let group = groups.find(([title]) => title === page.group);
    if (!group) groups.push(group = [page.group, []]);
    group[1].push(name);
  }
  return groups
    .filter(([, names]) => names.length)
    .map(
      ([title, names]) => `<h2>${esc(title)}</h2><div class="comparisonIndex">${cloudEntries(null, names)}</div>`,
    )
    .join("");
}
function cloudEntries(topic, names = Object.keys(cloudPages)) {
  return names
    .map((name) => [name, cloudPages[name]])
    .filter(([, v]) => !topic || ((!v.supplemental || showSupplementalPages) && (v.topic === topic || v.related?.includes(topic))))
    .map(
      ([name, v]) =>
        `<a class="entry" href="#compare/${esc(name)}"><span>${esc(v.title)}<small>${cloudCounts(cloudRows(name))}</small></span></a>`,
    )
    .join("");
}
function cloudPage(name) {
  if (name !== lastCloudPage) {
    cloudFilters.regime = "";
    cloudFilters.serotype = "";
    cloudFilters.endemicity = "";
    cloudFilters.hideCompilations = false;
    lastCloudPage = name;
  }
  const spec = cloudPages[name],
    rows = cloudRows(name);
  const jumps =
    spec.sections.length === 1 && spec.sections[0][1].length > 5
      ? spec.sections[0][1].map(panelName)
      : spec.sections.map(([title]) => title);
  const options = rows.slice().sort((a, b) => a.p.cloud.label.localeCompare(b.p.cloud.label));
  const picker = spec.sections
    .map(([section, ids]) =>
      ids
        .map(
          (id) =>
            `<optgroup label="${esc(section)} · ${esc(panelName(id))}">${options
              .filter((r) => r.p.cloud.panel === id)
              .map(({ p }) => `<option value="${esc(p.id)}">${esc(p.cloud.label)}</option>`)
              .join("")}</optgroup>`,
        )
        .join(""),
    )
    .join("");
  const allRegimes = [...new Set(rows.flatMap((r) => rowBioArrays(r).regimes || []))].sort();
  const allSeros = [...new Set(rows.flatMap((r) => rowBioArrays(r).serotypes || []))].sort();
  const allEndemic = [...new Set(rows.flatMap((r) => rowBioArrays(r).endemicity || []))].sort();
  const hasCompilations = rows.some((r) => studies[r.k]?.meta?.compilation);
  const modes = [
    ["study", "Study"],
    ["regime", "Viral regime"],
    ["serotype", "Serotype"],
    ["endemicity", "Endemicity"],
    ["single", "Single color"],
  ];
  return (
    crumb('<a href="#compare">Across studies</a> &nbsp; / &nbsp; ' + topicLink(spec.topic)) +
    `<div class="clouds${colorMode !== "single" ? " byStudy" : ""}${colorMode === "study" ? " studyLegendMode" : ""}">
    <div class="eyebrow">Across studies · <span class="cloudTotalCount">${cloudCounts(rows)}</span></div><h1>${esc(spec.title)}</h1>
    <p class="intro">${esc(spec.intro)}</p>
    ${jumps.length > 2 ? `<div class="cloudJump">${jumps.map((title, n) => `<button data-jump="${n}">${esc(title)}</button>`).join("")}</div>` : ""}
    <div class="cloudTools">
    <div class="colorMode" role="group" aria-label="Color by">Color by
    ${modes.map(([m, label]) => `<button aria-pressed="${colorMode === m}" data-mode="${m}">${label}</button>`).join("")}</div>
    <select class="seriesPicker" aria-label="Highlight a series"><option value="">Highlight a series…</option>${picker}</select></div>
    <div class="cloudFilterBar" role="group" aria-label="Filter studies">
      <select class="filterRegime" aria-label="Filter by viral regime"><option value="">All regimes</option>${allRegimes.map((v) => `<option value="${esc(v)}"${cloudFilters.regime === v ? " selected" : ""}>${esc(pretty(v))}</option>`).join("")}</select>
      <select class="filterSerotype" aria-label="Filter by serotype"><option value="">All serotypes</option>${allSeros.map((v) => `<option value="${esc(v)}"${cloudFilters.serotype === v ? " selected" : ""}>${esc(v)}</option>`).join("")}</select>
      <select class="filterEndemicity" aria-label="Filter by endemicity"><option value="">All endemicity</option>${allEndemic.map((v) => `<option value="${esc(v)}"${cloudFilters.endemicity === v ? " selected" : ""}>${esc(pretty(v))}</option>`).join("")}</select>
      ${hasCompilations ? `<label class="compToggle"><input type="checkbox" class="filterCompilations"${cloudFilters.hideCompilations ? " checked" : ""}> Hide multi-study syntheses</label>` : ""}
      <button type="button" class="clearFilters">Clear filters</button>
    </div>
    <p class="cloudKey">Tap a dot for one series or a legend name for a study. ${esc(spec.key ?? "Lines show age ranges. Arrows mark open ends.")}${name === "incidence" ? " Rates use a log scale, with zero shown separately." : ""} <span class="originLegend">${esc(spec.originLegend ?? "Solid: verbatim · Ring: calculated/converted · Dashed: approximate")}</span></p>
    ${spec.sections
      .map(
        ([section, ids]) => `<section><h2>${esc(section)}</h2>
      <div class="cloudGrid">${ids
        .map(
          (id) => `<article data-axis="${esc(id)}">
      <div class="panelHead"><div><h3>${esc(panelName(id))}</h3><small class="panelCount">${cloudCounts(rows.filter((r) => r.p.cloud.panel === id))}</small></div><button type="button" class="exportCsv" data-export-panel="${esc(id)}">Export CSV</button></div>
      <div class="axisUnit"></div><svg role="img" aria-label="${esc(section)}, ${esc(panelName(id))} · ${esc(extraPanels[id]?.axisLabel ?? horizontalNames[extraPanels[id]?.x || "age"])}"></svg>
      <div class="legendHost">${studyLegend(rows, id)}</div></article>`,
        )
        .join("")}</div></section>`,
      )
      .join("")}
    <p>${esc(spec.note)}</p><div class="links"><a href="#compare">Compare studies</a><a href="#figures">All figures</a>${topicLink(spec.topic)}</div>
    <div class="cloudRead" hidden></div></div>`
  );
}
function matchesCloudFilters(r) {
  const m = rowBioArrays(r);
  if (!m) return true;
  if (cloudFilters.hideCompilations && m.compilation) return false;
  if (cloudFilters.regime && !m.regimes.includes(cloudFilters.regime)) return false;
  if (cloudFilters.serotype && !m.serotypes.includes(cloudFilters.serotype)) return false;
  if (cloudFilters.endemicity && !m.endemicity.includes(cloudFilters.endemicity)) return false;
  return true;
}
function mountCloud(name, id, index) {
  const host = main.querySelector(".clouds"),
    allRows = cloudRows(name).map(({ k, p }) => ({ k, p }));
  let rows = allRows.filter(matchesCloudFilters);
  const picker = host.querySelector(".seriesPicker"),
    read = host.querySelector(".cloudRead");
  const rate = name === "incidence",
    spec = cloudPages[name];
  const panels = [...host.querySelectorAll("article")];
  const fRegime = host.querySelector(".filterRegime");
  const fSero = host.querySelector(".filterSerotype");
  const fEndemic = host.querySelector(".filterEndemicity");
  const fComp = host.querySelector(".filterCompilations");
  const fClear = host.querySelector(".clearFilters");
  function syncPicker() {
    const visibleIds = new Set(rows.map((r) => r.p.id));
    for (const opt of picker.querySelectorAll("option[value]")) {
      if (!opt.value) continue;
      opt.hidden = !visibleIds.has(opt.value);
      opt.disabled = !visibleIds.has(opt.value);
    }
  }
  function syncFilters() {
    rows = allRows.filter(matchesCloudFilters);
    host.querySelector(".cloudTotalCount").textContent = cloudCounts(rows);
    syncPicker();
    if (highlightedStudy && !rows.some((r) => r.k === highlightedStudy)) {
      highlightedStudy = null;
      host.classList.remove("studyFocus");
    }
    pin(null);
    draw();
  }
  fRegime.onchange = () => { cloudFilters.regime = fRegime.value; syncFilters(); };
  fSero.onchange = () => { cloudFilters.serotype = fSero.value; syncFilters(); };
  fEndemic.onchange = () => { cloudFilters.endemicity = fEndemic.value; syncFilters(); };
  if (fComp) fComp.onchange = () => { cloudFilters.hideCompilations = fComp.checked; syncFilters(); };
  fClear.onclick = () => {
    cloudFilters.regime = ""; cloudFilters.serotype = ""; cloudFilters.endemicity = ""; cloudFilters.hideCompilations = false;
    fRegime.value = ""; fSero.value = ""; fEndemic.value = ""; if (fComp) fComp.checked = false;
    syncFilters();
  };
  for (const btn of host.querySelectorAll(".exportCsv")) {
    btn.onclick = () => {
      const axis = btn.dataset.exportPanel;
      const visible = rows.filter((r) => r.p.cloud.panel === axis);
      downloadCsv(`${name}_${axis}.csv`, buildPanelCsv(name, axis, visible));
    };
  }
  for (const b of host.querySelectorAll("[data-jump]"))
    b.onclick = () =>
      host
        .querySelectorAll(spec.sections.length === 1 ? "article" : "section")
        [Number(b.dataset.jump)].scrollIntoView();
  let highlightedStudy = null;
  function bindStudyButtons() {
    for (const button of host.querySelectorAll("[data-study]")) {
      button.onclick = () => {
        const next = highlightedStudy === button.dataset.study ? null : button.dataset.study;
        pin(null);
        focusStudy(next);
      };
    }
  }
  function focusStudy(key) {
    if (key) {
      read.hidden = false;
      read.innerHTML = `<div class="links"><strong><i class="readSwatch" style="--study:${esc(ink(key))}"></i>${esc(studyInk[key]?.[0] || studies[key].info[0])}</strong>
        ${rows.filter((r) => r.k === key).length} series <button data-clear>Clear</button></div>`;
    } else if (highlightedStudy) read.hidden = true;
    highlightedStudy = key;
    host.classList.toggle("studyFocus", !!key);
    for (const button of host.querySelectorAll("[data-study]"))
      button.setAttribute("aria-pressed", String(key === button.dataset.study));
    for (const r of rows) {
      if (!r.g) continue;
      r.g.classList.toggle("emphasis", r.k === key);
      if (r.k === key) r.g.parentNode.append(r.g);
    }
  }
  const modes = host.querySelectorAll("[data-mode]");
  for (const button of modes) {
    button.onclick = () => {
      colorMode = button.dataset.mode;
      host.classList.toggle("byStudy", colorMode !== "single");
      host.classList.toggle("studyLegendMode", colorMode === "study");
      for (const mode of modes) mode.setAttribute("aria-pressed", String(mode === button));
      if (colorMode !== "study") focusStudy(null);
      draw();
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
    const originKey = p.cloud.origins?.[m.i] || p.cloud.origin;
    const origin = {
      mixed: "mixed sources",
      converted: "converted units",
      calculated: "calculated",
      arithmetic_sum_of_printed: "sum of printed counts",
      author_estimated: "authors’ estimate",
      digitized_from_figure_approx: "approximate",
    }[originKey];
    const def = extraPanels[axis];
    const prevName = !def || def.x === "age" ? "age" : "observation";
    const position = p.cloud.positions?.[m.i];
    const pointLabel = p.report ? age :
      p.cloud.support === "digitized_age" ? "≈" + p.points[m.i][1].toFixed(1) + " years" :
      p.starts && p.x.endsWith("(months)")
        ? age + " mo"
        : def?.x === "window"
          ? windowLabel(p.windows, m.i)
          : def?.x === "form" && age && position !== age
            ? position + " (" + age + ")"
            : def?.x === "month"
              ? new Date(2000, Number(position) - 1).toLocaleString("en", { month: "long" })
              : def?.x === "week"
                ? "Week " + position
                : def?.x === "type"
                  ? "Type " + position
                  : def?.x === "dose"
                    ? "Doses · " + position
                    : (position ?? (age || p.points[m.i][1]));
    const value = p.view && p.unit === "percent" && p.cloud.origin === "calculated"
      ? Number(p.values[m.i][1]).toLocaleString("en", { maximumFractionDigits: 2 }) + "%"
      : p.report
      ? p.values[m.i][1] + (p.unit === "percent" ? "%" : (p.unit === "count" || p.unit === "ratio") ? "" : " " + p.unit)
      : def?.x === "strip"
        ? "Individual age"
        : y +
          (def
            ? { monthly_mean: " mean cases", count: "", percent: "%", rate: " per 100,000", titer: "" }[
                def.unit
              ]
            : rate
              ? " per 100,000"
              : "%");
    const detail = rate ? panelName(axis) : section + " · " + panelName(axis);
    const destination = p.flagship
      ? `#study/${enc(k)}/rows/${enc(p.topic || "clinical")}/${enc(p.source)}`
      : p.view
        ? `#study/${enc(k)}/clinical/${p.view}/${p.columns[m.i] + 1}/${p.layer}`
        : (p.report ? reportLink(p) : "#study/" + enc(k) + "/" + p.id) + "/" + (m.i + 1);
    read.innerHTML = `<div><i class="readSwatch" style="--study:${esc(rowInk(m.r))}"></i><strong>${esc(p.cloud.label)}</strong> · ${esc(source)} ${esc(pub.year)}</div>
      <div>${esc(detail)} · ${esc(pointLabel)} · <b>${esc(value)}</b>${origin ? " · " + esc(origin) : ""}</div>
      <div class="links"><button data-step="-1" aria-label="Previous ${esc(prevName)}" ${m.i ? "" : "disabled"}>−</button>
      <button data-step="1" aria-label="Next ${esc(prevName)}" ${m.i + 1 === p.points.length ? "disabled" : ""}>+</button>
      ${nearby.length > 1 && m === pinned ? `<button data-next>Nearby ${nearby.indexOf(m) + 1}/${nearby.length}</button>` : ""}
      <a href="${esc(destination)}">${p.flagship ? "Study records →" : "Study figure →"}</a><button data-clear>Clear</button></div>`;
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
      article.querySelector(".panelCount").textContent = cloudCounts(series);
      const legendHost = article.querySelector(".legendHost");
      const wasOpen = legendHost.querySelector("details.longLegend")?.open;
      legendHost.innerHTML = studyLegend(rows, axis);
      if (wasOpen) {
        const det = legendHost.querySelector("details.longLegend");
        if (det) det.open = true;
      }
      const axes = panelAxes(axis, series, svg.clientWidth, rate);
      article.querySelector(".axisUnit").textContent = axes.unit;
      let html = axes.html;
      const local = [];
      for (const [j, r] of series.entries()) {
        r.marks = [];
        const seriesOrigin = r.p.cloud.origin || "printed_verbatim";
        html += `<g data-origin="${esc(seriesOrigin)}">`;
        r.p.points.forEach((_, i) => {
          const { x, y, support } = axes.mark(r.p, i, j);
          const m = { r, i, x, y };
          local.push(m);
          r.marks.push(m);
          const ptOrigin = r.p.cloud.origins?.[i] || seriesOrigin;
          const hasCi = r.p.hasCi ? r.p.hasCi[i] : true;
          html += support + `<circle cx="${x}" cy="${y}" r="3" data-origin="${esc(ptOrigin)}" data-has-ci="${hasCi ? "true" : "false"}"/>`;
        });
        html += "</g>";
      }
      svg.setAttribute("viewBox", `0 0 ${svg.clientWidth} 284`);
      svg.innerHTML = html;
      svg.querySelectorAll("g").forEach((g, j) => {
        const r = series[j];
        r.g = g;
        g.style.setProperty("--study", rowInk(r));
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
    bindStudyButtons();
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
