# Exploring the primary evidence on paralysis

**Design decisions from the December 31, 2026 discussion · Before prototyping**

A scientist who knows little about polio should be able to discover **what people have already measured**, then see **what those measurements look like** across the literature. From any surprising observation, they should be able to find out who measured it, in whom, how, and where it was reported.

This repository is a place to learn how to do that well for one part of the future Polio Phenotype Atlas. The implementation may change in migration. The scientific distinctions, navigation principles, and lessons for the schema should travel with the data.

[Landscape and navigation](#landscape-and-navigation) · [Figures](#figures) · [Linked highlighting](#linked-highlighting) · [Evidence gaps](#evidence-gaps) · [Schema](#schema) · [First prototype](#first-prototype)

## Scientific purpose

Much of the value for the consortium lies in recovering variation and measurements that familiar textbook accounts leave out. A visitor should be free to question a prevailing interpretation after seeing the original observations. Organizing the site around accepted conclusions would compromise that purpose.

- **Primary evidence** includes reported observations and empirical summaries. Preserve the distinction between a direct observation, an investigator's estimate, a digitized figure point, and arithmetic performed for display. Reviews, meta-analyses, and modeling papers can inform questions and be assessed against the evidence. They do not contribute primary observations by virtue of discussing them.
- **Scientific curation** includes deciding which measurements belong together. Make those judgments explicit, inspectable, and revisable independently of the reported values.
- **Interpretation** has a specific, attributed home in the assessment of evidence gaps. The ordinary measurement pages need no running scientific argument.
- **Collection auditing** matters especially during digitization. It warrants a separate entry point or product. Exploring the evidence should help people spot anomalies and trace them to sources. Import queues, verification workflows, and missing source inventory belong with curators.

The explorer supports the work of deciding what might sensibly be compared in an analysis. Leave pooling, modeling, imputation, age standardization, adjustment for unobserved infections or immunity, and other reanalysis to downstream work with the data.

## Landscape and navigation

### Start with the phenomenon

Use a compact, typographic table of contents. Show measurement names directly under scientific headings. Omit thumbnails, abundance bars, routine counts, and a deep expandable tree. A scientist should discover measurements without knowing the historical vocabulary or opening each subject in turn.

An illustrative portion of the landscape follows. These are candidate labels, pending the collection inventory.

| Occurrence of paralysis | Characteristics of cases | Subsequent outcomes |
| --- | --- | --- |
| Population attack rates | Age distribution | Case fatality |
| Household contact attack rates | Anatomical distribution | Residual paralysis |
| Paralysis-to-infection ratios | Preceding symptoms | Recovery over time |

Phenotype is a useful organizing idea for outcomes observed in a particular host and viral context. It implies no causal attribution. Keep related phenomena near one another. A visitor interested in age can move from an attack rate to the distribution of cases by age even when different investigations supplied them. **An age distribution among cases supplies no age-specific population denominator.**

Population and exposure often determine what a measurement means. Give them prominent labels and selectable descriptors. The mathematical form of a measurement helps choose a graphic and rarely makes a useful entry in the main menu. A quantity such as antibody titer can be the outcome in one investigation and a grouping variable in another.

### Two ways through the same evidence

| Destination | What the reader sees | Where they can go next |
| --- | --- | --- |
| Landscape | Phenomena, named measurements, a small set of authored gaps | Open a measurement or gap |
| Measurement page | Compatible observations from across evidence units, grouped into related figures | Select a mark to open its evidence unit |
| Evidence unit (EU) | Compact study description and the inventory of measurements across the unit's sources | Follow a measurement back to the cross-study figure |
| Series or individual value | Original grouping, value, units, population, definition, source and locator | Inspect the source and return to the same view |

These are levels of attention. A series or observation may need only a detail panel. Preserve the reader's position and selection on return. Make it easy to find the originating observation in both directions.

The EU heading should identify the study, investigators, place, observation years and publications. Follow with a short structured description of design, population, sampling and follow-up, virus or serotypes, and measurements. Qualify fields by setting where necessary. Then show the graphics. Skip bespoke study essays and reconstructions of the original publications.

### Search and lateral discovery

Search the structured inventory. Clicking a descriptor such as *Household contacts* should lead to the same place as finding that descriptor through search. Show the familiar landscape with matching measurements emphasized, then grouped results for EUs and publications. Carry the highlight into the chosen graphic.

Prefer an established search library and a locally generated index. Evaluate real queries for authors, places, dates, scientific terms, spelling variants, and historical synonyms. Keep synonym choices auditable. Avoid flooding results with matching observation rows. No provider or library has been chosen.

Defer alternate indexes, arbitrary filtering, and dynamically assembled collections for every descriptor. A full-text literature search is outside the initial scope.

## Figures

**Show the whole empirical cloud first.** A dense field of observations can be the most valuable view in the explorer. Use transparency to reveal density. Give each reported resolution a natural graphical home. One EU may contribute many observations, including related totals and breakdowns. Their presence implies neither independence nor statistical weight.

### What belongs on a shared axis?

Ask three questions. Were the investigators trying to measure essentially the same quantity in a comparable context? Can the values share units through transparent arithmetic? Can the graphic communicate the remaining distinctions clearly?

| Example | Display decision |
| --- | --- |
| Epidemic attack rate reported as a percentage or per 100,000 | Convert to common display units. Retain original units and values. |
| Cases and corresponding population reported together | A direct quotient is permissible. Show the inputs and identify the calculation. |
| Annual incidence and risk over an epidemic | Separate figures on the same page. The time basis changes the quantity. |
| Paralysis per estimated infection and per serologically identified infection | May share axes. Distinguish ascertainment or estimation method visibly. |
| Risk per household contact and risk per first vaccine dose | Separate families. The exposure defines the measurement. |
| All-age rates pooled across serotypes and all-age rates by serotype | May share a figure with clear color or symbol distinctions. |
| All-age and age-specific rates | Give age-specific rates their own age axis. An all-age total has no natural position on it. |

For age intervals, start with visually prominent dots at bin centers and fine horizontal steps spanning reported intervals. The midpoint is a plotting convention. Preserve actual bin labels on inspection. Test an unobtrusive way to show open ends without inventing a midpoint. A switch to hide steps and a small-multiples alternative are optional experiments. Preserve gaps in support and avoid rebinning or interpolation.

### Titer axes

Use a logarithmic axis for antibody geometric mean titers, with base 2 for polio. Equal vertical steps represent doublings. For shedding titers the usual base is 10. Label the scale and preserve the reported values on inspection. Check the source units before plotting. Values already expressed as logarithms must not be logged a second time.

### What the reader needs to see

Keep the outcome, denominator, exposure, time basis, units, and important population differences easy to read. Use consistent colors and symbols with a nearby legend. On inspection, expose original values, any display arithmetic, source locators, and relevant qualifications. Keep technical identifiers and extraction metadata available in detail.

Favor reported vaccination history, dose number, exposure history, measured antibody status, time, and place. *Unvaccinated*, *first dose*, and *pre-vaccine era* do not establish absence of prior immunity. A secondary assessment of likely immunity would need its own explicit definition, basis, and attribution. Preserve the underlying descriptors whatever the assessment.

Distinguish specified serotype, documented pooling across types, and unresolved typing. Circulation in a setting alone does not establish the composition of every measured subset. A suspected single-type outbreak of unknown type remains unresolved.

## Linked highlighting

Navigation defines the collection. Highlighting directs attention within it. Dim the background while retaining the points, axes, and spatial context. Coordinate all relevant graphics on the page.

| Gesture | Meaning |
| --- | --- |
| Select a legend item or descriptor within a figure | Emphasize matching observations across EUs wherever that characteristic is available. |
| Hover over a mark | Identify the observation and illuminate related observations from the same underlying evidence. |
| Click or tap a mark | Highlight its series across linked panels. Pin the specific value with a link to its evidence unit. |
| Clear the selection | Restore the full cloud. |

**A point identifies a value and a series.** For a series selection, hold the evidence context and grouping strata fixed. Let the plotted coordinate and the facets of explicitly linked panels vary. Moving the pointer can reveal another value without replacing the selection. A new selection or an explicit clear replaces it.

For example, on the survey page a tap retains the survey wave and the prefecture or other sampling population. Age varies along the axis and virus type varies across panels. On a page with type in the legend and sampling year in the panels, the same gesture retains type and follows the age series across years. Totals outside the axis retain their own links. A common evidence unit alone never defines a series.

For point-level highlighting of breakdowns of the same measurement, follow **documented containment in either direction**. Consider this hypothetical set of rates for one population and epidemic.

| | All ages | Ages 0–4 | Ages 5–9 |
| --- | --- | --- | --- |
| All types | A | B | C |
| Type 1 | D | E | F |
| Type 2 | G | H | I |

Hovering D lights A, E and F. It leaves C alone. D and C overlap at F, but neither contains the other. Hovering F lights A, C and D. Hovering A lights all its breakdowns. An unknown type cannot stand in for the all-types total.

For different measurements on the same page, follow documented study relationships, including relevant subsamples or follow-up. A shared EU can encompass several settings. Avoid implying shared participants from an EU identifier alone. Test how to communicate links whose basis differs from the within-measurement example.

## Evidence gaps

Make a short, clearly attributed set of questions visible from the landscape. A request for a measurement belongs inside an assessment that explains why someone thinks it matters. The consortium's gap materials can inform this layer later.

For each entry, name the quantity or relationship, identify the author and date, explain what remains unresolved and why, and link to relevant primary observations. Record the basis and scope of the assessment so readers can disagree with it or revisit it as evidence accrues.

Distinguish a missing measurement, a weak connection between bodies of evidence, and limited coverage of a relationship. For a missing connection, give readers access to the observations on each side and separately to the evidence directly relating them. A small amount of direct evidence matters. Two rich inventories can conceal how little connects them.

Examples raised in discussion include human host factors, viral genotype–phenotype associations, and correspondence between animal and human observations. These are candidate questions for review. The discussion alone does not establish the state of the literature. An empty result describes the current collection. Claims about what was sought, published, or ever measured require additional evidence. Grant tracking and a living research agenda are outside scope.

## Visual direction

Use [Our World in Data](https://ourworldindata.org/) dataset pages as the main reference for the experience of reading and exploring. Aim for a scientific reference work with generous spacing, readable type, lightweight navigation, and room for a few substantial, related figures. Let the density live inside the graphics. Decide how many fit together by testing legibility and coordinated highlighting.

The [sister project's divergence figures](https://famulare.github.io/enterovirus-genbank-curated/#divergence) illustrate useful comparisons across panels, consistent color and symbol mappings, and a legible empirical cloud. Compact panels earn their space when the reader can compare like graphics. On the landscape they would function mostly as icons. Leave the sister site's menu structure and branding behind.

## Schema

The schema and graphics should test each other. From the structured description of a measurement, we should be able to determine which figures it belongs in. From a plotted mark, we should be able to recover the record, the reason for inclusion, and any display calculation. If a label, denominator, or link requires guesswork, record the ambiguity for schema review.

Start with the [current schema and view contracts](data/SCHEMA.md). These are concrete checks for the prototype.

- Follow sources through `source_evidence_unit_links` using the pair `(source_id, evidence_unit_id)` where required. Check for accidental duplication across papers and settings.
- Inspect `study_settings`, clinical parent and partition fields, and serology subcohorts before proposing new relations. [Issue #2](https://github.com/famulare/wyatt-paralytic-susceptibility-model/issues/2) tracks cross-paper study structure and the compact EU description using the Gelfand/Fox Louisiana example.
- Check what the analytical views omit. A view restricted to atomic strata can exclude reported totals that belong in the explorer. Distinguish legitimate multiple resolutions from duplicate reports and redrawings of the same data.
- Check raw labels and supporting context before using `dim_serotypes.is_untyped_or_mixed`. That flag alone cannot express the distinction between documented pooling and unresolved typing.
- Preserve source row identity independently of graphical series. A reported age-by-serotype table can be read in either direction. Keep the figure eligibility rules inspectable outside plotting code.

## First prototype

**Inventory the entire collection first, then build several contrasting examples.** This is the next phase. The design discussion did not establish the coverage of the compiled data.

1. Map actual measurements, original units, denominators, grouping variables, sources, and EU coverage. Identify recurring graphical forms, difficult exceptions, and unresolved distinctions. Use the inventory to revise the landscape labels.
2. Choose examples that test different problems. Candidates are attack rates with different exposure definitions, age distributions with irregular intervals, serological measurements, and one rich multi-publication EU. Let the inventory determine the final choices.
3. Connect those examples end to end. Start at the landscape, open a full cloud, highlight across related figures, enter an EU, inspect an original value, and return through a different measurement. Try the same trip from a search or descriptor.
4. Review the experience with a scientist unfamiliar with polio. Can they discover an unexpected measurement, tell what the denominator was, notice variation, and trace a surprising point without instruction? Record where the interface gets in the way and where the data description runs out.

The prototype should teach us what generalizes before we render every family. Leave final layout, plotting and search libraries, open-ended bin conventions, and any optional rendering controls to that experiment.
