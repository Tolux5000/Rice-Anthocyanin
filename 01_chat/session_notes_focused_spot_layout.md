# Session notes: focused-spot illuminator and collector probe (14 Nov 2026)

Continues the shared chat (see shared_chat_transcript.txt).

## Focused-spot illuminator layout
- Collimator f1 = 10 mm, focusing lens f2 = 20 mm, lens diameter 6 mm.
- 200 um, NA 0.22 fibre: beam about 4.4 mm across; spot 0.40 mm; cone +/-6.3 deg; working distance 20 mm.
- Beam at 20 deg from vertical; collector tilted 10 deg on the other side (V layout).
- Lens head: cone nose, diameter 8 mm at the front widening to 16 mm.
- Clearance (computed, 04_calculations/lens_head_clearance.py):
  - f2 = 20: needle-to-head 3.4 mm, handle-to-head 6.3 mm
  - f2 = 15: needle-to-head 1.3 mm (too tight), handle 6.3 mm
  - Head diameter 20 mm instead of 16: 3.1 mm and 4.3 mm
  - Vertical collector with beam at 30 deg gives the same clearance, but the spot is 15% longer and height error is worth 0.58 mm of rho per mm (0.36 for the 10/20 layout).
- Check the collimator clear aperture is at least 4.4 mm.
- Lens head (about 50-80 g) rides on the rho slide; fibre needs strain relief on the carriage.

## Problems found
1. Shortest rho is about 0.7 mm with the P-01 Y needle (1.0 mm OD, two fibres); the 0.4 mm figure assumed a 0.5 mm needle. Spec wants rho down to 0.25 mm.
   A 0.5 mm single-fibre collector gives about 0.45 mm.
2. P-01 and P-02 specify a 0 deg flat tip, but the 10 deg tilt wants a 10 deg polish. With a 0 deg tip tilted 10 deg, the fibre cores sit about 0.07-0.1 mm above the surface.
3. Two cores in the Y needle should sit side by side across y so ASD and OTO see the same rho (offset 0.11 mm adds about 9% at rho = 0.25 mm).

## Supplier says the needle head is not feasible: options
1. Simplify the order: one 200 um fibre, needle 0.5-0.8 mm OD, 20-25 mm exposed, slim 3-4 mm sleeve, 0 deg flat tip. Y split stays outside the box (as in the design spec).
2. DIY collector: blunt stainless hypodermic needle (about 25G, OD 0.5 mm, check ID), 200 um fibre stripped to the cladding, black epoxy, polish on lapping film (3, 1, 0.3 um), inspect under the USB microscope. Shortest rho about 0.43 mm.
3. Non-contact collection with a second lens head: no needle, but specular glare, 3-4x less signal, tight alignment. Last resort.
Plan: order option 1, build option 2 as backup.

## Open questions
- What exactly did the supplier say was not feasible (two fibres in 1.0 mm, needle too thin, or no custom probes)?
- Collector decision: Y needle (rho >= 0.7 mm) or single-fibre 0.5 mm collector plus outside Y?
- Design spec still describes two needle probes with 10 deg polish; it needs updating for the focused-spot illuminator once decided.
