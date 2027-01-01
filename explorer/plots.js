// A study plot is one reported series. Its coordinates refer back to the same
// study block as the cards, including when a publication spans several studies.
function chartDirectory(index) {
  const keys = Object.keys(studies).filter((k) => studies[k].plots);
  return (
    crumb("Study figures") +
    `<h1>Study figures</h1><p class="intro">Explore individual series from published figures and tables across ${keys.length} studies.</p>` +
    list(keys, (k) => studyItem(k), "#charts", index)
  );
}
function cleanLabel(s) {
  return pretty(s)
    .replaceAll("per 100000", "per 100,000")
    .replace(/^./, (a) => a.toUpperCase());
}
function plotName(p) {
  const context = p.context ? pretty(p.context) + " · " : "";
  const axis = p.breakdown ? p.breakdown.axis : p.category?.variable;
  return context + cleanLabel(p.title) + (axis ? " by " + pretty(axis).toLowerCase() : "");
}
function coordinate(series, i) {
  const label = series.points[i][3];
  return series.breakdown.axis === "Age" && !label.endsWith(" years") ? "Age " + label : label;
}
// A panel view only rearranges a reviewed rectangle. Each mark still targets
// its original series and point, including on a shared link or a record card.
function panelView(series, plots, point) {
  const peers = series.breakdown.peers.map((id) => plots.find((p) => p.id === id));
  return {
    ...series,
    context: coordinate(series, point),
    x: series.breakdown.panel,
    points: peers.map((p) => [p.points[point][0], null, p.points[point][2], p.context]),
    links: peers.map((p) => p.id + "/" + (point + 1) + "/panels"),
    initial: peers.indexOf(series),
  };
}
function mountPlots(k, t, s) {
  const host = document.querySelector("#studyPlots");
  if (!host) return;
  const plots = studies[k].plots?.filter((p) => (!t || p.tags.includes(t)) && (!s || p.source === s));
  if (!plots?.length) return;
  const requested = location.hash.split("/")[2];
  let current = Math.max(
    0,
    plots.findIndex((p) => p.id === requested),
  );
  host.className = "section studyPlots";
  host.innerHTML = `<div class="plotSwitch"><h2>Study figures</h2>
 ${plots.length > 1 ? `<div><button id="prevPlot">Previous</button><span id="plotIndex"></span><button id="nextPlot">Next</button></div>` : ""}</div>
 ${plots.length > 1 ? `<select aria-label="Study series">${plots.map((p, i) => `<option value="${i}">${i + 1}. ${esc(p.breakdown ? p.context + " · " + p.title : plotName(p))}${p.context ? "" : " · " + esc(pretty(p.sub))}</option>`).join("")}</select>` : ""}
 <div id="plotContent"></div>`;
  const picker = host.querySelector("select");
  function syncPicker(i) {
    current = i;
    if (picker) {
      picker.value = i;
      host.querySelector("#prevPlot").disabled = i === 0;
      host.querySelector("#nextPlot").disabled = i === plots.length - 1;
      host.querySelector("#plotIndex").textContent = i + 1 + " / " + plots.length;
    }
  }
  function show(i, mode = "", point = 0) {
    const series = plots[i];
    const pivot = series.breakdown && mode === "panels";
    const p = pivot ? panelView(series, plots, point) : series;
    const caption = p.breakdown ? p.context + " · " + p.title : cleanLabel(p.title);
    const switcher = p.breakdown
      ? `<div class="axisSwitch">
       <button aria-pressed="${!pivot}">By ${esc(p.breakdown.axis.toLowerCase())}</button>
       <button aria-pressed="${!!pivot}">By ${esc(p.breakdown.panel.toLowerCase())}</button>
       ${pivot ? `<select aria-label="${esc(p.breakdown.axis)}">${series.points.map((row, j) => `<option value="${j}" ${j === point ? "selected" : ""}>${esc(coordinate(series, j))}</option>`).join("")}</select>` : ""}
     </div>`
      : "";
    syncPicker(i);
    const box = host.querySelector("#plotContent");
    const setting = studies[k].links[p.source].places[p.setting];
    const place = p.breakdown ? null : setting[0] || setting[1];
    const axis =
      p.breakdown && !pivot ? (p.breakdown.axis === "Age" ? "Age (years)" : p.breakdown.axis) : p.x;
    const unit = (u, scale) => esc(pretty(u)) + (scale.startsWith("log") ? " · " + scale : "");
    box.innerHTML = `${switcher}<h3>${esc(caption)}</h3><p>${place && place !== studies[k].info[0] ? esc(place) + " · " : ""}${esc(p.note || pretty(p.sub))}</p>
 <div class="plotUnit">${p.note ? esc(p.sub) + " · " : ""}${unit(p.y, p.yscale)}</div>
 <svg tabindex="0" role="slider" aria-label="${esc(caption)}" aria-valuemin="1" aria-valuemax="${p.points.length}"></svg>
 <div class="plotX">${unit(axis, p.xscale)}</div>
 <div class="readout"><button aria-label="Previous observation">−</button><output></output><button aria-label="Next observation">+</button></div>
 <div class="links"><button id="pointRecord">View record</button><a href="#study/${enc(k)}/${p.id}">Series link</a>
 ${p.tags.map(topicLink).join("")}</div><div id="sourceRow"></div><div class="byline">${paperLink(p.source)}</div>`;
    if (p.marks === "matrix") drawMatrix(box, p, k);
    else
      drawStudy(
        box,
        p,
        k,
        point,
        pivot ? (j) => syncPicker(plots.findIndex((q) => q.id === p.breakdown.peers[j])) : null,
      );
    if (p.breakdown) {
      const [byAxis, byPanel] = box.querySelectorAll(".axisSwitch button");
      const selected = () => Number(box.querySelector("svg").getAttribute("aria-valuenow")) - 1;
      if (pivot) {
        const peer = () => plots.findIndex((q) => q.id === p.breakdown.peers[selected()]);
        byAxis.onclick = () => show(peer(), "", point);
        box.querySelector(".axisSwitch select").onchange = (e) =>
          show(peer(), "panels", Number(e.target.value));
      } else byPanel.onclick = () => show(i, "panels", selected());
    }
  }
  if (picker) {
    picker.onchange = () => show(+picker.value);
    host.querySelector("#prevPlot").onclick = () => show(current - 1);
    host.querySelector("#nextPlot").onclick = () => show(current + 1);
  }
  const [, , , index, mode] = location.hash.split("/");
  const m = plots[current];
  show(
    current,
    m.id === requested ? mode : "",
    m.id === requested && Number.isInteger(+index) && +index >= 1 && +index <= m.points.length
      ? +index - 1
      : 0,
  );
  if (t || plots[current].id === requested) host.scrollIntoView();
}
let cachedStudy;
function studyRows(k) {
  if (cachedStudy?.key !== k) {
    const bytes = Uint8Array.from(atob(studies[k].block), (c) => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    cachedStudy = { key: k, rows: new Response(stream).json() };
  }
  return cachedStudy.rows;
}
function drawStudy(box, p, k, initial = 0, onSelect) {
  const svg = box.querySelector("svg"),
    rows = p.points,
    cat = p.xscale === "categorical_ordered",
    bar = p.marks === "bars";
  const repeat = cat && new Set(rows.map((r) => r[3])).size !== rows.length;
  const category = ([, x, , label]) => (repeat && x != null ? label + " (" + x + ")" : label);
  const transform = (s) => (s === "log2" ? Math.log2 : s === "log10" ? Math.log10 : (v) => v);
  const inverse = (s) => (s === "log2" ? (v) => 2 ** v : s === "log10" ? (v) => 10 ** v : (v) => v);
  const xs = rows.map((r, i) => (cat ? i : transform(p.xscale)(r[1]))),
    ys = rows.map((r) => transform(p.yscale)(r[2]));
  const tail = p.ends?.at(-1) === null;
  const xmin = p.ends ? 0 : Math.min(...xs),
    xmax = p.ends ? (tail ? xs.at(-1) : p.ends.at(-1)) : Math.max(...xs),
    ymin = Math.min(...ys),
    ymax = Math.max(...ys);
  const bottom = p.yscale === "linear" ? Math.min(ymin, 0) : Math.floor(ymin);
  const rough = (ymax - bottom || 1) / 4;
  const power = 10 ** Math.floor(Math.log10(rough));
  const step = ([1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].find((a) => a * power >= rough) || 10) * power;
  const top = p.yscale === "linear" ? bottom + 4 * step : Math.max(bottom + 1, Math.ceil(ymax));
  const nice = (v) => Number(v.toPrecision(4)).toString();
  let coords = [],
    active = p.initial ?? initial;
  const [prev, next] = box.querySelectorAll(".readout button");
  function select(i) {
    active = i;
    onSelect?.(i);
    const [, x, y, label] = rows[i];
    const summary =
      (cat ? category(rows[i]) : label || x) + " · " + y + (p.y === "percent" ? "%" : " " + pretty(p.y));
    box.querySelector("output").textContent = summary;
    box.querySelector('a[href*="/series-"]').href =
      "#study/" + enc(k) + "/" + (p.links?.[i] ?? p.id + "/" + (i + 1));
    svg.setAttribute("aria-valuenow", i + 1);
    svg.setAttribute("aria-valuetext", summary);
    svg.querySelector(".cursor").setAttribute("transform", `translate(${coords[i][0]},${coords[i][1]})`);
    box.querySelector("#sourceRow").replaceChildren();
    box.querySelector("#pointRecord").textContent = "View record";
    prev.disabled = i === 0;
    next.disabled = i === rows.length - 1;
  }
  function render() {
    const w = svg.clientWidth;
    if (!w) return;
    const left = 55,
      right = w - (tail ? 58 : 24),
      b = 200;
    const x = (v) => left + ((right - left) * (v - xmin)) / (xmax - xmin);
    const y = (v) => b - ((b - 14) * (v - bottom)) / (top - bottom);
    const txt = (a, c, v, align = "middle") =>
      `<text x="${a}" y="${c}" text-anchor="${align}">${esc(v)}</text>`;
    let html = "";
    const n = p.yscale === "linear" ? 4 : Math.min(4, top - bottom);
    for (let i = 0; i <= n; i++) {
      const v =
        p.yscale === "linear"
          ? bottom + ((top - bottom) * i) / n
          : Math.round(bottom + ((top - bottom) * i) / n);
      html +=
        `<path d="M${left},${y(v)}H${right}" stroke="var(--grid)"/>` +
        txt(left - (p.breakdown ? 12 : 6), y(v) + 4, nice(inverse(p.yscale)(v)), "end");
    }
    if (p.ends) {
      const step = xmax <= 6 ? 1 : xmax <= 35 ? 10 : xmax <= 60 ? 15 : 20;
      for (let v = 0; v <= xmax; v += step) html += txt(x(v), 222, v);
      if (tail)
        html +=
          `<path d="M${right + 13},12V200" stroke="var(--axis)"/>` +
          txt(w - 20, 222, rows.at(-1)[3].length > 7 ? xs.at(-1) + "+" : rows.at(-1)[3]);
    } else if (p.breakdown && (p.links || rows.length <= 5)) {
      const labels = rows.map((row) =>
        category(row)
          .replace(/ years$/, "")
          .replace(/(\d)-(\d)/, "$1–$2"),
      );
      const stagger = (right - left) / (rows.length - 1) < Math.max(...labels.map((s) => s.length)) * 9 + 6;
      for (const [i, label] of labels.entries()) {
        html += txt(
          x(i),
          stagger && i % 2 ? 229 : 217,
          label,
          i === rows.length - 1 && p.links ? "end" : "middle",
        );
      }
    } else {
      const steps = Math.min(
        rows.length - 1,
        Math.max(
          1,
          Math.floor(
            (right - left) / (p.breakdown ? 48 : cat && rows.some((r) => r[3].length > 7) ? 175 : 100),
          ),
        ),
      );
      const integers = p.xscale === "linear" && xmax - xmin >= steps && xs.every(Number.isInteger);
      const years = p.xscale === "linear" && xmin >= 1800 && xmax <= 2100 && xmax - xmin >= steps;
      for (let i = 0; i <= steps; i++) {
        const raw = xmin + ((xmax - xmin) * i) / steps;
        const v = years
          ? Math.round(Math.ceil(xmin) + ((Math.floor(xmax) - Math.ceil(xmin)) * i) / steps)
          : integers
            ? Math.round(raw)
            : raw;
        const label = cat
          ? category(rows[Math.round(v)])
          : Number(inverse(p.xscale)(v).toPrecision(5)).toString();
        html += txt(
          x(cat ? Math.round(v) : v),
          222,
          label.length > 13 ? label.slice(0, 12) + "…" : label,
          i === 0 ? "start" : i === steps ? "end" : "middle",
        );
      }
    }
    coords = rows.map((r, i) => {
      const end = p.ends?.[i];
      if (end === null) return [w - 20, y(ys[i])];
      if (end !== undefined) {
        html += `<path d="M${x(xs[i])},${y(ys[i])}H${x(end)}" stroke="var(--series-1)" stroke-width="1.5" opacity=".5"/>`;
        return [x((xs[i] + end) / 2), y(ys[i])];
      }
      return [x(xs[i]), y(ys[i])];
    });
    const sorted = coords.map((c) => c[0]).sort((a, b) => a - b);
    const width = Math.max(0.7, Math.min(18, ...sorted.slice(1).map((v, i) => (v - sorted[i]) * 0.74)));
    for (const [a, c] of coords)
      html +=
        bar && c !== b
          ? `<rect x="${a - width / 2}" width="${width}" y="${c}" height="${b - c}"/>`
          : `<circle cx="${a}" cy="${c}" r="${bar ? 1.4 : rows.length > 100 ? 2.2 : 4}"/>`;
    svg.setAttribute("viewBox", `0 0 ${w} 232`);
    svg.innerHTML = html + '<circle class="cursor" fill="none" stroke="var(--link)" stroke-width="2" r="7"/>';
    select(active);
  }
  render();
  let width = svg.clientWidth;
  const observer = new ResizeObserver(() => {
    if (!svg.isConnected) observer.disconnect();
    else if (svg.clientWidth !== width) {
      width = svg.clientWidth;
      render();
    }
  });
  observer.observe(svg);
  svg.onclick = (e) => {
    const rect = svg.getBoundingClientRect();
    const distances = coords.map(([x, y]) =>
      Math.hypot(e.clientX - rect.left - x, bar ? 0 : e.clientY - rect.top - y),
    );
    select(distances.indexOf(Math.min(...distances)));
  };
  const move = (delta) => select(Math.min(rows.length - 1, Math.max(0, active + delta)));
  prev.onclick = () => move(-1);
  next.onclick = () => move(1);
  svg.onkeydown = (e) => {
    if (["ArrowLeft", "ArrowDown", "ArrowRight", "ArrowUp", "Home", "End"].includes(e.key)) {
      e.preventDefault();
      if (e.key === "Home" || e.key === "End") select(e.key === "Home" ? 0 : rows.length - 1);
      else move(["ArrowLeft", "ArrowDown"].includes(e.key) ? -1 : 1);
    }
  };
  box.querySelector("#pointRecord").onclick = async (e) => {
    const el = box.querySelector("#sourceRow");
    if (el.childElementCount) {
      el.replaceChildren();
      e.target.textContent = "View record";
      return;
    }
    try {
      const all = await studyRows(k);
      el.innerHTML =
        record(all[rows[active][0]], k) +
        (p.also
          ? `<details><summary>Same count in the clinical table</summary>${record(all[p.also[active]], k)}</details>`
          : "");
      e.target.textContent = "Hide record";
    } catch {
      el.textContent = "This browser could not open the study records.";
    }
  };
}

function coveragePage() {
  const { summary, states, studies: count, diagnostics } = data.coverage;
  const names = {
    human_clinical_rates: "Clinical observations",
    human_serology: "Antibodies",
    digitized_figure_points: "Digitized figures",
    human_cofactors_and_ve: "Host and exposure",
    case_line_lists: "Case records",
    virological_surveillance_and_shedding: "Infection and detection",
    animal_and_molecular_phenotypes: "Animal and molecular studies",
    vaccine_formulations: "Vaccine formulations",
  };
  const descriptions = [
    "At least one value plotted",
    "Review existing fields for a new series",
    "Clarify a field or check the source",
    "Needs a different display or is linked elsewhere",
    "Listed only",
  ];
  const colors = ["#0672e5", "#295958", "#6c1446", "#949494", "#dedbd3"];
  const number = (n) => n.toLocaleString("en-US");
  const total = (row) => Object.values(row).reduce((a, b) => a + b, 0);
  const totals = Object.fromEntries(
    states.map((s) => [s, Object.values(summary).reduce((n, row) => n + (row[s] || 0), 0)]),
  );
  function bar(row) {
    return `<div class="coverageBar" aria-hidden="true">${states.map((s, i) => `<span style="background:${colors[i]};width:${(100 * (row[s] || 0)) / total(row)}%"></span>`).join("")}</div>`;
  }
  function key(row, full) {
    return states
      .map((s, i) =>
        row[s]
          ? `<div class="coverageLine"><i style="background:${colors[i]}"></i><span>${s}${full ? "<small>" + descriptions[i] + "</small>" : ""}</span><b>${number(row[s])}</b></div>`
          : "",
      )
      .join("");
  }
  return (
    crumb("Graphical coverage") +
    `<div class="coverage"><h1>Graphical coverage</h1>
 <p class="intro">Figures in ${count} studies. Each of the ${number(total(totals))} records counts once, even when several figures use it. Multiple records can describe the same observation.</p>
 ${bar(totals)}${key(totals, true)}
 <section class="section"><h2>Coverage by collection</h2>${entries(summary)
   .sort((a, b) => total(b[1]) - total(a[1]))
   .map(
     ([id, row]) =>
       `<details><summary>${esc(names[id])} · ${number(row.Charted || 0)} of ${number(total(row))} charted</summary>${bar(row)}${key(row, false)}</details>`,
   )
   .join("")}</section>
 <section class="section"><h2>What still needs annotation?</h2><p>Checks on primary clinical and antibody records outside the curated comparisons. One record can have several flags. A missing annotation can also mean a detail is still in the paper.</p>
 ${entries(diagnostics)
   .map(([label, n]) => `<div class="coverageLine"><span>${esc(label)}</span><b>${number(n)}</b></div>`)
   .join("")}</section></div>`
  );
}

function drawMatrix(box, p, k) {
  const { rows, columns, categories, results } = p;
  const h = rows.length,
    w = columns.length,
    continuous = !categories.length;
  const colors = [
    "#f3f2ed",
    "#757277",
    "#006d77",
    "#e69f00",
    "#6c1446",
    "#0672e5",
    "#6f7521",
    "#423b84",
    "#ae4c1b",
  ];
  const color = (value) =>
    continuous
      ? `rgb(${Math.round(244 - (235 * value) / 100)},${Math.round(245 - (187 * value) / 100)},${Math.round(250 - (128 * value) / 100)})`
      : colors[categories.indexOf(value)];
  const name = (value) => (continuous ? "≈ " + value + "%" : pretty(value));
  const [, , slug, point] = location.hash.split("/");
  let active =
    slug === p.id && Number.isInteger(+point) && +point > 0 && +point <= results.length ? +point - 1 : 0;
  const canvas = document.createElement("canvas");
  canvas.tabIndex = 0;
  canvas.setAttribute("role", "slider");
  canvas.setAttribute("aria-label", p.title + ". Use arrow keys to inspect cells.");
  canvas.setAttribute("aria-valuemin", 1);
  canvas.setAttribute("aria-valuemax", results.length);
  box.querySelector("svg").replaceWith(canvas);
  box.querySelector(".plotUnit").textContent = p.y + " by " + pretty(p.x);
  box.querySelector(".plotX").innerHTML = continuous
    ? '<div class="scale">0% <i></i> 100%</div>'
    : `<div class="swatches">${categories.map((v, i) => `<span><i style="background:${colors[i]}">${i === 1 ? "×" : ""}</i>${esc(name(v))}</span>`).join("")}</div>`;
  const readout = box.querySelector(".readout");
  readout.classList.add("matrixReadout");
  readout.innerHTML = `<output aria-live="polite"></output><div>${["Up", "Left", "Right", "Down"].map((label) => `<button>${label}</button>`).join("")}</div>`;
  const buttons = [...readout.querySelectorAll("button")];
  const cell = box.querySelector("#sourceRow");
  const detail = box.querySelector("#pointRecord");
  const ctx = canvas.getContext("2d");
  let dx, dy;
  function paint() {
    const width = canvas.clientWidth;
    if (!width) return;
    const left = continuous ? 26 : h > 5 ? 28 : 74;
    const span = width - left;
    dx = span / w;
    dy = Math.min(39, Math.max(4.2, Math.min(width, 440) / h));
    const height = Math.ceil(dy * h) + 26;
    const ratio = window.devicePixelRatio || 1;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    canvas.style.height = height + "px";
    ctx.scale(ratio, ratio);
    results.forEach((v, i) => {
      const x = left + (i % w) * dx,
        y = Math.floor(i / w) * dy;
      ctx.fillStyle = color(v);
      ctx.fillRect(x, y, dx - 0.25, dy - 0.25);
      if (!continuous && categories.indexOf(v) === 1) {
        ctx.strokeStyle = "white";
        ctx.beginPath();
        ctx.moveTo(x + 1, y + 1);
        ctx.lineTo(x + dx - 1, y + dy - 1);
        ctx.stroke();
      }
    });
    ctx.fillStyle = "#313a44";
    ctx.font = "12px sans-serif";
    for (const i of [0, Math.floor(w / 2), w - 1]) {
      ctx.textAlign = i === 0 ? "left" : i === w - 1 ? "right" : "center";
      ctx.fillText(columns[i], left + (span * i) / (w - 1), height - 7);
    }
    ctx.textAlign = "right";
    for (let j = 0; j < h; j++) {
      if (h > 5 && j !== 0 && j !== h - 1 && (continuous ? j % 3 : (j + 1) % 20)) continue;
      ctx.fillText(
        h > 5 && !continuous ? String(j + 1) : pretty(rows[j]),
        left - 4,
        Math.max(11, (j + 0.5) * dy + 4),
        left - 5,
      );
    }
    const x = left + (active % w) * dx,
      y = Math.floor(active / w) * dy;
    ctx.strokeStyle = "white";
    ctx.lineWidth = 4;
    ctx.strokeRect(x, y, dx, dy);
    ctx.strokeStyle = "#141820";
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, dx, dy);
  }
  function select(i) {
    active = i;
    const r = Math.floor(i / w),
      c = i % w;
    const value =
      (continuous ? rows[r] + " months" : (h > 5 ? r + 1 + ". " : "") + pretty(rows[r])) +
      " · " +
      columns[c] +
      " · " +
      name(results[i]);
    readout.querySelector("output").textContent = value;
    canvas.setAttribute("aria-valuenow", i + 1);
    canvas.setAttribute("aria-valuetext", value);
    [r === 0, c === 0, c === w - 1, r === h - 1].forEach((b, j) => (buttons[j].disabled = b));
    box.querySelector('a[href*="/series-"]').href = "#study/" + enc(k) + "/" + p.id + "/" + (i + 1);
    cell.replaceChildren();
    detail.textContent = "View record";
    paint();
  }
  buttons.forEach((b, j) => (b.onclick = () => select(active + [-w, -1, 1, w][j])));
  canvas.onkeydown = (e) => {
    const j = ["ArrowUp", "ArrowLeft", "ArrowRight", "ArrowDown"].indexOf(e.key);
    if (j >= 0) {
      e.preventDefault();
      buttons[j].click();
    }
  };
  canvas.onclick = (e) => {
    const rect = canvas.getBoundingClientRect();
    const col = Math.floor((e.clientX - rect.left - (canvas.clientWidth - dx * w)) / dx),
      row = Math.floor((e.clientY - rect.top) / dy);
    if (col >= 0 && col < w && row >= 0 && row < h) select(row * w + col);
  };
  detail.onclick = async () => {
    if (cell.childElementCount) {
      cell.replaceChildren();
      detail.textContent = "View record";
      return;
    }
    try {
      const block = await studyRows(k);
      cell.innerHTML = record(block[p.points[active][0]], k);
      detail.textContent = "Hide record";
    } catch {
      cell.textContent = "Could not load the record.";
    }
  };
  select(active);
  const observer = new ResizeObserver(() => (canvas.isConnected ? paint() : observer.disconnect()));
  observer.observe(canvas);
}
