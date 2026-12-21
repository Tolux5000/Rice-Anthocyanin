"""
Layered rice-kernel model -> diffuse reflectance vs rho, LITERATURE-ANCHORED version.
Frame (mm): x along kernel, y front-back, z up. Source and collector on the top surface.

2026-11-20, Kimi Work. Based on kernel_mcx_2026-11-20_rev2.py (normalization fix included).
Differences vs rev2:
  - Water absorption from Pope & Fry 1997 / Smith & Baker 1981 (450/530/650 nm) and
    Segelstein 1981 (850/970 nm, via omlc.org compendium).
  - Anthocyanin absorption anchored to the C3G molar extinction coefficient
    (26900 L mol-1 cm-1, MW 449.2) and parameterised as mg C3G-equiv per g tissue in the
    pericarp+aleurone layers. Band shape approximate (see ANTH_SHAPE).
  - Sweeps anthocyanin content 0..50 mg/g instead of a 0/2.0 toggle.
  - Saves rho_profiles_litprops_2026-11-20.png and a CSV of all profiles.
STILL GUESSED (no published rice-kernel data found 20 Nov 2026; this is the research gap):
  baseline mua of unpigmented layers, all mus/g, layer refractive indices.

Run:      python kernel_mcx_litprops_2026-11-20.py --nphoton 1e6
          python kernel_mcx_litprops_2026-11-20.py --dry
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

# ---------------- optical properties (LITERATURE-ANCHORED, 2026-11-20) ----------------
# Anthocyanin: cyanidin-3-glucoside (C3G), ~88% of black-rice anthocyanins (Hou et al. 2013).
#   Molar extinction eps = 26900 L mol-1 cm-1 (decadic, lambda_max ~515 nm, pH 1;
#   Lee et al. AOAC collaborative study; Giusti & Wrolstad). MW = 449.2 g/mol.
#   mua[mm-1] = eps * c[mol/L] * ln(10) / 10,  c[mol/L] = c_mgg[mg/g] * rho_t / MW
#   with tissue density rho_t = 1.3 g/cm3  ->  mua_peak = 17.9 * c_mgg  mm-1.
#   Band shape (relative, peak at 530 nm in vivo; digitised-approximate from published
#   acid-C3G spectra, Giusti & Wrolstad 2001): REPLACE with a measured extract spectrum.
#   Anthocyanin assumed in pericarp AND aleurone (microscopy of black rice; ~43% reported
#   in aleurone by Pratiwi et al. 2015). Typical black-rice bran total anthocyanin:
#   12-51 mg C3G-equiv/g bran DW (Zhang et al. 2010); whole grain 3.3 mg/g (Abdel-Aal 2006).
EPS_C3G = 26900.0            # L mol-1 cm-1 at lambda_max
MW_C3G = 449.2               # g/mol
RHO_TISSUE = 1.3             # g/cm3, dry grain tissue (approx)
MUA_PER_MGG = EPS_C3G * RHO_TISSUE / MW_C3G * np.log(10) / 10.0   # mm-1 per (mg/g) at peak
ANTH_SHAPE = {450: 0.68, 530: 1.00, 650: 0.02, 850: 0.0, 970: 0.0}  # relative, approximate

def mua_anth(wl, c_mgg):
    return MUA_PER_MGG * c_mgg * ANTH_SHAPE[wl]

# Water absorption of PURE water (mm-1):
#   450/530/650 nm: Pope & Fry 1997 + Smith & Baker 1981 (0.015, 0.051, 0.35 m-1)
#   850/970 nm: Segelstein 1981 via omlc.org compendium (0.0438, 0.4526 cm-1)
WATER_MUA = {450: 1.5e-5, 530: 5.1e-5, 650: 3.5e-4, 850: 4.38e-3, 970: 4.53e-2}

def props(wl, anth_c, water_frac=0.12, mus_scale=1.0):
    """Rows: air, pericarp, aleurone, endosperm. Columns: mua, mus (mm^-1), g, n.
    anth_c = anthocyanin concentration in pericarp+aleurone, mg C3G-equiv per g tissue.
    REMAINING GUESSES (no published rice-kernel values found; to be measured):
      - baseline mua of unpigmented layers (brownish pericarp background etc.)
      - all mus and g values (by loose analogy with other dense plant tissues)
      - layer refractive indices (starch n~1.53 dry; water lowers effective n)"""
    mus_wl = (wl / 600.0) ** -1.0
    water = water_frac * WATER_MUA[wl]
    anth = mua_anth(wl, anth_c)
    return np.array([
        [0.0, 0.0, 1.0, 1.0],
        [0.10 + anth + water, 15 * mus_wl * mus_scale, 0.85, 1.46],
        [0.05 + anth + water, 20 * mus_wl * mus_scale, 0.85, 1.48],
        [0.01 + water,         30 * mus_wl * mus_scale, 0.90, 1.50],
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
    anth_levels = [0.0, 0.3, 1.0, 3.0, 10.0, 33.0]   # mg C3G-equiv per g pigmented tissue
    import csv
    csv_path = os.path.join(HERE, "rho_profiles_litprops_2026-11-20.csv")
    with open(csv_path, "w", newline="") as fcsv:
        fcsv.write("wavelength_nm,anthocyanin_mg_g," +
                   ",".join(f"R_rho{r:g}" for r in RHOS) + ",escaping_fraction\n")
        for anth_c in anth_levels:
            for wl in wls:
                n = NPHOTON
                dref, src, normalizer = run_mcx(vol, wl, anth_c, n)
                if dref is None:
                    raise SystemExit("pmcx returned no 'dref' (see the key list printed above).")
                prof, escaping = profile_from_dref(dref, src, n, normalizer)
                print(f"  {wl} nm, anth={anth_c} mg/g: escaping {escaping:.4f}, "
                      f"R(0.25)={prof[0]:.5f}, R(2.0)={prof[-1]:.6f}, "
                      f"mua_anth={mua_anth(wl, anth_c):.2f} mm-1")
                fcsv.write(f"{wl},{anth_c}," + ",".join(f"{v:.6e}" for v in prof) +
                           f",{escaping:.6f}\n")
                if anth_c in (0.0, 3.0, 33.0):
                    ls = {0.0: ":", 3.0: "--", 33.0: "-"}[anth_c]
                    plt.semilogy(RHOS, prof, ls, label=f"{wl} nm, {anth_c:g} mg/g")
    print("saved", csv_path)
    plt.xlabel("rho (mm)"); plt.ylabel("reflectance per launched photon"); plt.legend(fontsize=7)
    out = os.path.join(HERE, "rho_profiles_litprops_2026-11-20.png")
    plt.title("Literature-anchored props (water Segelstein/Pope-Fry; anthocyanin C3G eps=26900); "
              "mus/g/n still guessed", fontsize=8)
    plt.savefig(out, dpi=150); print("saved", out)
