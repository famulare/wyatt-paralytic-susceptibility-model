"use strict";
const { studies, points } = data;
const main = document.querySelector("main"),
  tip = document.querySelector("#tip");
const pages = {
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
const families = [
  ["Occurrence of paralysis", ["risk", "cases"]],
  ["Antibody measurements", ["antibody", "conversion"]],
  ["Household contacts", ["household", "rise"]],
];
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
const groupNames = (rows) => [...new Set(rows.map((p) => p.group).filter(Boolean))].sort();
const inStudy = (k) =>
  Object.keys(pages).filter((page) => points.some((p) => p.study === k && pageFor(p) === page));
const cite = (p) => studies[p.study].pubs.find((b) => b.source_id === p.source);
const author = (p) => cite(p).authors_year.split(" ")[0];
const studyTitle = (k) => studies[k].info.slice(0, 2).join(" · ");
const crumb = (label) => `<div class="crumb"><a href="#home">Measurements</a> &nbsp; / &nbsp; ${label}</div>`;
const link = (k, study = "") => `<a href="#${k}${study ? "/" + study : ""}">${pages[k][0]}</a>`;
const entry = (k, desc, study = "") =>
  `<a class="entry" href="#${k}${study ? "/" + study : ""}"><span>${pages[k][0]}<small>${desc}</small></span></a>`;
function directory() {
  return Object.entries(studies)
    .map(
      ([k, { info }]) =>
        `<div class="study"><a href="#study/${k}">${info[0]}</a><span>${info[1]}</span><div class="links">${inStudy(
          k,
        )
          .map((page) => link(page, k))
          .join("")}</div></div>`,
    )
    .join("");
}
function landscape() {
  const sub = {
    risk: "Residents in each age group",
    cases: "Age groups among reported cases",
    antibody: "Prevalence and geometric mean titer",
    conversion: "Initially antibody-negative children",
    household: "Baseline age and survey year",
    rise: "Prior immunity and age",
  };
  return `<div class="home"><div class="eyebrow">Primary observations &nbsp; / &nbsp; 1948–1961</div><h1>What did polio studies measure?</h1>
 <p class="intro">Explore selected measurements from five investigations by age, place and year.</p></div>
 <div class="columns">${families.map(([title, keys]) => `<section><h2>${title}</h2>${keys.map((k) => entry(k, sub[k])).join("")}</section>`).join("")}</div>
 <h2>Browse by study</h2><br>${directory()}`;
}
const palette = ["#026ba2", "#bd4a20", "#00796b", "#7852a0"];
const rowLabel = (p) =>
  [p.total || p.panel === "rise" ? p.label : "Age " + p.label, p.group, fmt(p)].filter(Boolean).join(" · ");
const rowsFor = (id) =>
  points
    .filter((p) => p.panel === id)
    .sort((a, b) => a.total - b.total || a.lo - b.lo || a.group.localeCompare(b.group));
function legend(groups) {
  return `<div class="legend">${groups.map((g, i) => `<button data-group="${g}" aria-pressed="false"><i style="--c:${palette[i]}"></i>${g}</button>`).join("")}</div>`;
}
function panel(id) {
  const rows = rowsFor(id),
    p = rows[0],
    [place, title, description] = panels[id],
    groups = groupNames(rows);
  const totals = rows.filter((r) => r.total);
  return `<article id="${id}"><div class="eyebrow">${place}</div><h3>${title}</h3><p>${description}</p>
 ${id === "joint" ? legend(groups) : ""}<svg role="group" aria-label="${title}, ${place}"></svg>
 ${totals.length ? `<div class="sum">${totals.map((t) => `<button data-key="${slug(t)}">${rowLabel(t)}</button>`).join("")}</div>` : ""}
 <div class="links"><a href="#study/${p.study}">${author(p)} · ${esc(p.locator.split(" (")[0])} →</a></div>
 <details><summary>View data (${rows.length})</summary><table><thead><tr><th>Age group</th><th>Series</th><th>Value</th></tr></thead><tbody>
 ${rows.map((t) => `<tr data-key="${slug(t)}"><td>${esc(t.label)}</td><td>${t.group || author(t)}</td><td><button aria-label="${esc(rowLabel(t))}">${fmt(t)}</button></td></tr>`).join("")}
 </tbody></table></details></article>`;
}
function draw(article) {
  const id = article.id,
    svg = article.querySelector("svg"),
    w = article.clientWidth,
    h = 265;
  const [, title, , max, end] = panels[id],
    rows = rowsFor(id).filter((p) => !p.total),
    groups = groupNames(rows);
  const categorical = id === "rise",
    tails = rows.some((p) => p.hi === null) && !categorical;
  const limits = [...new Set(rows.filter((p) => p.hi === null).map((p) => p.lo))].sort((a, b) => a - b);
  const tailX = (lo) => w - 21 - 36 * (limits.length - 1 - limits.indexOf(lo));
  const left = 40,
    right = w - (tails ? 56 + 36 * (limits.length - 1) : 15),
    bottom = h - 50,
    top = 15;
  // Plot reciprocal titers at equal spacing per doubling. Labels stay in source units.
  const gmt = rows[0].field === "gmt";
  const min = gmt ? 8 : 0;
  const scale = gmt ? Math.log2 : (v) => v;
  const x = (v) => left + (v / end) * (right - left),
    y = (v) => bottom - ((scale(v) - scale(min)) / (scale(max) - scale(min))) * (bottom - top);
  const line = (a, b, c, d, stroke = "#dce4e7") =>
    `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="${stroke}"/>`;
  const txt = (a, b, t, anchor = "middle") => `<text x="${a}" y="${b}" text-anchor="${anchor}">${t}</text>`;
  let s = "";
  const step = max === 4 ? 1 : max / 5;
  for (let i = min; i <= max; i = gmt ? i * 2 : i + step)
    s +=
      line(left, y(i), w - 10, y(i), i !== min ? "#dce4e7" : "#9caeb6") +
      txt(left - 8, y(i) + 4, i + (rows[0].unit === "%" ? "%" : ""), "end");
  if (categorical) s += txt(x(0.5), bottom + 19, "Under 15") + txt(x(1.5), bottom + 19, "15+");
  else {
    const ticks =
      end === 16
        ? [1, 3, 5, 7, 9, 11, 13, 15]
        : end === 15
          ? [0, 3, 6, 9, 12, 15]
          : Array.from({ length: end === 20 ? 5 : 7 }, (_, i) => (i * end) / (end === 20 ? 4 : 6));
    for (const v of ticks) s += txt(x(v), bottom + 19, v);
    if (tails)
      s +=
        line(right + 9, top, right + 9, bottom, "#abbec6") +
        limits.map((lo) => txt(tailX(lo), bottom + 19, lo + "+")).join("");
  }
  s += txt((left + right) / 2, h - 5, id.startsWith("fox") ? "Age in 1953 (years)" : "Age (years)");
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
      spans += `<path ${attr} class="span" d="M${x(p.lo)},${cy}H${x(p.hi)}" stroke="${color}" stroke-width="1.5" opacity=".42"/>`;
    }
    const ring = id === "peart" || p.key === "ws1948_par_15_19" || categorical;
    const shape = [
      '<circle r="4.6"/>',
      '<rect x="-4" y="-4" width="8" height="8" rx=".6"/>',
      '<path d="M0 -6L5 0L0 6L-5 0Z"/>',
      '<path d="M0 -6L5 4H-5Z"/>',
    ][i];
    marks += `<g class="mark" ${attr} transform="translate(${cx} ${cy})" tabindex="0" role="button" aria-label="${esc(rowLabel(p))}"><circle class="halo" r="8" fill="transparent"/><g fill="${ring ? "white" : color}" stroke="${ring ? color : "white"}" stroke-width="${ring ? 2 : 1}">${shape}</g></g>`;
  }
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
  svg.innerHTML = s + spans + marks;
}
let page, pinned, chosen, preview;
function detail(p, study = false) {
  const [place, title] = panels[p.panel];
  return `<div class="eyebrow">${place} · ${author(p)} · ${esc(p.locator)}</div>
 <h3>${title} &nbsp; / &nbsp; ${esc(rowLabel(p))}</h3>
 <p>${esc(p.base)} · ${esc(p.why)}</p>
 ${p.key === "ws1948_par_15_19" ? "<p>9 / 6,200 gives 1.45 per 1,000. This figure keeps the printed 1.6.</p>" : ""}
 <details ${study ? "open" : ""}><summary>Source and original grouping</summary>
 <p>${esc(cite(p).authors_year)}. <em>${esc(cite(p).title_original)}</em></p>
 <p>Reported age group &nbsp; ${esc(p.raw)} ${p.interval ? " · " + p.interval + " years" : ""}</p>
 <p>${esc(p.note)}</p><small>${esc(p.table)} · ${esc(p.key)} · ${esc(p.field)} · ${esc(p.setting)} · ${esc(p.eu)} · Primary extract ${p.primary}</small></details>
 <div class="links">${study ? `<a href="#${pageFor(p)}/${slug(p)}">← Return to highlighted value</a>` : `<a href="#study/${p.study}/${slug(p)}">Explore ${studies[p.study].info[0]} study →</a>`}</div>`;
}
function studyPage(k, p) {
  const {
    info: [name, years, country, description],
    pubs,
  } = studies[k];
  return `<div class="crumb"><a href="#studies">Studies</a> &nbsp; / &nbsp; ${country}</div>
 <h1>${name} · ${years}</h1><p class="intro">${description}</p>
 ${p ? `<section class="record">${detail(p, true)}</section>` : ""}
 <section class="section"><h2>Measurements in this study</h2>
 ${inStudy(k)
   .map((key) => entryForStudy(key, k))
   .join("")}</section>
 <section class="section"><h2>Linked publications</h2>
 ${pubs
   .map((b) => {
     const keys = [...new Set(points.filter((r) => r.source === b.source_id && r.study === k).map(pageFor))];
     return `<div class="pub"><b>${esc(b.authors_year)}</b><p>${esc(b.title_original)}. ${esc(b.journal_citation)}</p><div class="links">${keys.map((key) => link(key, k)).join("") || "<small>Publication linked to this investigation · Outside the plotted selection</small>"}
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
  let guide = "Select a point for its source. ";
  if (k === "risk") guide += "Open circles show calculated percentages or a disputed printed rate. ";
  if (["cases", "risk", "household", "conversion"].includes(k))
    guide += "Thin lines span reported age groups. ";
  if (k === "cases") guide += "Coverage in year order is 22, 33, 45 and 47 states, each plus DC.";
  return (
    crumb(title) +
    `<h1>${title}</h1><p class="intro">${intro}</p>
 <p class="note">${note}</p>${legend(groups)}<div class="grid ${ids.length === 1 ? "solo" : ""}">${ids.map(panel).join("")}</div>
 <div id="inspect"></div><div class="hint">${guide} Use View data for overlapping points.</div>
 <div class="links"><b>Related measurements</b>${{ risk: ["cases", "conversion"], cases: ["risk"], conversion: ["risk", "antibody"], antibody: ["conversion", "household"], household: ["rise", "antibody"], rise: ["household"] }[k].map((other) => link(other)).join("")}</div>`
  );
}
function related(p, q) {
  if (p === q) return true;
  if (p.study !== q.study || p.group !== q.group) return false;
  if (p.study === "moscow") return p.key === q.key || p.total || q.total;
  if (p.study === "fox" && p.panel.startsWith("fox")) return p.label === q.label || p.total || q.total;
  return false;
}
function highlight() {
  const p = preview || pinned;
  main.querySelectorAll("[data-key]").forEach((el) => {
    const q = find(el.dataset.key);
    const active = p ? related(p, q) : chosen === q.group || chosen === q.study;
    el.classList.toggle("dim", !!(p || chosen) && !active);
    el.classList.toggle("hot", !!(p || chosen) && active);
    el.classList.toggle("target", q === p);
    if (el.matches(".mark,.span"))
      el.style.pointerEvents = chosen && !Object.hasOwn(studies, chosen) && q.group !== chosen ? "none" : "";
  });
  main
    .querySelectorAll("[data-group]")
    .forEach((b) => b.setAttribute("aria-pressed", b.dataset.group === chosen));
}
function inspect(scroll = false) {
  const box = document.querySelector("#inspect");
  if (!pinned) document.querySelector(".grid").before(box);
  box.innerHTML = pinned
    ? `<button class="close" id="clear">Clear ×</button>${detail(pinned)}`
    : chosen
      ? `<button id="clear">Clear highlight ×</button> &nbsp; ${studies[chosen]?.info[0] || chosen}`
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
  history.replaceState(null, "", "#" + page + (p ? "/" + slug(p) : group ? "/" + group : ""));
  inspect(true);
}
function route() {
  const [name, id, key] = location.hash.slice(1).replaceAll("%20", " ").split("/");
  page = Object.hasOwn(pages, name) ? name : null;
  pinned = page ? find(id) : null;
  if (pinned && pageFor(pinned) !== page) pinned = null;
  chosen =
    page &&
    !pinned &&
    (groupNames(points.filter((p) => pageFor(p) === page)).includes(id) ||
      (page === "risk" && ["winston", "peart"].includes(id)))
      ? id
      : null;
  preview = null;
  tip.hidden = true;
  let content;
  if (page) content = measure(page);
  else if (name === "study" && Object.hasOwn(studies, id)) {
    const p = find(key);
    content = studyPage(id, p?.study === id ? p : null);
  } else if (name === "studies")
    content =
      crumb("Studies") +
      "<h1>Studies</h1><p class='intro'>Follow an investigation across its publications and measurements.</p>" +
      directory();
  else content = landscape();
  main.innerHTML = content;
  document.title = main.querySelector("h1").textContent + " · Polio evidence explorer";
  main.focus({ preventScroll: true });
  window.scrollTo(0, 0);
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
main.addEventListener("click", (event) => {
  const el = event.target.closest("[data-key],[data-group],#clear");
  if (!el || !page) return;
  const p = find(el.dataset.key),
    g = el.dataset.group;
  select(p === pinned ? null : p, g === chosen ? null : g);
});
function hover(event) {
  const el = event.target.closest("[data-key]");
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
main.addEventListener("pointerout", leave);
main.addEventListener("focusin", hover);
main.addEventListener("focusout", leave);
window.addEventListener("scroll", leave);
window.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && page) select();
  if (["Enter", " "].includes(e.key) && e.target.matches(".mark")) {
    e.preventDefault();
    select(find(e.target.dataset.key));
  }
});
window.addEventListener("resize", () => {
  if (page) {
    main.querySelectorAll("article").forEach(draw);
    inspect();
  }
});
window.addEventListener("hashchange", route);
route();
