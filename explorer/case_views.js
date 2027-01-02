// Study-only source views. Each row keeps its reported scale and group label.
function caseViews(k, view) {
  const { kind, rows, source } = view;
  const author = papers[source].authors_year;
  const citation = author.length > 52 && author.includes(",")
    ? author.split(",")[0] + " et al. (" + papers[source].year + ")" : author;
  const ref = `<a href="#paper/${enc(source)}">${esc(citation)}</a>`;
  const tally = kind === "records" || kind === "families";
  const body = tally ? caseTallies(rows, kind === "families") : caseContrasts(view);
  return `<h3>${esc(view.title)}</h3>
    <p class="plotUnit">${esc(view.note)}</p>${body}
    <div class="byline">${ref}${view.locator ? " · " + esc(view.locator) : ""}</div>`;
}

function caseTallies(rows, families) {
  const grid = "display:grid;grid-template-columns:repeat(10,1fr);gap:2px;max-width:127px";
  const marks = rows.map(([label, n, total]) => {
    const dots = Array.from({ length: total ?? n }, (_, i) =>
      `<span style="aspect-ratio:1;border:1px solid var(--axis);border-radius:50%;${
        i < n ? "background:var(--link);border-color:var(--link)" : ""}"></span>`).join("");
    const line = families && label === "Institution" ? ' style="border-top:1px solid var(--rule)"' : "";
    return `<div${line}><span>${esc(label)}</span>
      <span aria-hidden="true" style="${grid}">${dots}</span>
      <b style="white-space:nowrap">${families ? n + "/" + total : n}</b></div>`;
  }).join("");
  return `<div class="observations dotted" style="max-width:760px;max-height:none">${marks}</div>`;
}

function caseContrasts({ kind, columns, rows }) {
  const pct = kind === "percent";
  const max = pct ? 100 : Math.max(...rows.flatMap(row => row.slice(1)));
  const unit = pct ? "%" : "";
  const multiple = columns.length > 1;
  const body = rows.map(([label, ...values]) => {
    const heading = multiple ? `<div style="display:block;border-top:1px solid var(--rule)"><strong>${esc(label)}</strong></div>` : "";
    return heading + values.map((value, i) =>
      `<div><span>${esc(multiple ? columns[i] : label)}</span>
      <span class="rail" aria-hidden="true"><i style="left:${100 * value / max}%;background:var(--series-${i+1})"></i></span>
      <b>${value}${unit}</b></div>`).join("");
  }).join("");
  return `<div class="observations dotted" style="max-width:760px;max-height:none">
    <div aria-hidden="true"><span>${pct ? "Percent" : "Count"}</span><small><span>0</span><span>${max}${unit}</span></small></div>
    ${body}</div>`;
}
