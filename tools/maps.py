"""Map textures for Cascadia: a design-time utility, not shipped to apps.

Every map is a single-color drawing on the same 1200x600 canvas with the
same line weights (1px, 2.2px every fifth "index" line), so they read as
one family. Maps are drawn in black and used as a mask: cascadia.css
tints them with --app-map-color, so one file serves both modes and any
color.

Motifs (each takes a seed; layout comes from the seed unless pinned):

  peak      one summit, nested topo rings
  river     braided channels, contours of distance-to-water
  weather   isobars around a high and a low
  chart     nautical chart: depth contours plus soundings
  fields    farm parcels of curved furrows
  circuit   a race-track section over valley contours (one track: spa)

Contours come from marching squares, chained into polylines, so lines
never cross.

Usage:
  python3 tools/maps.py motif river --seed 4         # maps/river-4.svg
  python3 tools/maps.py motif peak --seed 9 --out x  # maps/x.svg
  python3 tools/maps.py demo                         # maps/demo-<motif>.svg, for index.html

Pinning an app's map: once a seed looks right, pin what matters with
--pins (JSON keyword arguments for the motif function) so the map stays
the same if the motif code changes, and write it into the app's repo.
Keep the command somewhere in the app, for example:

  python3 tools/maps.py --dir ../myapp/docs/cascadia motif peak --seed 7 \
      --pins '{"at": [0.68, 0.42], "ridge": 2.6}' --out map

Each motif's pins are its keyword arguments: peak(at, ridge),
river(chans), weather(hi, lo), chart(sound_seed, shoal, phase),
fields(parcels), circuit(track).

The page head shows only a centered strip of about 5:1 (roughly y 220-380)
with faded edges. Textures can crop anywhere; anything named (a landmark,
labels) has to sit inside that band. See circuit() for the pattern.
"""
import argparse
import json
import math
import random

W, H = 1200, 600
GX, GY = 240, 120  # heightfield resolution
SX, SY = W / GX, H / GY


# ---------- heightfields ----------

def noise_fn(seed, octaves=4):
    rnd = random.Random(seed)
    waves = [(rnd.uniform(0.6, 1.4) * 2 ** o, rnd.uniform(0, 6.3), rnd.uniform(0, 6.3),
              rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.55 ** o) for o in range(octaves) for _ in range(3)]

    def n(x, y):
        v = 0
        for f, p1, p2, ax, ay, a in waves:
            v += a * math.sin(f * (x * ax + y * ay) * 6 + p1) * math.cos(f * (x * ay - y * ax) * 5 + p2)
        return v
    return n


def field(fn):
    return [[fn(i / GX, j / GY) for i in range(GX + 1)] for j in range(GY + 1)]


def lin(lo, hi, n):
    return [lo + (hi - lo) * k / (n - 1) for k in range(n)]


# ---------- motifs ----------
# Each returns the SVG body for the 1200x600 canvas. Keyword arguments pin
# the layout; left as None, they come from the seed.

def peak(seed, at=None, ridge=None):
    rnd = random.Random(seed)
    px, py = at or (rnd.uniform(0.35, 0.72), rnd.uniform(0.38, 0.55))
    ridge = rnd.uniform(0, 2 * math.pi) if ridge is None else ridge
    n = noise_fn(seed)
    def f(x, y):
        dx, dy = (x - px) * 2.0, (y - py)
        r = math.hypot(dx, dy)
        rg = 0.25 * math.exp(-((math.atan2(dy, dx) - ridge) ** 2) / 0.08) * r
        return 1.6 * math.exp(-r * 2.1) + rg + 0.06 * n(x, y)
    return contour_svg(field(f), lin(0.1, 1.45, 26)) + peak_marker(int(px * W), int(py * H))


def river(seed, chans=None):
    rnd = random.Random(seed)
    # (branch y, spread, phase): every channel leaves the trunk at its branch point
    chans = chans or [(0.0, 0.0, 0.0)] + [
        (rnd.uniform(0.12, 0.65), rnd.choice((-1, 1)) * rnd.uniform(0.2, 1.1), rnd.uniform(0, 3.1))
        for _ in range(6)]
    n = noise_fn(seed)

    def cx(c, y):
        yb, spread, ph = c
        t = max(0.0, y - yb)
        return 0.5 + spread * t ** 1.15 + 0.025 * math.sin(y * 8 + ph)

    def f(x, y):
        d = min(abs(x - cx(c, y)) for c in chans if y >= c[0] - 0.02)
        return d * 4 + 0.04 * n(x, y)
    return contour_svg(field(f), lin(0.05, 1.25, 20))


def weather(seed, hi=None, lo=None):
    rnd = random.Random(seed)
    hi = hi or (rnd.uniform(0.2, 0.42), rnd.uniform(0.35, 0.6))
    lo = lo or (rnd.uniform(0.62, 0.82), rnd.uniform(0.4, 0.65))
    n = noise_fn(seed)
    def f(x, y):
        h = math.exp(-((x - hi[0]) ** 2 * 6 + (y - hi[1]) ** 2 * 9))
        l = math.exp(-((x - lo[0]) ** 2 * 8 + (y - lo[1]) ** 2 * 10))
        return h - 1.1 * l + 0.35 * (x - 0.5) * 0 + 0.04 * n(x, y)
    return contour_svg(field(f), lin(-0.95, 0.95, 20)) + hl_marks(hi, lo)


def chart(seed, sound_seed=None, shoal=None, phase=None):
    rnd = random.Random(seed)
    shoal = shoal or (rnd.uniform(0.3, 0.8), rnd.uniform(0.5, 0.7))
    phase = rnd.uniform(0, 6.3) if phase is None else phase
    n = noise_fn(seed)
    def f(x, y):
        shore = 0.15 + 0.12 * math.sin(x * 4 + phase) + 0.05 * math.sin(x * 11)
        return (y - shore) * 2.2 + 0.08 * n(x, y) + 0.25 * math.exp(-((x - shoal[0]) ** 2 * 30 + (y - shoal[1]) ** 2 * 40))
    hf = field(f)
    s = contour_svg(hf, lin(0.1, 1.9, 10))
    rs = random.Random(seed + 1 if sound_seed is None else sound_seed)
    nums = []
    cells = [(gx, gy) for gx in range(12) for gy in range(7)]
    for gx, gy in cells:
        i = min(GX - 4, max(4, int((gx + 0.5 + rs.uniform(-0.3, 0.3)) * GX / 12)))
        j = min(GY - 4, max(4, int((gy + 0.5 + rs.uniform(-0.3, 0.3)) * GY / 7)))
        v = hf[j][i]
        if v < 0.05:
            continue
        depth = int(v * 14) + 1
        nums.append(f'<text x="{i*SX:.0f}" y="{j*SY:.0f}" font-family="monospace" font-size="15" stroke="none" fill="#000">{depth}</text>')
    return s + "".join(nums)


def fields(seed, parcels=None):
    rnd = random.Random(seed)
    if not parcels:  # two rows of 2-3 parcels, each with its own furrow angle
        cut = rnd.randint(200, 360)
        parcels = []
        for y0, y1 in ((0, cut), (cut, H)):
            xs = sorted(rnd.sample(range(260, 960, 20), rnd.randint(1, 2)))
            for x0, x1 in zip([0] + xs, xs + [W]):
                parcels.append((x0, y0, x1, y1, rnd.randint(-30, 30)))
    out = []
    defs = []
    for k, (x0, y0, x1, y1, ang) in enumerate(parcels):
        defs.append(f'<clipPath id="p{k}"><rect x="{x0+6}" y="{y0+6}" width="{x1-x0-12}" height="{y1-y0-12}"/></clipPath>')
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rows = []
        for r in range(-40, 41):
            off = r * 14
            d = []
            for s in range(0, 29):
                t = -700 + s * 50
                wob = 10 * math.sin(t / 160 + k) + 6 * math.sin(t / 70 + r * 0.05)
                x = cx + t * math.cos(math.radians(ang)) - (off + wob) * math.sin(math.radians(ang))
                y = cy + t * math.sin(math.radians(ang)) + (off + wob) * math.cos(math.radians(ang))
                d.append(f"{'M' if s == 0 else 'L'}{x:.0f} {y:.0f}")
            rows.append(f'<path stroke-width="{2.2 if r % 5 == 0 else 1}" d="{"".join(d)}"/>')
        out.append(f'<g clip-path="url(#p{k})">{"".join(rows)}</g>')
        out.append(f'<rect x="{x0+6}" y="{y0+6}" width="{x1-x0-12}" height="{y1-y0-12}" stroke-width="2.2"/>')
    return f'<defs>{"".join(defs)}</defs>' + "".join(out)


def peak_marker(x, y):
    return f'<path d="M{x} {y-9} L{x+8} {y+5} L{x-8} {y+5}Z" fill="#000" stroke="none"/>'


def hl_marks(hi, lo):
    def H_(x, y):
        return f'<path stroke-width="3" d="M{x-9} {y-12} V{y+12} M{x+9} {y-12} V{y+12} M{x-9} {y} H{x+9}"/>'
    def L_(x, y):
        return f'<path stroke-width="3" d="M{x-7} {y-12} V{y+12} H{x+9}"/>'
    return H_(hi[0] * W, hi[1] * H) + L_(lo[0] * W, lo[1] * H)


# ---------- marching squares ----------

def contours(hf, level):
    segs = []
    for j in range(GY):
        for i in range(GX):
            a, b, c, d = hf[j][i], hf[j][i + 1], hf[j + 1][i + 1], hf[j + 1][i]
            idx = (a > level) | (b > level) << 1 | (c > level) << 2 | (d > level) << 3
            if idx in (0, 15):
                continue

            def lerp(p, q, vp, vq):
                t = (level - vp) / (vq - vp) if vq != vp else 0.5
                return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            P = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            V = [a, b, c, d]
            e = {0: lambda: lerp(P[0], P[1], V[0], V[1]), 1: lambda: lerp(P[1], P[2], V[1], V[2]),
                 2: lambda: lerp(P[2], P[3], V[2], V[3]), 3: lambda: lerp(P[3], P[0], V[3], V[0])}
            table = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)],
                     7: [(3, 2)], 8: [(2, 3)], 9: [(0, 2)], 10: [(0, 1), (2, 3)], 11: [(1, 2)], 12: [(1, 3)],
                     13: [(0, 1)], 14: [(3, 0)]}
            for e1, e2 in table[idx]:
                segs.append((e[e1](), e[e2]()))
    return chain(segs)


def chain(segs):
    key = lambda p: (round(p[0], 4), round(p[1], 4))
    ends = {}
    for s in segs:
        for p in s:
            ends.setdefault(key(p), []).append(s)
    used = set()
    lines = []
    for s in segs:
        if id(s) in used:
            continue
        used.add(id(s))
        line = [s[0], s[1]]
        for direction in (1, 0):
            while True:
                tip = line[-1] if direction else line[0]
                nxt = None
                for t in ends.get(key(tip), []):
                    if id(t) not in used:
                        nxt = t
                        break
                if not nxt:
                    break
                used.add(id(nxt))
                other = nxt[1] if key(nxt[0]) == key(tip) else nxt[0]
                if direction:
                    line.append(other)
                else:
                    line.insert(0, other)
        lines.append(line)
    return lines


def path_d(line, step=2):
    pts = line[::step] + ([line[-1]] if (len(line) - 1) % step else [])
    pts = [(x * SX, y * SY) for x, y in pts]
    if len(pts) < 3:
        return ""
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for k in range(1, len(pts) - 1):  # quadratic smoothing through midpoints
        mx, my = (pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2
        d += f"Q{pts[k][0]:.0f} {pts[k][1]:.0f} {mx:.0f} {my:.0f}"
    d += f"L{pts[-1][0]:.0f} {pts[-1][1]:.0f}"
    return d


def contour_svg(hf, levels, extra=""):
    out = []
    for n, lv in enumerate(levels):
        sw = 2.2 if n % 5 == 4 else 1
        for line in contours(hf, lv):
            if len(line) < 6:
                continue
            d = path_d(line)
            if d:
                out.append(f'<path stroke-width="{sw}" d="{d}"/>')
    return "".join(out) + extra



# ---------- circuit ----------

def circuit(seed, track="spa"):
    """A race-track section over valley contours. One track so far: Spa.

    La Source -> Eau Rouge -> Raidillon: an open track section over valley contours.

    The page head is a wide strip (about 5:1), so the section is drawn
    at FIT scale around the canvas middle: everything named sits in a
    band about 5:1. The straights run on past the band and off canvas.
    """
    FIT, CX, CY, OX, OY = 0.45, 610, 293, 660, 300
    def P(x, y):
        return (OX + (x - CX) * FIT, OY + (y - CY) * FIT)
    base = [(200, 280), (500, 200), (640, 163), (760, 135),
            (840, 112), (895, 118), (912, 148), (885, 178),
            (800, 205), (660, 250), (540, 290),
            (492, 310), (462, 338), (450, 372), (428, 398),
            (392, 404), (352, 392), (318, 396), (290, 418),
            (200, 474), (40, 560)]
    pts = [P(*q) for q in base]
    # extend both ends along their last direction until well off canvas
    def ext(a, b, n=4, step=160):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
        return [(b[0] + dx / L * step * k, b[1] + dy / L * step * k) for k in range(1, n + 1)]
    pts = ext(pts[1], pts[0])[::-1] + pts + ext(pts[-2], pts[-1])
    off = 4  # index shift from the extension, for ticks

    def cr(points):
        P = [points[0]] + points + [points[-1]]
        d = f"M{P[1][0]:.0f} {P[1][1]:.0f}"
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            d += f"C{c1[0]:.0f} {c1[1]:.0f} {c2[0]:.0f} {c2[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}"
        return d

    # valley: lowest at Eau Rouge, rising toward La Source and steeply up Raidillon
    assert track == "spa", f"unknown track {track}"
    n = noise_fn(seed)
    def h(x, y):
        ex, ey = P(0.39 * W, 0.60 * H)  # Eau Rouge, after the fit
        dx, dy = (x - ex / W) / FIT, (y - ey / H) / FIT
        steep = 1.0 + 1.0 * max(0.0, -dx * FIT) * 4
        return math.hypot(dx * 1.1 * steep, dy * 1.5) + 0.025 * n(x, y)
    topo = contour_svg(field(h), lin(0.03, 2.9, 46))
    topo = f'<g stroke-opacity=".45">{topo}</g>'

    trk = cr(pts)
    out = [f'<mask id="trk" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
           f'<rect width="{W}" height="{H}" fill="white"/>'
           f'<path d="{trk}" fill="none" stroke="black" stroke-width="9"/></mask>',
           # knock the contours out under the track so it reads on top
           f'<path d="{trk}" stroke-width="13" mask="url(#trk)"/>',
           f'<path stroke-width="1" stroke-dasharray="2 10" d="{trk}"/>']

    def tick(i, half, sw):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        x, y = pts[i]
        return f'<path stroke-width="{sw}" d="M{x-nx*half:.0f} {y-ny*half:.0f} L{x+nx*half:.0f} {y+ny*half:.0f}"/>'
    out.append(tick(off + 2, 14, 3))  # start / finish before La Source
    # pit lane on the outside of the straight
    lane = [P(*q) for q in [(150, 262), (420, 196), (600, 148)]]
    out.append(f'<path stroke-width="1.5" stroke-dasharray="6 5" d="{cr(lane)}"/>')

    def label(x, y, t, anchor="start"):
        x, y = P(x, y)
        return (f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" fill="#000" stroke="none" '
                f'font-family="ui-monospace,Menlo,monospace" font-size="14" letter-spacing="2.5">{t}</text>')
    out += [label(936, 136, "LA SOURCE"), label(476, 410, "EAU ROUGE"), label(330, 372, "RAIDILLON", "end"),
            label(640, 132, "S/F", "middle")]
    # mask the topo under the track too
    under = (f'<mask id="road" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
             f'<rect width="{W}" height="{H}" fill="white"/><path d="{trk}" fill="none" stroke="black" stroke-width="30"/></mask>')
    return under + f'<g mask="url(#road)">{topo}</g>' + "".join(out)


MOTIFS = {"peak": peak, "river": river, "weather": weather, "chart": chart, "fields": fields, "circuit": circuit}

# The generic set index.html offers.
DEMO = {"peak": 3, "river": 5, "weather": 8, "chart": 2, "fields": 4}


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<g fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')


def write(path, body):
    with open(path, "w") as f:
        f.write(svg(body))
    print(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Generate Cascadia map textures.")
    ap.add_argument("--dir", default="maps", help="output folder (default: maps)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("motif", help="one map from a motif and a seed")
    m.add_argument("motif", choices=MOTIFS)
    m.add_argument("--seed", type=int, default=1)
    m.add_argument("--out", help="file name without .svg (default: <motif>-<seed>)")
    m.add_argument("--pins", default="{}", help='JSON keyword arguments for the motif, e.g. \'{"ridge": 2.6}\'')
    sub.add_parser("demo", help="the generic maps for index.html")
    a = ap.parse_args()

    if a.cmd == "motif":
        try:
            pins = json.loads(a.pins)
            body = MOTIFS[a.motif](a.seed, **pins)
        except (json.JSONDecodeError, TypeError) as e:
            ap.error(f"--pins: {e}")
        write(f"{a.dir}/{a.out or f'{a.motif}-{a.seed}'}.svg", body)
    else:
        for motif, seed in DEMO.items():
            write(f"{a.dir}/demo-{motif}.svg", MOTIFS[motif](seed))
