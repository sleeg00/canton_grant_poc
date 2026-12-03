# Daml patterns vs Canton traffic cost: phase-0 measurements

Canton charges traffic by the bytes a transaction puts on the synchronizer. This repository measures how much that cost changes when the **same feature is written with a different Daml structure**. Everything runs on a local Canton network with traffic control enabled. Each transaction records two numbers: the `PrepareSubmission` cost estimate and the `paidTrafficCost` actually charged.

**Same feature, different structure: up to 12.6× the traffic cost.**

![Cost multiplier per pattern](docs/img/ratios.svg)

## Results

| Pattern | Costly variant | Cheap variant | Ratio |
|---|---:|---:|---:|
| Mint 20 tokens: 20 transactions vs 1 batched transaction | 73,210 B | 5,824 B | **12.6×** |
| Change `status` on a contract with a 50 KB random payload: recreate all vs split payload | 42,617 B | 3,621 B | **11.8×** |
| Same split, but the choice `fetch`es the payload contract | 42,782 B | 3,621 B | **11.8×** |
| Propose + accept vs direct choice through an existing agreement | 7,112 B | 3,666 B | **1.94×** |
| 12 observers on 2 other nodes vs no observers (create) | 5,694 B | 3,958 B | 1.44× |
| Same 50 KB payload, but repetitive (`"x" * 50000`) | 3,666 B | 3,613 B | 1.01× |
| Fetch the same contract twice vs once | 42,700 B | 42,782 B | 1.00× |

Values are `PrepareSubmission` total estimates (request + response) from one run of 55 measured rows.

What the numbers say:

- **Fixed overhead per transaction is ~3.3–3.6 KB** (≈ $0.20 at 60 USD/MB). One more small `create` in the same transaction adds ~110 B.
- **A `fetch` puts the whole fetched contract back into the transaction.** Splitting a large payload out only saves traffic if no choice on the hot path touches it.
- **Cost is charged on compressed bytes.** 50 KB of repeated characters costs almost nothing, while 50 KB of random base64 costs ~39 KB. A rule based on field length alone gives wrong answers.
- **Observers cost per recipient node, not per party.** Each extra recipient participant adds ~370 B. Each extra party on a node that already receives the transaction adds ~100 B.
- **Fetching the same contract twice costs nothing extra.** We had expected it to, so it was dropped as a lint rule candidate.

Full write-up: [results/FINDINGS.md](results/FINDINGS.md). Per-pattern charts: [big payload](docs/img/bigfield.svg), [batching](docs/img/batch.svg), [observers](docs/img/observers.svg).

## Can the numbers be trusted?

| Check | Result |
|---|---|
| Estimate vs paid (request part), 52 transactions | mean difference **0.69%**, max **1.2%** |
| Response-side estimate | 410–413 B, near-constant per confirming node |
| Full re-run on another day ([results/rerun-2026-12-03](results/rerun-2026-12-03/)) | every row within **0.48%** of the original (mean 0.16%); headline ratios within 0.01× (11.78× / 12.58× / 1.94×) |
| Same setup with traffic control off (Canton default) | both values are 0 |

The raw data contains every transaction's estimate, paid cost and `updateId`:

- [results/phase0.json](results/phase0.json): raw rows (55 rows, 52 with an estimate; the 3 others are sums over N separate transactions)
- [results/phase0.md](results/phase0.md): the same data as a table

## Example output

Output of `bench/demo.py`, which runs two of the scenarios live and prints each transaction's estimate and paid cost:

```
$ python3 bench/demo.py
▶ local Canton 3.7.2 · 3 participants · traffic control ON (MainNet params)

▶ Scenario 1 — asset with 50 KB metadata, change `status` only
  A  recreate whole contract     est  42,588 B   paid  42,138 B    $2.56
  B1 split, update status only   est   3,640 B   paid   3,199 B    $0.22  ← 11.7× cheaper
  B2 split + fetch metadata      est  42,650 B   paid  42,476 B    $2.56  ⚠ fetch brings the payload back

▶ Scenario 2 — mint 20 tokens
  20 separate transactions       est  73,480 B   paid  64,700 B    $4.41
  1 batched transaction          est   5,833 B   paid   5,387 B    $0.35  ← 12.6× cheaper

▶ estimate vs paid (request): max error 0.99% over 24 transactions
▶ same feature, different structure → up to 12× traffic cost
```

`est` includes the response cost (~410 B per confirming node) and `paid` covers only the request, so `est` is always a little higher. Numbers vary slightly between runs because payloads are random and party IDs differ in length. An animated version of this recording is at [docs/img/demo.svg](docs/img/demo.svg).

## Environment

| Item | Value |
|---|---|
| Canton | 3.7.2 open source |
| Daml SDK | `dpm` 3.7.1 |
| Topology | 1 sequencer (BFT), 1 mediator, 3 participants; in-memory storage |
| Why 3 participants | cost depends on the number of recipient *participants*, so putting all parties on one node would hide the observer effect |
| `readVsWriteScalingFactor` | 4 (Global Synchronizer value, [Splice docs](https://docs.sync.global/deployment/traffic.html)) |
| `baseEventCost` | 0 (**Global Synchronizer value not confirmed**; override with `TC_BASE_EVENT_COST`) |
| Base traffic | 400,000 B burst, 20-minute accumulation |
| Extra traffic | every participant topped up with 1 TB so no measurement hits a limit |
| USD conversion | 60 USD per MB (10⁶ B) |

## How a transaction is measured

```mermaid
sequenceDiagram
    participant B as bench (Python)
    participant P as participant (JSON Ledger API)
    participant S as sequencer
    B->>P: POST /v2/interactive-submission/prepare (estimateTrafficCost)
    P-->>B: costEstimation {request, response, total}
    B->>P: POST /v2/commands/submit-and-wait-for-transaction
    P->>S: confirmation request (traffic is charged)
    P-->>B: transaction (created contract ids)
    B->>P: POST /v2/commands/completions
    P-->>B: completion.paidTrafficCost
```

- **est**: `costEstimation.totalTrafficCostEstimation`, the request cost (paid by the submitting node) plus the response cost (paid by confirming nodes).
- **paid**: `paidTrafficCost` from the command completion, the request cost actually charged to the submitting node.
- Setup transactions (creating the contracts a scenario needs) run but are not recorded. Only the transaction under comparison is measured.

The client is [bench/ledger.py](bench/ledger.py) (`Participant.run()`), and the scenarios are in [bench/phase0.py](bench/phase0.py). Both use only the Python standard library.

## Reproduce

### One command (Docker)

```sh
docker compose up --build --abort-on-container-exit
```

This builds the DAR with `dpm`, downloads Canton 3.7.2, starts the network, runs every pair and compares the new numbers with the committed [results/phase0.json](results/phase0.json). New results go to `results/docker-run/`, and the committed files are not modified. A clean build and run takes about 10–12 minutes. The last lines look like this:

```
compared 55 rows with results/phase0.json
est_total difference: mean 0.13%, max 0.44% (1-bigfield/random / A mono: recreate all / 50000)
  batch 20 txs / 1 tx            baseline  12.57x   this run  12.58x
  big payload recreate / split   baseline  11.77x   this run  11.73x
  propose+accept / direct        baseline   1.94x   this run   1.94x
REPRODUCED (tolerance 5.0% per row)
```

To try another `baseEventCost`, prefix the command with `TC_BASE_EVENT_COST=500`. Run `docker compose down` afterwards.

### Without Docker

Prerequisites: Java 17+, Python 3.10+, the [`dpm`](https://docs.digitalasset.com) Daml SDK 3.7.1, and the Canton 3.7.2 open-source release unpacked into `tools/canton-open-source-3.7.2/` (from the [Canton releases page](https://github.com/digital-asset/canton/releases)).

```sh
# 1. build the Daml patterns
(cd daml/cost-patterns && dpm build)

# 2. start the local network; wait until the log prints "=== BOOTSTRAP DONE"
tools/canton-open-source-3.7.2/bin/canton daemon -c infra/topology.conf \
  --bootstrap infra/bootstrap.canton --log-file-name logs/canton.log

# 3. run all pairs (~5 min); overwrites results/phase0.{json,md}
python3 -I bench/phase0.py

# optional
python3 -I bench/charts.py                                # results -> docs/img/*.svg
python3 -I bench/demo.py && python3 -I bench/termsvg.py   # live demo -> docs/img/demo.svg
```

Storage is in memory, so restarting the daemon gives a clean ledger. If you change any Daml file, even a comment, bump `version` in `daml/cost-patterns/daml.yaml`: the package ID changes and the node rejects a different package under the same name and version. `phase0.py` reads the version from `daml.yaml`.

## Repository layout

```
infra/topology.conf        1 sequencer, 1 mediator, 3 participants (JSON API on 5013 / 5023 / 5033)
infra/bootstrap.canton     bootstraps the synchronizer, enables traffic control, tops up participants
infra/remote.conf          remote console config for attaching to the running daemon
daml/cost-patterns/        paired patterns: BigField.daml, Observers.daml, Workflow.daml
bench/ledger.py            JSON Ledger API client: estimate + paid cost per transaction
bench/phase0.py            runs every pair, writes results/phase0.{json,md}
bench/charts.py            results -> docs/img/*.svg
bench/compare.py           compares a new run with the committed results
docker-compose.yml         one-command reproduction (Dockerfile in docker/)
bench/demo.py, termsvg.py  live demo recording and its animated SVG
results/                   raw data, re-run, FINDINGS.md
```

| Pair | Daml | Measured transactions | Varied |
|---|---|---|---|
| 1 Big payload | `BigField.daml` | A `Mono_SetStatus` / B1 `Split_SetStatus` / B2 `Split_SetStatusWithFetch` | payload 100 / 1k / 10k / 50k chars, random vs repetitive |
| 2 Observers | `Observers.daml` | `Notice` create + `Notice_Update` | 0 readers; 1 or 6 on p1; 1 or 6 on p2; 2 or 12 on p2+p3 |
| 3 Batching | `Workflow.daml` | `Minter_MintMany` (1 tx) vs `Minter_MintOne` × N | N = 1, 5, 20 |
| 4 Propose/accept | `Workflow.daml` | `TokenProposal` create (p1) + `Proposal_Accept` (p2) vs `Minter_MintOne` (p1) | none |
| 6 Double fetch | `BigField.daml` | `Split_SetStatusDoubleFetch` | same sizes as pair 1 |

Pair 5 (view decomposition) was designed but has not been run yet. In every pair the issuer is on participant1 and the counterparty on participant2, so transactions cross nodes.

## Limitations

- **Local synchronizer, not MainNet.** Traffic parameters mirror the Global Synchronizer where known, but `baseEventCost` is set to 0 and not confirmed. A non-zero value would raise the fixed per-transaction cost, so absolute bytes may differ on DevNet or MainNet. The ratios between patterns should be more stable than the absolute values. Calibrating against DevNet is the next step.
- **Canton version.** Measured on 3.7.2, which has not been matched to the version currently running on DevNet or MainNet.
- **Simple topology.** One mediator, one sequencer, and a single confirming node per transaction. Multiple signatory nodes and multiple sequencers are not covered.
- **Synthetic payloads.** Random base64 and repeated characters are the two extremes of compressibility. Real application data (JSON metadata, ID lists) falls somewhere between and has not been measured.
- **Two full runs.** The original run and one re-run agree within 0.48%, but there is no systematic variance analysis per condition.
- **Open question.** In pair 1 the payload is counted about once (~0.78 B per random base64 char), not twice (input contract plus output contract). The cause is not yet determined: it could be compression deduplication or how input contracts are encoded.
