// Each mark retains its source index. Reviewed positions align differently
// ordered categories and periods without changing or aggregating y values.
const extraPanels = data.comparisons.panels;
const horizontalNames = {
  age: "Age (years)",
  year: "Year",
  period: "Reporting period",
  strip: "Age (years)",
  month: "Calendar month",
  week: "Week",
  dose: "Doses",
  sex: "Sex",
  type: "Poliovirus type",
  form: "Clinical form",
  titer: "Reciprocal dilution",
};
const unitNames = { count: "Count", rate: "Per 100,000", percent: "Percent", titer: "Reciprocal titer" };
function panelAxes(axis, series, width, rate) {
  const def = extraPanels[axis];
  const kind = def?.x || "age",
    unit = def?.unit || (rate ? "rate" : "percent");
  const strip = kind === "strip";
  const marks = series.flatMap(({ p }) => p.points);
  const ys = marks.map((r) => r[2]);
  const positive = ys.filter((v) => v > 0);
  const left = unit === "percent" ? 38 : 49,
    end = width - 22;
  let ticks,
    y,
    scale = "";
  if (strip) {
    ticks = series.map((_, j) => j + 1);
    y = (j) => 12 + ((j - 0.5) * 222) / series.length;
  } else if (unit === "percent") {
    ticks = [0, 20, 40, 60, 80, 100];
    y = (v) => 234 - v * 2.16;
  } else if (
    unit === "titer" ||
    rate ||
    (positive.length && Math.max(...positive) / Math.min(...positive) >= 50)
  ) {
    const log = unit === "titer" ? Math.log2 : Math.log10;
    const base = unit === "titer" ? 2 : 10;
    const min = rate ? -2 : Math.floor(log(Math.min(...positive)));
    const max = rate ? 4 : Math.max(min + 1, Math.ceil(log(Math.max(...positive))));
    const zero = rate || ys.includes(0);
    const bottom = zero ? 206 : 234;
    y = (v) => (v === 0 ? 234 : bottom - ((log(v) - min) * (bottom - 20)) / (max - min));
    ticks = zero ? [0] : [];
    for (let i = min; i <= max; i += Math.ceil((max - min) / 7)) ticks.push(base ** i);
    scale = " · log" + (base === 2 ? "₂" : "₁₀") + (zero ? " · zero separate" : "");
  } else {
    const rough = Math.max(...ys, unit === "count" ? 4 : 0.001) / 4;
    const pow = 10 ** Math.floor(Math.log10(rough));
    const step = [1, 2, 2.5, 5, 10].find((n) => n * pow >= rough) * pow;
    ticks = [0, 1, 2, 3, 4].map((n) => n * step);
    y = (v) => 234 - (v / step) * 54;
  }
  const label = (v) =>
    v >= 1000000
      ? +(v / 1000000).toPrecision(3) + "M"
      : v >= 10000
        ? +(v / 1000).toPrecision(3) + "k"
        : +v.toPrecision(5);
  let html = ticks
    .map(
      (v) =>
        `<path d="M${left},${y(v)}H${end}" stroke="var(--grid)"/><text x="${left - 6}" y="${y(v) + 4}" text-anchor="end">${strip ? v : label(v)}${unit === "percent" ? "%" : ""}</text>`,
    )
    .join("");
  const positions = series.flatMap(({ p }) => p.cloud.positions || []);
  let min = 0,
    max,
    step,
    labels,
    offset = 0;
  if (kind === "age" || strip) {
    max = !def
      ? rate
        ? 90
        : axis.startsWith("neg") || axis === "none4"
          ? 25
          : 70
      : Math.max(1, ...marks.map((r) => r[1]), ...series.flatMap(({ p }) => p.ends || []));
    step = !def
      ? rate
        ? 15
        : max === 25
          ? 5
          : 10
      : [0.25, 0.5, 1, 2, 5, 10, 15, 20, 25, 50].find((v) => max <= 7 * v) || 100;
    max = Math.ceil(max / step) * step;
  } else if (kind === "period" || kind === "year") {
    const years = positions.flatMap((v) => v.split("-").map(Number));
    min = Math.min(...years);
    max = Math.max(...years) + (kind === "period" ? 1 : 0);
    if (max === min) {
      min--;
      max++;
    }
    step = [1, 2, 5, 10, 20, 25, 50, 100].find((v) => max - min <= v * (width < 390 ? 4 : 6));
    min = Math.floor(min / step) * step;
  } else if (kind === "month") {
    min = 1;
    max = 12;
    step = 1;
    labels = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    if (width < 455) labels = labels.map((v) => v.slice(0, 1));
  } else if (kind === "week") {
    min = 1;
    max = 53;
    step = 10;
  } else {
    labels = def.labels.map((s) => (s === "Unknown" && width < 450 ? "?" : s));
    min = -0.5;
    max = labels.length - 0.5;
    step = 1;
    offset = 0.5;
  }
  const x = (v) => left + ((v - min) * (end - left)) / (max - min);
  for (let v = min + offset; v <= max; v += step) {
    const text = labels ? labels[v] : v;
    html += `<text x="${x(v)}" y="254" text-anchor="middle">${esc(text)}</text>`;
  }
  html += `<text x="${(left + end) / 2}" y="276" text-anchor="middle">${horizontalNames[kind]}</text>`;
  function mark(p, i, j) {
    const [, lo, v] = p.points[i],
      pos = p.cloud.positions?.[i];
    const b = y(strip ? j + 1 : v);
    let a, limit;
    if (kind === "age" || strip) {
      a = lo;
      limit = p.ends?.[i];
    } else if (kind === "period") {
      const [start, stop] = pos.split("-").map(Number);
      a = start;
      limit = stop + 1;
    } else a = offset ? def.labels.indexOf(pos) : Number(pos);
    const cx = limit == null ? x(a) : x((a + limit) / 2);
    const support =
      limit === undefined
        ? ""
        : `<path d="M${x(a)},${b}H${limit === null ? x(a) + 12 : x(limit)}${limit === null ? "l-4,-4m4,4l-4,4" : ""}"/>`;
    return { x: cx, y: b, support };
  }
  return { html, mark, unit: strip ? "One row per series" : unitNames[unit] + scale };
}
