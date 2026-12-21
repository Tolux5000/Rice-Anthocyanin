# Session notes — 2026-11-26

## Handoff prepared (2026-11-26)

User asked to make sure the work folder is updated for another AI and to prepare a handoff file. Created `HANDOFF_2026-11-26.md` at the workspace root and rewrote `README.md` to point to it. The handoff covers: frozen optical design (bulb → pinhole → SMA carrier → BHGC03-102 collimator → K9 f=19 lens → kernel → 10° collector → 600 µm jumper → ASD), confirmed collimator specs, clearance numbers, MCX simulation conclusions (620–700 nm wing; lens+600 µm fibre; intensity not the risk), inversion plan (fix moisture, pin scattering with white/brown rice, fit anthocyanin `μa → c`), procurement links/prices, deck editing/delivery mechanism (latest delivered `supervisor_update_2026-11-25_v3.pptx`), open items (mechanics links, ASD input compatibility, Phase 3 sample/chemistry, design-spec update), and file map.

---

## Open design simplification — fixed kernel chamber, Z-only kernel motion (2026-11-26)

User is considering a simpler rig: one fixed kernel chamber; remove kernel X/Y motion and keep only Z. Kernel seat must place the kernel at the optical centre. A knob would move the collimator head(s) on X for ρ.

Assessment: good simplification, but the ρ motion must change source–detector separation, not translate both spots together. Two workable options:
1. **Simplest:** fixed illuminator aimed at the kernel centre; only the collector moves on one micrometer X stage. ρ = ρ0 + (x − x0). Illumination spot stays fixed; collector scans ρ = 0.25–2.0 mm. Required collector travel for the full ρ range is only ~1.75 mm (use ±5 mm stage for margin/loading).
2. **Midpoint-fixed:** one knob drives a left/right-hand screw or opposed belts so both heads move equally opposite; ρ = ρ0 + 2s. Each carriage needs only ~±0.875 mm for the full range; centimetre travel is for loading/clearance, not measurement.

Do not move both heads in the same direction for ρ — that scans the measurement midpoint across the kernel and leaves ρ unchanged. Keep a slotted whole-bridge X adjustment for one-time setup centring, then lock it. Use a fixed V-groove/dimple + end stop + Z lift for repeatable kernel placement; rerun head clearance at ρ = 0.25 mm before freezing.

---

## Design direction — move the illuminator, keep the collector fixed (2026-11-26)

User refined the simplification: move only the illuminator and keep the collector fixed. This is preferable because the collector carries the 600 µm fibre to the ASD; keeping it fixed avoids fibre-bend throughput drift. The moving illuminator is the DIY bulb+pinhole+collimator+lens head, with no sensitive fibre. Created a schematic (`05_hardware/simplified_rig_fixed_collector_2026-11-26.png/.svg` from `draw_simplified_rig_2026-11-26.py`) and a ready-to-run Fusion 360 sketch script (`05_hardware/fusion360_simplified_rig_2026-11-26.py`, syntax-checked). The script draws kernel/seat, fixed 10° collector at the ρ=0 reference, and the 30° illuminator at ρ = 0.25/1.0/2.0 mm with 19 mm working distance. Still to do before freezing: rerun head clearance at ρ = 0.25 mm for the fixed-collector layout and calibrate the illuminator-side ρ zero.

---

## GUI-control request for Fusion 360 (2026-11-26)

User offered live mouse/keyboard control to draw the fixed-collector rig part by part in Fusion 360. In this session the dedicated Windows computer-use tools are not available (removed from the active tool list), so no live Fusion driving was attempted. The safe deliverable remains the ready-to-run Fusion script `05_hardware/fusion360_simplified_rig_2026-11-26.py` plus the PNG/SVG schematic. If the computer-control tool is re-enabled later, the same geometry can be drawn interactively while the user watches.

## Mouse/keyboard control + 3D model request
- User asked how to enable mouse/keyboard control of his PC and said he needs a 3D model (not the 2D sketch).
- Live GUI control is NOT available in this session: the Windows computer-use tools (kimi-cu-win) were removed from the tool list. Enablement is client-side (Kimi Desktop settings → Plugins/Tools); cannot be turned on from chat.
- Created `05_hardware/fusion360_simplified_rig_3d_2026-11-26.py` (5.8K): Fusion 360 API script that builds extruded 3D bodies — base plate, kernel seat, kernel reference ellipsoid (top at z=0), FIXED 10° collector head, MOVING 30° illuminator head at ρ=1 with ρ=0.25/2.0 ghost axes and rail reference. `python -m py_compile` passed; not yet run inside Fusion.
- Still open: ρ=0.25 head clearance rerun for the fixed-collector layout; handoff/purchase list/deck updates to the new design.

---

## Complete rig built in Fusion via live GUI control (2026-11-26, evening)

The kimi-cu-win computer-control tool was available after all; the rig was built by driving Fusion's Scripts and Add-Ins dialog live.

**Previous AI's design (inspected, "latest assembly" tab):** large ~300 mm enclosure, XY+Z kernel stages, wall-mounted heads, top screw/spring press. Workable but bulky, and it moves the KERNEL — our design keeps the kernel fixed and moves the illuminator (collector must not move: it carries the 600 µm ASD fibre; fibre-bend changes throughput).

**Critical Fusion API lesson (this install):** XZ-plane sketch coords (x,z) map to global (X, Y=up) and extrude along global −Z. Bodies built any other way (offset planes, cylinders) came out rotated. Fix: build EVERYTHING from XZ sketches; verify with bbox audit.

**Final build (RigBuildV2 v2.0.0, NEW clean document "Untitled(1)"):**
- Enclosure: base 140×6×100, walls L/R, back wall (bbox-verified, slid to global z −100..−95), lid at height 70..78.
- Kernel chamber: seat at centre, reference kernel (ellipse rx3.5 rz2.2), Z-only press (rod/foot/knob as square bars — layout grade).
- Optics: FIXED 10° collector head; MOVING 30° illuminator head on X carriage (rails x 12..60, lead screw + knob); ρ = |x_illum|, travel 1.75 mm covers ρ 0.25–2.0; ghost axes mark ρ=0.25 and 2.0.
- Lamp: post + housing block behind illuminator.

**Verification:** RigAudit → `05_hardware/rig_audit_2026-11-26.txt` — 22 bodies, every bounding box matches design intent, no duplicates. Screenshot: `05_hardware/complete_rig_fusion_2026-11-26.png`.

**User action pending:** close old Untitled tab WITHOUT saving; Ctrl+S the new Untitled(1) doc.

**Still open:** refine layout blocks into printable parts (barrel seats for Ø9.5 collimators, real carriage on the ρ stage); rerun `04_calculations/two_head_clearance.py` at ρ=0.25 for the fixed-collector layout; update `HANDOFF_2026-11-26.md`, purchase list and the supervisor deck (they predate the fixed-collector/moving-illuminator design).
