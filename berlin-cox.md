# Cox–Lederle Oral Polio Vaccine in West Berlin, May 1960

[Overview](README.md) · [Cox–Lederle neurovirulence](cox-lederle-neurovirulence.md) · [Sources and access status](bibliography.md#west-berlin-sources) · [Wyatt’s genetic model](wyatt-model.md)

Published aggregate accounts of the May 1960 West Berlin trivalent Cox–Lederle oral poliovirus vaccine (OPV) campaign—Kochs (1962) and Raettig (1962) via Wilson (1967)—support crude early reporting rates of 55.2 and 60.7 poliomyelitis reports per million vaccine recipients. Neither aggregate summary establishes how many of those recipient reports met a confirmed paralytic case definition or were caused by vaccine virus; subsequent inspection of the primary Hamburg (Lennartz and Valenciano 1961) and Marburg (Enders-Ruckle and Siegert 1961) virology and serology reports resolves both clinical paresis and serotype-specific vaccine attribution, as detailed in [cox-lederle-neurovirulence.md](cox-lederle-neurovirulence.md).

## Campaign context and primary accounts

In May 1960, West Berlin offered trivalent Cox–Lederle OPV amid concern over poliovirus circulation. According to Kochs (1962), approximately 251,000 of the 290,000 recipients were aged three months through 20 years. Prior to the campaign, type 1 poliovirus was isolated from 19 of 339 healthy children, documenting background circulation without establishing the expected number of paralytic cases among vaccinees.

Two overlapping accounts summarize the early post-campaign reports: [Kochs (1962), pp. 611–612](https://paperity.org/p/351663958/live-poliovirus-vaccination-in-west-berlin), and [Raettig (1962) as summarized by Wilson (1967)](https://www.informedparent.co.uk/wp-content/uploads/2017/11/1967-The-Hazards-of-Immunization-Sir-Graham-Wilson.pdf#page=38). Kochs counts unvaccinated household contacts, whereas Wilson identifies six of the eight unvaccinated early cases as contacts and leaves two without a reported contact link. Because the discrepancies in campaign dates, denominators, and case counts remain unresolved across the two accounts, every calculation below stays within a single source column.

| Quantity | [Kochs (1962), pp. 611–612](https://paperity.org/p/351663958/live-poliovirus-vaccination-in-west-berlin) | [Raettig (1962) via Wilson (1967)](https://www.informedparent.co.uk/wp-content/uploads/2017/11/1967-The-Hazards-of-Immunization-Sir-Graham-Wilson.pdf#page=38) |
| --- | ---: | ---: |
| Campaign dates in May 1960 | 11–18 | 11–20 |
| Approximate recipients, $N$ | 290,000 | 280,000 |
| Early observation window | 30 days from start | Four weeks following vaccination |
| Recipient cases, $R$ | 16 | 17 |
| Unvaccinated contact cases, $C$ | 5 | 6 |
| Remaining early unvaccinated cases | 0 | 2 |
| Total early cases | 21 | 25 |
| Citywide cases after campaign began through year-end (including early cases) | 50 | 48 |

In the opening excerpt of his 1983 paper ([Wyatt 1983](https://openalex.org/W2012143866)), Wyatt pairs approximately 290,000 recipients with 25 cases in four weeks. Because those 25 cases include unvaccinated individuals in Wilson’s breakdown, dividing 25 by 290,000 conflates total early reports with recipient cases. Similarly, the frequently cited figure of 48 cases covers the full post-campaign interval through the end of 1960 rather than the initial month.

## Reported rates and background-adjustment sensitivity

Dividing each early case count by $N$ and scaling per million vaccine recipients avoids assumptions about vaccine stock distribution or unused doses.

| Measure (per million vaccine recipients) | Kochs (1962) | Raettig (1962) via Wilson (1967) |
| --- | ---: | ---: |
| Recipient reports ($10^6 R/N$) | 16 / 0.290 = **55.2** | 17 / 0.280 = **60.7** |
| Contact reports per million recipients ($10^6 C/N$) | 5 / 0.290 = 17.2 | 6 / 0.280 = 21.4 |
| Recipient plus contact reports ($10^6 (R+C)/N$) | 21 / 0.290 = **72.4** | 23 / 0.280 = **82.1** |

Contact reports divided by $N$ measure campaign-associated burden rather than a contact attack rate, which would require an exposed-contact denominator. The combined row excludes the two unlinked unvaccinated cases in Wilson’s summary.

Wilson (1967) reports a crude recipient-to-unvaccinated rate ratio of approximately 15. Taking that ratio at face value and treating the unvaccinated rate as the counterfactual background rate for recipients yields an excess-report sensitivity estimate of

$$
10^6 \frac{17}{280000} \left(1 - \frac{1}{15}\right) = 56.7
$$

reports per million recipients. Interpreting 56.7 as campaign-attributable excess requires exchangeable vaccinated and unvaccinated populations, equal surveillance, comparable follow-up, and no indirect effect of the campaign on unvaccinated residents. Those conditions are not met in the summary data because vaccination was heavily concentrated among people aged 3 months through 20 years and six of the eight unvaccinated early cases were contacts of vaccinees, allowing indirect transmission to contaminate the comparison. Moreover, the rate ratio of 15 is taken directly from Wilson rather than reconstructed from age-adjusted denominators.

Kochs also reports four cases prior to the campaign, an early post-campaign cluster, and a sharp subsequent decline: among the remaining 29 citywide reports through December, he counts 2 recipients, 12 contacts, and 15 noncontacts. Because the later months differ in duration, season, and population immunity, they do not provide an untreated baseline without additional assumptions.

## Bounds on paralytic and vaccine-attributable rates

Let $P$ denote the number of early recipient reports meeting a prespecified paralytic case definition, and let $V$ denote the subset attributable to vaccine virus. Within the same reported cases and observation window,

$$
r_{\mathrm{paralytic}} = 10^6 P/N, \qquad r_{\mathrm{VAPP}} = 10^6 V/N, \qquad 0 \le V \le P \le R.
$$

Each adjudicated recipient case shifts the rate by 3.45 per million in Kochs’s account and 3.57 per million in Wilson’s account. If every early recipient report represented confirmed vaccine-caused paralysis, $r_{\mathrm{VAPP}}$ would reach 55.2 or 60.7 per million, respectively. Those figures act as upper ceilings within the published early reports (subject to change if cases were missed or if onset windows were redefined), whereas the aggregate counts provide no positive lower bound for $V$.

Placing these numbers alongside later oral poliovirus vaccine experience gives context to the West Berlin signal. Typical recipient VAPP rates for Sabin OPV are roughly 0.3 to 1 per million first doses, so the West Berlin early-report ceiling of 55.2 to 60.7 per million is roughly two orders of magnitude higher; even if only a minority of the 16 or 17 early recipient reports represented confirmed vaccine-caused paralysis, the resulting rate would still substantially exceed Sabin benchmarks. Alongside the sharp post-campaign cluster and Wilson’s crude 15-fold recipient-to-unvaccinated rate ratio, that order-of-magnitude gap is consistent with the historical judgment that the Cox–Lederle strain was insufficiently attenuated, which is why it never entered widespread use after the West Berlin campaign. Incorporating the primary Hamburg (Lennartz and Valenciano 1961) and Marburg (Enders-Ruckle and Siegert 1961) case line lists—where 10 of 13 early vaccinated CNS cases were paretic, 8 of 9 typed Type 1 early paretic vaccinees were non-wild (5–7 strictly Wecker/Gard-homologous to SM), and 3 early severe or fatal unvaccinated contacts were pure vaccine-homologous Type 3 (Fox)—together with directly measured pre-campaign seronegativity (69.2% with $\ge 1$ antibody gap; 48.7% Type 1–negative) yields an adjudicated West Berlin recipient paralytic VAPP rate of 54.8 per million susceptibles (strict lab-confirmed 34.9–39.9 per million), matching Dade County’s 66.5 per million ($p = 0.78$; see [cox-lederle-neurovirulence.md](cox-lederle-neurovirulence.md)).

## Competing causal hypotheses

Contemporary and later authors drew incompatible conclusions from the same aggregate episode. Kochs (1962) questioned direct causation by the vaccine, whereas Raettig (as summarized by Wilson 1967) proposed that vaccination precipitated clinical disease during concurrent wild-virus infection. Wilson (1967) noted that rare direct vaccine-induced disease could also arise within a small susceptible subgroup. Wyatt (1983), extending a hypothesis he had previewed in his 1978 genotypes paper ([wyatt-model.md](wyatt-model.md)), suggested that temporary drug-induced host susceptibility, possibly involving thalidomide, could explain poliomyelitis associated with vaccine-like virus. Full examination of Wyatt (1983, pp. 93–106, Tables 1–9) shows that his claimed 6.4-fold excess in children aged 1–5 (0.542% vs. 0.084%) is an artifact of dividing by his assumed 1.5%–8% vs. 11%–26% genetic susceptibility ramp (without which non-immune vaccinee rates are flat, $p = 1.00$), his single-case pregnancy contact comparison is non-significant ($p = 0.18$), and zero cases were traced for individual thalidomide exposure ([cox-lederle-neurovirulence.md](cox-lederle-neurovirulence.md)).

Temporal association with vaccination, campaign-attributable excess reports, and paralytic disease caused by vaccine virus are distinct inferences that recovery of vaccine-like virus after vaccination alone cannot resolve. The May 1960 West Berlin OPV campaign is also unrelated to the 1914 Berlin children’s home outbreak of congenital syphilis discussed in Wyatt’s 1978 genotypes paper, which occurred 46 years earlier in a different population and exposure setting.

## Evidence required for a primary reanalysis

Recovering a defensible VAPP estimate from the 1960 West Berlin campaign would require extracting five elements from the [primary reports](bibliography.md#west-berlin-sources):

1. Individual dates of vaccine administration and symptom onset, reconciling Kochs (1961, 1962) and Raettig (1962) so that recipient follow-up is measured from each person’s vaccination date and contact exposure is defined on a separate window.
2. Clinical classification separating nonparalytic illness, acute paralysis, residual deficits at follow-up, deaths, and missing outcomes, together with any changes in case definitions across reporting systems.
3. Linkage of clinical outcomes to historical laboratory classifications and competing diagnoses, retaining indeterminate cases transparently and reporting strict and inclusive VAPP estimates separately.
4. Age- and calendar-stratified vaccination coverage, prior immunity, and background incidence, allowing excess paralytic disease to be estimated separately from adjudicated vaccine-virus disease.
5. Distinct reporting of recipient risk per vaccinee, contact burden per vaccinee, and—only where exposed household or close contacts can be enumerated—attack rate per exposed contact.

Because each adjudicated recipient case shifts the estimate by roughly 3.5 per million, establishing the clinical and virological breakdown of the 16 or 17 early recipient cases has far greater leverage on the VAPP rate than resolving the modest difference between 280,000 and 290,000 vaccinees. Items 2, 3, and 4 above are now substantially resolved by the primary Hamburg (Lennartz and Valenciano 1961) and Marburg (Enders-Ruckle and Siegert 1961) reports analyzed in [cox-lederle-neurovirulence.md](cox-lederle-neurovirulence.md), leaving Raettig (1962), Kochs (1961), and the 3-page conclusion of Enders-Ruckle and Siegert (1961, Nr. 43, pp. 2060–2062) to reconcile the remaining minor citywide count discrepancies (16 vs. 17 recipients and 280,000 vs. 290,000 vaccinees).
