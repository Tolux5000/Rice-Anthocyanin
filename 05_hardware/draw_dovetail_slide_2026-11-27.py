"""2D schematic of a 3D-printed dovetail slide for the illuminator X-axis.
Side view (top) + cross-section (bottom). Saved as PNG + SVG.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch, Circle
import matplotlib.font_manager as fm

for f in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
    try:
        fm.fontManager.addfont(f)
    except Exception:
        pass
plt.rcParams["font.family"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 9),
                               gridspec_kw={"height_ratios": [1.15, 1]})

C_BASE = "#8d9db6"   # fixed base / rail
C_SLIDE = "#f0b429"  # moving slider
C_MICRO = "#6ab04c"  # micrometer head
C_SPR = "#eb4d4b"    # spring
C_MOD = "#576574"    # illuminator module
C_DIM = "#222f3e"

# ============================================================
# TOP: SIDE VIEW (looking along Y)
# ============================================================
ax = ax1
ax.set_title("侧视图  Side view (looking along Y)", fontsize=13, weight="bold")

# Base (fixed to rig frame)
ax.add_patch(Rectangle((0, 0), 100, 8, fc=C_BASE, ec="k", lw=1.2))
ax.text(50, 4, "固定底座  FIXED BASE (bolted to rig frame)", ha="center",
        va="center", fontsize=9, color="white", weight="bold")

# Slider on top of base (dovetail interface indicated by hatch line)
ax.add_patch(Rectangle((20, 8), 55, 10, fc=C_SLIDE, ec="k", lw=1.2))
ax.text(47.5, 13, "滑台  SLIDER (dovetail top)", ha="center", va="center",
        fontsize=9, weight="bold")
# dovetail interface line
ax.plot([20, 75], [8, 8], "k--", lw=2)

# Illuminator module lying on the slider, barrel tilted 30° pointing DOWN
# body of the module (bulb housing + collimator barrel) drawn as a rotated rect
import matplotlib.transforms as mtr
mod = Rectangle((30, 18), 42, 12, fc=C_MOD, ec="k", lw=1.2,
                transform=mtr.Affine2D().rotate_deg_around(51, 24, -30) + ax.transData)
ax.add_patch(mod)
ax.text(51, 40, "照明模块 ILLUMINATOR\n(bulb + pinhole + collimator,\nbarrel at 30°, firing DOWN)",
        ha="center", va="center", fontsize=8.5, color=C_DIM, weight="bold")
# beam arrow leaving the barrel tip downward toward the kernel below
tipx, tipy = 51 + 24 * 0.866, 24 - 24 * 0.5   # barrel tip (rotated +24 along axis)
ax.annotate("", xy=(tipx + 8 * 0.866, tipy - 8 * 0.5), xytext=(tipx, tipy),
            arrowprops=dict(arrowstyle="-|>", color="red", lw=2))
# kernel below
from matplotlib.patches import Ellipse
ax.add_patch(Ellipse((tipx + 13 * 0.866, -9), 14, 7, fc="#c8a165", ec="k", lw=1.2))
ax.text(tipx + 13 * 0.866, -9, "kernel", ha="center", va="center", fontsize=8,
        weight="bold")
ax.annotate("", xy=(tipx + 13 * 0.866, -5.5),
            xytext=(tipx + 8 * 0.866, tipy - 8 * 0.5),
            arrowprops=dict(arrowstyle="-|>", color="red", lw=2, linestyle="--"))

# Micrometer head on the right, pushing slider left
ax.add_patch(Rectangle((80, 10), 14, 6, fc=C_MICRO, ec="k", lw=1.2))
ax.add_patch(Circle((97, 13), 4.5, fc=C_MICRO, ec="k", lw=1.2))
ax.text(87, 13, "千分尺头\nMICROMETER\nHEAD", ha="center", va="center",
        fontsize=7.5, weight="bold")
ax.plot([75, 80], [13, 13], color=C_MICRO, lw=3)  # spindle tip touching
ax.annotate("", xy=(76.5, 13), xytext=(83, 13),
            arrowprops=dict(arrowstyle="-|>", color=C_MICRO, lw=2))

# Return spring on the left, compressed between wall and slider
wall = Rectangle((0, 8), 6, 12, fc=C_BASE, ec="k", lw=1.2)
ax.add_patch(wall)
xs = [6, 8, 10, 12, 14, 16, 18, 20]
ys = [12, 15, 9, 15, 9, 15, 9, 12]
ax.plot(xs, ys, color=C_SPR, lw=2)
ax.text(13, 17.5, "回位弹簧\nRETURN SPRING", ha="center", fontsize=7.5,
        color=C_SPR, weight="bold")
ax.annotate("", xy=(18.5, 12), xytext=(10, 12),
            arrowprops=dict(arrowstyle="-|>", color=C_SPR, lw=2))

# X travel arrow
ax.add_patch(FancyArrowPatch((30, -4), (60, -4), arrowstyle="<|-|>",
                             mutation_scale=18, color=C_DIM, lw=1.8))
ax.text(45, -7, "X 行程 ≈ 8–10 mm（覆盖 ρ = 0.25 → 2.0 mm + 余量）",
        ha="center", fontsize=9.5, color=C_DIM, weight="bold")

# micrometer readout note
ax.text(97, 2, "读数 0.01 mm\n= ρ 直接读出", ha="center", fontsize=8,
        color=C_MICRO, weight="bold")

# slot note: beam passes through a slot in the base
ax.text(2, -16, "底座开槽，光束穿过  Base has a slot for the beam to pass through",
        fontsize=8.5, color=C_DIM, ha="left")

ax.set_xlim(-6, 110)
ax.set_ylim(-20, 52)
ax.set_aspect("equal")
ax.axis("off")

# ============================================================
# BOTTOM: CROSS-SECTION (looking along X)
# ============================================================
ax = ax2
ax.set_title("横截面  Cross-section A–A (looking along X, the dovetail)",
             fontsize=13, weight="bold")

# Fixed base with dovetail GROOVE (trapezoid cut)
base_pts = [(-30, 0), (30, 0), (30, 10), (18, 10), (12, 20), (-12, 20),
            (-18, 10), (-30, 10)]
ax.add_patch(Polygon(base_pts, closed=True, fc=C_BASE, ec="k", lw=1.4))
ax.text(0, 4, "固定底座  FIXED BASE — 3D printed", ha="center", fontsize=9,
        color="white", weight="bold")

# Slider with dovetail TONGUE fitting the groove
sl_pts = [(-24, 20), (24, 20), (24, 32), (-24, 32), (-24, 20),
          (-12, 20), (-18, 10.8), (18, 10.8), (12, 20)]
ax.add_patch(Polygon(sl_pts, closed=True, fc=C_SLIDE, ec="k", lw=1.4))
ax.text(0, 26, "滑台  SLIDER — 3D printed", ha="center", fontsize=9,
        weight="bold")

# gap annotations at the angled flanks
ax.annotate("", xy=(16.2, 14), xytext=(20, 14),
            arrowprops=dict(arrowstyle="<->", color="red", lw=1.2))
ax.text(34, 14, "0.05–0.1 mm\n单侧间隙\n(printed clearance)",
        fontsize=8, color="red", va="center")

# angle label
ax.text(-34, 15, "60°\n燕尾角", fontsize=9, color=C_DIM, weight="bold",
        ha="center")
ax.annotate("", xy=(-15.5, 14.5), xytext=(-30, 15),
            arrowprops=dict(arrowstyle="->", color=C_DIM, lw=1))

# mounting screws to rig
for sx in (-22, 22):
    ax.add_patch(Circle((sx, 5), 2.2, fc="white", ec="k", lw=1))
    ax.plot([sx-1.4, sx+1.4], [5, 5], "k-", lw=0.8)
    ax.plot([sx, sx], [3.6, 6.4], "k-", lw=0.8)
ax.text(0, -4, "M3 螺钉固定到底板  M3 screws to base plate", ha="center",
        fontsize=8.5, color=C_DIM)

# X direction note
ax.add_patch(FancyArrowPatch((40, 26), (52, 26), arrowstyle="-|>",
                             mutation_scale=16, color=C_DIM, lw=1.6))
ax.text(46, 29.5, "X（垂直纸面）", fontsize=8.5, ha="center", color=C_DIM)

ax.set_xlim(-60, 60)
ax.set_ylim(-8, 38)
ax.set_aspect("equal")
ax.axis("off")

fig.suptitle("3D打印燕尾滑台（照明模块 X 轴）  3D-printed dovetail slide for the illuminator X axis",
             fontsize=14, weight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.95])

out_p = r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\05_hardware\dovetail_slide_2d_2026-11-27"
fig.savefig(out_p + ".png", dpi=180, bbox_inches="tight")
fig.savefig(out_p + ".svg", bbox_inches="tight")
print("saved", out_p + ".png", "and .svg")
