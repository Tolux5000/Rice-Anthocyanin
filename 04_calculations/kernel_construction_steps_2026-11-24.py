"""Thesis-methodology figure: how the layered kernel volume is built.
Panels A-D (x-z cross-section at y=0): air grid -> stamp outer ellipsoid (pericarp)
-> shrink & overstamp (aleurone) -> shrink & overstamp (endosperm). Panel E: zoom of
the two skin layers with thickness labels. Uses the REAL build_volume() maths from
kernel_mcx_litprops_2026-11-20.py (assert-checked against it).
2026-11-24, Kimi Work."""
import importlib.util
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "litprops", os.path.join(HERE, "kernel_mcx_litprops_2026-11-20.py"))
lit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lit)

UNIT = lit.UNIT
L, W, T = lit.L, lit.W, lit.T
T_PERI, T_ALEU = lit.T_PERI, lit.T_ALEU

nx, ny, nz = [int(round((d + 2 * lit.MARGIN) / UNIT)) for d in (L, W, T)]
x = (np.arange(nx) + 0.5) * UNIT - nx * UNIT / 2
z = (np.arange(nz) + 0.5) * UNIT - nz * UNIT / 2

def build_steps():
    X, Y, Z = np.meshgrid(x, (np.arange(ny) + 0.5) * UNIT - ny * UNIT / 2, z, indexing="ij")
    def inside(shrink):
        a, b, c = L / 2 - shrink, W / 2 - shrink, T / 2 - shrink
        return (X / a) ** 2 + (Y / b) ** 2 + (Z / c) ** 2 <= 1.0
    steps = []
    vol = np.zeros((nx, ny, nz), dtype=np.uint8);        steps.append(vol.copy())
    vol[inside(0.0)] = 1;                                steps.append(vol.copy())
    vol[inside(T_PERI)] = 2;                             steps.append(vol.copy())
    vol[inside(T_PERI + T_ALEU)] = 3;                    steps.append(vol.copy())
    return steps

steps = build_steps()
assert np.array_equal(steps[3], lit.build_volume()[0]), "mismatch with real model!"

CMAP = ListedColormap(["#FFFFFF", "#8B6F9E", "#B49BC4", "#EDE3D0"])
NAMES = ["air (0)", "pericarp (1)", "aleurone (2)", "endosperm (3)"]
iy0 = ny // 2

fig = plt.figure(figsize=(14.5, 3.7), dpi=150)
gs = fig.add_gridspec(1, 5, width_ratios=[1, 1, 1, 1, 0.85], wspace=0.22)
axes = [fig.add_subplot(gs[i]) for i in range(4)]
axz = fig.add_subplot(gs[4])

titles = ["A  start: grid of air voxels\n390 × 170 × 140, 0.02 mm cubes",
          "B  stamp outer ellipsoid\n7.0 × 2.6 × 2.0 mm → pericarp",
          "C  shrink axes by 0.04 mm,\noverstamp → aleurone",
          "D  shrink by 0.06 mm more,\noverstamp → endosperm"]

for ax, v, ttl in zip(axes, steps, titles):
    ax.imshow(v[:, iy0, :].T, origin="lower", cmap=CMAP, vmin=0, vmax=3,
              extent=[x[0], x[-1], z[0], z[-1]], interpolation="nearest", aspect="equal")
    ax.set_title(ttl, fontsize=8.5, loc="left")
    ax.set_xlabel("x (mm)", fontsize=8)
    ax.set_xlim(-3.9, 3.9); ax.set_ylim(-1.5, 1.5)
    ax.tick_params(labelsize=7)
axes[0].set_ylabel("z (mm)", fontsize=8)
# faint voxel grid in panel A (every 10 voxels = 0.2 mm)
for gx in np.arange(-3.8, 3.9, 0.2):
    axes[0].axvline(gx, color="#DDDDDD", lw=0.3, zorder=0)
for gz in np.arange(-1.4, 1.5, 0.2):
    axes[0].axhline(gz, color="#DDDDDD", lw=0.3, zorder=0)

# panel D: dotted box marking the zoomed region
axes[3].add_patch(Rectangle((-0.85, 0.80), 1.7, 0.25, fill=False, ec="k", lw=0.7, ls=":"))

# panel E: zoom of the skin layers at the top surface (stretched vertically on purpose)
axz.imshow(steps[3][:, iy0, :].T, origin="lower", cmap=CMAP, vmin=0, vmax=3,
           extent=[x[0], x[-1], z[0], z[-1]], interpolation="nearest", aspect="auto")
axz.set_xlim(-0.85, 0.85); axz.set_ylim(0.80, 1.05)
axz.set_title("E  zoom: the two pigmented skins\n(vertically stretched)", fontsize=8.5, loc="left")
axz.set_xlabel("x (mm)", fontsize=8)
axz.tick_params(labelsize=7)
for zc, lab, ztext in [(0.98, "pericarp (1) — 0.04 mm", 1.035),
                       (0.93, "aleurone (2) — 0.06 mm", 0.965),
                       (0.86, "endosperm (3)", 0.865)]:
    axz.annotate(lab, xy=(0.06, zc), xytext=(0.12, ztext), fontsize=7.5,
                 arrowprops=dict(arrowstyle="->", lw=0.8, color="#333333"),
                 va="center", color="#222222")
axz.axhline(0.96, color="k", lw=0.4, ls="-", alpha=0.35)
axz.axhline(0.90, color="k", lw=0.4, ls="-", alpha=0.35)

handles = [Rectangle((0, 0), 1, 1, fc=c) for c in CMAP.colors]
fig.legend(handles, NAMES, loc="lower center", ncol=4, fontsize=8, frameon=False)
fig.suptitle("Building the rice-kernel volume: three nested ellipsoids, each smaller one "
             "overwriting what it covers   " r"$(x/a)^2+(y/b)^2+(z/c)^2 \leq 1$",
             fontsize=10, y=1.03)
fig.subplots_adjust(left=0.045, right=0.985, bottom=0.19, top=0.80)
out = os.path.join(HERE, "kernel_construction_steps_2026-11-24.png")
fig.savefig(out, bbox_inches="tight")
print("saved", out)
