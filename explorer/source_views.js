// Keep both kinds of paper-specific views accessible through a single study picker.
function sourceViews(k) {
  const rows = [];
  for (const [kind, byStudy] of [["clinical", data.clinicalFigures], ["cases", data.caseViews]]) {
    for (const view of byStudy[k] || []) {
      rows.push({ k, kind, view, href: `#study/${enc(k)}/${kind}/${enc(view.id)}` });
    }
  }
  return rows;
}
function studySourceViews(k) {
  const rows = sourceViews(k);
  if (!rows.length) return "";
  const active = rows.find(r => r.href === location.hash || location.hash.startsWith(r.href + "/"))
    || rows.find(r => r.kind === location.hash.split("/")[2]) || rows[0];
  const body = active.kind === "cases" ? caseViews(k, active.view) : clinicalFigures(k, active.view);
  return `<section class="section" id="sourceViews"><h2>Source figures and case records</h2>
    ${rows.length > 1 ? `<select aria-label="Source figure or case records" id="sourcePicker">${rows.map((r,i) =>
      `<option value="${esc(r.href)}" ${r === active ? "selected" : ""}>${i+1}. ${esc(r.view.title)} · ${esc(papers[r.view.source].authors_year)}</option>`
    ).join("")}</select>` : ""}
    <div id="${active.kind === 'cases' ? 'caseViews' : 'clinicalFigures'}">${body}</div>
    <div class="links"><a href="${esc(active.href)}">Direct link</a>
    <a href="#source-views">Browse all source figures and case records →</a></div></section>`;
}
document.addEventListener("change", e => {
  if (e.target.id === "sourcePicker") location.hash = e.target.value;
});
function viewCitation(source) {
  const { authors_year: name, year } = papers[source];
  return name.length > 42 && name.includes(",") ? name.split(",")[0] + " et al. (" + year + ")" : name;
}
function sourceViewDirectory() {
  const rows = Object.keys(studies).flatMap(sourceViews);
  return crumb("Source figures and case records") +
    `<h1>Source figures and case records</h1><p class="intro">Explore the original figure markings, individual records and comparisons within a paper.</p>
     <div class="links"><a href="#figures">All figures</a><a href="#reports">Table & case summaries</a></div>` +
    [["Source figures", r => r.kind === "clinical"],
     ["Clinical contrasts", r => r.kind === "cases" && r.view.kind !== "records"],
     ["Case records", r => r.view.kind === "records"]].map(([title, matches]) => {
      const subset = rows.filter(matches);
      return subset.length ? `<section class="section"><h2>${title} · ${subset.length}</h2>
        <div class="comparisonIndex">${subset.map(({k,view,href}) =>
        `<a class="entry" href="${esc(href)}"><span>${esc(view.title)}
         <small>${esc(studies[k].info[0])} · ${esc(viewCitation(view.source))}</small></span></a>`
      ).join("")}</div></section>` : "";
    }).join("");
}
