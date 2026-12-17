# Cox–Lederle oral polio vaccine in West Berlin, May 1960

[Overview](README.md) · [Sources and access status](bibliography.md#west-berlin-sources) · [Wyatt’s genetic model](wyatt-model.md)

**Can we recover a vaccine-associated paralytic poliomyelitis (VAPP) rate?** The early campaign accounts support a crude estimate of about **55–61 reports of poliomyelitis per million recipients**. Neither available breakdown establishes how many recipients had documented paralysis attributable to vaccine virus. Those are two separate gaps.

## Two accounts of one campaign

In May 1960 West Berlin offered trivalent Cox–Lederle oral vaccine during a period of concern about polio circulation. Kochs reports that approximately 251,000 of 290,000 recipients were aged three months through 20 years. Before the campaign, type 1 poliovirus was recovered from 19 of 339 healthy children. This documents circulation. It does not give the expected number of paralytic cases in vaccinees.

| Quantity | [Kochs (1962), pp. 611–612](https://paperity.org/p/351663958/live-poliovirus-vaccination-in-west-berlin) | [Raettig (1962) as summarised by Wilson (1967)](https://www.informedparent.co.uk/wp-content/uploads/2017/11/1967-The-Hazards-of-Immunization-Sir-Graham-Wilson.pdf#page=38) |
| --- | ---: | ---: |
| Campaign dates in May | 11–18 | 11–20 |
| Approximate recipients, N | 290,000 | 280,000 |
| Early window | 30 days from start | Four weeks following vaccination |
| Recipient cases, R | 16 | 17 |
| Unvaccinated contact cases, C | 5 | 6 |
| Remaining early cases | 0 | 2 |
| Total early cases | 21 | 25 |
| Citywide cases after campaign began through year-end, including early cases | 50 | 48 |

Kochs describes unvaccinated household contacts. Wilson identifies six of the eight unvaccinated cases as contacts. The other two lack a reported contact link. The two accounts overlap. Each calculation uses the numerator, window and denominator from a single column. The source differences remain unresolved.

[Wyatt’s 1983 opening](https://openalex.org/W2012143866) combines approximately 290,000 recipients with 25 cases in four weeks. Those 25 include unvaccinated people in Wilson’s account. Dividing 25 by 290,000 would mislabel all early cases as recipient cases. The often quoted 48 cases cover a much longer interval.

## Reproducing the rates

Multiply each case count by one million and divide by N. All entries below are reports per million vaccine recipients. Counts of people avoid assumptions about stock distribution or unused doses.

| Measure | Kochs | Raettig via Wilson |
| --- | ---: | ---: |
| Recipient reports | 16 / 0.290 = **55.2** | 17 / 0.280 = **60.7** |
| Contact reports per million recipients | 5 / 0.290 = 17.2 | 6 / 0.280 = 21.4 |
| Recipient plus contact reports per million recipients | 21 / 0.290 = **72.4** | 23 / 0.280 = **82.1** |

The second row describes campaign burden. A contact attack rate would require an exposed-contact denominator. The third row excludes the two remaining cases in the Wilson account. The spread between reports is a source discrepancy, not a confidence interval.

### How far does subtracting background get us?

Wilson reports a crude recipient-to-unvaccinated rate ratio of about 15. Taking it at face value and treating the unvaccinated rate as the counterfactual rate for recipients gives

$$
10^6 \frac{17}{280000} \left(1-\frac{1}{15}\right) = 56.7
$$

**This is a sensitivity calculation for excess reports.** It assumes exchangeable populations, equal surveillance, comparable follow-up and no effect of the campaign in unvaccinated people. The age distribution of vaccination undermines the first assumption. Six of eight unvaccinated cases were contacts, so indirect effects could contaminate the comparison. The quoted ratio is an input from Wilson, not an independently reconstructed age-adjusted comparison.

Kochs describes four cases before the campaign, an unusually early cluster, then a sharp decline. Among the remaining 29 reports through December he counts two recipients, 12 contacts and 15 noncontacts. The later months differ in duration, season and population immunity. Treating them as an untreated comparison period would introduce further assumptions.

### What would the paralytic rate require?

Let P be the number of early recipient reports meeting a prespecified paralytic case definition. Let V be the subset attributable to vaccine virus. For these same reported cases and window,

$$
r_{\mathrm{paralytic}} = 10^6 P/N, \qquad r_{\mathrm{VAPP}} = 10^6 V/N, \qquad 0 \le V \le P \le R.
$$

Each adjudicated recipient case contributes 3.45 per million in Kochs or 3.57 in Wilson. If every early recipient report were confirmed as paralytic and vaccine-caused, the respective rates would be 55.2 and 60.7. These are ceilings **within those reports**. Missed cases or a different onset window could change the population estimate. The aggregates supply no defensible positive lower bound for V.

## Competing explanations

Kochs questioned direct vaccine causation. Raettig, as quoted by Wilson, proposed that vaccination precipitated disease during concurrent wild-virus infection. Wilson pointed out that rare direct disease could arise in a small susceptible group. Wyatt proposed that temporary host susceptibility, possibly related to thalidomide, could explain disease associated with vaccine-like virus. His opening excerpt does not establish individual drug exposure or causation.

A temporal association, a campaign-attributable excess and paralytic disease caused by vaccine virus are distinct claims. Recovery of vaccine-like virus after vaccination alone cannot resolve them. The 1914 Berlin children’s home outbreak in Wyatt’s 1978 genotypes paper involved an entirely different population and exposure.

## Priorities for reanalysis

1. Reconcile the [original reports](bibliography.md#west-berlin-sources) against dates of administration and symptom onset. Define follow-up from each recipient’s actual vaccination date and a separate exposure window for contacts.
2. Separate nonparalytic illness, acute paralysis, residual deficits at follow-up, deaths and missing outcomes. Record clinical definitions and changes between reporting systems.
3. Link clinical outcomes to available historical laboratory classifications and competing diagnoses. Keep indeterminate cases visible. Report strict and inclusive estimates separately.
4. Recover vaccination coverage, prior immunity and background incidence by age and calendar period. Estimate excess paralytic disease separately from adjudicated vaccine-virus disease.
5. Report recipient risk per vaccinee, contact burden per vaccinee and, only where exposed contacts can be counted, risk per contact.

The immediate priority is the clinical breakdown of the 16 or 17 recipient cases. It matters more than the modest difference in campaign size.
