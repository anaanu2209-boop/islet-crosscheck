"""Independently aggregate the annotated CSR count layer, then replay scoring."""
import argparse
import ast
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from common import inputs, save, require, matrix, GROUPS, TYPES


def rebuild(source, root, meta, genes, counts):
    ann = pd.read_csv(root / "csv/pseudobulk_genes.csv")
    raw = matrix(root / "matrices/pseudobulk_raw_counts.mtx.gz").T
    with h5py.File(source / "celltype_annotated_final.h5ad", "r") as h:
        def labels(column):
            obj = h["obs/" + column]
            indices = obj["codes"][:]
            require(indices.min() >= 0, "Unlabelled observation")
            return obj["categories"].asstr()[:][indices]

        count = h["layers/counts"]
        require(count.attrs["encoding-type"] == "csr_matrix", "Expected CSR layer")
        size, width = map(int, count.attrs["shape"])
        for field, col in (("_index", "gene_symbol"), ("gene_ids", "gene_id")):
            require(list(h["var/" + field].asstr()[:]) == ann[col].tolist(), "Variable order")
        keys = list(zip(meta.donor, meta.cell_type, meta.Group))
        lookup = {key: i for i, key in enumerate(keys)}
        donor, cell, group = map(labels, ("donor", "cell_type", "Group"))
        target = np.array([lookup[d, c, g] if c in TYPES else -1
                           for d, c, g in zip(donor, cell, group)])
        np.testing.assert_array_equal(np.bincount(target[target >= 0]), meta.n_cells.values)
        recovered = np.zeros((len(meta), width), dtype=np.int64)
        ptr = count["indptr"][:]
        for i in range(0, size, 4096):
            rows = target[i:i+4096]
            block = ptr[i:i+len(rows)+1]
            region = slice(block[0], block[-1])
            x = count["data"][region]
            require(np.isfinite(x).all() and (x >= 0).all() and (x == x.round()).all(),
                    "Raw layer is not counts")
            chunk = csr_matrix((x.astype(np.int64), count["indices"][region], block-block[0]),
                               shape=(len(rows), width))
            kept = np.flatnonzero(rows >= 0)
            pooling = csr_matrix((np.ones(len(kept), dtype=np.int64), (rows[kept], kept)),
                                 shape=(len(meta), len(rows)))
            recovered += (pooling @ chunk).toarray()
    np.testing.assert_array_equal(recovered, raw)
    np.testing.assert_array_equal(raw.sum(axis=1), meta.total_raw_counts.values)
    keep = np.logical_and.reduce([(raw[meta.cell_type == c] > 0).sum(axis=0) >= 5 for c in TYPES])
    require(ann.loc[keep, "gene_id"].tolist() == genes.gene_id.tolist(), "Gene selection")
    np.testing.assert_array_equal(raw[:, keep], counts)
    return dict(cells=size, used=int((target >= 0).sum()), uncertain=int((cell == "Uncertain").sum()),
                genes=width, kept=int(keep.sum()), counts=int(raw.sum()), minCells=int(meta.n_cells.min()),
                profiles=len(meta), matchedEntries=int(raw.size), filteredEntries=int(counts.size),
                donors={g: int(meta[meta.Group == g].donor.nunique()) for g in GROUPS})


def score(source, root, meta, genes, log):
    tree = ast.parse((source / "gene_program_scoring.py").read_text())
    definitions, = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                    and any(getattr(t, 'id', '') == "GENE_PROGRAMS" for t in node.targets)]
    names = list(definitions)
    stored = pd.read_csv(root / "gene_program_analysis/csv/gene_program_scores.csv")
    keys = ["profile_id", "donor", "Group", "cell_type"]
    matched = meta[keys].merge(stored, on=keys, validate="1:1", how="left")
    require(len(meta) == len(stored), "Profiles missing")
    lookup = {}
    first = {}
    for i, row in genes.iterrows():
        code = row.gene_id.strip().upper().split(".")[0]
        lookup.setdefault(row.gene_symbol.upper().strip(), first.setdefault(code, i))
    values, coverage = {}, {}
    for name, symbols in definitions.items():
        positions = [lookup[s.upper().strip()] for s in symbols if s.upper().strip() in lookup]
        require(positions, "Empty programme")
        values[name] = log[:, positions].mean(axis=1)
        coverage[name] = [len(positions), len(symbols)]
    frame = pd.DataFrame(values)
    np.testing.assert_allclose(frame.values, matched[names].values, atol=1e-12, rtol=0)
    return pd.concat([meta[keys], frame], axis=1), coverage


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    root, meta, genes, counts, log = inputs(args.source)
    _, coverage = score(args.source, root, meta, genes, log)
    print("Scores match", coverage, flush=True)
    audit = rebuild(args.source, root, meta, genes, counts)
    save(args.out / "audit.json", dict(audit, coverage=coverage))
    print(audit)
