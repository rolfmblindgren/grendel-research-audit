# EIBI — separate audit track (proposal; not preregistered)

English translation of the [original Norwegian proposal](eibi-research-track.nb.md). The initial source list is not a completed systematic search.

## Purpose

Examine statistical reproducibility and reporting quality in research on Early Intensive Behavioral Intervention (EIBI) for autistic children. No prior assumption of positive or negative treatment effects. The ADHD pilot remains unchanged. This is a methodological plan, not clinical recommendations.

## Initial reference base

- Lovaas (1987), [PMID 3571656](https://pubmed.ncbi.nlm.nih.gov/3571656/): historical primary study. Lawful full-text access must be established.
- McEachin, Smith and Lovaas (1993), [PMID 8427693](https://pubmed.ncbi.nlm.nih.gov/8427693/): follow-up of the same cohort, not an independent replication.
- Reichow et al. (2018), [Cochrane CD009260](https://www.cochrane.org/evidence/CD009260_early-intensive-behavioral-intervention-eibi-increasing-functional-behaviors-and-skills-young): five studies; methodological limitations in the evidence base. Use the reference list as an initial mapping frame.
- Rodgers et al. (2020), [HTA](https://doi.org/10.3310/hta24350): systematic review with individual participant data for 15 of 20 studies.
- Rodgers et al. (2021), [IPD meta-analysis](https://doi.org/10.1177/1362361320985680): overlapping evidence with the 2020 report; do not count as independent confirmation.

These are starting points, not a completed bibliography. Update PubMed and Europe PMC searches, document the search date and complete results, and include studies without favourable outcomes. Suggested search: (autism OR autistic OR ASD) AND ("early intensive behavioral intervention" OR "early intensive behavioural intervention" OR EIBI OR "intensive applied behavior analysis" OR "intensive applied behaviour analysis"). Expand through references and citations using documented rules. The search has not been run as a formal selection exercise.

## Proposed audit design

Map comparative primary studies of comprehensive early ABA-based interventions, separating randomised and non-randomised studies. Do not impose an arbitrary minimum treatment effect. Define age at intervention onset, intensity and eligible interventions before screening. Freeze distinctions from other ABA interventions and naturalistic developmental interventions. Assign one cohort ID and multiple report IDs; track overlapping participants and time points. Do not exclude studies without available full text from the inventory of identified studies; record them as unavailable for automated auditing. Create a separate prospective registration before systematic checks.

### Numerical audit

- Record n for each group, time point and analysis, rather than only the table-header n.
- Capture p-values, test statistics, degrees of freedom, confidence intervals, effect sizes and scale definitions.
- Apply GRIM/GRIMMER only when the data are genuinely on a known discrete grid. Standardised IQ, age-normed Vineland scores and composite or prorated scores are not automatically integer data.
- Check attrition, intention-to-treat versus per-protocol analysis, whether change scores require pre–post correlations, and appropriate individual versus group analysis units.
- Meta-analytic estimates require additional checks, including weights, heterogeneity and dependent effects. The current tools cannot automatically perform these checks.

### Methodological audit (separate dimension)

- Allocation, selection, baseline imbalance, confounding and independent/blinded outcome assessment; use RoB 2 and ROBINS-I where applicable.
- Outcomes: adaptive functioning, cognition, language, participation, quality of life, burden and reported adverse events. Absence of reporting is not absence of harm.
- Changes in tests, norms, floor effects and measurement comparability across time and groups.
- Registered outcomes, protocol deviations, selective reporting, researcher allegiance and apparent cohort overlap.
- Treat mathematical inconsistency, risk of bias and treatment effect as distinct questions.

First practical stage: define population and intervention, create a cohort map from reference lists, test full-text accessibility and develop a separate codebook. Do not use the ADHD development material to adjust EIBI outcomes after observing results.
