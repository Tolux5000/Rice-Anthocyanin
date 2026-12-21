# Session notes — 2026-12-01 (Claude)

## Parts received / spec sheets reviewed
Collimators BHGC03-102 (x2) arrived 30 Nov. Spec sheets reviewed today for: BHGC03-102 (hex 15 AF, 26 long,
3/8-24UNF 7 mm front thread, 1/4-36UNS SMA905 back), K9/N-BK7 plano-convex GLA11 uncoated (350 nm–2.0 µm),
304 SS pinhole disc D8 × 0.05, G4 12V20W bulb (D8, 30 long incl. 8 mm pins), G4 ceramic socket (~15 × ~8, leads 17 cm),
LN-06 DC socket + lighted rocker switch (panel cut-out 32.9 × 18, frame 34.96 × 20.21, depth 12.5 + pins).

## Decisions / findings
- Lens back focal length ≈ 17.5 mm (f = 19 from the principal plane; R ≈ 9.8, Tc ≈ 2.3 estimated). Spot sits 17.5 mm from the lens flat face.
- Pinhole disc D8 cannot reach the true focal plane (fibre-tip plane inside the SMA bore). Modelled provisionally on the SMA thread end face (X = 72).
  OPEN: measure the SMA ferrule protrusion/bore depth; then either a ferrule-style insert or refocus by moving the lens.
- 20 W halogen: lamp box must be aluminium or high-temp material, not PLA. Vents/fan must be light-baffled before kernel measurements (stray light in the dark box).
- Switch/DC socket mounted on a separate rear panel (X 145–147) away from the lamp heat.

## Illumination module CAD (Fusion, built live via script)
Script: `05_hardware/IllumModule/IllumModule.py` (direct-modelling, TemporaryBRepManager, global coordinates).
Axis = X, spot at X = 0: lens 17.5–19.8 in D8 nose (17.5–44), collimator 46–72 in D22 hub with 15.25 AF hex pocket + M3 set screw,
pinhole cap 66.2–75, lamp box 75.5–125.5 (34 × 34, 2 mm walls, D5 exit, 30 mm fan top, side vents, D11.2 socket cradle),
bulb 80–102, socket 102–117, base plate 40–149 with M3 holes, switch panel 145–147.
Audit: `05_hardware/illum_module_audit_2026-12-01.txt` — 12 bodies, all bounding boxes as designed.
STLs: `05_hardware/illum_module_stl_2026-12-01/` (OpticsBody, PinholeCap, LampBox).
Fusion document is "Untitled(1)" — not saved yet (user to save).

## Still open
- Collimator hex length / flange / neck lengths are estimates — measure with calipers.
- Mount to the X stage at 30° (wedge bracket) — hole pattern depends on the stage that is bought.
- Rerun head clearance with the real hub (D22 at 44–66 mm from spot) — earlier clearance assumed a 13 mm tube.
