"""Fit one model per cell type. Evaluate both post-fit switches factorially."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats
from common import inputs, save, require, DE, TYPES, PAIRS


def summarize(frame):
    return dict(noP=int(frame.pvalue.isna().sum()), noQ=int(frame.padj.isna().sum()),
                hits=int((frame.padj < .05).sum()))


def refit(source, cell, workers):
    root, meta, genes, counts, _ = inputs(source)
    mask = meta.cell_type == cell
    c = pd.DataFrame(counts[mask], columns=genes.gene_symbol)
    c.index = (meta.donor + "_" + meta.cell_type)[mask].tolist()
    c = c.loc[:, (c >= 10).sum(axis=0) >= 3]
    design = pd.DataFrame({"condition": meta.Group[mask].tolist()}, index=c.index)
    model = DeseqDataSet(counts=c, metadata=design, design="~condition", refit_cooks=True,
                         n_cpus=workers, quiet=True)
    model.deseq2()
    results = {}
    for a, b in PAIRS:
        name = f"{cell}_{a}_vs_{b}"
        original = pd.read_csv(root / DE / "step20_pydeseq2" / (name+".csv"), index_col="gene")
        require(original.index.is_unique and set(original.index) == set(c.columns), "DE gene set")
        row = {"genes": len(c.columns), "provided": summarize(original)}
        for key, cook, independent in [("default", True, True), ("noCook", False, True),
                                       ("noFilter", True, False), ("neither", False, False)]:
            stat = DeseqStats(model, contrast=["condition", a, b], alpha=.05,
                              cooks_filter=cook, independent_filter=independent,
                              n_cpus=workers, quiet=True)
            stat.summary()
            df = stat.results_df.loc[original.index]
            row[key] = summarize(df)
            if key == "default":
                for col in ("pvalue", "padj", "log2FoldChange"):
                    row[col+"MaxError"] = float((df[col] - original[col]).abs().max())
                    row[col+"MissingMismatch"] = int((df[col].isna() != original[col].isna()).sum())
                row["hitMismatch"] = int(((df.padj < .05) != (original.padj < .05)).sum())
                row["qOnly"] = int((df.padj.isna() & df.pvalue.notna()).sum())
                baseline = df.copy()
            elif key == "noFilter":
                row["qRestored"] = int((baseline.padj.isna() & df.padj.notna()).sum())
            elif key == "noCook":
                row["pRestored"] = int((baseline.pvalue.isna() & df.pvalue.notna()).sum())
        results[name] = row
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("cell", choices=TYPES)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    save(args.out / (args.cell + ".json"), refit(args.source, args.cell, args.workers))
