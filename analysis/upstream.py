"""Validate RNA-only merge against all 10x inputs by value and labelled position."""
import argparse
import gzip
from pathlib import Path

import h5py
import numpy as np
from scipy.sparse import csr_matrix
from scipy.io import mmread
from threadpoolctl import threadpool_limits

from common import require, save


def check(source):
    folders = sorted(p for p in (source/"10x_filtered_matrix").iterdir() if p.is_dir())
    with h5py.File(source/"merged_raw.h5ad","r") as h:
        x = h["X"]
        require(x.attrs["encoding-type"] == "csr_matrix", "Need CSR")
        n, width = map(int, x.attrs["shape"])
        bars = h["obs/_index"].asstr()[:]
        genes = h["var/gene_ids"].asstr()[:]
        ptr = x["indptr"][:]
        offset = 0
        for i,folder in enumerate(folders):
            with gzip.open(folder/"barcodes.tsv.gz","rt") as stream:
                ids = [line.strip()+"-"+folder.name for line in stream]
            end = offset+len(ids)
            require(list(bars[offset:end]) == ids, "Barcode order")
            with gzip.open(folder/"features.tsv.gz","rt") as stream:
                features = [line.rstrip().split("\t") for line in stream]
            rna = [i for i,row in enumerate(features) if row[2]=="Gene Expression"]
            require([features[i][0] for i in rna] == list(genes), "Feature order")
            block = ptr[offset:end+1]
            region = slice(block[0],block[-1])
            saved = csr_matrix((x["data"][region], x["indices"][region], block-block[0]),
                               shape=(len(ids), width))
            with gzip.open(folder/"matrix.mtx.gz","rb") as stream, threadpool_limits(limits=3):
                matrix = mmread(stream).tocsr()[rna].T.tocsr()
            require(matrix.shape == saved.shape and (matrix != saved).nnz == 0, "RNA counts differ")
            del matrix, saved
            offset = end
            print(i+1, "libraries verified", flush=True)
        require(offset==n, "Incomplete")
        return dict(libraries=len(folders), barcodes=n, genes=width, entries=n*width)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    save(args.out/"merge.json", check(args.source))
