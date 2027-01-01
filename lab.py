"""Read aggregate measurements and recalculate multiplicity for the chosen family."""
import json
from math import fsum
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STUDY = json.loads((ROOT/"data/evidence.json").read_text())
VIEWS = STUDY["views"]
NAMES = tuple(STUDY["models"])
OPTIONS = {"islets": {
    "cell": tuple(VIEWS),
    "pair": ("T2D-ND", "PD-ND", "T2D-PD"),
    "family": ("BH10", "BH120", "BY120"),
    "focus": ("Glycolysis",) + tuple(k for k in NAMES if k != "Glycolysis"),
    "gene": ("Beta", "Alpha", "Delta")
}}


def adjust(values, arbitrary=False):
    """BH step-up adjustment or BY harmonic penalty under arbitrary dependence."""
    m = len(values)
    factor = fsum(1/i for i in range(1, m+1)) if arbitrary else 1
    adjusted = [1.] * m
    limit = 1.
    for rank, idx in enumerate(sorted(range(m), key=values.__getitem__, reverse=True)):
        if not 0 <= values[idx] <= 1:
            raise ValueError("Invalid probability")
        limit = min(limit, m * values[idx] * factor / (m-rank))
        adjusted[idx] = limit
    return adjusted


def run(project, args=()):
    config = OPTIONS.get(project)
    selected = dict(args)
    if not config or len(args) != len(selected) or any(v not in config.get(k, ()) for k,v in args):
        raise ValueError("Unsupported choice")
    settings = {k:selected.get(k, choices[0]) for k, choices in config.items()}
    cell, pair, family, focus, gene = (settings[k] for k in ("cell","pair","family","focus","gene"))
    subset = VIEWS[cell]["contrasts"][pair]
    tests = {(c,p,n): block["data"][n]["p"]
             for c,view in VIEWS.items() for p,block in view["contrasts"].items() for n in NAMES
             if family != "BH10" or (c,p) == (cell,pair)}
    qs = dict(zip(tests, adjust(list(tests.values()), family=="BY120")))
    rows = []
    for name in NAMES:
        adjusted = qs[cell,pair,name]
        row = dict(subset["data"][name], name=name, adjusted=adjusted, passes=adjusted<.05,
                   **VIEWS[cell]["profiles"][name], **STUDY["models"][name],
                   coverage=STUDY["audit"]["coverage"][name])
        rows.append(row)
    hit = next(r for r in rows if r["name"] == focus)
    return dict(project=project, parameters=settings, rows=rows, focus=hit, choices=config,
                n=subset["n"], assignments=subset["assignments"], tests=len(qs),
                passed=sum(r["passes"] for r in rows), familyPassed=sum(q<.05 for q in qs.values()),
                geneAudit=STUDY["de"][gene+"_"+pair.replace("-","_vs_")],
                audit=STUDY["audit"], replicates=STUDY["replicates"], seed=STUDY["seed"],
                units="Difference in donor means of programme scores (natural log1p CPM)",
                notes="q and retained always use BH10. globalQ uses BH120. adjusted uses the chosen family. "
                      "Model tests pool all three cell types and groups. Gene audit uses gene and pair only. "
                      "Observational and exploratory. No individual prediction.")
