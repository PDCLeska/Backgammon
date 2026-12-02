"""Bottle opener (Amir, 2026-12-02): a flat "speed opener" bar like his picture (a gold bar, rounded ends, the opening
at the left end, "NC TRI CATCHERS" in a bold comic italic rising to the right, a volleyball at the right end with three
speed swooshes behind it). Our own drawing of that layout, made from shapes and a font, not traced.

40 x 180, from Amir's 3 mm brass plate (200 x 100), on the same plate as the sunflower bookmark: the strip above it.
Origin (0,0) = the plate's front-left corner, the same zero as the bookmark.
Cuts: the engraving pocketed 0.3 deep with the 1 mm metal end mill; the opening (contour inside) and the outline
(contour outside, tabs) through the 3 mm with the 3.175 metal end mill.
Run from the repo root:  python cad/opener.py [check] [export]
Out (export/opener/): opener_on_plate.dxf (layers plate, bookmark, engrave, hole, outline), opener_on_plate.png,
opener.step / .stl.
"""
import os, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from board import CARVERA_X, CARVERA_Y

# ---- the bar (its own frame: x 0..L along, y -W/2..W/2 across, the opening at x = 0) ----
L, W, T = 180.0, 40.0, 3.0          # Amir: "around 4 by 18", 3 mm brass
CORNER_R = 14.0                      # the ends: big round corners, as the picture (not a full half circle)
# the opening: a crown cap is 26 mm across its top (32 over the crimp). The lip (the hole's edge toward the handle)
# hooks under the crimp while the bar's end presses on the cap's top: lip to end ~ a cap's width.
HOLE_X0, HOLE_X1 = 12.0, 30.0        # the opening, along the bar (the lip at HOLE_X1)
HOLE_W = 24.0                        # across the bar (8 mm of brass each side)
HOLE_R_END, HOLE_R_LIP = 6.0, 2.0    # its corners: round at the end side, tight at the lip (the 3.175 bit: >= 1.6)
# ---- the engraving ----
TEXT = "NC TRI CATCHERS"
FONT_FILE = os.path.join(ROOT, "art", "fonts", "Bangers-Regular.ttf")
TEXT_H = 10.0                        # cap height (mm)
TEXT_ANGLE = 6.0                     # rising to the right (deg)
TEXT_X0, TEXT_Y0 = 40.0, -1.0        # where the baseline starts (bar frame)
BALL_C, BALL_D = (162.0, 0.0), 27.0  # the volleyball (outer edge of its rim groove)
GROOVE = 1.3                         # the ball's lines (wider than the 1 mm end mill)
SWOOSH_W = 2.2                       # the swooshes' widest (at the ball)
ENGRAVE_D = 0.3                      # pocket depth
ENGRAVE_TOOL = 1.0                   # the 1 mm metal end mill (Amir's O-flute 1 x 3)
CUT_TOOL = 3.175                     # the metal end mill for the opening and the outline
# ---- on the plate ----
PLATE = (200.0, 100.0)               # Amir's 3 mm brass plate (the sunflower bookmark is in its front-left corner)
AT = (10.0, 75.0)                    # the bar's left end / centre line on the plate: x 10..190, y 55..95
DENSITY = 8.5                        # brass g/cm3


def rrect(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, 64)


def bar():
    return rrect(0, -W / 2, L, W / 2, CORNER_R)


def hole():
    """The opening: round corners on the end side, tighter ones at the lip (a straight edge across)."""
    y0, y1 = -HOLE_W / 2, HOLE_W / 2
    xm = (HOLE_X0 + HOLE_X1) / 2
    a = rrect(HOLE_X0, y0, HOLE_X1, y1, HOLE_R_END).intersection(box(HOLE_X0, y0, xm, y1))
    b = rrect(HOLE_X0, y0, HOLE_X1, y1, HOLE_R_LIP).intersection(box(xm, y0, HOLE_X1, y1))
    return unary_union([a, b]).buffer(0.001).buffer(-0.001)


def text():
    """The team name: closed letter outlines from the font (counters as holes), rising TEXT_ANGLE."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), TEXT, size=10, prop=FontProperties(fname=FONT_FILE))
    rings = [Polygon(p) for p in tp.to_polygons() if len(p) > 2]
    g = Polygon()
    for r in rings:                                       # even-odd: letters and their counters
        g = g.symmetric_difference(r.buffer(0))
    cap = TextPath((0, 0), "H", size=10, prop=FontProperties(fname=FONT_FILE)).get_extents().height
    g = affinity.scale(g, TEXT_H / cap, TEXT_H / cap, origin=(0, 0))
    g = affinity.rotate(g, TEXT_ANGLE, origin=(0, 0))
    return affinity.translate(g, TEXT_X0, TEXT_Y0)


BALL_ARC = 1.3                       # the seams: circles round a centre this many ball radii out ...
BALL_STRIPE = 0.27                   # ... the two stripes beside each this many ball radii apart


def ball():
    """A volleyball: the rim; three seams curling out from the centre (a pinwheel); in each of the three panels two
    stripes running beside one seam (grooves GROOVE wide)."""
    R = BALL_D / 2
    Ri = R - GROOVE / 2                                  # the rim groove's middle: the seams end there

    def seam(k):                                          # circle k (centre C, radius rho) from the ball's centre to the rim
        ph = np.radians(90 + 120 * k)
        C = BALL_ARC * R * np.array([np.cos(ph), np.sin(ph)])
        rho = np.hypot(*C)
        t = ph + np.pi + np.linspace(0, np.pi, 4000)
        p = C + rho * np.c_[np.cos(t), np.sin(t)]
        return C, rho, p[:np.argmin(np.hypot(*p.T) <= Ri)]

    S = [seam(k) for k in range(3)]
    ang = lambda q: np.arctan2(q[1], q[0])
    parts = [LineString(s[2]).buffer(GROOVE / 2, 16) for s in S]
    for k in range(3):                                    # panel k: between seam k and seam k+1, closed by the rim
        a, b = S[k][2], S[(k + 1) % 3][2]
        a1 = ang(a[-1]); d = (ang(b[-1]) - a1) % (2 * np.pi)
        d = d - 2 * np.pi if d > np.pi else d
        t = a1 + np.linspace(0, d, 200)
        panel = Polygon(np.vstack([a, Ri * np.c_[np.cos(t), np.sin(t)], b[::-1]])).buffer(0)
        C, rho, _ = S[k]
        t = np.linspace(0, 2 * np.pi, 1440)
        for j in (1, 2):
            x = LineString(C + (rho - j * BALL_STRIPE * R) * np.c_[np.cos(t), np.sin(t)]).intersection(panel)
            if not x.is_empty:
                parts.append(x.buffer(GROOVE / 2, 16))
    rim = Point(0, 0).buffer(R, 128).difference(Point(0, 0).buffer(R - GROOVE, 128))
    g = unary_union([unary_union(parts).intersection(Point(0, 0).buffer(R, 128)), rim])
    return affinity.translate(g, *BALL_C)


def swooshes():
    """Three speed lines behind the ball: pointed at the left, SWOOSH_W wide where they meet the ball."""
    R = BALL_D / 2
    out = []
    # (start x, start y, end angle on the ball (deg from its centre), sag, width share)
    for x0, y0, ang, sag, ws in [(66, -13.5, 158, 3.0, 1.0), (88, -12.5, 182, 2.4, 0.85), (104, -15.0, 205, 2.0, 0.7)]:
        e = np.array(BALL_C) + R * np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        p0 = np.array([x0, y0])
        t = np.linspace(0, 1, 80)[:, None]
        mid = (p0 + e) / 2 + np.array([0, -sag])          # bowed down: rising into the ball
        q = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * mid + t ** 2 * e
        d = np.gradient(q, axis=0); nrm = np.c_[-d[:, 1], d[:, 0]] / np.hypot(*d.T)[:, None]
        w = (SWOOSH_W * ws / 2) * np.sin(np.pi / 2 * t[:, 0]) ** 0.8
        out.append(Polygon(np.vstack([q + nrm * w[:, None], (q - nrm * w[:, None])[::-1]])).buffer(0))
    ballgap = Point(BALL_C).buffer(BALL_D / 2 + 1.2, 128)     # a little brass between the swooshes and the rim
    return unary_union(out).difference(ballgap)


def engraving():
    return unary_union([text(), ball(), swooshes()])


def to_plate(g):
    return affinity.translate(g, *AT)


def bookmark_pocket():
    """The sunflower bookmark's thinning pocket on the same plate (to keep clear of)."""
    import bookmark_sunflower as bs
    return Polygon(bs.face_shape())


def polys(g):
    return list(g.geoms) if hasattr(g, "geoms") else [g]


def check():
    ok = True
    b, h, e = bar(), hole(), engraving()
    print(f"bottle opener {L:g} x {W:g} x {T:g} mm brass; bed {CARVERA_X:.0f} x {CARVERA_Y:.0f}: fits "
          f"{'OK' if L + CUT_TOOL < CARVERA_X else 'NO'}")
    part = b.difference(h)
    g = part.area * T / 1000 * DENSITY
    print(f"  weight ~{g:.0f} g (brass {part.area * T / 1000:.1f} cm3)")
    print(f"  opening {HOLE_X1 - HOLE_X0:g} along x {HOLE_W:g} across; lip {HOLE_X1:g} from the end (cap 26-32); "
          f"brass beside it {(W - HOLE_W) / 2:g}, past it {HOLE_X0:g}")
    # the engraving inside the bar, clear of its edge and of the opening
    room = b.buffer(-2.0).difference(h.buffer(2.0))
    inside = e.difference(room).area < 0.01
    print(f"  engraving 2 mm clear of the edge and the opening: {'OK' if inside else 'NO'}")
    ok &= inside
    # how much of the engraving the 1 mm end mill reaches (pocket): what an opening with its radius keeps
    reach = e.buffer(-ENGRAVE_TOOL / 2, 32).buffer(ENGRAVE_TOOL / 2, 32).intersection(e).area / e.area
    t = text()
    treach = t.buffer(-ENGRAVE_TOOL / 2, 32).buffer(ENGRAVE_TOOL / 2, 32).intersection(t).area / t.area
    print(f"  engraving {e.area:.0f} mm2 ({len(polys(e))} shapes); the {ENGRAVE_TOOL:g} mm end mill pockets "
          f"{100 * reach:.0f}% of it (letters {100 * treach:.0f}%; the rest = sharp corners and swoosh tips, left "
          f"round)  {'OK' if reach > 0.9 else 'THIN'}")
    ok &= reach > 0.9
    tb = t.bounds
    print(f"  name {TEXT!r} in Bangers: {tb[2] - tb[0]:.1f} long, letters {TEXT_H:g} high, rising {TEXT_ANGLE:g} deg")
    # on the plate: inside with the tool's room, clear of the bookmark's pocket
    pb = to_plate(b)
    path = pb.buffer(CUT_TOOL / 2 + 0.05)                 # what the outside contour sweeps
    x0, y0, x1, y1 = path.bounds
    fits = x0 >= 0 and y0 >= 0 and x1 <= PLATE[0] and y1 <= PLATE[1]
    print(f"  on the {PLATE[0]:.0f} x {PLATE[1]:.0f} plate: x {pb.bounds[0]:.1f} .. {pb.bounds[2]:.1f}, "
          f"y {pb.bounds[1]:.1f} .. {pb.bounds[3]:.1f}; the outline's bit reaches y {y0:.1f} .. {y1:.1f}  "
          f"{'OK' if fits else 'NO'}")
    ok &= fits
    try:
        gap = path.distance(bookmark_pocket())
        print(f"  brass between its cut and the bookmark's thinning pocket: {gap:.1f} mm  {'OK' if gap >= 1.5 else 'NO'}")
        ok &= gap >= 1.5
    except Exception as ex:                               # the bookmark needs its picture / packages
        print(f"  (bookmark pocket not checked: {ex})")
    print("ALL OK" if ok else "SOMETHING TO FIX")
    return ok


def export():
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = os.path.join(ROOT, "export", "opener")
    os.makedirs(out, exist_ok=True)
    b, h, e = to_plate(bar()), to_plate(hole()), to_plate(engraving())
    doc = ezdxf.new(units=4); msp = doc.modelspace()
    for l in ("plate", "bookmark", "engrave", "hole", "outline"):
        doc.layers.add(l)
    ring = lambda r, layer: msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(r.coords)[:-1]],
                                               close=True, dxfattribs={"layer": layer})
    ring(box(0, 0, *PLATE).exterior, "plate")
    try:
        ring(bookmark_pocket().exterior, "bookmark")
    except Exception:
        pass
    ne = 0
    for p in polys(e.simplify(0.01)):                     # closed outlines; islands (counters, ball panels) too
        ring(p.exterior, "engrave"); ne += 1
        for i in p.interiors:
            ring(i, "engrave"); ne += 1
    ring(h.simplify(0.01).exterior, "hole")
    ring(b.simplify(0.01).exterior, "outline")
    doc.saveas(os.path.join(out, "opener_on_plate.dxf"))
    print(f"  export/opener/opener_on_plate.dxf (outline, hole, {ne} engraving loops, plate + bookmark for reference)")
    # 3D, in the bar's own frame
    from build123d import Face, Wire, extrude, Pos, export_step, export_stl
    wire = lambda r: Wire.make_polygon([(x, y, 0) for x, y in np.asarray(r.coords)[:-1]], close=True)
    face = lambda p: Face(wire(p.exterior), [wire(i) for i in p.interiors])
    body = extrude(face(bar().difference(hole()).simplify(0.01)), T, dir=(0, 0, 1))
    for p in polys(engraving().simplify(0.01)):
        body -= Pos(0, 0, T - ENGRAVE_D) * extrude(face(p), ENGRAVE_D + 0.01, dir=(0, 0, 1))
    export_step(body, os.path.join(out, "opener.step"))
    export_stl(body, os.path.join(out, "opener.stl"), tolerance=0.01, angular_tolerance=0.1)
    bb = body.bounding_box()
    print(f"  export/opener/opener.step / .stl {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}, valid: {body.is_valid}")
    # preview: the plate with both pieces
    fig, ax = plt.subplots(figsize=(10, 5.4), dpi=160)
    fill = lambda p, **k: ax.fill(*np.asarray(p.exterior.coords).T, **k)
    fill(box(0, 0, *PLATE), fc="#e7d3a0", ec="#8a7340", lw=0.8)
    try:
        fill(bookmark_pocket(), fc="#d8bf80", ec="#8a7340", lw=0.5, ls="--")
        ax.text(66, 25, "sunflower bookmark\n(thinning pocket)", ha="center", va="center", fontsize=8, color="#6b5a30")
    except Exception:
        pass
    fill(b, fc="#cda44a", ec="#3b2a10", lw=0.6)
    fill(h, fc="#f4f1ea", ec="#3b2a10", lw=0.6)
    for p in polys(e):
        fill(p, fc="#6b4a12", lw=0)
        for i in p.interiors:
            ax.fill(*np.asarray(i.coords).T, fc="#cda44a", lw=0)
    ax.set_xlim(-5, PLATE[0] + 5); ax.set_ylim(-5, PLATE[1] + 5); ax.set_aspect("equal"); ax.set_xlabel("mm")
    ax.set_title(f"Bottle opener {L:g} x {W:g} x {T:g} on the {PLATE[0]:.0f} x {PLATE[1]:.0f} brass plate "
                 f"(origin front-left)", fontsize=9)
    fig.savefig(os.path.join(out, "opener_on_plate.png"), bbox_inches="tight")
    plt.close(fig)
    print("  export/opener/opener_on_plate.png")


if __name__ == "__main__":
    args = sys.argv[1:] or ["check"]
    if "check" in args:
        check()
    if "export" in args:
        export()
