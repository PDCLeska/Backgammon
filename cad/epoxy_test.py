"""Epoxy test on the maple disc left from the desk clock (Amir, 2026-12-03): the disc cut out of the clock face's
window, 80 across. Two things, both pocketed for epoxy and faced flush after the pour:
  1 the walnut opener's volleyball, reversed (2 mm wood seams, panels filled: opener_wood.ball()),
  2 a width ladder: 4 grooves 1, 1.5, 2, 3 wide (left to right), the same depth, to see which width fills and holds.
One setup. The disc in the L bracket corner: it touches both edges, so its centre is at (R, R) from the corner.
DXF origin = the bracket corner. Run from the repo root:  python cad/epoxy_test.py [check] [export]
"""
import os, sys
import numpy as np
from shapely.geometry import Point, box
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import opener_wood as ow

DISC_D = 80.0                    # Amir
DISC_T = None                    # thickness: not measured yet (the pockets need only ~2)
DEPTH = 1.8                      # pocket depth for the epoxy (facing takes ~0.3). Epoxy: TotalBoat + Black Diamond pigment, blue
BALL_D = 40.0
BALL_C = (0.0, 9.0)              # on the disc, from its centre
LADDER = (1.0, 1.5, 2.0, 3.0)    # groove widths, left to right
LADDER_X = (-15.0, -5.0, 5.0, 15.0)
LADDER_Y = (-31.0, -17.0)        # the grooves run from y0 to y1 (14 long)
CIRCLES = [(-28.0, 12.0, 8.0), (28.0, 12.0, 6.0), (-27.0, -9.0, 12.0), (27.0, -9.0, 10.0)]
                                 # Amir: a few circles on the sides to practise pouring (x, y, diameter)
TOOL = 1.0                       # 1 mm end mill
EDGE = 3.0                       # nothing closer than this to the disc's edge
BRACKET_CLEAR = 2.0              # Amir, 2026-12-07: layer `facing` = a circle the 6 mm O-flute pockets inside (2D Pocket),
FACING_SHIFT = 0.0               #   centred on the disc, BRACKET_CLEAR smaller all round (Amir: just room for the bracket)
                                 #   BRACKET_CLEAR from them and runs off the far edges; only thin slivers by the bracket
                                 #   stay unfaced (wood only, no pockets there)


def facing():
    return Point(FACING_SHIFT, FACING_SHIFT).buffer(DISC_D / 2 + FACING_SHIFT - BRACKET_CLEAR, 256)


def ball():
    ow.BALL_D, ow.HEAD_X = BALL_D, 0.0
    return affinity.translate(ow.ball(), *BALL_C)


def ladder():
    y0, y1 = LADDER_Y
    return [box(x - w / 2, y0, x + w / 2, y1) for x, w in zip(LADDER_X, LADDER)]


def circles():
    return [Point(x, y).buffer(d / 2, 128) for x, y, d in CIRCLES]


def check():
    R = DISC_D / 2
    g = unary_union([ball(), *ladder(), *circles()])
    parts = [ball(), unary_union(ladder()), *circles()]
    gap = min(a.distance(b) for i, a in enumerate(parts) for b in parts[i + 1:])
    print(f"  practice circles {', '.join(f'{d:g}' for *_, d in CIRCLES)}; wood between any two parts {gap:.1f}  "
          f"{'OK' if gap >= 2 else 'NO'}")
    far = max(Point(0, 0).distance(Point(c)) for p in ow.o.polys(g) for c in p.exterior.coords)
    ok = far <= R - EDGE and gap >= 2
    print(f"maple disc {DISC_D:g}: ball {BALL_D:g} (2 mm wood seams), grooves {', '.join(f'{w:g}' for w in LADDER)} "
          f"x {LADDER_Y[1] - LADDER_Y[0]:g} long, all {DEPTH:g} deep; {R - far:.1f} from the edge  {'OK' if ok else 'NO'}")
    narrow = min(LADDER)
    print(f"  the {TOOL:g} mm end mill fits the {narrow:g} groove: {'OK' if narrow >= TOOL else 'NO'} "
          f"(the 1 mm groove is one pass, exactly the bit)")
    fc = facing()
    inside = g.buffer(0.5).within(fc)
    share = fc.intersection(Point(0, 0).buffer(R, 256)).area / (np.pi * R * R)
    print(f"  facing circle {2 * (R + FACING_SHIFT - BRACKET_CLEAR):g} across, centre {R + FACING_SHIFT:g}, {R + FACING_SHIFT:g}: "
          f"{BRACKET_CLEAR:g} from the bracket, every pocket inside {'OK' if inside else 'NO'}, {100 * share:.0f}% of the disc")
    ok = ok and inside
    print("ALL OK" if ok else "SOMETHING TO FIX")
    return ok


def export():
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    R = DISC_D / 2
    out = os.path.join(ROOT, "export", "epoxy_test")
    os.makedirs(out, exist_ok=True)
    mv = lambda g: affinity.translate(g, R, R)
    doc = ezdxf.new(units=4); msp = doc.modelspace()
    for l in ("disc", "ball", "ladder", "circles", "facing"):
        doc.layers.add(l)
    ring = lambda r, layer: msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(r.coords)[:-1]],
                                               close=True, dxfattribs={"layer": layer})
    ring(mv(Point(0, 0).buffer(R, 128)).exterior, "disc")
    for p in ow.o.polys(mv(ball()).simplify(0.01)):
        ring(p.exterior, "ball")
        for i in p.interiors:
            ring(i, "ball")
    for p in ladder():
        ring(mv(p).exterior, "ladder")
    for p in circles():
        ring(mv(p).exterior, "circles")
    ring(mv(facing()).exterior, "facing")
    doc.saveas(os.path.join(out, "epoxy_test.dxf"))
    fig, ax = plt.subplots(figsize=(5, 5), dpi=140)
    MAPLE, YEL = "#e8d3a6", "#1f3f8f"                  # TotalBoat epoxy + Black Diamond pigment, blue (Amir)
    ax.add_patch(plt.Circle((R, R), R, fc=MAPLE, ec="k", lw=0.8))
    for p in ow.o.polys(mv(ball())) + [mv(p) for p in ladder() + circles()]:
        ax.fill(*np.asarray(p.exterior.coords).T, fc=YEL, lw=0)
        for i in p.interiors:
            ax.fill(*np.asarray(i.coords).T, fc=MAPLE, lw=0)
    for x, w in zip(LADDER_X, LADDER):
        ax.text(R + x, R + LADDER_Y[0] - 3, f"{w:g}", ha="center", va="top", fontsize=8)
    ax.set_xlim(-3, DISC_D + 3); ax.set_ylim(-3, DISC_D + 3); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Maple disc {DISC_D:g}: all pockets {DEPTH:g} deep, 1 mm end mill", fontsize=9)
    fig.savefig(os.path.join(out, "epoxy_test.png"), bbox_inches="tight")
    plt.close(fig)
    print("  export/epoxy_test/epoxy_test.dxf / .png (origin = the bracket corner, the disc's centre at "
          f"{R:g}, {R:g})")


if __name__ == "__main__":
    args = sys.argv[1:] or ["check"]
    if "check" in args:
        check()
    if "export" in args:
        export()
