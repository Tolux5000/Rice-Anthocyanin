"""Inspect pmcx res['stat'] to find a programmatic normalization factor for dref.
2026-11-20, Kimi Work session."""
import numpy as np, sys, importlib.util
spec = importlib.util.spec_from_file_location(
    "kmcx", r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\04_calculations\kernel_mcx_first_run_2026-11-18_rev1.py")
m = importlib.util.module_from_spec(spec)
sys.argv = ["x"]
spec.loader.exec_module(m)

vol, shape = m.build_volume()
import pmcx
nx, ny, nz = vol.shape
ix0, iy0 = nx // 2 - 50, ny // 2
iz_top = m.surface_z_at(vol, ix0, iy0)
cfg = {
    "nphoton": 1e5, "vol": vol, "prop": m.props(650, 0.0),
    "tstart": 0, "tend": 1e-8, "tstep": 1e-8, "unitinmm": 0.02,
    "srctype": "disk", "srcparam1": [0.4 / 2 / 0.02, 0, 0, 0],
    "srcpos": [ix0, iy0, iz_top + 3],
    "srcdir": [np.sin(np.radians(30.0)), 0, -np.cos(np.radians(30.0))],
    "issrcfrom0": 1, "isreflect": 1, "issaveref": 1, "autopilot": 1, "gpuid": 1,
}
res = pmcx.run(cfg)
print("stat fields:")
for k, v in res["stat"].items():
    print(" ", k, "=", v)
d = np.abs(np.squeeze(np.asarray(res["dref"])))
nz_pos = np.nonzero(d.sum(axis=(0, 1)))[0]
print("z indices with nonzero dref:", nz_pos.min(), "to", nz_pos.max(), "of", nz)
# where relative to local surface: histogram of (z_dref - z_surface)
diffs = []
for ix in range(nx):
    for iy in range(ny):
        if d[ix, iy].any():
            col = np.nonzero(vol[ix, iy, :])[0]
            zsurf = col.max() if len(col) else -1
            for iz in np.nonzero(d[ix, iy])[0]:
                diffs.append(iz - zsurf)
diffs = np.array(diffs)
u, c = np.unique(diffs, return_counts=True)
print("dref z minus local tissue-top z (voxels): value:count")
for a, b in zip(u, c):
    print(f"  {a:+d}: {b}")
