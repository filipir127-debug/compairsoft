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
    r0 = lambda v: int(f"{v:.0f}")           # whole pixels, rounded as before
    out = [(r0(pts[0][0]), r0(pts[0][1]))]   # start point, then three points per curve
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out += [(r0(c1[0]), r0(c1[1])), (r0(c2[0]), r0(c2[1])), (r0(p2[0]), r0(p2[1]))]
    return out


def subpaths(shapes: list[tuple[int, int, list]]) -> str:
    """Shapes (offset x, y, points) as one path in relative coordinates: the same outlines, far fewer
    characters. All blobs turn the same way, so overlaps fill as before (nonzero rule)."""
    def nums(vals):                            # "-" separates numbers by itself
        return "".join((str(v) if v < 0 or i == 0 else f" {v}") for i, v in enumerate(vals))
    d, at = [], (0, 0)
    for x, y, pts in shapes:
        pts = [(px + x, py + y) for px, py in pts]
        d.append("m" + nums([pts[0][0] - at[0], pts[0][1] - at[1]]))
        cur, rel = pts[0], []
        for i in range(1, len(pts), 3):
            rel += [v for px, py in pts[i:i + 3] for v in (px - cur[0], py - cur[1])]
            cur = pts[i + 2]
        d.append("c" + nums(rel) + "z")
        at = pts[0]                            # after z the pen is back at the start point
    return "".join(d)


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
                xs, ys = [p[0] for p in shape], [p[1] for p in shape]
                for dx in (-W, 0, W):          # copies one tile away keep the repeat seamless
                    for dy in (-H, 0, H):
                        x, y = int(f"{cx + ox + dx:.0f}"), int(f"{cy + oy + dy:.0f}")
                        if x + max(xs) > 0 and x + min(xs) < W and y + max(ys) > 0 and y + min(ys) < H:
                            paths.append((x, y, shape))   # only copies that reach into the tile
        layers.append((layer, paths))
    return layers


def svg(name: str, layers) -> str:
    cols = COLOURS[name]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="{cols[0]}"/>']
    out += [f'<path fill="{cols[i]}" d="{subpaths(p)}"/>' for i, p in layers]
    return "".join(out) + "</svg>"


if __name__ == "__main__":
    here = Path(__file__).parent
    geo = tile(81)
    for name in ("light", "dark"):
        (here / f"camo-{name}.svg").write_text(svg(name, geo), encoding="utf-8")
        print(name, len((here / f"camo-{name}.svg").read_bytes()), "bytes")
