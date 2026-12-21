"""
First MCX run: layered rice-kernel model -> diffuse reflectance vs rho.
Frame (mm): x along kernel, y front-back, z up. Source and collector on the top surface.

REV2 (2026-11-20, Kimi Work): first version actually RUN against pmcx 0.8.1 (RTX 3060).
  Changes vs rev1:
  - FIXED absolute scale. pmcx returns dref RAW; dividing by nphoton alone (rev1) overestimates
    the reflectance by a factor res['stat']['normalizer'] (2.5e5 at 1e6 photons). Correct
    per-photon reflectance = disk_sum(dref) / (normalizer * nphoton). Verified by energy
    conservation: total sum(dref)/(normalizer*nphoton) = 0.749 escaping vs
    stat energyabs/energytot = 0.251 absorbed (650 nm, c=0, 1e5 photons).
  - dref is stored in the AIR voxels just outside the tissue (mostly 1-8 voxels above the
    local surface), not in the surface tissue voxels. Summing over z (as before) is fine.
  - Saves rho_profiles_2026-11-20_rev2.png next to this script.
  - Prints per-run escaping fraction as a sanity check.
All optical properties below are PLACEHOLDERS to be replaced from the literature.

Install:  pip install pmcx numpy matplotlib
Run:      python kernel_mcx_2026-11-20_rev2.py --list-gpus          (show MCX devices)
          python kernel_mcx_2026-11-20_rev2.py --nphoton 1e6         (first test)
          python kernel_mcx_2026-11-20_rev2.py                       (full, 2e7 photons)
          python kernel_mcx_2026-11-20_rev2.py --dry                 (no MCX, geometry only)
          add --gpuid N to choose a device (1-based, as listed by --list-gpus)
"""
import os
import sys
import numpy as np

DRY = "--dry" in sys.argv

def _arg(name, default, cast):
    if name in sys.argv:
        return cast(sys.argv[sys.argv.index(name) + 1])
    return default

NPHOTON = _arg("--nphoton", 2e7, float)
GPUID = _arg("--gpuid", 1, int)
HERE = os.path.dirname(os.path.abspath(__file__))
_SHOWN_KEYS = False

# ---------------- geometry ----------------
UNIT = 0.02                      # voxel size, mm
L, W, T = 7.0, 2.6, 2.0          # kernel length (x), width (y), thickness (z), mm  -> measure yours
T_PERI, T_ALEU = 0.04, 0.06      # pericarp and aleurone thickness, mm (literature/microscope)
MARGIN = 0.4                     # air margin around kernel, mm

def build_volume():
    nx, ny, nz = [int(round((d + 2 * MARGIN) / UNIT)) for d in (L, W, T)]
    x = (np.arange(nx) + 0.5) * UNIT - nx * UNIT / 2
    y = (np.arange(ny) + 0.5) * UNIT - ny * UNIT / 2
    z = (np.arange(nz) + 0.5) * UNIT - nz * UNIT / 2
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    def inside(shrink):
        a, b, c = L / 2 - shrink, W / 2 - shrink, T / 2 - shrink
        return (X / a) ** 2 + (Y / b) ** 2 + (Z / c) ** 2 <= 1.0
    vol = np.zeros((nx, ny, nz), dtype=np.uint8)   # 0 air
    vol[inside(0.0)] = 1                           # 1 pericarp
    vol[inside(T_PERI)] = 2                        # 2 aleurone
    vol[inside(T_PERI + T_ALEU)] = 3               # 3 endosperm
    return vol, (nx, ny, nz)

# ---------------- optical properties (PLACEHOLDERS) ----------------
def eps_anth(wl):                # relative anthocyanin absorption, peak ~530 nm (shape only)
    return np.exp(-0.5 * ((wl - 530) / 35.0) ** 2)

WATER_MUA = {450: 0.0001, 530: 0.0002, 650: 0.0003, 850: 0.0040, 970: 0.045}  # mm^-1, approximate

def props(wl, anth_c, water_frac=0.12, mus_scale=1.0):
    """Rows: air, pericarp, aleurone, endosperm. Columns: mua, mus (mm^-1), g, n."""
    mus_wl = (wl / 600.0) ** -1.0
    water = water_frac * WATER_MUA[wl]
    return np.array([
        [0.0, 0.0, 1.0, 1.0],
        [0.3 + anth_c * eps_anth(wl) + water, 15 * mus_wl * mus_scale, 0.85, 1.45],
        [0.2 + water,                          20 * mus_wl * mus_scale, 0.85, 1.45],
        [0.05 + water,                         30 * mus_wl * mus_scale, 0.90, 1.45],
    ], dtype=np.float32)

# ---------------- rig ----------------
SPOT_D = 0.4                     # illumination spot diameter, mm
BEAM_TILT_DEG = 30.0             # illuminator tilt from vertical (toward +x)
COLL_R = 0.2                     # collector spot radius, mm (vertical collector assumed here)
RHOS = np.arange(0.25, 2.01, 0.25)

def surface_z_at(vol, ix, iy):
    col = np.nonzero(vol[ix, iy, :])[0]
    return col.max() if len(col) else None

def run_mcx(vol, wl, anth_c, nphoton=2e7):
    import pmcx
    nx, ny, nz = vol.shape
    ix0, iy0 = nx // 2 - int(1.0 / UNIT), ny // 2          # source 1 mm left of kernel centre
    iz_top = surface_z_at(vol, ix0, iy0)
    cfg = {
        "nphoton": nphoton, "vol": vol, "prop": props(wl, anth_c),
        "tstart": 0, "tend": 1e-8, "tstep": 1e-8, "unitinmm": UNIT,
        "srctype": "disk", "srcparam1": [SPOT_D / 2 / UNIT, 0, 0, 0],
        "srcpos": [ix0, iy0, iz_top + 3],                  # 3 voxels above surface, in air
        "srcdir": [np.sin(np.radians(BEAM_TILT_DEG)), 0, -np.cos(np.radians(BEAM_TILT_DEG))],
        "issrcfrom0": 1, "isreflect": 1, "issaveref": 1, "autopilot": 1, "gpuid": GPUID,
    }
    res = pmcx.run(cfg)
    global _SHOWN_KEYS
    if not _SHOWN_KEYS:
        print("pmcx output keys:", list(res.keys()))
        for k, v in res.items():
            if hasattr(v, "shape"):
                print(f"  {k}: shape {v.shape}, dtype {v.dtype}")
        _SHOWN_KEYS = True
    normalizer = float(res["stat"]["normalizer"])
    return res["dref"] if "dref" in res else None, (ix0, iy0), normalizer

def profile_from_dref(dref, src_idx, nphoton, normalizer=1.0):
    """Sum surface exit weight inside a collector disk at each rho, per launched photon.
    pmcx dref is RAW: per-photon weight = disk_sum / (normalizer * nphoton).
    Verified 2026-11-20: total sum(dref)/(normalizer*nphoton) = escaping fraction,
    matches 1 - stat.energyabs/stat.energytot."""
    ix0, iy0 = src_idx
    d = np.abs(np.squeeze(np.asarray(dref)))     # drops a length-1 time-gate axis if present
    if d.ndim == 4:                               # several time gates: integrate over time
        d = d.sum(axis=3)
    escaping = d.sum() / (normalizer * nphoton)   # whole-volume sanity number
    if d.ndim == 3:                               # (nx, ny, nz): project exits onto x-y
        d = d.sum(axis=2)
    nx, ny = d.shape
    xs = (np.arange(nx) - ix0) * UNIT
    ys = (np.arange(ny) - iy0) * UNIT
    XX, YY = np.meshgrid(xs, ys, indexing="ij")
    out = []
    for rho in RHOS:
        m = (XX - rho) ** 2 + YY ** 2 <= COLL_R ** 2
        out.append(d[m].sum() / (normalizer * nphoton))
    return np.array(out), escaping

if __name__ == "__main__":
    vol, shape = build_volume()
    print("volume", shape, "voxels:", vol.size, "tags:", np.unique(vol))
    if DRY:
        ix0, iy0 = shape[0] // 2 - 50, shape[1] // 2
        fake = np.zeros(shape[:2]); xs = (np.arange(shape[0]) - ix0) * UNIT
        fake += np.exp(-np.abs(xs))[:, None] * 1e-3
        prof, _ = profile_from_dref(fake, (ix0, iy0), 1.0)
        print("dry profile:", prof.round(5))
        sys.exit(0)
    if "--list-gpus" in sys.argv:
        import pmcx
        print(pmcx.gpuinfo())
        sys.exit(0)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    print(f"nphoton = {NPHOTON:.0e}, gpuid = {GPUID}")
    wls = [450, 530, 650, 850, 970]
    for anth_c, style in [(0.0, "--"), (2.0, "-")]:         # white vs coloured pericarp
        for wl in wls:
            n = NPHOTON
            dref, src, normalizer = run_mcx(vol, wl, anth_c, n)
            if dref is None:
                raise SystemExit("pmcx returned no 'dref' (see the key list printed above).")
            prof, escaping = profile_from_dref(dref, src, n, normalizer)
            print(f"  {wl} nm, c={anth_c}: escaping fraction {escaping:.4f}, "
                  f"R(rho=0.25)={prof[0]:.5f}, R(rho=2.0)={prof[-1]:.6f}")
            plt.semilogy(RHOS, prof, style, label=f"{wl} nm, c={anth_c}")
    plt.xlabel("rho (mm)"); plt.ylabel("reflectance per launched photon"); plt.legend(fontsize=7)
    out = os.path.join(HERE, "rho_profiles_2026-11-20_rev2.png")
    plt.title(f"PLACEHOLDER optical properties, nphoton={NPHOTON:.0e}, absolute scale fixed (rev2)", fontsize=8)
    plt.savefig(out, dpi=150); print("saved", out)
