# Research landscape and gap assessment — preliminary scoping memo

Date: 31 December 2026. Status: exploratory literature scouting, not a systematic review or preregistration. No pilot articles were retrieved or inspected for this memo. Bibliographic references below link to sources checked during the search. Findings and proposed directions require human review.

## Executive assessment

Combining existing statistical consistency tests is **not** sufficient evidence of scientific novelty. Existing software already implements broad manuscript screening, clinical-trial integrity checks, extraction from text and tables, and granularity tests. The stronger research direction is a comparative, reference-based evaluation of the complete audit pathway, including applicability of the check, source linkage, missed results, abstention, reporting conventions and the workload imposed on human reviewers. Even this direction overlaps prior validation research; originality has not been established. The project should be willing to use or extend another tool, or publish a negative comparison, rather than claim novelty from the implementation itself.

## Search method and limitations

Exploratory web searches on 31 December 2026. Sources: publisher and PubMed/PMC pages, official package manuals, preprint repositories and a university thesis repository. Search phrases included:

- automated statistical reporting errors research articles statcheck GRIM GRIMMER combined audit validation sensitivity specificity psychological science metascience systematic review
- automated research integrity screening statistical inconsistencies tools statcheck GRIM GRIMMER paper audit 2025 2026 statistical reporting errors extraction validation
- statcheck validation sensitivity specificity human coding Nuijten Polanin 2017 2018 reporting errors non APA style
- automated statistical result extraction p values tables large language models benchmark scientific papers statistical reporting inconsistencies statcheck 2025 2026
- metacheck scienceverse Lakens DeBruine automated statistical research manuscript checks modules validation 2026 github
- Böschen JATSdecoder evaluation extraction automated statistical results 2021 1120 percentage statcheck JATSdecoder
- GRIM GRIMMER scrutiny R package reconstruction data statistical forensic tools validation GRIM mean SD Brown Heathers
- ADHD research "statistical reporting errors" ADHD attention deficit hyperactivity disorder
- ADHD research "reporting inconsistencies" p values attention deficit hyperactivity meta research
- autism EIBI research reporting quality systematic review early intensive behavioral intervention individual participant data Rodgers 2021
- automated statistical consistency checking of scientific papers benchmark "statcheck" "GRIM" -site:lakens.github.io
- research integrity statistical inconsistency detection automated checker reported means standard deviation sample sizes clinical trials automated paper statistics checker Carlisle 2025

The search was iterative and selected high-relevance results, without exhaustive database export, dual screening, deduplication or count of unique eligible studies. No claim of absence, priority or completeness follows from it. Some records are preprints, a software website or undergraduate theses, not peer-reviewed evidence. The next stage must search a stable bibliographic index (e.g. PubMed and OpenAlex or Crossref), including synonyms, backwards/forwards citation tracing, repository releases and competing software. Record dates, full exact queries, returned IDs and exclusion reasons; distinguish direct prior art from related evidence.

## Direct overlap and published or reported validation

| Work | Established contribution | Implication |
|---|---|---|
| Nuijten et al. (2016; 2017 validity preprint), statcheck | APA-style test statistic/df/p-value extraction and recomputation; validation against human coding | Already establishes the idea and validation of automated inconsistency checks. The official FAQ reports roughly 60% extraction coverage in typical psychology journals and 96.2–99.9% accuracy for extracted classifications. These have different denominators. Reported sensitivity 85.3–100%, specificity 96–100% depend on settings and assumptions. Do not transfer to ADHD, all statistical tests or v1.6.1 without validation. |
| Nuijten & Wicherts (2024) | Preregistered quasi-experimental comparison of journals implementing statcheck in peer review, over 7,000 articles / 147,000 statistics | Workflow intervention and large-scale audit are not new research ideas. Quasi-experiment is not definitive causal evidence. |
| Böschen (2021), JATSdecoder | Compares extraction and p recomputation with statcheck; uses manual counts from 49 articles and large corpora in PDF and XML | Direct comparator; broadening beyond APA style and comparing extraction algorithms already exist. Evaluation data and scripts are available. Manual counts and matching counts are not necessarily a per-unique-result truth inventory. |
| Böschen (2024), criticism of statcheck | Preprint examining 187 example strings and limitations of the extraction heuristic | Distinguish conditional classification accuracy from coverage. The author's conclusion is a critique, not consensus. |
| Böschen (2026), tableParser | Preprint describing extraction of statistical table contents and footnote encoding, using JATSdecoder for recomputation | Direct comparator for Grendel table extraction. Table extraction alone is not novel. Check actual available version and comparative evaluation before claims. PDF support is more limited. |
| Brown & Heathers (2017), Anaya (2016) and R scrutiny | Mathematical mean/SD granularity checks; scrutiny includes vectorised tests and parameters for item count, rounding and SD conventions | Independent implementation is a software contribution, not new mathematics. Audit applicable inputs, not every mean. Version-pin scrutiny and investigate differences; previous local agreement on 400 synthetic cases is not evidence of real-world detection. |
| Pleunes (2025), Leiden bachelor thesis | LLM-assisted extraction for statcheck and GRIM | Prior art for combining LLM extraction with numerical consistency checks. For GRIM, 20 of 104 flagged means in the restricted set were confirmed (19.2%); this is positive predictive value, though the thesis calls it true positive rate (not sensitivity as conventionally defined). In the expanded subset, 20/117 (17.1%) flags were confirmed. Table extraction, effective sample size linkage and applicability were important difficulties. Single undergraduate thesis, not definitive evidence. |
| Scienceverse Metacheck | Open-source manuscript/repository screening, multiple statistical and research practice checks, statcheck integration, public validation data and automated preprint screening | Strong related project; a generic multi-check dashboard is not new. Its statcheck module's scope and all version-specific module capabilities should be verified, not presumed. Explore extension/collaboration. |
| Li et al. (2026), meta-analysis extraction benchmark | Compares three LLMs and prompting strategies across clinical domains; retrieval omissions remain a problem | Human-in-the-loop data extraction, benchmark design and domain variation already researched. Not an end-to-end mathematical consistency audit. |
| Bolland, Avenell & Grey (2024) | Peer-reviewed narrative review of statistical integrity checks in groups of randomised trials, including participant flow, frequencies and p-values | Broader clinical integrity signals already exist. Do not claim counting or dropout checks as inventions. Design and hypothesis must justify applying these tests. |

## Why the reference standard matters

A check can be correct on extracted statistics yet miss most eligible results. A GRIM calculation can be mathematically correct but applied to a mean with the wrong effective sample size, a composite score or continuous values. An inconsistency may be merely a reporting convention (e.g. p reported as rounded zero), numerical incompatibility, or a decision-changing discrepancy. These are distinct. Grendel's ten exposed 2015 development articles show this distinction but cannot establish general performance. Our high number of unclassified test candidates is a limitation to investigate, not evidence of superior conservatism.

### Proposed research question (not yet a novelty claim)

> To what extent do independently benchmarked statistical audit tools recover genuinely checkable results in psychological research, and how do source format, context linkage, applicability and abstention affect end-to-end error detection and the human verification workload?

Potential contribution: a shared source-anchored reference inventory of unique results plus explicitly documented applicability criteria (e.g. effective n, item count and reporting precision) and per-result error taxonomy, measuring comparative performance across both textual and tabular results. Link errors to the exact source and assess documented disagreement between tools. The reference corpus and analysis could be valuable even if Grendel performs no better than existing approaches.

### Candidate design and decision gates

- Compare statcheck 1.6.1, JATSdecoder, tableParser, relevant Metacheck modules and scrutiny where appropriate. Do not treat tools with different scopes as if all should detect every phenomenon. Report native/default workflows as well as a harmonised same-source comparison where meaningful; pin versions, configurations, input formats and source hashes. Metacheck's use of statcheck is not an independent mathematical replication.
- Freeze calibration vs independent evaluation. Existing ten purposive development articles are exposed. The proposed ten additional 2015 articles are a feasibility sample, not a powered validation study; recruit independent assessors before choosing a sufficiently sized validation sample. Do not examine the 100-article main sample before the prospective registration.
- Two source-only human inventories plus blinded adjudication. Label result identity, location (text/table/footnotes), test type, eligibility, applicability, reference truth and rationale. Separate granularity reference units from NHST reference units; a single count mixing the two is not meaningful. Record missing source regions and unverified assumptions.
- Measure extraction recall and precision; correctness of applicability and linkage; conditional classification sensitivity/specificity and precision (PPV); overall inconsistency recovery including missed and abstained results; verification time and false alerts per article; and decision-change flags separately. Use per-article clustering for uncertainty; report counts and undefined denominators. If positives are too rare for stable estimates, use a separate enriched challenge set, without using it to estimate population prevalence or real-world PPV.
- No arbitrary performance threshold or sample size until the primary endpoint, expected error frequency, workload and precision targets are agreed. No claim of superiority until comparative held-out evidence exists.
- Check whether existing validation datasets or software can serve as a reproducible baseline. Avoid using public development/validation sets that a model or tool was explicitly tuned to as independent holdout.
- Seek feedback from researchers including Böschen, Nuijten and DeBruine/Lakens (Metacheck), without implying they are collaborators. Discuss overlap and unsolved problems, and consider contributing modules to an existing project if that is more scientifically useful.

## ADHD and EIBI

Targeted exploratory searches did not identify a directly comparable field-wide ADHD numerical audit in the retrieved results. This is not proof none exists. A dedicated database search may identify overlapping work.

The existing EIBI evidence syntheses, including Reichow et al. (2018), Rodgers et al. (2021) and a subsequent individual participant data meta-analysis (PMID 41502379), already examine effect estimates and bias. An EIBI audit must not be presented as the first methodological critique or assume a predetermined treatment conclusion. A distinct, prespecified contribution might assess verifiability of reported numerical results, cohort and outcome linkage, and the limits of automated checks for this evidence base. The exact design is not yet resolved.

## References and source status

- Nuijten et al. (2016). The prevalence of statistical reporting errors in psychology (1985–2013). https://doi.org/10.3758/s13428-015-0664-2
- Nuijten et al. (2017). The validity of the tool statcheck in discovering statistical reporting inconsistencies (preprint). https://doi.org/10.31234/osf.io/tcxaj ; official FAQ https://statcheck.io/
- Nuijten & Polanin (2020). Automatically detect statistical reporting inconsistencies to increase reproducibility of meta-analyses. https://doi.org/10.1002/jrsm.1408
- Nuijten & Wicherts (2024). Implementing Statcheck During Peer Review Is Related to a Steep Decline in Statistical-Reporting Inconsistencies. https://doi.org/10.1177/25152459241258945
- Böschen (2021). Evaluation of JATSdecoder as an automated text extraction tool for statistical results in scientific reports. https://doi.org/10.1038/s41598-021-98782-3 ; evaluation code https://github.com/ingmarboeschen/JATSdecoderEvaluation
- Böschen (2024). statcheck is flawed by design and no valid spell checker for statistical results (preprint). https://arxiv.org/abs/2408.07948
- Böschen (2026). Extraction of tabulated statistical results with tableParser (preprint). https://arxiv.org/abs/2603.19756
- Brown & Heathers (2017). GRIM. https://doi.org/10.1177/1948550616673876
- Anaya (2016). GRIMMER (preprint). https://doi.org/10.7287/peerj.preprints.2400v1
- scrutiny official documentation. https://cran.r-project.org/web/packages/scrutiny/vignettes/grimmer.html
- Pleunes (2025). Using AI-Powered Data Extraction to Improve Reproducibility in Scientific Literature. Leiden bachelor thesis. https://theses.liacs.nl/3368 ; full text https://theses.liacs.nl/pdf/2024-2025-PleunesSJStijn.pdf
- Metacheck official project website. https://www.scienceverse.org/metacheck/
- Li, Mathrani & Susnjak (2026). What level of automation is “good enough”? A benchmark of large language models for meta-analysis data extraction. https://www.cambridge.org/core/journals/research-synthesis-methods/article/what-level-of-automation-is-good-enough-a-benchmark-of-large-language-models-for-metaanalysis-data-extraction/2EA4DAFAAC11E76216DC0A512CA29D59
- Bolland, Avenell & Grey (2024). Statistical techniques to assess publication integrity in groups of randomized trials: a narrative review. https://doi.org/10.1016/j.jclinepi.2024.111365
- Reichow et al. (2018). EIBI Cochrane Review. https://doi.org/10.1002/14651858.CD009260.pub3
- Rodgers et al. (2021). Intensive behavioural interventions based on applied behaviour analysis for young children with autism: IPD meta-analysis. https://doi.org/10.1177/1362361320985680
- Clinically Significant Outcomes of Early Intensive Behavioral Intervention for Children With Autism Spectrum Disorders: An Individual Participant Data Meta-Analysis. https://pubmed.ncbi.nlm.nih.gov/41502379/

No scope expansion, protocol changes, data collection, external contact or registration has been performed. This memo is an AI-assisted research scout and needs independent critical assessment.
