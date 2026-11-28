"""Draw the header's camouflage: US Woodland (M81) for light mode and a Black Woodland recolour for dark
mode. M81 is a US government pattern and in the public domain; this is a clean, seamless redraw of its
look: long, mostly horizontal blotches of brown and dark green on light green, with black "branches".

    python airsoftcompare/static/make_camo.py   -> static/camo-light.svg, static/camo-dark.svg
"""
from __future__ import annotations

import math
import random
from pathlib import Path

W, H = 480, 320   # one tile; the browser repeats it

# base colour, then layers drawn in order: (colour, blobs, size range, stretch range)
PALETTES = {
    "light": ("#7d8957", [("#6b4d31", 26, (20, 40), (1.8, 3.0)),     # brown
                          ("#3d4a2c", 26, (18, 36), (1.8, 3.2)),     # dark green
                          ("#7d8957", 10, (8, 18), (1.6, 2.6)),      # light green breaking the big shapes
                          ("#1d1d19", 34, (5, 12), (2.8, 4.6))]),    # black branches
    "dark": ("#3a3b37", [("#2b2c29", 26, (20, 40), (1.8, 3.0)),
                         ("#4a4b46", 26, (18, 36), (1.8, 3.2)),
                         ("#3a3b37", 10, (8, 18), (1.6, 2.6)),
                         ("#121311", 34, (5, 12), (2.8, 4.6))]),
}


def blob(r: float, stretch: float, rnd: random.Random) -> str:
    """An irregular closed shape around (0, 0), long and lying mostly flat (Catmull-Rom curve)."""
    n = rnd.randint(9, 13)
    turn = rnd.uniform(-0.45, 0.45)              # Woodland's shapes run roughly horizontal
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.22, 0.22)
        rr = r * rnd.uniform(0.45, 1.2)
        x, y = rr * math.cos(a) * stretch, rr * math.sin(a)
        pts.append((x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + "Z"


def tile(name: str, seed: int) -> str:
    base, layers = PALETTES[name]
    rnd = random.Random(seed)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="{base}"/>']
    for colour, count, (lo, hi), (s_lo, s_hi) in layers:
        paths = []
        for _ in range(count):
            cx, cy, r, stretch = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(lo, hi), rnd.uniform(s_lo, s_hi)
            shape = blob(r, stretch, rnd)
            reach = 1.3 * r * stretch
            # drawn again one tile away wherever it crosses an edge, so the tile repeats without seams
            for dx in (-W, 0, W):
                for dy in (-H, 0, H):
                    x, y = cx + dx, cy + dy
                    if -reach < x < W + reach and -reach < y < H + reach:
                        paths.append(f'<path transform="translate({x:.1f} {y:.1f})" d="{shape}"/>')
        out.append(f'<g fill="{colour}">' + "".join(paths) + "</g>")
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    here = Path(__file__).parent
    for name in ("light", "dark"):
        (here / f"camo-{name}.svg").write_text(tile(name, 81), encoding="utf-8")
        print(name, len((here / f"camo-{name}.svg").read_bytes()), "bytes")
