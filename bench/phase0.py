"""Phase 0: measure traffic cost of paired Daml patterns on the local 3-participant network.

Usage: python3 -I bench/phase0.py   (Canton daemon must be running; see infra/)
Writes results/phase0.json and results/phase0.md (or into $RESULTS_DIR if set)
"""
from __future__ import annotations

import base64
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ledger import Participant, create, exercise, find  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DAML = os.path.join(ROOT, "daml/cost-patterns")
# Read the package version from daml.yaml so a rebuilt DAR is always picked up.
# Bump `version` there whenever the Daml changes (even comments): the node rejects
# a different package under the same name + version.
_VERSION = next(l.split(":", 1)[1].strip() for l in open(os.path.join(_DAML, "daml.yaml")) if l.startswith("version:"))
DAR = os.path.join(_DAML, f".daml/dist/cost-patterns-{_VERSION}.dar")
USD_PER_MB = 60.0  # Global Synchronizer extraTrafficPrice (USD per MB)

P1, P2, P3 = Participant("p1", 5013), Participant("p2", 5023), Participant("p3", 5033)
rows: list[dict] = []


def rec(pair: str, variant: str, param, m, note=""):
    r = {"pair": pair, "variant": variant, "param": param, **m.row(), "note": note}
    rows.append(r)
    print(f"  {pair:<18} {variant:<30} {str(param):>7}  est={m.est_total:>8}  paid_req={m.paid_request:>8}", flush=True)
    return m


def payload(n: int, kind: str = "random") -> str:
    """n-char payload. 'random' is incompressible; 'repeat' compresses to almost nothing."""
    if kind == "repeat":
        return "x" * n
    return base64.b64encode(os.urandom(n))[:n].decode()


def wait_parties():
    time.sleep(1.5)  # let party topology propagate to all participants


# ---------------------------------------------------------------- pair 1 + 6
def pair_big_field(sizes=(100, 1_000, 10_000, 50_000), kind="random"):
    print(f"Pair 1: big field ({kind} payload), small status change (issuer@p1, owner@p2)")
    issuer, owner = P1.allocate("issuer"), P2.allocate("owner")
    wait_parties()
    for n in sizes:
        meta = payload(n, kind)
        # A: monolithic
        c = P1.run("mono-create", [create("BigField:AssetMono", dict(issuer=issuer, owner=owner, metadata=meta, status="s0"))], [issuer], estimate=False)
        cid = find(c, "AssetMono")
        rec(f"1-bigfield/{kind}", "A mono: recreate all", n,
            P1.run("mono-update", [exercise("BigField:AssetMono", cid, "Mono_SetStatus", {"newStatus": "s1"})], [issuer]))
        # B: split
        c = P1.run("split-create", [
            create("BigField:AssetMeta", dict(issuer=issuer, owner=owner, assetId="a1", metadata=meta)),
            create("BigField:AssetStatus", dict(issuer=issuer, owner=owner, assetId="a1", status="s0")),
        ], [issuer], estimate=False)
        meta_cid, st = find(c, "AssetMeta"), find(c, "AssetStatus")
        m = rec(f"1-bigfield/{kind}", "B1 split: no fetch", n,
                P1.run("split-update", [exercise("BigField:AssetStatus", st, "Split_SetStatus", {"newStatus": "s1"})], [issuer]))
        st = find(m, "AssetStatus")
        m = rec(f"1-bigfield/{kind}", "B2 split: fetch meta", n,
                P1.run("split-fetch", [exercise("BigField:AssetStatus", st, "Split_SetStatusWithFetch", {"newStatus": "s2", "metaCid": meta_cid})], [issuer]))
        st = find(m, "AssetStatus")
        rec(f"6-dblfetch/{kind}", "fetch meta twice", n,
            P1.run("split-dbl", [exercise("BigField:AssetStatus", st, "Split_SetStatusDoubleFetch", {"newStatus": "s3", "metaCid": meta_cid})], [issuer]))


# ---------------------------------------------------------------- pair 2
def pair_observers(body_len=1_000):
    print("Pair 2: observer fan-out (publisher@p1)")
    pub = P1.allocate("publisher")
    on_p1 = [P1.allocate(f"r1-{i}") for i in range(6)]
    on_p2 = [P2.allocate(f"r2-{i}") for i in range(6)]
    on_p3 = [P3.allocate(f"r3-{i}") for i in range(6)]
    wait_parties()
    configs = [
        ("0 readers", []),
        ("1 reader @p1 (same node)", on_p1[:1]),
        ("6 readers @p1 (same node)", on_p1[:6]),
        ("1 reader @p2", on_p2[:1]),
        ("6 readers @p2 (1 node)", on_p2[:6]),
        ("2 readers @p2,p3", [on_p2[0], on_p3[0]]),
        ("12 readers @p2,p3", on_p2 + on_p3),
    ]
    body = payload(body_len)
    for name, readers in configs:
        c = rec("2-observers", f"create: {name}", len(readers),
                P1.run("notice-create", [create("Observers:Notice", dict(publisher=pub, readers=readers, body=body))], [pub]))
        rec("2-observers", f"update: {name}", len(readers),
            P1.run("notice-update", [exercise("Observers:Notice", find(c, "Notice"), "Notice_Update", {"newBody": body})], [pub]))


# ---------------------------------------------------------------- pair 3 + 4
def setup_minter():
    issuer, owner = P1.allocate("m-issuer"), P2.allocate("m-owner")
    wait_parties()
    inv = P1.run("invite", [create("Workflow:MinterInvite", dict(issuer=issuer, owner=owner))], [issuer], estimate=False)
    acc = P2.run("accept", [exercise("Workflow:MinterInvite", find(inv, "MinterInvite"), "MinterInvite_Accept")], [owner], estimate=False)
    return issuer, owner, find(acc, "Minter")


def pair_batch(ns=(1, 5, 20)):
    print("Pair 3: batching (issuer@p1, owner@p2)")
    issuer, owner, minter = setup_minter()
    for n in ns:
        one = rec("3-batch", "1 tx with N creates", n,
                  P1.run("mint-many", [exercise("Workflow:Minter", minter, "Minter_MintMany", {"amounts": [str(i + 1) for i in range(n)], "memo": "m"})], [issuer]))
        tot_est = tot_paid = 0
        for i in range(n):
            m = P1.run("mint-one", [exercise("Workflow:Minter", minter, "Minter_MintOne", {"amount": str(i + 1), "memo": "m"})], [issuer])
            tot_est += m.est_total
            tot_paid += m.paid_request
        rows.append({"pair": "3-batch", "variant": "N separate txs (sum)", "param": n,
                     "est_total": tot_est, "paid_request": tot_paid, "note": f"{n} txs"})
        print(f"  3-batch    N separate txs (sum)         {n:>7}  est={tot_est:>8}  paid_req={tot_paid:>8}  (1-tx: est={one.est_total})")


def pair_workflow():
    print("Pair 4: propose/accept vs direct (issuer@p1, owner@p2)")
    issuer, owner, minter = setup_minter()
    prop = rec("4-workflow", "A1 propose (tx1, p1 pays)", 1,
               P1.run("propose", [create("Workflow:TokenProposal", dict(issuer=issuer, owner=owner, amount="10", memo="m"))], [issuer]))
    rec("4-workflow", "A2 accept (tx2, p2 pays)", 1,
        P2.run("accept", [exercise("Workflow:TokenProposal", find(prop, "TokenProposal"), "Proposal_Accept")], [owner]))
    rec("4-workflow", "B direct via Minter", 1,
        P1.run("direct", [exercise("Workflow:Minter", minter, "Minter_MintOne", {"amount": "10", "memo": "m"})], [issuer]))


def to_md() -> str:
    def n(v):
        return f"{v:,}" if isinstance(v, int) else ""
    out = ["| pair | variant | param | est total (B) | est req | est resp | paid req (B) | est USD |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        est = r.get("est_total") or 0
        out.append(f"| {r['pair']} | {r['variant']} | {r['param']} | {n(est)} | {n(r.get('est_request'))} | "
                   f"{n(r.get('est_response'))} | {n(r.get('paid_request'))} | ${est / 1e6 * USD_PER_MB:.4f} |")
    return "\n".join(out)


if __name__ == "__main__":
    for p in (P1, P2, P3):
        p.upload_dar(DAR)
    pair_big_field(kind="random")
    pair_big_field(kind="repeat")
    pair_observers()
    pair_batch()
    pair_workflow()
    out = os.environ.get("RESULTS_DIR", os.path.join(ROOT, "results"))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "phase0.json"), "w") as f:
        json.dump(rows, f, indent=2)
    with open(os.path.join(out, "phase0.md"), "w") as f:
        f.write(to_md() + "\n")
    print(f"\nwrote {out}/phase0.json, {out}/phase0.md")
