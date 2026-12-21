"""Check MCX dref normalization: total escaping fraction should be < 1.
Runs one short sim (1e5 photons, 650 nm, c=0) and sums dref over the volume.
2026-11-20, Kimi Work session."""
import numpy as np
import importlib.util
spec = importlib.util.spec_from_file_location(
    "kmcx", r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\04_calculations\kernel_mcx_first_run_2026-11-18_rev1.py")
m = importlib.util.module_from_spec(spec)
import sys
sys.argv = ["x"]  # avoid --dry etc.
spec.loader.exec_module(m)

vol, shape = m.build_volume()
dref, src = m.run_mcx(vol, 650, 0.0, nphoton=1e5)
d = np.abs(np.squeeze(np.asarray(dref)))
if d.ndim == 4:
    d = d.sum(axis=3)
print("dref shape after squeeze:", d.shape)
total_all = d.sum()
dxy = d.sum(axis=2)
print(f"total dref summed over ALL voxels:        {total_all:.6f}")
print(f"total / nphoton:                          {total_all/1e5:.6e}")
face = 0.02 * 0.02
print(f"total * voxel face area (if per mm^2):    {total_all*face:.6f}")
nz_top = []
nx, ny, nz = vol.shape
for ix in range(nx):
    for iy in range(ny):
        col = np.nonzero(vol[ix, iy, :])[0]
        if len(col):
            nz_top.append(d[ix, iy, col.max()])
top_sum = float(np.sum(nz_top))
print(f"dref summed on top surface only:          {top_sum:.6f}")
print(f"top * face area:                          {top_sum*face:.6f}")
# profile as the script computes it, vs corrected
prof_raw = m.profile_from_dref(dref, src, 1e5)
print("script profile (divide by nphoton):", np.round(prof_raw, 6))
print("profile * face area:", np.round(prof_raw * face, 8))
