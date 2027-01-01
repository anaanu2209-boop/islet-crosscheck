# Proposed protocol · Does a stability screen improve replication?

**Draft for review, 2027-01-01.** This is a prospective proposal motivated by a post hoc pilot. It has not been registered or tested externally.

### MSc question and population

A research group has resources to follow up a small number of expression programmes in adult human pancreatic islets. In two independent cohorts with compatible RNA assays and comparable eligibility, does demanding stability to single-donor deletion increase directional agreement in the second cohort? Review donor eligibility, sampling, consent, data rights, ND/T2D definitions and possible overlap with the current pilot. Exclude duplicated donors across studies. Check the sample frame before accessing outcome summaries.

### Freeze before evaluation

1. Use a new discovery cohort and independent replication cohort. Reserve this pilot for method development. Have a second reviewer verify the target assay, donor IDs, cell-type ontology, release versions and group definitions. Freeze the ten programme definitions from the authorised scoring source with a versioned manifest. Do not infer missing markers from aggregate scores.
2. Lock RNA-only pooling by donor and Alpha/Beta/Delta, minimum 50 cells per profile, all three profiles required and at least five positive donor profiles per cell type for a gene. Fix the discovery gene universe and require matching assay coverage and marker identities in replication. Report exclusions and differential missingness by group. If a population lacks adequate matching coverage, mark it ineligible instead of changing the programme. No downstream outcome-based relabelling.
3. Compute log1p CPM over that frozen universe, average mapped markers and then cell-type scores within each donor. Target T2D minus ND only. Compare the same set of ten raw tests under both rules. Audit exchangeability and overlap of prespecified covariates. If severe imbalance or complete confounding remains, pause the confirmatory analysis and redesign before outcomes. For a larger sample prespecify Monte Carlo permutations, draws, plus-one correction and seed if exact enumeration is infeasible.
4. Baseline selects BH10 < 0.05. Stability adds a same-direction and BH10 < 0.05 requirement after every single discovery-donor deletion with feature definition fixed. The selected lists are nested. Replication success means a matching sign and an absolute replication difference ≥0.15 natural-log score units. The magnitude is a proposed practical threshold, without established clinical meaning.

### Endpoints and stopping rule

Primary endpoint is precision difference, stable minus baseline. Precision is successes divided by selected programmes. Report candidate counts, success counts and yield ratio (stable count divided by baseline count). Empty lists make the comparison inconclusive. Report the result of every programme and the number of distinct decisions. A single extra success in a short list is a large change in precision.

Proposed success requires improvement ≥0.10, lower bound of a paired 95% bootstrap interval above zero and yield ratio ≥0.50. Resample whole donors within cohort and group, preserve all programmes together, rerun selection and evaluation in each of 5,000 draws and report how often either list is empty. Do not claim success if more than 5% of draws are undefined. This interval is a proposed sensitivity measure subject to nonregular selection. Simulate calibration before relying on it.

Before registration, simulate null, weak and strong correlated programmes over plausible donor counts, cell-type variability and batch imbalance. Include a middle-only shift as a negative control for the linear trend. Estimate type-I error, power, selection frequency, interval coverage, and the probability of empty lists. Choose sample sizes before acquiring the independent data. If plausible sample sizes cannot give adequate performance, limit the MSc to a feasibility audit. No optional stopping. Analyse the locked replication data once and report negative results.

### PhD direction

Repeat independently across centres with leave-one-centre-out evaluation. Compare count models, precision weighting and hierarchical approaches under realistic heterogeneity and coverage loss. Separate assay shifts from label shifts. Benchmark donor aggregation against cell-level mixed models with appropriate random effects. Use an ethics and statistical review before accessing or linking records. No donor-level release. An audit of an existing dataset does not confer reuse rights.
