"""Broadband synthetic reflectance spectrum of the layered rice kernel, 2 nm steps.

Runs one MCX simulation per wavelength (MCX is monochromatic per run; light transport
is linear, so the broadband response is exactly the stack of monochromatic runs — and
it maps 1:1 onto what the ASD spectrometer records per wavelength).

  wavelengths : 450-1000 nm, 2 nm steps (276 points)  [Stage-1 ASD range]
  anthocyanin : 0 and 33 mg C3G-equiv/g in pericarp+aleurone
  per run     : 1e6 photons, same geometry/source as kernel_mcx_litprops_2026-11-20.py
  output      : detector-integrated reflectance at rho = 0.25..2.0 mm + escaping fraction

Property inputs (continuous in wavelength):
  water       : Pope & Fry 1997 (<=727.5 nm) + Segelstein 1981 (>727.5 nm), omlc.org data files
  anthocyanin : digitised Lee et al. 2005 Fig. 3 band shape (peak aligned to 530 nm),
                scaled by 17.9 mm-1 per (mg/g) from eps=26900 (same anchor as before)
  mus/g/n     : SAME GUESSES as litprops (the research gap) — mus ~ (wl/600)^-1

Outputs: spectrum_sweep_2026-11-25.csv and spectrum_sweep_2026-11-25.png
Run: python kernel_mcx_spectrum_sweep_2026-11-25.py
2026-11-25, Kimi Work."""
import importlib.util
import os
import sys
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "litprops", os.path.join(HERE, "kernel_mcx_litprops_2026-11-20.py"))
lit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lit)

NPHOTON = float(sys.argv[sys.argv.index("--nphoton") + 1]) if "--nphoton" in sys.argv else 1e6
WLS = np.arange(450.0, 1000.01, 2.0)
ANTH_LEVELS = [0.0, 33.0]
WATER_FRAC = 0.12

# ---------------- continuous property curves ----------------
def load_water():
    """-> interp function wl[nm] -> mua [mm-1] of pure water."""
    pw, sw = [], []
    for path, out in [("water_pope97.dat", pw), ("water_segelstein81.dat", sw)]:
        for line in open(os.path.join(HERE, path)):
            p = line.split()
            if len(p) == 2:
                try:
                    out.append((float(p[0]), float(p[1])))
                except ValueError:
                    pass
    pw = np.array([r for r in pw if 380 <= r[0] <= 727.5])
    sw = np.array([r for r in sw if r[0] > 727.5 and r[0] <= 1100])
    wl = np.concatenate([pw[:, 0], sw[:, 0]])
    mua = np.concatenate([pw[:, 1], sw[:, 1]]) * 0.1      # cm-1 -> mm-1
    return lambda w: float(np.exp(np.interp(w, wl, np.log(mua))))

def load_anth_shape():
    d = np.genfromtxt(os.path.join(HERE, "anthocyanin_shape_digitized_2026-11-25.csv"),
                      delimiter=",", skip_header=2)
    return lambda w: float(np.interp(w, d[:, 0], d[:, 1], left=0.0, right=0.0))

WATER = load_water()
ANTH = load_anth_shape()
MUA_PER_MGG = float(lit.MUA_PER_MGG)

def props_wl(wl, anth_c):
    mus_wl = (wl / 600.0) ** -1.0
    water = WATER_FRAC * WATER(wl)
    anth = MUA_PER_MGG * anth_c * ANTH(wl)
    return np.array([
        [0.0, 0.0, 1.0, 1.0],
        [0.10 + anth + water, 15 * mus_wl, 0.85, 1.46],
        [0.05 + anth + water, 20 * mus_wl, 0.85, 1.48],
        [0.01 + water,         30 * mus_wl, 0.90, 1.50],
    ], dtype=np.float32)

# ---------------- MCX ----------------
vol, (nx, ny, nz) = lit.build_volume()
ix0, iy0 = nx // 2 - int(1.0 / lit.UNIT), ny // 2
iz_top = lit.surface_z_at(vol, ix0, iy0)
XS = (np.arange(nx) - ix0) * lit.UNIT
YS = (np.arange(ny) - iy0) * lit.UNIT
XX, YY = np.meshgrid(XS, YS, indexing="ij")
DISKS = [(XX - rho) ** 2 + YY ** 2 <= lit.COLL_R ** 2 for rho in lit.RHOS]

import pmcx

def run_one(wl, anth_c):
    cfg = {
        "nphoton": NPHOTON, "vol": vol, "prop": props_wl(wl, anth_c),
        "tstart": 0, "tend": 1e-8, "tstep": 1e-8, "unitinmm": lit.UNIT,
        "srctype": "disk", "srcparam1": [lit.SPOT_D / 2 / lit.UNIT, 0, 0, 0],
        "srcpos": [ix0, iy0, iz_top + 3],
        "srcdir": [np.sin(np.radians(lit.BEAM_TILT_DEG)), 0,
                   -np.cos(np.radians(lit.BEAM_TILT_DEG))],
        "issrcfrom0": 1, "isreflect": 1, "issaveref": 1, "autopilot": 1,
        "gpuid": 1, "seed": 20261125,
    }
    res = pmcx.run(cfg)
    norm = float(res["stat"]["normalizer"]) * NPHOTON
    d = np.abs(np.squeeze(np.asarray(res["dref"])))
    if d.ndim == 4:
        d = d.sum(axis=3)
    escaping = d.sum() / norm
    if d.ndim == 3:
        d = d.sum(axis=2)
    prof = np.array([d[m].sum() / norm for m in DISKS])
    return prof, escaping

if __name__ == "__main__":
    import pmcx as _p
    print("GPUs:", _p.gpuinfo())
    csv_path = os.path.join(HERE, "spectrum_sweep_2026-11-25.csv")
    t0 = time.time()
    total = len(WLS) * len(ANTH_LEVELS); done = 0
    with open(csv_path, "w") as f:
        f.write("# 2 nm MCX sweep, 1e6 photons/pt; props: water Pope97+Segelstein81, "
                "anth shape digitised Lee2005 (peak 530 nm); mus/g/n guessed\n")
        f.write("wavelength_nm,anthocyanin_mg_g," +
                ",".join(f"R_rho{r:g}" for r in lit.RHOS) + ",escaping_fraction\n")
        for anth_c in ANTH_LEVELS:
            for wl in WLS:
                prof, esc = run_one(wl, anth_c)
                f.write(f"{wl:.0f},{anth_c}," +
                        ",".join(f"{v:.6e}" for v in prof) + f",{esc:.6f}\n")
                f.flush()
                done += 1
                if done % 25 == 0 or done == total:
                    dt = time.time() - t0
                    print(f"{done}/{total}  wl={wl:.0f} anth={anth_c}  "
                          f"{dt:.0f}s elapsed, eta {dt / done * (total - done):.0f}s",
                          flush=True)
    print("saved", csv_path)

    # ---------------- plot ----------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = np.genfromtxt(csv_path, delimiter=",", skip_header=2)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), dpi=150)
    styles = {0.0: ("-", "C0"), 33.0: ("-", "C3")}
    for anth_c in ANTH_LEVELS:
        m = d[:, 1] == anth_c
        w = d[m, 0]
        R1, R2 = d[m, 2], d[m, 2 + len(lit.RHOS) - 1]
        lab = f"{anth_c:g} mg/g" if anth_c else "pigment-free"
        axes[0].plot(w, R1, styles[anth_c][1], lw=1.2, label=f"rho 0.25 mm, {lab}")
        axes[0].plot(w, R2, styles[anth_c][1], lw=1.2, ls="--", label=f"rho 2.0 mm, {lab}")
        axes[1].semilogy(w, R1, styles[anth_c][1], lw=1.2)
        axes[1].semilogy(w, R2, styles[anth_c][1], lw=1.2, ls="--")
    for ax, ttl in zip(axes, ["linear", "log"]):
        ax.set_xlabel("wavelength (nm)"); ax.set_ylabel("reflectance per photon")
        ax.set_title(f"synthetic kernel spectrum ({ttl}) — solid rho=0.25, dashed rho=2.0",
                     fontsize=9)
        ax.axvspan(500, 580, color="purple", alpha=0.06)
    axes[0].legend(fontsize=8)
    fig.suptitle("2 nm MCX sweep, 1e6 photons/pt, literature-anchored water+anthocyanin, "
                 "mus/g/n still guessed", fontsize=9)
    out = os.path.join(HERE, "spectrum_sweep_2026-11-25.png")
    fig.tight_layout(rect=[0, 0, 1, 0.95]); fig.savefig(out)
    print("saved", out)
