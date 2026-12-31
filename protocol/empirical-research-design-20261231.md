# Empirical research design: from numerical audit to evidence synthesis

Date: 2026-12-31. Status: exploratory design memo, not a registered protocol or a claim of novelty.

## Rationale and prior work

A numerical anomaly is not necessarily an incorrect scientific conclusion. Maassen et al. (2020) attempted to reproduce 500 primary-study effect sizes sampled from 33 psychology meta-analyses; 224 were not reproducible from the reported information. Recalculations produced discrepancies in 39% of meta-analyses, often negligible, and did not change the statistical significance of the pooled effect in any of them. Their analysis sampled effects rather than exhaustively reproducing every meta-analysis. This is direct precedent for studying the downstream consequences of numerical discrepancies, not evidence that those consequences must be large. An ADHD-specific example is the correction to Knouse et al. (2017), in which reversed effect-size directions for two comparisons had minimal impact on the overall estimates. These are exploratory literature leads, not an exhaustive novelty search.

The proposed contribution is a transparent, independently validated audit workflow linking source-level numerical inconsistencies, reproducibility of effect estimates, and downstream consequences in a prespecified research domain. A domain-specific replication or extension could be worthwhile even if discrepancies are rare or immaterial. Neither software novelty nor doctoral sufficiency is established.

## Research questions

1. Among eligible open-access ADHD articles, what proportion of reports and extractable statistical statements can be checked with the specified tools? What proportion of checked statements contain independently confirmed discrepancies?
2. How accurately do automatic flags identify human-adjudicated discrepancies, and which kinds of valid reports cannot be checked? How often can the discrepancy's origin actually be resolved?
3. In a separately selected sample of ADHD evidence syntheses, how reproducible are source effect estimates and pooled results, and how much do pooled estimates change when independently supported corrections are applied?
4. Do unresolved numerical ambiguities materially affect conclusions under explicitly stated alternative assumptions? This is a sensitivity analysis, not a demonstration that the original conclusions are wrong.

## Work packages and separation

- **WP1 – Calibration:** existing purposively selected, exposed 2015 articles; development only. Keep a separately sampled 2015 validation set locked until the validation specification is fixed. Ten validation articles are a feasibility target, not sufficient evidence of high accuracy. No tuning on the 100-article sample.
- **WP2 – ADHD pilot:** retain the planned 100 eligible open-access articles (2016–2025), sampled reproducibly from a frozen search frame with a recorded random seed. Freeze eligibility, deduplication, extractable units, versions, reporting formats and analysis code before accessing outcomes. Record non-extractable reports rather than silently excluding them. Deduplicate publications and identify shared samples where possible. Use article-level denominators as well as statement-level denominators; avoid treating statements from the same article as independent.
- **WP3 – Evidence synthesis feasibility:** use a distinct, prespecified search and selection frame for ADHD intervention meta-analyses; do not assume the 100 articles appear in a common synthesis. Draft selection: published quantitative reviews with documented effect metric, outcome, comparator, time point and pooling model; record data availability and source-document accessibility without choosing reviews because of observed discrepancy or treatment direction. Criteria, period, databases and sample size must be finalized before checking numerical outcomes. Attempt complete reconstruction for selected outcome syntheses where feasible; if sampling individual effects instead, distinguish the sampled subset from the full review. This work package is initially feasibility, not a definitive clinical assessment.
- **WP4 – EIBI extension:** independent protocol and sampling frame for early intensive behavioural intervention studies in autism; not a subset of ADHD. Require appropriate interpretation of small samples, nonrandomized comparisons, baseline imbalance, shared cohorts, and correlated outcomes. Audit and evidence-synthesis methods must be appropriate to the design. Do not infer treatment efficacy or bias solely from numerical flags. Start after the ADHD workflow is validated; prespecify separate questions and comparison strategy.

## Adjudication and validation

Use a versioned codebook. For a feasible sample of flagged **and unflagged** eligible statements, independent reviewers reconstruct the check from the original source without seeing the automated label where possible. Resolve disagreements with recorded adjudication and report reviewer agreement. If no independent second reviewer is available, classify the exercise as single-reviewer feasibility, not independent validation. Report extraction coverage, check eligibility, sensitivity, specificity, positive predictive value, false negatives, uncertainty intervals and the validation sampling design; use appropriate weighting if flagged cases are oversampled. Denominators must distinguish checks, unique statements and articles. Estimate uncertainty with clustering at article level where feasible. Report performance by check family and format when sample sizes allow; retain inconclusive cases separately.

Classify each candidate as extraction artefact, consistent within rounding/assumptions, confirmed internal inconsistency, unresolved ambiguity, or externally supported correction. A confirmed inconsistency does not identify which value is wrong. For example, a reported t, degrees of freedom and p may disagree, but recalculating p only shows what follows if the other values are correct. A corrected effect estimate requires independent supporting evidence such as source data, sufficient unambiguous summary statistics, a published correction, or documented author clarification. Preserve the original record and correction provenance. No automated fraud or misconduct classification.

## Downstream analysis

1. Identify source study, comparison, outcome, time point, population, effect measure and direction; retain source citations and precise locators.
2. Reproduce the published pooled estimate using the published dataset, model and assumptions first. Document differences and tolerances; if baseline reproduction fails, state this and do not attribute differences to audit corrections.
3. Recompute from independently supported source corrections only, keeping other model choices unchanged. Report absolute and signed change in the pooled estimate and interval, relevant heterogeneity changes, and changes relative to the null. Handle dependent effects using the original justified model; if it is inadequate, evaluate an alternative separately rather than conflating corrections with model changes.
4. For unresolved ambiguities, specify plausible scenarios before applying them; distinguish scenarios from corrections, and report missing or unidentified inputs. A corrected p-value is not automatically a corrected effect size. Do not impute effect magnitudes from a flag alone.
5. Report uncertainty, units (e.g. Hedges' g, mean difference, log odds ratio, separately), and clinically relevant thresholds only where independently justified and prespecified. Statistical significance is not clinical importance. Separate numerical reporting questions from risk of bias, selective reporting, and design validity. Report results including small/zero changes and coverage limitations.

## Feasibility and registration gates

- Define and freeze a check specification and validation codebook; establish access to human reviewers.
- Calculate precision and feasible verification workload using expected prevalence scenarios; 100 articles is a pilot, not necessarily adequate for rare errors or subgroup comparisons. Sparse events may make performance estimates unreliable. Decide larger confirmatory sampling independently of observed substantive treatment effects.
- Lock the search, selection rules, software commit, environment, versioned corpus manifest, outcome definitions, adjudication procedure, analysis plan, and deviations policy before opening the main sample. Register the resulting protocol prospectively (e.g. OSF), and separately register the synthesis protocol before its numerical audit. An editable GitHub document is not preregistration.
- Keep existing exposed development material separate; document AI assistance, all human verification, deviations, and copyright/access constraints. Release permitted code and derived data with source citations, provenance and reproducibility instructions. Avoid publishing allegations based on flags.
- Decision after feasibility: only proceed to a larger confirmatory study or a method-comparison manuscript if validation, sampling and substantive gap support it. Otherwise publish a transparent feasibility or replication report if informative.

## References and related materials

- Maassen E, van Assen MALM, Nuijten MB, Olsson-Collentine A, Wicherts JM (2020). Reproducibility of individual effect sizes in meta-analyses in psychology. PLOS ONE 15(5):e0233107. https://doi.org/10.1371/journal.pone.0233107 (data: https://osf.io/7nsmd/).
- Correction to Knouse, Teller, and Brooks (2017). Meta-analysis of cognitive-behavioral treatments for adult ADHD. Journal of Consulting and Clinical Psychology, 85(9), 882. https://doi.org/10.1037/ccp0000240.
- The project research-landscape memo and governance drafts document adjacent tool development and prior audit literature. Review and update these before committing to a novelty claim.

No target studies have been audited for this memo. No results from the main sample, registration, or doctoral admission are claimed.
