"""Private-input readers. Never execute upstream scripts or emit individual rows."""
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import mmread

TYPES = ("Alpha", "Beta", "Delta")
GROUPS = ("ND", "PD", "T2D")
PAIRS = (("PD", "ND"), ("T2D", "PD"), ("T2D", "ND"))
DE = "gene_program_analysis/differential_expression"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def matrix(path):
    with path.open("rb") as stream:
        compressed = stream.read(2) == b"\x1f\x8b"
    with (gzip.open if compressed else open)(path, "rb") as stream:
        x = mmread(stream).toarray()
    require(np.isfinite(x).all() and (x >= 0).all() and (x == x.round()).all(), "Invalid counts")
    return x.astype(np.int64)


def inputs(source):
    root = Path(source) / "pseudobulk_analysis"
    x = root / "filtered_normalized"
    meta = pd.read_csv(root / "csv/pseudobulk_metadata.csv")
    ids = meta.donor + "_" + meta.cell_type
    genes = pd.read_csv(x / "filtered_genes.csv")
    counts = matrix(x / "filtered_raw_counts.mtx.gz")
    log = pd.read_csv(x / "normalized_logCPM.csv", index_col=0)
    require(ids.is_unique and meta.profile_id.is_unique and genes.gene_symbol.is_unique
            and genes.gene_id.is_unique, "Duplicate labels")
    require(ids.tolist() == list(log.index) and genes.gene_id.tolist() == list(log.columns),
            "Expression label mismatch")
    require(counts.shape == log.shape and (counts.sum(axis=1) > 0).all(), "Shape or library")
    np.testing.assert_allclose(np.log1p(counts / counts.sum(axis=1)[:, None] * 1e6),
                               log.values, rtol=0, atol=1e-12)
    require(meta.groupby("donor").Group.nunique().eq(1).all() and set(meta.Group) == set(GROUPS)
            and set(meta.cell_type) == set(TYPES) and len(meta) == 3 * meta.donor.nunique(),
            "Need complete matched profiles")
    return root, meta, genes, counts, log.values
