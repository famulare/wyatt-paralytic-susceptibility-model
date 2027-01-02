"use strict";
const { topics, papers } = data;
const entries = Object.entries;
const enc = encodeURIComponent;
const pretty = (s) => String(s ?? "").replaceAll("_", " ");
const topicLink = (k) => `<a href="#topic/${k}">${esc(topics[k].title)}</a>`;
const paperLink = (s) => `<a href="#paper/${enc(s)}">${esc(papers[s].authors_year)}</a>`;
const searchLink = (s) => `<a href="#search/${enc(s)}">${esc(s)}</a>`;
const hasRows = (b) => Object.keys(b.topics).length > 0;
const extracted = (u) => Object.values(u.links).some(hasRows);
function searchForm(q = "") {
  return `<form id="search"><input type="search" aria-label="Search the collection" placeholder="Place, author, year or topic" value="${esc(q)}" required><button>Search</button></form>`;
}
document.addEventListener("submit", (e) => {
  if (e.target.id === "search") {
    e.preventDefault();
    location.hash = "search/" + enc(e.target.querySelector("input").value.trim());
  }
});
// Interleave studies so one large extraction cannot fill the first page.
let figureIndex;
function figureRows() {
  if (!figureIndex) {
    figureIndex = entries(studies).flatMap(([k, u]) =>
      (u.plots || []).map((p) => {
        const pub = papers[p.source],
          place = u.links[p.source].places[p.setting];
        const terms = [
          k,
          u.info[0],
          ...place,
          p.source,
          pub.authors_year,
          pub.title_original,
          pub.year,
          p.title,
          p.sub,
          p.context,
          p.note,
          p.x,
          p.y,
          p.field,
          p.marks,
          p.interval,
          p.breakdown?.panel,
          p.breakdown?.axis,
          p.category?.series,
          p.category?.variable,
          ...p.tags.flatMap((t) => [topics[t].title, topics[t].aliases]),
        ];
        if (p.marks !== "matrix") terms.push(...p.points.map((r) => r[3]));
        return {
          k,
          p,
          text: fold(terms.join(" ")),
          visible: fold([place[0], pub.authors_year, p.title, p.sub, p.context, p.x, p.y].join(" ")),
        };
      }),
    );
  }
  return figureIndex;
}
function figureForm(query = "", scope = "") {
  return `<form id="figureSearch" data-scope="${esc(scope)}" role="search">
    <input type="search" aria-label="Search study figures" value="${esc(query)}" placeholder="Place, year, measure…">
    <button>Find figures</button></form>`;
}
document.addEventListener("submit", (e) => {
  if (e.target.id !== "figureSearch") return;
  e.preventDefault();
  location.hash =
    "series/" + enc(e.target.querySelector("input").value.trim()) + "/" + enc(e.target.dataset.scope) + "/1";
});
function seriesGallery(query = "", scope = "", index) {
  const tag = Object.hasOwn(topics, scope),
    study = Object.hasOwn(studies, scope);
  if (!tag && !study) scope = "";
  const title = tag ? topics[scope].title : study ? studies[scope].info[0] : "Study figures";
  const words = fold(query).split(" ").filter(Boolean);
  const comparisons = entries(pages).filter(([key, page]) => {
    if (tag && !topics[scope].charts.includes(key)) return false;
    return points.some((p) => {
      if (pageFor(p) !== key || (study && p.study !== scope)) return false;
      const terms = fold(
        [
          page[0],
          page[1],
          p.source,
          p.group,
          p.label,
          p.pop,
          p.unit,
          studies[p.study].info[0],
          cite(p).authors_year,
        ].join(" "),
      );
      return words.every((w) => (" " + terms).includes(" " + w));
    });
  });
  const matches = figureRows().filter(
    ({ k, p, text }) =>
      (tag ? p.tags.includes(scope) : study ? k === scope : true) &&
      words.every((w) => (" " + text).includes(" " + w)),
  );
  const score = (row) => words.filter((w) => (" " + row.visible).includes(" " + w)).length;
  if (words.length) matches.sort((a, b) => score(b) - score(a));
  else if (!scope) {
    // Start with three complementary examples before the rest of the studies.
    const first = ["thrupp", "winston", "portugal"];
    const order = (k) => (first.includes(k) ? first.indexOf(k) : first.length);
    matches.sort((a, b) => order(a.k) - order(b.k));
  }
  const ranks = new Map();
  const rows = matches
    .map((row) => {
      const rank = ranks.get(row.k) || 0;
      ranks.set(row.k, rank + 1);
      return { ...row, rank };
    })
    .sort((a, b) => score(b) - score(a) || a.rank - b.rank);
  function preview({ k, p }) {
    const place = studies[k].links[p.source].places[p.setting][0] || studies[k].info[0];
    const unit = p.marks === "forest" ? "Published contrasts" : pretty(p.y);
    const byline = papers[p.source].authors_year.split(",")[0].replace(/\s*\(\d{4}\)$/, "");
    const sub = p.breakdown
      ? p.note
      : pretty(p.sub.startsWith(place + " · ") ? p.sub.slice(place.length + 3) : p.sub);
    return `<a class="seriesPreview" href="#study/${enc(k)}/${p.id}" data-plot="${p.id}">
      <small>${esc(place)} · ${esc(byline)} · ${papers[p.source].year}</small>
      <h3>${esc(plotName(p))}</h3><span>${esc(sub)}</span>
      <div class="plotUnit">${p.breakdown ? esc(p.sub) + " · " : ""}${esc(unit)}${p.marks !== "forest" && p.yscale.startsWith("log") ? " · " + p.yscale : ""}</div><svg aria-hidden="true"></svg>
      <div class="plotX">${esc(p.marks === "forest" ? "Ratio · log₂" : pretty(p.x))}</div>
    </a>`;
  }
  return (
    crumb('<a href="#figures">All figures</a>') +
    `<h1>${esc(title)}</h1>` +
    figureForm(query, scope) +
    `<div class="links">${rows.length.toLocaleString("en-US")} series · ${ranks.size} ${ranks.size === 1 ? "study" : "studies"}
    ${scope ? `<a href="#series/${enc(query)}">Search all studies</a>` : ""}
    ${query ? `<a href="#series//${enc(scope)}">Clear search</a>` : ""}
    ${study ? `<a href="#study/${enc(scope)}">Study records</a>` : ""}</div>
    ${comparisons.length ? `<details class="comparisons" ${!rows.length ? "open" : ""}><summary>Related comparisons · ${comparisons.length}</summary>${comparisons.map(([key, page]) => entry(key, page[1])).join("")}</details>` : ""}
    ${rows.length ? `<div class="gallery">${list(rows, preview, "#series/" + enc(query) + "/" + enc(scope), index, 12)}</div>` : `<p>No study plots match. Try fewer words or <a href="#search/${enc(query)}">search the full inventory</a>.</p>`}`
  );
}
function drawGallery() {
  const byId = new Map(figureRows().map(({ k, p }) => [p.id, { k, p }]));
  for (const box of main.querySelectorAll(".seriesPreview")) {
    const { p, k } = byId.get(box.dataset.plot);
    if (p.marks === "matrix") drawMatrix(box, p, k, true);
    else drawStudy(box, p, k, 0, null, true);
  }
}

function figures(index) {
  const keys = Object.keys(studies).filter((k) => studies[k].plots);
  const n = keys.reduce((a, k) => a + studies[k].plots.length, 0);
  const grids = keys.flatMap((k) => studies[k].plots.filter((p) => p.marks === "matrix").map((p) => [k, p]));
  const views = keys.flatMap((k) =>
    studies[k].plots.filter((p) => p.breakdown?.peers[0] === p.id).map((p) => [k, p]),
  );
  const groups = new Map();
  for (const [k, p] of views) {
    const place = studies[k].links[p.source].places[p.setting][1];
    const name =
      {
        BRA: "São Paulo, Brazil",
        PRT: "Portugal",
        USA: "United States",
        SWE: "Sweden",
        CRI: "Costa Rica",
        MUL: "Newly independent states",
        COL: "Colombia",
        MRT: "Mauritania",
        CHN: k === "xinjiang" ? "Xinjiang, China" : "China",
        DNK: "Denmark",
        FRA: "France",
        TJK: "Tajikistan",
        ITA: "Bari, Italy",
        JPN: "Japan",
      }[place] || studies[k].info[0];
    if (!groups.has(name)) groups.set(name, []);
    groups
      .get(name)
      .push(
        `<a class="entry" href="#study/${enc(k)}/${p.id}/1/panels"><span>${esc(p.title)}<small>${esc(p.breakdown.axis)} × ${esc(p.breakdown.panel.toLowerCase())} · ${papers[p.source].year}</small></span></a>`,
      );
  }
  const plotLink = (k, p, featured = false) =>
    `<a class="entry" href="#study/${enc(k)}/${p.id}"><span>${esc(plotName(p))}<small>${esc(featured ? ({ ISR: "Israel", IND: "India", YEM: "Yemen" }[studies[k].links[p.source].places[p.setting][1]] || studies[k].info[0]) + " · " + papers[p.source].year : pretty(p.sub))}</small></span></a>`;
  function group(k) {
    const u = studies[k];
    return `<section class="section"><h2><a href="#study/${enc(k)}">${esc(u.info[0])}</a></h2>
 ${u.plots
   .slice(0, 3)
   .map((p) => plotLink(k, p))
   .join("")}
 ${
   u.plots.length > 3
     ? `<details><summary>Show ${u.plots.length - 3} more</summary>${u.plots
         .slice(3)
         .map((p) => plotLink(k, p))
         .join("")}</details>`
     : ""
 }</section>`;
  }
  return (
    crumb("Figures") +
    `<h1>All figures</h1><p class="intro">${n.toLocaleString("en-US")} study series and ${Object.keys(pages).length + Object.keys(cloudPages).length} comparisons across ${data.coverage.studies} studies. <a href="#reports">Table & case summaries · ${reports.filter(r => r.plot).length.toLocaleString("en-US")} figures →</a></p>
 <h2>Across studies</h2><div class="comparisonIndex">${cloudEntries()}</div>
 ${figureForm()}<div class="links"><a href="#series">Browse study plots</a><a href="#source-views">Source figures and case records</a><a href="#coverage">Graphical coverage</a><a href="#charts">Study directory</a></div>
 <details class="comparisons"><summary>Browse by measurement</summary>${entries(topics)
   .map(([key, topic]) => {
     const count = figureRows().filter(({ p }) => p.tags.includes(key)).length;
     return count ? `<a class="entry" href="#series//${key}">${esc(topic.title)} · ${count}</a>` : "";
   })
   .join("")}</details>
 <details class="comparisons" id="axisViews"><summary>Switch axes · ${views.length} figures</summary>${[...groups].map(([place, links]) => `<h3>${esc(place)}</h3>${links.join("")}`).join("")}</details>
 <details class="comparisons"><summary>Selected comparisons · ${Object.keys(pages).length}</summary>${Object.keys(
   pages,
 )
   .map((k) => entry(k, pages[k][1]))
   .join("")}</details>
 ${!index || index === "1" ? `<h2>Heatmaps</h2>${grids.map(([k, p]) => plotLink(k, p, true)).join("")}` : ""}
 <h2>Study figures</h2><p>${n.toLocaleString("en-US")} series across ${keys.length} studies, including the heatmaps.</p>${list(keys, group, "#figures", index, 8)}`
  );
}
function landscape() {
  const groups = [...new Set(Object.values(topics).map((t) => t.group))];
  return `<div class="home"><div class="eyebrow">Historical evidence</div><h1>What did polio studies measure?</h1>
 ${searchForm()}<div class="links"><a href="#compare">Compare studies →</a><a href="#compare/incidence">Annual incidence by age</a><a href="#compare/antibodies">Antibodies by age</a></div><div class="links"><a href="#figures">All figures</a> <a href="#series">Browse plots</a> <a href="#reports">Table & case summaries</a> ${["outbreaks", "secondary", "deaths", "surveys"].map((k) => link(k)).join("")}</div></div>
 <div class="columns">${groups
   .map(
     (g) =>
       `<section><h2>${esc(g)}</h2>${entries(topics)
         .filter(([, t]) => t.group === g)
         .map(([k, t]) => `<a class="entry" href="#topic/${k}">${esc(t.title)}</a>`)
         .join("")}</section>`,
   )
   .join("")}</div>`;
}
function list(rows, render, base, index, size = 15, suffix = "") {
  if (!rows.length) return "<p>No matches</p>";
  const pages = Math.ceil(rows.length / size),
    num = Math.min(pages, Math.max(1, parseInt(index, 10) || 1));
  return (
    rows
      .slice((num - 1) * size, num * size)
      .map(render)
      .join("") +
    (pages > 1
      ? `<div class="links pager">${num > 1 ? `<a href="${base}/${num - 1}${suffix}">← Previous</a>` : ""} Page ${num} of ${pages} ${num < pages ? `<a href="${base}/${num + 1}${suffix}">Next →</a>` : ""}</div>`
      : "")
  );
}
const rowLink = (k, t, s = "") => `#study/${enc(k)}/rows/${t}/${enc(s)}`;
function studyItem(k, t = "") {
  const u = studies[k],
    [name, years] = u.info;
  const graphical = t ? u.plotTags?.includes(t) : u.plots?.length || sourceViews(k).length;
  const authors = Object.keys(u.links)
    .filter((s) => !t || u.links[s].topics[t])
    .map((s) => {
      const p = papers[s],
        name = p.authors_year || s;
      return name.length > 42 && name.includes(",") ? name.split(",")[0] + " et al. (" + p.year + ")" : name;
    });
  return `<a class="entry" href="${t ? rowLink(k, t) : "#study/" + enc(k)}"><span>${esc(name)}<small>${esc(authors.slice(0, 2).join(" · "))}${authors.length > 2 ? " + " + (authors.length - 2) : ""} ${graphical ? " · Figures" : ""} ${!extracted(u) ? " · Catalog only" : ""}</small></span></a>`;
}
function paperItem(s) {
  return `<a class="entry" href="#paper/${enc(s)}"><span>${esc(papers[s].authors_year)}<small>${esc(papers[s].title_original)}</small></span></a>`;
}
function directory(kind, index) {
  const pubs = kind === "papers",
    all = kind === "all",
    title = pubs ? "Publications" : "Studies";
  const keys = pubs ? Object.keys(papers) : Object.keys(studies).filter((k) => all || extracted(studies[k]));
  return (
    crumb(title) +
    `<h1>${title}</h1>${searchForm()}
 <div class="links">${pubs ? "" : `<a href="#${all ? "studies" : "all"}">${all ? "Studies with records" : "Include catalog-only studies"}</a>`}${keys.length} ${title.toLowerCase()}</div>` +
    list(keys, pubs ? paperItem : (k) => studyItem(k), "#" + kind, index)
  );
}
function topicPage(t, index) {
  const { title, group, charts } = topics[t];
  const keys = Object.keys(studies).filter((k) => Object.values(studies[k].links).some((b) => b.topics[t]));
  keys.sort(
    (a, b) => Number(!!studies[b].plotTags?.includes(t)) - Number(!!studies[a].plotTags?.includes(t)),
  );
  return (
    crumb(esc(group)) +
    `<h1>${esc(title)}</h1>
 ${cloudEntries(t)}
 ${figureRows().some(({ p }) => p.tags.includes(t)) ? `<div class="links"><a href="#series//${t}">Browse ${figureRows().filter(({ p }) => p.tags.includes(t)).length} study plots</a></div>` : ""}
 ${charts.map((k) => entry(k, pages[k][1])).join("")}
 <section class="section"><h2>Studies · ${keys.length}</h2>${list(keys, (k) => studyItem(k, t), "#topic/" + t, index)}</section>`
  );
}
function paperPage(s) {
  const p = papers[s];
  return `<div class="crumb"><a href="#papers">Publications</a></div><h1>${esc(p.authors_year)}</h1><p class="intro">${esc(p.title_original)}</p><p>${esc(p.journal_citation)}</p>
 ${p.studies.map((k) => `<section class="section"><h2><a href="#study/${enc(k)}">${esc(studies[k].info[0])}</a></h2>${tableLinks(k, s)}</section>`).join("")}`;
}
const fold = (s) =>
  String(s)
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
let indexRows;
function searchPage(q, idx, side) {
  const words = fold(q).split(" ").filter(Boolean);
  const matches = (s) => words.length && words.every((w) => (" " + s).includes(" " + w));
  if (!indexRows) {
    indexRows = [];
    for (const [k, u] of entries(studies)) {
      for (const [s, b] of entries(u.links)) {
        const p = papers[s];
        const text = fold(
          [u.eu, u.kind, s, p.authors_year, p.title_original, p.year, ...Object.values(b.places).flat()].join(
            " ",
          ),
        );
        const tags = Object.keys(b.topics);
        if (!tags.length) indexRows.push([k, s, null, text]);
        for (const t of tags)
          indexRows.push([
            k,
            s,
            t,
            text + " " + fold(topics[t].title + " " + topics[t].aliases + " " + (b.terms?.[t] || "")),
          ]);
      }
    }
  }
  const keys = new Set(),
    sources = new Set(),
    tags = new Set();
  for (const [k, s, t, text] of indexRows)
    if (matches(text)) {
      keys.add(k);
      sources.add(s);
      if (t) tags.add(t);
    }
  const extraMatches = words.length ? matchingReports(q).length : 0;
  const base = "#search/" + enc(q),
    showPapers = side === "papers";
  const relevant = [...tags].filter((t) =>
    words.some((w) => fold(topics[t].title + " " + topics[t].aliases).includes(w)),
  );
  return (
    crumb("Search") +
    `<h1>Search the collection</h1>${searchForm(q)}
 <p class="note">Search measurements, study settings and citations. Try ${searchLink("household")} or ${searchLink("Xinjiang")}.</p>
 ${extraMatches ? `<a href="#reports/${enc(q)}">Table & case summaries · ${extraMatches} →</a>` : ""}
 <div class="links">${(relevant.length ? relevant : [...tags]).map(topicLink).join("")}</div>` +
    [
      [false, "Studies", keys, (k) => studyItem(k)],
      [true, "Publications", sources, paperItem],
    ]
      .map(
        ([isPub, label, set, fn]) =>
          `<section class="section"><h2>${label} · ${set.size}</h2>${list([...set], fn, base + "/" + (isPub ? "papers" : "studies"), isPub === showPapers ? idx : 1, 8)}</section>`,
      )
      .join("")
  );
}
function tableLinks(k, s) {
  const links = studies[k].links,
    tags = new Set((s ? [links[s]] : Object.values(links)).flatMap((b) => Object.keys(b.topics)));
  return tags.size
    ? `<div class="links">${[...tags].map((t) => `<a href="${rowLink(k, t, s)}">${esc(topics[t].title)}</a>`).join("")}</div>`
    : "<p>Catalog only · No extracted records for this link.</p>";
}
function archive(k, t, s) {
  const u = studies[k],
    places = [
      ...new Set(
        Object.values(u.links)
          .flatMap((b) => Object.values(b.places).map((p) => p[0]))
          .filter(Boolean),
      ),
    ];
  return `<section class="section"><h2>Source records</h2>${tableLinks(k)}
 ${t ? `<div id="records"><h3>${topicLink(t)}</h3>${s ? paperLink(s) : ""}<div id="rows" aria-live="polite">Loading records…</div></div>` : ""}
 ${places.length ? `<details><summary>Study settings</summary><div class="links">${places.map(searchLink).join("")}</div></details>` : ""}</section>`;
}
const labels = {
  reported_rate_per_100k: "Rate per 100,000",
  reported_pct: "Percent",
  case_share_pct: "Share of cases (%)",
  denominator_type: "Denominator",
  denominator_value: "Base",
  age_label_raw: "Age",
  cases_n: "Cases",
  deaths_n: "Deaths",
  gmt: "GMT",
  n_event: "Events",
  n_tested: "Tested",
  sex_stratum: "Sex",
  is_primary_extract: "Primary extract",
  obs_year_start: "Start",
  obs_year_end: "End",
};
function record(row, k, block) {
  const [source, table, , values] = row;
  const index = block?.indexOf(row);
  const jumps = block
    ? (studies[k].plots || [])
        .map((p) => {
          const i = p.points.findIndex(([n], j) => n === index || p.also?.[j] === index);
          return i < 0
            ? ""
            : `<a class="jump" href="#study/${enc(k)}/${p.id}/${i + 1}">See in ${esc(plotName(p))}</a>`;
        })
        .join("")
    : "";
  const r = Object.fromEntries(data.fields[table].map((f, i) => [f, values[i]]));
  const place = studies[k].links[source].places[r.setting_id];
  const years = [...new Set(place.slice(2).filter(Boolean))].join("–");
  const parts = entries(r)
    .slice(1)
    .filter(
      ([f, v]) =>
        v != null &&
        v !== "" &&
        f !== "locator" &&
        f !== "setting_id" &&
        f !== "origins" &&
        f !== "grid_cell_category" &&
        !(r.cell_result != null && ["y_value", "y_variable", "y_unit", "y_scale"].includes(f)),
    );
  const field = ([f, v]) => {
    const origin = r.origins?.[f];
    const value =
      origin === "encoded_dash"
        ? "—"
        : f === "cell_result" && typeof v === "number"
          ? "≈ " + v + "%"
          : pretty(v);
    const note =
      origin === "unresolved"
        ? "Origin unresolved"
        : origin === "encoded_dash"
          ? "Printed dash · stored as 0"
          : pretty(origin);
    return `<div><dt>${esc(labels[f] || pretty(f))}</dt><dd>${esc(value)}${origin ? `<small class="origin">${esc(note)}</small>` : ""}</dd></div>`;
  };
  const summary = parts
    .filter(
      ([f]) =>
        !["value_provenance", "is_primary_extract", "parent_obs_id", "partition_axis", "notes"].includes(f),
    )
    .slice(0, 9);
  const figures = points.filter(
    (p) => p.study === k && p.source === source && p.table === table && p.key === values[0],
  );
  return `<div class="observation"><div class="byline">${r.is_primary_extract === "FALSE" ? "Secondary extract · " : ""}${paperLink(source)} · ${esc(r.locator)} ${[
    place[0] || place[1],
    years,
  ]
    .filter(Boolean)
    .map((v) => " · " + esc(v))
    .join("")}</div>
 <dl>${summary.map(field).join("")}</dl>
 ${jumps}
 ${figures.map((p) => `<a class="jump" href="#${pageFor(p)}/${slug(p)}">See in ${pages[pageFor(p)][0]} →</a>`).join("")}
 ${r.denominator_type === "estimated_infections" && r.notes ? `<p class="note">${esc(r.notes)}</p>` : ""}
 <details><summary>Record details</summary><dl>${parts
   .filter((p) => !summary.includes(p))
   .map(field)
   .join("")}</dl><small>${esc(table)} · ${esc(values[0])} · ${esc(r.setting_id)}</small></details></div>`;
}
async function loadRows(k, t, s, index) {
  const box = document.getElementById("rows"),
    u = studies[k];
  if (!box) return;
  try {
    const links = entries(u.links).filter(([key, b]) => (!s || s === key) && b.topics[t]);
    if (["models", "products"].includes(t)) {
      box.innerHTML = links
        .map(([id, b]) => `<p>${paperLink(id)} · ${b.topics[t]} records · Catalog only</p>`)
        .join("");
      document.getElementById("records").scrollIntoView();
      return;
    }
    const block = await studyRows(k);
    const rows = block.filter(([source, , tags]) => (!s || s === source) && tags.includes(t));
    box.innerHTML =
      `<div class="links"><a href="#study/${enc(k)}">↑ ${esc(u.info[0])}</a></div><p class="note">${rows.length.toLocaleString()} records · Values as cataloged. Source groups can overlap.</p>` +
      list(rows, (r) => record(r, k, block), rowLink(k, t, s), index, 20);
    if (box.isConnected && (index || !document.querySelector("#plotContent")))
      document.getElementById("records").scrollIntoView();
  } catch (e) {
    box.textContent = "Could not open this table. Try a current browser with gzip support.";
    console.error(e);
  }
}
