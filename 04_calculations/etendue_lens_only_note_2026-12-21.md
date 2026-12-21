# Lens-only concentration and the brightness limit — 2026-12-21

Status: conceptual answer and order-of-magnitude check prompted by the user's question. No new optical design was selected and nothing was measured. The numerical estimates below reuse the assumptions in `radiometric_budget_2026-12-16.py` (2900 K tungsten-halogen filament, emissivity 0.45, 450–1000 nm, assumed illumination transmission 0.533).

## Question
Can lenses alone condense light from a wider diameter into a smaller diameter while retaining its intensity, without a pinhole?

## Answer
Yes for total power and for a beam that has angular room to spare; no for arbitrary compression at unchanged brightness and cone angle.

- A passive lens system can collect a wide bundle and form a smaller image or narrower beam. Ignoring reflection/absorption losses, total power is conserved. The smaller area can have higher irradiance (W/cm²).
- It cannot increase **radiance** — power per source area per solid angle. This is the brightness/étendue conservation rule for an incoherent thermal source in air. Lenses trade area for angle.
- A pinhole is a selector, not a brightness amplifier. It keeps a small patch of the lamp's image and rejects the rest. Removing it makes more total light available only if the target accepts a larger area, a wider cone, or both; the image will otherwise follow the filament's elongated, non-uniform shape.

## Quantitative relations

For a small cone in air, NA = sin(theta) and the solid angle is approximately pi*NA^2.

```
Etendue G ~ area A * solid angle Omega  ~ A * pi*NA^2
Radiance L_out <= T * L_source
Irradiance E = pi * L_out * NA^2   (full cone, Lambertian radiance)
```

T is transmission. Demagnifying an image by m (<1) makes its area m^2 smaller and its accepted solid angle 1/m^2 larger; E at best stays at the source-radiance limit. With m > 1 for magnification the opposite trade occurs.

An afocal pair of lenses with focal lengths f1 (large input) and f2 (small output) reduces diameter by M = f1/f2 but increases angular divergence by the same M:

```
diameter_out = diameter_in / M
divergence_out = divergence_in * M
M = f1/f2
```

Thus diameter and divergence cannot both shrink. Once the output cone fills the available lens, target or glare-limited acceptance, further diameter reduction discards light or produces a larger, blurrier focus.

## What this means for the current lamp

The filament in this wavelength band has estimated radiance about:

```
L ~ 14.2 W cm^-2 sr^-1
```

Lambertian irradiance ceilings at the target, before the assumed system transmission:

| Output NA | Ideal pi*L*NA^2 (W/cm²) | With assumed 0.533 illumination transmission (W/cm²) |
|---:|---:|---:|
| 0.13 | 0.75 | 0.40 |
| 0.20 | 1.78 | 0.95 |
| 0.25 | 2.78 | 1.48 |
| 0.30 | 4.00 | 2.14 |
| 1.00 (full hemisphere; theoretical ceiling) | 44.5 | 23.7 |

The 0.13/0.40 W/cm² row is consistent with the earlier budget: a 0.2 mm pinhole transmits about 0.47 mW onto a 0.38 mm spot. Using larger pinholes at the same NA gives about 1.05 mW at 0.3 mm and 1.86 mW at 0.4 mm; the spot also grows to 0.57 mm and 0.76 mm. Those gains are more total power through more area, not more brightness.

For the intended non-contact geometry, the earlier glare estimate also favours keeping NA near 0.2 or less. That is a geometric constraint additional to the radiance limit.

Practical conclusion: a lens-only route is worth considering as an imaging/beam-shaping experiment (for example, imaging a bright filament region onto the target with a fast lens), but it cannot turn the whole wide, ~12 mm-long filament into a uniformly bright round 0.38 mm spot at the same brightness and cone angle. For more total signal into a fixed small spot and solid angle, the real levers remain higher source radiance, larger accepted spot, larger NA (if glare and lenses allow), improved collection, or averaging. A lens-only direct-image test would need to check spot shape/uniformity and stay within the étendue limit.

## Plain-language version (2026-12-21 17:38)

Think of a magnifying glass focusing sunlight. It takes light from a wide area and packs it into a small spot, so the spot is much brighter than ordinary sunlight. Almost all the collected energy is still there; it has just been moved into less area. That is the sense in which lenses can condense light.

But the spot can never be brighter than the surface of the Sun itself. A lens rearranges light; it does not create extra brightness. To fit light into a smaller area, the rays must arrive from a wider range of angles. Squeeze the beam to half the width and the light spreads twice as steeply. Once those angles are wider than the lens or the geometry accepts, the extra light misses.

The halogen filament is the same kind of limit on a smaller scale: the amount of light is set by how hot the filament is. The lamp produces a lot of total light, but it glows over an extended coil and radiates in all directions. Only a limited amount of that light can be packed into a 0.38 mm spot from the allowed directions. The 0.2 mm pinhole is like a small window looking at one tiny piece of the glowing coil: most of the lamp's light hits the surround and is thrown away. It defines a clean round spot, but it does not make the light brighter.

If the pinhole is removed, lenses can still form an image of the filament on the kernel. That makes more total light available, but the image looks like the coil—long and uneven—not a neat round dot. The lens is behaving like a camera lens. The practical ways to get more signal are therefore a larger spot, a wider cone of light if glare allows, a brighter source, better collection into the ASD, or averaging more scans. There is no lens trick that bypasses those trade-offs.
