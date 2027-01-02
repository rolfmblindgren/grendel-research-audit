# Reviewer instructions — Grendel validation feasibility study

Draft for prospective reviewers. This study assesses whether an automated numerical audit finds reported statistical inconsistencies. It is not an investigation of research misconduct. Reviewers are not expected to identify which field is wrong when numbers conflict.

## What we ask you to do

First complete the short synthetic exercise in calibration-exercise.md. It is training, not validation. Discuss differences using the separate key only after recording your answers. Then, if you agree to participate, independently enumerate all in-scope hypothesis tests in the assigned collection of ten eligible open-access ADHD papers from 2015, including incomplete reports and not just suspected errors. Review the full original article and record inaccessible in-scope material. You will receive a source-only package, the frozen codebook, and empty CSV templates. You will not be given automated outputs or another reviewer's answers.

The time requirement is not known yet; record time spent per article during calibration, and agree on a feasible schedule before beginning. No participation, authorship, or compensation is assumed or promised. Discuss consent to use and share de-identified reviewer decisions, acknowledgment/authorship, privacy and any conflicts with the project lead before work starts.

## Record one row for each unique test

reference.csv fields:
- reference_id: your own stable unique identifier (e.g. A-001).
- article_sha256: use the exact hash in the source manifest.
- anchor: copy the source location from source-review.html or source-regions.csv. If the actual result is only in an inaccessible figure/supplement or no anchor can represent it, record the limitation; do not invent an anchor.
- result_identity: describe outcome, comparison/group, time point and model so repeated mentions can be identified.
- truth: consistent, inconsistent, or not_checkable (see codebook).
- rationale: reported values, test model and tails, precision/inequality, calculation or reason for abstention, and any additional source anchors. Keep original and inferred quantities distinct.

For completion.csv, fill reviewer pseudonym, completed_utc (ISO 8601 UTC), scope_complete (yes/no), limitations (explicitly write none if applicable) for each article, even when no tests are found. Do not mark yes if relevant sources are inaccessible. Record duration and prior exposure in a separate local log. Do not change locked data; contact the coordinator if a correction is needed.

Use independent statistical calculations (e.g. a standard distribution function in R or a documented statistical calculator). Do not use Grendel, statcheck, or AI-generated labels as a reference answer. You may report uncertainty instead of forcing an answer. Do not share findings with other reviewers, or consult machine results, before the adjudicated reference is locked.

## Coordinator checklist

- Confirm roles A, B, C, competence, conflicts, availability and privacy/authorship arrangements; confirm that no reviewer has seen machine results for the validation articles.
- Fix eligibility, ten-article selection, original source versions, codebook and software commit before audit. Keep calibration separate. Record screening decisions and inaccessible sources.
- Copy identical source-only packages; arrange full-source access where permitted. Do not share outputs, raw-text repositories or answer keys in validation packages.
- Receive and lock A and B independently. C reconciles identities and classifications without seeing automatic results. Document every disagreement, exclusion, duplicate and addition. Lock final reference before unblinding.
- Use the existing reference linkage and score commands; report metrics and limitations. Retain logs and decisions locally. No inference of misconduct or clinical efficacy from numeric inconsistency.
