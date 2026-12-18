# Which conclusions survive the historical evidence?

[Overview](README.md) · [Wyatt reconstruction](wyatt-model.md) · [Human genetics](modern-human-genetics.md) · [Berlin](berlin-cox.md) · [Cross-trial analysis](cox-lederle-neurovirulence.md)

This review evaluates the [original synthesis](https://github.com/famulare/wyatt-paralytic-susceptibility-model/tree/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a) after a [separate pass through the arithmetic, definitions and sources](https://github.com/famulare/wyatt-paralytic-susceptibility-model/commit/3e341d4382e2ad6fe31009f0a8a97fc0490eb4c3). The links to specific claims preserve the earlier wording. The historical counts below come from the repository’s transcriptions unless otherwise indicated. I checked their implications without independently re-abstracting every German, American or family record.

The strongest result in the genetics analysis is that several quite different inherited liabilities can generate Wyatt’s twin pattern. Its most consequential inference is that early cases will therefore be unusually informative for gene discovery. The first result survives. The second depends on how age modifies penetrance. A simple inherited model gives the same age curve with **identical genotype frequencies among early and late cases**. It also makes a restrictive prediction about recurrence in relatives.

The strongest result in the Berlin analysis is the recovery of clinical and laboratory observations behind a politically contested campaign. They change what can be asked of the aggregate reports. The citywide causal count remains unknown. The apparent precision of the cross-trial agreement comes from treating missing links in the records as settled classifications.

## 1. The age curve can be held fixed while its genetic interpretation changes

The [genetics synthesis](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L41) treats a steep age rise, twin concordance, familial clustering, clinical illness and unusually high outbreak rates as simultaneous demands on an inheritance model. They come from different populations and measure different events.

Let $I$ denote the relevant primary infection, $P$ paralysis, $a$ age at that infection, $g$ inherited state, and $h$ prior immunity and exposure history. The target is $r_a(g,h)=\Pr(P\mid I,a,g,h)$. With complete observation during a single outbreak, the attack rate per resident is the average of the individual infection probability times this conditional risk. It also depends on which residents were still at risk. A case fraction among diagnosed illnesses conditions on a different event again.

At Chesterfield Inlet the contrast is large even before any model is fitted. Wyatt reports 2/53 at ages 0–4 and 55/222 at 5 and above. The crude ratio is 6.6. The second group pools children and adults. Both counts informed his model. St. Paul Island gives childhood rates of 2%, 8% and 22% with tentative signs included. Adults were already immune. Neither series alone measures a transition from 2% in infected infants to 25% in infected adults with a known shape between them. The two endpoints are useful calibration targets. The size and generality of the conditional age effect are empirical questions.

For any chosen marginal risk $K_a$, a standard normal liability model can set its threshold to $\Phi^{-1}(1-K_a)$. Moving the threshold from 2.054 to 0.674 SD necessarily maps 2% to 25%. The informative predictions concern the same families or genotypes at different ages. A free threshold at each age offers no independent prediction of the marginal age curve.

### An inherited counterexample

Hold history fixed and suppose age multiplies an inherited probability of progression,

$$
r_a(g)=u_a v_g,\qquad 0\le u_a,v_g\le1.
$$

For a concrete example let half the population have $v_g=0.1$ and half $v_g=0.9$. Set $u_E=0.04$ and $u_M=0.50$. Marginal paralysis risk rises from 2% to 25%. The inherited risk ratio is nine at both ages. Exactly 90% of cases belong to the higher-risk group at either age. This example stays within inherited susceptibility modified by age. The same argument works with a continuous distribution of inherited risk.

If the genotype distribution among infected individuals is stable across age, the cancellation is general,

$$
\Pr(g\mid P,I,a)=\frac{v_g\Pr(g\mid I)}{E[v_G\mid I]}.
$$

Under the [threshold scenarios](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L60), age changes which genotypes enter the case group. Under separability, age changes how many of them enter in the same proportions. Prior infection, selective survival, or changes in the genotype mix of those still susceptible can break the cancellation. A study must address those histories before interpreting an age contrast.

**A useful restriction follows immediately.** If the mature risk is 25% and the early risk 2%, then $r_E(g)=0.08r_M(g)\le0.08$ for every genotype. If relatives’ outcomes are independent conditional on their inherited states and observed histories, then even an affected identical twin cannot raise the other twin’s early risk above 8%. Using 5% and 25% instead gives a 20% ceiling. This bound needs no allele frequency or heritability estimate.

The under-8 MZ probandwise estimate reconstructed from the published counts is 47%. It would put substantial pressure on this model **if the age risks and the conditional recurrence described the same population under the same observation rule**. They do not yet meet that condition. Under-8 exposure histories differ, ascertainment is retrospective, and a shared unobserved clinical event could correlate outcomes even within genotype. A common population with marginal and conditional data would make this a sharp test.

## 2. The six concordant twin pairs cannot rank the proposed architectures

The [twin comparison](wyatt-model.md#conditional-sibling-recurrence-and-twin-concordance) has four concordant MZ pairs among 13 affected pairs and two concordant DZ pairs among 25. Under complete pair ascertainment and equal marginal risks, pairwise concordance $c$ and probandwise recurrence $q$ obey $q=2c/(1+c)$. The ratio 0.315 is a transformation of the same two counts. The six concordant pairs supply all three summaries.

As a deliberately favorable check, suppose pairs with at least one affected twin are sampled independently and completely within zygosity. For the rounded pairwise probabilities in the [model table](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L45), the probability of these counts is the product of two binomial masses, $B(4;13,c_{MZ})B(2;25,c_{DZ})$.

| Fixed scenario | MZ pairwise | DZ pairwise | Likelihood relative to largest |
| --- | ---: | ---: | ---: |
| Additive, 2% early | 26.8% | 6.4% | 0.996 |
| Additive, 5% early | 32.9% | 10.4% | 1.000 |
| A, recessive major loci | 20.8% | 5.9% | 0.706 |
| B, dominant major loci | 29.1% | 11.2% | 0.948 |
| C, dosage effects | 14.9% | 5.3% | 0.331 |

The two additive examples and B have effectively the same support on this calculation. A comes closest to the observed DZ/MZ ratio and fits the counts less well. None of these comparisons accounts for choosing the scenarios after seeing the data. The likelihoods convey resolution, without assigning posterior probabilities to model families. Deterministic complete penetrance and identical exposure predict no discordant MZ pairs and fail immediately. Allowing stochastic maturation changes that prediction and requires its own dependence model.

The calculation also exposes a sensitivity to recruitment. If each affected individual independently triggers recruitment with probability $s$, concordant pairs enter with probability $2s-s^2$ and discordant pairs with probability $s$. Even perfect reconstruction of zygosity cannot recover population recurrence from an unknown mixture of recruitment rules. The original [Herndon and Jennings study](https://pubmed.ncbi.nlm.nih.gov/13171372/) is central to interpretation.

### Consanguinity does not rescue the ranking

The additive row’s 1.00 follows from fixing the Gaussian background while increasing homozygosity only at explicitly modeled loci. Under another elementary convention, additive effects at many independent loci have variance multiplied by $1+F$ within an individual with inbreeding coefficient $F$. With the residual variance and absolute threshold fixed, total variance changes from 1 to $1+Fh^2$. The risk ratio becomes

$$
\frac{1-\Phi\left(\Phi^{-1}(1-K)/\sqrt{1+Fh^2}\right)}{K}.
$$

At $F=1/16$ and $h^2=0.8$ this gives 1.126 early and 1.021 at maturity for the 2% and 25% margins. This is a sensitivity calculation. A pedigree model would also specify background relatedness, shared ancestry and mating patterns. The structural assertion that only explicit major recessives can give an excess fails even in this elementary example.

[Malta](wyatt-model.md) supplies four consanguineous parental unions among 27 affected sibling pairs, one among 21 mixed pairs and zero among 22 control pairs. These are selected pairs, with correlated genealogies and geographic structure. The model column gives an individual risk ratio for offspring of first cousins. Even a perfect individual risk prediction would need the joint sibling distribution and pair-selection rule to predict those three counts. The 13 younger siblings born after an older sibling’s illness are particularly valuable because one simultaneous exposure cannot explain both illnesses. The missing quantity is the number of later-born siblings who traversed comparable epidemics without paralysis.

## 3. Early enrichment and discovery power are different quantities

The [cohort recommendations](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L111) combine several numerical contrasts. The Gaussian 1.90 is a ratio of conditional mean deviations from a chosen population mean. The recessive 9.1 is a ratio of case fractions with at least one homozygous locus. The 2.28 and 1.13 values compare carriers of one or two copies with noncarriers at one locus. Only the last pair refers to a specified case–control coding, and that coding puts heterozygotes in the exposed group of a recessive model.

The same model gives a revealing reversal without changing a parameter. In model A let $X$ count the homozygous loci, distributed as $\mathrm{Binomial}(3,0.06^2)$. Liability is $Z+2.8X$ with independent standard normal $Z$. Solving $\Pr(Z+2.8X>t)=K$ gives thresholds 2.24242 and 0.69977. For one prespecified locus, average the normal tail over the other two loci and compare the risks with and without homozygosity.

| Quantity in model A | Early, 2% | Mature, 25% |
| --- | ---: | ---: |
| Paralysis risk without homozygosity at the specified locus | 1.75% | 24.74% |
| Paralysis risk with homozygosity there | 71.35% | 98.23% |
| Any-copy carrier OR against noncarriers | 2.28 | 1.13 |
| Recessive OR against everyone else | 139.9 | 168.6 |
| Fraction of cases homozygous at any of the three loci | 38.3% | 4.2% |

Early sequencing would recover many more homozygotes per case in this example. The recessive odds ratio is larger among mature cases because almost no mature homozygotes remain in the noncase group. Sparse controls can make that OR very difficult to estimate. The preferred sample therefore depends on the aim, genotype frequencies, sample size, control recruitment and the test. The numerical enrichment cannot be transferred directly to an African pediatric cohort or used to rank it against a survivor biobank.

### The cohort label supplies neither onset age nor a comparable control

An older participant may have been paralyzed at two. A contemporary infant case need not have faced the same probability of primary infection or the same prior protection as an infant in an isolated historical outbreak. Using a small **population** case rate such as 0.2% as the **conditional** threshold probability makes all sources of rarity look like genetic selection. A tenfold fall in infection probability can turn a 2% conditional risk into 0.2% population incidence with no change in the case genotype distribution.

The [cohort table](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L83) describes useful possible sampling frames. The [UK Biobank field](https://biobank.ndph.ox.ac.uk/showcase/field.cgi?id=20002) counts self-reports. Its [age field](https://biobank.ndph.ox.ac.uk/showcase/field.cgi?id=20009) describes diagnosis. The [FinnGen endpoint](https://risteys.finngen.fi/endpoints/AB1_POLIOMYELITIS) includes historical codes. None of those summaries establishes the age distribution of confirmed paralytic cases. Conditioning further on post-polio syndrome selects a subset of survivors. Comparison with stable survivors estimates progression among those selected into follow-up.

The [survivor examples](modern-human-genetics.md) show a genuine route to sign reversal. With otherwise comparable noncases, survivor odds equal acute disease odds times the relative survival of cases by genotype. Absolute case fatality alone cannot determine that multiplier. The force-of-infection example similarly establishes a possible change of direction. It supplies no cohort-specific estimate of exposure by genotype, household or vaccination status. A cross-cohort sign change could reflect any combination of selection, phenotype error, different immune histories and age-specific penetrance.

### Genetic instruments do not identify the stage of disease on their own

The [MR proposals](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L95) ask about specific intermediate events. Even a valid instrument for a lifelong trait with a well-estimated association with recorded polio can act through exposure, immunity, progression, survival or recording. A propensity to have a tonsillectomy includes indications for surgery. An association with that propensity does not isolate removal of the tonsils before infection. Within-family designs can reduce population structure and parental confounding while leaving biological pleiotropy and selection intact.

A contrast with a post-vaccine birth cohort also changes age at recruitment, record systems and opportunities for diagnosis. A positive signal in such controls warrants investigation. A negative signal provides limited reassurance when exposure and case counts are very low. Similarly, an association with an immune phenotype in a different cohort may help localize a pathway, but a negative comparison has anatomical meaning only with adequate precision and a relevant developmental window. These distinctions matter before choosing which questions are ready for MR.

## 4. St. Paul Island constrains one extension of Wyatt’s argument

Wyatt’s 1978 compensation hypothesis adds an assumption to the two-allele model. Every susceptible carrier develops some illness at primary infection, and age reallocates that illness between minor and major outcomes. If so, the combined fraction among comparable infections stays fixed. A purely paralytic model never required such conservation.

The [two published series](wyatt-model.md) yield 2/4 and 22/38 for reported polio divided by combined illness. These are ratios of rounded percentages at two ages. They equal the conditional probability of the more severe endpoint only if the denominators, follow-up and case definitions align and one outcome nests inside the other. Tentative signs appear in the polio series. The middle combined rate is missing. The 143 in Wyatt’s appendix cannot safely provide a binomial denominator for these fractions.

With nested endpoints, write $P$ for paralysis and $C$ for any clinical illness. Then

$$
\Pr(P\mid I,a)=\Pr(C\mid I,a)\Pr(P\mid C,I,a).
$$

A roughly constant second factor would make the two age curves proportional. That would give the combined series little additional leverage on the shape of paralysis risk. It would challenge fixed total illness if the first factor rises. It cannot locate a biological step. An age-dependent probability of clinical illness followed by an age-invariant inherited susceptibility to paralysis fits such proportionality, as can changing mixtures of inherited risks or age-dependent recognition of mild illness. The [claim about the site of action](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/modern-human-genetics.md#L63) needs evidence on the intermediate event itself.

A nonspecific age pattern is a useful external benchmark. [Glynn and Moss, Figure 1a](https://doi.org/10.1038/s41597-020-00668-y) report deaths per notified polio case. The actual question here is paralysis per primary infection. A school-age minimum in the former can coexist with rising risk in the latter. If type-specific maternal immunity is present, an infant excess could be obscured in the first months. [Gelfand and colleagues](https://academic.oup.com/jimmunol/article-abstract/85/1/46/8096138) estimated a passive antibody half-life near 25 days. This makes the contrast from preschool to school age especially useful. A fully naive group of mothers supplies no corresponding type-specific protection.

## 5. The West Berlin signal is much better identified than its causal rate

The [aggregate reconstruction](berlin-cox.md) distinguishes recipient reports, contact reports and the excess above an unvaccinated comparison. Kochs gives 16/290,000 over 30 days from the start. Raettig via Wilson gives 17/280,000 over four weeks following vaccination. The distinction matters for a campaign spread over multiple days. The [cross-trial account](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L46) then asks how many reports were vaccine-caused paralyses. Four steps separate the observations from that number.

### Background risk and case finding

The May–June total of 34 against a historical mean of 4.43 and maximum of 13 is striking. A Poisson tail with a known, fixed mean describes a very narrow null. It omits annual epidemic variation, changes in surveillance and uncertainty in the counterfactual timing of a wild epidemic. With 14 historical years, a simple exchangeable-year rank comparison places 1960 first among 15. That gives a one-sided rank probability of 1/15 if the window was specified in advance. This check discards the size of the excess, so it illustrates model dependence without replacing the time series analysis.

Vaccinated residents and unvaccinated residents also differ in age, prior immunization, household contact and likely scrutiny. Removing known contacts from the unvaccinated numerator while leaving all residents in its denominator makes the contrast larger by design. Contact illnesses can be part of total campaign burden. The correct comparison depends on whether the question concerns recipients, household effects or the entire city.

### A selected laboratory series is being used twice

The [Marburg records](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L62) supply 13 early virus-positive vaccinated CNS cases, ten with motor signs. Nine of the ten yielded Type 1. Of these nine, five were classified as homologous, three intermediate and one heterologous. The central calculation is

$$
16\left(\frac{10}{13}\right)\left(\frac89\right)=10.94.
$$

The first factor assumes that a selected laboratory series represents all early reports. The second carries the classification fraction in nine patients over to the tenth and counts intermediate results as supportive. Within the selected 13 the observed intersection of motor signs and the specified eight results is 8/13. The tenth patient needs a separate rule. These nested observations provide no independent validation of transport to the citywide series. Finding vaccine-like virus after vaccination also leaves competing explanations for the neurological illness.

The [Hamburg additions and contacts](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L82) illustrate the linkage problem. No. 468 may overlap a Marburg patient. No. 406 is described as meningitis. The proposed seven to eight strict cases need a unique-person crosswalk, a common window and an explicit rule for persistent deficit. Three contact onsets cluster around days 27–32, two have only May–September dates and two fall around days 48–49. They cannot all be assigned to one first-month total. A case count per million vaccinees gives the burden of contact reports on that scale. It cannot recover risk per exposed contact.

### Antibody gaps describe a population under assumptions

The [serology table](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L112) gives Marburg groups of 28 young children without prior Salk vaccination, 19 young children with two doses and 14 older children or adolescents without Salk vaccination. A separate institutional sample includes 119 children. The campaign model includes 20,361 children aged 8–9 without Salk vaccination, 56,087 Salk recipients across ages 1–20 and 39,000 adults. The age interpolation, extension of the young two-dose sample to older children, and assumed adult gap of 25–55% all matter. A reproducible central estimate needs the weight and assigned probability for every stratum.

The 200,670 extrapolated recipients missing antibody to at least one type are a proxy population. A person lacking only one antibody can have protection against the type implicated in their illness. Dividing all eleven imputed cases by this denominator assumes that they arose in that subset. The 37.9 per million total recipients and 54.8 per million with an estimated gap answer different questions. The latter introduces a further assumption about case membership even if the denominator were known perfectly.

### Dade County cannot validate the Berlin estimate at the claimed precision

The [Dade series](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L157) gives five recipient cases with residual motor deficits. Berlin includes transient motor signs. Two Dade recipients had mixed findings, one had a single reported type and two were pending in the cited material. The count of five is useful for a clinical comparison. Allocating those five among etiological categories requires additional observations or assumptions. The 75,200 denominator applies 20% to 376,000 recipients aged 1–39. The larger total of 414,118 includes a different age range.

Even granting both case counts, both antibody-gap denominators and a common endpoint, the data are weakly informative about equality. With independent Poisson counts, condition on their sum of 16 and take an exact binomial interval for the Berlin share, $p$. The rate ratio is $\frac{p}{1-p}\frac{75{,}200}{200{,}670}$.

| Conditional comparison | Result |
| --- | ---: |
| Berlin, 11/200,670 | 54.8 per million |
| Dade, 5/75,200 | 66.5 per million |
| Berlin / Dade | 0.82 |
| Exact conditional 95% interval | 0.26–3.03 |
| Pooled rate under a common-rate assumption | 58.0 per million |

The interval permits substantial differences in both directions before any imputation uncertainty. The quoted Fisher $p=0.78$ supplies no equivalence margin. Moving from crude reports to the two standardized rates changes both case selection and the denominator. The narrowing of the gap cannot be credited entirely to prior immunity.

The [logarithmic midpoint](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L171) compounds the difficulty. The reference rates use doses, estimated recipients with an antibody gap and inferred infections. Their age distributions, immunity and outcome definitions differ. A geometric mean of two reference rates follows from assuming equal log distances. No independent model predicts those distances. Numerical proximity supplies no independent validation of case assignment, a biological mechanism or a quantitative scale shared across studies. The historical safety signal stands without that interpretation.

### What survives the thalidomide argument

The [Wyatt reconstruction](https://github.com/famulare/wyatt-paralytic-susceptibility-model/blob/41a10183d305d12b31f29f3dd7ce3ab90a51ab6a/cox-lederle-neurovirulence.md#L149) has an unusually clean internal comparison. Hold the six younger and twelve older reports fixed. Wyatt’s genetically adjusted denominators give a rate ratio of 6.43. With his reconstructed nonimmune denominators the ratio is 1.01. The proposed age match depends on putting the age gradient into the divisor. The second comparison still allows a wide range of age effects, with a conditional interval of 0.31–2.91 by the same calculation as above. These 18 youth reports also cover a different case set from the first-month citywide counts. The arithmetic removes independent support for a childhood peak. Individual drug effects remain unidentified.

## What remains open

Three decisions turn on observations that the present synthesis cannot supply.

1. **Do inherited effects change with age?** The most useful evidence would put marginal risks and recurrence at different ages in the same enumerated population. The alternative of proportional penetrance is restrictive enough to test.
2. **Which cases are informative for human genetics?** The answer depends on the validated onset distribution and the intended genetic contrast. A small review of phenotype and control definitions would be more informative now than ranking the cohorts by assumed enrichment.
3. **How much Berlin paralysis can be attributed to vaccination?** A crosswalk linking timing, clinical outcome and laboratory ascertainment could narrow the range. If linkage fails, the durable result is a set of reporting rates, a description of the selected clinical series and transparent scenarios.

These decisions are separable. A common age pattern across infections would leave the family evidence worth investigating. A failure to reconstruct a unique Berlin rate would leave the critique of Wyatt’s denominator intact.
