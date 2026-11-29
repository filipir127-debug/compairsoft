"""Draw the header's camouflage: US Woodland (M81) for light mode and Black Woodland for dark mode.
M81 is a US government pattern and in the public domain. This is a seamless redraw that follows the
real pattern's colours and coverage (sampled from photos of the fabric): brown ground about a third,
khaki about a third, green about a sixth, black "branches" about a sixth. Black Woodland is the same
pattern in greys.

    python airsoftcompare/static/make_camo.py   -> static/camo-light.svg, static/camo-dark.svg
"""
from __future__ import annotations

import math
import random
from pathlib import Path

W, H = 640, 400   # one tile; the browser repeats it

# ground, green, khaki, black
COLOURS = {
    "light": ("#4e3b2d", "#4c5941", "#7d7055", "#292529"),
    "dark": ("#1f1f1f", "#3e3f3f", "#626163", "#09090b"),
}


def blob(r: float, stretch: float, rnd: random.Random, wobble: float = 0.35) -> str:
    """An irregular rounded shape around (0, 0), lying roughly flat (closed Catmull-Rom curve)."""
    n = rnd.randint(8, 12)
    turn = rnd.uniform(-0.5, 0.5)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.2, 0.2)
        rr = r * rnd.uniform(1 - wobble, 1 + wobble * 0.6)
        x, y = rr * math.cos(a) * stretch, rr * math.sin(a)
        pts.append((x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)))
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.0f} {c1[1]:.0f} {c2[0]:.0f} {c2[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}"
    return d + "Z"


def cluster(rnd: random.Random, parts: int, r: tuple, stretch: tuple, step: float) -> list[tuple]:
    """A lobed shape: a few blobs strung along a wandering line (khaki lobes, black branches)."""
    out, x, y, heading = [], 0.0, 0.0, rnd.uniform(-0.6, 0.6) + rnd.choice((0, math.pi))
    for _ in range(parts):
        rr = rnd.uniform(*r)
        out.append((x, y, blob(rr, rnd.uniform(*stretch), rnd)))
        heading += rnd.uniform(-1.1, 1.1)
        x += math.cos(heading) * step * rr
        y += math.sin(heading) * step * rr * 0.6
    return out


def tile(seed: int) -> list[tuple[int, list[str]]]:
    """Geometry shared by both colourways: (layer index, paths)."""
    rnd = random.Random(seed)
    layers = []
    # layer 1 green, 2 khaki, 3 black: (count, parts, radius, stretch, step)
    spec = {1: (12, (2, 3), (26, 40), (1.5, 2.2), 1.3),
            2: (12, (2, 4), (22, 36), (1.4, 2.1), 1.4),
            3: (12, (4, 6), (10, 16), (1.6, 2.4), 1.7)}
    for layer, (count, parts, r, st, step) in spec.items():
        paths = []
        cols = 4                               # spread evenly: one shape per cell of a jittered grid
        rows = math.ceil(count / cols)
        for k in range(count):
            cx = (k % cols + rnd.uniform(0.1, 0.9)) * W / cols
            cy = (k // cols + rnd.uniform(0.1, 0.9)) * H / rows
            for ox, oy, shape in cluster(rnd, rnd.randint(*parts), r, st, step):
                reach = 160
                for dx in (-W, 0, W):          # copies one tile away keep the repeat seamless
                    for dy in (-H, 0, H):
                        x, y = cx + ox + dx, cy + oy + dy
                        if -reach < x < W + reach and -reach < y < H + reach:
                            paths.append(f'<path transform="translate({x:.0f} {y:.0f})" d="{shape}"/>')
        layers.append((layer, paths))
    return layers


def svg(name: str, layers) -> str:
    cols = COLOURS[name]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="{cols[0]}"/>']
    out += [f'<g fill="{cols[i]}">' + "".join(p) + "</g>" for i, p in layers]
    return "".join(out) + "</svg>"


if __name__ == "__main__":
    here = Path(__file__).parent
    geo = tile(81)
    for name in ("light", "dark"):
        (here / f"camo-{name}.svg").write_text(svg(name, geo), encoding="utf-8")
        print(name, len((here / f"camo-{name}.svg").read_bytes()), "bytes")
