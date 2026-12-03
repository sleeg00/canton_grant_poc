# Phase 0 findings — Daml patterns vs Canton traffic cost

Measured 2026-11-07 on a local network: Canton 3.7.2 open source, Daml SDK 3.7.1. Topology: 1 BFT sequencer, 1 mediator, 3 participants.
Traffic control used Global Synchronizer-like parameters: `readVsWriteScalingFactor=4`, `baseEventCost=0` (the GS value is not yet confirmed).
Two numbers were recorded per transaction:
- **est**: `PrepareSubmission.costEstimation.totalTrafficCostEstimation`, which is the request cost plus the response cost.
- **paid**: the completion's `paidTrafficCost`, which is the request cost actually charged to the submitting node.

USD figures use 60 USD/MB. Raw data is in `phase0.json` and `phase0.md` (measured with package version 0.1.3; 0.1.4 only translates code comments).

## 0. Is the measurement trustworthy?
- `est_request` and `paid_request` differ by **0.69% on average and 1.2% at most** (52 transactions). The estimate is slightly higher in 51 of 52.
- A full re-run on 2026-12-03 (`rerun-2026-12-03/`) reproduced every `est_total` within 0.48% (mean 0.16%).
- The response estimate is a near-constant **~410 B** per confirming node.
- On a stock local setup with traffic control off, both values are **0**. That matches what `dpm trace` fixtures show.

## 1. Big payload + small status change (payload = 50,000 random chars)
| variant | est bytes | vs B1 |
|---|---:|---:|
| A: one contract, recreated on every status change | 42,617 | **11.8×** |
| B1: payload split out, status contract updated alone | 3,621 | 1× |
| B2: split, but the choice `fetch`es the payload contract | 42,782 | 11.8× |

- Splitting out the payload helps **only if the choice never touches it**. A `fetch` puts the full payload back into the transaction (B2 ≈ A).
- The payload is counted roughly once (~0.78 B per random base64 char), not twice (input + output) as we had assumed. Cause still to be determined: compression dedup or how input contracts are shipped.

## 2. Compression changes everything
Same experiment with `"x" * 50000` (highly repetitive): A = 3,666 B vs B1 = 3,613 B, **no difference**.
Cost is charged on **compressed** bytes. A lint rule based on field length alone would give wrong answers.
What actually costs money is high-entropy data: IDs, hashes, signatures, base64 blobs, random-looking JSON.

## 3. Observers: count the participants, not the parties
Measured on `create` (body = 1,000 random chars):
| readers | est | Δ vs 0 readers |
|---|---:|---:|
| 0 | 3,958 | – |
| 1 on the submitter's own node | 4,055 | +97 |
| 6 on own node | 4,565 | +607 (~100/party) |
| 1 on p2 | 4,323 | +365 |
| 2 on p2+p3 | 4,694 | +736 (~370/new node) |
| 12 on p2+p3 | 5,694 | +1,736 |

- Each new recipient participant costs **~370 B**. Each extra party costs **~100 B** (mostly the party-id string).
- With the GS scaling factor (4 / 10,000), the per-recipient read multiplier is negligible. The cost comes from per-node envelope overhead.

## 4. Batching: per-transaction fixed overhead dominates
| N tokens | 1 tx with N creates | N separate txs | ratio |
|---:|---:|---:|---:|
| 1 | 3,664 | 3,665 | 1× |
| 5 | 4,134 | 18,304 | 4.4× |
| 20 | 5,824 | 73,210 | **12.6×** |

- Fixed cost is **~3.3–3.6 KB per transaction (≈ $0.20–0.22)**. Each additional small create adds only **~110 B**.

## 5. Propose/accept vs direct choice
- Propose (3,454) + accept (3,658) = **7,112 B**.
- Direct issuance through an existing agreement = **3,666 B**.
- Propose/accept is **1.94×**, and the two legs are charged to *different* nodes (p1 pays the propose, p2 pays the accept).

## 6. Duplicate fetch (negative control)
Fetching the same contract twice costs the same as fetching it once (42,700 vs 42,782 B at 50k chars).
**Drop this lint rule.**

## Implications for the tool
- Keep these rules: payload touched by a choice (incl. fetch), per-tx overhead / unbatched loops, transient propose/accept, recipient-node fan-out.
- Drop: duplicate fetch.
- Change: field size → **entropy-weighted** size.
- The cost model the profiler should expose: `≈ 3.4KB/tx + compressed(payload touched) + ~370B/extra recipient node + ~100B/extra party + ~110B/extra small create`.

## Open items
- Confirm the GS `baseEventCost` and re-run on DevNet for calibration.
- Explain the single-copy payload (compression window vs input-contract encoding).
- Multiple confirming nodes: response cost per extra signatory node.
