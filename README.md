# Islet Crosscheck

**How much can one donor change an RNA result?** An independent Python workbench for human pancreatic islet data. Compare 10 gene programmes, 4 views and 3 group contrasts. Inspect 9 gene-level refits. The shipped data are aggregate results only.

Open the repository root in Codex and type **`setup`** for the guided tour, or start Docker and run

```sh
python3 tools/setup.py
```

Open [the experiment](http://127.0.0.1:8778/islets/poc). For installation, a Docker-only path, alternate ports, six expected results and shutdown, see [SETUP.md](SETUP.md).

| Start here | What to inspect |
| --- | --- |
| [Idea](http://127.0.0.1:8778/islets/idea) | What an expression score means |
| [Experiment](http://127.0.0.1:8778/islets/poc) | Try OXPHOS, switch BH10 to BH120, export CSV or JSON |
| [Thesis](http://127.0.0.1:8778/islets/thesis) | Proposed discovery and replication design |
| [References](http://127.0.0.1:8778/islets/references) | 13 sources with scope notes |
| [Knowledge](http://127.0.0.1:8778/islets/knowledge) | Counts, scoring, estimands and counterexamples |
| [Future work](http://127.0.0.1:8778/islets/future) | Open inclusion, environment and transport questions |
| [Map](http://127.0.0.1:8778/map) | Jump to any page |

### The pilot in three numbers

* **12/12** donor deletions keep the glycolysis signal below BH10 at 5%. OXPHOS survives 7/12 in the same T2D versus ND comparison.
* **0/120** comparisons pass after BH across the full grid. The tested family changes the interpretation.
* **200** beta-cell genes pass in both versions of one count analysis. Four decisions differ despite equal totals.

These are exploratory associations in one extract. There is no longitudinal, mechanistic or clinical validation. The local inclusion set needs reconciliation with the public study. Read [the research report](RESEARCH.md), [two-page brief](BRIEF.pdf), [replication protocol](PROTOCOL.md) and [data terms and schema](data/README.md).

### Continue from any copy

Type **`resume`** in Codex, or read [HANDOFF.md](HANDOFF.md), [decision record](DECISIONS.md) and [context.json](context.json). Run `python3 tools/context.py` to verify the handoff and get a compact context packet. An AI assistant can work entirely from the repository. The private input collection and historical chat are unnecessary. For an authorised rebuild see [analysis instructions](analysis/README.md).

```sh
python3 -B -m unittest -v
python3 tools/context.py
python3 tools/setup.py --verify
python3 tools/setup.py --stop
```

The first command checks offline API calculations, schema and guided examples. CI also builds the container and verifies the service. Optional UI regression uses Node, Playwright Core and a local Chrome installation via `node tools/browser.cjs 8778`. Set `NODE_PATH` to an external installation of playwright-core if needed. No Java runtime, external service, database or package manager for the frontend is needed to use the app. All browser assets are local.

Keep this repository private until data use, authorship, permissions and software licensing are reviewed. Raw records, gene-level tables, chat logs, individual outputs and credentials are excluded.
