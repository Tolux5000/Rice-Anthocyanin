import math
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch

OUT_PNG = "05_hardware/simplified_rig_fixed_collector_2026-11-26.png"
OUT_SVG = "05_hardware/simplified_rig_fixed_collector_2026-11-26.svg"

# Side-view schematic. x = along kernel (mm), y = vertical/z (mm).
# Collector fixed, viewing the kernel centre. Illuminator moves along x to set rho.

fig, ax = plt.subplots(figsize=(10, 6), dpi=180)
ax.set_aspect("equal")
ax.set_xlim(-9, 19)
ax.set_ylim(-7, 33)
ax.axis("off")

# Kernel and seat
ax.add_patch(Ellipse((0, 0), width=7.0, height=4.4, facecolor="#E9E3F0", edgecolor="#4A3A5E", lw=1.5))
ax.plot([-3.2, 0, 3.2], [-4.6, -2.2, -4.6], color="#26221F", lw=2)
ax.text(0, -5.6, "fixed kernel seat (V/dimple) + Z lift only", ha="center", va="top", fontsize=9, color="#26221F")
ax.add_patch(FancyArrowPatch((5.2, -5.2), (5.2, -1.0), arrowstyle="<->", mutation_scale=12, color="#8A8580"))
ax.text(5.6, -3.1, "Z", fontsize=10, color="#8A8580", va="center")

# Surface reference
ax.plot([-7, 14], [0, 0], color="#D8D2C8", lw=0.8, ls="--")

def ray_from(point, angle_from_vertical_deg, length, side):
    # side=+1 means head is to +x of the target; side=-1 means head is to -x.
    a = math.radians(angle_from_vertical_deg)
    dx = side * math.sin(a)
    dy = math.cos(a)
    return (point[0] + length * dx, point[1] + length * dy)

def draw_head(target, angle_deg, head_side, color, label, body_len=12.0, alpha=1.0, lw=2.2):
    tip = ray_from(target, angle_deg, 19.0, head_side)
    end = ray_from(target, angle_deg, 19.0 + body_len, head_side)
    ax.plot([end[0], tip[0], target[0]], [end[1], tip[1], target[1]], color=color, lw=lw, alpha=alpha)
    ax.scatter([tip[0]], [tip[1]], s=22, color=color, alpha=alpha)
    return tip, end

# Fixed collector on the left, 10 deg from vertical, looking at origin.
col_tip, col_end = draw_head((0, 0), 10, -1, "#4A3A5E", "collector")
ax.text(col_end[0] - 0.4, col_end[1] + 0.8, "FIXED collector\n10° → 600 µm fibre → ASD", ha="right", va="bottom", fontsize=9, color="#4A3A5E")
ax.add_patch(Ellipse((0, 0), width=0.3, height=0.12, facecolor="#4A3A5E", edgecolor="none"))
ax.text(-0.2, 0.7, "fixed 0.3 mm view patch", ha="right", va="bottom", fontsize=8, color="#4A3A5E")

# Moving illuminator on the right, 30 deg from vertical. Show rho = 1.0 solid and rho limits ghosted.
for rho, alpha, lw in [(0.25, 0.25, 1.2), (2.0, 0.25, 1.2)]:
    draw_head((rho, 0), 30, +1, "#C9862B", "illum ghost", body_len=12.0, alpha=alpha, lw=lw)
illum_tip, illum_end = draw_head((1.0, 0), 30, +1, "#C9862B", "illuminator")
ax.text(illum_end[0] + 0.4, illum_end[1] + 0.8, "MOVING illuminator\n30°, one micrometer X stage", ha="left", va="bottom", fontsize=9, color="#C9862B")
ax.add_patch(Ellipse((1.0, 0), width=0.38, height=0.15, facecolor="#C9862B", edgecolor="none"))
ax.text(2.4, 1.0, "0.38 mm spot (ρ = 1.0 shown)", ha="left", va="bottom", fontsize=8, color="#C9862B")

# Travel arrow at the surface for rho 0.25 -> 2.0
ax.add_patch(FancyArrowPatch((0.25, -3.0), (2.0, -3.0), arrowstyle="<->", mutation_scale=13, color="#C9862B"))
ax.text(1.125, -3.7, "ρ travel = 1.75 mm", ha="center", va="top", fontsize=9, color="#C9862B")
ax.text(1.125, -4.6, "centimetre travel only for loading/clearance", ha="center", va="top", fontsize=8, color="#8A8580")

ax.set_title("Simplified rig: fixed kernel + fixed collector; move only the illuminator", fontsize=13, color="#26221F", pad=10)
fig.tight_layout()
fig.savefig(OUT_PNG, bbox_inches="tight")
fig.savefig(OUT_SVG, bbox_inches="tight")
print(OUT_PNG)
print(OUT_SVG)
