# Joint Inheritance Models Across Age at Primary Infection

[Overview](../README.md) · [Review and numerical checks](../review.md) · [Family records](family-segregation.md)

Because a marginal age curve alone cannot distinguish age-dependent expression of inherited susceptibility from a shared age multiplier acting on stable inherited risks, comparing familial recurrence across ages provides the critical discriminator. This proposal evaluates three inheritance frameworks matched to the same marginal risks, using the relationship between early and mature recurrence among relatives as the primary test quantity.

## Target recurrence ratio

For two relatives of a specified relationship, let $K_a$ be the marginal risk of paralysis given primary infection at age $a$ and let $J_{ab}$ be the joint probability that both relatives develop paralysis when infected at ages $a$ and $b$ in a common population with comparable immunity histories. Their relative familial risk is

$$
R_{ab} = \frac{J_{ab}}{K_a K_b} = \frac{\Pr(P_2 \mid P_1, a, b)}{K_b}.
$$

Under exchangeable sampling, the early-to-mature and mature-to-early conditional recurrence probabilities divide the same joint probability $J_{EM}$ by different margins and therefore represent a single mixed-age observation; any empirical table whose two directions imply inconsistent joint probabilities requires reconciliation before fitting.

## Three competing inherited models

Under **proportional penetrance** ($r_a(g) = u_a v_g$), if the joint genotype distribution among comparably infected relatives is stable across age and outcomes are conditionally independent given genotypes and histories, then $R_{ab} = E[v_{G_1} v_{G_2}] / E[v_G]^2$ remains constant across early–early, early–mature, and mature–mature pairs of the same relationship (while differing between monozygotic twins and siblings), and $K_E / K_M$ strictly bounds every early penetrance and early recurrence probability.

Under **Wyatt’s deterministic locus** at $p = \sqrt{0.02}$, early cases are homozygotes and mature cases carry at least one allele, so the [segregation calculation](../wyatt-model.md#conditional-sibling-recurrence-and-twin-concordance) predicts a steep decline in relative familial risk with age:

| Full siblings | Risk in the second sibling given the first is affected | Second sibling’s marginal risk | Relative risk ($R_{ab}$) |
| --- | ---: | ---: | ---: |
| Early, early | 32.57% | 2.00% | 16.29 |
| Early, mature | 81.57% | 26.28% | 3.10 |
| Mature, early | 6.21% | 2.00% | 3.10 |
| Mature, mature | 61.74% | 26.28% | 2.35 |

Under **inherited liability with an age-shifting threshold**, age thresholds are fitted to the same margins: for an additive Gaussian model, the bivariate upper tail determines $J_{ab}$ once the liability correlation is fixed from one prespecified same-age stratum, allowing out-of-sample prediction of the mixed-age and opposite same-age cells; the [major-locus hybrid models](../modern-human-genetics.md) are evaluated identically by averaging the corresponding Gaussian tails over relatives’ joint genotypes under the same observation process (reporting separately what is lost whenever a fitted margin departs from Wyatt’s rigid $2p - p^2$ constraint).

## Recovering sampling rules and exposure histories

Direct extraction of [Herndon and Jennings (1951)](https://pubmed.ncbi.nlm.nih.gov/13171372/) is now complete, supplying verified complete double ascertainment ($C_2 = 7, C_1 = 0$, alongside correlated-reporting and twin-deficit caveats), exact exposure ages across all 47 twin pairs and 155/101 non-twin siblings, Wyatt’s 1-pair `< 8.0`-year exclusion error (retaining Family 39 at 8.34 years, so strict `< 8.0` years is `4/13` vs. `2/24`), and Family 5 triplet non-independence. Empirically, concordance inside Herndon and Jennings does not decline with age (concordant MZ mean 5.82 yr > discordant 3.64 yr; `0/15` DZ under age 4 vs. `2/24` under age 8), **exposed non-twin siblings (`7/101 = 6.93%`) match DZ co-twins (`2/33 = 6.06%`, $P = 1.00$)**, parents were `0/87` affected, and parental consanguinity was `0/44`. Direct audit of sole-author Peart (1949) likewise shows that Chesterfield Inlet’s Table III lacks ages, sexes, and biological parent–child links (while rejecting Wyatt’s deterministic upper tail in favor of independent ZTB across the 14 affected families), leaving Adamson et al. (1949, *Can. Med. Assoc. J.* 61:339–348) and Malta unaffected-sibling denominators in the [family inventory](family-segregation.md) as the remaining historical leads for mixed-age segregation. Because paralysis onset in one twin does not prove infection in the co-twin, twins primarily inform same-age dependence whereas age-spaced siblings with documented immunity histories supply the mixed-age contrast.

For a fully observed pair, the four joint outcome probabilities are $J_{ab}$, $K_a - J_{ab}$, $K_b - J_{ab}$, and $1 - K_a - K_b + J_{ab}$, conditioned once on the documented recruitment rule (with full pedigree likelihoods or cluster-robust variance for larger families). Marginal and affected-family information should remain separated, partially observed infections should be integrated over documented timing and immunity histories with sensitivity checks for shared exposure, and models should not attempt to estimate an unconstrained age effect, unknown exposure, shared residual dependence, and multiple genetic variance components simultaneously from six concordant pairs.

## Decision criteria

The first test asks whether a constant $R_{ab}$ and the proportional-penetrance early recurrence bound are compatible with the data; a clear departure identifies a failure of proportional penetrance or its conditional-independence and sampling assumptions, which should be checked against documented exposure differences and shared timing before attributing it to age-dependent genetic expression. Competing threshold and hybrid architectures should then be judged on withheld families or an independent population rather than on matching one within-age twin ratio. Where only marginal age curves from one population and twin concordance from another survive, the deliverable is a prediction table with missing cells marked explicitly, establishing a feasibility baseline for seeking a joint sample.
