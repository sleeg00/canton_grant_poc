"""Render phase-0 charts as standalone SVG (stdlib only) into docs/img/.

Usage: python3 -I bench/charts.py
"""
from __future__ import annotations

import json
import os
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs/img")
GREY, ACCENT, LIGHT, TEXT, SUB, GRID = "#9aa0a6", "#1a73e8", "#c6dafc", "#202124", "#5f6368", "#e8eaed"
FONT = "font-family='-apple-system,Segoe UI,Helvetica,Arial,sans-serif'"


def svg(w, h, body):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}' {FONT}>"
            f"<rect width='{w}' height='{h}' fill='#ffffff'/>{body}</svg>")


def text(x, y, s, size=12, fill=TEXT, anchor="start", weight="normal"):
    return (f"<text x='{x}' y='{y}' font-size='{size}' fill='{fill}' text-anchor='{anchor}' "
            f"font-weight='{weight}'>{escape(str(s))}</text>")


def kb(v):
    return f"{v / 1000:.1f}KB"


def grouped_bars(title, subtitle, groups, series, values, colors, unit_fmt=kb, w=760, h=380, fname="x.svg", legend=None):
    """groups: x labels; series: names; values[g][s]."""
    left, right, y0, bottom = 70, 20, 80, 50
    pw, ph = w - left - right, h - y0 - bottom
    vmax = max(max(row) for row in values) * 1.12
    gw = pw / len(groups)
    bw = gw * 0.7 / len(series)
    b = [text(left, 28, title, 16, weight="600"), text(left, 50, subtitle, 12, SUB)]
    for i in range(5):
        v = vmax * i / 4
        y = y0 + ph - ph * v / vmax
        b.append(f"<line x1='{left}' x2='{w - right}' y1='{y:.1f}' y2='{y:.1f}' stroke='{GRID}'/>")
        b.append(text(left - 8, y + 4, unit_fmt(v), 11, SUB, "end"))
    for gi, g in enumerate(groups):
        gx = left + gi * gw + gw * 0.15
        for si, s in enumerate(series):
            v = values[gi][si]
            bh = ph * v / vmax
            x, y = gx + si * bw, y0 + ph - bh
            b.append(f"<rect x='{x:.1f}' y='{y:.1f}' width='{bw - 4:.1f}' height='{bh:.1f}' fill='{colors[si]}'><title>{escape(f'{g} / {s}: {v:,} B')}</title></rect>")
            b.append(text(x + (bw - 4) / 2, y - 5, unit_fmt(v), 10, TEXT, "middle"))
        b.append(text(gx + len(series) * bw / 2, y0 + ph + 18, g, 12, TEXT, "middle"))
    lx = left
    for si, s in enumerate(legend or series):
        b.append(f"<rect x='{lx}' y='{h - 20}' width='10' height='10' fill='{colors[si]}'/>")
        b.append(text(lx + 14, h - 11, s, 11, SUB))
        lx += 14 + 7 * len(s) + 24
    with open(os.path.join(OUT, fname), "w") as f:
        f.write(svg(w, h, "".join(b)))


def hbars(title, subtitle, labels, values, colors, fmt, fname, w=760, row=30, left=270, notes=None):
    y0 = 70
    h = y0 + row * len(labels) + 30
    vmax = max(values) * 1.4
    pw = w - left - 30
    b = [text(20, 28, title, 16, weight="600"), text(20, 50, subtitle, 12, SUB)]
    for i, (lab, v, c) in enumerate(zip(labels, values, colors)):
        y = y0 + i * row
        bw = pw * v / vmax
        b.append(text(left - 10, y + row * 0.6, lab, 12, TEXT, "end"))
        b.append(f"<rect x='{left}' y='{y + 5}' width='{bw:.1f}' height='{row - 12}' fill='{c}'><title>{escape(f'{lab}: {fmt(v)}')}</title></rect>")
        b.append(text(left + bw + 6, y + row * 0.6, fmt(v) + ((" " + notes[i]) if notes and notes[i] else ""), 11, SUB))
    with open(os.path.join(OUT, fname), "w") as f:
        f.write(svg(w, h, "".join(b)))


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = json.load(open(os.path.join(ROOT, "results/phase0.json")))

    def get(pair, variant, param):
        for r in rows:
            if r["pair"] == pair and r["variant"].startswith(variant) and r["param"] == param:
                return r["est_total"]
        raise KeyError((pair, variant, param))

    # 1. pattern multipliers
    ratios = [
        ("Batching: 20 creates, 20 txs vs 1 tx", get("3-batch", "N separate", 20) / get("3-batch", "1 tx", 20)),
        ("Big payload: recreate all vs split (50 KB)", get("1-bigfield/random", "A mono", 50000) / get("1-bigfield/random", "B1", 50000)),
        ("Split but fetched vs split (50 KB)", get("1-bigfield/random", "B2", 50000) / get("1-bigfield/random", "B1", 50000)),
        ("Propose/accept vs direct choice", (get("4-workflow", "A1", 1) + get("4-workflow", "A2", 1)) / get("4-workflow", "B direct", 1)),
        ("12 observers on 2 nodes vs none", get("2-observers", "create: 12", 12) / get("2-observers", "create: 0", 0)),
        ("Repetitive 50 KB: recreate vs split", get("1-bigfield/repeat", "A mono", 50000) / get("1-bigfield/repeat", "B1", 50000)),
        ("Double fetch vs single fetch (50 KB)", get("6-dblfetch/random", "fetch", 50000) / get("1-bigfield/random", "B2", 50000)),
    ]
    hbars("Same feature, different structure: cost multiplier", "costly pattern ÷ cheap pattern (PrepareSubmission estimate)",
          [r[0] for r in ratios], [r[1] for r in ratios],
          [ACCENT if r[1] >= 1.5 else GREY for r in ratios], lambda v: f"{v:.2f}×", "ratios.svg", left=300)

    # 2. big field
    sizes = [100, 1000, 10000, 50000]
    grouped_bars("Big payload + status change: splitting helps unless the choice fetches",
                 "cost of one status change by metadata size (random chars)",
                 [f"{s:,} chars" for s in sizes], ["A", "B1", "B2"],
                 [[get("1-bigfield/random", v, s) for v in ("A mono", "B1", "B2")] for s in sizes],
                 [GREY, ACCENT, LIGHT], fname="bigfield.svg",
                 legend=["A recreate all", "B1 split, no fetch", "B2 split + fetch"])

    # 3. batch
    ns = [1, 5, 20]
    grouped_bars("Batching: the ~3.4 KB per-transaction overhead dominates",
                 "cost of minting N tokens: one transaction vs sum of N transactions",
                 [f"N={n}" for n in ns], ["1 tx", "N tx"],
                 [[get("3-batch", "1 tx", n), get("3-batch", "N separate", n)] for n in ns],
                 [ACCENT, GREY], fname="batch.svg", legend=["1 tx with N creates", "N txs (sum)"])

    # 4. observers
    base = get("2-observers", "create: 0", 0)
    cfg = [("1 reader, same node", "create: 1 reader @p1", 1), ("6 readers, same node", "create: 6 readers @p1", 6),
           ("1 reader, 1 other node", "create: 1 reader @p2", 1), ("6 readers, 1 other node", "create: 6 readers @p2", 6),
           ("2 readers, 2 other nodes", "create: 2 readers", 2), ("12 readers, 2 other nodes", "create: 12 readers", 12)]
    deltas = [get("2-observers", v, p) - base for _, v, p in cfg]
    hbars("Observers: recipient nodes matter more than parties", f"extra create cost vs 0 observers (baseline {base:,} B)",
          [c[0] for c in cfg], deltas, [GREY, GREY, ACCENT, ACCENT, ACCENT, ACCENT],
          lambda v: f"+{v:,}B", "observers.svg")

    print("charts written to", OUT)


if __name__ == "__main__":
    main()
