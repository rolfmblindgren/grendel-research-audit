# Grendel — systematic research auditing

**Development prototype.** This project is not yet preregistered. The main sample has not been accessed, and no conclusions about the ADHD literature have been drawn.

Grendel is a reproducible workflow for auditing numerical consistency in published psychological research. It combines a separate integration of statcheck with independently implemented checks for reported hypothesis tests, GRIM and GRIMMER. The planned first application is a preregistered pilot of 100 open-access ADHD articles published in 2016–2025, following independent human validation on separate development material. A separate EIBI research track is planned.

**Collaborators and methodological feedback are welcome**, particularly on validation, extraction coverage, statistical assumptions and related research. See the [draft validation codebook](protocol/validation-codebook.md) and the [empirical research design](protocol/empirical-research-design-20261231.md).

See also the [research governance and AI-use disclosure](protocol/research-governance.md), [contribution and language policy](CONTRIBUTING.md), [research landscape](protocol/research-landscape-20261231.md) and [historical Norwegian README](README.nb.md). English is the working language for research-facing materials; the Norwegian archive is retained for provenance.

Project plan (Norwegian): https://chatgpt.com/space/page_b5051c9df7008191a828b70cede7eb20

## Installation and usage

Fedora/Linux with Python 3.11–3.14 (the versions in requirements.txt were tested with the development environment's Python):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make test PYTHON=python
make synthetic PYTHON=python
make search-dev PYTHON=python
make fetch-dev PYTHON=python
make audit-dev PYTHON=python
```

Data source: Europe PMC, with NCBI PMC OAI-PMH as an alternative in case of technical failure. Full-text use must be assessed under each article's individual licence. Raw data are kept locally in the git-ignored runs/ directory. Do not upload full texts, segments or raw extractions to a public Git service. Source identity and explicit licensing information are checked, but this does not constitute automatic legal clearance.

## R/statcheck

On a machine with R:

```r
install.packages("statcheck", repos="https://cloud.r-project.org")
packageVersion("statcheck")
```

The integration targets statcheck 1.6.1. It verifies the installed version and processes each source-anchored text segment separately. Then:

```bash
make statcheck-dev
Rscript R/statcheck_segments.R runs/synthetic/segments.csv runs/synthetic/statcheck.csv
```

R could not be run locally during v0.1 development, but the synthetic integration test passed on [GitHub Actions](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52938697529). Subsequent testing on development articles is described under v0.8 below. For a later locked analysis, renv.lock and system dependencies must also be frozen. [statcheck documentation](https://cran.r-project.org/web/packages/statcheck/refman/statcheck.html)

## What the prototype does

- Searches development articles from 2015 (outside the 2016–2025 pilot period).
- Saves the first 100 metadata records, full search query, hit count, timestamp and hash. This is the earlier development search; see v0.4 below for a complete candidate manifest.
- Retrieves an article as XML, rejects non-JATS responses and records technical failures. The alternative NCBI source verifies identity.
- Extracts paragraphs and table cells without merging across cells. The CSV retains XPath, the original statistic, character position and source hash.
- An independent SciPy baseline recalculates p-values for t, F, z, Pearson r with reported degrees of freedom, and chi-square tests within a restricted notation syntax. It accounts for rounding intervals for the printed test statistic and p-value when equality is reported. This is **not** statcheck.
- Conservatively searches the entire article for terms that may indicate adjustments or alternative distributions. This produces many `not_checkable` results, even when an individual explicitly specified test could have been checked. Improved contextual interpretation is a future development objective.
- Writes checks.csv, segments.csv and report.json. Note that segments.csv contains source text and is for local use only.

## Result statuses

- `consistent_under_assumptions`: the reported p-value is possible under the explicit standard assumptions.
- `candidate_inconsistency`: a candidate mathematical inconsistency under the same assumptions. Requires manual review.
- `not_checkable`: assumptions or necessary data are missing.

No hits does not mean no errors. Regular expressions do not cover all notation, table rows, formulae or adjusted tests. The standard assumptions are two-sided t/z/r tests and unadjusted standard distributions. Do not apply these checks to non-standard analyses until the context has been clarified. Degrees of freedom are treated as reported; potential rounding of non-integer df is not modelled.

## Original development roadmap

The original roadmap is retained here for context; progress is documented in the versioned sections below.

1. Run the R adapter on synthetic and real development articles.
2. Implement the manifest, pagination and prespecified selection rules.
3. Run GRIM and GRIMMER on source-anchored, manually verified information from development articles.
4. Further validate the checks, including p-value checking on at least 100 positive and 100 negative synthetic examples per main rule.
5. Recruit independent reviewers and freeze the codebook/protocol before accessing the main sample.

No API key or language model is required to run this prototype.

## GRIM and GRIMMER (v0.2)

Run the independent check on structured, source-anchored CSV data:

```bash
make granularity-test
python src/granularity.py tests/granularity_fixture.csv --out runs/granularity/checks.csv
```

See `tests/granularity_fixture.csv` for fields. Information must be manually verified against the original XML before use. The CSV check requires an article ID, source anchors for the mean, n, scale information and SD, and the article hash. It verifies that the fields exist, but does not automatically verify that the anchors refer to the correct statistics. It does not invent n, item counts or scale bounds. Numerical values are read as strings to preserve reported precision.

- GRIM: exact rational check of integer sums for unweighted integer observations or unweighted, complete item averages. Known integer bounds may be provided.
- GRIMMER: restricted to integer observations, a documented sample SD with n−1 in the denominator, and known n. Calculates integer constraints on the sum and sum of squares, parity and analytical moment bounds. It then enumerates attainable moments exactly, subject to an explicit resource limit. If only necessary conditions pass, it reports `not_checkable` rather than asserting consistency. When an exact combinatorial search completes, the result may provide a witness for the moments or establish impossibility under the assumptions.
- Rounding intervals are closed, allowing both tie conventions; this is conservative.
- Positive and negative synthetic examples: 100 of each for each of the two checks (400 test cases generated using fixed seeds), plus boundary and provenance tests. The GRIMMER reference answers are obtained independently by exhaustive enumeration of small datasets. No actual research result has yet been checked using these rules.

References: Brown & Heathers (2017), [GRIM](https://doi.org/10.1177/1948550616673876); Anaya (2016), [GRIMMER](https://doi.org/10.7287/peerj.preprints.2400v1); and [Analytic-GRIMMER in scrutiny](https://cran.rstudio.com/web/packages/scrutiny/vignettes/grimmer.html). The independent Python implementation has been cross-checked against R/scrutiny on synthetic cases (see v0.3).

GRIMMEST (granularity checking of test statistics) is a possible exploratory extension. Anaya mentioned it in [2017](https://statmodeling.stat.columbia.edu/2017/02/08/authority-figures-spread-happy-talk-still-dont-get-it/). It is neither implemented nor included in the primary pilot endpoint.

## Table extraction and independent cross-checking (v0.3)

```bash
python -m src.table_extract runs/PMC4588418/source.xml --out runs/PMC4588418/tables
python -m src.cross_validate --out runs/cross-validation/cases.csv
Rscript R/cross_validate_scrutiny.R runs/cross-validation/cases.csv runs/cross-validation/results.csv
```

The table module expands HTML tables in JATS, including rowspan and colspan, without losing cell anchors. It skips graphical, nested and irregular tables and logs the reason. It reconstructs test statistics/p-values only from unambiguous column headings and the same physical row, and never infers degrees of freedom from group size. Potential adjustment or unclear statistical context remains non-checkable. Table hits are separate candidates and must be deduplicated against text extractions before estimates are calculated.

Descriptive candidates are exported to `granularity_candidates.csv` with individual source anchors for the mean, SD and any reported n. Parentheses and ± notation do not by themselves establish that a number is an SD; a heading containing n likewise does not establish the effective n for each result. The data_type, scale_anchor, items and sd_definition fields are therefore left blank pending manual review. Do not pass candidates directly to GRIM as validated input data.

Synthetic cross-check: 400 separately generated cases (100 positive and 100 negative per rule, with possible repetitions of the same combination), without scale bounds, with recorded Python outcomes and expected outcomes from the construction. The R script runs the same table through scrutiny 1.0.0 with explicitly specified decimal precision and sample SD. Disagreements must be reported rather than filtered out. CI retains both inputs and the results CSV as an artifact. This examines agreement with another implementation, not sensitivity in published research.

The cross-check passed: 400/400 agreements on synthetic cases in [CI run 52940842682](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52940842682). This does not establish performance on real articles.

## Lockable candidate manifest (v0.4)

```bash
python -m src.manifest --out runs/dev-manifest-new
```

The CLI retrieves only the 2015 development year. Cursor-based pagination (up to 1,000 records per page, lite metadata) records raw responses, query, timestamp and SHA-256. A changed hit count, repeated source ID/cursor or incomplete result invalidates the retrieval. Identities are deduplicated using normalized DOI and PMCID, with explicit conflict status. Candidates are ranked by the SHA-256 hash of a fixed seed and canonical ID, independently of API order. Selection occurs only after documented manual screening in rank order; no candidate may be skipped before the target is reached. The manifest and screening form are created separately and are not overwritten.

Development search, 2026-12-31: the first multipage search was rejected because of a duplicate and a count mismatch. A new single request yielded 410 unique candidates and no identity conflicts. Manifest SHA-256: `f34a916e5c75963a69dec1f3e7ab7430e89b2659799550351109743b8e03210c`. These are not 410 confirmed eligible articles. None has been manually screened in the manifest. Raw metadata and the screening form are local; reproducing the same manifest requires the same archived raw responses, not merely a new live request. The main sample has not been retrieved.

## Local review tool (v0.5)

```bash
python -m src.review runs/PMC* --db runs/review-adhd-dev.sqlite
# Open http://127.0.0.1:8765 on the same machine
```

For a synthetic test run:

```bash
make synthetic
python -m src.review runs/synthetic --xml tests/synthetic.xml --db runs/review-synthetic.sqlite
```

The candidate list displays source anchors, source excerpts and extracted values. Raw XML, segment hash and character positions are verified for text hits; table anchors must resolve unambiguously and the source hash must match. This does not automatically establish that table contents have been interpreted correctly. The automatic result is hidden until the first assessment has been saved. Reviewer, decision, rationale and UTC timestamp are stored in SQLite with a unique candidate/reviewer combination and binding to the candidate set hash. Export is in JSON. Use separate databases for independent reviewers: this is a local single-user tool, not an authenticated, blinded multi-user application. The server is restricted to the loopback interface; do not publish raw data or expose the service to the internet.

Descriptive candidates may be approved for subsequent granularity assessment, but this is not a GRIM/GRIMMER verdict. All non-checkable candidates must retain that status until necessary assumptions are confirmed. Automatic results are for reference only. Deduplication across text and tables requires manual identification of the same result.

**Validation:** an independent reviewer must enumerate all relevant reported tests in a bounded reference set without using the candidate list, including tests missed by the extractor. Reference units are then linked to candidates by article hash, source anchor and result identity. Two independent assessments and resolution of disagreements are required before comparison with automatic results. Evaluate extraction coverage separately from inconsistency classification; report TP/FP/FN/TN, uncertainty and the proportion of non-checkable results. The candidate list alone cannot estimate sensitivity or specificity. No assessments of the real candidates have yet been completed.

Separate future track: [EIBI — audit plan](protocol/eibi-research-track.md). The ADHD protocol remains unchanged.

## Independent reference inventory (v0.6)

```bash
python -m src.reference prepare runs/PMC*/source.xml --out runs/reference-A
```

Reviewer A opens the local `source-review.html` and completes `reference.csv` and `completion.csv` without access to automated results. Repeat in a separate directory for reviewer B. Inventory all unique hypothesis tests within the agreed codebook scope, including those with incomplete notation. The XML view may omit figures, external supplements and mathematical structure; consult the original article and log limitations. The reference unit is one unique test per article and result identity (outcome, group, time point, model, contrast). Do not count the same test again in a table, abstract and prose. Adjudication takes place without access to machine results and is documented separately.

Lock the adjudicated reference, for example using manually completed CSV files:

```bash
python -m src.reference lock --bundle runs/reference-A --reference runs/adjudicated.csv --completion runs/adjudicated-completion.csv --out runs/reference-lock.json
python -m src.reference link --bundle runs/reference-A --reference runs/adjudicated.csv --completion runs/adjudicated-completion.csv --lock runs/reference-lock.json --out runs/linkage runs/PMC*
# Complete links.csv manually using match, duplicate, extraneous or out_of_scope.
python -m src.reference score --bundle runs/reference-A --reference runs/adjudicated.csv --completion runs/adjudicated-completion.csv --lock runs/reference-lock.json --links runs/linkage/links.csv --out runs/validation-metrics.json runs/PMC*
```

Locking and corpus binding reject altered reference data, unknown source anchors, incomplete review and missing links. The lock does not establish that the reviewer was independent or identified every result; this requires a defined review procedure. For test statistics/p-values, the scorer calculates extraction coverage, deduplicated extraction precision, conditional sensitivity/specificity among classified and checkable results, classification coverage, and overall recall of reference-confirmed discrepancies (including missed/unclassified units). Non-checkable reference units are reported separately. Undefined denominators yield null (JSON null, not zero percent). No real reference standard or validity estimate has been established. GRIM/GRIMMER require a separate reference codebook.

EIBI: a [preliminary cohort map](protocol/eibi-cohort-map.md) has been prepared without altering the ADHD protocol.

## Development run v0.7

Ten development articles (2015) have been retrieved and analyzed automatically, yielding 305 candidates and 3,034 source regions. See the [run log](protocol/development-run-v0.7.md). One manually initiated example of discrepant participant counts and a conditional ANOVA/post-hoc inconsistency was documented against the publisher's article. This is an exploratory check, not an automatic hit or an estimated error rate. `src.followup` provides reproducible calculations but requires verified assumptions and manual source linkage. No allegation of misconduct. The main sample remains untouched.

## Independent statcheck run on development articles (v0.8)

```bash
python -m src.statcheck_dev --local-root runs --out runs/statcheck-development
```

Requires R/statcheck 1.6.1. The fixed development manifest binds the ten 2015 articles to SHA-256 hashes of the exact ordered text input (segment type and text; XPath may vary with OAI wrapping). Source identity, licence information, segment count and text hash are verified before R runs. Without `--local-root`, the sources are retrieved again with the same checks. Altered text, inaccessible full text or an R failure is reported as an incomplete run, never as zero hits. The CI job runs only on the dedicated development PR and archives aggregate numerical results only, not raw article text. Statcheck hits and flags are candidates, not manually confirmed errors. A comparison of hit counts is not a measure of sensitivity.

**Correction after the first CI run:** 7/10 articles were processed; three were rejected after source retrieval (PMC4505991, PMC4588418, PMC4591510). Statcheck returned one candidate flag (PMC4429327) and no significance-decision flags among the seven articles. The candidate requires manual review. Retrieval from the original NCBI OAI source passed the unchanged text-hash check locally for all three rejected articles. The manifest now identifies the original provider; verification precedes any fallback to an alternative source. No text hash or denominator was changed. Both sources must be rejected if neither matches. See the [first CI run](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52947763639).

Complete run: 10/10, 2 statcheck hits, 1 flag, no decision flags ([CI 52948883987](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52948883987)). [Exploratory cross-check and source example](protocol/development-statcheck-review.md). Improved traceability binds each statcheck hit to its segment ordinal and raw-hit hash and reports an exact raw-text match within the same segment, but does not establish automatic semantic linkage. No raw article text is included in the CI artifact; no validated error rate has been established.

In the subsequent [CI run 52953696618](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52953696618), both statcheck hits were matched exactly to Grendel text candidates at the raw-match and segment level. The flagged p=0.000 example was consistent with rounding under the standard reference distribution; the other candidate was not classified by Grendel. This is exploratory, AI-assisted source review, not an independent human reference. The ten articles yielded 33 textual test candidates, 55 table test candidates and 217 descriptive candidates; these are not unique confirmed tests or error counts.

## Independent double assessment and adjudication (v0.10)

[Draft validation codebook](protocol/validation-codebook.md) and [reviewer instructions](protocol/validation/reviewer-instructions.md). The ten exposed development articles are calibration material; a new, separate 2015 sample is proposed for blinded validation, not the main sample. No new articles have been retrieved or assessed.

After A and B have independently locked their complete source-based assessments (see v0.6), a third reviewer must resolve differences before machine results are revealed:

```bash
python -m src.reference_pair prepare --bundle runs/source-only \
  --a runs/A/reference.csv runs/A/completion.csv runs/A/lock.json \
  --b runs/B/reference.csv runs/B/completion.csv runs/B/lock.json \
  --out runs/adjudication
# C completes adjudication-map.csv, adjudicated.csv and completion.csv.
python -m src.reference_pair finalize --bundle runs/source-only \
  --a runs/A/reference.csv runs/A/completion.csv runs/A/lock.json \
  --b runs/B/reference.csv runs/B/completion.csv runs/B/lock.json \
  --final runs/adjudication/adjudicated.csv --completion runs/adjudication/completion.csv \
  --mapping runs/adjudication/adjudication-map.csv --out runs/adjudication-locked
```

Use adjudication-locked/reference-lock.json with the existing reference link/score workflow. Pair-receipt.json binds both original locks, the complete adjudication map, the final reference lock and agreement measures. No machine results are used in this phase. File locks and distinct IDs do not establish that reviewers worked independently. Synthetic tests alone do not establish validity in published research.
