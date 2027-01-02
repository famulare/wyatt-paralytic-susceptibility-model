// Original labels and numeric strings remain visible even when axes are shared.
const reports = data.reports;
const reportLink = (r) => "#study/" + enc(r.study) + "/report/" + r.id;
function reportFigure(r, selected) {
  if (!r.values.length) return "";
  const pct = r.unit === "percent", max = pct ? 100 : Math.max(...r.values.map(([, v]) => Number(v)));
  const plotted = r.plot && max > 0;
  const lines = r.values.map(([label, raw], i) => {
    const dot = plotted ? `<span class="rail" aria-hidden="true"><i style="left:${(Number(raw) / max) * 100}%"></i></span>` : "";
    const name = r.cloud ? `<a href="${cloudLink(r, i)}">${esc(label)}</a>` : esc(label);
    return `<div${i === selected ? ' class="pickedReport"' : ""}><span>${name}</span>${dot}<b>${esc(raw)}${pct ? "%" : ""}</b></div>`;
  }).join("");
  return `<div class="plotUnit">${esc(pct ? "Percent" : r.unit === "count" ? "Count" : r.unit)}</div>
    <div class="observations${plotted ? " dotted" : ""}">${lines}
    ${plotted ? `<div aria-hidden="true"><span></span><small><span>0</span><span>${max}</span></small></div>` : ""}</div>`;
}
function reportBody(r, selected) {
  const pub = papers[r.source], name = pub.authors_year;
  const citation = name.length > 48 && name.includes(",")
    ? name.split(",")[0] + " et al. (" + pub.year + ")" : name;
  return `<h3>${esc(r.title)}</h3>${reportFigure(r, selected)}
    ${r.cloud ? `<div class="links"><a href="${cloudLink(r, selected ?? 0)}">Compare studies · ${esc(panelName(r.cloud.panel))} →</a></div>` : ""}
    ${r.reading ? `<details><summary>Source notes</summary><p>${esc(r.reading)}</p></details>` : ""}
    <div class="byline"><a href="#paper/${enc(r.source)}">${esc(citation)}</a> · ${esc(r.locator)} · PDF p. ${esc(r.pages)}</div>`;
}
function studyReports(k, key, point) {
  const rows = reports.filter(r => r.study === k);
  if (!rows.length) return "";
  const active = rows.find(r => r.id === key) || rows[0];
  return `<section class="section" id="reports">
    <h2>Reported observations</h2>
    ${rows.length > 1 && rows.length <= 40 ? `<select aria-label="Reported observation" id="reportSelect">${rows.map((r,i) =>
      `<option value="${reportLink(r)}" ${r === active ? "selected" : ""}>${i+1}. ${esc(r.title)} · ${esc(papers[r.source].authors_year)}</option>`
    ).join("")}</select>` : ""}
    ${reportBody(active, key === active.id && active.values[point - 1] ? point - 1 : undefined)}
    <div class="links"><a href="${reportLink(active)}">Direct link</a>
    ${rows.length > 1 ? `<a href="#reports//1/${enc(k)}">Browse all ${rows.length} in this study →</a>` : ""}
    <a href="#reports">All reported observations</a></div></section>`;
}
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
  return crumb("Reported observations") + `<h1>Reported observations</h1>
    <p class="intro">${study
        ? `<a href="#study/${enc(study)}">${esc(studies[study].info[0])}</a> · <a href="#reports">All studies</a>`
        : "Additional figures, individual values and clinical descriptions from the original papers."}</p>
    <form id="reportSearch" data-study="${esc(study || "")}"><input aria-label="Search reported observations" type="search" placeholder="Measure, place or author" value="${esc(q)}"><button>Search</button></form>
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
  if (e.target.id === "reportSelect") location.hash = e.target.value;
});
