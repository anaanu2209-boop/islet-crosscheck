# 008 · Islet Crosscheck

2027-01-01 · Working exploratory research app · No thesis or external validation approved

## Start here

The project asks which programme changes in a human islet cohort remain credible enough to investigate. A reviewer can inspect the consequences of treating donors as the independent unit, changing the number of tests, or altering gene-level filters. This is one integrated analysis with three linked checks. They depend on the same profiles and address different failure modes.

Read [the research record](RESEARCH.md), particularly **Population and provenance**, **Findings** and **Gene-level methods and filters**. In a standalone implementation, open its root in Codex and type **`setup`** to launch, or **`resume`** to reconstruct the project state. The terminal equivalent for the launch is `python3 tools/setup.py`. The experiment defaults to http://127.0.0.1:8778/islets/poc. No private inputs, other study, global agent, chat history or auth session are needed to run it.

## Evidence to preserve

* 20 donors in 6 ND, 8 PD and 6 T2D groups. The group comparisons are observational. All 20 RNA input matrices matched the merged layer. The final annotation was inherited. Re-aggregating 101,272 selected cells reproduced 2,646,720 raw matrix entries and all 600 programme scores.
* The mean-view T2D−ND glycolysis effect is −0.31434. Both glycolysis and OXPHOS pass a local ten-programme BH rule. They pass 12/12 and 7/12 deletion checks respectively. None pass BH across the full 120 tests. The PD group is cross-sectional. A middle mean cannot establish progression.
* ER stress gives 0.00646 in an ordered trend family, 0.05812 in a categorical group family and 0.05952 in the endpoint pairwise family. These are separate hypotheses and adjustments.
* Across nine count analyses the rerun changed 12 gene-by-comparison decisions. Beta T2D−ND still gives 200 calls but four differ. Retain both versions. The Welch analysis uses a natural-log score difference even though its source column suggests log2. Model and software choices matter.

## Decisions · 2027-01-01

The owner requested a portable, independent Python project with an interactive experiment, research depth, Docker, a one-word guided start and easy transfer. The project name, single integrated design, equal cell-type weighting, sensitivity grid and thresholds were implementation choices. We preferred transparent aggregate comparisons over a patient predictor because of the sample size and observational design. Raw files and transcript stay private. A separate reproducibility audit is required before republishing any results.

## What is reproducible

The repository includes the offline analysis, environment pins, aggregate data, Python API, browser client, automated tests, six guided runs, Docker and CI, plus a research brief and proposed protocol. Offline tests verify all 120 local and global adjusted values against the snapshot. The browser test covers desktop and mobile, controls, URLs and both downloads. Refitting has a separate access requirement. It uses the authorised original files and should write into a fresh scratch directory. A snapshot comparison cannot establish that the source labels are correct.

## Next action

**Reconcile the inclusion sets first.** Obtain the original RNA and multiome quality-control filters and the authorised barcode inclusion manifest for the public 85,266-cell summary. Compare it by stage against 130,265 merged RNA barcodes and 122,423 annotated cells. Record aggregate overlaps and reasons for exclusions. Stop any exact-replication claim if these cannot be reconciled. In parallel recover the original Python environment and rerun the nine gene contrasts under controlled versions. No owner has been assigned.

For independent research, prespecify a donor-level replication protocol and evaluate whether selection stability improves external agreement without an unacceptable loss of yield. Thresholds are proposals. Review ethical requirements, permissions, data terms, authorship and licensing before any wider distribution.

## Restart prompt

> Read the handoff and research record, then verify the current implementation against its context and tests. State the objective, evidence, failures and open questions with file locations. Distinguish observed pilot findings from the external validation proposal. Work on the first unresolved inclusion check only if the required local inputs are available. Otherwise state exactly what evidence is missing and prepare a comparison plan. Keep all records private. Record new results, negative findings and the next action before stopping.
