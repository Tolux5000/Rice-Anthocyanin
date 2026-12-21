# Session notes — Condenser lens for the illumination module (2026-12-01 / 02)

## Context
Question (01 Dec 16:06): other bulb types? Answer: keep tungsten-halogen (smooth 450–1700 nm, stable).
Recommended either (a) G4 12 V 10 W halogen + a condenser lens, or (b) a fibre-coupled halogen source outside the
dark box feeding the collimator's SMA port. White LED rejected (no 750–1000 nm); LED combos lumpy / no SWIR;
xenon has 800–1000 nm spikes; supercontinuum too expensive.

## What the condenser does
It images the hot filament onto the 0.2 mm pinhole. The collimator only accepts light arriving at the pinhole within
~±14° (5 mm aperture / f = 10 → NA ≈ 0.25). With the bulb simply flooding the pinhole from a few mm away, only part of
that cone sees the bright filament, so usable light is wasted and the bulb must be big (20 W) and close (hot).
With a condenser the pinhole sits inside a filament image and is filled at full filament radiance over the whole
collimator acceptance cone — maximum light through the pinhole, from a smaller, cooler bulb placed further away.

## Spec
| Parameter | Value | Why |
|---|---|---|
| Type | Aspheric condenser (plano-convex acceptable, blurrier) | Large cone with low aberration |
| Material | Glass: B270, K9 or fused silica; uncoated | Plastic melts near halogen and absorbs NIR; uncoated passes 450–1700 nm |
| Diameter | Ø12.5 mm (12–15 OK) | Sets the cone angle onto the pinhole |
| Focal length | f ≈ 10 mm (8–12 OK) | Keeps the lamp box compact |
| Conjugates | 1:1 — filament ~20 mm before lens, pinhole ~20 mm after | ~0.8 mm filament image overfills 0.2 mm pinhole with alignment margin |
| Image-side NA | ≈ 6.25 / 20 ≈ 0.31 | Must be ≥ collimator NA ~0.25 |
| Bulb | G4 12 V 10 W halogen | Same radiance as 20 W, half the heat |

## Consequences for the lamp box (CAD not yet updated)
1. Path bulb → 20 mm → condenser → 20 mm → pinhole: lamp box ~20 mm longer; bulb now far from the pinhole cap (fixes cap heat).
2. Socket needs ±1 mm X/Y/focus adjustment (filament position varies bulb to bulb); set once while watching the spot, then lock.
3. Chromatic focal shift of a singlet ~1–2 mm over 450–1000 nm; tolerable because filament image (~0.8 mm) >> pinhole;
   residual spectral-shape change removed by white-reference calibration.
4. Optional upgrade: two f ≈ 20 mm condensers, curved sides facing, for a sharper 1:1 image.

## Is it the same as the convex lens already in the assembly? — NO
| | Focusing lens (have) | Condenser (to buy) |
|---|---|---|
| Position | Nose tip, front of module | Inside lamp box, between bulb and pinhole |
| Job | Images pinhole → 0.38 mm spot on kernel | Images filament → pinhole |
| Spec | K9 Ø6 f19 | Glass aspheric Ø12.5 f≈10 |
| Key need | Small (fits Ø8 nose); sets spot size and working distance | Large cone (NA ≥ 0.25); heat-tolerant |

The Ø6 f19 cannot double as condenser: at 1:1 it gives NA ≈ 3/38 ≈ 0.08 (< 0.25 needed) → underfills the collimator.
Full chain: bulb → condenser → pinhole → collimator → focusing lens → kernel.

## Open actions
- Decide: 10 W + condenser vs fibre-coupled halogen source.
- If condenser: add to purchase list (glass aspheric Ø12.5 f≈10 + G4 12V10W bulbs) and update IllumModule CAD
  (condenser seat at 20/20 mm, adjustable socket mount, longer lamp box).
