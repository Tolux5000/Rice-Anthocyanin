# Session notes — 2026-12-02 (Claude)

## Decisions
- Condenser optics adopted: G4 12 V 10 W halogen + glass aspheric condenser Φ12.5 H3.6 F10 (confirm GLASS not PMMA with seller), ~1:1 imaging filament → 0.2 mm pinhole.
- Illumination module HANGS from a moving carriage under the top cover, axis 30° from vertical, nose down at the kernel. No base plate.
- Switch + DC socket move off the module to the rig wall.

## CAD: IllumModule v2
Script `05_hardware/IllumModule_v2/IllumModule_v2.py` (v1 kept unchanged in `IllumModule/`).
Local axis X, spot X=0: nose/lens 17.5–44; hub 44–66; condenser tube 66–100 (D18 bore, D11 baffle 86–93.2, condenser seat 93.2–100, square 34 flange with 4 × M3);
pinhole cap 66.2–75 (pinhole X72, access hole for its set screw); lamp chamber 100–150 (D12 entry, fan on +Y, side vents, 2 × D5.5 oversize holes for the socket clamp);
socket clamp 133–141; 30° wedge + mount plate 50 × 44 × 5 with 4 × M3 on 30 × 30 (placeholder) and D5 wire channel.
Posed in Fusion (Y up): mount plate underside 141.4 mm above kernel top, plate centre 75 mm sideways from the spot.
Audit `05_hardware/illum_module_v2_audit_2026-12-02.txt` (14 bodies OK). STLs in `05_hardware/illum_module_v2_stl_2026-12-02/` (print frame).
Fusion doc "Untitled(2)" not saved yet.

## Open
- Enclosure height: carriage ~141 mm above kernel (old lid 70–78 mm) → taller box or drop-bracket.
- Clearance with the fixed 10° collector and box walls (module top is 75 mm off-axis).
- Mount-plate holes to match the chosen X stage; stage travel along kernel X.
- Light baffles on lamp-chamber vents/fan; materials: chamber PC/ASA + Al-foil liner (or Al).
- Pinhole focal plane (SMA bore depth) still to measure; collimator hex/flange lengths still estimated.
