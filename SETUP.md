# Getting started with Islet Crosscheck

**Which finding would you spend a year trying to replicate?** In this pilot, both glycolysis and oxidative phosphorylation (OXPHOS) clear the same statistical cutoff. Remove one person at a time and only glycolysis clears it every time. Broaden the search and neither clears it. The app lets you see how all three statements can be true.

For [guided agent setup](#agent-instructions), open the clone locally and send **`setup`** in chat. For a manual launch use the terminal in the clone. Docker does the build and serves the app on this computer. No research downloads, private records, GitHub credentials or cloud tools are required once you have the files. The first image build needs network access for the base image and Python packages.

### Launch

1. If you need Docker, install [Docker Desktop](https://docs.docker.com/get-started/get-docker/) for your operating system or [Docker Engine and Compose on Linux](https://docs.docker.com/compose/install/). Open Desktop and wait for the engine, or start your local Linux service. Use Linux containers. If an agent is guiding you, reply **Docker is ready** when prompted.
2. Run `python3 tools/setup.py --check` and then `python3 tools/setup.py`. On Windows use `py -3` for `python3`. The helper uses Python 3.9+ and the standard library. It checks local ownership, builds the service, checks health, runs the in-container tests, checks the eight HTML endpoints and compares six API scenarios against `tools/tour.json`.
3. Open [the experiment](http://127.0.0.1:8778/islets/poc). Verify again with `python3 tools/setup.py --verify`, stop with `python3 tools/setup.py --stop` and restart with `python3 tools/setup.py`. To run another clone, add `--port 18778` to **each** command and substitute 18778 in the links. Never stop the original to resolve a conflict.

Without host Python, use the default port in a single checkout with no existing same-name deployment.

```sh
docker info
docker compose version
docker compose up -d --build --wait
docker compose exec -T app python -m unittest -v
docker compose ps
```

Use the links below to check the actual numbers. Run `docker compose down` from the same folder to stop. For an alternate port with no host Python, in a POSIX shell set `export STUDY_PORT=18778` and use `docker compose -p anushka-008-islet-crosscheck-p18778` in place of `docker compose` throughout. Use the same name for shutdown.

A missing CLI or Compose plugin needs installation. An unreachable daemon needs a running local engine. If access is denied, compare `docker info` from your own terminal and ask the administrator about access where needed. Avoid changing socket permissions or sharing credentials. A sandbox denial can be confined to the agent. A remote context is rejected by the helper. On a busy port use an alternate. For a failed first pull check registry access. You can always run `python3 -B -m unittest -v` offline for local calculations and onboarding checks, without testing live HTTP.

### Walk the evidence

1. [Glycolysis](http://127.0.0.1:8778/islets/poc). Start with the donor mean and T2D minus ND. The estimate is −0.31434 natural-log score units. Its unadjusted percentile interval is [−0.4350, −0.1991]. Two of 924 label arrangements are at least this extreme. BH over ten gives 0.02165. All 12 deletions preserve direction and pass the ten-test rule. The diamonds mark estimates, horizontal bars show uncertainty and the vertical line marks zero. The two procedures use different assumptions.
2. [OXPHOS](http://127.0.0.1:8778/islets/poc?focus=Mitochondrial_OXPHOS). Predict whether a larger effect will be more stable. Select the row or programme. The estimate is −0.40107 and the adjusted p is 0.03247. All 12 deletions keep the sign, just seven pass. The PD score is near the midpoint of ND and T2D. The three groups contain different people.
3. [Widen the family](http://127.0.0.1:8778/islets/poc?family=BH120). Glycolysis stays at −0.31434 and its adjusted p rises to 0.06494. None of the 120 pass. Try BY to penalise general dependence. The deletion summary deliberately stays on BH10. Select the family in advance for a new study.
4. [ER stress](http://127.0.0.1:8778/islets/poc?focus=ER_stress_UPR). Compare the lower model panel. Ordered trend over four gives 0.00646, categorical group over ten gives 0.05812, pairwise BH10 gives 0.05952. A middle-only shift can give zero slope. These numbers answer separate questions.
5. [Beta gene audit](http://127.0.0.1:8778/islets/poc?gene=Beta&pair=T2D-ND). Scroll to the last panel. Both count analyses give 200 calls. Four statuses differ and 397 adjusted-value availability flags differ. Toggle Alpha to see 678 versus 676. The filters interact, so switch comparisons use a common default refit.
6. [Delta, T2D minus PD](http://127.0.0.1:8778/islets/poc?cell=Delta&pair=T2D-PD). Now there are 14 donors, 3,003 possible assignments and three local passes. The gene audit has its own cell-type selector. Check both labels before describing a result.

Copy the address to bookmark the settings. CSV contains ten programme rows. JSON adds the selected gene audit, cohort summary, model checks and definitions. **Reset** restores the opening view. Use the [map](http://127.0.0.1:8778/map) to explore the idea, experiment, thesis, sources, evidence chain and open work.

### What actually runs

Think of every donor as a book and each cell as a page. Reading more pages tells us more about that one book. The independent sample here is twenty people. Pool raw counts by person and cell type, use retained genes to compute counts per million, take log(1 + CPM), average measured programme markers, then average the three cell-type scores equally within each person. The experiment compares means across donors.

`public/app.js` sends the family option to `server.py`. `lab.run` validates five bounded settings, selects p-values from `data/evidence.json`, runs a fresh step-up adjustment and sends back the table. Exact permutations, 5,000 bootstrap resamples, donor deletions, model checks and gene refits were done offline. See [RESEARCH.md](RESEARCH.md) for the exchangeability assumption, [Squair et al.](https://www.nature.com/articles/s41467-021-25960-2) on biological replication and [Chung & Romano](https://arxiv.org/abs/1304.5939) on permutation limitations.

The next experiment freezes the processing and asks whether a deletion-stable shortlist improves external agreement by ten percentage points while preserving half the yield. A result below that target or an uninformative shortlist cannot justify adopting the rule. Read [the protocol](PROTOCOL.md) before proposing a thesis. These findings are exploratory.

## Agent instructions

Open the folder containing `compose.yaml` as a local project. Send **`setup`** as your entire chat message. Each entry below points to the same [shared instructions](AGENTS.md). This guide supplies the project-specific commands, example results and research interpretation.

| Client | Project file | How it reaches the guide |
| --- | --- | --- |
| Codex | [AGENTS.md](AGENTS.md) | Reads the project instructions directly |
| [Claude Code](https://code.claude.com/docs/en/memory) | [CLAUDE.md](CLAUDE.md) | Imports the shared instructions with `@AGENTS.md` |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | [GEMINI.md](GEMINI.md) | Imports the shared instructions with `@./AGENTS.md` |
| [Cursor](https://cursor.com/docs/context/rules) | [setup.mdc](.cursor/rules/setup.mdc) | An always-applied project rule recognises the chat request |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) | [copilot-instructions.md](.github/copilot-instructions.md) | Repository instructions direct an agent to this guide |

For optional [model and effort routing](README.md#choose-a-model-and-effort-for-each-task), send `router on` before your next task and `router off` when finished. Keep the hidden `.agents`, `.codex`, `.cursor` and `.github` directories when moving the project.

Start a fresh session after updating. If automatic instructions are disabled or the shortcut is missed, paste this request.

> Read AGENTS.md and follow SETUP.md for this project. Explain the research, check Docker, start and test the app, then give me the local URL and walk me through the examples.

If asked to install or start Docker, do so on the computer that will run the app and reply **Docker is ready** in the same chat. A remote session's loopback address belongs to that remote environment. For a local launch without agent access, follow the [manual quick start](README.md#manual-quick-start).

To review this study without launching the app, send **`resume`**. The instructions in [AGENTS.md](AGENTS.md) cover the integrity checks and current research handoff.
