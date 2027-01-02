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
const unitNames = {
  monthly_mean: "Mean cases",
  count: "Count",
  rate: "Per 100,000",
  percent: "Percent",
  titer: "Reciprocal titer",
  reported: "Reported value",
};
// Interpolate within each calendar year so leap days keep their actual width.
function windowYear(value) {
  if (typeof value === "number") return value / 52;
  const day = Date.parse(value),
    year = new Date(day).getUTCFullYear();
  const first = Date.UTC(year, 0, 1);
  return year + (day - first) / (Date.UTC(year + 1, 0, 1) - first);
}
function windowLabel({ unit, spans }, i) {
  const [a, b] = spans[i];
  if (unit === "date") {
    const fmt = (t) =>
      new Date(t).toLocaleDateString("en-GB", {
        day: "numeric",
        month: "short",
        year: "numeric",
        timeZone: "UTC",
      });
    return fmt(a) + " – " + fmt(Date.parse(b) - 86400000);
  }
  if (unit === "reporting_week")
    return Math.floor(a / 52) + " · weeks " + ((a % 52) + 1) + "–" + (((b - 1) % 52) + 1);
  return (
    ["Early", "Mid", "Late"][a % 3] +
    " " +
    new Date(2000, Math.floor(a / 3)).toLocaleString("en", { month: "long" })
  );
}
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
    const min = rate
      ? Math.min(-2, positive.length ? Math.floor(log(Math.min(...positive))) : -2)
      : Math.floor(log(Math.min(...positive)));
    const max = rate
      ? Math.max(4, positive.length ? Math.ceil(log(Math.max(...positive))) : 4)
      : Math.max(min + 1, Math.ceil(log(Math.max(...positive))));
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
      : Math.max(
          1,
          ...series.flatMap(({ p }) => p.starts ?? p.points.map((r) => r[1])),
          ...series.flatMap(({ p }) => p.ends || []),
        );
    step = !def
      ? rate
        ? 15
        : max === 25
          ? 5
          : 10
      : [0.25, 0.5, 1, 2, 5, 10, 15, 20, 25, 50].find((v) => max <= 7 * v) || 100;
    max = Math.ceil(max / step) * step;
  } else if (def?.window_unit === "month_third") {
    min = 0;
    max = 36;
    step = 6;
    labels = { 0: "Jan", 6: "Mar", 12: "May", 18: "Jul", 24: "Sep", 30: "Nov", 36: "" };
  } else if (kind === "period" || kind === "year" || kind === "window") {
    const years =
      kind === "window"
        ? series.flatMap(({ p }) => p.windows.spans.flat().map(windowYear))
        : positions.flatMap((v) => v.split("-").map(Number));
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
    labels = def.short ?? def.labels.map((s) => (s === "Unknown" && width < 450 ? "?" : s));
    min = -0.5;
    max = labels.length - 0.5;
    step = 1;
    offset = 0.5;
  }
  const x = (v) => left + ((v - min) * (end - left)) / (max - min);
  for (let v = min + offset; v <= max; v += step) {
    const text = labels ? labels[v] : v;
    const stagger = offset && labels.length >= 6 && width < 470;
    html += `<text x="${x(v)}" y="${stagger ? (v % 2 === 0 ? 248 : 261) : 254}" text-anchor="middle">${esc(text)}</text>`;
  }
  html += `<text x="${(left + end) / 2}" y="276" text-anchor="middle">${esc(def?.axisLabel ?? horizontalNames[kind])}</text>`;
  function mark(p, i, j) {
    const [, lo, v] = p.points[i],
      pos = p.cloud.positions?.[i];
    const b = y(strip ? j + 1 : v);
    let a, limit;
    if (kind === "age" || strip) {
      a = p.starts?.[i] ?? lo;
      limit = p.ends?.[i];
    } else if (kind === "window") {
      [a, limit] =
        def.window_unit === "month_third" ? p.windows.spans[i] : p.windows.spans[i].map(windowYear);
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
  return { html, mark, unit: strip ? "One row per series" : (def?.unitLabel || unitNames[unit]) + scale };
}
