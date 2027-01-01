"""Generate the fixed aggregate evidence. No free-form input or sample-level output."""
import argparse
import json
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm, ttest_ind, false_discovery_control as bh

from common import inputs, require, save, TYPES, GROUPS, PAIRS, DE
from audit import score

SEED = 81483
B = 5000


@lru_cache(None)
def allocations(n, m):
    choices = np.array(list(combinations(range(n+m), n)))
    weights = np.full((len(choices), n+m), -1/m)
    weights[np.arange(len(choices))[:, None], choices] = 1/n
    return weights


def perm(a, b):
    effect = a.mean(0)-b.mean(0)
    sims = allocations(len(a), len(b)) @ np.vstack([a, b])
    return effect, (np.abs(sims) >= np.abs(effect)-1e-12).mean(0)


def explore(block, names, rng):
    boot = {k: v[rng.integers(len(v), size=(B, len(v)))].mean(1) for k, v in block.items()}
    means = {k: v.mean(0) for k, v in block.items()}
    middle = means["PD"] - (means["ND"]+means["T2D"])/2
    mid_range = np.quantile(boot["PD"]-(boot["ND"]+boot["T2D"])/2, [.025, .975], axis=0)
    profiles = {}
    for i, name in enumerate(names):
        u, v, w = [means[g][i] for g in GROUPS]
        profiles[name] = dict(means=[u,v,w], middle=middle[i], midLo=mid_range[0,i],
                              midHi=mid_range[1,i], between=bool(min(u,w)<v<max(u,w)))
    records = {}
    for a, b in PAIRS:
        x, y = block[a], block[b]
        low, high = np.quantile(boot[a]-boot[b], [.025,.975], axis=0)
        diff, p = perm(x,y)
        deleted = [perm(np.delete(x,i,0), y) for i in range(len(x))]
        deleted += [perm(x, np.delete(y,i,0)) for i in range(len(y))]
        effects, pv = map(np.stack, zip(*deleted))
        qs = bh(pv, axis=1)
        qs_full = bh(p)
        data = {}
        for i, name in enumerate(names):
            data[name] = dict(effect=diff[i], low=low[i], high=high[i], p=p[i],
                              q=qs_full[i], looLow=effects[:,i].min(), looHigh=effects[:,i].max(),
                              same=int((np.sign(effects[:,i])==np.sign(diff[i])).sum()),
                              retained=int((qs[:,i]<.05).sum()))
        records[a+"-"+b] = dict(n=len(deleted), assignments=len(allocations(len(x),len(y))), data=data)
    return dict(profiles=profiles, contrasts=records)


def study(frame, names):
    rng = np.random.default_rng(SEED)
    cube = {}
    for g in GROUPS:
        part = frame.loc[frame.Group == g]
        blocks = [part[part.cell_type == c].set_index("donor")[names].sort_index() for c in TYPES]
        require(all(blocks[0].index.equals(b.index) for b in blocks), "Pairing")
        cube[g] = np.stack(blocks, axis=1)
    views = {"Mean": explore({g:b.mean(1) for g,b in cube.items()}, names, rng)}
    for i,c in enumerate(TYPES):
        views[c] = explore({g:b[:,i,:] for g,b in cube.items()}, names, rng)
    entries = [row for view in views.values() for pair in view["contrasts"].values()
               for row in pair["data"].values()]
    for row,q in zip(entries, bh([row["p"] for row in entries])):
        row["globalQ"] = q
    return views, cube


def profile_ll(resid):
    # Balanced random intercept model. Eigenvalues along donor mean and two contrasts.
    n,k = resid.shape
    between = k * np.square(resid.mean(1)).sum()
    within = np.square(resid - resid.mean(1, keepdims=True)).sum()
    v, u = between/n, within/(n*(k-1))
    if v < u:
        v = u = (between+within)/(n*k)
    return -n*(np.log(v)+(k-1)*np.log(u))/2, v


def models(root, cube, names):
    trend = pd.read_csv(root/"component_program_analysis/csv/component_program_overall_disease_trends.csv",
                        index_col="Program")
    test = pd.read_csv(root/"gene_program_statistics/csv/mixed_effects_program_results.csv",
                       index_col="program")
    for table,p,q in [(trend,"p_value","FDR"),(test,"disease_p","disease_FDR"),
                      (test,"interaction_p","interaction_FDR")]:
        np.testing.assert_allclose(bh(table[p].to_numpy()), table[q], atol=1e-12)
    out = {}
    for j,name in enumerate(names):
        by = [cube[g][:,:,j] for g in GROUPS]
        y = np.vstack(by)
        t = np.repeat(np.arange(len(GROUPS)), list(map(len,by))).astype(float)
        t -= t.mean()
        group = np.concatenate([np.full(len(b), b.mean()) for b in by])
        null = y - y.mean(0)
        adj = null - (group-y.mean())[:,None]
        full = np.vstack([b-b.mean(0) for b in by])
        ll0, ll1, ll2 = [profile_ll(r)[0] for r in (null,adj,full)]
        row = test.loc[name]
        result = dict(groupP=row.disease_p, groupQ=row.disease_FDR, interactionQ=row.interaction_FDR,
                      checkGroupP=chi2.sf(2*(ll1-ll0),2), checkInteractionP=chi2.sf(2*(ll2-ll1),4),
                      interactionP=row.interaction_p)
        if name in trend.index:
            tr = trend.loc[name]
            slope = (t @ y.mean(1))/(t@t)
            _,v = profile_ll(y-y.mean()-slope*t[:,None])
            se = np.sqrt(v/(y.shape[1]*(t@t)))
            result.update(slope=tr.Coefficient, trendP=tr.p_value, trendQ=tr.FDR,
                          checkSlope=slope, checkTrendP=2*norm.sf(abs(slope/se)))
        out[name] = result
    return out


def welch(root, meta, genes, log, runs):
    for c in TYPES:
        for a,b in PAIRS:
            name = f"{c}_{a}_vs_{b}"
            x,y = [log[(meta.Group == g) & (meta.cell_type == c)] for g in (a,b)]
            raw = ttest_ind(x,y,equal_var=False).pvalue
            valid = np.isfinite(raw)
            pv = np.where(valid, raw, 1.)
            q = bh(pv)
            diff = x.mean(0)-y.mean(0)
            src = pd.read_csv(root/DE/("step19_sensitivity_"+name+".csv"),
                              index_col="gene_symbol").loc[genes.gene_symbol]
            for a1,b1 in ((pv,src.p_value),(q,src.FDR),(diff,src.log2FC_a_vs_b)):
                np.testing.assert_allclose(a1,b1,atol=1e-10,rtol=1e-9)
            d = pd.read_csv(root/DE/"step20_pydeseq2"/(name+".csv"),index_col="gene")
            ids = genes.set_index("gene_symbol").index.get_indexer(d.index)
            require((ids>=0).all(), "Unknown gene")
            keep = valid[ids] & d.pvalue.notna().values
            wi = ids[keep]
            dc = bh(d.pvalue.values[keep]) < .05
            wc = bh(pv[wi]) < .05
            runs[name].update(welch=int((q<.05).sum()), undefined=int((~valid).sum()),
                              shared=len(wi), commonCount=int(dc.sum()), commonWelch=int(wc.sum()),
                              intersection=int((dc & wc).sum()))
    return runs


def build(source, scratch, output):
    root, meta, genes, counts, log = inputs(source)
    frame, coverage = score(source, root, meta, genes, log)
    audit = json.loads((scratch/"audit.json").read_text())
    audit["merge"] = json.loads((scratch/"merge.json").read_text())
    require(coverage == audit["coverage"] and audit["counts"] == int(meta.total_raw_counts.sum()),
            "Rebuild audit first")
    views, cube = study(frame, list(coverage))
    mixed = models(root, cube, list(coverage))
    runs = {}
    for cell in TYPES:
        runs.update(json.loads((scratch/(cell+".json")).read_text()))
    save(output, dict(version=1, seed=SEED, replicates=B, audit=audit, views=views,
                      models=mixed, de=welch(root, meta, genes, log, runs)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("source","scratch","output"):
        ap.add_argument(key, type=Path)
    p = ap.parse_args()
    build(p.source, p.scratch, p.output)
