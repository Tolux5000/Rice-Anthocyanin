# 2D drawing: collimator angles + lines of sight to the kernel (side view X-Z).
# Zoomed to the kernel region; barrels drawn as truncated stubs with break marks.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Arc
import numpy as np

DARK = "#26221F"; RED = "#C0392B"; BLUE = "#2E5F8A"; ORANGE = "#D08000"
GREY = "#8A8578"; KER = "#F2E3C6"

fig, ax = plt.subplots(figsize=(10.5, 10.2))

def head_stub(tip, axis_deg_from_normal, side, w, stub, color, label, label_xy):
    """Barrel stub of length `stub` from tip, with break marks at the cut end."""
    th = np.radians(axis_deg_from_normal)
    d = np.array([side * np.sin(th), np.cos(th)])      # axis direction (away from target)
    tip = np.array(tip, float)
    end = tip + d * stub
    n = np.array([-d[1], d[0]])
    pts = [tuple(tip + n * w / 2), tuple(end + n * w / 2), tuple(end - n * w / 2), tuple(tip - n * w / 2)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor=color, lw=2, zorder=4))
    # break marks: two short diagonal strokes across the barrel near the cut
    for f in (0.80, 0.92):
        p = tip + d * (stub * f)
        ax.plot([p[0] + n[0] * w / 2, p[0] - n[0] * w / 2 + d[0] * 0.8],
                [p[1] + n[1] * w / 2, p[1] - n[1] * w / 2 + d[1] * 0.8],
                color=color, lw=1.2, zorder=5)
    ax.text(*label_xy, label, color=color, fontsize=11, fontweight="bold", ha="center", va="center")
    return d

# ---- kernel + optical plane ----
ax.axhline(0, color=RED, lw=1.2, ls=(0, (6, 4)), zorder=1)
ax.text(-9.6, 0.45, "optical plane z = 0 (kernel top)", color=RED, fontsize=9)
ax.add_patch(Ellipse((0, -2.2), 7.0, 4.4, facecolor=KER, edgecolor=DARK, lw=1.8, zorder=3))

# ---- spots ----
ax.plot(0, 0, "o", ms=7, color=BLUE, zorder=6)
ax.annotate("collection spot (0, 0)", xy=(-0.15, -0.2), xytext=(-9.5, -4.6), color=BLUE,
            fontsize=9.5, ha="left", arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.9))
ax.plot(1.0, 0, "o", ms=7, color=ORANGE, zorder=6)
ax.annotate("illumination spot\n(shown at ρ = 1.0)", xy=(1.15, -0.2), xytext=(3.2, -4.8), color=ORANGE,
            fontsize=9.5, ha="left", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9))
for gx in (0.25, 2.0):
    ax.plot(gx, 0, "o", ms=5, mfc="none", mec=ORANGE, mew=1.2, zorder=6)
ax.text(-0.05, 1.15, "ρ=0.25", color=ORANGE, fontsize=8, ha="center")
ax.text(2.45, 0.75, "ρ=2.0", color=ORANGE, fontsize=8, ha="center")

# rho dimension
ax.annotate("", xy=(0, 0.55), xytext=(1.0, 0.55), arrowprops=dict(arrowstyle="<->", color=DARK, lw=1))
ax.text(0.5, 0.72, "ρ", ha="center", fontsize=11, color=DARK, fontweight="bold", style="italic")

# ---- banana path ----
t = np.linspace(0, 1, 100)
bx = (1 - t) ** 2 * 1.0 + 2 * (1 - t) * t * 0.25 + t ** 2 * 0.0
bz = (1 - t) ** 2 * 0.0 + 2 * (1 - t) * t * (-2.1) + t ** 2 * 0.0
ax.plot(bx, bz, color=ORANGE, lw=2, ls="--", alpha=0.85, zorder=5)
ax.text(0.5, -5.35, "diffused photons take banana paths through the kernel;\n"
        "larger ρ = deeper-travelling photons", fontsize=8.5, color=ORANGE, ha="center", va="top")

# ---- normals ----
ax.plot([0, 0], [0, 23], color=GREY, lw=0.9, ls=":", zorder=2)
ax.text(1.35, 21.6, "surface normal", fontsize=8, color=GREY)
ax.plot([1.0, 1.0], [0, 20], color=GREY, lw=0.9, ls=":", zorder=2)

# ---- collector: 10 deg, LEFT, WD 19 to (0,0) ----
th_c = np.radians(10)
tip_c = np.array([-19 * np.sin(th_c), 19 * np.cos(th_c)])
head_stub(tip_c, 10, -1, 9.5, 9, BLUE, "COLLECTOR (FIXED)\n10° from normal", (-7.4, 14.0))
pc = tip_c
ax.add_patch(Polygon([tuple(pc), (-0.55, 0), (0.55, 0)], closed=True,
                     facecolor=BLUE, alpha=0.10, edgecolor=BLUE, lw=0.8, zorder=2))
ax.add_patch(Arc((0, 0), 16, 16, theta1=90, theta2=100, color=BLUE, lw=1.6, zorder=5))
ax.text(-3.1, 7.3, "10°", color=BLUE, fontsize=13, fontweight="bold")
ax.annotate("", xy=tuple(tip_c), xytext=(0, 0), arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.8, ls=":"))
ax.text(-4.15, 9.6, "WD 19", color=BLUE, fontsize=8.5, rotation=80)

# ---- illuminator: 30 deg, RIGHT, WD 19 to (1,0) ----
th_i = np.radians(30)
tip_i = np.array([1.0 + 19 * np.sin(th_i), 19 * np.cos(th_i)])
head_stub(tip_i, 30, +1, 9.5, 9, ORANGE, "ILLUMINATOR (MOVES in X)\n30° from normal", (12.3, 11.6))
ax.add_patch(Polygon([tuple(tip_i), (0.8, 0), (1.2, 0)], closed=True,
                     facecolor=ORANGE, alpha=0.12, edgecolor=ORANGE, lw=0.8, zorder=2))
ax.add_patch(Arc((1.0, 0), 16, 16, theta1=60, theta2=90, color=ORANGE, lw=1.6, zorder=5))
ax.text(4.0, 7.3, "30°", color=ORANGE, fontsize=13, fontweight="bold")
ax.annotate("", xy=tuple(tip_i), xytext=(1.0, 0), arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.8, ls=":"))
ax.text(7.3, 9.0, "WD 19", color=ORANGE, fontsize=8.5, rotation=-60)

# ---- specular glare ghost ----
gx, gz = 1.0 - 12 * np.sin(th_i), 12 * np.cos(th_i)
ax.annotate("", xy=(gx, gz), xytext=(1.0, 0),
            arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4, ls="--"))
ax.text(gx - 0.6, gz + 0.8, "surface glare (mirror ray)\nexits here — collector is\ndeliberately NOT here",
        color=GREY, fontsize=8.5, ha="center", va="bottom")

ax.set_title("Head geometry: 30° illuminator + 10° collector converging on the kernel top (side view, mm)",
             fontsize=12.5, color=DARK, fontweight="bold", pad=10)
ax.set_xlim(-10.5, 20); ax.set_ylim(-7.5, 28.5)
ax.set_aspect("equal"); ax.axis("off")

fig.text(0.5, 0.035,
         "Does the angle matter?  YES —\n"
         "• 10° keeps the collector FAR from the 30° mirror glare → it sees diffused light, not surface shine\n"
         "• spot stretch on the surface = 1/cos θ: illuminator ×1.15, collector ×1.02 (negligible)\n"
         "• height coupling: kernel 1 mm too low/high shifts ρ by tan30° + tan10° = 0.75 mm\n"
         "• 1° of tilt error at 19 mm WD moves a spot ≈ 0.33 mm — the printed mounts must hold the angles rigidly\n"
         "• head-to-head clearance at small ρ comes from these angles (gap 3.9 mm at ρ = 0.5)",
         ha="center", va="bottom", fontsize=9, color=DARK,
         bbox=dict(boxstyle="round,pad=0.55", fc="#F6F3EC", ec=GREY, lw=0.8))
fig.tight_layout(rect=(0, 0.16, 1, 1))
fig.savefig(r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\05_hardware\head_angles_linesofsight_2026-11-27.png",
            dpi=200, bbox_inches="tight", facecolor="white")
fig.savefig(r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\05_hardware\head_angles_linesofsight_2026-11-27.svg",
            bbox_inches="tight", facecolor="white")
print("saved png + svg")
