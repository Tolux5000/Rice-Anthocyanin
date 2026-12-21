# Session notes: non-contact lens collector (14 Nov 2026, Cowork)

Continues session_notes_focused_spot_layout.md.

## What changed
- A custom needle-end fibre is not feasible (user, 14 Nov). Option 1 in the earlier notes (simplified custom needle) is dropped.
- Proposed replacement: collect without contact, through a second lens head identical to the illuminator (SMA905 collimator f1 = 10 mm + focusing lens f2 = 20 mm). This was option 3 in the earlier notes.
- A collimator on its own is not enough: it views a patch about 4-5 mm wide. It needs the focusing lens to view a 0.4 mm spot.
- Status: proposed, not yet confirmed by the user. The DIY hypodermic-needle collector (earlier option 2) stays as the backup.

## Two-head clearance (computed, 04_calculations/two_head_clearance.py)
Both heads: 200 um NA 0.22 fibre, spot 0.40 mm, cone +/-6.4 deg, working distance 20 mm, nose front 16 mm from the kernel. Gaps are at rho = 0.5 mm (worst case); add about 1.5 mm at rho = 2.0 mm.

| Collector / beam (deg) | Cone nose 8->16 (current) | Slim nose dia 8 x 30 | Slim nose dia 10 x 30 | rho error per mm of height | Spot stretch |
|---|---|---|---|---|---|
| 15 / 15 | collide | 1.1 mm | collide | 0.54 | 1.04 |
| 20 / 20 | 0.3 mm | 3.9 mm | 2.0 mm | 0.73 | 1.06 |
| 25 / 25 | 4.4 mm | 6.8 mm | 5.0 mm | 0.93 | 1.10 |
| 10 / 30 | 0.3 mm | 3.9 mm | 2.0 mm | 0.75 | 1.15 |
| 15 / 30 | 2.3 mm | 5.4 mm | 3.5 mm | 0.85 | 1.15 |
| 0 / 30 | collide | 1.0 mm | collide | 0.58 | 1.15 |
| 0 / 35 | collide | 2.5 mm | 0.6 mm | 0.70 | 1.22 |

- The gap depends almost only on the sum of the two angles: a workable gap (2.5-4 mm) needs about 35-40 deg in total with a slim dia 8 nose, and about 45-50 deg with the current cone nose.
- The current cone-nose head (dia 8 widening straight to 16) does not work for two heads below 25/25.
- Slim nose: the tube stays dia 8 for 30 mm behind the nose front, and the dia 16 section with the collimator sits further back. The beam between collimator and lens is parallel, so the extra length costs nothing optically.
- Neither head blocks the other's light cone in any layout with a positive gap.
- Lowest point of a head is 10-14 mm above the kernel surface.

## Proposed layout
- Collector 10 deg, beam 30 deg, slim nose dia 8: gap 3.9 mm at rho = 0.5 mm, 4.4 mm at rho = 1.0 mm.
- Reason for 10/30 over 20/20: same clearance and almost the same height sensitivity, but the collector sits 20 deg away from the mirror-reflection direction of the beam (the two cones together span about 13 deg). This only holds where the kernel surface is level to within about 3-4 deg, so glare still has to be measured.
- Drawing: 04_calculations/two_head_layout_2026-11-14.png.

## Costs of going non-contact
- Height error now moves both spots: 0.75 mm of rho per mm of height (was 0.36 with the needle collector). A 0.1 mm height error is 0.075 mm of rho.
- Shortest rho about 0.5 mm with two 0.4 mm spots. A 100 um fibre on one side gives a 0.2 mm spot and about 0.35 mm, at about 4 times less light. The spec value of 0.25 mm is not reached.
- Signal: ideal lenses collect about the same as a touching fibre (same etendue); the earlier notes estimated 3-4 times less. Unmeasured.
- Colour blur now applies to the collector too: its viewing spot needs the same knife-edge calibration per wavelength as the light spot.
- (Superseded by the ASD-only decision below.) Off-the-shelf Y fibre: two cores are imaged to two spots about 0.44 mm apart.

## Glare tests before committing
1. Glossy black glass or black acrylic in place of the kernel: any signal is stray light plus surface reflection.
2. A kernel painted with glossy black varnish: same test with the real curved shape.
Pass mark (suggested): glare below about 1% of the kernel signal at the same rho, checked at the shortest and longest rho.
If it fails: add baffles, increase the angle between heads, or add crossed polarisers (wide-band ones for 450-1700 nm are costly).

## Open questions
- Does the user confirm the lens collector, or prefer the DIY needle collector first?
- Can the nose be printed at dia 8 with a 1 mm wall around a dia 6 lens, or is dia 10 needed (gap then 2.0 mm at 10/30; 15/30 gives 3.5 mm)?
- The clearance script comments describe the view as the y-z plane, but the height-to-rho error only applies if the heads tilt in the plane that contains rho. Confirm the tilt plane against the rig.
- Design spec (02_documents) still describes two needle probes; update once the collector is decided.

## Decision (user, 14 Nov, 16:58): collect with the ASD alone
- No Y fibre. One plain 200 um, NA 0.22, SMA905-SMA905 patch cord runs from the collector head to the ASD HandHeld 2 (SMA905 input confirmed in the earlier chat).
- Working range becomes 450-1000 nm. The 1000-1700 nm range (OTO) is not measured for now.
- Conflict to flag: the design spec, the proposal and PROJECT_INSTRUCTIONS.md all state 450-1700 nm with ASD + OTO. They need updating if this is permanent.
- What is lost: the water bands near 1200 and 1450 nm and the longer-wavelength scattering data. Kept: the anthocyanin band (about 520-540 nm) and the weak water band near 970 nm.
- What gets easier:
  - One fibre core, so one viewing spot. The two-spot problem of the Y fibre is gone.
  - Colour blur shrinks: focus shift of a fused silica lens is about 3.4% of the focal length over 450-1000 nm (about 0.67 mm at f2 = 20 mm), against about 5.3% (about 1.07 mm) over 450-1700 nm. Calculated from fused silica refractive index 1.4656 / 1.4504 / 1.4420 at 450 / 1000 / 1700 nm.
  - The fibre no longer has to be low-OH; either grade covers 450-1000 nm. Low-OH keeps the OTO option open.
- The OTO can be added later without changing the rig: unplug the collector fibre from the ASD and plug it into the OTO (measured one after the other, same viewing spot).

## Parts list (ASD only)
- 2 x SMA905 fibre collimator, f about 10 mm, quartz, clear aperture 5 mm or more
- 2 x fused silica plano-convex lens, f 20 mm, dia 6
- 2 x 200 um SMA905-SMA905 patch cord (lamp to illuminator head; collector head to ASD). The ASD's own jumper cable can serve as one of them if its core is 200 um (core size not yet confirmed).
- 2 x 3D-printed black lens tube, slim dia 8 nose

## Decision (user, 14 Nov, 17:18): staging
- Stage 1: ASD only, 450-1000 nm. Stage 2 (later): add the OTO for 900-1700 nm by moving the collector fibre from the ASD to the OTO.
- The project target stays 450-1700 nm, so the range in the design spec and proposal does not change. The spec still needs a revision for the hardware: focused-spot illuminator, non-contact lens collector, no needle probes, no Y fibre, staged spectrometers.
- Buy low-OH fibre and fused silica optics now so stage 2 needs no new optics.
- Stage 2 will need its own knife-edge calibration of both spots over 900-1700 nm.

## Taobao search (14 Nov, 17:50, user's Chrome, nothing bought or added to cart)
Prices are the listing's starting price; the price for the exact option was not checked.
- Collimator, slim: SY-D8, item 916663584970 (广州荔湾珊耀配件零售店), from 250 yuan, 20 sold. Body dia 8 x 23 mm, lens dia 6, beam dia 4, SMA905, 200-2000 nm for the "石英 200-2000nm" option. Listed divergence 0.33 deg half-angle for a 100 um core, which works out to f about 8.7 mm (derived, not stated by the seller).
- Collimator, 74-UV type: item 734705297648 (汇研光电, 150 yuan, 74 sold), item 691964485374 (高利通光学仪器, 145 yuan, 49 sold). Barrel size not checked; expected wider than 8 mm.
- Collimator, cheapest: BHGC03, item 893218445145 (博鸿智达, 45 yuan, 34 sold). Specs not checked.
- Lens: UV fused silica plano-convex dia 6, f 10/15/20/30, uncoated, item 893915150452 (金龙光电, 120 yuan, 0 sold, 7-year shop). Alternative item 930000725756 (五色光光电, 150 yuan).
- Fibre: 鑫锐光 SMA905 spectrometer fibre, item 520665084138 (listing 223 yuan, 200+ sold, core and length selectable). Alternative 激源光 VIS-NIR, item 801285453254 (169 yuan, but SMA905-FC/PC; needs the SMA-SMA option).
- Design effect of SY-D8: the whole head can be a straight dia 8-10 tube with no dia 16 section. With f1 = 8.7 mm the spot is 0.46 mm at f2 = 20 mm, or 0.34 mm at f2 = 15 mm. Clearance script needs a rerun with these values.

## Decision (user, 14 Nov, 17:50): go as cheap as possible
- Candidate collimator: BHGC03, item 893218445145 (博鸿智达), 45 yuan + 10 yuan shipping. Options include 101 (stainless, SMA905), 101A (large aperture), 102 (aluminium, SMA905), 103 (SMA905). An adapter option "SM1 to M16x0.5, fits the 101" implies the 101 has an M16x0.5 thread, so the barrel is about 16 mm. Focal length, lens diameter and clear aperture NOT confirmed: ask the seller.
- Taobao showed an "abnormal access" notice (访问异常提示) on this page and hid the detail section. Automated browsing on Taobao was stopped at that point.
- Cheap lens route: K9 (BK7-type) glass plano-convex instead of fused silica. K9 transmits well from about 350 to 2000 nm, so it covers both the ASD and OTO stages. Not yet priced for the exact size.
- Sizing rule once f1 is known: spot = 0.2 mm x f2 / f1; beam diameter at the lens = 0.45 x f1; lens clear aperture must exceed that.
- The slim dia 8 nose does not apply to a 16 mm collimator; clearance must be rerun once f1 and barrel size are known. A longer working distance helps clearance.

## Collimators with complete published specs (web search, 14 Nov, 17:55)
Taobao still hid the detail section (abnormal-access notice) on the second BHGC03 listing (item 892515023504, 金楷轩科技, same product and options). BHGC03 specs remain unknown.
- 闻奕光电 74UV (wyoptics.com; Taobao shop 闻闻科技, 260 yuan listing): SMA905, 3/8-24 external thread, 12 mm hex, lens dia 5, f 10 mm, 185-2500 nm, focus adjustable over about 5 mm.
- 闻奕光电 64UV: body dia 6.35 x 23 mm, lens dia 5, f 10 mm, 185-2500 nm, SMA905. Price not found.
- 闻奕光电 75UV: body dia 16, lens dia 10, f 18 mm, adjustable focus, black aluminium. 480 yuan in the Taobao results (瑞科光电 listing of a 75UV; same model not confirmed).
- 鑫锐光 collimator (gys.cn listing): 3/8-24 thread, lens dia 6.0, f 10.0 mm, JGS1 quartz, 190-2600 nm, black aluminium. Price not found; same brand as the fibre.
- Cheaper Taobao 74-UV listings (140-150 yuan: 弘曦, 汇研光电, 高利通) are presumably the same 74-UV pattern, but their specs were not confirmed.
- Idea to test: the 74UV's 5 mm focus travel may let one collimator alone image the fibre at 2x (fibre 15 mm from the lens, spot 0.4 mm at 30 mm), with no second lens. Cost: the dia 5 lens clips the beam to roughly half the light, and single-lens blur is unquantified. Check with a knife-edge scan before relying on it.
