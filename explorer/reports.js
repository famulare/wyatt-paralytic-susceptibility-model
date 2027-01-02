// Original labels and numeric strings remain visible even when axes are shared.
const reports = data.originalPlans || [];
const reportLink = (r) => "#study/" + enc(r.study) + "/report/" + enc(r.id);
// Signed differences are stored as magnitudes with an explicit direction label.
// Only use that convention where the report declares it.
function reportScale(r) {
  const signed = r.title.includes("sign in label");
  const log = r.unit.startsWith("reciprocal ");
  const values = r.values.map(([label, raw]) =>
    signed && label.endsWith(" negative") ? -Number(raw) : Number(raw));
  let low = Math.min(...values), high = Math.max(...values);
  let note = "";
  if (log) {
    low = Math.floor(Math.log2(Math.min(...values.filter(v => v > 0))));
    high = Math.max(low + 1, Math.ceil(Math.log2(high)));
    note = " · log2" + (values.includes(0) ? " · printed zeros off scale" : "");
  } else {
    // Counts have a meaningful zero. Calendar dates and measured temperatures
    // use the observed extent to avoid compressing differences into one pixel.
    const extent = !signed && ["°C", "degrees Celsius", "degrees Fahrenheit",
      "calendar year", "day of November", "day of December"].includes(r.unit);
    if (!extent || low === high) {
      low = Math.min(0, low);
      high = Math.max(0, high);
    }
    if (r.unit === "percent") high = Math.max(100, high);
    if (low === high) high = low + 1;
  }
  const position = v => (v - low) * 100 / (high - low);
  return {
    note,
    labels: log ? [2 ** low, 2 ** high] : [low, high],
    zero: low < 0 && high > 0 ? position(0) : null,
    positions: values.map(v => log ? (v ? position(Math.log2(v)) : null) : position(v)),
  };
}

function reportFigure(r, selected) {
  if (!r.values.length) return "";
  const pct = r.unit === "percent";
  const scale = r.plot ? reportScale(r) : null;
  const lines = r.values.map(([label, raw], i) => {
    let dot = "";
    if (scale) {
      const x = scale.positions[i];
      const origin = scale.zero === null ? "" : `<em style="left:${scale.zero}%"></em>`;
      dot = x === null ? "<span></span>" :
        `<span class="rail" aria-hidden="true">${origin}<i style="left:${x}%"></i></span>`;
    }
    const name = r.cloud ? `<a href="${cloudLink(r, i)}">${esc(label)}</a>` : esc(label);
    return `<div${i === selected ? ' class="pickedReport"' : ""}><span>${name}</span>${dot}<b>${esc(raw)}${pct ? "%" : ""}</b></div>`;
  }).join("");
  return `<div class="plotUnit">${esc(pct ? "Percent" : r.unit === "count" ? "Count" : r.unit)}${scale?.note || ""}</div>
    <div class="observations${scale ? " dotted" : ""}">${lines}
    ${scale ? `<div class="readoutAxis" aria-hidden="true"><span></span><small><span>${scale.labels[0]}</span><span>${scale.labels[1]}</span></small></div>` : ""}</div>`;
}
function reportBody(r, selected) {
  const pub = papers[r.source], name = pub.authors_year;
  const citation = name.length > 48 && name.includes(",")
    ? name.split(",")[0] + " et al. (" + pub.year + ")" : name;
  return `<h3>${esc(r.title)}</h3>${reportFigure(r, selected)}
    ${r.cloud ? `<div class="links"><a href="${cloudLink(r, selected ?? 0)}">Compare studies · ${esc(panelName(r.cloud.panel))} →</a></div>` : ""}
    ${r.reading ? `<details><summary>Source notes</summary><p>${esc(r.reading)}</p></details>` : ""}
    <div class="byline"><a href="#paper/${enc(r.source)}">${esc(citation)}</a> · ${esc(r.locator)}${r.pages ? " · PDF p. " + esc(r.pages) : ""}</div>`;
}
function studyReports(k, key, point) {
  const rows = reports.filter(r => r.study === k);
  if (key && !rows.some(r => r.id === key)) {
    return `<section class="section" id="reports">
      <h2>Table & case summaries</h2>
      <p class="note">Report <code>${esc(key)}</code> is not available in the Atlas v3.0 kernel.</p>
      <div class="links"><a href="#study/${enc(k)}">Back to study</a>
      <a href="#reports">All table & case summaries</a></div></section>`;
  }
  if (!rows.length) return "";
  const active = rows.find(r => r.id === key) || rows[0];
  const filterBar = rows.length > 40
    ? `<div class="reportFilter"><input type="search" id="reportFilterInput" data-study="${esc(k)}" placeholder="Filter ${rows.length} table & case summaries…" aria-label="Filter table and case summaries in this study"></div>`
    : "";
  const selectRows = rows.slice(0, 80);
  if (!selectRows.includes(active)) selectRows.unshift(active);
  return `<section class="section" id="reports">
    <h2>Table & case summaries</h2>
    ${filterBar}
    ${rows.length > 1 ? `<select aria-label="Table or case summary" id="reportSelect" data-study="${esc(k)}" data-active="${esc(reportLink(active))}">${selectRows.map((r,i) =>
      `<option value="${esc(reportLink(r))}" ${r === active ? "selected" : ""}>${i+1}. ${esc(r.title)} · ${esc(papers[r.source].authors_year)}</option>`
    ).join("")}</select>` : ""}
    ${reportBody(active, key === active.id && active.values[point - 1] ? point - 1 : undefined)}
    <div class="links"><a href="${esc(reportLink(active))}">Direct link</a>
    ${rows.length > 1 ? `<a href="#reports//1/${enc(k)}">Browse all ${rows.length} in this study →</a>` : ""}
    <a href="#reports">All table & case summaries</a></div></section>`;
}
document.addEventListener("input", e => {
  if (e.target.id !== "reportFilterInput") return;
  const sel = document.getElementById("reportSelect");
  if (!sel) return;
  const k = e.target.dataset.study, words = fold(e.target.value.trim()).split(" ").filter(Boolean);
  const activeHref = sel.dataset.active || "";
  const matched = reports.filter(r => r.study === k && (!words.length || words.every(w => fold(r.title + " " + r.locator + " " + papers[r.source].authors_year).includes(w))));
  const shown = matched.slice(0, 80);
  if (!shown.length) {
    sel.innerHTML = `<option value="">No matches</option>`;
    return;
  }
  const hasActive = shown.some(r => reportLink(r) === activeHref);
  const placeholder = !hasActive && words.length
    ? `<option value="" selected>${shown.length === 1 ? "1 match — select to view" : shown.length + " matches — select to view"}</option>`
    : "";
  if (!hasActive && !words.length) {
    const activeReport = reports.find(r => r.study === k && reportLink(r) === activeHref);
    if (activeReport) shown.unshift(activeReport);
  }
  sel.innerHTML = placeholder + shown.map((r, i) => {
    const href = reportLink(r);
    return `<option value="${esc(href)}"${href === activeHref ? " selected" : ""}>${i+1}. ${esc(r.title)} · ${esc(papers[r.source].authors_year)}</option>`;
  }).join("");
});
function matchingReports(q, study) {
  const words = fold(q).split(" ");
  return reports.filter(r => {
    if (study && r.study !== study) return false;
    const hay = fold([r.title, r.unit, papers[r.source].authors_year, r.locator,
      ...studies[r.study].info.slice(0,3), ...r.values.map(([l]) => l)].join(" "));
    return words.every(w => (" " + hay).includes(" " + w));
  });
}
function reportPage(q, index, study) {
  const rows = matchingReports(q, study);
  return crumb("Table & case summaries") + `<h1>Table & case summaries</h1>
    <p class="intro">${study
        ? `<a href="#study/${enc(study)}">${esc(studies[study].info[0])}</a> · <a href="#reports">All studies</a>`
        : "Curated within-source tables, individual case series, and paired serology summaries from the Atlas kernel."}</p>
    <form id="reportSearch" data-study="${esc(study || "")}"><input aria-label="Search table and case summaries" type="search" placeholder="Measure, place or author" value="${esc(q)}"><button>Search</button></form>
    <p>${rows.length.toLocaleString("en-US")} results · ${rows.filter(r => r.plot).length.toLocaleString("en-US")} figures</p>`
    + list(rows, r => `<section class="section report">${reportBody(r)}
      <a href="${reportLink(r)}">View in study →</a></section>`,
      "#reports/" + enc(q), index, 8, study ? "/" + enc(study) : "");
}
document.addEventListener("submit", e => {
  if (e.target.id !== "reportSearch") return;
  e.preventDefault();
  const study = e.target.dataset.study;
  location.hash = "reports/" + enc(e.target.querySelector("input").value.trim()) +
    (study ? "/1/" + enc(study) : "");
});
document.addEventListener("change", e => {
  if (e.target.id === "reportSelect" && e.target.value) location.hash = e.target.value;
});
