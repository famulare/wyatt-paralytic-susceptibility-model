# Critical Review of the Family and West Berlin Inferences

[Overview](README.md) · [Wyatt reconstruction](wyatt-model.md) · [Human genetics](modern-human-genetics.md) · [Berlin](berlin-cox.md) · [Cross-trial analysis](cox-lederle-neurovirulence.md)

This review evaluates the [original synthesis](https://github.com/famulare/wyatt-paralytic-susceptibility-model/tree/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a) following a [separate pass through the arithmetic, definitions, and sources](https://github.com/famulare/wyatt-paralytic-susceptibility-model/commit/3e341d4382e2ad6fe31009f0a8a97fc0490eb4c3), with permalinks preserving the earlier wording. Historical counts below follow the repository’s transcriptions unless otherwise noted and test their inferential consequences without independently re-abstracting every German, American, or family record.

In the genetics analysis, the finding that several distinct inherited liability architectures can generate Wyatt’s twin pattern survives scrutiny, whereas the broader inference that early-onset cases are universally enriched for genetic susceptibility depends on how age modifies penetrance: a simple multiplicative model reproduces the same marginal age curve with identical genotype frequencies among early and late cases, while imposing a sharp upper bound on early recurrence in relatives. In the West Berlin analysis, recovering the primary Hamburg and Marburg clinical and laboratory observations transforms what can be asked of the aggregate reports and—together with molecular, primate, viremia, and Dade County data—supports an intermediate neurovirulence regime, even though the exact citywide causal count remains uncertain and the apparent precision of the Berlin–Dade rate comparison relies on treating unlinked records as settled classifications.

## 1. Holding the marginal age curve fixed while changing its genetic interpretation

The [genetics synthesis](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L41) treats a steep age rise, twin concordance, familial clustering, clinical illness, and unusually high outbreak rates as simultaneous constraints on an inheritance model, although those observations come from different populations and measure distinct events.

Let $I$ denote the relevant primary infection, $P$ paralysis, $a$ age at that infection, $g$ inherited state, and $h$ prior immunity and exposure history, with target $r_a(g,h) = \Pr(P \mid I, a, g, h)$. Under complete observation during a single outbreak, the resident attack rate averages the product of individual infection probability and this conditional risk across those still susceptible, whereas a case fraction among diagnosed illnesses conditions on a different event altogether.

At Chesterfield Inlet the contrast is substantial before any model is fitted—Wyatt reports 2/53 at ages 0–4 and 55/222 at ages 5 and above, a crude ratio of 6.6—yet the older group pools children and adults and both counts informed his original model. On St. Paul Island, childhood rates are 2%, 8%, and 22% with tentative signs included, while adults were already immune. Neither series alone measures a transition from 2% in infected infants to 25% in infected adults with a known intermediate shape; the two endpoints serve as useful calibration targets while the magnitude and generality of the conditional age effect remain empirical questions.

For any chosen marginal risk $K_a$, a standard normal liability model can simply set its threshold to $\Phi^{-1}(1 - K_a)$, so shifting the threshold from 2.054 to 0.674 SD automatically maps 2% to 25%. A free threshold at each age therefore offers no independent prediction of the marginal age curve; the informative predictions concern the same families or genotypes observed at different ages.

### An inherited counterexample

Holding history fixed, suppose age multiplies an inherited probability of progression,

$$
r_a(g) = u_a v_g, \qquad 0 \le u_a, v_g \le 1.
$$

For a concrete example, let half the population have $v_g = 0.1$ and half have $v_g = 0.9$, with $u_E = 0.04$ and $u_M = 0.50$. Marginal paralysis risk then rises from 2% to 25% with an inherited risk ratio of nine at both ages, and exactly 90% of cases belong to the higher-risk group at either age. The same cancellation holds for any continuous distribution of inherited risk whenever the genotype distribution among infected individuals is stable across age:

$$
\Pr(g \mid P, I, a) = \frac{v_g \Pr(g \mid I)}{E[v_G \mid I]}.
$$

Whereas age changes which genotypes enter the case group under the [threshold scenarios](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L60), under separable multiplicative penetrance age changes only how many cases occur in the same genotypic proportions (unless prior infection, selective survival, or shifts in the susceptible pool break the cancellation).

A sharp restriction follows immediately: if mature risk is 25% and early risk is 2%, then $r_E(g) = 0.08\,r_M(g) \le 0.08$ for every genotype. Assuming relatives’ outcomes are independent conditional on their inherited states and observed histories, even an affected identical twin cannot raise the co-twin’s early risk above 8% (or above 20% using 5% and 25% margins), a bound requiring no allele frequency or heritability estimate. Biologically, that 8% early-penetrance ceiling also excludes known high-penetrance pediatric Mendelian defects (*BTK*, *TLR3*, *IFIH1*, *ATG7*) from acting under a pure proportional-penetrance rule, making separability a sharp statistical null rather than a universal biological model. The under-8 MZ probandwise estimate reconstructed from the published counts is 47%, which would put heavy pressure on proportional penetrance if the marginal age risks and conditional twin recurrence described the same population under the same observation rule; direct primary audit of Herndon and Jennings (1951) confirms complete double ascertainment ($C_2 = 7, C_1 = 0$), yielding exact probandwise MZ 95% CIs of 22.6–78.7% (all ages, 52.6%) and 16.7–76.1% (under 8, 47.1%)—well above the 8% ceiling—while simultaneously documenting correlated within-family reporting caveats (4 of 7 concordant co-twins had transient weakness without residua), a confinement-versus-individual twin-rate deficit (`62/3,890 = 1.594%` vs. ~1.96–2.30% expected twin individuals), and four out-of-window orthopedic-era cases (excluding them still leaves `4/12` MZ vs. `2/31` DZ, $P = 0.042$), underscoring the value of measuring marginal and conditional risks in a common population.

## 2. Limited resolution of the six concordant twin pairs

The [twin comparison](wyatt-model.md#conditional-sibling-recurrence-and-twin-concordance) comprises four concordant MZ pairs among 13 affected pairs and two concordant DZ pairs among 25. Under complete pair ascertainment and equal marginal risks, pairwise concordance $c$ and probandwise recurrence $q$ satisfy $q = 2c/(1 + c)$, so the ratio 0.315 is a direct transformation of the same six concordant pairs.

As a favorable check assuming affected pairs are sampled independently and completely within zygosity, the probability of observing four of 13 MZ and two of 25 DZ concordant pairs under the rounded pairwise probabilities in the [model table](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L45) is the binomial product $B(4; 13, c_{\mathrm{MZ}}) B(2; 25, c_{\mathrm{DZ}})$:

| Fixed scenario | MZ pairwise | DZ pairwise | Likelihood relative to largest |
| --- | ---: | ---: | ---: |
| Additive, 2% early | 26.8% | 6.4% | 0.996 |
| Additive, 5% early | 32.9% | 10.4% | 1.000 |
| A, recessive major loci | 20.8% | 5.9% | 0.706 |
| B, dominant major loci | 29.1% | 11.2% | 0.948 |
| C, dosage effects | 14.9% | 5.3% | 0.331 |

The two additive examples and dominant Model B receive virtually identical support, while recessive Model A matches the observed DZ/MZ ratio most closely yet fits the raw counts slightly less well (and none of these comparisons accounts for selecting scenarios after viewing the data). Deterministic complete penetrance with identical exposure predicts zero discordant MZ pairs and fails immediately, whereas invoking stochastic maturation requires its own dependence model. Subsequent primary examination of [Herndon and Jennings (1951)](https://pubmed.ncbi.nlm.nih.gov/13171372/) verified complete double ascertainment across 4,213 North Carolina report cards (1940–1948; 3,890 classified; $C_2 = 7, C_1 = 0$), exposed non-independence of Family 5’s two-ovum triplets (counted as two DZ pairs), and caught a 1-pair cutoff error in Wyatt’s Table 5 (retaining Family 39 at age 8.34 years, so strict `< 8.0` years is `4/13` vs. `2/24`); refitting the binomial product to strict `< 8.0` years (`4/13` vs. `2/24`, relative likelihoods 0.954, 1.000, 0.672, 0.957, 0.313) or the full series (`5/14` vs. `2/33`, relative likelihoods 1.000, 0.869, 0.574, 0.678, 0.203) preserves the same limited resolution across threshold models.

### Consanguinity and additive variance scaling

The 1.00 consanguinity ratio in the additive row reflects holding the Gaussian background fixed while altering homozygosity only at explicitly modeled loci. Under an alternative elementary convention where additive effects across many independent loci scale in variance by $1 + F$ in an individual with inbreeding coefficient $F$ (holding residual variance and the absolute threshold fixed), total liability variance changes from 1 to $1 + F h^2$, yielding a risk ratio of

$$
\frac{1 - \Phi\!\left(\Phi^{-1}(1 - K)/\sqrt{1 + F h^2}\right)}{K}.
$$

At $F = 1/16$ and $h^2 = 0.8$, this sensitivity calculation gives 1.126 at the 2% early margin and 1.021 at the 25% mature margin, showing that even pure additive polygenicity can produce a modest early consanguinity excess without explicit major recessives (while a full pedigree model would also specify background relatedness, shared ancestry, and mating patterns). In [Malta](wyatt-model.md), the observed four consanguineous parental unions among 27 affected sibling pairs, one among 21 mixed pairs, and zero among 22 control pairs come from selected pairs with correlated genealogies and geographic structure, so predicting them requires the joint sibling distribution and pair-selection rule rather than an individual first-cousin risk ratio alone (and contrasts with zero parental consanguinity across 44 known-ancestry families, $R \le 0.0078$, in Herndon and Jennings 1951). The 13 younger siblings born after an older sibling’s illness remain particularly informative because they exclude a single shared acute exposure, leaving the count of unaffected later-born siblings traversing comparable epidemics as the key missing denominator.

## 3. Distinguishing early enrichment from discovery power

The [cohort recommendations](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L111) combine distinct numerical contrasts: the Gaussian 1.90 is a ratio of conditional mean liability deviations, the recessive 9.1 is a ratio of case fractions carrying at least one homozygous locus, and the 2.28 versus 1.13 contrast compares any-copy carriers (one or two copies) against noncarriers at a single recessive locus.

Within Model A itself, holding all parameters fixed reveals a sharp divergence between sequencing yield and single-locus recessive odds ratios. Let $X \sim \mathrm{Binomial}(3, 0.06^2)$ count homozygous loci, with liability $Z + 2.8 X$ for independent standard normal $Z$. Solving $\Pr(Z + 2.8 X > t) = K$ yields thresholds 2.24242 (2%) and 0.69977 (25%); averaging the normal tail over the remaining two loci compares risks with and without homozygosity at one prespecified locus:

| Quantity in Model A | Early, 2% | Mature, 25% |
| --- | ---: | ---: |
| Paralysis risk without homozygosity at the specified locus | 1.75% | 24.74% |
| Paralysis risk with homozygosity there | 71.35% | 98.23% |
| Any-copy carrier OR against noncarriers | 2.28 | 1.13 |
| Recessive OR against everyone else (fully exposed controls) | 139.9 | 168.6 |
| Fraction of cases homozygous at any of the three loci | 38.3% | 4.2% |

Early-onset sequencing recovers roughly nine times more homozygotes per case in this example, whereas under 100%-exposed noncase controls the single-locus recessive OR is slightly larger among mature cases because almost no mature homozygotes remain unaffected. Two practical consequences follow: sparse control cells make that mature OR difficult to estimate, and in low-exposure survivor biobanks such as UK Biobank, unexposed controls refill the control homozygote cell and collapse the observed mature OR sharply (mirroring *TYK2* P1104A in tuberculosis), whereas early pediatric cases retain their ~9-fold sequencing yield per case. Selecting a cohort therefore depends on the discovery aim, genotype frequencies, sample size, control exposure, and statistical test rather than a single enrichment ratio.

### Cohort labels, onset age, and comparable controls

An older biobank participant may have been paralyzed at age two, whereas a contemporary infant case need not share the infection probability or prior protection of an infant in an isolated historical outbreak. Substituting a low population case rate such as 0.2% for the conditional threshold probability treats all sources of rarity as genetic selection, even though a tenfold drop in infection probability reduces a 2% conditional risk to 0.2% population incidence without altering the case genotype distribution.

The [cohort table](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L83) identifies plausible sampling frames, yet neither [UK Biobank Field 20002](https://biobank.ndph.ox.ac.uk/showcase/field.cgi?id=20002) (self-reports), [Field 20009](https://biobank.ndph.ox.ac.uk/showcase/field.cgi?id=20009) (age at diagnosis), nor the [FinnGen poliomyelitis endpoint](https://risteys.finngen.fi/endpoints/AB1_POLIOMYELITIS) directly establishes the onset-age distribution of confirmed paralytic cases, and conditioning further on post-polio syndrome selects a subset of survivors eligible for follow-up. Likewise, while the [survivor examples](modern-human-genetics.md) demonstrate a genuine route to sign reversal—under comparable control selection, survivor odds equal acute odds multiplied by the case survival ratio across genotypes—absolute case fatality alone does not fix that multiplier, and the force-of-infection curve shows a possible sign change without supplying cohort-specific exposure estimates by genotype, household, or vaccination status.

### Limits of genetic instruments for localizing disease stage

Even a valid genetic instrument for a lifelong trait that shows a well-estimated association with recorded polio in the [MR proposals](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L95) can act through exposure, immunity, progression, survival, or clinical recording. Genetic propensity to undergo tonsillectomy, for example, reflects surgical indications as well as the procedure itself and does not isolate tonsil removal prior to poliovirus encounter; similarly, within-family designs mitigate population structure and parental confounding while leaving biological pleiotropy and survivor selection intact. Comparing pre- and post-vaccine birth cohorts simultaneously shifts recruitment age, record systems, and diagnostic opportunity—making positive signals in post-vaccine controls diagnostic while limiting reassurance from negative signals when case counts are tiny—and cross-cohort immune comparisons localize pathways only with adequate precision in a relevant developmental window.

## 4. Constraints from St. Paul Island on Wyatt’s 1978 extension

Wyatt’s 1978 compensation hypothesis adds a strong assumption beyond his 1975 two-allele model by requiring every susceptible carrier to develop clinical illness upon primary infection, with age merely reallocating cases from minor illness to paralysis so that combined illness remains fixed. The [two published St. Paul Island series](wyatt-model.md) yield ratios of 2/4 and 22/38 (50% and 58%) from rounded percentages at two ages; interpreting those ratios as conditional paralysis probabilities given clinical illness requires aligned denominators, follow-up, and nested definitions, whereas the polio series includes tentative signs, the 5–9 combined rate is missing, and the entry of 143 in Wyatt’s appendix cannot safely supply a binomial denominator.

Under nested endpoints—with $P$ for paralysis and $C$ for any clinical illness—

$$
\Pr(P \mid I, a) = \Pr(C \mid I, a)\,\Pr(P \mid C, I, a).
$$

A roughly constant second factor makes both age curves proportional and challenges fixed total illness when the first factor rises, yet it cannot by itself localize a single biological step, because an age-dependent probability of clinical illness followed by an age-invariant inherited susceptibility to paralysis, shifting mixtures of inherited risks, or age-dependent recognition of mild illness can all produce proportionality. Localizing the [site of action](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L63) therefore requires direct evidence on the intermediate event.

A nonspecific cross-pathogen age curve provides a useful external benchmark, provided the endpoint matches: [Glynn and Moss, Figure 1a](https://doi.org/10.1038/s41597-020-00668-y) plot deaths per notified polio case rather than paralysis per primary infection, and a school-age minimum in case fatality can coexist with rising paralysis per infection. Where mothers carry type-specific immunity, passive antibody—whose half-life [Gelfand et al. (1960)](https://academic.oup.com/jimmunol/article-abstract/85/1/46/8096138) estimated near 25 days—can obscure infant risk during the first months of life, making the preschool-to-school-age contrast particularly informative while wholly naive maternal cohorts supply no corresponding type-specific protection.

## 5. Identification of the West Berlin signal versus its causal rate

The [aggregate reconstruction](berlin-cox.md) separates recipient reports, contact reports, and unvaccinated comparisons across Kochs (16/290,000 over 30 days from campaign start) and Raettig via Wilson (17/280,000 over four weeks following individual vaccination)—a distinction that matters in a multi-day campaign—while the [cross-trial account](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L46) evaluates how many reports represent vaccine-caused paralysis. Four methodological gaps separate the raw counts from a single precise citywide VAPP rate.

### Background risk and case finding

The May–June 1960 total of 34 cases against a 14-year mean of 4.43 (maximum 13) is a striking anomaly, though a fixed-mean Poisson tail omits interannual epidemic variability, surveillance changes, and counterfactual epidemic timing; a simple exchangeable-year rank test places 1960 first of 15 (one-sided rank probability 1/15 for a prespecified window), illustrating model dependence while discarding effect size. Vaccinated and unvaccinated residents also differed in age, prior Salk immunization, household contact, and clinical scrutiny, and removing known contacts from the unvaccinated numerator while retaining all residents in the denominator inflates the contrast by design; the appropriate comparison depends on whether the target is recipient risk, household burden, or total citywide impact.

### Extrapolating from the Marburg and Hamburg laboratory series

The [Marburg records](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L62) report 13 early virus-positive vaccinated CNS cases, 10 with motor signs and 9 yielding Type 1 (5 homologous, 3 intermediate, and 1 heterologous), producing the central imputation

$$
16 \left(\frac{10}{13}\right) \left(\frac{8}{9}\right) = 10.94.
$$

Applying those two fractions sequentially assumes that Marburg’s laboratory series represents all early citywide reports, extends the 8/9 classification to the tenth paretic patient, and counts intermediate Gard results as supportive (whereas the observed intersection within the 13 cases is 8/13). At the same time, Marburg’s 13 early cases already account for roughly four-fifths of Kochs’s 16 or Raettig’s 17 citywide early reports, placing a tight pigeonhole bound on transport error even before a full person-level crosswalk. The [Hamburg additions and contacts](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L82) underscore the remaining linkage work: No. 468 may overlap a Marburg patient, No. 406 is described as meningitis, the strict count of 7–8 cases requires a unique-person crosswalk with a common persistence rule, and contact onsets span days 27–32, May–September, and days 48–49 rather than a single first-month window (with contact counts per million vaccinees measuring burden rather than attack rate per exposed contact). Subsequent direct examination of Raettig (1962, p. 147) resolved the 16-versus-17 recipient discrepancy—identifying the 17th Week 24 case as the excluded day-35 varicella-encephalitis toddler matching Marburg Table 4 Row 7 and aligning both citywide tallies on 16 early recipients across days 4–23—and Wiesener, Lennartz, and Enders-Ruckle (1961, p. 1087) directly bounded West Berlin’s 3–4-month residual-deficit endpoint (11 of 15 pediatric vaccinated cases had zero residual deficits by early September 1960, bounding residual cases at ≤4–6 or ~20–30/M antibody-gap recipients and confirming that Berlin’s 54.8/M central scenario pools transient pareses with residual deficits), while CDC PSR Nos. 207 and 209 constrain Dade County’s pending J.A./M.G. isolates; only the unindexed Kochs (1961) report remains unexamined.

### Assumptions behind the extrapolated antibody-gap denominators

The [serology table](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L112) combines Marburg samples of 28 unimmunized young children, 19 young children with two Salk doses, and 14 unimmunized older children or adolescents alongside 119 institutional children, extrapolating across 20,361 unimmunized 8–9-year-olds, 56,087 Salk recipients aged 1–20, and 39,000 adults (with assumed adult gaps of 25–55%). Age interpolation, extending the 19-child Salk sample to older youth, and the adult gap assumptions all influence the resulting 200,670 proxy denominator, and dividing all 11 imputed cases by recipients lacking antibody to *at least one* type assumes every case arose in that subset even though a single gap does not guarantee susceptibility to the implicated serotype. Consequently, 37.9 per million total recipients and 54.8 per million estimated gap recipients answer distinct questions.

### Uncertainty in the Berlin–Dade comparison and the logarithmic midpoint

The [Dade County series](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L157) counts five recipient cases with residual motor deficits (two with mixed Type 1+3 findings, one with Type 3, and two pending), whereas Berlin includes transient motor signs, and Dade’s 75,200 denominator applies 20% to 376,000 recipients aged 1–39 (rather than all 414,118 vaccinees). Even granting both counts, both denominators, and a common endpoint, conditioning independent Poisson counts on their sum of 16 gives an exact binomial interval for the Berlin share $p$ and rate ratio $\frac{p}{1 - p}\frac{75{,}200}{200{,}670}$:

| Conditional comparison | Result |
| --- | ---: |
| Berlin, 11/200,670 | 54.8 per million |
| Dade, 5/75,200 | 66.5 per million |
| Berlin / Dade | 0.82 |
| Exact conditional 95% interval | 0.26–3.03 |
| Pooled rate under a common-rate assumption | 58.0 per million |

The 0.26–3.03 interval permits substantial differences in either direction before adding imputation or serology uncertainty, so Fisher $p = 0.78$ establishes no equivalence margin, and because both case definitions and denominators shift between crude and standardized comparisons, the narrowed gap cannot be credited solely to prior immunity. Similarly, leaning on proximity to the [logarithmic midpoint](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L171) overstates precision because the reference rates mix doses, estimated antibody-gap recipients, and inferred wild infections across different ages and endpoints, and no mechanistic model predicts equal log-distances. Crucially, however, the broader biological conclusion does not depend on Berlin–Dade rate equality or any geometric midpoint: the intermediate order-of-magnitude neurovirulence regime (~1.5–2 orders of magnitude above Sabin 1 and ~2 orders below wild PV1) and the Type 1 recipient versus Type 3 contact dissociation rest on convergent molecular (`AJ430385` wild Mahoney A480), primate intramuscular, human viremia, Dade residual spinal, and Berlin Wecker/Gard serodifferentiation evidence (including three pure Type 3 severe or fatal contacts with zero Type 1 antibody).

### What survives in the Wyatt (1983) thalidomide audit

The [Wyatt reconstruction](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L149) yields a clean internal test: holding the six younger and twelve older youth reports fixed, Wyatt’s genetically adjusted denominators give a rate ratio of 6.43, whereas his own reconstructed nonimmune denominators give 1.01 (exact conditional 95% CI 0.31–2.91). Although those 18 youth reports differ from the first-month citywide counts and the interval still allows modest age variation, the arithmetic removes independent support for Wyatt’s proposed childhood thalidomide peak while leaving individual drug exposures unidentified.

## Open empirical decisions

Three separable decisions turn on primary observations beyond the current synthesis:

1. **Whether inherited effects change with age:** Measuring marginal risks and familial recurrence across ages within the same enumerated population directly tests the restrictive proportional-penetrance null.
2. **Which cases are most informative for human genetics:** Answering this depends on validated onset-age distributions, clinical paralysis confirmation, and the intended genetic contrast, making a targeted phenotype and control audit more informative than ranking cohorts by assumed enrichment.
3. **How much West Berlin paralysis is attributable to vaccination:** A person-level crosswalk linking timing, clinical persistence, and laboratory serodifferentiation across Kochs (1961), Raettig (1962), Hamburg, and Marburg can narrow the range; even if complete linkage proves impossible, the citywide reporting rates, selected clinical series, and convergent laboratory evidence remain durable results.
