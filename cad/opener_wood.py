"""Walnut bottle opener with a steel insert (Amir, 2026-12-03, from his picture): a paddle, the handle with
"NC TRI CATCHERS" and two swooshes, a round head with the volleyball; the name, swooshes and ball engraved and filled
with yellow epoxy. On the back a bought stainless insert (TECARATE kit, 1.65" = 42 mm round, two wood screws) sits
flush in a round pocket, a blind recess behind its opening for the cap. The steel does the opening: nothing to test.

Walnut 19 thick (Amir). Two setups, flipped front to back on the L bracket (as the coaster):
  1 back up: the insert pocket, the cap recess, the screw marks (pilot holes drilled by hand).
  2 face up: the name, swooshes, ball (pockets for the epoxy); pour, cure, face flush; then the outline (6 mm O-flute,
    reaches 22) with tabs.
Frame (part): x along (head at +x), y across, centred on the blank; DXFs in each setup's frame as it lies, origin =
the blank's front-left corner (the bracket corner). Setup 1 is turned over about the x axis: X = x, Y = -y.
Run from the repo root:  python cad/opener_wood.py [check] [export]
"""
import os, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import opener as o                                     # the font, the traced ball
from board import CARVERA_X, CARVERA_Y

T = 19.0                         # Amir: walnut ~1.9 cm
LEN = 170.0                      # overall
HEAD_D = 56.0                    # the round head (the insert is 42: 7 of wood round it)
HANDLE_W = 36.0
HANDLE_R = 10.0                  # the handle's end corners
NECK_R = 10.0                    # the fillet where the handle meets the head (>= the 6 mm bit's radius)
HEAD_X = LEN / 2 - HEAD_D / 2    # head centre

# the insert (TECARATE listing: 1.65" across; the rest are PLACEHOLDERS until Amir measures it)
INSERT_D = 40.0                  # Amir, 2026-12-03: 40 mm (measured)
INSERT_FIT = 0.2                 # pocket this much bigger (milled holes come out small)
INSERT_T = 1.6                   # PLACEHOLDER: its thickness (measure): the pocket's depth, flush
OPEN_L, OPEN_W, OPEN_R = 30.0, 22.0, 5.0   # PLACEHOLDER: the recess behind its opening (a bit bigger than the opening)
RECESS = 7.0                     # the cap goes this far in behind the insert (blind: the ball stays whole on the front)
SCREW_SPAN = 34.0                # PLACEHOLDER: between the two screw holes (across the bar, as in the picture)

# the face: pockets for the yellow epoxy
FILL_D = 1.8                     # pocket depth (facing after the pour takes ~0.3: ~1.5 of yellow left)
TEXT = o.TEXT
TEXT_H = 9.0                     # cap height
TEXT_X0, TEXT_Y0, TEXT_ANGLE = -LEN / 2 + 8, -3.0, 0.0
BALL_D = 46.0                    # the ball on the head
BALL_STYLE = "panels"            # Amir, 2026-12-03: "reverse it": the seams stay wood, the panels between them are
                                 # pocketed and filled yellow ("lines" = the seams pocketed instead)
BALL_LINE = 2.0                  # the seams' width (Amir: 2 mm wood lines)
SWOOSH_W = 3.0
FILL_TOOL = 1.0                  # 1 mm end mill for the pockets
CUT_TOOL = 6.0                   # 6 x 22 O-flute for the outline (Amir has it; reaches the 19)
EDGE_CH = 1.0                    # edge chamfers both sides (2D Contour on line, 90 deg V-bit)
THROUGH = 0.3
MARGIN = 6.0                     # outline to the blank's edge (the 6 mm bit + room)
BLANK = (LEN + 2 * (MARGIN + CUT_TOOL / 2), HEAD_D + 2 * (MARGIN + CUT_TOOL / 2))   # smallest blank, x by y


def rrect(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, 64)


def outline():
    handle = rrect(-LEN / 2, -HANDLE_W / 2, HEAD_X, HANDLE_W / 2, HANDLE_R)
    g = unary_union([handle, Point(HEAD_X, 0).buffer(HEAD_D / 2, 128)])
    return g.buffer(NECK_R, 64).buffer(-NECK_R, 64)       # the concave fillets at the neck


def name():
    o.TEXT_H, o.TEXT_X0, o.TEXT_Y0, o.TEXT_ANGLE = TEXT_H, TEXT_X0, TEXT_Y0, TEXT_ANGLE
    return o.text()


def ball():
    """The traced volleyball (opener.ball()) redrawn as even lines BALL_LINE wide: the grooves' centre lines
    (skeleton), then that width round them."""
    from matplotlib.path import Path
    from skimage.morphology import skeletonize
    from shapely.geometry import MultiPoint
    o.BALL_C, o.BALL_D = (0.0, 0.0), BALL_D
    g = o.ball()
    px = 0.05
    xs = np.arange(-BALL_D / 2 - 1, BALL_D / 2 + 1, px)
    X, Y = np.meshgrid(xs, xs)
    pts = np.c_[X.ravel(), Y.ravel()]
    m = np.zeros(len(pts), bool)
    for poly in o.polys(g):
        inside = Path(np.asarray(poly.exterior.coords)).contains_points(pts)
        for h in poly.interiors:
            inside &= ~Path(np.asarray(h.coords)).contains_points(pts)
        m |= inside
    sk = skeletonize(m.reshape(X.shape))
    c = np.c_[X[sk], Y[sk]]
    lines = MultiPoint(c).buffer(BALL_LINE / 2, 8).buffer(0.1).buffer(-0.1).simplify(0.02)
    if BALL_STYLE == "panels":                            # the panels: inside the rim, between the wood seams
        g = Point(0, 0).buffer(BALL_D / 2, 128).difference(lines)
        lines = unary_union([p for p in o.polys(g) if p.area > 2.0 and Point(0, 0).distance(p) < BALL_D / 2 - 3])
    return affinity.translate(lines, HEAD_X, 0)


def swooshes():
    out = []
    for p0, p1, sag, ws in [((-8, -11.5), (HEAD_X - HEAD_D / 2 - 5, -3.0), 2.0, 1.0),
                            ((4, -14.0), (HEAD_X - HEAD_D / 2 - 6, -9.0), 1.5, 0.8)]:
        p0, p1 = np.array(p0, float), np.array(p1, float)
        t = np.linspace(0, 1, 80)[:, None]
        mid = (p0 + p1) / 2 + np.array([0, -sag])
        q = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * mid + t ** 2 * p1
        d = np.gradient(q, axis=0); nrm = np.c_[-d[:, 1], d[:, 0]] / np.hypot(*d.T)[:, None]
        w = (SWOOSH_W * ws / 2) * np.sin(np.pi / 2 * t[:, 0]) ** 0.8
        out.append(Polygon(np.vstack([q + nrm * w[:, None], (q - nrm * w[:, None])[::-1]])).buffer(0))
    return unary_union(out)


def fill():
    return unary_union([name(), swooshes(), ball()])


def insert_pocket():
    return Point(HEAD_X, 0).buffer((INSERT_D + INSERT_FIT) / 2, 128)


def recess():
    return rrect(HEAD_X - OPEN_L / 2, -OPEN_W / 2, HEAD_X + OPEN_L / 2, OPEN_W / 2, OPEN_R)


def screws():
    return [(HEAD_X, -SCREW_SPAN / 2), (HEAD_X, SCREW_SPAN / 2)]


def to_setup(g, back):
    """Part frame -> the setup's frame on the bed (origin: the blank's front-left corner)."""
    if back:
        g = affinity.scale(g, 1, -1, origin=(0, 0))
    return affinity.translate(g, BLANK[0] / 2, BLANK[1] / 2)


def check():
    ok = True
    ol = outline()
    bx, by = BLANK
    print(f"walnut opener {LEN:g} x {HEAD_D:g} (handle {HANDLE_W:g}) x {T:g}; smallest blank {bx:.0f} x {by:.0f}; "
          f"bed {CARVERA_X:.0f} x {CARVERA_Y:.0f}: {'OK' if bx < CARVERA_X and by < CARVERA_Y else 'NO'}")
    # back: insert pocket inside the head with wood round it; recess inside the insert; wood left behind the ball
    rim = (HEAD_D - INSERT_D) / 2
    left = T - INSERT_T - RECESS - FILL_D
    print(f"  back: insert pocket {INSERT_D + INSERT_FIT:.1f} x {INSERT_T:g} deep (wood round it {rim:.1f}); cap recess "
          f"{OPEN_L:g} x {OPEN_W:g}, {INSERT_T + RECESS:.1f} deep; wood left between it and the ball's lines "
          f"{left:.1f}  {'OK' if rim >= 5 and left >= 5 else 'NO'}")
    ok &= rim >= 5 and left >= 5
    sc = max(Point(p).distance(insert_pocket().exterior) for p in screws())
    print(f"  screws {SCREW_SPAN:g} apart, inside the insert; screw 10 long in {T - INSERT_T:.1f} of wood  "
          f"{'OK' if T - INSERT_T > 11 else 'NO'}")
    ok &= T - INSERT_T > 11
    # face: inside the outline with room, the 1 mm end mill reaches
    f = fill()
    room = ol.buffer(-2.5)
    inside = f.difference(room).area < 0.05
    reach = f.buffer(-FILL_TOOL / 2, 32).buffer(FILL_TOOL / 2, 32).intersection(f).area / f.area
    print(f"  face: name, swooshes, ball ({f.area:.0f} mm2) {FILL_D:g} deep, 2.5 inside the edge: "
          f"{'OK' if inside else 'NO'}; the 1 mm end mill pockets {100 * reach:.0f}%  {'OK' if reach > 0.9 else 'THIN'}")
    ok &= inside and reach > 0.9
    nb = name().bounds
    print(f"  name {TEXT!r}: {nb[2] - nb[0]:.1f} long, {TEXT_H:g} high; ball {BALL_D:g}, {BALL_STYLE}: "
          f"{'wood seams ' if BALL_STYLE == 'panels' else 'lines '}{BALL_LINE:g} wide")
    # the 6 mm bit fits the neck's inside curve
    print(f"  outline: 6 mm O-flute, the neck's fillet R{NECK_R:g}  {'OK' if NECK_R >= CUT_TOOL / 2 else 'NO'}")
    print("  PLACEHOLDERS until the insert is measured: thickness, opening, screw spacing")
    print("ALL OK" if ok else "SOMETHING TO FIX")
    return ok


def export():
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = os.path.join(ROOT, "export", "opener_wood")
    os.makedirs(out, exist_ok=True)
    polys = o.polys

    def dxf(name_, layers):
        doc = ezdxf.new(units=4); msp = doc.modelspace()
        ring = lambda r, layer: msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(r.coords)[:-1]],
                                                   close=True, dxfattribs={"layer": layer})
        for layer, g in layers:
            doc.layers.add(layer)
            for p in polys(g.simplify(0.01)):
                ring(p.exterior, layer)
                for i in p.interiors:
                    ring(i, layer)
        doc.saveas(os.path.join(out, name_))
    blank = box(0, 0, *BLANK)
    marks = unary_union([Point(p).buffer(0.75, 16) for p in screws()])
    dxf("opener_wood_1_back.dxf", [("blank", blank), ("insert", to_setup(insert_pocket(), True)),
                                   ("recess", to_setup(recess(), True)), ("screw_marks", to_setup(marks, True)),
                                   ("outline", to_setup(outline(), True))])
    dxf("opener_wood_2_face.dxf", [("blank", blank), ("fill", to_setup(fill(), False)),
                                   ("outline", to_setup(outline(), False))])
    print(f"  export/opener_wood/opener_wood_1_back.dxf, opener_wood_2_face.dxf (blank {BLANK[0]:.0f} x {BLANK[1]:.0f})")
    # 3D
    from build123d import Face, Wire, extrude, Pos, export_step, export_stl
    wire = lambda r: Wire.make_polygon([(x, y, 0) for x, y in np.asarray(r.coords)[:-1]], close=True)
    face = lambda p: Face(wire(p.exterior), [wire(i) for i in p.interiors])
    body = extrude(face(outline().simplify(0.01)), T, dir=(0, 0, 1))
    for p in polys(fill().simplify(0.01)):
        body -= Pos(0, 0, T - FILL_D) * extrude(face(p), FILL_D + 0.01, dir=(0, 0, 1))
    body -= extrude(face(insert_pocket()), INSERT_T, dir=(0, 0, 1))
    body -= extrude(face(recess()), INSERT_T + RECESS, dir=(0, 0, 1))
    export_step(body, os.path.join(out, "opener_wood.step"))
    export_stl(body, os.path.join(out, "opener_wood.stl"), tolerance=0.02, angular_tolerance=0.1)
    print(f"  export/opener_wood/opener_wood.step / .stl, valid: {body.is_valid}")
    # preview: face and back, as seen
    fig, axs = plt.subplots(2, 1, figsize=(9, 7.5), dpi=130)
    WAL, YEL, STEEL = "#6b4226", "#f2b41c", "#c8ccd0"
    for ax, back in zip(axs, (False, True)):
        f = lambda p, **k: ax.fill(*np.asarray(p.exterior.coords).T, **k)
        f(outline(), fc=WAL, ec="#2a180c", lw=0.8)
        if not back:
            for p in polys(fill()):
                f(p, fc=YEL, lw=0)
                for i in p.interiors:
                    ax.fill(*np.asarray(i.coords).T, fc=WAL, lw=0)
            ax.set_title("Face: name, swooshes, ball filled with yellow epoxy", fontsize=10)
        else:
            f(insert_pocket(), fc=STEEL, ec="#555", lw=0.8)
            f(recess(), fc="#3a2416", ec="#555", lw=0.6)
            for p in screws():
                ax.add_patch(plt.Circle(p, 2.2, fc="#9aa", ec="#555", lw=0.6))
            ax.set_title("Back: the steel insert flush in its pocket (recess behind it for the cap)", fontsize=10)
        ax.set_aspect("equal"); ax.set_xlim(-LEN / 2 - 5, LEN / 2 + 5); ax.set_ylim(-HEAD_D / 2 - 4, HEAD_D / 2 + 4)
        ax.axis("off")
    fig.savefig(os.path.join(out, "opener_wood.png"), bbox_inches="tight")
    plt.close(fig)
    print("  export/opener_wood/opener_wood.png")


TEST = (90.0, 60.0)              # the test piece in scrap wood (x by y): the ball + "NC" (Amir, 2026-12-03)


def test_piece():
    """The ball and two letters on a scrap piece, one setup: the 2D Pocket 1.8 deep, to see the 2 mm wood seams."""
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = os.path.join(ROOT, "export", "opener_wood")
    b = affinity.translate(ball(), -HEAD_X + 35, TEST[1] / 2)
    o.TEXT, keep = "NC", o.TEXT
    o.TEXT_H, o.TEXT_X0, o.TEXT_Y0, o.TEXT_ANGLE = TEXT_H, 64, TEST[1] / 2 - TEXT_H / 2, 0.0
    t = o.text(); o.TEXT = keep
    g = unary_union([b, t])
    doc = ezdxf.new(units=4); msp = doc.modelspace()
    for l in ("blank", "fill"):
        doc.layers.add(l)
    ring = lambda r, layer: msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(r.coords)[:-1]],
                                               close=True, dxfattribs={"layer": layer})
    ring(box(0, 0, *TEST).exterior, "blank")
    for p in o.polys(g.simplify(0.01)):
        ring(p.exterior, "fill")
        for i in p.interiors:
            ring(i, "fill")
    doc.saveas(os.path.join(out, "test_ball.dxf"))
    fig, ax = plt.subplots(figsize=(6, 4), dpi=130)
    ax.fill(*np.asarray(box(0, 0, *TEST).exterior.coords).T, fc="#d9b98a", ec="k", lw=0.6)
    for p in o.polys(g):
        ax.fill(*np.asarray(p.exterior.coords).T, fc="#f2b41c", lw=0)
        for i in p.interiors:
            ax.fill(*np.asarray(i.coords).T, fc="#d9b98a", lw=0)
    ax.set_aspect("equal"); ax.set_title(f"Test piece {TEST[0]:g} x {TEST[1]:g}: layer fill = 2D Pocket {FILL_D:g} deep, "
                                         f"1 mm end mill (origin front-left)", fontsize=8)
    fig.savefig(os.path.join(out, "test_ball.png"), bbox_inches="tight"); plt.close(fig)
    print(f"  export/opener_wood/test_ball.dxf / .png ({TEST[0]:g} x {TEST[1]:g}, ball + NC)")


if __name__ == "__main__":
    if "test" in sys.argv[1:]:
        test_piece()
    args = sys.argv[1:] or ["check"]
    if "check" in args:
        check()
    if "export" in args:
        export()
