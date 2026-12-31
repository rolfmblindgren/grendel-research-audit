# Grendel Research Audit

A reproducible research programme for automated and semi-automated statistical auditing of psychological research. The initial application is ADHD research; a separate Early Intensive Behavioral Intervention (EIBI) audit is planned.

**Status:** development prototype v0.10. No prospective pilot registration, no main sample retrieved, no validated population-level error rate. The project may eventually contribute to an independent Norwegian dr.philos. dissertation; no university affiliation, acceptance or degree is implied.

## Research workflow

| Stage | Scope | Status |
| --- | --- | --- |
| Development and calibration | Ten purposively selected open-access articles from 2015; synthetic fixtures | Completed initial automated runs; exploratory only |
| Independent validation | Proposed ten additional eligible 2015 articles | Not selected or retrieved; human reviewers not recruited |
| Preregistered ADHD pilot | 100 open-access articles, publication years 2016–2025 | Not commenced |
| Separate EIBI audit | Comparative primary studies, with cohort mapping and design-specific checks | Planning |

See [research governance](protocol/research-governance.md), [validation codebook](protocol/validation-codebook.md) and [EIBI research track](protocol/eibi-research-track.md). Norwegian historical development notes remain available; the [previous Norwegian README](README.nb.md) preserves detailed command examples and development history. English is the working language for research-facing materials.

## Installation and checks

Python 3.11–3.14; the pinned Python dependency versions are in requirements.txt.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make test PYTHON=python
make synthetic PYTHON=python
```

Optional R integrations: statcheck 1.6.1 and scrutiny 1.0.0. The CI workflow checks synthetic Python, R/statcheck and R/scrutiny examples. For a research release, freeze the complete environment, including R dependencies. The development run must never be interpreted as the preregistered pilot.

## Audit methods

- Source retrieval: Europe PMC and NCBI PMC OAI-PMH, with documented article identity, explicit licence information and SHA-256 fingerprints. Source retrieval failures or text changes are not zero findings. Licence checks are not automatic legal clearance.
- Text and table extraction: retain source anchors and separate textual and table-derived candidates. Do not infer degrees of freedom from sample size or silently join unrelated cells; deduplicate at result level.
- Independent SciPy checks: t, F, z, Pearson r with reported degrees of freedom, and chi-square, under applicable standard distributions and printed rounding intervals. Whole-article context warnings conservatively suppress classification when adjustments or nonstandard models may apply.
- statcheck: pinned R package, applied to independently verified text segments. Compare exact source segment and raw-match hash where available; disagreement requires human assessment.
- GRIM and GRIMMER: apply only to verified, correctly specified discrete data, sample sizes, scale constraints and SD definitions. GRIMMER uses exact moment constraints and bounded enumeration; incomplete search is not evidence of consistency. The current GRIMMEST idea is exploratory and not implemented.
- Additional manually initiated checks: sample flow, conditional ANOVA/post-hoc consistency and other case-specific numerical checks. These do not constitute a validated automatic detection rule.

Machine flags are candidates, not confirmed errors or evidence of misconduct. A result may be consistent under assumptions, a candidate inconsistency, or not checkable. A missing or unclassified result must not be treated as error-free.

## Reproducible development runs

```bash
python -m src.manifest --out runs/dev-manifest-new
python src/audit.py audit tests/synthetic.xml --out runs/synthetic
python -m src.table_extract tests/synthetic.xml --out runs/synthetic/tables
python -m src.cross_validate --out runs/cross-validation/cases.csv
Rscript R/cross_validate_scrutiny.R runs/cross-validation/cases.csv runs/cross-validation/results.csv
python -m src.statcheck_dev --local-root runs --out runs/statcheck-development
```

The manifest command queries only the **2015 development period**, not the main sample. A previously archived query produced 410 unique candidate records; they were not all screened. The ten development articles are purposive calibration material and must not be used as a representative or blinded test set.

### Evidence to date

- 400/400 synthetic GRIM/GRIMMER cases agreed with R/scrutiny in [CI run 52940842682](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52940842682). This is not real-world sensitivity.
- Ten 2015 articles yielded 33 textual test candidates, 55 table test candidates and 217 descriptive candidates; these are not unique confirmed tests or validated error counts.
- [CI run 52948883987](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52948883987): all ten articles passed source verification and ran through statcheck 1.6.1; two matches, one error flag and no decision flags.
- [CI run 52953696618](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52953696618): both statcheck matches were linked exactly to Grendel text candidates. The flagged p=0.000 example was consistent with rounding under the standard reference distribution; the other candidate was not classified by Grendel. Independent human assessment remains necessary.
- 62 local automated tests passed for v0.10. The development evidence does not establish prevalence, sensitivity, specificity or treatment efficacy.

Historical records: [development run v0.7](protocol/development-run-v0.7.md) and [statcheck comparison](protocol/development-statcheck-review.md) (Norwegian). They remain part of the chronological audit trail.

## Independent validation

Two human reviewers enumerate eligible unique reported tests independently, from the same frozen source-only bundle. A third reviewer adjudicates discrepancies without access to machine results. Only after the reference is locked may automated candidates be linked and scored. See the [English codebook](protocol/validation-codebook.md) for scope, definitions, decision rules, abstentions and reporting.

```bash
python -m src.reference prepare runs/PMC*/source.xml --out runs/source-only
python -m src.reference lock --bundle runs/source-only --reference runs/A/reference.csv --completion runs/A/completion.csv --out runs/A/lock.json
# Repeat for B, using the same byte-identical source bundle.
python -m src.reference_pair prepare --bundle runs/source-only --a runs/A/reference.csv runs/A/completion.csv runs/A/lock.json --b runs/B/reference.csv runs/B/completion.csv runs/B/lock.json --out runs/adjudication
# C fills adjudication-map.csv, adjudicated.csv and completion.csv.
python -m src.reference_pair finalize --bundle runs/source-only --a runs/A/reference.csv runs/A/completion.csv runs/A/lock.json --b runs/B/reference.csv runs/B/completion.csv runs/B/lock.json --final runs/adjudication/adjudicated.csv --completion runs/adjudication/completion.csv --mapping runs/adjudication/adjudication-map.csv --out runs/adjudication-locked
```

Use the final reference lock with the existing reference link/score workflow; see the previous README for complete commands. Locked files and distinct IDs do not prove human independence. No independent human reference has been established yet.

## Research integrity and data access

Keep raw full text, extracts and working review files in the ignored runs/ directory. Do not publish full texts unless the licences explicitly permit it. Archive only authorised research outputs and non-identifying derived data. Report all failures, exclusions, abstentions, amendments and limits. Do not claim misconduct from an inconsistency flag.

The planned prospective pilot registration will use [OSF Registries](https://osf.io/registries/); no registration has been submitted. A versioned archival release, for example via Zenodo, is proposed. See [contribution and language policy](CONTRIBUTING.md).

## References

- Brown & Heathers (2017), GRIM: https://doi.org/10.1177/1948550616673876
- Anaya (2016), GRIMMER: https://doi.org/10.7287/peerj.preprints.2400v1
- statcheck: https://cran.r-project.org/web/packages/statcheck/refman/statcheck.html
- scrutiny GRIMMER: https://cran.rstudio.com/web/packages/scrutiny/vignettes/grimmer.html
