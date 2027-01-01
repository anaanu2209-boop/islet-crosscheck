# Authorised offline audit

Regular startup uses only the reviewed aggregate snapshot. The commands below need legitimate access to the supplied local project, including its derived tables and marker definitions. Downloading the public study alone does not supply those files. Never put the input folder, intermediate fits or logs inside the checkout, Docker build or published archives.

From the repository root use Python 3.12 in an isolated environment. The original audit used macOS ARM64, Python 3.12.3 and `analysis/requirements.txt`. The runtime uses its own separate short requirements file. BLAS, CPU architecture, optimisation and package versions can affect refits.

```sh
set -eu
: "${SOURCE:?Set SOURCE to the authorised input directory}"
W=$(mktemp -d)
python3.12 -m venv "$W/venv"
P="$W/venv/bin/python"
"$P" -m pip install -r analysis/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
"$P" analysis/checks.py
"$P" analysis/upstream.py "$SOURCE" "$W"
"$P" analysis/audit.py "$SOURCE" "$W"
for cell in Alpha Beta Delta
do
  "$P" analysis/refit.py "$SOURCE" "$W" "$cell"
done
"$P" analysis/build.py "$SOURCE" "$W" "$W/evidence.json"
diff -u data/evidence.json "$W/evidence.json"
```

* `upstream.py` verifies all 10x RNA matrix entries and labels against the merged raw H5AD, one library at a time. Budget several GB RAM. It never consumes patient clinical columns.
* `audit.py` uses a chunked sparse reconstruction of the final count layer, checks matrix orientation and label order via `common.py` and reads the marker literal from the scoring script with Python AST. Upstream scripts are evidence, never executed. The intermediate QC and clustering are outside the replay.
* `refit.py` fits each cell type once and evaluates all three contrasts and four filter settings. For a design-interface check, use a temporary copy with `design_factors="condition"` in place of `design="~condition"` under this same pinned version. The original rerun gave identical summary files.
* `build.py` uses exact allocations, group bootstrap, donor deletion, likelihood decomposition, BH and Welch replay to assemble evidence. The fixed scratch directory must belong to one immutable input snapshot. A mismatch or label error should fail closed. Never mix scratch files from different collections.
* `checks.py` and the repository unit tests are safe without source inputs. The former requires the scientific environment. It tests direct enumeration, sign reversal, constants, ties and a variance boundary.

Compare exact counts, feature coverage, missingness patterns and threshold decisions first. Review floating-point differences explicitly. Record nontrivial discrepancies and environment details before replacing any snapshot. Re-run offline and Docker tests and update the research, decisions, sources, onboarding cases, brief and context after review. The analysis can reveal sensitive information if a library reports an exception. Review local logs before sharing.
