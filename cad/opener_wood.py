"""Walnut bottle opener with a steel insert (Amir, 2026-12-03, from his picture): a paddle, the handle with
"NC TRI CATCHERS" and two swooshes, a round head with the volleyball; the name, swooshes and ball engraved and filled
with yellow epoxy. On the back a bought stainless insert (TECARATE kit, 1.65" = 42 mm round, two wood screws) sits
flush in a round pocket, a blind recess behind its opening for the cap. The steel does the opening: nothing to test.

Walnut 19 thick (Amir). Two setups, flipped front to back on the L bracket (as the coaster):
  1 back up: the insert pocket, the cap recess, the screw marks (pilot holes drilled by hand), the back edge chamfer.
  2 face up: `fill` (pockets for the epoxy); pour, cure (72 h), back into the bracket corner (XY not re-probed);
    `facing` (6 mm O-flute, Z zero on the highest epoxy); re-zero Z on the wood; `chamfer`; `outline` last (6 mm
    O-flute, reaches 22) with tabs. Everything before the final cut (Amir, 2026-12-03).
Frame (part): x along (head at +x), y across, centred on the blank; DXFs in each setup's frame as it lies, origin =
the blank's front-left corner (the bracket corner). Setup 1 is turned over about the x axis: X = x, Y = -y.
Run from the repo root:  python cad/opener_wood.py [check] [export] [pair]   (pair = two on Amir's 190 x 140 blank)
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

T = 18.5                         # Amir, 2026-12-05: the blank is ~18.5 (was 19)
LEN = 170.0                      # overall
HEAD_D = 56.0                    # the round head (the insert is 42: 7 of wood round it)
HANDLE_W = 36.0
HANDLE_R = 16.0                  # the handle's end: round with a 4 mm flat at the tip (Amir, 2026-12-07; was 10): the N
                                 #   (cut 2026-12-05) stays 3 from the edge
NECK_R = 10.0                    # the fillet where the handle meets the head (>= the 6 mm bit's radius)
HEAD_X = LEN / 2 - HEAD_D / 2    # head centre

# the insert (TECARATE kit): diameter and thickness measured by Amir, opening and screws traced from his scan
INSERT_D = 39.5                  # Amir, 2026-12-09: 39.5 (measured on the insert; was 40 from the listing)
INSERT_FIT = 0.2                 # pocket this much bigger (milled holes come out small)
INSERT_T = 1.85                  # measured (Amir, 2026-12-09): the pocket's depth, flush
# the opening and the screw holes: from Amir's scan (2026-12-09), insert_scan() below
RECESS = 7.0                     # the cap goes this far in behind the insert (blind: the ball stays whole on the front)

# the face: pockets for the yellow epoxy
FILL_D = 1.8                     # pocket depth (facing after the pour takes ~0.3: ~1.5 of yellow left)
TEXT = o.TEXT
TEXT_H = 12.0                    # cap height (Amir, 2026-12-05: larger, was 9)
TEXT_X0, TEXT_Y0, TEXT_ANGLE = -LEN / 2 + 6, 0.5, 0.0   # as cut (2026-12-05): do not move
BALL_D = 46.0                    # the ball on the head
BALL_STYLE = "panels"            # Amir, 2026-12-03: "reverse it": the seams stay wood, the panels between them are
                                 # pocketed and filled yellow ("lines" = the seams pocketed instead)
BALL_LINE = 2.0                  # the seams' width (Amir: 2 mm wood lines)
SWOOSH_W = 3.0
FILL_TOOL = 1.0                  # 1 mm end mill for the pockets
CUT_TOOL = 6.0                   # 6 x 22 O-flute for the outline (Amir has it; reaches the 19)
EDGE_CH = 1.0                    # edge chamfers both sides: layer `chamfer` = the outline, 2D Contour ON LINE with the
                                 # 90 deg V-bit, EDGE_CH deep (the tip on the line: a 1 mm bevel on the part's edge)
FACING_OFF = 4.0                 # layer `facing` = the outline grown by this: 2D Pocket with the 6 mm O-flute after the
                                 # pour (Amir: everything before the final cut; the bit passes fully over the edge)
THROUGH = 0.3
MARGIN = 6.0                     # outline to the blank's edge (the 6 mm bit + room)
BLANK = (LEN + 2 * (MARGIN + CUT_TOOL / 2), HEAD_D + 2 * (MARGIN + CUT_TOOL / 2))   # smallest blank, x by y


def rrect(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, 64)


def outline():
    handle = rrect(-LEN / 2, -HANDLE_W / 2, HEAD_X, HANDLE_W / 2, HANDLE_R)
    g = unary_union([handle, Point(HEAD_X, 0).buffer(HEAD_D / 2, 128)])
    return g.buffer(NECK_R, 64).buffer(-NECK_R, 64)       # the concave fillets at the neck


LETTER_GAP = 1.5                 # Amir, 2026-12-05: no letters touching, no thin wood: at least 1.5 mm of wood between
                                 # letters (the 2 mm seams held on the maple test); counters under this get filled


def glyph(ch, h):
    """One letter from the font, cap height h, counters as holes, its left edge at x=0."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    fp = FontProperties(fname=o.FONT_FILE)
    g = Polygon()
    for r in TextPath((0, 0), ch, size=10, prop=fp).to_polygons():
        if len(r) > 2:
            g = g.symmetric_difference(Polygon(r).buffer(0))
    cap = TextPath((0, 0), "H", size=10, prop=fp).get_extents().height
    g = affinity.scale(g, h / cap, h / cap, origin=(0, 0))
    ps = sorted(o.polys(g), key=lambda p: -p.area)       # a letter in pieces ("!"): the bigger piece cut back to
    for i in range(1, len(ps)):                           #   leave LETTER_GAP of wood to the smaller one
        ps[0] = ps[0].difference(ps[i].buffer(LETTER_GAP, 32))
    def width(c):                                         # the widest a counter is (largest circle inside)
        lo, hi = 0.0, 10.0
        for _ in range(20):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if not c.buffer(-m / 2).is_empty else (lo, m)
        return lo
    keep = []                                             # counters (wood islands) narrower than LETTER_GAP are grown
    for p in ps:                                          #   to it (Amir: the A at 9 high has a 0.8 one), so the
        for q in o.polys(p):                              #   letter keeps its shape and the island holds
            holes = []
            for i in q.interiors:
                c = Polygon(i)
                w = width(c)
                holes.append(c if w >= LETTER_GAP else c.buffer((LETTER_GAP - w) / 2 + 0.03, 32))
            keep.append(Polygon(q.exterior).difference(unary_union(holes)))
    g = unary_union(keep)
    return affinity.translate(g, -g.bounds[0], 0) if not g.is_empty else g


def name(text=None, h=None, x0=None, y0=None):
    """The text laid out letter by letter: each letter moved up to the last one until LETTER_GAP of wood is left."""
    text, h = text or TEXT, h or TEXT_H
    x0 = TEXT_X0 if x0 is None else x0
    y0 = TEXT_Y0 if y0 is None else y0
    out, prev, x = [], None, x0
    for ch in text:
        if ch == " ":
            x += 0.35 * h
            prev = None
            continue
        g = glyph(ch, h)
        if prev is None:
            g = affinity.translate(g, x, 0)
        else:
            lo, hi = prev.bounds[2] - g.bounds[2], prev.bounds[2] + LETTER_GAP
            for _ in range(30):                           # the nearest place with LETTER_GAP to the letter before
                m = (lo + hi) / 2
                lo, hi = (lo, m) if prev.distance(affinity.translate(g, m, 0)) >= LETTER_GAP else (m, hi)
            g = affinity.translate(g, hi, 0)
        out.append(g)
        prev, x = g, g.bounds[2] + LETTER_GAP
    return affinity.translate(affinity.rotate(unary_union(out), TEXT_ANGLE, origin=(x0, 0)), 0, y0)


def thin_wood(g, w=LETTER_GAP):
    """The narrowest wood between pockets of g: wood that a w-wide opening removes (0 area = none thinner than w)."""
    hull = g.convex_hull.buffer(w)
    wood = hull.difference(g)
    return wood.difference(wood.buffer(-w / 2 + 0.01, 16).buffer(w / 2 - 0.01, 16)).buffer(-0.05).area


def ball_curves():
    """The traced volleyball (opener.ball()) as clean centre lines, ball centred on 0,0: the rim one true circle, each
    seam one fitted circular arc, its ends carried on to meet the line it joins. Returns (rim radius, [arc points])."""
    from matplotlib.path import Path
    from skimage.morphology import skeletonize
    from scipy import ndimage
    from shapely.geometry import LineString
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
    sk = skeletonize(m.reshape(X.shape))                  # the grooves' centre lines, 1 pixel wide
    k = np.ones((3, 3)); k[1, 1] = 0
    junction = sk & (ndimage.convolve(sk.astype(int), k, mode="constant") >= 3)
    lab, n = ndimage.label(sk & ~ndimage.binary_dilation(junction, iterations=2), np.ones((3, 3)))
    branches = [np.c_[X[lab == i], Y[lab == i]] for i in range(1, n + 1) if (lab == i).sum() > 10]
    def fit(b):                                           # circle through points (least squares)
        A = np.c_[2 * b, np.ones(len(b))]
        cx, cy, c = np.linalg.lstsq(A, (b ** 2).sum(1), rcond=None)[0]
        return np.array([cx, cy]), np.sqrt(c + cx ** 2 + cy ** 2)

    r = np.hypot(*np.vstack(branches).T)
    outer = [b for b in branches if np.median(np.hypot(*b.T)) > r.max() - 2.5]   # the rim's pieces
    rim_c, rim_r = fit(np.vstack(outer))                  # the rim: one circle through all of them
    for _ in range(2):                                    # then the rim = only the pieces that follow that circle
        outer = [b for b in branches if np.median(abs(np.hypot(*(b - rim_c).T) - rim_r)) < 0.6]
        rim_c, rim_r = fit(np.vstack(outer))
    seams = [b for b in branches if not any(b is q for q in outer)]   # the seams
    branches = [b - rim_c for b in seams]
    seams = branches

    arcs = []
    for b in seams:
        c, rad = fit(b)
        ends = b[np.argsort(((b - b.mean(0)) @ np.linalg.svd(b - b.mean(0))[2][0]))[[0, -1]]]
        if np.ptp(b, axis=0).max() < 3.0 or rad < 2.0:   # a short piece: a straight line (a circle 1 m across)
            u = ends[1] - ends[0]; nrm = np.array([-u[1], u[0]]) / np.hypot(*u)
            c, rad = ends.mean(0) + 1000 * nrm, np.hypot(*(ends.mean(0) + 1000 * nrm - ends[0]))
        th = np.arctan2(b[:, 1] - c[1], b[:, 0] - c[0])
        mid = np.arctan2(np.sin(th).mean(), np.cos(th).mean())   # the branch's middle direction from the centre
        d = (th - mid + np.pi) % (2 * np.pi) - np.pi               # each point's angle from it
        a0, a1 = mid + d.min(), mid + d.max()
        ext = 6.0 / rad                                           # carried on 6 mm each way, cut where it meets
        arcs.append((c, rad, a0 - ext, a1 + ext, a0, a1))
    rim = LineString(np.c_[rim_r * np.cos(np.linspace(0, 2 * np.pi, 361)), rim_r * np.sin(np.linspace(0, 2 * np.pi, 361))])
    pts_of = lambda c, rad, t0, t1: c + rad * np.c_[np.cos(np.linspace(t0, t1, max(int((t1 - t0) * rad / 0.25), 8))),
                                                    np.sin(np.linspace(t0, t1, max(int((t1 - t0) * rad / 0.25), 8)))]
    full = [LineString(pts_of(c, rad, t0, t1)) for c, rad, t0, t1, _, _ in arcs]
    out = []
    for i, (c, rad, t0, t1, b0, b1) in enumerate(arcs):
        others = unary_union([rim] + [f for j, f in enumerate(full) if j != i])
        line = full[i]
        cut = line.intersection(others)
        hits = [q for q in getattr(cut, "geoms", [cut]) if not q.is_empty and q.geom_type == "Point"]
        ang = lambda q: (np.arctan2(q.y - c[1], q.x - c[0]) - t0) % (2 * np.pi) + t0
        tol = 0.3 / rad                                           # 0.3 mm back into the traced part
        lo = max([ang(q) for q in hits if ang(q) <= b0 + tol], default=b0)    # the nearest meeting before its
        hi = min([ang(q) for q in hits if ang(q) >= b1 - tol], default=b1)    #   start, and after its end
        out.append(pts_of(c, rad, lo, hi))
    return rim_r, out


def ball():
    """The volleyball from ball_curves(): smooth lines BALL_LINE wide ("lines"), or the panels between them
    ("panels": the seams stay wood)."""
    from shapely.geometry import LineString
    rim_r, arcs = ball_curves()
    ring = Point(0, 0).buffer(rim_r + BALL_LINE / 2, 256).difference(Point(0, 0).buffer(rim_r - BALL_LINE / 2, 256))
    lines = unary_union([ring] + [LineString(a).buffer(BALL_LINE / 2, 16) for a in arcs])
    if BALL_STYLE == "panels":                            # inside the rim, between the wood seams
        g = Point(0, 0).buffer(rim_r - BALL_LINE / 2 + 0.01, 256).difference(lines)
        lines = unary_union([p for p in o.polys(g) if p.area > 2.0])
    return affinity.translate(lines.simplify(0.01), HEAD_X, 0)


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


def fill(text=None, h=None, x0=None):
    return unary_union([name(text, h, x0), swooshes(), ball()])


INSERT_SCAN = os.path.join(ROOT, "art", "insert_scan_back.jpg")   # Amir's flatbed scan of the insert, inner (flat)
                                   #   side on the glass (2026-12-09: no countersink shine; the first scan, face down, is
                                   #   art/insert_scan.jpg)
INSERT_SCAN_BOX = (0, 1000, 600, None)   # rows, columns (y0, x0, y1, x1) of the scan that hold the insert
SCREW_D, PILOT_D = 2.0, 1.5   # Amir, 2026-12-09: the kit's wood screws are 2 mm; pilot 1.5 in walnut (hardwood:
                               #   ~75% of the screw), drilled by hand on the screw_marks
OPENING_SMOOTH = 1.0   # mm: the traced opening smoothed this much (pixel steps out)
INSERT_SCAN_TURN = 302.5   # deg: the opening traced here, mirrored and turned by this, lies on the first scan's (fit to
                           #   0.5 deg), so the lip ends up where it was: toward the handle
RECESS_OFF = 1.0                 # the cap recess = the scanned opening grown by this (clears the bent lip)


def insert_scan():
    """The insert from the scan, scaled so it is INSERT_D across: (opening polygon, [screw hole centres]) in the part
    frame, centred on the head. The scan shows the insert's inner side = the opener's back seen from the face side,
    so it is only turned (no mirror): the lip (the bent tongue) toward the handle (-x). Lift the handle: the plate on
    the tip side presses the cap top, the lip pulls the cap's edge up, as a church key."""
    from PIL import Image
    from scipy import ndimage
    import contourpy
    y0, x0, y1, x1 = INSERT_SCAN_BOX
    a = np.asarray(Image.open(INSERT_SCAN).convert("L")).astype(float)[y0:y1, x0:x1]
    dark = a < 128
    lab, n = ndimage.label(dark)
    disc = lab == 1 + int(np.argmax(ndimage.sum(dark, lab, range(1, n + 1))))
    full = ndimage.binary_fill_holes(disc)
    cy, cx = ndimage.center_of_mass(full)
    s = INSERT_D / (2 * np.sqrt(full.sum() / np.pi))      # mm per pixel
    lab2, n2 = ndimage.label(full & ~disc)
    holes = [lab2 == i for i in range(1, n2 + 1) if (lab2 == i).sum() > 20]
    holes.sort(key=lambda m: -m.sum())
    t = np.radians(INSERT_SCAN_TURN)
    # scan (u right, v up, mm) -> mirror u -> turn t -> first scan frame (u', v') -> part (x - HEAD_X, y) = (v', u')
    M = np.array([[0, 1], [1, 0]]) @ np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]) @ np.diag([-1, 1])
    f = ndimage.gaussian_filter(holes[0].astype(float), 1.0)
    ring = max(contourpy.contour_generator(z=f).lines(0.5), key=len)
    ring = ring[:-1] if np.allclose(ring[0], ring[-1]) else ring
    seg = np.hypot(*np.diff(np.vstack([ring, ring[:1]]), axis=0).T)   # smooth: resample every 0.05 mm along the line,
    at = np.r_[0, np.cumsum(seg)]                                      #   then a round (wrapping) Gaussian of
    k = np.arange(0, at[-1], 0.05 / s)                                 #   OPENING_SMOOTH mm: the pixel steps go,
    closed = np.vstack([ring, ring[:1]])                               #   the corners stay
    ring = np.c_[np.interp(k, at, closed[:, 0]), np.interp(k, at, closed[:, 1])]
    ring = ndimage.gaussian_filter1d(ring, OPENING_SMOOTH / 0.05, axis=0, mode="wrap")
    insert_scan.smooth_dev = Polygon(ring).hausdorff_distance(Polygon(closed)) * s
    def part(px, py):                                     # scan pixel -> part frame (mm)
        X, Y = M @ [(px - cx) * s, -(py - cy) * s]
        return HEAD_X + X, Y
    # squared up: the opening's long straight sides turned to run across the opener (along y), the smallest turn
    #   from the scan's angle (Amir, 2026-12-09: "why is it rotated? just because it was this way on the scanner?")
    R = np.asarray(Polygon([part(x, y) for x, y in ring]).minimum_rotated_rectangle.exterior.coords)
    e = max((R[i + 1] - R[i] for i in range(2)), key=lambda d: np.hypot(*d))
    a = (np.pi / 2 - np.arctan2(e[1], e[0]) + np.pi / 2) % np.pi - np.pi / 2
    insert_scan.turn = np.degrees(a)
    M = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ M
    opening = Polygon([part(x, y) for x, y in ring]).buffer(0)
    def hole_centre(m):                                   # flat side: the hole is a clean white disc; circle fit to its edge
        ey, ex = np.nonzero(m & ~ndimage.binary_erosion(m))
        A = np.c_[2 * ex, 2 * ey, np.ones(len(ex))]
        fx, fy, c = np.linalg.lstsq(A, ex ** 2 + ey ** 2, rcond=None)[0]
        insert_scan.hole_d = 2 * np.sqrt(c + fx ** 2 + fy ** 2) * s
        return fx, fy
    scr = [part(*hole_centre(m)) for m in holes[1:3]]
    c = np.array([HEAD_X, 0.0])                           # the two holes are made symmetric about the insert's centre
    p1, p2 = np.array(scr[0]) - c, np.array(scr[1]) - c
    insert_scan.asym = np.hypot(*(p1 + p2)) / 2           # how far the fit was off that (mm)
    u = (p1 - p2) / np.hypot(*(p1 - p2))
    r = (np.hypot(*p1) + np.hypot(*p2)) / 2
    scr = [tuple(c + r * u), tuple(c - r * u)]
    Mi = np.linalg.inv(M)
    def back(x, y):                                       # part frame -> scan pixel (for the check picture)
        u, v = Mi @ [x - HEAD_X, y]
        return cx + u / s + x0, cy - v / s + y0
    insert_scan.back = back
    return opening, scr


def insert_overlay(path):
    """The scan with what the files cut drawn on it, mapped back through the same transform: the pocket circle, the
    screw marks, the opening as traced, the recess."""
    from PIL import Image
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    opening, scr = insert_scan()
    bk = insert_scan.back
    img = np.asarray(Image.open(INSERT_SCAN).convert("RGB"))
    y0, x0, y1, x1 = INSERT_SCAN_BOX
    cx, cy = bk(HEAD_X, 0)
    r = (INSERT_D / 2) * np.hypot(*np.subtract(bk(HEAD_X + 10, 0), (cx, cy))) / 10   # in pixels
    fig, ax = plt.subplots(figsize=(6, 6), dpi=150)
    ax.imshow(img)
    line = lambda g, **k: ax.plot(*np.array([bk(x, y) for x, y in np.asarray(g.exterior.coords)]).T, **k)
    line(insert_pocket(), color="lime", lw=1.2, label=f"pocket {INSERT_D + INSERT_FIT:g}")
    line(opening, color="red", lw=1, label="opening (traced)")
    line(recess(), color="orange", lw=1, ls="--", label=f"recess (+{RECESS_OFF:g})")
    for p in scr:
        line(Point(p).buffer(PILOT_D / 2, 32), color="cyan", lw=1.2)
        ax.plot(*bk(*p), "c+", ms=8)
    ax.plot([], [], color="cyan", label=f"screw pilot {PILOT_D:g}")
    ax.set_xlim(cx - r * 1.25, cx + r * 1.25); ax.set_ylim(cy + r * 1.25, cy - r * 1.25); ax.axis("off")
    d = np.hypot(*np.subtract(*scr))
    ax.set_title(f"Insert scan + what gets cut: screws {d:.1f} apart, opening "
                 f"{np.ptp(np.asarray(opening.exterior.coords)[:, 0]):.1f} x "
                 f"{np.ptp(np.asarray(opening.exterior.coords)[:, 1]):.1f}", fontsize=8)
    ax.legend(fontsize=6, loc="lower left")
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def insert_pocket():
    return Point(HEAD_X, 0).buffer((INSERT_D + INSERT_FIT) / 2, 128)


def recess():
    return insert_scan()[0].buffer(RECESS_OFF, 32)


def screws():
    return insert_scan()[1]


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
    opening, scr = insert_scan()
    rim = (HEAD_D - INSERT_D) / 2
    left = T - INSERT_T - RECESS - FILL_D
    print(f"  back: insert pocket {INSERT_D + INSERT_FIT:.1f} x {INSERT_T:g} deep (wood round it {rim:.1f}); cap recess "
          f"(opening + {RECESS_OFF:g}) {np.ptp(np.asarray(recess().exterior.coords)[:, 0]):.1f} x "
          f"{np.ptp(np.asarray(recess().exterior.coords)[:, 1]):.1f}, {INSERT_T + RECESS:.1f} deep; wood left between it and the ball's lines "
          f"{left:.1f}  {'OK' if rim >= 5 and left >= 5 else 'NO'}")
    ok &= rim >= 5 and left >= 5
    sc = max(Point(p).distance(insert_pocket().exterior) for p in screws())
    print(f"  screws {np.hypot(*np.subtract(*scr)):.1f} apart (scan), {min(Point(p).distance(recess()) for p in scr) - PILOT_D / 2:.1f} of "
          f"wood from a {PILOT_D:g} mm pilot to the recess; screw 10 long in {T - INSERT_T:.1f} of wood  "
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
    fo = outline().buffer(FACING_OFF + CUT_TOOL / 2)
    inb = fo.within(box(-BLANK[0] / 2, -BLANK[1] / 2, BLANK[0] / 2, BLANK[1] / 2))
    print(f"  facing: outline + {FACING_OFF:g} (the 6 mm bit reaches {FACING_OFF + CUT_TOOL / 2:g} past the edge), on the "
          f"blank: {'OK' if inb else 'NO'}; chamfer {EDGE_CH:g} both sides (on line, 90 deg V-bit)")
    ok &= inb
    print(f"  insert: {INSERT_D:g} across, {INSERT_T:g} thick (measured), opening + screws from the scan")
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
    marks = unary_union([Point(p).buffer(PILOT_D / 2, 16) for p in screws()])
    dxf("opener_wood_1_back.dxf", [("blank", blank), ("insert", to_setup(insert_pocket(), True)),
                                   ("recess", to_setup(recess(), True)), ("screw_marks", to_setup(marks, True)),
                                   ("chamfer", to_setup(outline(), True))])
    dxf("opener_wood_2_face.dxf", [("blank", blank), ("fill", to_setup(fill(), False)),
                                   ("facing", to_setup(outline().buffer(FACING_OFF, 64), False)),
                                   ("chamfer", to_setup(outline(), False)),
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
    insert_overlay(os.path.join(out, "insert_check.png"))
    print("  export/opener_wood/insert_check.png (the scan with the cuts drawn on it)")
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


# --- two openers on one blank (Amir, 2026-12-05): his 190 x 140 x ~18.5 walnut, nested head to tail (the second turned
# 180 deg, each head beside the other's handle). The first says TEXT (ball, swooshes), the second TEXT2 + a beer mug.
PAIR_BLANK = (190.0, 140.0)      # Amir: ~19 x 14 cm (measure it: the DXFs assume this, the flip is about the long edge)
PAIR_GAP = 10.0                  # between the two outlines (the 6 mm bit + 4)
MAGNET_D, MAGNET_T, MAGNET_FIT = 6.0, 3.0, 0.1   # Amir, 2026-12-07: 3 of his 6 x 3 discs, only in the "Cheers!" one,
MAGNET_X = (-62.0, -34.0, -6.0)  #   flush in the back of the handle, glued, to hang it on the fridge
TEXT2, TEXT2_H, TEXT2_X0 = "Cheers!", 16.0, -72.0   # Amir: the second one says "Cheers!" (bigger: it's short)
MUG_LINE = 3.0                   # Amir's picture, 2026-12-05: a beer mug on the head instead of the ball (line drawing)


def mug():
    """A beer mug, outline only, MUG_LINE wide (the widest groove of the maple test), on the head: body, a D handle,
    foam on top with a line across where it meets the beer."""
    body = rrect(-13, -17, 8, 4, 3)
    foam = unary_union([Point(x, y).buffer(r, 64) for x, y, r in [(-9.5, 7, 5), (-2, 10.5, 6.5), (5, 7, 5)]]
                       + [box(-13, 2, 8, 7)])
    th = np.linspace(np.pi / 2, -np.pi / 2, 40)
    handle = LineString([(8, 0)] + [(12 + 6 * np.cos(t), -6 + 6 * np.sin(t)) for t in th] + [(8, -12)])
    lines = unary_union([body.boundary.difference(foam), foam.boundary, handle])
    return affinity.translate(lines.buffer(MUG_LINE / 2, 16), HEAD_X, 0)


def name2():
    """"Cheers!" centred across the handle (Amir, 2026-12-05)."""
    b = name(TEXT2, TEXT2_H, TEXT2_X0, 0.0).bounds
    return name(TEXT2, TEXT2_H, TEXT2_X0, -(b[1] + b[3]) / 2)


def fill2():
    return unary_union([name2(), mug()])


PIN_D, PIN_FIT, PIN_INTO = 4.0, 0.1, 2.5   # as the coaster (pintest.py): the Carvera's 4 mm pins, 4.1 holes, 2.5 into
                                           #   the spoil board
PIN_X = (-23.0, 17.0)            # on the flip line (y = 0, centre of the blank), between the two handles (20 of waste
                                 #   there), not the same distance from the centre: only the right turn fits


def pins():
    return unary_union([Point(x, 0).buffer((PIN_D + PIN_FIT) / 2, 64) for x in PIN_X])


def magnets():
    return unary_union([Point(x, 0).buffer((MAGNET_D + MAGNET_FIT) / 2, 64) for x in MAGNET_X])


def pair_dy():
    """Centre-to-centre offset across (y) that leaves PAIR_GAP between the two outlines."""
    a, b = outline(), affinity.rotate(outline(), 180, origin=(0, 0))
    lo, hi = 0.0, 150.0
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if a.distance(affinity.translate(b, 0, m)) >= PAIR_GAP else (m, hi)
    return hi


def pair_place(g, i):
    """Part frame -> the pair's frame (centred on the blank): 0 = the first (head +x, at the back), 1 = the second."""
    dy = pair_dy() / 2
    return affinity.translate(g, 0, dy) if i == 0 else affinity.translate(affinity.rotate(g, 180, origin=(0, 0)), 0, -dy)


def pair_setup(g, back):
    if back:
        g = affinity.scale(g, 1, -1, origin=(0, 0))
    return affinity.translate(g, PAIR_BLANK[0] / 2, PAIR_BLANK[1] / 2)


def pair_layers():
    both = lambda f: unary_union([pair_place(f(i), i) for i in (0, 1)])
    fills = lambda i: fill() if i == 0 else fill2()
    marks = lambda i: unary_union([Point(p).buffer(PILOT_D / 2, 16) for p in screws()])
    ol = both(lambda i: outline())
    back = [("insert", both(lambda i: insert_pocket())), ("recess", both(lambda i: recess())),
            ("screw_marks", both(marks)), ("magnets", pair_place(magnets(), 1)), ("chamfer", ol), ("pins", pins())]
    face = [("fill", both(fills)), ("facing", ol.buffer(FACING_OFF, 64)), ("chamfer", ol), ("outline", ol),
            ("pins", pins())]
    return [(l, pair_setup(g, True)) for l, g in back], [(l, pair_setup(g, False)) for l, g in face], ol


def pair_check():
    _, face, ol = pair_layers()
    bx, by = PAIR_BLANK
    a = ol.bounds
    gap = min(p.distance(q) for i, p in enumerate(o.polys(ol)) for q in o.polys(ol)[i + 1:])
    room = min(a[0] + bx / 2, bx / 2 - a[2], a[1] + by / 2, by / 2 - a[3])
    cut_ok = room >= CUT_TOOL / 2 + 3 and gap >= CUT_TOOL + 2
    fo = ol.buffer(FACING_OFF + CUT_TOOL / 2).within(box(-bx / 2, -by / 2, bx / 2, by / 2))
    print(f"two openers on {bx:g} x {by:g} x {T:g}: together {a[2] - a[0]:.0f} x {a[3] - a[1]:.0f}, {gap:.1f} between them, "
          f"{room:.1f} to the blank's edge  {'OK' if cut_ok else 'NO'}; facing on the blank {'OK' if fo else 'NO'}")
    f2 = fill2()
    inside = f2.difference(outline().buffer(-2.5)).area < 0.05
    nb = name2().bounds
    print(f"  second: {TEXT2!r} {nb[2] - nb[0]:.1f} long, {TEXT2_H:g} high, centred across ({nb[1]:+.1f} / {nb[3]:+.1f}), 2.5 inside the edge  {'OK' if inside else 'NO'}")
    mg = magnets()
    m_ok = mg.within(outline().buffer(-5)) and mg.distance(insert_pocket()) > 5
    print(f"  \"Cheers!\": {len(MAGNET_X)} magnets {MAGNET_D:g} x {MAGNET_T:g}, pockets {MAGNET_D + MAGNET_FIT:.1f} x {MAGNET_T:g} deep "
          f"in the back of the handle, {mg.distance(outline().exterior):.1f} from the edge, {mg.distance(insert_pocket()):.1f} "
          f"from the insert, {T - MAGNET_T - FILL_D:.1f} of wood to the face's pockets  {'OK' if m_ok else 'NO'}")
    pc = pins().distance(ol.buffer(FACING_OFF + CUT_TOOL / 2, 64))
    wrong = min(abs(-a - b) for a in PIN_X for b in PIN_X)
    print(f"  pins {PIN_D:g} mm at X {', '.join(f'{x + bx / 2:g}' for x in PIN_X)}, Y {by / 2:g} (both setups): clear of "
          f"the facing and the outline cut by {pc:.1f}; turned the wrong way the holes miss by {wrong:g}  "
          f"{'OK' if pc > 0.5 and wrong > 5 else 'NO'}; holes {T + PIN_INTO:g} deep (through + {PIN_INTO:g} into the spoil board)")
    ok = cut_ok and fo and inside and pc > 0.5 and wrong > 5 and m_ok
    return ok


def pair_export():
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = os.path.join(ROOT, "export", "opener_wood")
    os.makedirs(out, exist_ok=True)
    back, face, ol = pair_layers()
    blank = box(0, 0, *PAIR_BLANK)
    for fn, layers in (("pair_1_back.dxf", back), ("pair_2_face.dxf", face)):
        doc = ezdxf.new(units=4); msp = doc.modelspace()
        ring = lambda r, layer: msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(r.coords)[:-1]],
                                                   close=True, dxfattribs={"layer": layer})
        for layer, g in [("blank", blank)] + layers:
            doc.layers.add(layer)
            for p in o.polys(g.simplify(0.01)):
                ring(p.exterior, layer)
                for i in p.interiors:
                    ring(i, layer)
        doc.saveas(os.path.join(out, fn))
    # the letters alone, in place on the face setup (Amir, 2026-12-05: one file to add to the openers)
    letters = pair_setup(unary_union([pair_place(name(), 0), pair_place(name2(), 1)]), False)
    doc = ezdxf.new(units=4); msp = doc.modelspace(); doc.layers.add("letters")
    for p in o.polys(letters.simplify(0.01)):
        for r in [p.exterior] + list(p.interiors):
            msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(r.coords)[:-1]], close=True,
                               dxfattribs={"layer": "letters"})
    doc.saveas(os.path.join(out, "pair_letters.dxf"))
    # the pins alone (Amir, 2026-12-05: cut first, face up): the blank + the 2 pin holes, the same in both setups
    doc = ezdxf.new(units=4); msp = doc.modelspace()
    for l in ("blank", "pins"):
        doc.layers.add(l)
    msp.add_lwpolyline([(0, 0), (PAIR_BLANK[0], 0), PAIR_BLANK, (0, PAIR_BLANK[1])], close=True,
                       dxfattribs={"layer": "blank"})
    for x in PIN_X:
        msp.add_circle(pair_setup(Point(x, 0), False).coords[0], (PIN_D + PIN_FIT) / 2, dxfattribs={"layer": "pins"})
    doc.saveas(os.path.join(out, "pair_pins.dxf"))
    # the face chamfer alone (Amir, 2026-12-08: after the facing): the two outlines, in place on the face setup
    doc = ezdxf.new(units=4); msp = doc.modelspace(); doc.layers.add("chamfer")
    for p in o.polys(dict(face)["chamfer"].simplify(0.01)):
        msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(p.exterior.coords)[:-1]], close=True,
                           dxfattribs={"layer": "chamfer"})
    doc.saveas(os.path.join(out, "pair_chamfer.dxf"))
    # facing the whole face (Amir, 2026-12-07: the disc wasn't level, so face it all flat before the flip and the
    # chamfer; the back too, after the flip): a rectangle 4 in from every edge (Amir: 3-4 clear of the L bracket), the 6 mm
    # bit pockets inside it; symmetric, so the same file works face up and back up
    m = 4.0
    doc = ezdxf.new(units=4); msp = doc.modelspace()
    for l in ("blank", "facing_all"):
        doc.layers.add(l)
    bx, by = PAIR_BLANK
    msp.add_lwpolyline([(0, 0), (bx, 0), (bx, by), (0, by)], close=True, dxfattribs={"layer": "blank"})
    msp.add_lwpolyline([(m, m), (bx - m, m), (bx - m, by - m), (m, by - m)], close=True,
                       dxfattribs={"layer": "facing_all"})
    doc.saveas(os.path.join(out, "pair_facing_all.dxf"))
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4), dpi=130)
    WAL, FILL, STEEL = "#6b4226", "#f2b41c", "#c8ccd0"
    for ax, layers, title in ((axs[0], back, "1 back up (first)"), (axs[1], face, "2 face up (pour, face, chamfer, outline)")):
        ax.fill(*np.asarray(blank.exterior.coords).T, fc="#e9dcc6", ec="k", lw=0.6)
        d = dict(layers)
        for p in o.polys(d["chamfer"]):
            ax.fill(*np.asarray(p.exterior.coords).T, fc=WAL, ec="#2a180c", lw=0.6)
        if "fill" in d:
            for p in o.polys(d["facing"]):
                ax.plot(*np.asarray(p.exterior.coords).T, "b--", lw=0.6)
            for p in o.polys(d["fill"]):
                ax.fill(*np.asarray(p.exterior.coords).T, fc=FILL, lw=0)
                for i in p.interiors:
                    ax.fill(*np.asarray(i.coords).T, fc=WAL, lw=0)
        else:
            for k, c in (("insert", STEEL), ("recess", "#3a2416"), ("magnets", "#888")):
                for p in o.polys(d[k]):
                    ax.fill(*np.asarray(p.exterior.coords).T, fc=c, ec="#555", lw=0.5)
        for p in o.polys(d["pins"]):
            ax.fill(*np.asarray(p.exterior.coords).T, fc="#c33", lw=0)
        ax.plot(0, 0, "r+", ms=10)
        ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=9)
    fig.suptitle(f"Two openers on {PAIR_BLANK[0]:g} x {PAIR_BLANK[1]:g}: origin (red +) = the bracket corner", fontsize=10)
    fig.savefig(os.path.join(out, "pair.png"), bbox_inches="tight"); plt.close(fig)
    print("  export/opener_wood/pair_1_back.dxf, pair_2_face.dxf, pair_letters.dxf, pair_pins.dxf, pair_chamfer.dxf, pair_facing_all.dxf, pair.png")


LETTERS_TEST = (118.0, 48.0)     # Amir, 2026-12-05: both names alone on scrap, to try the letters first


def letters_test():
    """Both names on a scrap piece (layer fill, 2D Pocket FILL_D with the 1 mm end mill), origin front-left."""
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = os.path.join(ROOT, "export", "opener_wood")
    bx, by = LETTERS_TEST
    a, b = name(), name2()
    a = affinity.translate(a, (bx - a.bounds[2] - a.bounds[0]) / 2, 31 - a.bounds[1])
    b = affinity.translate(b, (bx - b.bounds[2] - b.bounds[0]) / 2, 6 - b.bounds[1])
    g = unary_union([a, b])
    doc = ezdxf.new(units=4); msp = doc.modelspace()
    for l in ("blank", "fill"):
        doc.layers.add(l)
    ring = lambda r, layer: msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in np.asarray(r.coords)[:-1]],
                                               close=True, dxfattribs={"layer": layer})
    ring(box(0, 0, bx, by).exterior, "blank")
    for p in o.polys(g.simplify(0.01)):
        ring(p.exterior, "fill")
        for i in p.interiors:
            ring(i, "fill")
    doc.saveas(os.path.join(out, "letters_test.dxf"))
    fig, ax = plt.subplots(figsize=(7, 3.2), dpi=140)
    ax.fill(*np.asarray(box(0, 0, bx, by).exterior.coords).T, fc="#d9b98a", ec="k", lw=0.6)
    for p in o.polys(g):
        ax.fill(*np.asarray(p.exterior.coords).T, fc="#f2b41c", lw=0)
        for i in p.interiors:
            ax.fill(*np.asarray(i.coords).T, fc="#d9b98a", lw=0)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Letters test {bx:g} x {by:g}: layer fill = 2D Pocket {FILL_D:g} deep, 1 mm end mill, origin "
                 f"front-left; {LETTER_GAP:g} mm wood between letters", fontsize=8)
    fig.savefig(os.path.join(out, "letters_test.png"), bbox_inches="tight"); plt.close(fig)
    inside = g.within(box(3, 3, bx - 3, by - 3))
    ps = o.polys(a) + o.polys(b)
    gap = min(p.distance(q) for i, p in enumerate(ps) for q in ps[i + 1:])
    print(f"  export/opener_wood/letters_test.dxf / .png ({bx:g} x {by:g}; on the piece 3 from the edge: "
          f"{'OK' if inside else 'NO'}; wood between letters at least {gap:.2f}  {'OK' if gap >= LETTER_GAP - 0.01 else 'NO'})")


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
    if "letters" in sys.argv[1:]:
        letters_test()
    args = sys.argv[1:] or ["check"]
    if "check" in args:
        check()
    if "export" in args:
        export()
    if "pair" in args:
        print("PAIR OK" if pair_check() else "PAIR: SOMETHING TO FIX")
        pair_export()
