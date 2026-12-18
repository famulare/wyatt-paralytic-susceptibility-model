# Which polio cases would be most informative for human genetics?

[Overview](../README.md) · [Genetics synthesis](../modern-human-genetics.md) · [Review](../review.md)

An early-onset case series could offer a high yield of rare inherited susceptibility. A large survivor cohort might provide a better comparison for a particular recessive effect. The choice depends on the outcome, the age of first infection and the controls. The first decision is whether confirmed cases at different onset ages can be compared within any one sampling frame.

## Define the outcomes before comparing cohorts

The primary outcome is documented acute paralytic poliomyelitis following a relevant infection. A study of historical survivors can directly estimate association with a recorded history of paralysis **and survival to recruitment**. Inference about acute paralysis also needs assumptions about infection and survival. Progression to post-polio syndrome is a separate outcome among survivors eligible for follow-up. A self-reported history of polio without documented weakness remains a broader phenotype.

Use the [UK Biobank coding dictionary](https://biobank.ndph.ox.ac.uk/showcase/coding.cgi?id=6) to identify [Field 20002](https://biobank.ndph.ox.ac.uk/showcase/field.cgi?id=20002) value 1526. Deduplicate assessments and match [Field 20009](https://biobank.ndph.ox.ac.uk/showcase/field.cgi?id=20009) by instance and array position. Compare diagnosis age with any independent evidence on onset. Audit [FinnGen poliomyelitis](https://risteys.finngen.fi/endpoints/AB1_POLIOMYELITIS) and [postpolio](https://risteys.finngen.fi/endpoints/G6_POSTPOLIO) separately, including overlap and the codes supplying each endpoint. For other cohorts establish that the cases, comparison groups and required variables are available before assigning an expected yield.

The initial deliverable is a table of unique people by clinical certainty, age at onset, birth period, recruitment age, setting, prior vaccination, follow-up and evidence of exposure. Include unknown values. Produce only aggregate counts consistent with the cohort’s access agreement. The scientific question is whether onset age varies independently enough of place, selection and calendar era for a within-cohort comparison.

## Separate two discovery aims

For sequencing, the outcome of interest is the expected number of qualifying genotypes among a fixed number of confirmed cases. For association testing, the outcome is the expected information in the genotype counts among cases and eligible controls. In [model A](../review.md) the fraction of cases homozygous at any major locus falls from 38.3% to 4.2% with age while the single-locus recessive OR increases from about 140 to 169. Those two results coexist because a mature homozygote very rarely remains a control. The example supplies a stress test for the study design. Its numerical effects are hypothetical.

Compare the expected genotype counts and attainable uncertainty under proportional penetrance, additive liability and one recessive hybrid. Use the same measured case counts and ranges of onset error, prior immunity and selection in each model. Compare a prespecified recessive contrast, a dosage test and a burden across loci separately. Count testing burden and sparse-cell failures. For the age interaction estimate genotype effects within onset strata against controls with comparable exposure opportunities. An early-versus-late case comparison alone also reflects any genotype difference in who remained uninfected into the later interval.

## Identify what survival can change

For genotype $g$, write observed survivor case probability as a sum over ages of the probability of first relevant infection at that age times conditional paralysis risk times survival, participation and ascertainment given paralysis. A separate observation probability applies to controls. Estimate which factors have evidence and vary the remainder. In the special case of equal control selection, a case survival ratio below the reciprocal of the acute OR reverses its sign. Report how strong that selection would have to be for each candidate finding.

A comparison within one cohort across onset ages comes first. Replication in another exposure era comes second. A post-vaccine birth cohort can reveal some recording and demographic artifacts. It cannot reproduce the earlier opportunity for infection. Mendelian randomization becomes worth considering only for a specified trait and time window with a credible account of how the instrument relates to exposure, progression and survival.

## Decision

Favor early-case sequencing if the expected yield remains materially higher after accounting for diagnostic uncertainty and plausible selection. Favor a larger association sample if it supplies more informative genotype cells under the intended contrast. If the available information cannot separate onset from recruitment or establish paralysis, keep the analysis explicitly about reported disease among survivors. A geographic ranking based on presumed onset age would outrun the data.
