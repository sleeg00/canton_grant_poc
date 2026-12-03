"""Turn results/demo-recording.json into an animated, looping terminal SVG (stdlib only).

Usage: python3 -I bench/termsvg.py   -> docs/img/demo.svg
Lines appear at their recorded times (long waits are compressed), the final screen
holds for a few seconds, then the animation loops.
"""
from __future__ import annotations

import json
import os
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_GAP, MIN_GAP, HOLD = 1.6, 0.25, 5.0
FS, LH, CW = 13, 20, 8.3  # font size, line height, approx char width (monospace)
PAD_X, PAD_TOP = 18, 44
BG, FG, DIM, BLUE, GREEN, YELLOW = "#0d1117", "#e6edf3", "#8b949e", "#58a6ff", "#3fb950", "#d29922"


def color_spans(line: str) -> str:
    """Split a line into colored tspans."""
    if line.startswith("$"):
        return f"<tspan fill='{GREEN}'>$</tspan><tspan fill='{FG}'>{escape(line[1:])}</tspan>"
    if line.startswith("▶"):
        return f"<tspan fill='{BLUE}' font-weight='bold'>{escape(line)}</tspan>"
    for mark, col in (("←", GREEN), ("⚠", YELLOW)):
        if mark in line:
            i = line.index(mark)
            return f"<tspan fill='{FG}'>{escape(line[:i])}</tspan><tspan fill='{col}' font-weight='bold'>{escape(line[i:])}</tspan>"
    return f"<tspan fill='{FG}'>{escape(line)}</tspan>"


def main():
    rec = json.load(open(os.path.join(ROOT, "results/demo-recording.json")))
    # compress timing
    times, t, prev = [], 0.6, None
    for ts, _ in rec:
        if prev is not None:
            t += min(MAX_GAP, max(MIN_GAP, ts - prev))
        times.append(t)
        prev = ts
    total = times[-1] + HOLD
    width = int(PAD_X * 2 + CW * max(len(l) for _, l in rec)) + 10
    height = PAD_TOP + LH * len(rec) + 18

    css = [f"text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:{FS}px;white-space:pre}}"]
    body = []
    for i, ((_, line), at) in enumerate(zip(rec, times)):
        p = at / total * 100
        css.append(f"@keyframes l{i}{{0%,{p:.2f}%{{opacity:0}}{p + 0.4:.2f}%,98%{{opacity:1}}100%{{opacity:0}}}}"
                   f".l{i}{{animation:l{i} {total:.2f}s linear infinite;opacity:0}}")
        y = PAD_TOP + LH * i + FS
        body.append(f"<text class='l{i}' x='{PAD_X}' y='{y}' xml:space='preserve'>{color_spans(line)}</text>")

    chrome = (f"<rect width='{width}' height='{height}' rx='10' fill='{BG}'/>"
              f"<circle cx='20' cy='18' r='6' fill='#ff5f56'/><circle cx='40' cy='18' r='6' fill='#ffbd2e'/>"
              f"<circle cx='60' cy='18' r='6' fill='#27c93f'/>"
              f"<text x='{width / 2}' y='22' fill='{DIM}' text-anchor='middle' style='font-size:12px'>canton_toy — live measurement (real output)</text>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' width='{width}' height='{height}'>"
           f"<style>{''.join(css)}</style>{chrome}{''.join(body)}</svg>")
    os.makedirs(os.path.join(ROOT, "docs/img"), exist_ok=True)
    with open(os.path.join(ROOT, "docs/img/demo.svg"), "w") as f:
        f.write(svg)
    print(f"docs/img/demo.svg  {width}x{height}  loop {total:.1f}s  {len(rec)} lines")


if __name__ == "__main__":
    main()
