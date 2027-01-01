# Aggregate snapshot · version 1

`evidence.json` holds one locally generated, de-identified aggregate analysis. No per-person matrix or per-gene list is included. The supplied collection associates the data with [GSE200044](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE200044). Public identifiers alone do not prove identical inclusion, reproducibility or downstream reuse rights. Preserve privacy, obtain permission for raw access, and review the terms and authorship before external release. No license is granted for external resources here.

| Key | Meaning and origin |
| --- | --- |
| `audit.merge` | Verified RNA merge dimensions and library count |
| `audit` | Independent final-layer pseudobulk checks, group sizes, coverage as matched/requested. Counts refer to the unfiltered pseudobulk |
| `views` | Mean, Alpha, Beta, Delta. Profiles contain ND/PD/T2D means, strict between indicator, midpoint departure and its 95% interval |
| `contrasts` | First group minus second. `n` counts donors in this pair. `assignments` is the number of label allocations |
| `data` per contrast | Score difference, percentile limits, exact p, local `q`, global `globalQ`, deletion extrema, same-direction and local-pass counts |
| `models` | Supplied p and adjusted values with separate balanced-likelihood checks. Trend fields absent outside the four selected programmes |
| `de` | Counts, missing p and adjusted p, supplied and rerun versions, four filter combinations, maximum absolute errors on mutually observed entries, availability changes and Welch comparison |
| `seed` and `replicates` | Bootstrap random seed and draw count. No randomness at runtime |

`provided` uses the supplied count table. `default`, `noCook`, `noFilter` and `neither` use the refit. `noQ` includes missing raw p. `qOnly` counts additional missing adjusted values. `hitMismatch` counts changed decisions at 5% after adjustment. `commonCount` and `commonWelch` use BH recalculated separately on the same common finite subset using the supplied tables and verified Welch replay.

The API rejects repeated or unknown parameters. At `GET /api/islets` use `cell`, `pair`, `family`, `focus` and `gene` from `choices`. The server adds `adjusted` and `passes` to each row, `passed` for the displayed ten, and `familyPassed` for the chosen family. Filter and mixed-model summaries are fixed. See [methods](../RESEARCH.md) and [regeneration](../analysis/README.md).
