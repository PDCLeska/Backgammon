import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P, FancyArrowPatch
BRASS, CAP, GLASS, INK = "#cda44a", "#9aa3ad", "#cfe3d6", "#222"
F0, LIP = 16.0, 28.5          # far edge of the opening, lip (from the bar's end), on the bottom face
def rot(pts, a, c):
    a = np.radians(a); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return (np.asarray(pts) - c) @ R.T + c
def bar_section(t=3.0, step=0.0, tongue=(24.5, 28.5)):
    """Side section through the bar's centre line, local (u along from the end, v up from the bottom face)."""
    end = [(0, 0), (F0, 0), (F0, t), (0, t)]
    if step:   # thin stainless: the tongue pressed down by `step`
        a, b = tongue
        handle = [(a, -step), (b, -step), (b + 3, 0), (70, 0), (70, t), (b + 3, t), (b, t - step), (a, t - step)]
    else:
        handle = [(LIP, 0), (70, 0), (70, t), (LIP, t)]
    return end, handle
def place(local, ang, corner_local, corner_xy):
    pts = np.asarray(local, float) - corner_local
    return rot(pts, ang, (0, 0)) + corner_xy
def cap_poly():
    top = [(-13.3, 6.0), (13.3, 6.0)]
    right = [(13.3, 6.0), (14.2, 5.2), (14.6, 3.5), (15.6, 1.4), (16.0, 0.5), (15.6, 0.5), (15.0, 1.4), (14.0, 3.5), (13.6, 5.0), (13.0, 5.6)]
    left = [(-x, z) for x, z in right][::-1]
    return [(-13.0, 5.6), *[(-x, z) for x, z in right[::-1][:-1]][::-1][::-1], ] if False else \
        [(-13.3, 6.0), (13.3, 6.0), *right[1:], (-13.0, 5.6), *[(-x, z) for x, z in right[1:]][::-1]]
def glass():
    return [(-12.9, 5.4), (12.9, 5.4), (12.9, 1.0), (13.4, 0.2), (13.4, -2.5), (11.5, -4.5), (11.5, -30), (-11.5, -30), (-11.5, -4.5), (-13.4, -2.5), (-13.4, 0.2), (-12.9, 1.0)]
def draw_bottle(ax, ang=0.0, pivot=(-16, 0.5)):
    ax.add_patch(P(glass(), fc=GLASS, ec="#7a9a85", lw=0.8))
    ax.add_patch(P(rot(cap_poly(), ang, pivot), fc=CAP, ec=INK, lw=0.8))
def draw_bar(ax, t, step, ang, corner_xy, corner_local):
    for part in bar_section(t, step):
        ax.add_patch(P(place(part, ang, np.array(corner_local), np.array(corner_xy)), fc=BRASS, ec=INK, lw=0.9, zorder=3))
def setup(ax, title):
    ax.set_aspect("equal"); ax.set_xlim(-24, 44); ax.set_ylim(-24, 26); ax.axis("off"); ax.set_title(title, fontsize=11, loc="left")
fig = plt.figure(figsize=(15, 10.5), dpi=130)
gs = fig.add_gridspec(2, 2, hspace=0.12, wspace=0.05)
# ---- 1: top view of the end, where the side view cuts ----
ax = fig.add_subplot(gs[0, 0]); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("1  From above: the opener's end, the cap under it", fontsize=11, loc="left")
from shapely.geometry import box, Point
b = box(14, -20, 60, 20).union(Point(14, 6).buffer(14, 64)).union(Point(14, -6).buffer(14, 64)).union(box(0, -6, 20, 6))
ax.fill(*np.asarray(b.exterior.coords).T, fc=BRASS, ec=INK, lw=0.9)
y = np.linspace(-15.5, 15.5, 60); lip = LIP + np.where(abs(y) < 7.5, 2 * (1 - (y / 7.5) ** 2), 0) - 2
hole = np.vstack([[F0, -15.5], [F0, 15.5], *np.c_[lip, y][::-1]])
ax.fill(*hole.T, fc="white", ec=INK, lw=0.9)
cap_c = (F0 - 5.7 / 0.87, 0)
ax.add_patch(plt.Circle(cap_c, 16, fc="none", ec="#556", lw=1.2, ls="--"))
ax.text(cap_c[0], -17.5, "cap (32 mm over the crimp)", ha="center", va="top", fontsize=8, color="#556")
ax.plot([-3, 62], [0, 0], color="#c33", lw=1.2, ls="-."); ax.text(62, 1, "side view\ncut here", color="#c33", fontsize=8)
ax.annotate("the lip", (LIP, 0), (40, 12), fontsize=10, arrowprops=dict(arrowstyle="->"))
ax.annotate("far edge", (F0, 8), (2, 24), fontsize=10, arrowprops=dict(arrowstyle="->"))
ax.text(-2, -24, "end of the bar", fontsize=9); ax.text(48, -24, "handle →", fontsize=9)
ax.set_xlim(-6, 72); ax.set_ylim(-28, 28)
# ---- 2: catch ----
ax = fig.add_subplot(gs[0, 1]); setup(ax, "2  Tilt the opener ~30°, handle low: it catches")
lipc = np.array([16.6, -0.1]); ang = -np.degrees(np.arcsin((6.0 - lipc[1]) / (LIP - F0)))
draw_bottle(ax); draw_bar(ax, 3.0, 0, ang, lipc, (LIP, 0))
far = place([(F0, 0)], ang, np.array([LIP, 0]), lipc)[0]
ax.plot(*far, "o", ms=7, mfc="none", mec="#c33", mew=2, zorder=5); ax.plot(*lipc, "o", ms=7, mfc="none", mec="#c33", mew=2, zorder=5)
ax.annotate("far edge pushes\ndown on the cap's top", far, (-22, 20), fontsize=9.5, arrowprops=dict(arrowstyle="->", color="#c33"))
ax.annotate("lip's BOTTOM corner\nhooks under the crimp", lipc, (20, -16), fontsize=9.5, arrowprops=dict(arrowstyle="->", color="#c33"))
ax.annotate("3 mm brass", place([(40, 3)], ang, np.array([LIP, 0]), lipc)[0], (30, 14), fontsize=9.5, arrowprops=dict(arrowstyle="->"))
ax.text(-23, -22, f"lip to far edge {LIP - F0:.1f} mm, cap top 6 mm above the crimp's edge -> tilt {abs(ang):.0f}°", fontsize=8.5, color="#444")
# ---- 3: lift ----
ax = fig.add_subplot(gs[1, 0]); setup(ax, "3  Lift the handle: the lip pulls the crimp up, the cap pops")
d = 10
pv = np.array(far)
draw_bottle(ax, ang=d, pivot=(-16, 0.5))
ax.patches[-1].remove()
ax.add_patch(P(rot(cap_poly(), d, pv), fc=CAP, ec=INK, lw=0.8))
draw_bar(ax, 3.0, 0, ang + d, rot([lipc], d, pv)[0], (LIP, 0))
arr = FancyArrowPatch((36, -14), (36, 4), arrowstyle="-|>", mutation_scale=18, color="#c33", lw=2); ax.add_patch(arr)
ax.text(37.5, -6, "lift", color="#c33", fontsize=11)
ax.plot(*pv, "o", ms=7, mfc="none", mec="#c33", mew=2, zorder=5); ax.annotate("pivot: the far edge\nholds the cap down", pv, (-22, 20), fontsize=9.5, color="#c33", arrowprops=dict(arrowstyle="->", color="#c33"))
ax.annotate("the lip lifts\nthe crimp", rot([lipc], d, pv)[0], (18, -18), fontsize=9.5, color="#c33", arrowprops=dict(arrowstyle="->", color="#c33"))
# ---- 4: thin stainless with the pressed step ----
ax = fig.add_subplot(gs[1, 1]); setup(ax, "4  Your Carlsberg: thin steel, the tongue pressed down = the same job")
t, st = 1.3, 1.5
lipc2 = np.array([16.6, -0.1]); ang2 = -np.degrees(np.arcsin((6.0 - lipc2[1] - st) / (LIP - F0)))
draw_bottle(ax); draw_bar(ax, t, st, ang2, lipc2 + rot([(0, st)], ang2, (0, 0))[0], (LIP, 0))
ax.annotate("tongue pressed\ndown ~1.5 mm", lipc2, (20, -16), fontsize=9.5, arrowprops=dict(arrowstyle="->", color="#c33"))
ax.text(-23, -22, f"thin (1.3 mm): the step lets it catch at a smaller tilt (~{abs(ang2):.0f}°).\n"
        "Thin steel needs it; 3 mm brass works without it, at a steeper tilt.", fontsize=8.5, color="#444")
fig.savefig(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))), "docs", "img", "opener_how_it_works.png"), bbox_inches="tight")
print(ang, ang2)
