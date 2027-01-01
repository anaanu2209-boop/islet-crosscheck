# Islet Crosscheck · Research record

Study 008 · 2027-01-01 · Exploratory reanalysis of a supplied human islet RNA workflow

## Question and contribution

Which programme-level differences deserve independent follow-up when the biological sample is small, and how much of the reported gene-level disagreement can be traced to filters? A false positive can divert a scarce replication budget. An over-strict stability rule can discard a reproducible effect. This study makes both costs visible.

Prior work already covers pseudobulk, mixed models and sensitivity to deletion [3–5, 12–13]. The application gap here is a traceable comparison for this extract, connecting cell aggregation, programme definitions, donor deletions, multiplicity, missing tests and software drift. There is no claim of algorithmic novelty. A test of predictive value belongs in new data.

## Population and provenance

The supplied project points to [GSE200044](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE200044) and human islet multiome measurements [1–2]. The extract labels six normoglycaemia (ND), eight prediabetes (PD) and six type 2 diabetes (T2D) donors. This is cross-sectional. The public summary describes 85,266 cells. Neither the 130,265 merged RNA barcodes nor the 122,423 annotated cells here equal that number. Assay-specific inclusion or different quality controls are possibilities. The reconciliation needs a barcode crosswalk and the original filters. Treat every number below as applying to the supplied extract.

| Verified step | Local evidence | Residual uncertainty |
| --- | --- | --- |
| 20 input libraries → RNA merge | All barcodes, gene IDs and sparse counts agree with the 130,265 × 60,658 matrix | No replay of original read mapping or chromatin analysis |
| Merge → annotation | Final object has 122,423 cells and 44,112 genes | Doublet detection, integration, clustering and labels were inherited |
| Annotation → pseudobulk | 101,272 Alpha/Beta/Delta cells, at least 74 per profile. 3,631 uncertain cells excluded along with other labels. All 60 × 44,112 entries agree, totalling 496,762,788 counts | Donor mapping, cell labels and any selection bias still matter |
| Gene filter → scores | All 1,480,380 filtered entries match. Recomputed log values and 600 scores agree to absolute tolerance 1e−12 | Marker selection and incomplete coverage can bias interpretation |

The RNA merge and final-layer reconstruction are separate checks. The middle stages were not independently reproduced. The merged counts use only the RNA features of the original matrices. The annotated raw layer is summed by matching donor, cell type and group. The stored raw pseudobulk is genes × profiles and needs transposition. The filtered matrix is profiles × genes already. A file suffix suggesting gzip is unreliable, so the loader checks the byte signature. The profile key used to join scores differs from the composite expression label. Both are checked independently. This resolves the downstream ordering question on this snapshot.

## Scores and estimands

For each of three cell types require a gene to have positive counts in at least five donors. Intersect these genes across types, leaving 24,673. Within each profile divide each retained count by the sum of retained counts, multiply by one million and take the natural log of one plus that value. For each fixed marker set take the arithmetic mean over available genes. Match capitalised symbols through version-stripped gene identifiers. The audit reproduces the supplied mapping. Eight programmes have complete coverage. Mitochondrial oxidative phosphorylation (OXPHOS) uses 11 of 15 markers and inflammation uses 5 of 11. An expression score does not measure metabolic flux or disease severity.

In each cell-type view the unit is one person. In the mean view average the three scores within a person with equal weights. The estimand is the difference in marginal mean scores, first group minus second. The three comparisons are T2D−ND, PD−ND and T2D−PD. The supplementary middle contrast is PD − (ND + T2D)/2 using group means. A middle value between endpoints is descriptive. It gives no individual trajectory.

## Statistical checks

1. **Exact label enumeration.** For each fixed view, pool the two groups of donor vectors and enumerate all assignments preserving group sizes. Count absolute mean differences at least as extreme as observed, including the observed assignment and ties within 1e−12. Divide by 924 (six versus six) or 3,003 (six versus eight). The smallest balanced two-sided p is 2/924. Exactness is conditional on exchangeability of the donor vectors under the null. An equal-mean null alone is insufficient under heteroscedasticity [6]. Covariates such as age, sampling conditions, sex, batch and comorbidities may confound group differences. No adjustment for these was attempted.
2. **Uncertainty.** Resample people within each group, keeping all programme values together. Use 5,000 draws per view with NumPy default_rng seed 81483 in fixed group/view order. The 2.5th and 97.5th percentiles are unadjusted pointwise intervals. Small samples and skew can impair coverage. A nonzero interval need not imply a multiplicity-adjusted rejection. Resampling conditions on the supplied labels and fixed score definitions.
3. **Sensitivity.** Delete each donor in the two groups in turn. Recalculate the signed effect, exact test and ten-test BH family. Report the range, number retaining direction and number below 0.05. The gene filter, marker sets, annotation and normalisation stay fixed. The correlated deletions do not give independent replications or a success probability.
4. **Multiplicity.** Compare BH over ten programmes within one fixed view/contrast with BH across all 120 tests [7]. Sort p ascending and take the reverse cumulative minimum of m p(i)/i, capped at one. BY multiplies by the harmonic sum before capping [8]. Dependence across views and shared donors motivates this sensitivity check. BH control needs suitable dependence and valid p-values. BY cannot repair nonexchangeability. The family was explored after seeing the data. The grid excludes historical model and gene-level tests.
5. **Model reconciliation.** The supplied maximum-likelihood models include a random donor intercept. The four-programme trend uses a continuous 0/1/2 score without cell-type effects, with a two-sided Wald test. The ten-programme group test compares categorical group plus cell type to cell type alone by likelihood ratio (2 df). The interaction compares group × cell type to the additive model (4 df). Each family is adjusted separately. In the balanced design, project residuals onto the donor mean direction and two orthogonal within-donor directions. Estimate their variance eigenvalues from the corresponding mean squares using ML denominators n and 2n. Pool at the boundary if the first is smaller. This gives an independent constrained likelihood check. Group and interaction p-values agree within 1e−8, trend p-values within 3e−5. These asymptotic p-values can be fragile at n = 20.

## Findings

### Primary display · T2D minus ND within-person cell-type mean

| Programme | Difference | Pointwise 95% interval | Exact p | BH10 | BH120 | BH10 passes after deletion |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Glycolysis | −0.31434 | [−0.4350, −0.1991] | 0.00216 | 0.02165 | 0.06494 | 12/12 |
| OXPHOS | −0.40107 | [−0.5757, −0.2124] | 0.00649 | 0.03247 | 0.07639 | 7/12 |
| ER stress / UPR | −0.33918 | [−0.5379, −0.1235] | 0.02381 | 0.05952 | 0.11905 | 1/12 |
| Oxidative stress | −0.35941 | [−0.5761, −0.1260] | 0.01732 | 0.05772 | 0.09445 | 2/12 |

All four retain a negative direction across the twelve deletions. None of the 120 grid tests clear BH120 at 5%. No PD versus ND view has a local BH10 pass. The glycolysis PD midpoint departure is +0.08265 [−0.07079, +0.22519]. OXPHOS gives +0.01101 [−0.16289, +0.21225]. These intervals permit departures in either direction. They do not establish equivalence.

### The ER-stress question

ER stress has a fitted ordered slope of −0.16959 per group step with BH4 = 0.00646. The categorical group test has BH10 = 0.05812, and the separate two-group donor permutation has BH10 = 0.05952. With balanced endpoint sizes, the linear slope equals half the endpoint mean difference. The trend does not establish that the middle value lies near the fitted line. Means of 1, 3 and 1 have zero slope but a real middle shift. Both test choice and adjustment scope matter. Apoptosis is another caution. Its interaction BH10 is 0.00594 while the additive group BH10 is 0.36764.

### Gene-level methods and filters

The count model fits a negative binomial model in PyDESeq2 0.5.3 [9–11] to all 20 donors separately for each cell type, retaining genes with counts ≥10 in at least three profiles of that type. The design includes group alone. Use Cook refitting enabled in the model and evaluate the Cook test filter and independent filtering separately in the statistics step at alpha 0.05. Disabling the Cook test filter is distinct from disabling model refitting. The comparison is diagnostic. A less filtered list is not automatically preferable.

| Cell type | Contrast | Supplied calls | Refit calls | Changed status | Refit missing p | Additional missing adjusted p | Welch calls |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Alpha | PD−ND | 30 | 24 | 6 | 66 | 387 | 1 |
| Alpha | T2D−PD | 0 | 0 | 0 | 66 | 0 | 0 |
| Alpha | T2D−ND | 678 | 676 | 2 | 66 | 5404 | 0 |
| Beta | PD−ND | 48 | 48 | 0 | 86 | 0 | 0 |
| Beta | T2D−PD | 3 | 3 | 0 | 86 | 0 | 0 |
| Beta | T2D−ND | 200 | 200 | 4 | 86 | 5163 | 0 |
| Delta | PD−ND | 8 | 8 | 0 | 24 | 2899 | 0 |
| Delta | T2D−PD | 2 | 2 | 0 | 24 | 0 | 1 |
| Delta | T2D−ND | 131 | 131 | 0 | 24 | 1318 | 0 |

At adjusted p < 0.05, 12 gene-by-comparison decisions differ across nine tables. This is a count of decisions, not unique genes. Beta T2D−ND has 200 calls in each table but four changed statuses, with 397 differences in adjusted-value availability. In the default Alpha T2D−ND refit, 66 raw p-values are missing and a further 5,404 lack adjusted values. Disabling the corresponding filters restores those counts. The original environment is unknown. Repeating all fits with the legacy design argument under the same pinned environment returned identical aggregate files. The cause of the original discrepancy remains unresolved.

The Welch sensitivity analysis compares donor means of natural log1p CPM with unequal variances and maps undefined p-values to one before BH over 24,673. Its supplied column labelled log2FC actually equals the difference of means on this natural-log scale. It is not the model's log2 fold change. Recomputed effects, p-values and BH values match all nine Welch tables. Reapply BH separately to supplied raw p-values on common finite genes for T2D−ND. Alpha has 519 count-model calls versus zero Welch among 19,902. Beta has 155 versus zero among 20,499. Delta has 122 versus zero among 13,587. Different tested sets alone cannot explain these gaps. This comparison does not establish which estimator is right. The gene analyses are separate exploratory families.

## Scope for a thesis

A feasible MSc tests whether deletion stability improves the external consistency of a shortlist while preserving yield. A larger project tests this across centres, platforms and dependence structures. Freeze the discovery and replication cohorts, coverage rules and evaluation criteria before testing. Do not promote the pilot as replication, diagnosis or evidence of a causal pathway. Recheck primary literature, usage rights, consent and attribution before a manuscript.

## Claim and source map

These references support the design and limitations. The numerical results come from the local audit recorded in `data/evidence.json`. For the private inputs an authorised reviewer must compare the local source inventory. Search reviewed 2027-01-01. This is a targeted search, not a systematic review.

1. **Cohort.** GEO · GSE200044. [Human islet multiome series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE200044). The public summary gives 85,266 cells and 20 donors. Verify the exact inclusion set before comparing studies.
2. **Biology.** Wang et al. · Nature Genetics, 2023. [Genetics, multiomics and beta-cell dysfunction](https://www.nature.com/articles/s41588-023-01397-9). Context for the biological question. This RNA-only audit cannot reproduce regulatory or genetic conclusions.
3. **Design.** Squair et al. · Nature Communications, 2021. [Confronting false discoveries in single-cell differential expression](https://www.nature.com/articles/s41467-021-25960-2). Compare approaches that preserve biological replication. A large cell count does not rescue a small donor count.
4. **Counterpoint.** Zimmerman et al. · Nature Communications, 2021. [A practical solution to pseudoreplication bias in single-cell studies](https://www.nature.com/articles/s41467-021-21038-1). Mixed models can exploit cell information that pooling loses. Method choice deserves a benchmark.
5. **Sensitivity.** Shiffman, Giordano & Broderick · Preprint, 2023. [Could dropping a few cells change the takeaways from differential expression?](https://arxiv.org/abs/2312.06159). Related sensitivity work covers differential expression. Here the deletion unit is a whole donor and the score definition stays fixed.
6. **Inference.** Chung & Romano · 2013. [Exact and asymptotically robust permutation tests](https://arxiv.org/abs/1304.5939). An unstudentized permutation test needs an exchangeable null for exactness. Unequal variances can matter.
7. **Multiplicity.** Benjamini & Hochberg · 1995. [Controlling the false discovery rate](https://rss.onlinelibrary.wiley.com/doi/abs/10.1111/j.2517-6161.1995.tb02031.x). Defines the step-up procedure. A family chosen after seeing results weakens a confirmatory interpretation.
8. **Dependence.** Benjamini & Yekutieli · 2001. [False discovery rate control under dependency](https://www.jstor.org/stable/2674075). Motivates the more conservative harmonic penalty for arbitrary dependence among valid tests.
9. **Software.** Muzellec et al. · Bioinformatics, 2023. [PyDESeq2 for bulk RNA-seq](https://pubmed.ncbi.nlm.nih.gov/37669147/). Negative binomial modelling in Python. Track the version, model and per-gene decisions.
10. **Implementation.** PyDESeq2 · API. [DeseqStats and its filter switches](https://pydeseq2.readthedocs.io/en/stable/generated/pydeseq2.ds.DeseqStats.html). Check cooks_filter, independent_filter and alpha. The executable analysis pins version 0.5.3.
11. **Interpretation.** Bioconductor · DESeq2 vignette. [Outliers, independent filtering and missing test results](https://bioconductor.org/packages/release/bioc/vignettes/DESeq2/inst/doc/DESeq2.html). Provides the conceptual distinctions. Use the actual Python refit to count affected tests.
12. **Comparator.** Bioconductor · muscat. [Differential state analysis](https://bioconductor.org/packages/release/bioc/vignettes/muscat/inst/doc/analysis.html). A multi-sample framework for a future comparison across cell types and methods.
13. **Comparator.** dreamlet · Reference. [Differential expression for each assay](https://diseaseneurogenomics.github.io/dreamlet/reference/dreamlet.html). Consider a precision-weighted alternative for varying cell counts and repeated measures.
