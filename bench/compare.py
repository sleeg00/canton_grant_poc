"""Compare two phase-0 result files row by row.

Usage: python3 -I bench/compare.py BASELINE.json NEW.json [--tolerance PCT]
Prints the largest per-row difference in est_total and the headline ratios of
both runs. Exits 1 if any row differs by more than the tolerance (default 5%).
"""
from __future__ import annotations

import json
import sys


def load(path: str) -> dict:
    return {(r["pair"], r["variant"], r["param"]): r for r in json.load(open(path))}


def est(rows: dict, pair: str, prefix: str, param) -> int:
    return next(r["est_total"] for (p, v, n), r in rows.items() if p == pair and v.startswith(prefix) and n == param)


def headline(rows: dict) -> dict:
    return {
        "batch 20 txs / 1 tx": est(rows, "3-batch", "N separate", 20) / est(rows, "3-batch", "1 tx", 20),
        "big payload recreate / split": est(rows, "1-bigfield/random", "A mono", 50000) / est(rows, "1-bigfield/random", "B1", 50000),
        "propose+accept / direct": (est(rows, "4-workflow", "A1", 1) + est(rows, "4-workflow", "A2", 1)) / est(rows, "4-workflow", "B direct", 1),
    }


def main():
    args = sys.argv[1:]
    tol = 5.0
    if "--tolerance" in args:
        i = args.index("--tolerance")
        tol = float(args[i + 1])
        del args[i:i + 2]
    base, new = load(args[0]), load(args[1])
    missing = sorted(set(base) - set(new))
    diffs = sorted(((abs(new[k]["est_total"] - r["est_total"]) / r["est_total"] * 100, k) for k, r in base.items() if k in new), reverse=True)
    mean = sum(d for d, _ in diffs) / len(diffs)
    print(f"\ncompared {len(diffs)} rows with {args[0]}")
    print(f"est_total difference: mean {mean:.2f}%, max {diffs[0][0]:.2f}% ({' / '.join(map(str, diffs[0][1]))})")
    hb, hn = headline(base), headline(new)
    for name in hb:
        print(f"  {name:<30} baseline {hb[name]:6.2f}x   this run {hn[name]:6.2f}x")
    if missing:
        print(f"missing rows: {missing}")
    ok = not missing and diffs[0][0] <= tol
    print(f"{'REPRODUCED' if ok else 'DIFFERENT'} (tolerance {tol}% per row)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
