"""Illustrative photon random-walk paths through the kernel cross-section (x-z plane, y=0).
NOT a real MCX run: an illustrative 2D random walk using the same rules (exp step lengths,
weight decay by mua, forward-biased scattering) on the same layered geometry, to explain
how MCX works. Left: 850 nm (almost no absorption). Right: 530 nm at 33 mg/g anthocyanin.
2026-11-24, Kimi Work session."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse

rng = np.random.default_rng(7)

L, W, T = 7.0, 2.6, 2.0
T_PERI, T_ALEU = 0.04, 0.06

def material(x, z):
    """0 air, 1 pericarp, 2 aleurone, 3 endosperm (2D cross-section at y=0)."""
    for shrink, tag in [(0.0, 1), (T_PERI, 2), (T_PERI + T_ALEU, 3)]:
        a, c = L / 2 - shrink, T / 2 - shrink
        if (x / a) ** 2 + (z / c) ** 2 <= 1.0:
            return tag
    return 0

def simulate(nphot, mua, mus, g, nsteps_max=4000):
    """Illustrative 2D random walks. mua/mus dicts per material tag (1..3).
    Returns list of (path Nx2, weights N, escaped bool)."""
    paths = []
    for _ in range(nphot):
        # source: 0.4 mm disk at x = -1 mm, 3 voxels above the surface, tilted 30 deg
        sx = -1.0 + rng.uniform(-0.2, 0.2)
        sz = (T / 2) * np.sqrt(max(0.0, 1 - (sx / (L / 2)) ** 2)) + 0.06
        ang = np.radians(-90 + 30)      # 30 deg from straight-down, toward +x
        pos = np.array([sx, sz])
        pts = [pos.copy()]
        w = 1.0
        ws = [w]
        escaped = False
        for _step in range(nsteps_max):
            tag = material(*pos)
            if tag == 0:
                s = 0.05                # free flight in air (no interaction)
            else:
                s = -np.log(rng.random()) / mus[tag]
            d = np.array([np.cos(ang), np.sin(ang)])
            new = pos + d * s
            newtag = material(*new)
            if newtag == 0 and tag >= 1:
                # escaping: solve exact crossing of the outer ellipse boundary
                a, c = L / 2, T / 2
                A = (d[0] / a) ** 2 + (d[1] / c) ** 2
                B = 2 * (pos[0] * d[0] / a**2 + pos[1] * d[1] / c**2)
                C = (pos[0] / a) ** 2 + (pos[1] / c) ** 2 - 1.0
                disc = max(B * B - 4 * A * C, 0.0)
                t = (-B + np.sqrt(disc)) / (2 * A)
                t = min(max(t, 0.0), s)
                w *= np.exp(-mua[tag] * t) if tag >= 1 else 1.0
                pos = pos + d * t
                pts.append(pos.copy()); ws.append(w)
                escaped = True
                break
            if tag >= 1:
                w *= np.exp(-mua[tag] * s)
            pos = new
            pts.append(pos.copy()); ws.append(w)
            if newtag >= 1:
                # forward-biased scatter: 2D approximation of Henyey-Greenstein
                sigma = (1 - g) * 1.2
                ang += rng.normal(0, sigma)
            if w < 1e-4:
                break
        paths.append((np.array(pts), np.array(ws), escaped))
    return paths

def draw(ax, paths, title):
    for shrink, fc, ec, lw in [(0.0, "#8B6F9E", "#4A3A5C", 1.5),
                               (T_PERI, "#B49BC4", "none", 0),
                               (T_PERI + T_ALEU, "#EDE3D0", "none", 0)]:
        ax.add_patch(Ellipse((0, 0), L - 2 * shrink, T - 2 * shrink,
                             facecolor=fc, edgecolor=ec, lw=lw, zorder=1))
    # source disk marker
    ax.annotate("light\nsource", xy=(-1.0, 1.06), xytext=(-1.9, 1.45),
                fontsize=8, ha="center", color="#8a6d1f",
                arrowprops=dict(arrowstyle="->", color="#8a6d1f", lw=1), zorder=5)
    ax.plot([-1.2, -0.8], [1.06, 1.06], color="#C99435", lw=4, solid_capstyle="butt", zorder=4)
    for pts, ws, escaped in paths:
        n = len(pts) - 1
        for i in range(n):
            a = 0.15 + 0.85 * ws[i + 1]
            ax.plot(pts[i:i + 2, 0], pts[i:i + 2, 1], color=(0.1, 0.35, 0.6, a), lw=0.9, zorder=3)
        if escaped:
            ax.plot(pts[-1, 0], pts[-1, 1], marker="*", ms=9, color="#C99435",
                    mec="#8a6d1f", mew=0.5, zorder=4)
        else:
            ax.plot(pts[-1, 0], pts[-1, 1], marker="x", ms=6, color="#B03A2E", mew=1.4, zorder=4)
    ax.set_xlim(-3.9, 3.9); ax.set_ylim(-1.6, 1.9)
    ax.set_aspect("equal")
    ax.set_xlabel("x along kernel (mm)", fontsize=9)
    ax.set_title(title, fontsize=10)
    ax.tick_params(labelsize=8)

fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4), dpi=150)

MUS = {1: 15.0, 2: 20.0, 3: 30.0}
# left: 850 nm, pigment-free reference (absorption nearly zero everywhere)
p850 = simulate(7, mua={1: 0.10, 2: 0.05, 3: 0.01}, mus=MUS, g=0.88)
draw(axes[0], p850, "850 nm — almost no absorption:\nphotons wander deep, escape far away (stars)")
axes[0].set_ylabel("z (mm)", fontsize=9)

# right: 530 nm, pericarp+aleurone loaded with anthocyanin (33 mg/g)
p530 = simulate(7, mua={1: 592.0, 2: 592.0, 3: 0.05}, mus=MUS, g=0.88)
draw(axes[1], p530, "530 nm + heavy pigment:\nphotons die (crosses) in the thin pigmented skin")

fig.suptitle("How MCX sees a rice grain: dice-rolled photon walks through the layered kernel "
             "(illustrative 2D paths, same rules as the real runs)", fontsize=10.5, y=1.00)
fig.text(0.5, -0.02, "Purple = pigmented pericarp + aleurone · cream = starchy endosperm · "
         "line fades as the photon loses weight · star = escaped (detected) · cross = absorbed",
         ha="center", fontsize=8.5, color="#555555")
fig.tight_layout(rect=[0, 0.02, 1, 0.97])
out = r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\04_calculations\mcx_photon_paths_demo_2026-11-24.png"
fig.savefig(out, bbox_inches="tight")
print("saved", out)
