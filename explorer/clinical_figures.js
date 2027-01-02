// Each vertical stack belongs to one source panel. Its outer edges are the
// original cumulative readings. No layer count is reconstructed from them.
function clinicalFigures(k, view) {
  const help = {
    stack: "Tops include lower layers. Select a bar to see its boundaries.",
    curve: "Select a point for the digitized value.",
    tally: "Each square represents one case.",
    symbols: "Each dot represents one case.",
  };
  const provenance = view.approximate ? "Approximate heights" : "Digitized counts";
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
    const parts = isStack && columns.some(([, , marks]) => marks.some(m => m[2] != null));
    const color = j => `var(--series-${j + 1})`;
    const legend = series.map((label, i) =>
      `<button type="button" data-layer="${i}" style="--study:${color(i)}" aria-pressed="false">${esc(label)}</button>`
    ).join("");
    this.innerHTML = `<div class="plotUnit">${esc(view.unit)}</div>
      <svg style="display:block;width:100%;height:230px;cursor:crosshair;font-size:12px" role="slider" aria-label="${esc(view.x)}"
        tabindex="0" aria-valuemin="1" aria-valuemax="${columns.length}"></svg>
      <div class="plotX">${esc(view.x)}</div>
      ${series.length > 1 ? `<div class="studyKey">${legend}</div>` : ""}
      <div class="readout" style="margin:8px 0;font-size:14px">
        <button type="button" aria-label="Previous reading" data-step="-1">−</button>
        <div aria-live="polite"></div>
        <button type="button" aria-label="Next reading" data-step="1">+</button>
      </div>`;
    const svg = this.querySelector("svg"), text = this.querySelector("[aria-live]");
    const layers = this.querySelectorAll("[data-layer]"), steps = this.querySelectorAll("[data-step]");
    // Keep true horizontal distances for time series (including missing dates).
    const xs = columns.map(([x]) => x);
    const max = Math.max(...columns.map(([, , marks]) =>
      symbols ? marks.length : Math.max(...marks.map(m => m[1]))
    ));
    const rough = Math.max(max / 4, 1), power = 10 ** Math.floor(Math.log10(rough));
    const step = [1, 2, 2.5, 5, 10].find(n => n * power >= rough && (isCurve || Number.isInteger(n * power))) * power;
    const ceiling = Math.ceil(max / step) * step;
    const y = v => 200 - 187 * v / ceiling;
    let active = 0, highlight = -1, centers;
    function read(i) {
      active = Math.min(columns.length - 1, Math.max(0, i));
      const [, label, marks] = columns[active];
      const rows = symbols
        ? [...new Set(marks.map(m => m[0]))].map(j => [j, marks.filter(m => m[0] === j).length])
        : marks;
      const values = rows.map(([j, value, part]) => {
        const swatch = `<i class="readSwatch" style="--study:${color(j)}"></i>`;
        const name = series.length === 1 ? "" : esc(series[j]);
        return `<span>${swatch}${name}</span>${parts ? `<span>${part ?? "—"}</span>` : ""}<span>${value}</span>`;
      });
      const heads = `<b>${esc(label)}</b>${parts ? "<b>Layer</b>" : ""}<b>${isStack ? "Top" : esc(view.unit)}</b>`;
      text.innerHTML = `<div style="display:grid;grid-template-columns:1fr ${parts ? "auto " : ""}auto;gap:2px 12px;text-align:left;padding:6px 0">${heads}${values.join("")}</div>`;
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
      const left = 40, right = w - 18, span = xs.at(-1) - xs[0];
      const gap = (right - left) / (span + 1);
      const width = Math.min(gap * .76, 52);
      centers = xs.map(x => left + gap * (x - xs[0] + .5));
      let body = "";
      for (let n = 0; n <= ceiling; n += step) {
        body += `<path d="M${left},${y(n)}H${right}" stroke="var(--grid)"/>
          <text x="${left-6}" y="${y(n)+4}" fill="var(--muted)" text-anchor="end">${n}</text>`;
      }
      const tick = (x, label) =>
        `<text x="${x}" y="220" text-anchor="middle" fill="var(--muted)">${esc(label)}</text>`;
      if (isCurve) {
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
      columns.forEach(([, , marks], i) => {
        const x = centers[i];
        // Paint from the highest cumulative top down, keeping the original
        // height of each rectangle even where consecutive boundaries coincide.
        const ordered = isStack ? marks.slice().sort((a,b) => b[1] - a[1]) : marks;
        ordered.forEach(([j, v], row) => {
          const fill = highlight < 0 || highlight === j ? color(j) : "#dedbd3";
          if (symbols || isCurve) {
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
