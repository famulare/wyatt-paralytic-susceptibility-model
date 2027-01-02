"use strict";
const { studies, points } = data;
const main = document.querySelector("main"),
  tip = document.querySelector("#tip");
const pages = {
  secondary: [
    "Paralysis in household contacts",
    "How often did children living with a case develop paralysis?",
    ["contacts"],
    "Two places in 1952. The symbols overlap where both areas reported zero. Totals cover ages 0–14.",
  ],
  firstdose: [
    "Paralysis after the first dose",
    "How often was vaccine-associated paralysis reported by age at first oral vaccine dose?",
    ["cuba"],
    "Cuba’s definition included residual paralysis at 60 days. Table 4 lists 13 cases in total. The text gives 12. This figure uses the table.",
  ],
  deaths: [
    "Deaths during an outbreak",
    "How did the share who died vary by age among paralytic cases and among all residents?",
    ["cfr", "mortality"],
    "The same deaths appear in both panels. No cases occurred at ages 50–54, so the first panel has a gap. Select a point to see the counts.",
  ],
  portugal: [
    "Antibodies in Portugal",
    "How did the two surveys describe children of the same ages?",
    ["pair1", "pair3"],
    "Mainland clinic attendees in 2002 and a weighted national sample including the islands in 2015–16. Both surveys used a neutralization threshold of 1:8.",
  ],
  surveys: [
    "Childhood antibody surveys",
    "What share of children tested positive for each virus type?",
    ["survey1", "survey3", "survey2"],
    "All five surveys used a neutralization threshold of 1:8. Portugal 2015–16 and Tajikistan report weighted estimates. Portugal’s regional points overlap its national sample.",
  ],
  outbreaks: [
    "Paralysis across outbreaks",
    "How often was paralysis reported in each age group?",
    ["epidemics"],
    "Each rate covers one outbreak. Duration, vaccination history and case definitions varied. Hadera reported 12 confirmed cases. Xinjiang included clinically compatible cases.",
  ],
  risk: [
    "Paralytic attack rates",
    "What share of residents in each age group developed paralysis during an outbreak?",
    ["peart", "winston"],
    "The two outbreaks use different vertical scales. Compare the age patterns within each study.",
  ],
  cases: [
    "Age distribution of cases",
    "How old were the people reported as cases? Each point is the share in one published age group.",
    ["paralytic", "nonparalytic"],
    "The age groups and reporting states changed. Printed percentages retain rounding, including the 1955 paralytic total of 99%.",
  ],
  antibody: [
    "Antibodies by age",
    "How common were neutralizing antibodies, and what titers were reported among children who tested positive?",
    ["moscow", "titer", "joint"],
    "Select a virus type to follow it across the first two figures. Joint results describe all three tests together.",
  ],
  conversion: [
    "Seroconversion",
    "What share of children who initially tested negative developed type 1 antibodies during the epidemic?",
    ["winston_serology"],
    "The infant sample begins at six months. The clinical table for the same epidemic includes infants from birth.",
  ],
  household: [
    "Antibodies in household contacts",
    "How did antibody prevalence vary across the same baseline age groups in four annual surveys?",
    ["fox1953", "fox1954", "fox1955", "fox1956"],
    "Age is fixed at 1953. Each panel shows a different sampling year for older associates still under observation in January 1956.",
  ],
  rise: [
    "Antibody rises in contacts",
    "What share of tested household contacts had a greater than fourfold rise in homologous neutralizing antibody?",
    ["rise"],
    "Groups follow the authors’ classification of prior natural immunity. Percentages use the serology counts alone.",
  ],
};
const panels = {
  contacts: [
    "Maryland & Minnesota · 1952",
    "Cases per 100 child contacts",
    "Secondary paralytic cases divided by exposed household contacts in each age group.",
    10,
    15,
  ],
  cuba: [
    "Cuba · 1987–2006",
    "Cases per million first doses",
    "Calculated from the case and first-dose counts in each age group.",
    10,
    12,
  ],
  cfr: [
    "Chesterfield Inlet · 1949",
    "Deaths per 100 paralytic cases",
    "Case fatality · Some groups contain only one or two cases.",
    100,
    60,
  ],
  mortality: [
    "Chesterfield Inlet · 1949",
    "Deaths per 100 residents",
    "Mortality · All residents in the age group form the denominator.",
    100,
    60,
  ],
  epidemics: [
    "Four outbreaks · 1948–2011",
    "Paralytic cases per 100,000 residents",
    "Log₁₀ scale · Equal steps represent tenfold differences. Zero is shown separately below.",
    100000,
    60,
  ],
  peart: [
    "Chesterfield Inlet · 1949",
    "Cases per 100 residents",
    "Unvaccinated district population · Calculated from case counts and population by age.",
    50,
    60,
  ],
  winston: [
    "Winston-Salem · 1948",
    "Cases per 1,000 residents",
    "City population · Printed rates. The marked 15–19 rate differs from the count-based quotient.",
    4,
    20,
  ],
  paralytic: [
    "United States · Thrupp",
    "Paralytic cases",
    "% of reported paralytic cases per age group, among reports with specified status.",
    50,
    30,
  ],
  nonparalytic: [
    "United States · Thrupp",
    "Nonparalytic cases",
    "% of reported nonparalytic cases per age group, among reports with specified status.",
    50,
    30,
  ],
  moscow: [
    "Moscow · Autumn 1961",
    "Antibody prevalence",
    "% of children tested · Neutralization at 1:4, by virus type.",
    100,
    16,
  ],
  titer: [
    "Moscow · Autumn 1961",
    "Geometric mean titer",
    "Reciprocal titer among antibody-positive children · Log₂ scale.",
    512,
    16,
  ],
  joint: [
    "Moscow · Autumn 1961",
    "Joint antibody status",
    "% of children tested · Positive for all three types or negative for all three.",
    100,
    16,
  ],
  winston_serology: [
    "Winston-Salem · Summer 1948",
    "Type 1 seroconversion",
    "% of initially negative children with paired samples · Neutralization threshold 1:10.",
    40,
    15,
  ],
  rise: [
    "Southern Louisiana · 1956",
    "Greater than fourfold rise",
    "% of contacts tested in households with primary infections · Calculated from counts.",
    100,
    2,
  ],
};
for (const year of [1953, 1954, 1955, 1956])
  panels["fox" + year] = [
    "Southern Louisiana",
    year + " sample",
    "% of older household associates with neutralizing antibody · Threshold 1:2.",
    100,
    30,
  ];
for (const type of [1, 2, 3]) {
  panels["survey" + type] = [
    "Seroprevalence · Ages under 15",
    "Type " + type,
    "% positive among children tested" +
      (type === 2 ? " · Portugal 2015–16 covered types 1 and 3 only." : " · National and local samples."),
    100,
    15,
  ];
  panels["pair" + type] = [
    "Portugal · Ages 2–14",
    "Type " + type,
    "% positive among children tested in each age group.",
    100,
    15,
  ];
}
const esc = (s) =>
  String(s ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const fmt = (p) => Number(p.value.toFixed(2)) + p.unit;
const pageFor = (p) => Object.keys(pages).find((k) => pages[k][2].includes(p.panel));
const slug = (p) => p.panel + "~" + p.key;
const lookup = new Map(points.map((p) => [slug(p), p]));
const find = (id) => lookup.get(id);
// Keep both Portuguese surveys in the same legend slots across the two views.
const groupNames = (rows) =>
  [...new Set(rows.map((p) => p.group).filter(Boolean))].sort(
    (a, b) => Number(b.startsWith("Portugal")) - Number(a.startsWith("Portugal")) || a.localeCompare(b),
  );
const inStudy = (k) =>
  Object.keys(pages).filter((page) => points.some((p) => p.study === k && pageFor(p) === page));
const cite = (p) => studies[p.study].pubs.find((b) => b.source_id === p.source);
const author = (p) =>
  ({ PT_INSA_2017: "INSA", PT_MIRANDA_2007: "Pires de Miranda" })[p.source] ||
  cite(p).authors_year.split(" ")[0];

const crumb = (label) => `<div class="crumb"><a href="#home">Measurements</a> &nbsp; / &nbsp; ${label}</div>`;
const link = (k, study = "") =>
  `<a href="#${k}${study ? "/" + encodeURIComponent(study) : ""}">${pages[k][0]}</a>`;
const entry = (k, desc, study = "") =>
  `<a class="entry" href="#${k}${study ? "/" + study : ""}"><span>${pages[k][0]}<small>${desc}</small></span></a>`;
const palette = [1, 2, 3, 4, 5].map((n) => `var(--series-${n})`);
const rowLabel = (p) =>
  [p.total || p.panel === "rise" ? p.label : "Age " + p.label, p.group, p.pop, fmt(p)]
    .filter(Boolean)
    .join(" · ");
const rowsFor = (id) =>
  points
    .filter((p) => p.panel === id)
    .sort((a, b) => a.total - b.total || a.lo - b.lo || a.group.localeCompare(b.group));
function legend(groups) {
  return `<div class="legend">${groups.map((g, i) => `<button data-group="${esc(g)}" aria-pressed="false"><i style="--c:${palette[i]}"></i>${esc(g)}</button>`).join("")}</div>`;
}
function sources(rows) {
  const unique = new Map(rows.map((p) => [p.source + "|" + p.study, p]));
  const links = [...unique.values()]
    .map(
      (p) =>
        `<a href="#study/${esc(p.study)}">${esc(author(p))} · ${unique.size > 1 ? esc(p.group) : esc(p.locator.split(" (")[0])} →</a>`,
    )
    .join("");
  const list = `<div class="links">${links}</div>`;
  return unique.size > 2 ? `<details><summary>Sources (${unique.size})</summary>${list}</details>` : list;
}
function panel(id) {
  const rows = rowsFor(id),
    [place, title, description] = panels[id],
    groups = groupNames(rows);
  const totals = rows.filter((r) => r.total);
  return `<article id="${esc(id)}"><div class="eyebrow">${esc(place)}</div><h3>${esc(title)}</h3><p>${esc(description)}</p>
 ${id === "joint" ? legend(groups) : ""}<svg role="group" aria-label="${esc(title)}, ${esc(place)}"></svg>
 ${totals.length ? `<div class="sum">${totals.map((t) => `<button data-key="${esc(slug(t))}">${esc(rowLabel(t))}</button>`).join("")}</div>` : ""}
 ${sources(rows)}
 <details><summary>View data (${rows.length})</summary><table><thead><tr><th>Age group</th><th>Series</th><th>Value</th></tr></thead><tbody>
 ${rows.map((t) => `<tr data-key="${esc(slug(t))}"><td>${esc(t.label)}</td><td>${esc([t.group || author(t), t.pop].filter(Boolean).join(" · "))}</td><td><button aria-label="${esc(rowLabel(t))}">${esc(fmt(t))}</button></td></tr>`).join("")}
 </tbody></table></details></article>`;
}
function draw(article) {
  const id = article.id,
    svg = article.querySelector("svg"),
    w = article.clientWidth,
    outbreak = id === "epidemics",
    dense = id.startsWith("survey"),
    h = outbreak ? 390 : dense ? 300 : 265;
  const [, , , max, end] = panels[id],
    rows = rowsFor(id).filter((p) => !p.total),
    groups = dense ? groupNames(rowsFor("survey1")) : groupNames(rows);
  const categorical = id === "rise",
    tails = rows.some((p) => p.hi === null) && !categorical;
  const limits = [...new Set(rows.filter((p) => p.hi === null).map((p) => p.lo))].sort((a, b) => a - b);
  const gap = w < 440 ? 30 : 36;
  const tailX = (lo) => w - 16 - gap * (limits.length - 1 - limits.indexOf(lo));
  const left = outbreak ? 56 : 40,
    right = w - (tails ? 51 + gap * (limits.length - 1) : 15),
    bottom = h - 50,
    top = 15;
  // Plot reciprocal titers at equal spacing per doubling. Labels stay in source units.
  const gmt = rows[0].field === "gmt";
  const min = gmt ? 8 : outbreak ? 0.01 : 0;
  const scale = gmt ? Math.log2 : outbreak ? Math.log10 : (v) => v;
  const x = (v) => left + (v / end) * (right - left),
    base = outbreak ? bottom - 36 : bottom,
    y = (v) =>
      outbreak && v === 0
        ? bottom
        : base - ((scale(v) - scale(min)) / (scale(max) - scale(min))) * (base - top);
  const line = (a, b, c, d, stroke = "var(--grid)") =>
    `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="${stroke}"/>`;
  const txt = (a, b, t, anchor = "middle") => `<text x="${a}" y="${b}" text-anchor="${anchor}">${t}</text>`;
  let s = "";
  const step = max === 4 ? 1 : max / 5;
  for (let i = min; i <= max; i = gmt ? i * 2 : outbreak ? i * 10 : i + step)
    s +=
      line(left, y(i), w - 10, y(i), i !== min ? "var(--grid)" : "var(--axis)") +
      txt(left - 8, y(i) + 4, i.toLocaleString("en-US") + (rows[0].unit === "%" ? "%" : ""), "end");
  if (outbreak)
    s += line(left, bottom, w - 10, bottom, "var(--axis)") + txt(left - 8, bottom + 4, "0", "end");
  if (categorical) s += txt(x(0.5), bottom + 19, "Under 15") + txt(x(1.5), bottom + 19, "15+");
  else {
    const ticks =
      outbreak && w < 440
        ? [0, 15, 30, 45, 60]
        : end === 16
          ? [1, 3, 5, 7, 9, 11, 13, 15]
          : end === 15
            ? [0, 3, 6, 9, 12, 15]
            : Array.from({ length: end === 20 ? 5 : 7 }, (_, i) => (i * end) / (end === 20 ? 4 : 6));
    for (const v of ticks) s += txt(x(v), bottom + 19, v);
    if (tails)
      s +=
        line(right + 9, top, right + 9, bottom, "var(--axis)") +
        limits.map((lo) => txt(tailX(lo), bottom + 19, lo + "+")).join("");
  }
  s += txt(
    (left + right) / 2,
    h - 5,
    id === "cuba"
      ? "Age at first dose (months)"
      : id.startsWith("fox")
        ? "Age in 1953 (years)"
        : "Age (years)",
  );
  let spans = "",
    marks = "";
  for (const p of rows) {
    const i = Math.max(groups.indexOf(p.group), 0),
      color = palette[i],
      tail = p.hi === null;
    const cx = categorical
        ? x((p.label === "Under 15" ? 0.5 : 1.5) + (i - 0.5) * 0.17)
        : tail
          ? tailX(p.lo)
          : x(p.study === "moscow" ? p.lo : (p.lo + p.hi) / 2),
      cy = y(p.value);
    const attr = `data-key="${slug(p)}" style="color:${color}"`;
    if (!tail && !categorical && p.study !== "moscow") {
      spans += `<path ${attr} class="span" d="M${x(p.lo)},${cy}H${x(p.hi)}" stroke="${color}" stroke-width="1.5" opacity="${dense ? 0.14 : 0.42}"/>`;
    }
    const ring =
      (outbreak && p.study === "peart") || id === "peart" || p.key === "ws1948_par_15_19" || categorical;
    const shape = [
      '<circle r="4.6"/>',
      '<rect x="-4" y="-4" width="8" height="8" rx=".6"/>',
      '<path d="M0 -6L5 0L0 6L-5 0Z"/>',
      '<path d="M0 -6L5 4H-5Z"/>',
      '<path d="M-5 -2H-2V-5H2V-2H5V2H2V5H-2V2H-5Z"/>',
    ][i];
    marks += `<g class="mark" ${attr} data-x="${cx}" data-y="${cy}" transform="translate(${cx} ${cy})" tabindex="0" role="button" aria-label="${esc(rowLabel(p))}"><circle class="halo" r="8" fill="transparent"/><g fill="${ring ? "white" : color}" stroke="${ring ? color : "white"}" stroke-width="${ring ? 2 : 1}">${shape}</g></g>`;
  }
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
  svg.innerHTML = s + spans + marks;
}
let page, pinned, chosen, preview;
function detail(p, study = false) {
  const [place, title] = panels[p.panel];
  const alternate = points.find(
    (q) =>
      q !== p && q.source === p.source && q.key === p.key && q.field === p.field && pageFor(q) !== pageFor(p),
  );
  return `<div class="eyebrow">${esc(place)} · ${esc(author(p))} · ${esc(p.locator)}</div>
 <h3>${esc(title)} &nbsp; / &nbsp; ${esc(rowLabel(p))}</h3>
 <p>${esc(p.base)} · ${esc(p.why)}</p>
 ${p.key === "ws1948_par_15_19" ? "<p>9 / 6,200 gives 1.45 per 1,000. The explorer retains the printed rate of 1.6 per 1,000.</p>" : ""}
 <details ${study ? "open" : ""}><summary>Source and original grouping</summary>
 <p>${esc(cite(p).authors_year)}. <em>${esc(cite(p).title_original)}</em></p>
 <p>Reported age group &nbsp; ${esc(p.raw)} ${p.interval ? " · " + esc(p.interval) + " years" : ""}</p>
 <p>${esc(p.note)}</p><small>${esc(p.table)} · ${esc(p.key)} · ${esc(p.field)} · ${esc(p.setting)} · ${esc(p.eu)} · Primary extract ${esc(p.primary)}</small></details>
 <div class="links">${alternate ? `<a href="#${enc(pageFor(alternate))}/${enc(slug(alternate))}">See this value in ${esc(pages[pageFor(alternate)][0])}</a>` : ""}${study ? `<a href="#${enc(pageFor(p))}/${enc(slug(p))}">← Return to highlighted value</a>` : `<a href="#study/${enc(p.study)}/${enc(slug(p))}">Explore ${esc(studies[p.study].info[0])} study →</a>`}</div>`;
}
function studyPage(k, p, t, source, report) {
  const {
    info: [name, years, country, description],
    pubs,
  } = studies[k];
  return `<div class="crumb"><a href="#studies">Studies</a> &nbsp; / &nbsp; ${esc(country)}</div>
 <h1>${esc(name)}${years ? " · " + (pubs.length ? "" : "Published ") + esc(years) : ""}</h1><p class="intro">${esc(description)}</p>
 ${p ? `<section class="record">${detail(p, true)}</section>` : ""}
 ${
   pubs.length
     ? `<section class="section"><h2>Figures in this study</h2>
 ${inStudy(k)
   .map((key) => entryForStudy(key, k))
   .join("")}</section>`
     : ""
 }
 <section id="studyPlots"></section>
 ${studySourceViews(k)}
 ${studyReports(k, report, source)}
 ${archive(k, t, source)}
 <section class="section"><h2>Linked publications</h2>
 ${(pubs.length ? pubs : Object.keys(studies[k].links).map((s) => papers[s]))
   .map((b) => {
     const keys = [...new Set(points.filter((r) => r.source === b.source_id && r.study === k).map(pageFor))];
     return `<div class="pub"><b>${paperLink(b.source_id)}</b><p>${esc(b.title_original)}. ${esc(b.journal_citation)}</p><div class="links">${keys.map((key) => link(key, k === "portugal" ? points.find((r) => r.source === b.source_id && pageFor(r) === key).group : k)).join("")}
 ${b.extraction_file ? `<a href="https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/main/extractions/${encodeURIComponent(b.source_id)}.json" target="_blank" rel="noopener">Extraction ↗</a>` : ""}</div></div>`;
   })
   .join("")}</section>`;
}
function entryForStudy(key, k) {
  const rows = points.filter((p) => p.study === k && pageFor(p) === key);
  return entry(key, [...new Set(rows.map((p) => author(p) + " · " + p.locator))].join(" / "), k);
}
function measure(k) {
  const [title, intro, ids, note] = pages[k],
    groups = groupNames(rowsFor(ids[0]));
  let guide = "Select a point to highlight its series and inspect the value. ";
  if (k === "outbreaks")
    guide += "Open circles are calculated from counts. Select any rate to see its original units. ";
  if (k === "risk") guide += "Open circles show calculated percentages or a disputed printed rate. ";
  if (["cases", "risk", "household", "conversion", "outbreaks", "surveys", "portugal"].includes(k))
    guide += "Thin lines span reported age groups. ";
  if (k === "cases") guide += "Coverage in year order is 22, 33, 45 and 47 states, each plus DC.";
  return (
    crumb(title) +
    `<h1>${title}</h1><p class="intro">${intro}</p>
 <p class="note">${note}</p>
 ${k === "surveys" || k === "portugal" ? `<div class="switch"><a href="#surveys" aria-current="${k === "surveys"}">All surveys</a><a href="#portugal" aria-current="${k === "portugal"}">Portugal comparison</a></div>` : ""}
 <div class="tools">${legend(groups)}${k === "surveys" ? populationPicker() : ""}</div><div class="grid ${ids.length === 1 ? "solo" : ""}">${ids.map(panel).join("")}</div>
 <div id="inspect"></div><div class="hint">${guide} Use View data for overlapping points.</div>
 <div class="links"><b>Related measurements</b>${{ secondary: ["risk", "household"], firstdose: ["secondary", "risk"], deaths: ["risk", "cases"], outbreaks: ["risk", "cases"], surveys: ["portugal", "antibody"], portugal: ["surveys", "antibody"], risk: ["outbreaks", "cases", "deaths", "secondary", "conversion"], cases: ["risk", "outbreaks"], conversion: ["risk", "antibody"], antibody: ["surveys", "conversion", "household"], household: ["rise", "antibody"], rise: ["household"] }[k].map((other) => link(other)).join("")}</div><div class="links"><b>Browse all studies</b>${entries(
   topics,
 )
   .filter(([, t]) => t.charts.includes(k))
   .map(([id]) => topicLink(id))
   .join("")}</div>`
  );
}
const population = (p) => p.group + " · " + p.pop;
function populationPicker() {
  const options = [...new Set(rowsFor("survey1").map(population))].sort();
  return `<label>Highlight a sample <select id="population"><option value="">All samples</option>${options.map((o) => `<option>${esc(o)}</option>`).join("")}</select></label>`;
}
// A page defines which panels can coordinate. Within it, the series is
// the evidence context plus the legend and sample strata, independent of
// the x coordinate, the panel facet and the measured value.
const seriesFacets = ["study", "source", "setting", "group", "pop"];
function sameSeries(p, q) {
  return !p.total && !q.total && seriesFacets.every((key) => p[key] === q[key]);
}
function related(p, q) {
  if (p === q) return true;
  if (p.study !== q.study || p.group !== q.group) return false;
  if (p.pop)
    return p.source === q.source && p.setting === q.setting && p.pop === q.pop && p.interval === q.interval;
  if (p.study === "moscow") return p.key === q.key || p.total || q.total;
  if (p.study === "fox" && p.panel.startsWith("fox")) return p.label === q.label || p.total || q.total;
  return false;
}
function highlight() {
  const p = pinned || preview;
  main.querySelectorAll("[data-key]").forEach((el) => {
    const q = find(el.dataset.key);
    const match = chosen === q.group || chosen === q.study || (q.pop && population(q) === chosen);
    // Hover inspects a point. A pinned series survives pointer movement.
    const active = pinned && !pinned.total ? sameSeries(pinned, q) : p ? related(p, q) : match;
    el.classList.toggle("dim", !!(p || chosen) && !active);
    el.classList.toggle("hot", !!(p || chosen) && active);
    el.classList.toggle("target", q === p);
    el.classList.toggle("inspected", q === preview || q === pinned);
    if (el.matches(".mark,.span"))
      el.style.pointerEvents = chosen && !Object.hasOwn(studies, chosen) && !match ? "none" : "";
  });
  main
    .querySelectorAll("[data-group]")
    .forEach((b) => b.setAttribute("aria-pressed", b.dataset.group === chosen));
}
// Report nearby marks without jittering their age or value.
function neighbors(p) {
  const marks = [...document.getElementById(p.panel).querySelectorAll(".mark")];
  const a = marks.find((m) => m.dataset.key === slug(p));
  if (!a) return "";
  const near = marks.filter(
    (m) => m !== a && Math.hypot(m.dataset.x - a.dataset.x, m.dataset.y - a.dataset.y) <= 10,
  );
  if (!near.length) return "";
  return `<details><summary>Other points here (${near.length})</summary>${near.map((m) => `<button class="near" data-key="${m.dataset.key}">${esc(rowLabel(find(m.dataset.key)))}</button>`).join("")}</details>`;
}
function inspect(scroll = false) {
  const picker = document.getElementById("population");
  if (picker)
    picker.value = pinned?.pop ? population(pinned) : chosen && chosen.includes(" · ") ? chosen : "";
  const box = document.querySelector("#inspect");
  if (!pinned) document.querySelector(".grid").before(box);
  box.innerHTML = pinned
    ? `<button class="close" id="clear">Clear ×</button>${detail(pinned)}${neighbors(pinned)}`
    : chosen
      ? `<button id="clear">Clear highlight ×</button> &nbsp; ${esc(studies[chosen]?.info[0] || chosen)}`
      : "";
  if (pinned) {
    // Place the inspector below the selected row without separating adjacent panels.
    const ids = pages[page][2];
    const index = ids.indexOf(pinned.panel);
    const last = innerWidth > 810 && index % 2 === 0 && ids[index + 1] ? index + 1 : index;
    document.getElementById(ids[last]).after(box);
    box.style.gridColumn = "1 / -1";
  }
  highlight();
  if (scroll && pinned) box.scrollIntoView({ block: "nearest" });
}
function select(p, group) {
  pinned = p;
  chosen = group;
  preview = null;
  tip.hidden = true;
  history.replaceState(
    null,
    "",
    "#" + page + (p ? "/" + slug(p) : group ? "/" + encodeURIComponent(group) : ""),
  );
  inspect(true);
}
function route() {
  let [name, id, key, t, source, index] = location.hash.slice(1).split("/");
  try {
    if (id) id = decodeURIComponent(id);
    if (name === "series" && key) key = decodeURIComponent(key);
    if (source) source = decodeURIComponent(source);
  } catch {
    id = null;
  }
  page = Object.hasOwn(pages, name) ? name : null;
  pinned = page ? find(id) : null;
  if (pinned && pageFor(pinned) !== page) pinned = null;
  chosen =
    page &&
    !pinned &&
    (groupNames(points.filter((p) => pageFor(p) === page)).includes(id) ||
      (page === "surveys" && rowsFor("survey1").some((p) => population(p) === id)) ||
      (Object.hasOwn(studies, id) &&
        inStudy(id).includes(page) &&
        new Set(points.filter((p) => pageFor(p) === page).map((p) => p.study)).size > 1))
      ? id
      : null;
  preview = null;
  tip.hidden = true;
  let content;
  const comparing = name === "compare" && Object.hasOwn(cloudPages, id);
  if (comparing) content = cloudPage(id);
  else if (name === "compare") content = comparisonIndex();
  else if (page) content = measure(page);
  else if (name === "study" && Object.hasOwn(studies, id)) {
    const p = find(key);
    if (
      key !== "rows" ||
      !Object.hasOwn(topics, t) ||
      !entries(studies[id].links).some(([s, b]) => (!source || source === s) && b.topics[t])
    )
      t = null;
    content = studyPage(id, p?.study === id ? p : null, t, source, key === "report" ? location.hash.split("/")[3] : null);
  } else if (["studies", "papers", "all"].includes(name)) content = directory(name, id);
  else if (name === "coverage") content = coveragePage();
  else if (name === "reports") content = reportPage(id || "", key, Object.hasOwn(studies, t) ? t : null);
  else if (name === "charts") content = chartDirectory(id);
  else if (name === "series") content = seriesGallery(id || "", key, t);
  else if (name === "source-views") content = sourceViewDirectory();
  else if (name === "figures") content = figures(id);
  else if (name === "topic" && Object.hasOwn(topics, id)) content = topicPage(id, key);
  else if (name === "paper" && Object.hasOwn(papers, id)) content = paperPage(id);
  else if (name === "search") content = searchPage(id || "", t, key);
  else content = landscape();
  main.innerHTML = content;
  if (name === "series") drawGallery();
  document.title = main.querySelector("h1").textContent + " · Polio evidence explorer";
  main.focus({ preventScroll: true });
  window.scrollTo(0, 0);
  if (comparing) mountCloud(id, key, t);
  if (name === "study" && Object.hasOwn(studies, id)) {
    mountPlots(id, t, t ? source : null);
    if (key === "clinical" || key === "cases") document.getElementById("sourceViews")?.scrollIntoView();
    if (key === "report") {
      const target = document.querySelector("#reports .pickedReport") || document.getElementById("reports");
      target?.scrollIntoView({ block: "center" });
    }
    if (t) loadRows(id, t, source, index);
  }
  if (page) {
    main.querySelectorAll("article").forEach(draw);
    inspect();
    if (pinned) {
      const article = document.getElementById(pinned.panel);
      article.scrollIntoView({ block: "nearest" });
      if (document.querySelector("#inspect").getBoundingClientRect().bottom > innerHeight)
        article.scrollIntoView({ block: "start" });
    }
  }
}
main.addEventListener("change", (e) => {
  if (e.target.id === "population") select(null, e.target.value);
});
main.addEventListener("click", (event) => {
  const el = event.target.closest("[data-key],[data-group],#clear");
  if (!el || !page) return;
  const p = find(el.dataset.key),
    g = el.dataset.group;
  select(p === pinned ? null : p, g === chosen ? null : g);
});
function hover(event) {
  const el = event.target.closest("article [data-key]");
  if (!el || !page) return;
  preview = find(el.dataset.key);
  highlight();
  const b = el.getBoundingClientRect();
  tip.innerHTML = `<b>${esc(rowLabel(preview))}</b><br>${esc(preview.base)}`;
  tip.hidden = false;
  tip.style.left = Math.max(6, Math.min(innerWidth - tip.offsetWidth - 8, b.left + b.width / 2 - 30)) + "px";
  tip.style.top = (b.top > tip.offsetHeight + 14 ? b.top - tip.offsetHeight - 8 : b.bottom + 8) + "px";
}
function leave() {
  if (preview) {
    preview = null;
    tip.hidden = true;
    highlight();
  }
}
main.addEventListener("pointerover", (e) => {
  if (e.pointerType !== "touch") hover(e);
});
main.addEventListener("pointerout", (e) => {
  if (e.target.closest("article [data-key]") && !document.activeElement.matches(".mark:focus")) leave();
});
main.addEventListener("focusin", hover);
main.addEventListener("focusout", leave);
window.addEventListener("scroll", () => {
  if (!preview || !document.activeElement.matches(".mark:focus")) leave();
  else tip.hidden = true;
});
window.addEventListener("keydown", (e) => {
  if (e.key === "Escape") main.querySelector(".cloudRead [data-clear]")?.click();
  if (e.key === "Escape" && page) select();
  if (["Enter", " "].includes(e.key) && e.target.matches(".mark")) {
    e.preventDefault();
    select(find(e.target.dataset.key));
  }
});
// Mobile browser chrome changes viewport height during scrolling. Keep open details intact.
let layoutWidth = innerWidth;
window.addEventListener("resize", () => {
  if (innerWidth === layoutWidth) return;
  layoutWidth = innerWidth;
  if (page) {
    main.querySelectorAll("article").forEach(draw);
    inspect();
  }
});
window.addEventListener("hashchange", route);
route();
Object.assign(globalThis, {
  data,
  studies,
  reports,
  reportLink,
  cloudPages,
  reportRows,
  figureRows,
  cloudLink,
  cloudRows,
  sourceViews,
  seriesGallery,
  drawGallery,
  buildPanelCsv,
  buildPlotCsv,
  main,
});
document.documentElement.dataset.ready = "1";
