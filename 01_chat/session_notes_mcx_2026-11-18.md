# Session notes: first MCX kernel model (18 Nov 2026, Cowork)

Script: 04_calculations/kernel_mcx_first_run_2026-11-18.py, written in a chat with no GPU or network. All optical properties in it are placeholders, so nothing here is a scientific result.

## Environment this session
- The link to the laptop gave file access only: listing, copying in and writing back. There was no shell on the laptop, so nothing could be installed or run there.
- Work was done in Claude's cloud workspace instead: Python 3.13.18, numpy 2.5.3, matplotlib 3.11.2. No GPU, no CUDA, no OpenCL drivers. Package downloads blocked (pip could not reach pypi.org).
- So the real pmcx run, the device check and rho_profiles.png were NOT done. The pmcx docs could not be fetched either, so the pmcx API details below are unverified.

## Steps
1. Python / packages: done in the cloud workspace only (numpy and matplotlib already there). `pip install pmcx` failed: no network. Not done on the laptop.
2. Dry run: done, ran without errors (0.5 s).
   - Volume 390 x 170 x 140 voxels at 0.02 mm = 7.8 x 3.4 x 2.8 mm (kernel 7.0 x 2.6 x 2.0 plus a 0.4 mm air margin). 9.28 M voxels.
   - Tags 0-3 all present. Voxel counts: air 6,899,480; pericarp 191,024; aleurone 268,576; endosperm 1,922,920.
   - At the top centre: pericarp 2 voxels (0.04 mm), aleurone 3 voxels (0.06 mm), as specified. The pericarp is only 2 voxels thick, so the layer is coarse at this voxel size.
   - Source column (1 mm from centre toward -x): top surface at voxel 117, z = 0.95 mm (1.00 at the centre). Layer order going down: 1, 1, 2, 2, 2, 3. Correct.
   - Dry profile (fake exponential): 0.244 at rho 0.25 down to 0.043 at rho 2.0, falling smoothly. This only shows the collector-disk summing works.
3. GPU check and real run with nphoton = 1e6: NOT done (no pmcx, no GPU).
4. Fix: pmcx never ran, so whether it errors and whether the output is named "dref" is still unknown. A bug found by testing:
   - `profile_from_dref` checks `dref.ndim == 3` before squeezing. If pmcx returns dref with a time-gate axis, (nx, ny, nz, 1), the function crashes with "ValueError: too many values to unpack (expected 2)". Reproduced with a fake 4D array. Whether pmcx returns 4D for one time gate is unverified, but it is likely.
   - Saved a prepared revision: 04_calculations/kernel_mcx_first_run_2026-11-18_rev1.py. The original is untouched. Also untested against pmcx. Changes:
     - dref is squeezed first, then any time axis and the z axis are summed. Tested with 3D, 4D (1 gate) and 4D (3 gates) arrays.
     - `--nphoton N`, `--gpuid N` (1-based) and `--list-gpus` (prints `pmcx.gpuinfo()`) options.
     - Prints the pmcx output keys and array shapes on the first call, so the "dref" question answers itself.
     - Saves rho_profiles.png next to the script, whatever folder it is run from, and puts "PLACEHOLDER optical properties" in the plot title.
     - Dry output is identical to the original.
5. rho_profiles.png: NOT made. A plot from the dry data would be fake, so none was saved.

## To run on the laptop (needs an NVIDIA GPU with CUDA, or an OpenCL device, for pmcx)
```
cd C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\04_calculations
python --version
pip install pmcx numpy matplotlib
python kernel_mcx_first_run_2026-11-18_rev1.py --dry
python kernel_mcx_first_run_2026-11-18_rev1.py --list-gpus
python kernel_mcx_first_run_2026-11-18_rev1.py --nphoton 1e6
```
Check that the printed keys include "dref", and note its shape. 10 runs (5 wavelengths x 2 anthocyanin levels) of 1e6 photons each.

## Things noticed in the model (not errors, check later)
- The source sits 3 voxels (0.06 mm) above the surface and tilts 30 deg, so the spot centre lands about 0.035 mm further along +x than the source x. rho is measured from the source x, so every rho is about 0.035 mm too long. Small, but it matters most at rho = 0.25 mm.
- The script tilts the illuminator 30 deg in the x-z plane with a vertical collector. The proposed rig in the 14 Nov notes is beam 30 deg / collector 10 deg. The collector tilt is not modelled.
- At rho = 0.25 mm the collector disk (radius 0.2 mm) overlaps the illumination spot (radius 0.2 mm). Their edges overlap by 0.15 mm.
- The kernel surface at the source point slopes about 5 deg (ellipsoid, 1 mm from centre). The beam's angle to the local surface is therefore about 25 or 35 deg, not 30.
- The source is placed in air. MCX needs to move such photons forward until they hit tissue. Unverified that pmcx does this for a "disk" source without extra settings. Check that the dref map shows a spot at the expected place.
- dref is projected onto x-y by summing over z. Exits from the kernel's sides would be counted too, but the collector disks are on the top surface, so they should be negligible.
- Memory: 9.3 M voxels. The flux output alone (float32) is about 37 MB, the same again for dref. Fine for most GPUs.

## Open questions
- Does the laptop have an NVIDIA GPU (CUDA) or another OpenCL device? Without one, pmcx cannot run there. Alternatives: a lab GPU machine, or a CPU MC code.
- Output key and shape of dref from pmcx (the rev1 script prints these).
- Replace all placeholder optical properties from the literature (pericarp, aleurone, endosperm: mua, mus, g, n per wavelength).
- Measure the real kernel L, W, T and the pericarp and aleurone thicknesses.
- Is 0.02 mm fine enough for a 0.04 mm pericarp, or should the voxel be 0.01 mm (8 times the memory)?
- Should the model use the actual rig angles (beam 30 / collector 10 deg, collector tilt in the rho plane)?
- Should the WATER_MUA values be checked? They are listed as approximate in the script.
