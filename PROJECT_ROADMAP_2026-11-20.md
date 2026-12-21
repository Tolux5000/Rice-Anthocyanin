# Project roadmap: physics-constrained hyperspectral sensing of anthocyanin in rice kernels

Written 20 Nov 2026 (Kimi Work session). Status markers: [done] / [in progress] / [ ] not started.
Living document — update as phases complete; save revisions as new dated files, never overwrite.

Working rules (PROJECT_INSTRUCTIONS.md): mm units; x along kernel, y front-to-back, z up; never
overwrite originals; supplier messages in Chinese with English gloss; decisions and open questions
in 01_chat/session_notes_*.md.

---

## Phase 0 — Concept, design and modelling groundwork (DONE / nearly done)

- [done] 0.1 Research direction fixed: physics-constrained (not purely chemometric) estimation of
      anthocyanin in single rice kernels via spatially resolved diffuse reflectance
      (rho = 0.25–2.0 mm, target 450–1700 nm). See shared_chat_transcript.txt and the proposal.
- [done] 0.2 Rig architecture chosen: focused-spot illuminator (collimator + f2 = 20 mm lens,
      ~0.4 mm spot) at 30 deg, non-contact lens collector at 10 deg, slim dia-8 noses; needle
      probes and Y fibre dropped (supplier: custom needle head not feasible).
- [done] 0.3 Staging decided: Stage 1 ASD only (450–1000 nm); Stage 2 adds OTO (900–1700 nm) by
      replugging the same fibre. Buy low-OH fibre and fused-silica-or-K9 optics to keep stage 2 open.
- [done] 0.4 Clearance analysis: two_head_clearance.py / lens_head_clearance.py; 10/30 deg layout
      with slim noses gives 3.9 mm gap at rho = 0.5 mm. Layout figure saved.
- [done] 0.5 MCX kernel model built and running on the RTX 3060 (pmcx 0.8.1): layered ellipsoid
      (pericarp 0.04 mm / aleurone 0.06 mm / endosperm), 5 wavelengths, dref normalisation bug
      found and fixed (rev2), energy-conservation verified.
- [done] 0.6 Literature anchor (20 Nov): water absorption from Pope & Fry / Smith & Baker /
      Segelstein 1981; anthocyanin anchored to C3G eps = 26,900 L/mol/cm and measured black-rice
      contents (Zhang 2010, Abdel-Aal 2006). KEY FINDING: 530 nm band centre saturates at real
      pigment levels; quantitative signal lives in the band wings (~450–500, ~560–660 nm).
- [done] 0.7 Research gap confirmed: no published mua/mus'/g/n for rice kernel layers at
      450–1000 nm — the rig measures exactly this. Strengthens thesis motivation.
- [done] 0.8 Insert document drafted: 02_documents/Insert_Band_Saturation_Wavelength_Strategy_2026-11-20.docx.

## Phase 1 — Hardware procurement and build

- [done] 1.1 BHGC03 specs obtained 2026-11-25 from the listing's detail drawings (no seller
      message needed). BHGC03-102: SMA905, f1 = 10 mm, clear aperture >= 5 mm, quartz lens,
      3/8-24UNF barrel (dia ~9.5 mm), hex 15, length 26 mm. Drawings archived in
      03_supplier_drawings\bhgc03_desc1-5.png. Open: lens coating / wavelength range not
      stated (title says quartz); verify transmission with the knife-edge scan in 2.1.
- [done] 1.2 Clearance rerun 2026-11-25 (two_head_clearance.py, head "slim nose 8 x 30,
      tube 13"): at 10/30 deg, gap 3.9 mm at rho = 0.5 and 5.4 mm at rho = 2.0, beam
      clearance 5.9 mm — ~2 mm BETTER than the old dia-16 tube assumption. Geometry confirmed.
- [ ] 1.3 Order parts: 2 collimators, 2 lenses (K9 if it covers 450–1000 nm adequately, else
      fused silica), 2 low-OH 200 um SMA905–SMA905 patch cords, black PLA/resin for heads.
- [ ] 1.4 3D-print the two slim-nose heads and carriages; fit them on the rho slide; strain-relieve
      fibres on the carriages.
- [ ] 1.5 Assemble in the light-tight box; verify alignment mechanically (spot overlap at
      rho = 0.5–1.0 mm under the USB microscope).
- [ ] 1.6 Glare/stray-light tests (from the 14 Nov notes): glossy black glass, then a
      black-varnished kernel; pass mark glare < ~1% of kernel signal at shortest and longest rho.
      If it fails: baffles, larger inter-head angle, or crossed polarisers.

## Phase 2 — Rig characterisation and calibration

- [ ] 2.1 Knife-edge scan of the illumination spot at several wavelengths (450–1000 nm): spot size
      and position vs wavelength (chromatic focus shift ~0.67 mm over 450–1000 nm predicted).
- [ ] 2.2 Same for the collector viewing spot (it is a lens system too — same colour blur).
- [ ] 2.3 Height-to-rho sensitivity check: move the kernel stage in z, confirm the predicted
      0.75 mm rho-error per mm height; decide the height-setting procedure (feeler, focus jig).
- [ ] 2.4 Spectralon/white-reference calibration procedure for absolute-ish reflectance; dark
      current and stray-light corrections; integration-time protocol per rho.
- [ ] 2.5 Repeatability: N repeats at fixed rho on one kernel; noise floor vs wavelength; document
      the signal budget against the MCX-predicted per-photon levels (rho_profiles_litprops CSV).
- [ ] 2.6 (Stage 2, later) repeat 2.1–2.2 over 900–1700 nm with the OTO.

## Phase 3 — Sample characterisation (reference chemistry and geometry)

- [ ] 3.1 Assemble the sample set: several black-rice varieties spanning anthocyanin content,
      plus red and white rice as controls. Same harvest year/storage if possible.
- [ ] 3.2 Measure kernel geometry per variety: L, W, T (caliper/imaging); pericarp and aleurone
      thicknesses by microscopy of cross-sections. Feeds the MCX geometry.
- [ ] 3.3 Reference anthocyanin content per variety: pH-differential method (C3G equivalents),
      and HPLC if accessible (C3G/P3G split). This is the ground truth the estimator is judged on.
- [ ] 3.4 Measure a C3G extract spectrum (350–700 nm) of the actual varieties: replaces the
      approximate ANTH_SHAPE in the model and pins the in-vivo band position.
- [ ] 3.5 Moisture content per batch (oven method) — needed for the water term.

## Phase 4 — Layer optical properties measurement (the gap the thesis fills)

- [ ] 4.1 White/brown reference kernels (no anthocyanin): fit pericarp/aleurone/endosperm
      mus'(lambda), g, n from the measured R(rho) curves by inverting the MCX model
      (geometry from 3.2, water from 3.5).
- [ ] 4.2 Black rice: with scattering fixed from 4.1, extract the in-vivo anthocyanin absorption
      spectrum mua_anth(lambda) from the wing wavelengths; compare with the extract spectrum (3.4).
- [ ] 4.3 Sensitivity/uncertainty analysis: how much do mus guesses move the fitted mua_anth?
      (MCX sweep over mus_scale; decide whether g needs constraining separately.)
- [ ] 4.4 Voxel-size check: rerun a case at 0.01 mm voxels (12 GB GPU affords it) to confirm
      0.02 mm resolves the 0.04 mm pericarp adequately.

## Phase 5 — Estimator development and validation

- [ ] 5.1 Build the forward dataset: MCX simulations over the realistic parameter grid
      (anthocyanin 0–50 mg/g, mus range, moisture range, geometry range from phase 3).
- [ ] 5.2 Develop the estimator: physics-constrained inversion (or hybrid: MCX-guided features +
      lightweight regression) mapping R(rho, lambda) -> anthocyanin content. Wing wavelengths +
      reference bands per the 20 Nov finding.
- [ ] 5.3 Validate: leave-one-variety-out against the reference chemistry (3.3); report RMSE and
      bias, and compare against a purely chemometric PLSR baseline to demonstrate the value of the
      physics constraint.
- [ ] 5.4 Failure analysis: where does it break (very dark kernels, height error, specular glare,
      variety effects)? Document honestly — this is thesis material.

## Phase 6 — Stage 2 extension (time permitting)

- [ ] 6.1 OTO measurements 900–1700 nm; water bands 1200/1450 nm; scattering slope into the SWIR.
- [ ] 6.2 Joint 450–1700 nm estimator; quantify what the NIR extension adds.

## Phase 7 — Thesis writing

- [ ] 7.1 Update the proposal and the design spec (02_documents) to the as-built rig; integrate the
      20 Nov insert.
- [ ] 7.2 Chapters: introduction & gap; theory (RTE/diffusion/MCX); rig design & characterisation;
      layer optical properties of rice kernels (phase 4 — the novel measurement chapter);
      anthocyanin estimation & validation (phase 5); limitations & outlook (stage 2).
- [ ] 7.3 Figures: rig drawings, clearance plots, rho-profiles (measured vs simulated), optical
      property spectra, estimator performance. All generated artifacts already live in
      04_calculations; keep figure scripts with the data.
- [ ] 7.4 Write, internal review, revise, submit.

---

## Current critical path (as of 20 Nov 2026)

1.1 collimator specs (blocks 1.2–1.4) → rig build → 2.x characterisation → 3.x samples (can start
in parallel: 3.1 sample procurement and 3.2–3.3 reference chemistry need no rig) → 4.x → 5.x.

Parallelisable now without any new hardware: 3.1–3.4 (samples, reference chemistry, extract
spectra), 4.4 (voxel-size check), and the design-spec update (7.1 partial).
