"""Run with uv run --with playwright explorer/check_selection.py after building."""

import argparse
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError, expect, sync_playwright

URL = (Path(__file__).resolve().parents[1] / "build/explorer.html").as_uri()
CHROME_FALLBACKS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
)


def wait_ready(page):
    page.wait_for_function("() => document.documentElement.dataset.ready === '1'")


def attach_error_listeners(page):
    errors = []
    page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
    page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)
    return errors


def check(page):
    errors = attach_error_listeners(page)
    page.goto(URL + "#reports")
    wait_ready(page)
    first = page.locator(".report").first
    expect(first.locator(".rail").first).to_be_visible()
    title_text = first.locator("h3").inner_text()
    first.locator('a[href*="/report/"]').tap()
    expect(page.locator("#reports h3")).to_have_text(title_text)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.goto(URL + "#reports")
    page.locator("#reportSearch input").fill("Stockholm")
    page.locator("#reportSearch button").tap()
    expect(page.locator(".report").first).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    # Source rates, ambiguous dates, log zeros, signed differences and zero counts.
    for key, expected in (("cr_5e9662cf4507e667_23", 90), ("cr_02ca8dc86aabf11e_57", 0),
                          ("cr_6f14838d5cf56cd5_11", 1), ("cr_1ce4be3805adc925_10", 10),
                          ("cr_1eae6fb583442614_12", 3), ("cr_e4befd11cbe72d23_7", 2)):
        href, title, n = page.evaluate("""id => {
            const r = reports.find(r => r.id === id);
            return [reportLink(r), r.title, r.values.length];
        }""", key)
        page.goto(URL + href)
        expect(page.locator("#reports h3")).to_have_text(title)
        expect(page.locator("#reports .observations b")).to_have_count(n)
        expect(page.locator("#reports .rail")).to_have_count(expected)
        if key in ("cr_6f14838d5cf56cd5_11", "cr_1ce4be3805adc925_10"):
            expect(page.locator("#reports .plotUnit")).to_contain_text("log2")
        if key == "cr_1eae6fb583442614_12":
            x = page.locator("#reports .rail i").evaluate_all("dots => dots.map(d => parseFloat(d.style.left))")
            assert x[0] > x[1] > x[2]
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    page.goto(URL + "#source-views")
    expect(page.locator("h1")).to_have_text("Source figures and case records")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for kind, section in (("clinical", "#clinicalFigures"), ("cases", "#caseViews")):
        row = page.locator(f'main a[href*="/{kind}/"]').first
        href = row.get_attribute("href")
        row.tap()
        expect(page.locator(section)).to_be_visible()
        expect(page.locator("#sourceViews .links a").filter(has_text="Direct link")).to_have_attribute("href", href)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator('#sourceViews a[href="#source-views"]').tap()
    # Every view can be selected by a stable deep link, even in a multi-paper study.
    links = page.evaluate("""() => Object.keys(studies).map(sourceViews)
        .find(rows => rows.length > 1).map(r => r.href)""")
    page.goto(URL + links[0])
    page.locator("#sourcePicker").select_option(links[-1])
    expect(page).to_have_url(URL + links[-1])
    expect(page.locator("#sourcePicker")).to_have_value(links[-1])

    page.goto(URL + "#study/tajik/series-234a716ff26f55")
    title = page.locator("#plotContent h3")
    expect(title).to_contain_text("Dushanbe")
    page.get_by_text("By region", exact=True).tap()
    for place in ("Dushanbe", "RRS", "Kurgan-Tube", "Kulyab"):
        expect(page.locator("#plotContent svg")).to_contain_text(place)
    page.locator("#plotContent .readout button").last.tap()
    output = page.locator("#plotContent .readout output")
    expect(output).to_contain_text("RRS · 43.73%")
    page.locator(".axisSwitch select").select_option("1")
    expect(output).to_contain_text("RRS · 9.338%")
    page.locator('#plotContent .seriesLink').click()
    expect(output).to_contain_text("RRS · 9.338%")
    page.locator("#pointRecord").tap()
    expect(page.locator("#sourceRow")).to_contain_text("5-9 years")
    expect(page.locator("#sourceRow")).to_contain_text("RRS")
    page.get_by_text("By age", exact=True).tap()
    expect(title).to_contain_text("RRS")
    expect(output).to_contain_text("5-9 years · 9.338%")

    page.goto(URL + "#figures")
    page.locator("#axisViews summary").tap()
    expect(page.locator("#axisViews a")).to_have_count(43)
    page.locator("#axisViews a").filter(has_text="Case fatality").tap()
    expect(title).to_contain_text("1954")
    page.locator('.axisSwitch select[aria-label="Year"]').select_option("3")
    page.locator("#plotContent .readout button").last.tap()
    page.get_by_text("By year", exact=True).tap()
    expect(title).to_contain_text("5–14")
    expect(output).to_contain_text("1957")

    page.goto(URL + "#figures")
    page.locator("#figureSearch input").fill("Groningen")
    page.locator("#figureSearch button").tap()
    expect(page.locator(".gallery svg").first).to_be_visible()
    page.locator(".seriesPreview").first.tap()
    expect(page.locator("#plotContent")).to_contain_text("Groningen")
    page.goto(URL + "#series//individuals")
    page.locator(".seriesPreview").first.tap()
    expect(output).to_contain_text("years")
    page.goto(URL + "#series/matched%20odds%20ratio")
    page.locator(".seriesPreview").first.tap()
    expect(output).to_contain_text("95% CI")
    page.goto(URL + "#series/Baltimore")
    expect(page.locator(".comparisons summary")).to_contain_text("Related comparisons")
    page.goto(URL + "#series/matrix")
    expect(page.locator(".gallery canvas").first).to_be_visible()

    # Source-defined categories must stay attached to their records on mobile.
    page.goto(URL + "#study/nl_national_1924_1956_wpv/series-c3ffdc80fef475")
    expect(output).to_contain_text("Good · 91.9%")
    page.locator("#plotContent summary").tap()
    page.locator("#plotContent .contrast").last.tap()
    expect(output).to_contain_text("Moderate · 89.8%")
    expect(page.locator("#plotContent .links a").first).to_have_attribute(
        "href", "#study/nl_national_1924_1956_wpv/series-c3ffdc80fef475/2"
    )
    page.locator("#pointRecord").tap()
    expect(page.locator("#sourceRow")).to_contain_text("89.8")

    page.goto(URL + "#study/tajik/series-a201d4c6b616bf")
    expect(page.locator("#plotContent .plotX")).to_have_text("Region")
    expect(output).to_contain_text("Dushanbe · 67")
    page.goto(URL + "#study/mexico/series-3cf4aaa96433b0")
    expect(page.locator("#plotContent .plotX")).to_have_text("Residence")
    expect(output).to_contain_text("Rural · 86.6%")
    page.locator("#pointRecord").tap()
    expect(page.locator("#sourceRow")).not_to_contain_text("sex male")

    def check_colors():
        assert page.evaluate("""() => {
          const seen = new Map();
          return [...document.querySelectorAll(".cloudGrid article")].every(a => {
            const buttons = [...a.querySelectorAll("[data-study]")];
            const groups = [...a.querySelectorAll("g[data-study-key]")];
            const colors = new Set();
            for (const g of groups) {
              const k = g.dataset.studyKey, color = getComputedStyle(g).color;
              const button = buttons.find(b => b.dataset.study === k);
              if (!button || getComputedStyle(button, "::before").backgroundColor !== color ||
                  (seen.has(k) && seen.get(k) !== color)) return false;
              seen.set(k, color);
              colors.add(color);
            }
            return buttons.length > 0 && colors.size === buttons.length;
          });
        }""")

    # Full clouds stay in place during selection. Exact study point round trips.
    page.goto(URL + "#home")
    expect(page.locator('header nav a[href="#compare"]')).to_be_visible()
    expect(page.locator('header nav a[href="#source-views"]')).to_be_visible()
    page.locator('a[href="#compare/antibodies"]').first.tap()
    expected_ab = page.evaluate("cloudRows('antibodies').reduce((n, r) => n + r.p.points.length, 0)")
    expect(page.locator(".cloudGrid circle")).to_have_count(expected_ab)
    check_colors()
    page.locator(".longLegend summary").first.tap()
    page.locator('[data-study="portugal"]').first.tap()
    expect(page.locator(".emphasis")).to_have_count(50)
    expect(page.locator(".cloudRead")).to_contain_text("Portugal")
    page.locator(".cloudRead [data-clear]").tap()
    expect(page.locator(".emphasis")).to_have_count(0)
    page.locator(".clouds .seriesPicker").select_option("series-1938a6744faefd")
    page.locator('[data-mode="single"]').tap()
    expect(page.locator(".studyKey").first).to_be_hidden()
    expect(page.locator(".cloudGrid .selected")).to_have_count(6)
    page.locator('[data-mode="study"]').tap()
    expect(page.locator(".studyKey").first).to_be_visible()
    page.locator(".cloudGrid .target").scroll_into_view_if_needed()
    expect(page.locator(".cloudGrid .selected")).to_have_count(6)
    page.get_by_role("button", name="Next age", exact=True).tap()
    target = page.locator(".cloudRead a")
    expect(target).to_have_attribute("href", "#study/portugal/series-1938a6744faefd/2")
    target.tap()
    expect(page.locator("#plotContent svg")).to_have_attribute("aria-valuenow", "2")
    page.locator(".toCloud").tap()
    expect(page.locator(".cloudGrid .selected")).to_have_count(6)
    expect(page.locator(".cloudGrid .target")).to_have_count(1)
    page.locator(".cloudRead [data-clear]").tap()
    expect(page.locator(".selected")).to_have_count(0)
    expect(page.locator(".cloudGrid circle")).to_have_count(expected_ab)
    page.locator(".cloudGrid circle").first.tap(force=True)
    expect(page.locator(".cloudRead")).to_be_visible()
    page.goto(URL + "#topic/residents")
    page.locator('a[href="#compare/incidence"]').tap()
    expected_inc = page.evaluate("cloudRows('incidence').reduce((n, r) => n + r.p.points.length, 0)")
    expect(page.locator(".cloudGrid circle")).to_have_count(expected_inc)
    check_colors()
    assert page.evaluate("""() => Array.from(document.querySelectorAll('.cloudGrid circle')).every(
        c=>+c.getAttribute('cy')>=0 && +c.getAttribute('cy')<=234 &&
        +c.getAttribute('cx')<=c.ownerSVGElement.clientWidth)""")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    page.goto(URL + "#compare")
    non_supp = page.evaluate("Object.values(cloudPages).filter(p => !p.supplemental).length")
    total_pages = page.evaluate("Object.keys(cloudPages).length")
    expect(page.locator(".comparisonIndex a")).to_have_count(non_supp)
    if total_pages > non_supp:
        page.locator("#toggleSupp").tap()
        expect(page.locator(".comparisonIndex a")).to_have_count(total_pages)
        page.locator("#toggleSupp").tap()
        expect(page.locator(".comparisonIndex a")).to_have_count(non_supp)
    for name in page.evaluate("Object.keys(data.comparisons.pages)"):
        page.goto(URL + "#compare/" + name)
        expect(page.locator("h1")).to_have_text(page.evaluate("cloudPages['" + name + "'].title"))
        check_colors()
        assert page.evaluate("""name => {
          const dots = [...document.querySelectorAll('.cloudGrid circle')];
          return document.documentElement.scrollWidth <= innerWidth &&
            dots.length === cloudRows(name).reduce((n,r)=>n+r.p.points.length,0) &&
            dots.every(c=>+c.getAttribute('cy')>=0 && +c.getAttribute('cy')<=234.001 &&
              +c.getAttribute('cx')>=0 && +c.getAttribute('cx')<=c.ownerSVGElement.clientWidth);
        }""", name), name

    # Stage 3: titer-age GMT split into positives-only vs all-children sections.
    page.goto(URL + "#compare/titer-age")
    expect(page.locator(".clouds section")).to_have_count(2)
    titer_panels = page.evaluate("""() => ({
      pos: cloudRows("titer-age").filter(r => r.p.cloud.panel.endsWith("_survey")).length,
      all: cloudRows("titer-age").filter(r => r.p.cloud.panel.endsWith("_all_children")).length,
    })""")
    assert titer_panels["pos"] > 0 and titer_panels["all"] > 0, titer_panels
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    # Stage 3: stacked bars in cn_8plads (zero-count layer must not resurrect on highlight) and PAHO.
    cn_href = page.evaluate("sourceViews('cn_8plads_2012_2014_vapp').find(v => v.href.includes('/clinical/'))?.href")
    if cn_href:
        page.goto(URL + cn_href)
        expect(page.locator("clinical-marks svg")).to_be_visible()
        zero_resurrect = page.evaluate("""() => {
          const el = document.querySelector("clinical-marks");
          const btn = [...el.querySelectorAll("[data-layer]")].find(b => /compatible/i.test(b.textContent));
          if (!btn) return false;
          const before = el.querySelectorAll("svg rect").length;
          btn.click();
          const after = el.querySelectorAll("svg rect").length;
          btn.click();
          return after > before;
        }""")
        assert not zero_resurrect, "Zero-count stacked segment appeared when highlighted"
    paho_href = page.evaluate("sourceViews('lac_paho_1989_2011_vapp').find(v => v.href.includes('/clinical/'))?.href")
    if paho_href:
        page.goto(URL + paho_href)
        expect(page.locator("clinical-marks svg")).to_be_visible()
        assert page.evaluate("document.querySelectorAll('clinical-marks svg rect').length > 0")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    # Stage 3: dense weekly bar width stays compact (no 14px fallback).
    dense_href = page.evaluate("""() => {
      const hit = figureRows().find(r => r.p.id === "series-3ecfbc01368d3d");
      return hit ? "#study/" + encodeURIComponent(hit.k) + "/" + hit.p.id : null;
    }""")
    assert dense_href is not None
    page.goto(URL + dense_href)
    expect(page.locator("#plotContent svg rect").first).to_be_visible()
    max_bar = page.evaluate("() => Math.max(...[...document.querySelectorAll('#plotContent svg rect')].map(r => +r.getAttribute('width')))")
    assert max_bar < 5, f"Dense bar too wide: {max_bar}"
    page.goto(URL + "#study/fi_national_1984_1985_wpv3")
    expect(page.locator("#plotContent h3")).to_be_visible()
    assert "_" not in page.locator("#plotContent h3").inner_text()
    for study_key in ("global_who_monograph26_1900_1954_wpv", "jp_national_1971_2012_vapp"):
        page.goto(URL + "#study/" + study_key)
        expect(page.locator("#plotContent svg")).to_be_visible()
        assert page.evaluate("() => !/NaN|Infinity|undefined/.test(document.querySelector('#plotContent svg').innerHTML)")
    # Stage 4: flagship pages render cleanly, color modes + filters + CSV export work.
    for fid in ("outbreak-par", "vapp-risk", "cofactors-ve"):
        page.goto(URL + "#compare/" + fid)
        expect(page.locator("h1")).to_have_text(page.evaluate(f"cloudPages['{fid}'].title"))
        assert page.evaluate("""name => {
          const dots = [...document.querySelectorAll('.cloudGrid circle')];
          return document.documentElement.scrollWidth <= innerWidth &&
            dots.length === cloudRows(name).reduce((n,r)=>n+r.p.points.length,0) &&
            dots.every(c => {
              const cx = +c.getAttribute('cx'), cy = +c.getAttribute('cy');
              return Number.isFinite(cx) && Number.isFinite(cy) && cy >= 0 && cy <= 234.001 && cx >= 0 && cx <= c.ownerSVGElement.clientWidth;
            });
        }""", fid), fid
    # Color-by modes cycle across all 5 biological encodings.
    for mode in ("regime", "serotype", "endemicity", "single", "study"):
        page.locator(f'.colorMode button[data-mode="{mode}"]').tap()
        expect(page.locator(f'.colorMode button[data-mode="{mode}"]')).to_have_attribute("aria-pressed", "true")
    # Biological filter + hide syntheses toggle reduces dot count and restores on Clear.
    page.goto(URL + "#compare/outbreak-par")
    before_dots = page.locator(".cloudGrid circle").count()
    page.locator(".filterRegime").select_option("WPV")
    after_wpv = page.locator(".cloudGrid circle").count()
    assert 0 < after_wpv <= before_dots
    page.locator(".clearFilters").tap()
    expect(page.locator(".cloudGrid circle")).to_have_count(before_dots)
    # Filtered picker hides filtered-out series; empty panel shows finite SVG fallback.
    page.locator(".filterSerotype").select_option("Cox")
    empty_msg = page.locator("article[data-axis='flagship_outbreak_par_paralytic'] svg").text_content()
    assert "No matching observations" in empty_msg, empty_msg
    hidden_opts = page.evaluate("[...document.querySelectorAll('.seriesPicker option[value]')].filter(o => o.value && o.disabled).length")
    assert hidden_opts > 0
    page.locator(".clearFilters").tap()
    # RFC-4180 CSV export helpers return valid header + biological metadata + rows (incl. matrix plot).
    csv_check = page.evaluate("""() => {
      const panelRows = cloudRows("vapp-risk").filter(r => r.p.cloud.panel === "flagship_vapp_doses_admin");
      const text = buildPanelCsv("vapp-risk", "flagship_vapp_doses_admin", panelRows);
      const lines = text.trim().split(/\\r?\\n/);
      const firstKey = Object.keys(studies).find(k => studies[k].plots?.length);
      const pText = buildPlotCsv(firstKey, studies[firstKey].plots[0]);
      const mat = Object.entries(studies).flatMap(([k, s]) => (s.plots || []).filter(p => p.marks === "matrix").map(p => [k, p]))[0];
      const mText = mat ? buildPlotCsv(mat[0], mat[1]) : "";
      return {
        headerOk: lines[0].includes("viral_regime") && lines[0].includes("endemicity_class") && lines[0].includes("endpoint") && lines[0].includes("y_ci_lo"),
        rows: lines.length - 1,
        plotOk: pText.trim().split(/\\r?\\n/).length >= 2,
        matrixOk: !mat || mText.trim().split(/\\r?\\n/).length >= 2,
        crlf: text.includes("\\r\\n"),
      };
    }""")
    assert csv_check["headerOk"] and csv_check["rows"] > 0 and csv_check["plotOk"] and csv_check["matrixOk"] and csv_check["crlf"], csv_check

    # A sparse stack layer can skip columns. Follow its original column back.
    href, layer, column = page.evaluate("""() => {
      const p = data.sourceComparisons.find(s => s.columns[1] > 1);
      return [cloudLink(p, 1), p.layer, p.columns[1] + 1];
    }""")
    page.goto(URL + href)
    page.locator(".cloudRead a").tap()
    expect(page.locator("clinical-marks svg")).to_have_attribute("aria-valuenow", str(column))
    expect(page.locator(f"clinical-marks [data-layer='{layer}']")).to_have_attribute("aria-pressed", "true")
    page.locator(f"clinical-marks a[href='{href}']").tap()
    expect(page).to_have_url(URL + href)
    # A comparison point opens its exact reported row, even in a long study.
    href = page.evaluate("""() => cloudLink(reportRows.find(r => r.p.points.length > 1).p, 1)""")
    page.goto(URL + href)
    expect(page.locator(".cloudGrid .target")).to_have_count(1)
    page.locator(".cloudRead a").tap()
    expect(page.locator("#reports .pickedReport")).to_have_count(1)
    expect(page.locator("#reports .pickedReport a")).to_have_attribute("href", href)
    page.locator("#reports .pickedReport a").tap()
    expect(page).to_have_url(URL + href)
    expect(page.locator(".cloudGrid .target")).to_have_count(1)

    berlin = page.evaluate("""() => cloudLink(reportRows.find(r => r.p.cloud.cohort === 'west-berlin-table-4').p, 0)""")
    page.goto(URL + berlin)
    expect(page.locator(".cloudGrid .selected")).to_have_count(14)
    expect(page.locator(".cloudGrid .target")).to_have_count(1)

    page.goto(URL + "#compare/annual")
    legend = page.locator(".longLegend").first
    legend.locator("summary").tap()
    legend.locator("button").first.tap()
    expect(page.locator(".cloudRead")).to_be_visible()
    page.locator(".cloudRead [data-clear]").tap()
    picker = page.locator(".clouds .seriesPicker")
    picker.select_option(page.evaluate("cloudRows('annual').find(r=>!r.p.report && r.p.points.length>1).p.id"))
    page.locator('.cloudRead [data-step="1"]').tap()
    url = page.url
    page.locator(".cloudRead a").tap()
    page.locator(".toCloud").tap()
    expect(page).to_have_url(url)
    expect(page.locator(".cloudGrid .target")).to_have_count(1)

    for name, axis, term in [
        ("intervals", "window_count_clinical_fourweek", "weeks"),
        ("intervals", "window_count_clinical_third", "Clinical polio"),
        ("periods", "period_count_clinical_average", "annual"),
    ]:
        page.goto(URL + "#compare/" + name)
        option = page.evaluate("axis => figureRows().find(r=>r.p.cloud?.panel===axis).p.id", axis)
        page.locator(".clouds .seriesPicker").select_option(option)
        expect(page.locator(".cloudRead")).to_contain_text(term)
        expect(page.locator(".cloudGrid .target")).to_have_count(1)

    # Render every gallery page and assert that each chart occurs once.
    result = page.evaluate("""()=>{
      const ids=new Set();
      for(let n=1;n<=Math.ceil(figureRows().length/12);n++){
        main.innerHTML=seriesGallery("","",n);
        drawGallery();
        for(const box of main.querySelectorAll(".seriesPreview")){
          const id=box.dataset.plot;
          if(ids.has(id)||/NaN|Infinity|undefined/.test(box.innerHTML)||!box.querySelector("canvas,svg circle,svg rect"))
            throw Error("Invalid preview "+id);
          ids.add(id);
        }
      }
      return ids.size;
    }""")
    assert result == page.evaluate("figureRows().length")

    page.goto(URL + "#coverage")
    expected_total = page.evaluate("""() => {
      const n = Object.values(data.coverage.summary).reduce((sum, row) =>
        sum + Object.values(row).reduce((a, b) => a + b, 0), 0);
      return n.toLocaleString("en-US");
    }""")
    expect(page.locator(".coverage")).to_contain_text(expected_total)
    page.goto(URL + "#figures")
    expect(page.locator("main")).to_contain_text(f"{result:,} study series")
    page.locator('a[href*="il_national_2013_2014_silent_wpv1/series-"]').first.tap()
    grid = page.locator("canvas")
    grid.focus()
    page.keyboard.press("ArrowRight")
    expect(grid).to_have_attribute("aria-valuenow", "2")
    page.keyboard.press("ArrowDown")
    expect(grid).to_have_attribute("aria-valuenow", "72")
    grid.tap()
    page.locator("#pointRecord").tap()
    expect(page.locator("#sourceRow")).to_contain_text("cell result")
    page.goto(URL + "#charts")
    expect(page.locator("h1")).to_have_text("Study figures")
    page.goto(URL + "#study/it_national_1982_1983_sero")
    page.locator("#nextPlot").click()
    expect(page.locator("#plotContent .plotUnit")).to_contain_text("log2")
    graph = page.locator("#plotContent svg")
    graph.focus()
    page.keyboard.press("ArrowRight")
    expect(graph).to_have_attribute("aria-valuenow", "2")
    page.locator("#pointRecord").tap()
    expect(page.locator("#sourceRow")).to_contain_text("Santoro")
    page.locator('#plotContent .seriesLink').click()
    expect(page.locator("#plotContent .plotUnit")).to_contain_text("log2")
    expect(page.locator("#plotContent svg")).to_have_attribute("aria-valuenow", "2")
    page.goto(URL + "#study/ru_national_1998_2019_vapp/rows/residual")
    expect(page.locator("#plotContent svg rect").first).to_be_visible()
    page.locator("#pointRecord").tap()
    expect(page.locator("#sourceRow")).to_contain_text("Same count")
    page.goto(URL + "#home")
    page.locator("#search input").fill("Bodian household")
    page.locator("#search button").click()
    expect(page.locator('a[href="#paper/bodian_1954_households"]')).to_have_count(1)
    page.locator('a[href="#paper/bodian_1954_households"]').click()
    expect(page.locator('a[href*="/rows/contacts/"]')).to_have_count(2)
    page.locator('a[href*="olmsted/rows/contacts/"]').click()
    expect(page.locator("#rows")).to_contain_text("Rochester")
    expect(page.locator("#rows")).not_to_contain_text("Baltimore")
    page.locator('#rows a[href^="#secondary/"]').first.click()
    expect(page.locator(".mark.hot")).to_have_count(3)
    page.goto(URL + "#deaths")
    page.locator("#cfr .mark").first.focus()
    page.keyboard.press("Enter")
    expect(page.locator(".mark.hot")).to_have_count(25)
    page.goto(URL + "#study/peart/rows/clinical")
    expect(page.locator("#rows .observation").first).to_be_visible()
    page.goto(URL + "#surveys")
    page.locator("#population").select_option(label="Xinjiang 2011 · Akesu")
    first = page.locator("#survey1 .mark.hot").first
    first.focus()
    expect(page.locator(".mark.hot")).to_have_count(3)
    first.tap()
    expect(page.locator("#inspect h3")).to_contain_text("Akesu")
    expect(page.locator("#population")).to_have_value("Xinjiang 2011 · Akesu")
    for panel in ("survey1", "survey2", "survey3"):
        expect(page.locator(f"#{panel} .mark.hot")).to_have_count(3)
    expect(page.locator(".mark.hot:not([data-key*='akesu'])")).to_have_count(0)
    expect(page.locator(".mark.target")).to_have_count(1)
    page.locator('#inspect a[href^="#study"]').click()
    page.locator('.record a[href^="#surveys"]').click()
    expect(page.locator(".mark.hot")).to_have_count(9)
    page.keyboard.press("Escape")
    expect(page.locator(".mark.dim")).to_have_count(0)

    # Same EU, different survey waves. Keep only one wave across both types.
    page.goto(URL + "#portugal")
    page.locator("#pair1 .mark").first.focus()
    page.keyboard.press("Enter")
    expect(page.locator(".mark.hot")).to_have_count(6)
    expect(page.locator(".mark.hot[data-key*='ptinsa']")).to_have_count(0)
    page.locator("#pair3 .mark.dim").first.focus()
    expect(page.locator(".mark.hot")).to_have_count(6)
    expect(page.locator(".mark.target")).to_have_count(1)

    # With type in the legend, follow one type through years or measurements.
    for route, panel, count in (
        ("household", "fox1953", 36),
        ("antibody", "moscow", 30),
        ("outbreaks", "epidemics", 13),
    ):
        page.goto(URL + "#" + route)
        page.locator(f"#{panel} .mark").first.focus()
        page.keyboard.press("Enter")
        expect(page.locator(".mark.hot")).to_have_count(count)
        expect(page.locator(".sum .hot")).to_have_count(0)
    assert not errors, "Mobile errors: " + "; ".join(errors)


def check_desktop(page):
    errors = attach_error_listeners(page)
    expected_headings = {
        "#home": "What did polio studies measure?",
        "#compare": "Compare studies",
        "#compare/outbreak-par": "Outbreak paralytic attack rates",
        "#compare/vapp-risk": "VAPP risk per million doses or recipients",
        "#compare/cofactors-ve": "Cofactors and vaccine effectiveness",
        "#compare/incidence": "Annual polio incidence by age",
        "#compare/titer-age": "Antibody titers by age",
        "#source-views": "Source figures and case records",
        "#reports": "Reported observations",
    }
    page.goto(URL + "#home")
    wait_ready(page)
    for route, heading in expected_headings.items():
        page.goto(URL + route)
        expect(page.locator("h1")).to_contain_text(heading)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), route
    page.goto(URL + "#study/de_west_berlin_1960_cox")
    expect(page.locator("#reportFilterInput")).to_be_visible()
    expect(page.locator("#reportSelect")).to_be_visible()
    active_before = page.locator("#reportSelect").input_value()
    page.locator("#reportFilterInput").fill("Kochs")
    real_opts = page.locator('#reportSelect option:not([value=""])')
    assert real_opts.count() >= 1
    first_match = real_opts.first.get_attribute("value")
    page.locator("#reportSelect").select_option(first_match)
    expect(page).to_have_url(URL + first_match)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert active_before != ""
    assert not errors, "Desktop errors: " + "; ".join(errors)


def launch_browser(playwright, engine, executable):
    launcher = getattr(playwright, engine)
    if executable or engine != "chromium":
        return launcher.launch(executable_path=executable)
    try:
        return launcher.launch()
    except PlaywrightError as err:
        if "Executable doesn't exist" not in str(err):
            raise
        for path in CHROME_FALLBACKS:
            if Path(path).exists():
                return launcher.launch(executable_path=path)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["chromium", "webkit"], default="chromium")
    parser.add_argument("--executable")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch_browser(playwright, args.engine, args.executable)
        check(browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True))
        check_desktop(browser.new_page(viewport={"width": 1440, "height": 900}, is_mobile=False))
        browser.close()
        print(args.engine, "selection checks passed")
