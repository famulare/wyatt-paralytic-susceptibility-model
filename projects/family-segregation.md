# Family Segregation and Recurrence Tests at Chesterfield Inlet and in Malta

[Overview](../README.md) · [Original reconstruction](../wyatt-model.md) · [Joint inheritance models](joint-inheritance.md)

The sharpest prediction of Wyatt’s deterministic two-allele model concerns the biological parents of a young paralyzed child: if only homozygotes express paralysis early, both parents must carry the susceptibility allele, so both mature parents should themselves be paralyzed whenever they are previously nonimmune, infected, and fully penetrant. Because this segregation prediction holds regardless of allele frequency, it tests the genetic mechanism far more directly than the marginal attack rates used to calibrate the model.

## Parent–child segregation at Chesterfield Inlet

[Peart and Rhodes (1949)](https://pubmed.ncbi.nlm.nih.gov/15391988/) reported the 1948–49 Chesterfield Inlet outbreak from which Wyatt drew 2 cases among 53 children aged 0–4 and 55 cases among 222 residents aged 5 and older. The first step is to verify whether Table III allows either young case to be linked unambiguously to biological parents, recognizing that a household head or adult co-resident need not be a biological parent.

For each eligible household, the reconstruction should record the roster, ages during the outbreak, biological relationships, presence during transmission, prior residence or immunity, evidence of infection, clinical grade, and observation completeness directly as documented in the source, treating missing parents as uninformative and parents with established prior immunity as ineligible to contradict the clinical prediction. The primary output is the count of eligible parents, observed paralyses, and unresolved histories: a single clearly infected, previously nonimmune, unaffected mature parent of a qualifying early case would contradict the fully penetrant model, whereas two affected parental pairs would require checking how frequently that outcome arises by chance given household ages and adult attack rates before drawing positive support. Where parentage or immunity cannot be resolved, that ambiguity should be reported before relaxing penetrance.

## Ascertainment-conditioned whole-household tests

Wherever zero-case households can also be reconstructed, full-household likelihoods avoid ascertainment distortion. For an outcome configuration $Y$ and household structure $H$ in a study restricted to households with at least one case, the ascertained distribution is

$$
\Pr(Y \mid H, \text{ascertained}) = \frac{\Pr(Y \mid H)}{1 - \Pr(\text{no cases} \mid H)}
$$

for configurations containing at least one case, averaging over parental genotypes in both numerator and denominator so that family-size and mating-type selection are handled properly (or replacing the inclusion rule with documented referral probabilities where recruitment operated through named probands). Comparing observed counts of affected parents and siblings at fixed family size and age composition—leaving out the calibrated marginal total—provides an unconfounded test of household clustering.

## Longitudinal sibling recurrence in Malta

In Malta, Wyatt documented 13 affected younger siblings born between five months and eleven years after an older sibling’s paralysis, ruling out a single shared acute exposure for those pairs. Converting that chronology into a recurrence risk requires enumerating all younger siblings born after an index episode who entered subsequent observable epidemics alongside comparison families matched on place and calendar time.

Following the [2015 paper and archival lead](../bibliography.md), the first step is to determine the availability, ethics-access requirements, and completeness of Wyatt’s arranged deposit in the University of Malta’s Melitensis Collection—specifically whether unaffected births, residence histories, and follow-up times survive. Using de-identified family counts, entry should be defined at birth or arrival and exit at emigration, death, loss to follow-up, or the end of the epidemic era, keeping undocumented prior immunity explicit, matching comparison children on birth spacing, village, and calendar risk, and estimating contrasts between relatives raised apart and unrelated co-residents only where those strata exist. If the archive enumerates affected pairs alone, the chronology should be preserved as evidence against a single shared acute episode while reserving recurrence estimation for a dataset with an enumerated denominator, feeding only denominator-complete families into [joint-inheritance.md](joint-inheritance.md).
