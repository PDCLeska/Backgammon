"""Lotus bookmark (Amir, 2026-11-07): traced from his picture (art/lotus.png) the same way as the sunflower
(cad/bookmark_sunflower.py does the tracing; this file sets the lotus's own values and writes its files).

Brass 1 mm (Amir's H62 sheets, 150 x 150), 40 mm wide; a big open window, the lotus at the bottom, the name band down
the left, the string hole on top (6 mm, as the sunflower: a 2.6 mm cord doubled).
The name in a bold serif like the picture's (Liberation Serif Bold = Times New Roman Bold's metrics): closed letter
outlines, POCKETED with the 30 deg engraving bit (the strokes are wide enough, unlike the script).
Run from the repo root:  python cad/bookmark_lotus.py [check] [export]
Out (export/bookmarks/): lotus_on_sheet.dxf (origin = the sheet's front-left corner; layers sheet, outline, cut,
engrave), lotus_on_sheet.png, bookmark_lotus.step / .stl.
"""
import os, sys
import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bookmark_sunflower as bs
import bookmark as bm

ROOT = bs.ROOT
bs.PICTURE = os.path.join(ROOT, "art", "lotus.png")
bs.BAND_PX = (60, 410, 200, 1130)    # inside the picture's name band (x0, y0, x1, y1 px): filled solid, old name gone
bs.THIN = 0.0                        # the lotus lines are kept as drawn (~2 mm: no thinning)
bs.T = 1.0                           # the 1 mm sheet, cut straight through (no thinning step)
bs.STOCK_T = 1.0
bs.FACE_D = 0.0
bs.PLATE = (150.0, 150.0)            # Amir's H62 sheet
bs.ROT = -90                         # lying along X, tab right, name upright (as the sunflower)
bs.MARGIN = 6.0
bs.FONT_FILE = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
if not os.path.exists(bs.FONT_FILE):                       # the laptop: Windows' own Times New Roman Bold
    bs.FONT_FILE = "C:/Windows/Fonts/timesbd.ttf"
bs.NAME_JSON = os.path.join(ROOT, "art", "lotus_name.json")
TEXT_D = 0.15                        # name depth (pocket)
WHITE_SAT, WHITE_V = 0.12, 0.88      # background / cut-outs = near-white; everything else is brass (the picture's
                                     # shiny highlights and dark bevels are all brass: no split lines)


def picture():
    """Brass = not white (the lotus picture is embossed: bright highlights + dark bevels, all metal)."""
    from PIL import Image
    a = np.asarray(Image.open(bs.PICTURE).convert("RGB")).astype(float) / 255
    mx, mn = a.max(2), a.min(2)
    white = ((mx - mn) / np.maximum(mx, 1e-6) < WHITE_SAT) & (mx > WHITE_V)
    gold = ~white
    x0, y0, x1, y1 = bs.BAND_PX
    gold[y0:y1, x0:x1] = True
    ys, xs = np.where(gold)
    px = bs.W / (xs.max() - xs.min())
    return gold, px, (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2


bs.picture = picture                 # bs.masks() / bs.band() use this one
ENGRAVE_TIP = 0.2                    # the 30 deg x 0.2 metal engraving bit's flat tip


def name_loops():
    return bs.name_loops()


def check():
    m = bs.masks()
    X, Y, metal, holes = m
    px = bs.W / (np.where(metal)[1].max() - np.where(metal)[1].min())
    dt = ndimage.distance_transform_edt(metal) * px
    ridge = (dt == ndimage.maximum_filter(dt, size=5)) & (dt > 0.3) & (dt < 2.5)
    inner = (abs(X) < bs.W / 2 - 4) & (Y < -20)
    lw = 2 * dt[ridge & inner]
    print(f"lotus lines {np.median(lw):.2f} mm wide (most {np.percentile(lw, 10):.2f} to {np.percentile(lw, 90):.2f}), "
          f"sheet {bs.T:g} mm")
    bm.T = bs.T
    ok = bm.check(m, PX=px)
    outer, hs = bs.outlines()
    bb = (bs.on_plate() * bs.face2d()).bounding_box()
    fits = bb.min.X >= 3 and bb.min.Y >= 3 and bb.max.X <= bs.PLATE[0] - 3 and bb.max.Y <= bs.PLATE[1] - 3
    print(f"bookmark {np.ptp(outer[:, 0]):.1f} x {np.ptp(outer[:, 1]):.1f}; {len(hs)} cut-outs (string hole "
          f"{np.ptp(hs[0][:, 0]):.1f}); on the {bs.PLATE[0]:.0f} x {bs.PLATE[1]:.0f} sheet x {bb.min.X:.1f}..{bb.max.X:.1f}, "
          f"y {bb.min.Y:.1f}..{bb.max.Y:.1f}  {'OK' if fits else 'NO'}")
    ok &= fits
    # the name: how much of the letters the engraving bit's tip reaches as a pocket
    from matplotlib.path import Path
    loops = name_loops()
    P = np.vstack(loops); g = 0.02
    xs = np.arange(P[:, 0].min() - .3, P[:, 0].max() + .3, g); ys = np.arange(P[:, 1].min() - .3, P[:, 1].max() + .3, g)
    XX, YY = np.meshgrid(xs, ys); pts = np.c_[XX.ravel(), YY.ravel()]
    ins = np.zeros(len(pts), int)
    for l in loops:
        ins ^= Path(l).contains_points(pts).astype(int)
    ins = ins.reshape(XX.shape).astype(bool)
    r = int(round(ENGRAVE_TIP / 2 / g)); yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
    reach = ndimage.binary_opening(ins, xx * xx + yy * yy <= r * r).sum() / ins.sum()
    sw = 2 * np.median(ndimage.distance_transform_edt(ins)[ins & (ndimage.distance_transform_edt(ins) ==
                       ndimage.maximum_filter(ndimage.distance_transform_edt(ins), 5))]) * g
    bx0, bx1, by0, by1 = bs.band()
    print(f"name {bs.NAME!r} in {os.path.basename(bs.FONT_FILE)}: {np.ptp(P[:, 1]):.1f} long x {np.ptp(P[:, 0]):.1f} high "
          f"(band {by1 - by0:.0f} x {bx1 - bx0:.1f}); strokes ~{sw:.2f} mm; the {ENGRAVE_TIP} tip pockets "
          f"{100 * reach:.0f}% of the letters  {'OK' if reach > 0.9 else 'THIN'}")
    print("ALL OK" if ok else "SOMETHING TO FIX")
    return ok


def export():
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from build123d import extrude, Pos, Face, Wire, export_step, export_stl
    out = os.path.join(ROOT, "export", "bookmarks")
    os.makedirs(out, exist_ok=True)
    outer, holes = bs.outlines()
    names = name_loops()
    tf = bs.plate_xy
    doc = ezdxf.new(units=4); msp = doc.modelspace()
    for l in ("sheet", "outline", "cut", "engrave"):
        doc.layers.add(l)
    W_, H_ = bs.PLATE
    msp.add_lwpolyline([(0, 0), (W_, 0), (W_, H_), (0, H_)], close=True, dxfattribs={"layer": "sheet"})
    poly = lambda q, layer: msp.add_lwpolyline([tuple(p) for p in tf(q)], close=True, dxfattribs={"layer": layer})
    poly(outer, "outline")
    for q in holes:
        poly(q, "cut")
    for q in names:                                   # closed letter outlines (counters too): 2D Pocket
        poly(q, "engrave")
    doc.saveas(os.path.join(out, "lotus_on_sheet.dxf"))
    # 3D: the bookmark with the name pocketed
    body = extrude(bs.face2d(), bs.T, dir=(0, 0, 1))
    for f in bs.name_faces():
        body -= Pos(0, 0, bs.T - TEXT_D) * extrude(f, TEXT_D + 0.01, dir=(0, 0, 1))
    export_step(body, os.path.join(out, "bookmark_lotus.step"))
    export_stl(body, os.path.join(out, "bookmark_lotus.stl"), tolerance=0.01, angular_tolerance=0.1)
    bb = body.bounding_box()
    print(f"  export/bookmarks/lotus_on_sheet.dxf (1 outline, {len(holes)} cut-outs, {len(names)} letter outlines); "
          f"bookmark_lotus.step / .stl {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}, valid: {body.is_valid}")
    # preview
    fig, ax = plt.subplots(figsize=(6, 6), dpi=150)
    ax.add_patch(plt.Rectangle((0, 0), W_, H_, fc="#e7d3a0", ec="#8a7340", lw=0.8))
    ax.fill(*tf(outer).T, fc="#cda44a", ec="#3b2a10", lw=0.4)
    for q in holes:
        ax.fill(*tf(q).T, fc="#f4f1ea", lw=0)
    ring = lambda w: np.array([(v.X, v.Y) for v in w.positions(np.linspace(0, 1, 300))])
    mv = bs.on_plate()
    for g in bs.name_faces():
        g = mv * g
        ax.fill(*ring(g.outer_wire()).T, fc="#3b2a10", lw=0)
        for w in g.inner_wires():
            ax.fill(*ring(w).T, fc="#cda44a", lw=0)
    ax.set_xlim(-5, W_ + 5); ax.set_ylim(-5, H_ + 5); ax.set_aspect("equal"); ax.set_xlabel("mm")
    ax.set_title(f"Lotus bookmark on the {W_:.0f} x {H_:.0f} x {bs.T:g} brass sheet (origin front-left)", fontsize=9)
    fig.savefig(os.path.join(out, "lotus_on_sheet.png"), bbox_inches="tight")
    plt.close(fig)
    print("  export/bookmarks/lotus_on_sheet.png")


if __name__ == "__main__":
    args = sys.argv[1:] or ["check"]
    if "check" in args:
        check()
    if "export" in args:
        export()
