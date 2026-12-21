# Literature files — citations (updated 2026-11-25)

## lee_wrolstad_aoac_ph_differential.pdf (+ 2 extracted figures)

**Full citation:**
Lee, J., Durst, R.W., & Wrolstad, R.E. (2005). Determination of Total Monomeric
Anthocyanin Pigment Content of Fruit Juices, Beverages, Natural Colorants, and
Wines by the pH Differential Method: Collaborative Study. *Journal of AOAC
International*, 88(5), 1269–1278. (AOAC Official Method 2005.02)
PDF source: USDA ARS public copy, https://www.ars.usda.gov/ARSUserFiles/37108/pdf/leejaoac.pdf

**Why we keep it:** this is THE canonical method paper for anthocyanin
quantification. It is the source of the C3G molar extinction coefficient
ε = 26,900 L·mol⁻¹·cm⁻¹ (MW 449.2 g/mol) that anchors the absorption strength
in our MCX model (`04_calculations/kernel_mcx_litprops_2026-11-20.py`).

**Extracted figures (from page 2 of the PDF):**

- `lee2005_aoac_fig3_anthocyanin_spectra_ph1_ph45.png` — Figure 3: "Spectral
  characteristics of huckleberry anthocyanin in buffers at pH 1.0 and 4.5."
  Shows the visible absorption band peaking ≈ 520 nm at pH 1.0 (flavylium form),
  near-absence at pH 4.5 (colorless hemiketal/chalcone forms), and **zero
  absorbance beyond ≈ 650 nm** — the direct evidence that our 850/970 nm
  reference wavelengths are pigment-blind. Use in thesis (with citation) to
  justify the wavelength strategy.
- `lee2005_aoac_fig2_anthocyanin_structural_forms.png` — Figure 2: the four
  anthocyanin structural forms vs pH (flavylium cation = colored; hemiketal /
  chalcone = colorless). Useful background for the thesis introduction.

**Caveats for our use:**
- The Figure 3 sample is huckleberry anthocyanin in solution, not black-rice
  bran in tissue; in-vivo the band shifts/broadens (we model the peak at 530 nm).
- Our ANTH_SHAPE approximation (450: 0.68, 530: 1.00, 650: 0.02, ≥850: 0)
  should be replaced by a measured spectrum of OUR rice extract (planned bench
  task, Phase 1).
- Journal of AOAC International is not open-access; the PDF is the authors'
  USDA public copy. Fine for research use and thesis citation; for publication,
  redraw rather than reuse the figure.
