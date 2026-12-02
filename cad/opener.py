"""Bottle opener (Amir, 2026-12-02): a flat "speed opener" bar like his picture (a gold bar, rounded ends, the opening
at the left end, "NC TRI CATCHERS" in a bold comic italic rising to the right, a volleyball at the right end with three
speed swooshes behind it). Our own drawing of that layout, made from shapes and a font, not traced.

40 x 180, from Amir's 3 mm brass plate (200 x 100), the plate to itself (Amir, 2026-12-02: the sunflower was cut
from 1 mm sheet): along the front edge, 10 mm in, the back ~45 mm left for a second try.
Origin (0,0) = the plate's front-left corner.
Cuts: the engraving pocketed 0.3 deep with the 1 mm metal end mill; the opening (contour inside) and the outline
(contour outside, tabs) through the 3 mm with the 3.175 metal end mill.
Run from the repo root:  python cad/opener.py [check] [export]
Out (export/opener/): opener_on_plate.dxf (layers plate, engrave, hole, outline), opener_on_plate.png,
opener_detail.png, opener.step / .stl.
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
L, W, T = 160.0, 40.0, 3.0          # Amir: "around 4 by 18", then "shorten it a bit" (2026-12-02): 160; 3 mm brass
CORNER_R = 14.0                      # the ends: big round corners, as the picture (not a full half circle)
# the opening, as Amir's picture (art/opener.png): nearly the bar's height, straight at the end side; the lip (the
# edge toward the handle, that hooks under the cap's crimp) bulges into the opening and is bevelled: straight along the
# top face, the bulge at the bottom face. A crown cap is 26 across its top, 32 over the crimp.
HOLE_X0 = 16.0                       # the opening's straight end-side edge
HOLE_W = 31.0                        # across the bar (4.5 of brass each side)
HOLE_R_END, HOLE_R_LIP = 4.0, 2.5    # corners: end side, lip side (the 3.175 bit: >= 1.6)
LIP_X, LIP_BULGE = 31.0, 3.0         # the lip at the bottom face: 31 from the end in the middle, 34 at the corners
BEVEL_X = 35.5                       # the lip's top edge (straight): the bevel runs from here down to the bulge
BEVEL_STEPS = (0.6, 1.2, 1.8, 2.4)   # the bevel milled as terraces (2D pockets, 1 mm end mill), then filed smooth
# ---- the engraving ----
TEXT = "NC TRI CATCHERS"
FONT_FILE = os.path.join(ROOT, "art", "fonts", "Bangers-Regular.ttf")
TEXT_H = 10.0                        # cap height (mm)
TEXT_ANGLE = 6.0                     # rising to the right (deg)
TEXT_X0, TEXT_Y0 = 40.0, -1.0        # where the baseline starts (bar frame)
BALL_C, BALL_D = (L - 18.0, 0.0), 27.0  # the volleyball (outer edge of its rim groove), 18 from the right end
BALL_PICTURE = os.path.join(ROOT, "art", "opener.png")   # Amir's picture: the ball is traced from it
BALL_PX = (1680, 160, 2060, 560)     # the ball in the picture (x0, y0, x1, y1 px)
BALL_DARK = 0.65                     # brightness below this = groove (the panels are bright brass)
BALL_SMOOTH = 0.12                   # mm: the traced edges smoothed / simplified this much
SWOOSH_W = 2.2                       # the swooshes' widest (at the ball)
ENGRAVE_D = 0.3                      # pocket depth
ENGRAVE_TOOL = 1.0                   # the 1 mm metal end mill (Amir's O-flute 1 x 3)
CUT_TOOL = 3.175                     # the metal end mill for the opening and the outline
# ---- on the plate ----
PLATE = (200.0, 100.0)               # Amir's 3 mm brass plate (the opener alone on it)
AT = (10.0, 30.0)                    # the bar's left end / centre line on the plate: x 10..170, y 10..50
DENSITY = 8.5                        # brass g/cm3


def rrect(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, 64)


def bar():
    return rrect(0, -W / 2, L, W / 2, CORNER_R)


def lip_x(y):
    """The lip's edge at the bottom face (the through cut), across the bar: bulging into the opening."""
    return LIP_X + LIP_BULGE * (np.asarray(y) / (HOLE_W / 2)) ** 2


def hole():
    """The through cut: straight end side (round corners), the lip bulging in (tighter corners)."""
    H = HOLE_W / 2
    xm = HOLE_X0 + 2 * HOLE_R_END
    a = rrect(HOLE_X0, -H, HOLE_X0 + 30, H, HOLE_R_END).intersection(box(HOLE_X0, -H, xm, H))
    y = np.linspace(-H, H, 121)
    b = Polygon([(xm - 0.5, -H), *zip(lip_x(y), y), (xm - 0.5, H)])
    g = unary_union([a, b])
    return g.buffer(-HOLE_R_LIP, 64).buffer(HOLE_R_LIP, 64)


def bevel_top():
    """The opening at the top face: the lip's edge straight at BEVEL_X (the bevel's top edge)."""
    H = HOLE_W / 2
    g = unary_union([hole(), box(LIP_X - 1, -H, BEVEL_X, H)])
    return g.buffer(-HOLE_R_LIP, 64).buffer(HOLE_R_LIP, 64)


def bevel_steps():
    """The terraces: step i is pocketed 0 -> BEVEL_STEPS[i] where the bevel is at least that deep (depth runs from 0
    at the top edge to T at the bulge). Each reaches 1 mm into the opening (cut through later anyway)."""
    H = HOLE_W / 2
    y = np.linspace(-H, H, 121)
    out = []
    for d in BEVEL_STEPS:
        x = BEVEL_X - d / T * (BEVEL_X - lip_x(y))
        g = Polygon([(LIP_X - 1 - 1, -H), *zip(x, y), (LIP_X - 2, H)]).intersection(bevel_top())
        out.append((d, g.difference(hole().buffer(-1.0))))
    return out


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


def ball():
    """The volleyball traced from Amir's picture: its dark grooves (rim + the three groups of curved seams) ->
    outlines, scaled so the rim's outside is BALL_D, centred on BALL_C."""
    from PIL import Image
    from scipy import ndimage
    import contourpy
    x0, y0, x1, y1 = BALL_PX
    a = np.asarray(Image.open(BALL_PICTURE).convert("RGB")).astype(float)[y0:y1, x0:x1] / 255
    dark = ndimage.binary_opening(a.max(2) < BALL_DARK, np.ones((3, 3)))
    lab, n = ndimage.label(dark)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))  # the dark backdrop touches the crop's edge
    size = [0 if i in edge else ndimage.sum(dark, lab, i) for i in range(1, n + 1)]
    g = lab == 1 + int(np.argmax(size))                   # the ball: the biggest dark shape clear of the edge
    full = ndimage.binary_fill_holes(g)
    cy, cx = ndimage.center_of_mass(full)
    px = BALL_D / (2 * np.sqrt(full.sum() / np.pi))                       # mm per pixel
    f = ndimage.gaussian_filter(g.astype(float), BALL_SMOOTH / px)
    rings = contourpy.contour_generator(z=f).lines(0.5)
    loops = [np.c_[(r[:, 0] - cx) * px, -(r[:, 1] - cy) * px] for r in rings if len(r) > 8]
    shape = Polygon()
    for q in loops:                                       # even-odd: grooves, the panels inside them as islands
        shape = shape.symmetric_difference(Polygon(q).buffer(0))
    return affinity.translate(shape.simplify(BALL_SMOOTH / 4), *BALL_C)


def swooshes():
    """Three speed lines behind the ball: pointed at the left, SWOOSH_W wide where they meet the ball."""
    R = BALL_D / 2
    out = []
    # (start x, start y, end angle on the ball (deg from its centre), sag, width share)
    dx = BALL_C[0] - 162.0                                # (drawn for the ball at x 162: they move with it)
    for x0, y0, ang, sag, ws in [(66 + dx, -13.5, 158, 3.0, 1.0), (88 + dx, -12.5, 182, 2.4, 0.85),
                                 (104 + dx, -15.0, 205, 2.0, 0.7)]:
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
    print(f"  opening {LIP_X - HOLE_X0:g}..{LIP_X + LIP_BULGE - HOLE_X0:g} along x {HOLE_W:g} across; the lip "
          f"{LIP_X:g} from the end (bulging, {LIP_BULGE:g} deep), its top edge {BEVEL_X:g}; brass beside it "
          f"{(W - HOLE_W) / 2:g}, past it {HOLE_X0:g}  (a cap: 26 across, 32 over the crimp)")
    steps = bevel_steps()
    w = [(d, 2 * max(x.buffer(-0.001).bounds[2] - LIP_X, 0)) for d, x in steps]
    narrow = min(g.buffer(-ENGRAVE_TOOL / 2).area for _, g in steps)
    print(f"  bevel: {len(steps)} terraces {', '.join(f'{d:g}' for d, _ in steps)} deep, the 1 mm end mill fits in each: "
          f"{'OK' if narrow > 0 else 'NO'}")
    ok &= narrow > 0
    # the engraving inside the bar, clear of its edge and of the opening
    room = b.buffer(-2.0).difference(bevel_top().buffer(2.0))
    inside = e.difference(room).area < 0.01
    print(f"  engraving 2 mm clear of the edge and the opening: {'OK' if inside else 'NO'}")
    ok &= inside
    # how much of the engraving the 1 mm end mill reaches (pocket): what an opening with its radius keeps
    reach = e.buffer(-ENGRAVE_TOOL / 2, 32).buffer(ENGRAVE_TOOL / 2, 32).intersection(e).area / e.area
    t = text()
    treach = t.buffer(-ENGRAVE_TOOL / 2, 32).buffer(ENGRAVE_TOOL / 2, 32).intersection(t).area / t.area
    print(f"  engraving {e.area:.0f} mm2 ({len(polys(e))} shapes); the {ENGRAVE_TOOL:g} mm end mill pockets "
          f"{100 * reach:.0f}% of it (letters {100 * treach:.0f}%; the rest = sharp corners, swoosh tips and the ball's "
          f"pointed seam ends, left round)  {'OK' if reach > 0.9 else 'THIN'}")
    ok &= reach > 0.9
    tb = t.bounds
    print(f"  name {TEXT!r} in Bangers: {tb[2] - tb[0]:.1f} long, letters {TEXT_H:g} high, rising {TEXT_ANGLE:g} deg")
    # on the plate: inside with the tool's room
    pb = to_plate(b)
    path = pb.buffer(CUT_TOOL / 2 + 0.05)                 # what the outside contour sweeps
    x0, y0, x1, y1 = path.bounds
    fits = x0 >= 0 and y0 >= 0 and x1 <= PLATE[0] and y1 <= PLATE[1]
    print(f"  on the {PLATE[0]:.0f} x {PLATE[1]:.0f} plate: x {pb.bounds[0]:.1f} .. {pb.bounds[2]:.1f}, "
          f"y {pb.bounds[1]:.1f} .. {pb.bounds[3]:.1f}; the outline's bit reaches y {y0:.1f} .. {y1:.1f}  "
          f"{'OK' if fits else 'NO'}")
    ok &= fits
    left = PLATE[1] - pb.bounds[3] - CUT_TOOL - 1
    print(f"  left on the plate behind it: {PLATE[0]:.0f} x {left:.0f} mm (past the bit's path)")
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
    layers = ["plate", "engrave", *[f"bevel_{d:g}" for d in BEVEL_STEPS], "hole", "outline"]
    for l in layers:
        doc.layers.add(l)
    ring = lambda r, layer: msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(r.coords)[:-1]],
                                               close=True, dxfattribs={"layer": layer})
    ring(box(0, 0, *PLATE).exterior, "plate")
    ne = 0
    for p in polys(e.simplify(0.01)):                     # closed outlines; islands (counters, ball panels) too
        ring(p.exterior, "engrave"); ne += 1
        for i in p.interiors:
            ring(i, "engrave"); ne += 1
    for d, g in bevel_steps():                            # terraces: 2D Pocket each, 0 -> d
        for p in polys(to_plate(g).simplify(0.01)):
            ring(p.exterior, f"bevel_{d:g}")
    ring(h.simplify(0.01).exterior, "hole")
    ring(b.simplify(0.01).exterior, "outline")
    doc.saveas(os.path.join(out, "opener_on_plate.dxf"))
    print(f"  export/opener/opener_on_plate.dxf (outline, hole, {len(BEVEL_STEPS)} bevel terraces, {ne} engraving loops, "
          f"plate for reference)")
    # 3D, in the bar's own frame
    from build123d import Face, Wire, extrude, Pos, export_step, export_stl
    wire = lambda r: Wire.make_polygon([(x, y, 0) for x, y in np.asarray(r.coords)[:-1]], close=True)
    face = lambda p: Face(wire(p.exterior), [wire(i) for i in p.interiors])
    body = extrude(face(bar().difference(hole()).simplify(0.01)), T, dir=(0, 0, 1))
    for p in polys(engraving().simplify(0.01)):
        body -= Pos(0, 0, T - ENGRAVE_D) * extrude(face(p), ENGRAVE_D + 0.01, dir=(0, 0, 1))
    for d, g in bevel_steps():
        for p in polys(g.simplify(0.01)):
            body -= Pos(0, 0, T - d) * extrude(face(p), d + 0.01, dir=(0, 0, 1))
    export_step(body, os.path.join(out, "opener.step"))
    export_stl(body, os.path.join(out, "opener.stl"), tolerance=0.01, angular_tolerance=0.1)
    bb = body.bounding_box()
    print(f"  export/opener/opener.step / .stl {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}, valid: {body.is_valid}")
    # preview: the plate with both pieces
    fig, ax = plt.subplots(figsize=(10, 5.4), dpi=160)
    fill = lambda p, **k: ax.fill(*np.asarray(p.exterior.coords).T, **k)
    fill(box(0, 0, *PLATE), fc="#e7d3a0", ec="#8a7340", lw=0.8)
    fill(b, fc="#cda44a", ec="#3b2a10", lw=0.6)
    for (d, g), c in zip(bevel_steps(), ["#c09540", "#b08535", "#a0752b", "#906520"]):
        fill(to_plate(g), fc=c, lw=0)
    fill(to_plate(bevel_top()), fc="none", ec="#3b2a10", lw=0.6)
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
    # close-ups: the opening with its bevel terraces, the ball
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.5), dpi=110)
    for ax, xl in zip(axs, [(0, 50), (L - 38, L + 1)]):
        fill = lambda p, **k: ax.fill(*np.asarray(p.exterior.coords).T, **k)
        fill(bar(), fc="#cda44a", ec="k", lw=0.6)
        for (d, g), c in zip(bevel_steps(), ["#c09540", "#b08535", "#a0752b", "#906520"]):
            for p in polys(g):
                fill(p, fc=c, ec="k", lw=0.2)
        fill(bevel_top(), fc="none", ec="k", lw=0.6)
        fill(hole(), fc="#333", lw=0)
        for p in polys(engraving()):
            fill(p, fc="#6b4a12", lw=0)
            for i in p.interiors:
                ax.fill(*np.asarray(i.coords).T, fc="#cda44a", lw=0)
        ax.set_xlim(*xl); ax.set_ylim(-21, 21); ax.set_aspect("equal"); ax.set_xlabel("mm (the bar's own frame)")
    axs[0].set_title("The opening: through cut (dark), bevel terraces 0.6-2.4 deep, the lip's top edge", fontsize=9)
    axs[1].set_title("The volleyball, traced from the picture", fontsize=9)
    fig.savefig(os.path.join(out, "opener_detail.png"), bbox_inches="tight")
    plt.close(fig)
    print("  export/opener/opener_detail.png")


if __name__ == "__main__":
    args = sys.argv[1:] or ["check"]
    if "check" in args:
        check()
    if "export" in args:
        export()
