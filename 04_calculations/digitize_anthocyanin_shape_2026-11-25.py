"""Digitise the anthocyanin absorption band from Lee et al. 2005 (J. AOAC Int. 88(5)),
Figure 3 (pH 1.0 curve = coloured flavylium form), archived at
02_documents/literature/lee2005_aoac_fig3_anthocyanin_spectra_ph1_ph45.png.

Method: locate the axis box from the long axis lines, then for each x pixel column take
the HIGHEST dark pixel inside the plot (= the pH 1.0 curve; the pH 4.5 curve is always
lower). Convert pixels -> (nm, absorbance) with the axis calibration (250-800 nm, 0-1.8).
Peak is normalised to 1.0 and ALIGNED to 530 nm (in-vivo peak; the solution peak is at
~517 nm) for continuity with the 5-anchor ANTH_SHAPE used so far.

Outputs: anthocyanin_shape_digitized_2026-11-25.csv (nm, shape 0..1, 2 nm grid, 400-700 nm)
         anthocyanin_shape_digitized_2026-11-25.png (verification overlay)
Caveat: raster digitisation of a solution spectrum = approximate in-vivo band shape;
replace with a measured extract spectrum of our rice (Phase 1 bench task).

2026-11-25, Kimi Work."""
import os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "02_documents", "literature",
                   "lee2005_aoac_fig3_anthocyanin_spectra_ph1_ph45.png")
NM_LO, NM_HI = 250.0, 800.0     # x-axis calibration (from the figure)
AB_LO, AB_HI = 0.0, 1.8         # y-axis calibration
PEAK_TARGET_NM = 530.0          # in-vivo peak position used in the model

g = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8)
H, Wd = g.shape
dark = g < 100

# --- locate axis box ---
col_counts = dark.sum(axis=0)
row_counts = dark.sum(axis=1)
x0 = int(np.argmax(col_counts))                      # y-axis line (tallest dark column)
y0 = int(np.argmax(row_counts))                      # x-axis line (longest dark row)
# right end of x-axis: walk the CONTIGUOUS dark run (gaps <= 2 px) from x0
x1 = x0
gap = 0
for xp in range(x0 + 1, Wd):
    if dark[y0, xp]:
        x1 = xp; gap = 0
    else:
        gap += 1
        if gap > 2:
            break
ys = np.nonzero(dark[:y0, x0])[0]
y1 = int(ys.min())
print(f"axis box: x {x0}..{x1}px -> {NM_LO}..{NM_HI} nm; y {y0}..{y1}px -> {AB_LO}..{AB_HI}")

# --- remove text: connected-component labelling, keep only large components
# (the two curves are one/few long connected strokes; each text letter is small)
from collections import deque
sub = dark[y1 + 1:y0, x0 + 1:x1].copy()
lab = np.zeros(sub.shape, dtype=np.int32)
cur = 0
sizes = {}
Hh, Ww = sub.shape
for yy in range(Hh):
    for xx in range(Ww):
        if sub[yy, xx] and lab[yy, xx] == 0:
            cur += 1
            q = deque([(yy, xx)]); lab[yy, xx] = cur; n = 0
            while q:
                cy, cx = q.popleft(); n += 1
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx2 = cy + dy, cx + dx
                        if 0 <= ny < Hh and 0 <= nx2 < Ww and sub[ny, nx2] and lab[ny, nx2] == 0:
                            lab[ny, nx2] = cur; q.append((ny, nx2))
            sizes[cur] = n
keep = {c for c, s in sizes.items() if s > 200}
print(f"components: {len(sizes)}, kept {len(keep)} "
      f"(sizes {sorted((sizes[c] for c in keep), reverse=True)[:6]})")
sub &= np.isin(lab, list(keep))

# --- trace the upper (pH 1.0) curve: highest surviving dark pixel per column ---
nms, abs_ = [], []
for xp in range(sub.shape[1]):
    col = np.nonzero(sub[:, xp])[0]
    if len(col) == 0:
        continue
    yp = y1 + 1 + int(col.min())
    nms.append(NM_LO + (xp + 1) / (x1 - x0) * (NM_HI - NM_LO))
    abs_.append(AB_HI - (yp - y1) / (y0 - y1) * (AB_HI - AB_LO))
nms = np.array(nms); abs_ = np.clip(np.array(abs_), 0, None)

# smooth lightly (median over 9 px), cut to the visible band region 380-700 nm
k = 9
pad = np.pad(abs_, k // 2, mode="edge")
abs_s = np.array([np.median(pad[i:i + k]) for i in range(len(abs_))])
m = (nms >= 380) & (nms <= 700)
nms, abs_s = nms[m], abs_s[m]
abs_s[abs_s < 0.01] = 0.0

# --- normalise + align peak to 530 nm ---
peak_nm = nms[np.argmax(abs_s)]
shift = PEAK_TARGET_NM - peak_nm
shape = abs_s / abs_s.max()
print(f"digitised peak at {peak_nm:.0f} nm (abs {abs_s.max():.2f}); shifting by {shift:+.0f} nm "
      f"to align with the in-vivo 530 nm peak")

# --- resample on a 2 nm grid, 400-700 nm ---
grid = np.arange(400.0, 700.01, 2.0)
shape_g = np.clip(np.interp(grid, nms + shift, shape, left=0.0, right=0.0), 0, 1)

csv_path = os.path.join(HERE, "anthocyanin_shape_digitized_2026-11-25.csv")
with open(csv_path, "w") as f:
    f.write("wavelength_nm,shape_peak1\n")
    f.write("# digitised from Lee et al. 2005 J AOAC Int 88(5) Fig 3 (pH 1.0), "
            "peak aligned to 530 nm; approximate in-vivo band shape\n")
    for w, s in zip(grid, shape_g):
        f.write(f"{w:.0f},{s:.4f}\n")
print("saved", csv_path)

# --- verification overlay ---
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), dpi=150)
axes[0].imshow(g, cmap="gray")
axes[0].plot(np.linspace(x0, x1, len(nms)),
             y0 - (abs_s / (AB_HI - AB_LO) * 0 + abs_s) / AB_HI * (y0 - y1),
             "r-", lw=1, alpha=0.8)
axes[0].set_title("trace overlaid on Lee et al. 2005 Fig. 3", fontsize=9)
axes[1].plot(grid, shape_g, "k-", lw=1.5, label="digitised, peak aligned to 530 nm")
for wl, v in [(450, 0.68), (530, 1.0), (650, 0.02)]:
    axes[1].plot(wl, v, "ro")
axes[1].plot([], [], "ro", label="old 5-anchor points")
axes[1].set_xlabel("wavelength (nm)"); axes[1].set_ylabel("shape (peak = 1)")
axes[1].set_title("resampled band shape used by the sweep", fontsize=9)
axes[1].legend(fontsize=8); axes[1].set_xlim(400, 700)
png_path = os.path.join(HERE, "anthocyanin_shape_digitized_2026-11-25.png")
fig.tight_layout(); fig.savefig(png_path)
print("saved", png_path)
