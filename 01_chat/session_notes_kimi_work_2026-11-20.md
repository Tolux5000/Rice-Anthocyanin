# Session notes: project moved to Kimi Work (20 Nov 2026)

Continues session_notes_mcx_2026-11-18.md. The project is now continued in Kimi Work on this machine (was Claude Cowork). Working rules from PROJECT_INSTRUCTIONS.md still apply: mm units, x along kernel / y front-to-back / z up, never overwrite originals, dated revisions, decisions and open questions recorded in 01_chat/session_notes_*.md.

## Environment on this machine (checked 20 Nov)
- GPU present: NVIDIA GeForce RTX 3060 (about 4 GB, driver 32.0.16.1088). So the MCX run blocked on 18 Nov can in principle be done here.
- `nvidia-smi` fails with "Failed to initialize NVML: Unknown Error" from the shell. The driver is installed (the card is listed with a driver version), so this is likely a transient driver/NVML state issue; a reboot or driver reinstall may be needed before pmcx can use the GPU. Unresolved.
- Python 3.12.16 (managed runtime) available; pmcx 0.8.1 installed 20 Nov. numpy/matplotlib available.
- Correction to the earlier worry: pmcx reaches the GPU through CUDA directly and works fine despite the NVML error (verified 20 Nov — see below). No reboot needed.

## State of the project (as of the last notes, 18 Nov)
- Illumination: focused-spot illuminator (collimator f1 ~10 mm + lens f2 = 20 mm, spot ~0.4 mm), beam 30 deg, non-contact lens collector at 10 deg, slim dia 8 nose. Needle probes and Y fibre are dropped.
- Spectrometers: Stage 1 ASD only, 450-1000 nm, single 200 um fibre to the ASD. Stage 2 (later): move the fibre to the OTO for 900-1700 nm. Project target stays 450-1700 nm.
- Purchasing: go as cheap as possible. Candidate collimator BHGC03 (45 yuan) specs unconfirmed — focal length, lens diameter, clear aperture must be asked from the seller. Cheap K9 lenses instead of fused silica under consideration. Fully specified alternatives: 闻奕 74UV / 64UV (f 10 mm), 鑫锐光 (f 10 mm, lens dia 6).
- MCX kernel model: script + rev1 ready (04_calculations), but never run for real — no GPU/pmcx in the 18 Nov session. All optical properties are placeholders; rho_profiles.png not produced.
- Design spec in 02_documents still describes two needle probes with 10 deg polish; it needs a revision for the focused-spot, non-contact, ASD-first design.

## MCX first real run — DONE (20 Nov, this machine)
- pmcx 0.8.1 installed into the managed Python 3.12.16. Despite the nvidia-smi NVML error, pmcx sees and uses the RTX 3060 (12 GB, CC 8.6) via CUDA. The NVML issue is cosmetic for our purposes; unresolved but not blocking.
- `--dry`: OK, identical output to 18 Nov. `--list-gpus`: OK (RTX 3060).
- Real run `kernel_mcx_first_run_2026-11-18_rev1.py --nphoton 1e6`: all 10 runs (5 wavelengths x 2 anthocyanin levels) completed in about 7 s total. Log: 04_calculations/mcx_run_log_2026-11-20.txt.
- The 18 Nov bug prediction was CORRECT: pmcx returns dref as 4D (390, 170, 140, 1) with a length-1 time-gate axis; the original script would have crashed. Rev1's squeeze fix handled it. Keys are 'dref', 'flux', 'stat'.

## Normalization bug found and fixed (20 Nov) — important
- pmcx returns dref RAW. Dividing by nphoton alone (rev1) overestimates the reflectance by a factor res['stat']['normalizer'] (2.5e5 at 1e6 photons, 2.5e6 at 1e5; it scales as 2.5e11/nphoton, reason not investigated).
- Correct per-photon reflectance = disk_sum(dref) / (normalizer * nphoton).
- Verified by energy conservation (650 nm, c=0, 1e5 photons): total sum(dref)/(normalizer*nphoton) = 0.749 escaping vs 1 - stat.energyabs/energytot = 0.749. Exact match.
- dref is stored in the AIR voxels just outside the tissue surface (mostly 1-8 voxels above the local tissue top), NOT in the surface tissue voxels. Summing over z before applying the collector disks (as the script does) captures it correctly.
- Fix lives in 04_calculations/kernel_mcx_2026-11-20_rev2.py (rev1 and the original untouched, per project rules). Check scripts documenting the investigation: check_dref_normalization_2026-11-20.py, inspect_stat_2026-11-20.py.
- rev2 rerun at 1e6 photons: 04_calculations/rho_profiles_2026-11-20_rev2.png. Per-photon R(rho=0.25) is 3-6% depending on wavelength; R(rho=2.0) about 0.1-0.2%. Anthocyanin (c=2.0) clearly depresses the 530 nm curve (escaping fraction 0.747 -> 0.517; R(0.25) -21%) and leaves 850/970 nm untouched, as expected from the placeholder band shape. The earlier rho_profiles.png (rev1, wrong absolute scale) is kept for traceability; use the rev2 figure.
- Still PLACEHOLDER optical properties: absolute values will move when real mua/mus/g/n go in. The rev2 scale is the right convention, not the right numbers.

## Literature search: optical properties (20 Nov, web)
Full sources and reasoning in the script header of 04_calculations/kernel_mcx_litprops_2026-11-20.py.

### Water (replaced the placeholder values)
- 450/530/650 nm from Pope & Fry 1997 + Smith & Baker 1981: 1.5e-5, 5.1e-5, 3.5e-4 mm-1.
- 850/970 nm from Segelstein 1981 (omlc.org compendium data file): 4.38e-3, 4.53e-2 mm-1.
- The old placeholders were good at 650/850/970 but about 4-5x too high at 450/530. Effect on results is small (water is a minor absorber at 12% moisture in this range).

### Anthocyanin (now anchored to a real number)
- C3G molar extinction eps = 26900 L mol-1 cm-1 (decadic, lambda_max ~515 nm at pH 1; Lee et al. AOAC collaborative study, USDA; Giusti & Wrolstad). Measured values for pure standards run 19k-27k.
- MW 449.2; tissue density assumed 1.3 g/cm3 => mua at band peak = 17.9 mm-1 per (mg C3G-equiv per g tissue).
- Black-rice bran total anthocyanin: 12-51 mg C3G-equiv/g bran DW (Zhang et al. 2010, J Food Sci); whole grain 3.3 mg/g (Abdel-Aal et al. 2006); C3G about 88% of total (Hou et al. 2013). Anthocyanins accumulate in the pericarp; one source puts ~43% in the aleurone (Pratiwi et al. 2015, weaker source). Model puts anthocyanin in pericarp AND aleurone at the same concentration.
- Band shape is still an APPROXIMATION (relative values at the 5 model wavelengths from published acid-C3G spectra; in vivo the peak sits ~530-540 nm). Replace with a measured spectrum of an extract of the actual rice.

### Scattering and refractive index: RESEARCH GAP CONFIRMED
- No published mua/mus'/g/n for rice kernel layers at 450-1000 nm found. The closest literature is apple/pear/onion flesh (integrating sphere + IAD, e.g. 400-1150 nm). mus/g/n and baseline mua in the model remain guesses. This is direct support for the thesis motivation: the rig exists to measure exactly these.

## Literature-anchored MCX sweep (20 Nov) — first physics-based result
- Script: 04_calculations/kernel_mcx_litprops_2026-11-20.py (rev2 lineage, normalisation fix included).
  Outputs: rho_profiles_litprops_2026-11-20.png and .csv. Sweep: anthocyanin 0/0.3/1/3/10/33 mg/g x 450/530/650/850/970 nm, 1e6 photons each (30 runs, ~13 s).
- KEY FINDING: at realistic black-rice anthocyanin levels the 530 nm band centre SATURATES.
  At 3 mg/g the escaping fraction at 530 nm falls to 0.0013 (kernel optically black);
  R(rho=0.25) = 5e-4. At 33 mg/g, R(0.25, 530 nm) = 4e-5 — below any realistic noise floor.
- The quantitative signal lives in the BAND WINGS: at 650 nm, R(0.25) runs
  0.047 (0 mg/g) -> 0.034 (3) -> 0.0185 (10) -> 0.004 (33 mg/g): about 12x dynamic range.
  450 nm also saturates above ~3 mg/g. 850/970 nm are anthocyanin-blind (as expected) and
  can serve as scattering/water references.
- Design consequence: an anthocyanin estimator for real black rice should NOT rely on the
  515-530 nm peak alone; use wing wavelengths (roughly 450-500 and 560-660 nm) plus a
  pigment-free reference band. This should go into the proposal/design spec.
- Caveats: in-vivo extinction can differ from the pH-1 solution value (pH, copigmentation,
  self-association) — the saturation conclusion is robust to a factor of a few in eps, but
  the exact crossover concentrations are not. mus guesses shift all curves together.

## Open questions carried over
1. ~~Clear the NVML error, install pmcx, run the model~~ DONE 20 Nov (NVML error remains but does not block pmcx).
2. ~~Replace placeholder optical properties from the literature~~ PARTLY DONE 20 Nov: water and anthocyanin anchored; mus/g/n and baseline mua remain guesses (no published data — to be measured by the rig).
3. Measure real kernel L, W, T and pericarp/aleurone thicknesses.
4. Is 0.02 mm voxels fine enough for a 0.04 mm pericarp, or is 0.01 mm needed? (RTX 3060 has 12 GB, so 8x memory is affordable.)
5. Model the actual rig angles (beam 30 / collector 10 deg, collector tilt in the rho plane)?
6. Get BHGC03 specs from the seller (or fall back to a fully specified collimator); rerun clearance with real f1 and barrel size; price K9 lenses.
7. Confirm the SY-D8-derived sizing (spot = 0.2 x f2/f1) against whatever collimator is actually bought; knife-edge calibration plan per wavelength.
8. Update the design spec Word document once the hardware is settled; add the band-saturation finding.
9. 05_log/project_log.md (mentioned in 00_START_HERE_COWORK.md) does not exist yet; create when the first dated log entry is written.
10. New from 20 Nov: the MCX 'normalizer' scaling with 1/nphoton is understood only empirically; if dref absolute values are ever cross-checked against another MC code, recheck this convention.
11. New from 20 Nov: measure a C3G extract spectrum of the actual rice varieties (replaces ANTH_SHAPE) and check the in-vivo peak position (~530-540 nm).

## Insert document drafted (20 Nov)
- 02_documents/Insert_Band_Saturation_Wavelength_Strategy_2026-11-20.docx: proposal/design-spec insert covering the band-saturation finding, the wing-wavelength measurement strategy, Table 1 (R(0.25 mm) vs anthocyanin x wavelength) and Figure 1 (the litprops profiles plot). Passed the docx validation gate (1 mechanical repair, the default-template zoom quirk). Visual QA (doc-k render) could not run: Node is not installed on this machine. Originals in 02_documents untouched.
- Build script kept as 02_documents/build_insert_2026-11-20.py (python-docx route; docx-js/Node unavailable here).

## Roadmap written (20 Nov)
- PROJECT_ROADMAP_2026-11-20.md: full step list from current state to thesis submission, phases 0-7, with done/in-progress markers. Living document; revise as dated copies.
