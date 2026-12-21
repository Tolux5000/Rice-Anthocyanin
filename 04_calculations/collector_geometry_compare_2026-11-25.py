"""Collector geometry comparison for the rice-kernel rig, via exit-ray capture.

Method: tile the kernel top surface with detector spheres (R=1.2 mm); MCX logs every
escaping photon's exit POSITION, DIRECTION and (reconstructed) exit weight
(savedetflag "dxvpw"; w_exit = w0 * exp(-sum mua_i * ppath_i)). Offline, each ray is
propagated through air and tested against candidate collector geometries:

  G1  lens Ø8 mm at 10 mm standoff, axis tilted 10 deg (the current design)
  G2  bare 600 um fibre tip, 1 mm standoff, NA 0.22 (DIY needle, near)
  G3  bare 200 um fibre tip, 1 mm standoff, NA 0.22 (DIY needle, small)
  G4  600 um fibre in CONTACT at the surface, NA 0.22
  G5  reference: all light escaping within a Ø0.4 mm surface disk (old dref metric)

Cases: (850 nm, 0 mg/g) reference; (660 nm, 33) money wing; (530 nm, 33) worst case;
(530 nm, 3) moderate pigment. Output: collector_geometry_compare_2026-11-25.csv/.png
Absolute photon rates assume 10 mW delivered into the kernel spot at each wavelength.

Caveats: lens->fibre coupling taken as 0.85 flat; contact-fibre model ignores its
extra TIR-recovery advantage (conservative); detector tiling covers the top surface
only (side/bottom exits not collected - no collector is there anyway).

2026-11-25, Kimi Work."""
import importlib.util
import os
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "litprops", os.path.join(HERE, "kernel_mcx_litprops_2026-11-20.py"))
lit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lit)

UNIT = lit.UNIT
L, W, T = lit.L, lit.W, lit.T
A2, C2 = (L / 2) ** 2, (T / 2) ** 2
RHOS = [0.25, 0.5, 1.0, 1.5, 2.0]
SRC_X = -1.0                       # source x, mm (kernel-centred coords)
NA = 0.22
NA_COS = float(np.cos(np.arcsin(NA)))
CASES = [("850nm_0mgg", 850, 0.0, 2e7),
         ("660nm_33mgg", 660, 33.0, 2e8),
         ("530nm_33mgg", 530, 33.0, 2e8),
         ("530nm_3mgg", 530, 3.0, 2e7)]

vol, (nx, ny, nz) = lit.build_volume()

def surf_z_vox(ix, iy):
    col = np.nonzero(vol[ix, iy, :])[0]
    return col.max() if len(col) else None

def surf_point(x_mm):
    """surface point (mm, kernel-centred) and outward normal on the top of the ellipsoid."""
    z = (T / 2) * np.sqrt(max(0.0, 1 - (x_mm / (L / 2)) ** 2))
    n = np.array([x_mm / A2, 0.0, z / C2])
    return np.array([x_mm, 0.0, z]), n / np.linalg.norm(n)

# tiled capture detectors
DETS = []
for xc in [-2.5, -0.8, 0.8, 2.5]:
    for yc in [-0.6, 0.6]:
        ix = int(round(nx / 2 + xc / UNIT)); iy = int(round(ny / 2 + yc / UNIT))
        iz = surf_z_vox(ix, iy)
        if iz is not None:
            DETS.append([ix, iy, int(iz), int(1.2 / UNIT)])
print(f"{len(DETS)} tiled capture detectors")

ix0, iy0 = nx // 2 - int(1.0 / UNIT), ny // 2

# continuous-wavelength properties (same functions as the 2 nm sweep)
spec2 = importlib.util.spec_from_file_location(
    "sweep", os.path.join(HERE, "kernel_mcx_spectrum_sweep_2026-11-25.py"))
sw = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(sw)

import pmcx

def run_case(wl, anth_c, nphoton):
    prop = sw.props_wl(wl, anth_c)
    cfg = {
        "nphoton": nphoton, "vol": vol, "prop": prop,
        "maxdetphoton": int(min(nphoton, 2e7)),
        "tstart": 0, "tend": 1e-8, "tstep": 1e-8, "unitinmm": UNIT,
        "srctype": "disk", "srcparam1": [lit.SPOT_D / 2 / UNIT, 0, 0, 0],
        "srcpos": [ix0, iy0, int(surf_z_vox(ix0, iy0)) + 3],
        "srcdir": [np.sin(np.radians(30.0)), 0, -np.cos(np.radians(30.0))],
        "issrcfrom0": 1, "isreflect": 1, "autopilot": 1, "gpuid": 1, "seed": 20261125,
        "issave2pt": 0, "issavedet": 1, "issaveexit": 1, "savedetflag": "dxvpw",
        "detpos": DETS,
    }
    res = pmcx.run(cfg)
    d = np.asarray(res["detp"], dtype=np.float64)
    assert d.shape[0] == 11, f"unexpected detp rows {d.shape}"
    # verified layout (2026-11-25): detid | ppath med1..3 [VOXELS] | exit pos [vox] | exit dir | w0
    pos = d[4:7].T * UNIT - np.array([nx / 2 * UNIT, ny / 2 * UNIT, nz / 2 * UNIT])  # mm, centred
    direc = d[7:10].T
    ppath = d[1:4].T * UNIT                          # voxels -> mm
    w0 = d[10]
    mua = prop[1:4, 0].astype(np.float64)
    w_exit = w0 * np.exp(-ppath @ mua)
    return pos, direc, w_exit, nphoton

def capture(pos, direc, w, rho):
    """captured weight for each geometry at source-detector separation rho (mm)."""
    s, n = surf_point(SRC_X + rho)
    rel = pos - s
    dist_xy = np.linalg.norm(rel - np.outer(rel @ n, n), axis=1)   # tangent-plane distance
    out = {}
    # G5 reference: everything escaping within the old Ø0.4 mm disk, any angle
    out["G5_disk0.4"] = w[dist_xy <= 0.2].sum()
    # G4 contact fibre 600 um: exit within 0.3 mm + NA cut vs surface normal
    cosang = direc @ n
    out["G4_contact600"] = w[(dist_xy <= 0.3) & (cosang >= NA_COS)].sum()
    # tilt collector axis 10 deg from the local normal, toward the source (-x)
    tilt = np.radians(10.0)
    axis = np.cos(tilt) * n + np.sin(tilt) * np.array([-1.0, 0.0, 0.0])
    axis /= np.linalg.norm(axis)
    # G1: lens Ø8 at 10 mm standoff imaging 1:1 onto a 600 um fibre (NA 0.22).
    # Etendue-limited model: ray must (a) originate within the conjugate 0.6 mm patch,
    # (b) lie within the object-side NA cone, (c) hit the lens disk. 0.85 coupling.
    c1 = s + 10.0 * axis
    vda = direc @ axis
    ok = vda > 1e-6
    t = ((c1 - pos) @ axis) / np.where(ok, vda, 1.0)
    hit = pos + t[:, None] * direc
    r_hit = np.linalg.norm(hit - c1, axis=1)
    sel = ok & (t > 0) & (r_hit <= 4.0) & (dist_xy <= 0.3) & (cosang >= NA_COS)
    out["G1_lens_fibre"] = 0.85 * w[sel].sum()
    # G6: "bucket" = same Ø8 disk but feeding a LARGE-AREA sensor (upper bound,
    # not achievable with a fibre-coupled spectrometer)
    sel_b = ok & (t > 0) & (r_hit <= 4.0)
    out["G6_bucketØ8"] = 0.85 * w[sel_b].sum()
    # G2/G3: bare fibre tips at 1 mm standoff
    for name, radius in [("G2_fibre600_1mm", 0.3), ("G3_fibre200_1mm", 0.1)]:
        c = s + 1.0 * n
        vdn = direc @ n
        ok2 = vdn > 1e-6
        t2 = ((c - pos) @ n) / np.where(ok2, vdn, 1.0)
        hit2 = pos + t2[:, None] * direc
        r2 = np.linalg.norm(hit2 - c, axis=1)
        sel2 = ok2 & (t2 > 0) & (r2 <= radius) & (vdn >= NA_COS)
        out[name] = w[sel2].sum()
    return out

if __name__ == "__main__":
    H_C = 6.62607015e-34 * 2.99792458e8
    rows = []
    t0 = time.time()
    for cname, wl, anth_c, nphoton in CASES:
        t1 = time.time()
        pos, direc, w, _ = run_case(wl, anth_c, nphoton)
        lam = wl * 1e-9
        rate_in = 0.010 / (H_C / lam)                # photons/s for 10 mW delivered
        for rho in RHOS:
            caps = capture(pos, direc, w, rho)
            for g, val in caps.items():
                frac = val / nphoton
                rows.append((cname, wl, anth_c, rho, g, frac, frac * rate_in))
        print(f"{cname}: {len(w)} exits captured, "
              f"total {w.sum() / nphoton:.4f} per photon, {time.time() - t1:.0f}s", flush=True)

    csv_path = os.path.join(HERE, "collector_geometry_compare_2026-11-25.csv")
    with open(csv_path, "w") as f:
        f.write("# captured fraction per launched photon, and photons/s assuming 10 mW into spot\n")
        f.write("case,wavelength_nm,anth_mg_g,rho_mm,geometry,captured_per_photon,photons_per_s\n")
        for r in rows:
            f.write(f"{r[0]},{r[1]},{r[2]},{r[3]},{r[4]},{r[5]:.4e},{r[6]:.3e}\n")
    print("saved", csv_path, f"({time.time() - t0:.0f}s total)")

    # ---- plot: geometry comparison at rho=1.0, all cases ----
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    GEOMS = ["G1_lens_fibre", "G6_bucketØ8", "G2_fibre600_1mm", "G3_fibre200_1mm",
             "G4_contact600", "G5_disk0.4"]
    LABELS = ["lens Ø8→fibre @10 mm", "Ø8 bucket (upper bound)", "fibre 600 µm @1 mm",
              "fibre 200 µm @1 mm", "fibre 600 µm contact", "Ø0.4 disk (ref)"]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), dpi=150)
    width = 0.15
    for i, (cname, wl, anth_c, _) in enumerate(CASES):
        vals = [next(r[5] for r in rows if r[0] == cname and r[3] == 1.0 and r[4] == g)
                for g in GEOMS]
        axes[0].bar(np.arange(len(GEOMS)) + (i - 1.5) * width, vals, width, label=cname)
        # rho dependence for the two headline geometries
        for g, ls in [("G1_lens_fibre", "-"), ("G6_bucketØ8", "-."), ("G4_contact600", "--"), ("G2_fibre600_1mm", ":")]:
            rr = [r[3] for r in rows if r[0] == cname and r[4] == g]
            vv = [r[5] for r in rows if r[0] == cname and r[4] == g]
            axes[1].semilogy(rr, vv, ls, color=f"C{i}", label=f"{cname} {g.split('_')[0]}")
    axes[0].set_yscale("log")
    axes[0].set_xticks(np.arange(len(GEOMS))); axes[0].set_xticklabels(LABELS, rotation=18, fontsize=8)
    axes[0].set_ylabel("captured per launched photon (rho = 1.0 mm)")
    axes[0].legend(fontsize=7); axes[0].set_title("collector geometry comparison", fontsize=9)
    axes[1].set_xlabel("rho (mm)"); axes[1].set_ylabel("captured per photon")
    axes[1].legend(fontsize=6); axes[1].set_title("vs source-detector distance", fontsize=9)
    fig.suptitle("MCX exit-ray capture; lens incl. 0.85 coupling; bare fibres NA 0.22; "
                 "contact fibre conservative (no TIR bonus)", fontsize=8)
    out = os.path.join(HERE, "collector_geometry_compare_2026-11-25.png")
    fig.tight_layout(rect=[0, 0, 1, 0.94]); fig.savefig(out)
    print("saved", out)
