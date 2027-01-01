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
 ${plots.length > 1 ? `<select aria-label="Study series">${plots.map((p, i) => `<option value="${i}">${i + 1}. ${esc(cleanLabel(p.title))} · ${esc(pretty(p.sub))}</option>`).join("")}</select>` : ""}
 <div id="plotContent"></div>`;
  const picker = host.querySelector("select");
  function show(i) {
    current = i;
    const p = plots[i];
    if (picker) {
      picker.value = i;
      host.querySelector("#prevPlot").disabled = i === 0;
      host.querySelector("#nextPlot").disabled = i === plots.length - 1;
      host.querySelector("#plotIndex").textContent = i + 1 + " / " + plots.length;
    }
    const box = host.querySelector("#plotContent");
    const setting = studies[k].links[p.source].places[p.setting];
    const place = setting[0] || setting[1];
    const unit = (u, scale) => esc(pretty(u)) + (scale.startsWith("log") ? " · " + scale : "");
    box.innerHTML = `<h3>${esc(cleanLabel(p.title))}</h3><p>${place && place !== studies[k].info[0] ? esc(place) + " · " : ""}${esc(pretty(p.sub))}</p>
 <div class="plotUnit">${unit(p.y, p.yscale)}</div>
 <svg tabindex="0" role="slider" aria-label="${esc(pretty(p.title))}" aria-valuemin="1" aria-valuemax="${p.points.length}"></svg>
 <div class="plotX">${unit(p.x, p.xscale)}</div>
 <div class="readout"><button aria-label="Previous observation">−</button><output></output><button aria-label="Next observation">+</button></div>
 <div class="links"><button id="pointRecord">View record</button><a href="#study/${enc(k)}/${p.id}">Series link</a>
 ${p.tags.map(topicLink).join("")}</div><div id="sourceRow"></div><div class="byline">${paperLink(p.source)}</div>`;
    drawStudy(box, p, k);
  }
  if (picker) {
    picker.onchange = () => show(+picker.value);
    host.querySelector("#prevPlot").onclick = () => show(current - 1);
    host.querySelector("#nextPlot").onclick = () => show(current + 1);
  }
  show(current);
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
function drawStudy(box, p, k) {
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
  const [, , slug, point] = location.hash.split("/");
  let coords = [],
    active =
      slug === p.id && Number.isInteger(+point) && +point >= 1 && +point <= rows.length ? +point - 1 : 0;
  const [prev, next] = box.querySelectorAll(".readout button");
  function select(i) {
    active = i;
    const [, x, y, label] = rows[i];
    const summary = (cat ? category(rows[i]) : label || x) + " · " + y + " " + pretty(p.y);
    box.querySelector("output").textContent = summary;
    box.querySelector('a[href*="/series-"]').href = "#study/" + enc(k) + "/" + p.id + "/" + (i + 1);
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
        txt(left - 6, y(v) + 4, nice(inverse(p.yscale)(v)), "end");
    }
    if (p.ends) {
      const step = xmax <= 6 ? 1 : xmax <= 35 ? 10 : xmax <= 60 ? 15 : 20;
      for (let v = 0; v <= xmax; v += step) html += txt(x(v), 222, v);
      if (tail)
        html +=
          `<path d="M${right + 13},12V200" stroke="var(--axis)"/>` +
          txt(w - 20, 222, rows.at(-1)[3].length > 7 ? xs.at(-1) + "+" : rows.at(-1)[3]);
    } else {
      const steps = Math.min(
        rows.length - 1,
        Math.max(1, Math.floor((right - left) / (cat && rows.some((r) => r[3].length > 7) ? 130 : 92))),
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
