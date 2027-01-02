// Each vertical stack belongs to one source panel. Its outer edges are the
// original cumulative readings. No layer count is reconstructed from them.
function clinicalFigures(k, view) {
  const help = {
    points: "Select a group to see its readings.",
    week: "Each dot represents one case.",
    byType: "Each dot shows one type at the same age.",
    fractions: "Select a group for the original counts.",
    paired: "Circle area shows the tally at each pair of titers. Both axes use log₂ spacing.",
    strip: "One dot per patient in each column. Horizontal spread separates overlapping readings.",
    thresholds: "Each dot shows a cumulative percentage.",
    stack: "Tops include lower layers. Select a bar to see its boundaries.",
    curve: "Select a point for the digitized value.",
    tally: view.unit === "Children" ? "Each square represents one child." : "Each square represents one case.",
    symbols: "Each dot represents one case.",
  };
  const provenance = view.mode === "fractions" ? "Calculated percentages" : view.approximate ? "Approximate heights" : "Source values";
  const pub = papers[view.source], name = pub.authors_year;
  const citation = name.length > 48 && name.includes(",")
    ? name.split(",")[0] + " et al. (" + pub.year + ")" : name;
  return `<h3>${esc(view.title)}</h3>
    <div class="byline">${provenance} · ${help[view.mode]} ${esc(view.note)}</div>
    <clinical-marks data-study="${esc(k)}" data-view="${view.id}" style="display:block;max-width:780px"></clinical-marks>
    <div class="byline"><a href="#paper/${enc(view.source)}">${esc(citation)}</a> · ${esc(view.locator)}</div>`;
}

customElements.define("clinical-marks", class extends HTMLElement {
  connectedCallback() {
    const view = data.clinicalFigures[this.dataset.study].find(v => v.id === this.dataset.view);
    const {columns, series, mode} = view;
    const isCurve = mode === "curve", isStack = mode === "stack", symbols = mode === "symbols";
    const points = ["points","byType","week"].includes(mode);
    const fractions = mode === "fractions";
    const paired = mode === "paired", strip = mode === "strip", thresholds = mode === "thresholds";
    const titer = x => x === 2 ? "&lt;4" : x === 8192 ? "≥8192" : x;
    const parts = isStack && columns.some(([, , marks]) => marks.some(m => m[2] != null));
    const color = j => `var(--series-${j + 1}, #545454)`;
    const legend = series.map((label, i) =>
      `<button type="button" data-layer="${i}" style="--study:${color(i)}" aria-pressed="false">${esc(label)}</button>`
    ).join("");
    this.innerHTML = `<div class="plotUnit">${esc(view.unit)}</div>
      <svg style="display:block;width:100%;height:230px;cursor:crosshair;font-size:12px" role="slider" aria-label="${esc(view.x)}"
        tabindex="0" aria-valuemin="1" aria-valuemax="${columns.length}"></svg>
      <div class="plotX">${esc(view.x)}</div>
      ${series.length > 1 && !strip ? `<div class="studyKey">${legend}</div>` : ""}
      <div class="readout" style="margin:8px 0;font-size:14px">
        <button type="button" aria-label="Previous reading" data-step="-1">−</button>
        <div aria-live="polite" style="max-height:11em;overflow:auto;${strip ? "flex:1" : ""}"></div>
        <button type="button" aria-label="Next reading" data-step="1">+</button>
      </div>`;
    const svg = this.querySelector("svg"), text = this.querySelector("[aria-live]");
    const layers = this.querySelectorAll("[data-layer]"), steps = this.querySelectorAll("[data-step]");
    // Keep true horizontal distances for time series (including missing dates).
    const xs = columns.map(([x]) => paired ? Math.log2(x) : x);
    const max = Math.max(...columns.map(([, , marks]) =>
      symbols ? marks.length : Math.max(...marks.map(m => m[1]))
    ));
    const rough = Math.max(max / 4, 1), power = 10 ** Math.floor(Math.log10(rough));
    const step = fractions ? 25 : [1, 2, 2.5, 5, 10].find(n => n * power >= rough && (isCurve || Number.isInteger(n * power))) * power;
    const ceiling = fractions ? 100 : Math.max(1, Math.ceil(max / step)) * step;
    const y = v => 200 - 187 * (paired ? (Math.log2(v)-1)/12 : v / ceiling);
    const matches = data.sourceComparisons.filter(p => p.study === this.dataset.study && p.view === view.id);
    const suffix = location.hash.split("/");
    let active = 0, highlight = -1, centers;
    if (suffix[3] === view.id && Number.isInteger(+suffix[4])) {
      active = Math.max(0, Math.min(columns.length - 1, Number(suffix[4]) - 1));
      if (matches.some(p => p.layer === Number(suffix[5]))) highlight = Number(suffix[5]);
      for (const b of layers) b.setAttribute("aria-pressed", Number(b.dataset.layer) === highlight);
    }
    const links = document.createElement("div");
    if (matches.length) {
      links.className = "links";
      this.append(links);
    }
    function read(i) {
      active = Math.min(columns.length - 1, Math.max(0, i));
      if (matches.length) links.innerHTML = matches.filter(p => p.columns.includes(active)).map(p =>
        `<a href="${cloudLink(p, p.columns.indexOf(active))}">Compare ${esc(series[p.layer])} →</a>`
      ).join("");
      const [, label, marks] = columns[active];
      const rows = symbols
        ? [...new Set(marks.map(m => m[0]))].map(j => [j, marks.filter(m => m[0] === j).length])
        : marks.slice();
      if (thresholds || points) rows.sort((a,b) => a[0]-b[0]);
      if (paired || strip) rows.sort((a,b) => a[1] - b[1]);
      const values = rows.map(([j, value, part]) => {
        if (paired) return `<span>${titer(value)}</span><span>${part}</span>`;
        if (strip) return `<span>${value}</span>`;
        const swatch = `<i class="readSwatch" style="--study:${color(j)}"></i>`;
        const name = series.length === 1 && !fractions ? "" : esc(series[j]);
        if (fractions) return `<span>${swatch}${name}</span><span>${part.join("/")}</span>`;
        return `<span>${swatch}${name}</span>${parts ? `<span>${part ?? "—"}</span>` : ""}<span>${value}</span>`;
      });
      const heads = paired
        ? `<b>Before ${esc(label)} · After</b><b>Tally</b>`
        : strip ? `<b style="grid-column:1/-1">${esc(label)} · ${marks.length} readings</b>` : `<b>${esc(label)}</b>${parts ? "<b>Layer</b>" : ""}<b>${fractions ? "n/N" : isStack ? "Top" : thresholds ? "Percent" : view.unit.length > 20 ? "Value" : esc(view.unit)}</b>`;
      text.innerHTML = `<div style="display:grid;grid-template-columns:${strip ? "repeat(auto-fit,minmax(55px,1fr))" : parts ? "1fr auto auto" : "1fr auto"};gap:2px 12px;text-align:left;padding:6px 0">${heads}${values.join("")}</div>`;
      text.scrollTop = 0;
      svg.setAttribute("aria-valuenow", active + 1);
      svg.setAttribute("aria-valuetext", text.innerText);
      svg.querySelector(".guide").setAttribute("transform", `translate(${centers[active]},0)`);
      steps[0].disabled = active === 0;
      steps[1].disabled = active === columns.length - 1;
      for (const b of steps) b.style.opacity = b.disabled ? ".35" : "1";
    }
    const draw = () => {
      const w = svg.clientWidth;
      if (!w) return;
      const left = paired ? 50 : 40, right = w - (paired ? 26 : 18), span = paired ? 12 : xs.at(-1) - xs[0];
      const gap = (right - left) / (span + 1);
      const width = Math.min(gap * .76, 52);
      centers = xs.map(x => left + gap * (x - (paired ? 1 : xs[0]) + .5));
      let body = "";
      const ticks = paired ? [2,4,8,16,32,128,512,2048,8192]
        : Array.from({length: Math.round(ceiling / step) + 1}, (_, i) => i * step);
      for (const n of ticks) {
        const label = paired ? titer(n) : n >= 1e6 ? (n/1e6)+"M" : n >= 1e3 ? (n/1e3)+"k" : n;
        body += `<path d="M${left},${y(n)}H${right}" stroke="var(--grid)"/>
          <text x="${left-6}" y="${y(n)+4}" fill="var(--muted)" text-anchor="end">${label}</text>`;
      }
      const tick = (x, label) =>
        `<text x="${x}" y="220" text-anchor="middle" fill="var(--muted)">${esc(label)}</text>`;
      if (paired) {
        for (const v of w < 520 ? [2,8,32,128,512,2048,8192] : ticks)
          body += tick(left + gap * (Math.log2(v) - .5), v === 2 ? "<4" : titer(v));
      } else if (mode === "week") {
        columns.forEach(([, label], i) => {
          body += `<text x="${centers[i]}" y="${i%2 ? 228 : 214}" text-anchor="middle" fill="var(--muted)">${esc(label)}</text>`;
        });
      } else if (isCurve) {
        for (let year = Math.ceil(xs[0]); year <= xs.at(-1); year += w < 500 ? 2 : 1)
          body += tick(centers[0] + (year - xs[0]) * gap, year);
      } else {
        let last = -Infinity;
        columns.forEach(([, label], i) => {
          const half = label.length * 3.8, x = centers[i];
          if (x - half > last + 6 && x + half <= w) {
            body += tick(x, label);
            last = x + half;
          }
        });
      }
      body += '<path class="guide" d="M0,5V204" stroke="var(--muted)" stroke-dasharray="3 3"/>';
      const layerSum = isStack
        ? columns.reduce((sums, [, , ms]) => {
            for (const [j, v] of ms) sums[j] = (sums[j] || 0) + v;
            return sums;
          }, [])
        : [];
      columns.forEach(([, , marks], i) => {
        const x = centers[i];
        // Paint from the highest cumulative top down, breaking ties by total
        // layer sum (outer-to-inner regardless of series array order), and skip
        // positive-height zero-count stacked segments while keeping v === 0
        // baseline markers visible.
        const ordered = isStack
          ? marks.slice().sort((a, b) => (b[1] - a[1]) || ((layerSum[b[0]] || 0) - (layerSum[a[0]] || 0)) || (b[0] - a[0]))
          : marks;
        const rows = new Map();
        ordered.forEach(([j, v, count], row) => {
          if (isStack && v > 0 && count === 0) return;
          const fill = highlight < 0 || highlight === j ? color(j) : "#dedbd3";
          if (strip || thresholds || paired || fractions || points) {
            const band = Math.floor(y(v)/4), n = rows.get(band) || 0;
            rows.set(band, n + 1);
            const offset = strip ? (n%2 ? -1 : 1) * Math.min(gap*.4, Math.ceil(n/2)*4)
              : points ? (row-(ordered.length-1)/2)*Math.min(6,gap/ordered.length)
              : fractions || thresholds ? (j-(series.length-1)/2)*Math.min(6, gap/Math.max(1, series.length)) : 0;
            const radius = paired ? Math.sqrt(count) * 1.1 : strip ? 2 : 3;
            body += `<circle cx="${x+offset}" cy="${y(v)}" r="${radius}" fill="${strip ? color(0) : fill}" opacity="${strip ? .65 : 1}"/>`;
          } else if (symbols || isCurve) {
            const radius = symbols ? Math.min(6, gap * .44, 75 / ceiling) : 2;
            body += `<circle cx="${x}" cy="${y(symbols ? row + .5 : v)}" r="${radius}" fill="${fill}"/>`;
          } else if (v === 0) {
            body += `<circle cx="${x}" cy="200" r="2" fill="${fill}"/>`;
          } else if (mode === "tally") {
            const size = Math.min(width, 150 / ceiling);
            for (let n = 0; n < v; n++) {
              body += `<rect x="${x-size/2}" y="${y(n+.5)-size/2}" width="${size}" height="${size}" fill="${fill}"/>`;
            }
          } else {
            body += `<rect x="${x-width/2}" y="${y(v)}" width="${width}" height="${200-y(v)}" fill="${fill}"/>`;
          }
        });
      });
      svg.innerHTML = body;
      read(active);
    };
    for (const button of layers) button.onclick = () => {
      const i = Number(button.dataset.layer);
      highlight = highlight === i ? -1 : i;
      for (const b of layers) b.setAttribute("aria-pressed", Number(b.dataset.layer) === highlight);
      draw();
    };
    for (const b of steps) b.onclick = () => read(active + Number(b.dataset.step));
    svg.onkeydown = e => {
      const to = {ArrowLeft: active-1, ArrowRight: active+1, Home: 0, End: columns.length-1};
      if (Object.hasOwn(to, e.key)) {
        e.preventDefault();
        read(to[e.key]);
      }
    };
    svg.onclick = e => {
      const box = svg.getBoundingClientRect(), x = e.clientX - box.left;
      const distances = centers.map((cx, i) => isCurve
        ? Math.min(...columns[i][2].map(m => Math.hypot(x-cx, e.clientY-box.top-y(m[1]))))
        : Math.abs(x-cx));
      read(distances.indexOf(Math.min(...distances)));
    };
    this.resize = new ResizeObserver(draw);
    this.resize.observe(svg);
    draw();
  }

  disconnectedCallback() {
    this.resize.disconnect();
  }
});
