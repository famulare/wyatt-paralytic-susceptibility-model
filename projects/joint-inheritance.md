# Does age change which inherited risks are expressed?

[Overview](../README.md) · [Review and numerical checks](../review.md) · [Family records](family-segregation.md)

The marginal age curve alone cannot distinguish a change in the expression of inherited susceptibility from a common age effect acting on stable inherited risks. Recurrence in relatives can. The proposal is to compare three inheritance models at the **same marginal risks**, using the relationship between early and mature cases as the main outcome.

## The observable quantity

For two relatives of a specified relationship, let $K_a$ be the marginal risk at primary infection at age $a$. Let $J_{ab}$ be the probability both relatives develop paralysis when infected at ages $a$ and $b$. Estimate both in a common population with comparable histories. Define

$$
R_{ab}=\frac{J_{ab}}{K_a K_b}
      =\frac{\Pr(P_2\mid P_1,a,b)}{K_b}.
$$

This is the relative risk for the second relative given an affected first relative. Under exchangeable sampling the early-to-mature and mature-to-early recurrence probabilities divide one joint probability by different margins. They supply one mixed-age observation. A table whose two directions imply different joint probabilities needs reconciliation before fitting.

## Three inherited explanations

**Proportional penetrance.** Let $r_a(g)=u_a v_g$. Assume the joint distribution of inherited states among comparably infected relatives is stable across ages and outcomes are conditionally independent given their states and histories. Then $R_{ab}=E[v_{G_1}v_{G_2}]/E[v_G]^2$. The same value applies to early–early, early–mature and mature–mature pairs of the same relationship. Its magnitude can differ between siblings and identical twins. The ratio $K_E/K_M$ also bounds every early penetrance and hence every early recurrence probability under these assumptions.

**Wyatt’s deterministic locus.** With $p=\sqrt{0.02}$, early cases are homozygotes and mature cases carry at least one copy. The [segregation calculation](../wyatt-model.md#conditional-sibling-recurrence-and-twin-concordance) gives a large decline in relative familial risk with age.

| Full siblings | Risk in the second sibling given the first is affected | Second sibling’s marginal risk | Relative risk |
| --- | ---: | ---: | ---: |
| Early, early | 32.57% | 2.00% | 16.29 |
| Early, mature | 81.57% | 26.28% | 3.10 |
| Mature, early | 6.21% | 2.00% | 3.10 |
| Mature, mature | 61.74% | 26.28% | 2.35 |

**An inherited liability with a changing threshold.** Fit age thresholds to the same margins. For an additive Gaussian model the bivariate upper tail determines $J_{ab}$ once the correlation is known. Fix that correlation from a prespecified same-age stratum, then predict the mixed-age and other same-age cells. Test the [major-locus examples](../modern-human-genetics.md) by averaging the corresponding tails over relatives’ joint genotypes. Give every model the same observation process. The literal Wyatt model also constrains the margins. Report separately what is lost when a fitted margin departs from that constraint.

## The study has to recover the sampling rule

Start with [Herndon and Jennings (1951)](https://pubmed.ncbi.nlm.nih.gov/13171372/) and the [family inventory](family-segregation.md). Recover the age at exposure of both affected and unaffected relatives, the evidence for infection or prior protection, how the family entered the series, and the exclusions leading to the under-8 subset. Age at first paralysis in one twin cannot establish infection of the other. Twins mainly inform same-age dependence. Age-spaced siblings with documented immunity histories supply the mixed-age comparison.

For a fully observed pair the four outcome probabilities are $J_{ab}$, $K_a-J_{ab}$, $K_b-J_{ab}$ and $1-K_a-K_b+J_{ab}$. Condition once on the actual family recruitment rule. Larger pedigrees require a family likelihood or uncertainty estimates accounting for repeated relatives. Keep distinct the information supplied by the marginal sample and the affected-family sample. If infections are only partially observed, integrate over their documented timing and immunity histories and report sensitivity to shared exposure. Do not estimate an unconstrained age effect, unknown exposure, shared residual dependence and several genetic variance components from six concordant pairs.

## Decision

First ask whether a constant $R_{ab}$ and the early recurrence bound are compatible with the observations. A robust departure identifies a failure of proportional penetrance or its conditional independence and sampling assumptions. Check documented differences in prior exposure and shared timing before attributing it to age-dependent genetic expression. Then compare predictions for withheld families or a second population. Matching an observed within-age twin ratio is insufficient reason to prefer a hybrid architecture.

If only marginal ages from one population and concordance from another survive, return the prediction table with the missing cells marked. The present data then provide a feasibility result and a reason to seek a joint sample.
