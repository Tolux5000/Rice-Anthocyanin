# Dimensioned 2D drawing of the rice kernel + seat constraints for redrawing
# the kernel holder in Fusion 360. Units: mm. Optical plane z = 0 = kernel TOP.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, Polygon, Circle

DARK = "#26221F"; RED = "#C0392B"; BLUE = "#2E5F8A"; GREY = "#8A8578"
KER = "#F2E3C6"; SEAT = "#D9D9D9"

fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.5, 6.2))

def dim_h(ax, x0, x1, y, text, color=DARK, above=True):
    ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", color=color, lw=1))
    ax.text((x0 + x1) / 2, y + (0.15 if above else -0.15), text, ha="center",
            va="bottom" if above else "top", fontsize=9.5, color=color, fontweight="bold")

def dim_v(ax, x, y0, y1, text, color=DARK, ha="left"):
    ax.annotate("", xy=(x, y0), xytext=(x, y1), arrowprops=dict(arrowstyle="<->", color=color, lw=1))
    ax.text(x + 0.15 if ha == "left" else x - 0.15, (y0 + y1) / 2, text, ha=ha, va="center",
            fontsize=9.5, color=color, fontweight="bold", rotation=90)

# ================= SIDE VIEW (X-Z) =================
ax = axL
ax.set_title("SIDE view (X–Z) — front of the kernel", fontsize=12, color=DARK, pad=8)

# optical plane
ax.axhline(0, color=RED, lw=1.2, ls=(0, (6, 4)))
ax.text(-7.3, 0.3, "optical plane z = 0\n(set kernel TOP here)", color=RED, fontsize=8.5, va="bottom")

# kernel: ellipse 7.0 long x 4.4 tall, centre (0, -2.2)
ax.add_patch(Ellipse((0, -2.2), 7.0, 4.4, facecolor=KER, edgecolor=DARK, lw=1.8, zorder=3))
ax.text(0, -2.6, "kernel\n(idealised ellipsoid)", ha="center", va="center", fontsize=9, color=DARK, zorder=4)

# optical target + keep-out
ax.plot(0, 0, "o", ms=6, color=RED, zorder=5)
ax.add_patch(Circle((0, 0), 0.75, fill=False, edgecolor=RED, ls=":", lw=1.5, zorder=5))
ax.annotate("optical target (0, 0): Ø0.4 spot + collector view\nkeep Ø ≥ 1.5 mm clear above the kernel",
            xy=(0.55, 0.45), xytext=(1.6, 2.3), fontsize=8.5, color=RED, ha="left",
            arrowprops=dict(arrowstyle="->", color=RED, lw=1))

# seat block with 90 deg V-dimple (shallower drawing: -6.2..-4.4)
seat = [(-6, -6.2), (6, -6.2), (6, -4.4), (0.5, -4.4), (0, -4.9), (-0.5, -4.4), (-6, -4.4)]
ax.add_patch(Polygon(seat, closed=True, facecolor=SEAT, edgecolor=DARK, lw=1.4, hatch="///", zorder=2))
ax.annotate("90° V-dimple, 0.5 deep\n(self-centres the kernel)", xy=(-0.3, -4.65), xytext=(-7.3, -5.5),
            fontsize=8.5, color=DARK, ha="left", va="center",
            arrowprops=dict(arrowstyle="->", color=DARK, lw=0.9))

# press fingers (dashed) holding the ENDS
for x0 in (-3.6, 2.2):
    ax.add_patch(Rectangle((x0, 0.0), 1.4, 1.8, fill=False, edgecolor=BLUE, ls="--", lw=1.4, zorder=4))
ax.annotate("Z-press fingers hold the ENDS only\n(centre stays open for the light)",
            xy=(-2.9, 1.85), xytext=(-7.3, 3.1), fontsize=8.5, color=BLUE, ha="left",
            arrowprops=dict(arrowstyle="->", color=BLUE, lw=1))

# end stop
ax.add_patch(Rectangle((3.5, -4.4), 0.8, 2.0, facecolor=SEAT, edgecolor=DARK, lw=1.2, hatch="..", zorder=2))
ax.annotate("end stop\n(repeatable loading)", xy=(4.0, -3.0), xytext=(5.6, -2.0), fontsize=8.5,
            color=DARK, ha="left", arrowprops=dict(arrowstyle="->", color=DARK, lw=0.9))

# dims: kernel length below seat, seat width under that; kernel height on the left
dim_h(ax, -3.5, 3.5, -6.7, "7.0", above=False)
dim_h(ax, -6, 6, -7.55, "12.0 (seat)", above=False)
dim_v(ax, -4.6, -4.4, 0.0, "4.4", ha="right")

ax.set_xlim(-7.5, 8.6); ax.set_ylim(-8.6, 4.6)
ax.set_aspect("equal"); ax.axis("off")

# ================= TOP VIEW (X-Y depth) =================
ax = axR
ax.set_title("TOP view (X–Y) — looking straight down", fontsize=12, color=DARK, pad=8)

# seat outline
ax.add_patch(Rectangle((-6, -6), 12, 12, fill=False, edgecolor=GREY, ls="-.", lw=1.3))
ax.text(0, -6.9, "seat outline 12 × 12", ha="center", fontsize=8.5, color=GREY)

# kernel: 7.0 x 3.6
ax.add_patch(Ellipse((0, 0), 7.0, 3.6, facecolor=KER, edgecolor=DARK, lw=1.8, zorder=3))
ax.text(0, -1.15, "kernel top surface", ha="center", fontsize=9, color=DARK, zorder=4)

# target + keep-out
ax.plot(0, 0, "o", ms=6, color=RED, zorder=5)
ax.plot([-0.6, 0.6], [0, 0], color=RED, lw=0.9, zorder=5)
ax.plot([0, 0], [-0.6, 0.6], color=RED, lw=0.9, zorder=5)
ax.add_patch(Circle((0, 0), 0.75, fill=False, edgecolor=RED, ls=":", lw=1.5, zorder=5))
ax.annotate("illumination spot Ø0.4\n+ keep-out Ø ≥ 1.5", xy=(0.6, 0.6), xytext=(1.4, 4.6),
            fontsize=8.5, color=RED, ha="left",
            arrowprops=dict(arrowstyle="->", color=RED, lw=1))

# press finger footprints
for x0 in (-3.6, 2.2):
    ax.add_patch(Rectangle((x0, -1.8), 1.4, 3.6, fill=False, edgecolor=BLUE, ls="--", lw=1.4, zorder=4))
ax.text(-2.9, 2.4, "press finger", ha="center", fontsize=8.5, color=BLUE)
ax.text(2.9, 2.4, "press finger", ha="center", fontsize=8.5, color=BLUE)

# end stop footprint
ax.add_patch(Rectangle((3.5, -2.0), 0.8, 4.0, fill=False, edgecolor=DARK, ls=":", lw=1.3))
ax.text(4.4, -3.0, "end stop", ha="center", fontsize=8.5, color=DARK)

dim_h(ax, -3.5, 3.5, -4.6, "7.0", above=False)
dim_v(ax, -4.6, -1.8, 1.8, "3.6", ha="right")

ax.set_xlim(-7.5, 7.5); ax.set_ylim(-7.8, 6.6)
ax.set_aspect("equal"); ax.axis("off")

fig.suptitle("Rice kernel dimensions for the holder redraw  (all mm; kernel top = optical plane z = 0)",
             fontsize=13, color=DARK, fontweight="bold", y=0.98)
fig.text(0.5, 0.015,
         "Fusion model kernel: 7.0 long × 4.4 thick × 3.6 wide (idealised). Real milled kernels ≈ 6–7 long × 2.5–3.5 wide × 2–2.5 thick —\n"
         "the V-dimple self-centres them; use the Z lift so the kernel TOP always ends up at z = 0 (0.75 mm ρ error per 1 mm height error).",
         ha="center", fontsize=8.5, color=GREY)
fig.tight_layout(rect=(0, 0.04, 1, 0.95))
fig.savefig(r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\05_hardware\kernel_dims_2d_2026-11-26.png",
            dpi=200, bbox_inches="tight", facecolor="white")
fig.savefig(r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\05_hardware\kernel_dims_2d_2026-11-26.svg",
            bbox_inches="tight", facecolor="white")
print("saved png + svg")
