# Age Dependence of Illness Frequency and Severity on St. Paul Island

[Overview](../README.md) · [Interpretation of the published rates](../review.md) · [Age comparison](age-benchmark.md)

Wyatt’s 1978 minor-illness extension proposes that susceptible carriers become clinically ill at every age, with minor illness substituting for paralysis in young children, whereas his 1975 two-allele model specified only paralytic susceptibility and allowed younger carriers to escape clinical illness altogether. Because those two claims generate opposite predictions for combined clinical illness across childhood, re-abstracting St. Paul Island provides a direct test of the 1978 extension.

## The empirical discrepancy

Wyatt’s 1975 series reports polio at 2%, 8%, and 22% across ages 0–4, 5–9, and 10–14, while his 1978 paper reports combined illness at 4% (0–4), 38% (10–14), and 25.5% overall (0–14), with adults already immune. The apparent compensation seen in the pooled 25.5% figure disappears once stratified by age, and the 50% (2/4) and 58% (22/38) ratios of published rates would point toward a stable probability of paralysis given clinical illness if every polio case nested inside the combined series on a common age-specific denominator. Evaluating that alternative requires checking the original records, since Wyatt’s summaries include tentative signs and omit the 5–9 combined rate.

## Primary table extraction

Starting from [Eklund and Larson (1956)](https://pubmed.ncbi.nlm.nih.gov/13302201/), each published percentage and the entry of 143 in Wyatt’s appendix should be traced to its exact numerator, denominator, date, and case definition, documenting who was present, examined, bled, previously immune, newly infected, and followed through recovery, as well as how non-weakness illness was ascertained and whether prodromal minor illness preceding paralysis could be double-counted.

For each age band, mutually exclusive final clinical grades should be reconstructed alongside the original categories—separating asymptomatic infection, minor illness alone, nonparalytic neurological illness, tentative motor findings, definite paralysis, and unknown outcomes—retaining finer infant and preschool strata where available and distinguishing absent measurements from negative results. The pooled 25.5% should serve as a validation check on reconstructed band weights rather than being used to impute the missing 5–9 rate.

## Nested multinomial comparison

For comparable primary infections, let $c_a$ denote the probability of any clinical illness and $q_a$ the probability of paralysis given clinical illness, yielding mutually exclusive multinomial probabilities $1 - c_a$, $c_a(1 - q_a)$, and $c_a q_a$. Tentative signs should first be kept unresolved and then evaluated under both endpoint assignments, incorporating serological sampling variance where infection denominators are sampled or carrying explicit band-specific infection fractions where only resident counts exist.

Three nested restrictions should be compared against an unrestricted age table: Wyatt’s literal compensation model fixing $c_a$ near 26% across ages, a weaker conserved-illness model estimating one common $c$ while allowing $q_a$ to vary, and a proportional model allowing $c_a$ to rise while estimating a common $q$. Alongside formal contrasts and uncertainty intervals, the analysis should quantify how many missed mild cases per band would be required to reconcile the data with conserved clinical illness.

## Decision criteria

A rise in combined illness across comparable infections that persists under plausible ascertainment assumptions weighs directly against Wyatt’s 1978 compensation model. Within that rising-illness regime, a tightly bounded constant $q$ would show that the combined and paralytic curves largely replicate one another, whereas a changing $q$ would identify additional age dependence in clinical severity (noting that neither result alone localizes a genetic effect). If the two historical series cannot be nested cleanly, publishing the crosswalk and separate rates avoids over-interpreting two rounded ratios, while the adult plateau remains outside the scope of this outbreak.
