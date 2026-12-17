# Wyatt’s two-allele model of paralytic polio

[Overview](README.md) · [Bibliography](bibliography.md) · [West Berlin](berlin-cox.md)

A child who meets poliovirus early might acquire immunity before becoming capable of paralysis. The same person, first infected a decade later, might have a much worse outcome. That is the insight connecting forty years of H. V. Wyatt’s writing. His boldest move was to assign the timing of that change to the number of copies of a single allele.

> **Verdict.** Revisit the epidemiology. Keep the single locus as a restrictive hypothesis that can fail. Neither the allele frequency nor the 26% plateau is established.

## Three claims with different levels of support

| Claim | What the evidence supports |
| --- | --- |
| Age modifies the clinical outcome | Several outbreaks show a striking rise in reported paralysis with age within a community. The size of that rise per primary infection is uncertain. |
| Risk runs in families | Twins, repeated attacks in different siblings across epidemics and relatedness in Malta make persistent family differences worth investigating. Shared conditions can also persist. |
| One allele explains both | The two endpoints helped generate the hypothesis. The pedigree tests often condition on the wrong set of families. The 1978 extension adds a distinct, more vulnerable prediction. |

This reconstruction evaluates the eleven papers in the [Wyatt bibliography](bibliography.md) on their own terms. The calculations below distinguish what Wyatt reported from new consequences of his assumptions. The primary outbreak reports have yet to be independently abstracted.

## How 2% became 26%

Wyatt found two age patterns that appeared incompatible until he separated inherited susceptibility, its expression and acquired immunity.

Earlier pedigrees suggested recessive inheritance in young children. In a West Virginia kindred, 29 cases clustered in related families and the childhood rate was about 18%. Yet in the 1948 Chesterfield Inlet epidemic, only 2 of 53 young children were paralysed while 55 of 222 older people were. If the whole community was unusually susceptible, why were so many children spared?

### His solution was age-dependent dominance

Let p be the frequency of the + allele and q = 1 − p. In a randomly mating population at Hardy–Weinberg equilibrium, the three genotype fractions are fixed once p is known. Wyatt assumes a sufficiently virulent infection in a previously nonimmune host, with no unusual modifying factors.

| Genotype | Frequency at p = √0.02 | Proposed course under ordinary conditions |
| --- | --- | --- |
| ++ | p² = 2.00% | Susceptibility develops early, essentially complete by age 2–3. |
| +− | 2pq = 24.28% | Later onset, with full expression around age 10. |
| −− | q² = 73.72% | Protected from paralysis, still able to become infected and immune. |

The ideal early risk is $Y = p^2$. The mature risk is $A = p^2 + 2pq = 2\sqrt{Y} - Y$. If Y = 1.9%, A = 25.67%. Rounding Y to 2% gives 26.28%. This is a real constraint. No second parameter is needed for the mature endpoint once those assumptions are accepted.

### Which observation came first?

**1974, The Lancet.** Wyatt starts from Chesterfield’s roughly 25% older rate, assigns it to heterozygotes and recovers about 2% homozygotes. Solving 2pq = 0.25 on the low-frequency branch gives p² = 2.14%. He already knows the New York figure. He dates the idea to NIH in 1971.

**1975, Part I.** He now starts from the 1916 New York peak and compares the sum of both susceptible classes to Chesterfield. Part I describes the comparison as over 10. Part II tabulates 5+, which includes much of the proposed transition. If the observed 55/222 represents all carriers, it implies p² = 1.76%.

> **Consequence.** The numerical agreement is a compact description of observations already in hand. Reading only the 1975 argument makes it look much more predictive than the publication history allows.

_Sources • The immunity gap (1974), p. 784. Part I, pp. 35–40 and Figs. 1–3. Part II, pp. 23, 30–31. Genotypes (1978), pp. 37–38. We use the 1916 and 1948 outbreak dates in Parts I–II. The 1974 text gives different years._

## What does an epidemic denominator mean?

Wyatt wants the fraction who would be paralysed if everyone in a group were nonimmune and experienced an adequate exposure. Most records give cases divided by residents.

For one age and outbreak, write the observed attack rate as R = s × i × r × d, where s is the nonimmune fraction, i is the infection probability given nonimmunity, r is the paralysis risk given that infection, and d is detection given paralysis. This shorthand assumes accurate classification and protection of immunes. Virus and exposure characteristics can enter r. Each factor may vary with age.

### The New York assumption does most of the work

Wyatt reasons that earlier epidemics may have immunised older children while leaving two-year-olds largely untouched. That makes them a plausible group to study. It does not establish how many were infected in 1916. Take the 1.9% rate literally, assume the early phenotype is complete and write e = s × i × d.

| Illustrative e | Early risk 1.9% / e | Inferred p | Implied mature risk |
| --- | --- | --- | --- |
| 100% | 1.90% | 13.8% | 25.7% |
| 80% | 2.38% | 15.4% | 28.4% |
| 50% | 3.80% | 19.5% | 35.2% |

Sensitivity calculation only. These are alternative assumptions about the same New York observation, not estimates of exposure. The mature column assumes full expression and ideal exposure there.

### He knew the problem and tried to correct it

**Middletown, 1952.** Eight cases yield 0.57% of children aged 1–4. With type 1 antibody in 21/86 sampled children, Wyatt divides by about one quarter to get 2.3%. **Ketchikan, 1952.** Five cases in an estimated 775 children give 0.65%. Dividing by the 32% seropositive yields 2.0%.

Those adjustments answer the right question if measured seropositivity identifies infections in that epidemic. The footnotes do not establish that identity. Earlier immunity, timing of sampling and representativeness matter. A positive antibody measurement can indicate prior protection or a new infection, with opposite implications for the denominator.

### There is also selection on the outcome

Part II favours outbreaks thought to have reached nearly everyone. In institutions, Wyatt explicitly treats enough illness to merit a report as evidence that many were nonimmune. High attack rates thereby help select observations used to estimate the high end of risk. A low rate can be explained by missed exposure, while a high one invites a special population or modifier.

_Sources • Part I, p. 38. Part II, pp. 23–24, Appendix 1 and notes 7, 8, 18, 19 and 22, pp. 30–31. Genotypes, p. 38. Symbols and sensitivity calculations are new. The original articles behind the outbreak summaries have not been reabstracted._

## Which outbreaks put the model at risk?

The strongest comparisons preserve an age contrast within one outbreak. The weakest treat almost any intermediate rate as a successful prediction.

| Population | What Wyatt reports | Interpretation |
| --- | --- | --- |
| Chesterfield Inlet, 1948 | 0–4 years, 2/53 = 3.8% · 5+ years, 55/222 = 24.8% | A 6.6-fold contrast. Illustrative 95% intervals are 1.0–12.8% and 19.6–30.9%. The younger group gives little precision. Both informed the model. |
| Greenland, 1932 and 1953 | 4% vs 25% in 1932 · 2% vs 20% in 1953 | Important geographic recurrence. For 1932 he turns a description of very few infant cases into two of 55 and estimates the age structure. |
| St Paul Island, 1954 | 2%, 8%, 22% at ages 0–4, 5–9, 10–14 | Best three-band illustration of the proposed shape. The definition includes tentative signs. No specific slope was fixed for the middle band. |
| Connecticut, 1972 | 9/38 = 23.7%, ages 12–17, unvaccinated team members | Potentially later than the idea. The 95% interval is 13–39%. The subgroup is already known in 1974. In 2000 Wyatt describes it as unvaccinated pupils. |
| Other institutions | 5/31 older Scouts, 48/489 across three schools, about 25/352 nurses | A wide range, about 7–16%. Differences in immunity, ages and classification make these weak tests of a common plateau. |

### The inconvenient high rates carry more information

A low observed rate can always be attenuated by incomplete infection. An unexpectedly high rate is harder to reconcile with a ceiling. Wyatt flags **17% in 65 infants** in four Israeli settlements and **6% at ages 0–4** in Huskerville. In the latter, ten of twelve cases were in different families. He explicitly leaves these observations unresolved.

On three Marshall Islands atolls he reports 22.5% at ages 1–4, versus 7.3% elsewhere. He proposes unusually frequent ++ children. But holding p = 0.141 fixed, even maximal inbreeding gives an expected ++ frequency of only p² + Fpq ≤ p = 14.1%. Reaching 22.5% in expectation needs some additional change, such as a different local allele frequency or earlier expression in heterozygotes.

> That last calculation concerns the expectation, not a hard limit on a small sample. The age band also includes four-year-olds. It shows what follows if, as Wyatt suggests here, the high rate is attributed entirely to homozygotes.

_Sources • Part II, pp. 25–31, Tables 2 and 6, Appendix 1 notes 2–4 and 18. The immunity gap, p. 784. Ending polio immunisation, pp. 781–782. Wilson intervals are simple binomial descriptions, ignoring family clustering and selection._

## How selecting families changes the answer

Wyatt made a serious attempt to derive household patterns from Mendelian transmission. The difficulty is specifying exactly how a family got into the sample.

Part II’s Table 1 starts with random parental matings. Roughly 7% of couples can have a ++ child and 45% can have a child with at least one +. Dividing 2% by 7% and 26% by 45% gives his 29% and 58%. These describe offspring of genetically eligible couples. A family observed because a child was paralysed has passed additional filters.

### A thought experiment with exactly two children

At independent risk r, the expected affected fraction in a two-child family selected for at least one case is r / [1 − (1 − r)²] = 1 / (2 − r). At 2% risk that is already 50.5%. With three children it is 34.0%. Neither calculation uses a family effect. The higher the fraction contributed by the index case, the less the raw percentage can tell us.

| Wyatt’s comparison | What it actually tests |
| --- | --- |
| Chesterfield, 57 observed vs 59–60 predicted cases | The 55 older cases helped set the rate. Table 8 also compares 30 expected affected families with a range of 18–29. Six adult-only singletons match at least six observed under an assumed family composition. |
| Nebraska, 10/41 families with all children affected vs 22.5% expected | Wyatt uses the sizes of observed case families but weights parental types largely as if simply eligible. The chance of ascertainment varies by mating and family size. The reported 54% of children affected uses the same families. |
| New York, 1916, 4.3% of case families with multiple cases vs 3.95% | Appendix 2 uses observed age rates and British birth spacing. A modeled 13.6% is multiplied by 29%. This is a rough calibration comparing two cases with two or more. |
| New York, 1950–53, 32% vs 41% by age | Table 3 counts initial cases, including nonparalytic illness. The cleaner subsequent paralysis figures are 8/1,061 versus 18/1,253. The ratio is 1.91, approximate 95% interval 0.83–4.36. |

### The useful comparison

Measure the outcome in the other sibling after specifying the index child, ages, exposure and immune history. Include unaffected siblings.

> **Why the fit cannot identify a gene.** Two independent, noninherited binary traits with probability p give the same endpoints if both are needed early and either suffices later. The Mendelian claim adds predictions across generations.

_Sources • Part II, pp. 23–29, Tables 1, 3, 4 and 8, Appendix 2, pp. 31–32. Calculations here assume fixed family size for illustration. The rate-ratio interval uses the log approximation without adjustment for household clustering._

## What the model actually predicts for siblings

In the limiting case Wyatt had in mind, the age of the first affected child changes what we can infer about both parents. That is a much stronger test than the pooled attack rate.

Assume random mating, p = √0.02, and two fully exposed, nonimmune siblings. Define “early” as the interval when only ++ expresses paralysis, and “mature” as the interval when all carriers do. Select a designated affected child, then ask about the other sibling.

| Affected index | Other sibling early | Other sibling mature |
| --- | --- | --- |
| Early, therefore ++ | 32.6% | 81.6% |
| Mature, therefore ++ or +− | 6.2% | 61.7% |
| Population baseline | 2.0% | 26.3% |

**Derivation.** With a ++ index, each parent transmitted +. The other parental allele is + with probability p, so the chance of transmitting + again is (1 + p)/2. Square it for an early sibling. For a mature sibling, exclude the chance both parents transmit −, giving 1 − (q/2)². Reverse the mixed-age comparison by Bayes’ rule. For two mature siblings, the chance both are −− is [q(1 + q)/2]², so recurrence is {1 − 2q² + [q(1 + q)/2]²} / (1 − q²).

> **The particularly sharp prediction.** A paralysed ++ child implies two carrier parents. In a completely exposed and previously nonimmune family, both mature parents should be paralysed. A mature paralysed child requires at least one such parent. Prior immunity can break the clinical prediction. That makes the exposure history essential.

### The twin near-miss is more interesting than it looks

Wyatt reports 36% concordance in identical twins and 6% in fraternal twins. To reduce an age imbalance he excludes one identical and eight fraternal pairs. Under age eight, 4/13 versus 2/25 pairs are concordant (two-sided Fisher p = 0.154). He compares the ratio, 0.26, to 0.29.

If affected pairs were completely ascertained, counting each affected twin as a possible proband gives 8/17 versus 4/27. Their ratio, 0.315, is close to the early prediction of 0.326 if expression and exposure losses act comparably. That is a real compatibility check. Only six pairs are concordant, the age cut is retrospective, and some heterozygotes might already express risk.

Even as p approaches zero, early sibling recurrence approaches 25%. This comparison has little power to pick out p = 0.141 from other recessive models. Pairwise and probandwise concordance are different statistics.

_Sources • Part II, pp. 25–26 and Table 5 on p. 28. The recurrence matrix and reinterpretation of twin concordance are new calculations. They are conditional genetic predictions, not estimates of risk in ordinary households._

## Does total clinical illness stay constant?

**This is a separate hypothesis introduced in the 1978 minor-illness paper.** The 1975 model describes age-specific susceptibility to paralysis. It leaves the probability of minor illness unspecified. Even the progression through severity thresholds in Part I, Fig. 3, does not require every carrier to have symptoms on infection.

Write $G = 1-q^2$ for the carrier fraction and $f(a)$ for the fraction of carriers expressing paralytic susceptibility at age $a$. Condition on the same primary infection and exposure assumptions throughout. Let $P$ denote paralysis and $M$ a mutually exclusive minor illness. In a simplified two-outcome representation, other clinical grades must first be assigned consistently or reported separately.

| Hypothesis | Paralysis | Minor illness | Total clinical illness |
| --- | --- | --- | --- |
| Core susceptibility model | $G f(a)$ | Unspecified | Unspecified |
| 1978 extension, exact limit | $G f(a)$ | $G[1-f(a)]$ | $G$ |
| Alternative with constant paralytic fraction $k$ | $G f(a)$ | $G f(a)(1-k)/k$ | $G f(a)/k$ |

The extension treats unexpressed carriers as people who develop minor illness and assumes negligible illness among noncarriers. The alternative lets the probability of illness rise with age while keeping its severity distribution roughly fixed. It preserves exactly the same marginal paralysis curve. It cannot also confine all illness to carriers at full penetrance if $k<1$.

### St Paul Island, 1954

| Age | Part II polio series (1975) | Combined illness (1978) | Ratio of published rates |
| --- | ---: | ---: | ---: |
| 0–4 | 2% | 4% | 50% |
| 5–9 | 8% | Unreported here | — |
| 10–14 | 22% | 38% | 58% |
| 0–14 | — | 25.5% | — |

The adult population was already immune. The comparison ends in adolescence and cannot establish the adult endpoint. Part II, Appendix 1, note 2 includes tentative signs. The ratios above would estimate the fraction paralysed among symptomatic infections only if both reports cover the same denominators, the numerator is truly paralytic and the clinical groups are nested. The original case tables are needed to check those conditions. A severity fraction among cases also does not by itself establish a temporal progression from minor illness to paralysis.

The combined rate rises 9.5-fold while the polio series rises 11-fold. Their similar slopes suggest examining the transition from infection to clinical illness. Shared age variation in infection probability could also produce parallel population rates. The pooled 25.5% obscures the age gradient that matters for the 1978 extension. Incomplete infection could depress the young rate but cannot alone raise an expected 26% to 38%. Sampling and classification remain open questions. **This discrepancy does not test the original model in isolation.**

There is support elsewhere. Wyatt reports similar age-specific totals in several selected family series. His population comparisons mix minor illness alone (65/244 and 182/686) with combined illness (10/52 and 48/180). Only the latter directly test the sum.

### The family comparison has a second selection problem

Table 3 selects two-child families with at least one carrier, giving about 71% carriers. Table 4 instead collects families with a polio case, reporting 908/1,433 children ill (63.4%). Under independence a designated paralytic index plus one sibling with 26% illness risk already gives 63%. Under Wyatt’s early ++ index assumption the sibling has an 81.6% carrier chance, giving 90.8% ill including the index. The heterogeneous actual families fit neither simple design.

**A better clue.** In Table 4, note b, removing 28 index cases from 42/54 leaves 14/26 susceptible household contacts ill, including two paralytic cases. That warrants attention even without the index. The contacts are selected, and the study does not separate genes from household exposure.

_Sources • Abortive poliomyelitis, pp. 29–35, Tables 1–5, especially p. 35 for St Paul. Part II, Appendix 1, note 2. The 1978 Table 4 row counts sum to 495 paralytic plus 378 minor plus 35 unspecified, consistent with 908 despite the printed subtotal of 485._

## The children born after the epidemic

Wyatt’s best contribution to the genetic question may be the records he assembled, decades after his initial hypothesis.

In 1982–87 Wyatt traced 1,072 Maltese cases from 1909–1964 and baptism-matched controls to great-grandparents using hospital, parish and civil records. He traced over 4,500 births and 16,000 marriages. His sample included 70 sibling pairs.

| Pair in the sample | Pairs | Links to other polio cases | Consanguineous parents |
| --- | --- | --- | --- |
| Two cases | 27 | 33 | 4 |
| One case and one control | 21 | 8 | 1 |
| Two controls | 22 | 16 | 0 |

Fourteen affected pairs had paralysis in different epidemics. In **13 pairs the younger sibling was born five months to eleven years after the older child’s paralysis**. One family had moved before the later birth. This is hard evidence against a single shared acute exposure as a universal explanation for familial cases. The excess recurrence risk remains unknown.

### What does the control comparison tell us?

Wyatt notes more than twice as many links to other cases, 33 versus 16. There were also more pairs in the first group. The ratio per pair is (33/27)/(16/22) = **1.68**. Pairs with any listed connection number 16/27 versus 12/22. The contrast is partly about how many links accumulate within connected pedigrees. These relatives need not be independent observations.

Parental consanguinity in 4/27 versus 0/22 points in the proposed direction. A simple two-sided Fisher test gives p = 0.117 before accounting for related families, matching or village. Five of nine affected pairs in the 1942–43 epidemic came from small Gozo. Geography affects kinship and can also affect the timing and intensity of infection.

### The denominator to look for

Start with all later-born siblings of a case and of a matched control who were alive, resident and age-eligible at the next epidemic. Ask whether excess disease persists across households and epidemic years, with parish, cohort and sibship size held comparable. Most Maltese cases were under four, so this mainly tests early familial risk. The mature heterozygote phase needs another population.

> Wyatt says the hospital records were later destroyed. He arranged for his notes, cards and printouts to go to the University of Malta’s Melitensis Collection, with ethics permission for access. The paper does not establish that the deposit was completed or that unaffected siblings are enumerated.

_Source • Maltese with genetic susceptibility to poliomyelitis (2015), pp. 29–32, Tables 1–3. Counts are pairs in the traced sample, not denominators for population recurrence. The per-pair ratio and Fisher calculation are descriptive checks._

## Why the model kept acquiring exceptions

An inherited liability that persists for life creates a problem. Why do so few paralysed people appear again after infection with a different serotype?

Part II raises this objection itself. With stable susceptibility, cases should be enriched for people at risk of a second attack. But a joint probability of two attacks is different from the risk of a second attack among survivors of the first. Neither is identified by reports of recurrent cases without the number of survivors exposed to a second type.

### From an age curve to a physiological hypothesis

Part I interprets the dip in case fatality in middle childhood as dilution. A small group of early susceptible children has progressed to severe disease. A larger group is just entering susceptibility and initially has milder disease. The fatality rate rises again as the latter group matures. At age 20 he illustrates this with 70% and 15% fatality in the two groups. The weighted average among cases would be about 19%, but the group-specific inputs are assumed.

In 1976 Wyatt proposes a growing population of lymphocytes sensitised to a motor-neuron antigen. In his account, infection and neuronal injury expose that antigen, and the immune response amplifies damage. Different thresholds produce nonparalytic illness, paralysis and death. A first paralytic attack might also leave blocking antibody that moderates a subsequent attack across types.

He draws on pathology, the timing and severity of cases after the Kolmer and Cutter incidents, human second attacks and animal observations. In his human series he contrasts about 5% fatality on repeat attacks with an age expectation near 16%. Survival of the first episode, diagnosis and the reporting of repeat episodes are all selective. No measurements in these papers establish the proposed immune mediator or its link to the allele.

### Two exceptions illustrate the cost of flexibility

**Fetal and neonatal disease.** Wyatt contrasts evidence of fetal infection without typical lesions with reports suggesting illness in nearly 40% of infants whose mothers were ill at delivery. He flags underreporting of unaffected infants. He invokes developmental differences and a special route at birth. This is a different exposure setting from the childhood calibration.

**Berlin, 1914.** Five of 22 children aged 1–3 with congenital syphilis and repeated injections reportedly developed paralysis. Wyatt interprets 23% as unusually early expression of both carrier classes. This can fit the observation, but it consumes the observation as the reason to move the threshold. This episode predates the West Berlin vaccine campaign by 46 years.

> A continuous liability with an age-dependent threshold can also reproduce the marginal curve. The immune mechanism and the single locus require separate tests.

_Sources • Part I, pp. 38–39, Figs. 2–3. Part II, p. 26. Auto-allergic disease (1976), pp. 262–267. Fetus and newborn, pp. 33–37, Table 4. Genotypes, pp. 37–41. Mechanisms on this page are Wyatt’s historical proposals._

## What Wyatt learned from vaccine cases

One of his best methodological instincts was to ask which people were actually at risk. His own reconstructed denominators show why that is difficult.

In 1978 Wyatt challenges a US figure of 0.08 vaccine cases per million doses distributed. Stock distributed, doses received, people vaccinated, nonimmune recipients and infected contacts answer different questions. A per-dose program measure can be useful even when it is a poor measure of individual biological susceptibility.

| Historical comparison | Wyatt’s arithmetic | Main limitation |
| --- | --- | --- |
| Children under five, US, 1966–73 | 16 recipients, 10 contacts and probably seven immunodeficient children. About 70% of 28 million births vaccinated. He reports 1.6 per million. | The numerator mixes recipients and contacts. The denominator estimates vaccinated children. His alternative summary gives 1.3 per million excluding immunodeficiency. |
| Parents, around age 20–40 | 20 contact cases. He infers roughly two million nonimmune parents from family structure and 90% immunity. He reports 10.2 per million. | The number infected through their children is unknown. Adult contacts are compared with a mixture of directly vaccinated and indirectly exposed children. |
| Age ratio | 10.2 / 1.6 = 6.4 or 10.2 / 1.3 = 7.8, versus roughly 13 for his wild-virus model. | To recover 13 with the 1.3 rate and 20 adult cases takes about 1.18 million at-risk parents. This is a fitted denominator. |

He suggests that vaccine-associated cases fall in rare subgroups of the people genetically susceptible to wild virus. He allows another locus, immunodeficiency or physical modifiers. In the genotypes paper he explicitly says he cannot calculate risk in immunodeficient vaccinees without an exposure denominator. The oft-repeated 8/154 concerns wild-virus-era disease over a broad age range.

### How the argument travelled

**Algeria, 1989.** He correctly asks how age, missed cases and vaccine delivery shape surveillance. But 93% of cases under age two cannot establish 95% immunity by two. Infection pressure, age-specific paralysis risk and ascertainment also enter the age distribution. Kadi’s reply discusses immunisation gaps and the interpretation of the local records.

**Eradication, 2000 and 2015.** He worries that cohorts growing up without infection or vaccination could face unusually high consequences of reintroduction. His distinction between protection from paralysis and continued intestinal infection, and his warning about missed clinical cases, stand separately from his assumed genetic ceiling.

_Sources • Benefits and risks, pp. 469–472, especially p. 470. Genotypes, pp. 38–41 (its US summary uses 1965–73). Algeria letter and reply, pp. 143–144. Ending polio immunisation, pp. 781–783. Malta, pp. 31–32. These are historical comparisons._

## What would change the verdict?

The first priority is the family structure at Chesterfield Inlet. It can ask a question the marginal age curve cannot answer.

**First, test segregation.** In Peart’s Table III, look for actual parent–child links, ages, unaffected household members and prior exposure. For the two young cases, could both parents meet the model’s requirement? If records are incomplete, keep them unknown. A family-size histogram cannot answer this question.

**Second, test age compensation.** In Eklund and Larson’s St Paul report recover age-specific infection denominators, clinical grades and minor-illness definitions. Keep tentative cases separate. Compare a fixed carrier pool against a smooth age effect with shared family risk. Reserve whole epidemics for testing, with inclusion based on exposure evidence independent of case frequency.

**Third, test persistence.** Malta is the best lead for recurrence across epidemics. A comparison of later-born siblings, unrelated co-residents and relatives living apart would distinguish persistence, co-exposure and degree of relatedness better than another fit to the 2% and 26% endpoints.

See the [bibliography](bibliography.md) for primary-source leads and the [separate West Berlin reconstruction](berlin-cox.md) for the historical Cox–Lederle campaign.
