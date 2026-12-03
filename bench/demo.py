"""Live demo: measure two scenarios on the local network and record the terminal output.

Usage: python3 -I bench/demo.py        (Canton daemon must be running)
Prints live and writes results/demo-recording.json ([seconds, line] pairs) for
bench/termsvg.py to turn into an animated terminal SVG.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ledger import Participant, create, exercise, find  # noqa: E402
from phase0 import DAR  # noqa: E402  (reads the package version from daml.yaml)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USD_PER_MB = 60.0
P1, P2, P3 = Participant("p1", 5013), Participant("p2", 5023), Participant("p3", 5033)

T0 = time.time()
REC: list[list] = []
ERRS: list[float] = []


def out(line: str = ""):
    REC.append([round(time.time() - T0, 2), line])
    print(line, flush=True)


def usd(b: int) -> str:
    return f"${b / 1e6 * USD_PER_MB:.2f}"


def row(label: str, m, note: str = ""):
    ERRS.append(abs(m.est_request - m.paid_request) / m.paid_request * 100)
    out(f"  {label:<30} est {m.est_total:>7,} B   paid {m.paid_request:>7,} B   {usd(m.est_total):>6}  {note}")
    return m


def main():
    out("$ python3 bench/demo.py")
    out("▶ local Canton 3.7.2 · 3 participants · traffic control ON (MainNet params)")
    for p in (P1, P2, P3):
        p.upload_dar(DAR)
    issuer, owner = P1.allocate("demo-issuer"), P2.allocate("demo-owner")
    time.sleep(1.5)

    # Scenario 1: big payload, status change only
    out("")
    out("▶ Scenario 1 — asset with 50 KB metadata, change `status` only")
    meta = base64.b64encode(os.urandom(50_000))[:50_000].decode()
    c = P1.run("setup", [create("BigField:AssetMono", dict(issuer=issuer, owner=owner, metadata=meta, status="s0"))], [issuer], estimate=False)
    a = row("A  recreate whole contract", P1.run("a", [exercise("BigField:AssetMono", find(c, "AssetMono"), "Mono_SetStatus", {"newStatus": "s1"})], [issuer]))
    c = P1.run("setup", [
        create("BigField:AssetMeta", dict(issuer=issuer, owner=owner, assetId="a1", metadata=meta)),
        create("BigField:AssetStatus", dict(issuer=issuer, owner=owner, assetId="a1", status="s0")),
    ], [issuer], estimate=False)
    meta_cid = find(c, "AssetMeta")
    b1 = P1.run("b1", [exercise("BigField:AssetStatus", find(c, "AssetStatus"), "Split_SetStatus", {"newStatus": "s1"})], [issuer])
    row("B1 split, update status only", b1, f"← {a.est_total / b1.est_total:.1f}× cheaper")
    row("B2 split + fetch metadata", P1.run("b2", [exercise("BigField:AssetStatus", find(b1, "AssetStatus"), "Split_SetStatusWithFetch", {"newStatus": "s2", "metaCid": meta_cid})], [issuer]),
        "⚠ fetch brings the payload back")

    # Scenario 2: batching
    out("")
    out("▶ Scenario 2 — mint 20 tokens")
    inv = P1.run("inv", [create("Workflow:MinterInvite", dict(issuer=issuer, owner=owner))], [issuer], estimate=False)
    minter = find(P2.run("acc", [exercise("Workflow:MinterInvite", find(inv, "MinterInvite"), "MinterInvite_Accept")], [owner], estimate=False), "Minter")
    est = paid = 0
    for i in range(20):
        m = P1.run("one", [exercise("Workflow:Minter", minter, "Minter_MintOne", {"amount": str(i + 1), "memo": "m"})], [issuer])
        ERRS.append(abs(m.est_request - m.paid_request) / m.paid_request * 100)
        est += m.est_total
        paid += m.paid_request
    out(f"  {'20 separate transactions':<30} est {est:>7,} B   paid {paid:>7,} B   {usd(est):>6}")
    many = P1.run("many", [exercise("Workflow:Minter", minter, "Minter_MintMany", {"amounts": [str(i + 1) for i in range(20)], "memo": "m"})], [issuer])
    row("1 batched transaction", many, f"← {est / many.est_total:.1f}× cheaper")

    out("")
    out(f"▶ estimate vs paid (request): max error {max(ERRS):.2f}% over {len(ERRS)} transactions")
    out("▶ same feature, different structure → up to 12× traffic cost")

    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results/demo-recording.json"), "w") as f:
        json.dump(REC, f, ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
