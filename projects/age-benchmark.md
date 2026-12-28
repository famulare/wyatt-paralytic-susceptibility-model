# Cross-Pathogen Age Benchmarks for Paralytic Poliomyelitis

[Overview](../README.md) · [Review](../review.md) · [St. Paul Island](clinical-spectrum.md)

Because many infectious diseases cause milder clinical illness in school-age children than in infants or adults, cross-pathogen severity curves provide a natural null benchmark for Wyatt’s age gradient. This proposal evaluates how accurately age-severity patterns learned without polio can predict the rise in paralysis per primary infection in populations encountering poliovirus with little prior immunity; a strong out-of-sample prediction would reduce the genetic information carried by the marginal age curve while leaving familial recurrence to be assessed separately.

## Scope of the cross-pathogen comparison

[Glynn and Moss (2020)](https://doi.org/10.1038/s41597-020-00668-y) assembled 142 datasets covering 32 infections and documented school-age minima across many of them, yet their polio panel uses deaths per notified case in England and Wales during 1947–50. Because selection into notification already depends on clinical severity, a school-age minimum in case fatality among reported cases need have no counterpart in paralysis per primary infection.

The informative comparison set therefore consists of age-specific serious outcomes paired with independent evidence on primary infection, such as representative serology or longitudinal surveillance, with symptomatic primary infection treated as a secondary endpoint. [Rostgaard and colleagues’ analysis of infectious mononucleosis](https://pubmed.ncbi.nlm.nih.gov/31846480/) illustrates how sharply age at acquisition and probability of clinical presentation can diverge, so an adolescent rise in symptomatic illness for another pathogen provides a precedent for curve shape without constraining absolute neurological risk.

The initial deliverable is a curated table of independent populations recording age bands, endpoints, denominators, prior immunity, sampling rules, and uncertainty, counting each population once even across multiple publications and excluding polio from every step that learns the reference curve. Deaths per case, hospitalizations per case, and age-specific population incidence should remain in separate descriptive analyses; if too few comparable primary-infection series exist to fit a cross-pathogen distribution, the study should report a shape sensitivity analysis and leave cross-pathogen prevalence unresolved.

## Age contrasts that distinguish competing explanations

Because a low rate at ages 0–4 and a high rate in adults can arise from several distinct curves, the discriminating contrasts are ages 2–4 versus 5–9, 10–14 versus 5–9, and 15–24 versus 10–14, keeping infancy separate whenever primary records allow and preserving original bands when finer strata are unavailable (noting that a pooled 5+ group cannot localize an adolescent transition).

Maternal antibody can suppress an observable infant peak only where mothers carry type-specific immunity. Although [Gelfand et al. (1960)](https://academic.oup.com/jimmunol/article-abstract/85/1/46/8096138) estimated an approximately 25-day half-life for passive poliovirus antibody in Louisiana, that half-life sets a decay timescale rather than the duration or magnitude of protection against paralysis in another setting. Direct audit of [Eklund and Larson (1956, Tables 7–8)](https://pubmed.ncbi.nlm.nih.gov/13302201/) shows that St. Paul Island was itself a wholly Type 3–naive maternal cohort (zero prior Type 3 antibody at any age; only Type 2 antibody appeared at ages 33+ with no Type 3 cross-protection, Fisher $p = 0.36$), so passive maternal Type 3 antibody was absent there as well. By contrast, [Peart (1949)](https://www.jstor.org/stable/41980245) contains no human or maternal serology for Chesterfield Inlet and explicitly documents prolonged breastfeeding to ages 2–3 (p. 406), leaving behavioral and mucosal differences alongside absent serology as active confounders of 0–4 sparing.

Direct primary extraction also reframes St. Paul Island as a bounding check: zero spinal paralytic cases occurred anywhere on the island, 0/106 children aged 0–9 developed bulbar or definite paralytic disease (all four bulbar cases were tonsillectomized 12–14-year-olds), Wyatt’s "2%" at ages 0–4 rests on a single 11-month-old with 1-day stiff neck (`1/54 = 1.9%`), only 3/54 (5.6%) preschoolers were bled (`3/3` positive, 95% CI 29.2–100%), gamma globulin began January 12 after 10/13 cases aged 10–14 had already had onset, and clinical illness in virgin-soil residents aged 15–19 (`10.5%`, 89.5% Type 3 seropositive) and 20+ (`3.5%`, $\ge 64.9\%$ Type 3 seropositive) collapsed into an inverted-U rather than a monotone adult plateau. Consequently, St. Paul Island cannot calibrate a maternal-antibody preschool bound for spinal paralysis, underscoring the need to separate clinical endpoints, age-specific serology, and serotype across candidate outbreak series.

## An empirical check on sampling uncertainty

[North Carolina in 1948](https://doi.org/10.1093/aje/kwq320), reproduced in Nathanson and Kew’s Table 3 from [Melnick and Ledinko](https://pubmed.ncbi.nlm.nih.gov/13080261/), illustrates the scale of denominator uncertainty in a population with prior circulation (which should remain distinct from first-introduction outbreaks):

| Age | Observed seroconversions / tested | Estimated infections | Paralytic cases | Published cases per 100 estimated infections |
| --- | ---: | ---: | ---: | ---: |
| Under 1 | 5/20 | 450 | 3 | 0.66 |
| 1–2 | 10/39 | 1,000 | 10 | 1.00 |
| 3–4 | 7/34 | 741 | 12 | 1.62 |
| 5–9 | 8/56 | 1,042 | 25 | 2.40 |
| 10–14 | 5/44 | 716 | 13 | 1.82 |

Although the point estimates rise through ages 5–9 before dipping slightly—giving a 5–9 to 3–4 ratio of 1.48 and a 10–14 to 3–4 ratio of 1.12—treating case count $y$ as Poisson and observed conversions $x$ among $n$ as an independent binomial sample yields an approximate log-rate variance of $1/y + 1/x - 1/n$ per band, producing rough 95% intervals of **0.47–4.68** for ages 5–9 versus 3–4 and **0.30–4.19** for ages 10–14 versus 3–4. With only five to ten conversions per band (and unmodeled sampling dependence and serological classification error), this series neither localizes a childhood minimum precisely nor extends into adulthood.

## Predictive comparison and decision rule

The modeling sequence starts from a flat conditional risk after infancy and compares it against a hierarchical distribution of smooth age profiles learned from non-polio infections and a polio-specific rise with a freely estimated transition age, allowing external profiles to exhibit a childhood minimum, a monotone rise, or no detectable change rather than forcing a minimum. Fitting log-odds changes relative to a reference age with population-specific baselines and equal pathogen-level weighting prevents a single heavily published infection from dominating.

After verifying that the external model outperforms a flat profile on held-out non-polio pathogens, each polio outbreak should be predicted using one local age band to anchor absolute risk, averaging over original age bands with estimated infection distributions and matching maternal-immunity, prior-exposure, and observation assumptions across all models. When serology is sampled, age-specific infection fractions and case risk should be estimated jointly; where only resident denominators exist, reporting the infection fractions needed to explain the apparent gradient keeps resident-based reconstructions distinct from serology-validated tests.

The decision turns on predictive intervals for the three age contrasts and held-out predictive score gains: a broad interval spanning almost every shape provides little evidence for a shared curve, a narrow and accurate prediction of both preschool and adolescent contrasts renders the marginal polio pattern less distinctive, and repeated underprediction of the pre-adolescent rise in well-observed populations supports a polio-specific age term whose genetic interpretation is then tested in [joint-inheritance.md](joint-inheritance.md).
