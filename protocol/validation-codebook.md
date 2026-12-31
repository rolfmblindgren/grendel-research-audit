# Grendel validation codebook — draft v0.10

**Status, 31 December 2026:** draft, not approved or preregistered. No independent human assessments have been completed. The ten purposively selected development articles have already been exposed to machine findings. They are calibration material, not blinded validation material. This is an English translation of the Norwegian draft, which is preserved as [validation-codebook.nb.md](validation-codebook.nb.md).

## Phases and independence

1. **Calibration:** the ten known 2015 articles and synthetic examples. Clarify the codebook, the unit of analysis, handling of ambiguities and rounding rules. Record amendments.
2. **Proposed blinded validation:** ten additional eligible 2015 articles from the archived manifest of 410 candidates, following its original deterministic ranking and excluding the ten known PMCID/DOI identities. Apply agreed eligibility criteria without seeing machine findings; log all decisions, including inaccessible sources. None have yet been selected or retrieved. Do not sample from the main 2016–2025 period. Ten articles is a practical development milestone, not a power calculation.
3. Two human reviewers, A and B, independently use the same frozen source version. Neither sees the other's findings or machine findings before locking their own inventory. Record roles, qualifications and previous exposure to the material. If a reviewer has seen findings for an article, identify that review as unblinded and report the deviation; do not conceal or selectively replace it.
4. A third reviewer, C, maps A and B's results to an adjudicated inventory while still blinded to machine results, documents all disagreements and locks the reference. The project lead must agree source access and reviewer identities. Do not treat AI-generated judgements as independent human review.
5. Link machine candidates to the reference only after the reference is locked. Record unlinked results and their column or text context as well. Freeze the software version and analysis plan before blinded review. If the tool is improved using these data, they no longer constitute independent confirmation of the improved version; consider a new validation sample.
6. Publish a validation report with uncertainty and limitations. Do not retrieve or examine the main sample of 100 articles before prospective OSF preregistration of the pilot. Explicitly document development and validation already performed.

## Reference unit: reported hypothesis test

Include the articles' own analyses, not results quoted from other research or example data in methods illustrations. The unit is a unique reported inferential test (outcome, analysis, group/contrast, time point and model). Include tests with incomplete numerical reporting or nonstandard notation. Do not count the same test in abstract, table and text more than once. Distinguish estimates, confidence intervals and purely descriptive statistics from hypothesis tests. Separate contrasts or models are separate units. Record test family, context and all necessary reported information in the rationale, with a stable source anchor and result identity. A table row with multiple tests may require multiple reference IDs. Read the original article, not just the HTML inventory, and document missing figures and supplements. If these are required for the agreed scope but unavailable, scope_complete must not be yes; report incomplete coverage.

### Classification of each unit

- consistent: a reported p-value is possible given the reported precision and explicitly verified test model. Use documented rounding intervals rather than point equality. A p-value written as p=0.000 is a notation issue when consistent with rounding; separate this from mathematical inconsistency.
- inconsistent: no reported p-value is possible under the documented test model and rounding. Record the formula/distribution, degrees of freedom, sidedness, adjustments, source numbers and calculation. First investigate typographic errors, transcription and alternative analyses.
- not_checkable: the test is relevant, but information, model assumptions, correction or precision are insufficient for an unambiguous decision. Give the reason. Do not infer df from n or change sidedness to obtain a preferred result. Do not infer false negatives or error-free results from this category.

Do not infer misconduct, effect size, clinical effect or causality from a reporting inconsistency. Descriptive GRIM/GRIMMER candidates and EIBI designs require separate codebooks and validation denominators, rather than this reference.

## Linkage and outcomes

A/B: count findings in both inventories, only one inventory, excluded entries, duplicates and findings newly identified by the adjudicator. Estimate classification agreement only among unambiguously linked units; always report the denominator and inventory disagreements. Agreement is not proof of a correct reference.

Machine: extraction recall (proportion of unique reference tests recovered); deduplicated extraction precision; conditional sensitivity and specificity among checkable references for which the tool produces a classification; classification coverage; and end-to-end recovery of inconsistencies including missed and unclassified units. Report TP, FP, TN and FN with denominators, abstentions and non-checkable units. Undefined denominators are not estimable. Report variation by article; do not treat tests within the same article as independent when estimating precision. Ten articles may yield few or no positive cases. Do not estimate prevalence or claim adequate sensitivity from this development sample.

### Proposed decision requirements before the pilot

- Complete independent review and adjudication with complete source and candidate linkage, or document incomplete validation and explicitly limit the conclusions of the pilot.
- No unresolved systematic source/identity errors; explain false positives, false negatives and abstentions. Do not selectively remove difficult articles.
- Freeze eligibility, sampling, test families, endpoints, handling of duplicates, non-checkable and missing sources, uncertainty, versions and deviation reporting. Do not change them after main outcomes are known without identifying the changes as exploratory.
- If sensitivity cannot be estimated or is inadequate, describe the pilot as a methodological/feasibility study; do not claim a representative error rate. No numerical acceptance threshold is proposed until the reference data and methodological/clinical consequences are clarified.

## Practical workflow

Share copies only of the same source-only bundle, not the runs/ directory containing machine results. For identical source locks, preserve source-manifest.json and source-regions.csv byte-for-byte. Reviewers complete separate reference.csv and completion.csv files with stable pseudonyms, UTC completion times, scope and limitations; lock each using src.reference lock. The adjudicator receives both locked inventories, creates a reference and fills adjudication-map.csv with one decision per submitted row: include, duplicate or exclude. A new unit identified by C requires a rationale explicitly containing 'adjudicator-added:'. All links must belong to the same article, duplicates must have a primary link and C must have a different ID from A and B. This checks workflow integrity, not genuine human independence. Keep files containing article text or sensitive working notes local. See README for commands.
