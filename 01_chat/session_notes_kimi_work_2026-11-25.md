# Session notes 2026-11-25

## Anthocyanin spectrum figure archived
- Downloaded Lee, Durst & Wrolstad (2005) J. AOAC Int. 88(5) pH-differential collaborative study (USDA ARS public PDF) -> 02_documents/literature/lee_wrolstad_aoac_ph_differential.pdf. This is the source of eps=26,900 L/mol/cm for C3G.
- Extracted Fig 3 (anthocyanin absorbance spectra pH 1.0 vs 4.5, peak ~520 nm, zero beyond ~650 nm) -> lee2005_aoac_fig3_anthocyanin_spectra_ph1_ph45.png; also Fig 2 (structural forms vs pH). Citations + usage caveats in 02_documents/literature/CITATIONS_2026-11-25.md.
- Q&A: MCX is monochromatic per run (one property set per run); broadband = sum of monochromatic runs weighted by lamp spectrum, which matches the ASD spectrometer's per-wavelength output anyway. Full-spectrum sweep (10 nm steps, 450-1000 nm) is Phase 2 work.

## Broadband 2 nm sweep (early morning)
- User asked for a broadband (real-lamp-like) simulation. Explained: MCX is monochromatic per run; broadband = stack of monochromatic runs (linear transport), matches ASD spectrometer output 1:1. User chose 2 nm steps.
- Downloaded continuous water absorption data to 04_calculations: water_pope97.dat (380-727.5 nm) and water_segelstein81.dat (NIR), both from omlc.org.
- Digitised anthocyanin band shape from Lee2005 Fig 3 (pH 1.0 curve): digitize_anthocyanin_shape_2026-11-25.py -> anthocyanin_shape_digitized_2026-11-25.csv/.png. Method: connected-component text removal (curves = one giant component; 10 small = letters) + highest-pixel tracing; peak aligned to 530 nm; verified by overlay. Digitised peak found at 511 nm (huckleberry, solution).
- Built kernel_mcx_spectrum_sweep_2026-11-25.py: 450-1000 nm x 2 nm x anth {0, 33 mg/g} x 1e6 photons, per-run detector-disk reflectance (rho 0.25-2.0) + escaping fraction -> spectrum_sweep_2026-11-25.csv/.png (+ log txt). Property check passed (water/anth anchors match).

## Sweep results (552 runs, 217 s total)
- spectrum_sweep_2026-11-25.csv/.png done. Key findings:
  - Pigment-free: smooth scattering-decay spectrum, R(rho0.25) 0.065@450nm -> 0.032@1000nm; rho2.0 ~0.0015.
  - 33 mg/g: reflectance crushed ~100-1000x across 450-600 nm (band SATURATED, floor ~5e-5 at rho0.25, below noise at rho2.0 550-600); recovery ramp 620-700 nm; identical to pigment-free beyond ~700 nm (pigment-blind reference confirmed).
  - Quantitative regime at high pigment = the 620-700 nm wings, NOT the 530 peak — confirms the band-saturation analysis (Insert doc 2026-11-20).
  - Next useful run: intermediate levels (0.3, 3 mg/g) to show the unsaturated regime where 530 nm carries signal.

## Taobao survey: needle-end fiber probes (via user's browser, Taobao search)
- Searched "光纤探针 针式" and "石英光纤 反射探头 细". Screenshot archived: 03_supplier_drawings/taobao_fiber_probe_search_2026-11-25.jpg.
- Finding 1: needle-tip fiber products on Taobao are INDUSTRIAL PHOTOELECTRIC SENSORS (M3/M4/M6 threaded probes with thin metal needle sleeves, FRS-310/FRS-610 types, Y5-30, Wenzhou/Shenzhen/Dongguan shops). Plastic fiber + switching amplifiers (NPN/PNP), made for object detection on conveyor lines. NO spectral specs, plastic fiber not spectroscopy-grade -> not usable for quantitative 450-1000 nm reflectance.
- Finding 2: "quartz glass" high-temp versions (200-350C, Y30-135) are still automation sensor bundles, no NA/core specs.
- Finding 3 (prior knowledge, not Taobao): spectroscopy-grade reflection probes (Y-fibre 6+1, SMA905, silica) come from specialty suppliers (如海光电, 复享光学, 闻奕光电, Ocean Insight CN), Y1500-4000, but standard tips are ~Ø6 mm ferrules, not needle tips; custom small tips possible.
- Option kept open: plain silica patchcord (e.g. 200 um core, SMA905, search "石英光纤 200um SMA905") cleaved + mounted in thin tube = DIY needle probe, cheap way to test the needle concept if desired.
- Decision support: survey CONFIRMS the collimator + slim lens-head route as the primary design; bare-fiber needle tips remain a fallback experiment only.

## Collector geometry comparison (etendue-corrected rerun, 2026-11-25 ~23:00)

- Script: `04_calculations\collector_geometry_compare_2026-11-25.py`; results CSV + PNG same basename (CSV re-saved as UTF-8).
- Rerun reason: previous "lens Ø8 @10 mm" was modelled as a plain bucket = physically wrong for a fibre-coupled spectrometer (etendue-limited). New model: ray must exit within 0.3 mm patch AND within NA 0.22 cone AND hit the Ø8 disk at 10 mm, x0.85 coupling (G1_lens_fibre). Old bucket kept as G6 = upper bound only achievable with a large-area sensor.
- 4 MCX cases on tiled 8-sphere capture (850nm_0mgg 2e7 ph; 660nm_33mgg, 530nm_33mgg 2e8 ph hit 2e7 det cap -> count-capped, weights still valid; 530nm_3mgg 2e7 ph).

### Captured per launched photon (10 mW into spot -> photons/s in CSV)

850 nm, 0 mg/g (rho = 0.25 / 1.0 / 2.0 mm):
- G1 lens->fibre: 2.49e-3 / 5.84e-4 / 1.23e-4  (rho=1: 2.5e13 ph/s @10 mW)
- G4 contact 600um: 2.98e-3 / 7.00e-4 / 1.47e-4
- G2 bare 600um @1 mm: 2.57e-3 / 7.18e-4 / 1.52e-4
- G3 bare 200um @1 mm: 3.46e-4 / 7.87e-5 / 1.71e-5  (~8-9x worse than 600um)
- G6 bucket (upper bound): ~3.5e-2, FLAT vs rho
- G5 Ø0.4 disk ref: 3.28e-2 / 6.43e-3 / 1.47e-3

660 nm, 33 mg/g (0.25/1.0/2.0): G1 9.9e-5 / 1.07e-5 / 1.18e-6 (rho=1: 3.6e11 ph/s). G6 flat ~8.4e-4.
530 nm, 3 mg/g (0.25/1.0/2.0): G1 2.57e-5 / 3.2e-9 / 3.4e-10.
530 nm, 33 mg/g: point collectors ~2.7e-7 @0.25 mm then 1e-8..1e-50 = noise level; band saturated, as expected from sweep.

### Conclusions
1. All fibre-coupled collectors sit at the same etendue-limited level (~1e-4..1e-3 per photon at small rho); G1 = 0.85 x G4 as predicted -> the lens gains WORKING DISTANCE + clean mechanics, not more light.
2. 200 um fibre is ~8-9x worse than 600 um -> thin-fibre trap confirmed quantitatively.
3. Bucket (G6) is ~30-60x more light but FLAT vs rho -> no spatial resolution; only reachable with a bare large-area detector, not a fibre spectrometer.
4. Only route to more light with a spectrometer: larger-etendue input (bigger fibre or bundle), scaling ~(D/600um)^2.
5. Signal levels: even worst useful case (660 nm, 33 mg/g, rho=1 mm) = ~3.6e11 ph/s @10 mW -> ASD integration times are trivial; intensity is NOT a problem at 10 mW source power.
6. RECOMMENDATION UNCHANGED: Ø8 slim lens head @ 10 mm WD -> 600 um fibre (or larger bundle if spectrometer allows) -> spectrometer. Collector intensity fear resolved.

## Light source survey (Taobao, 2026-11-25 ~12:40)

Search: "卤素灯光源 光纤 SMA905" (30 listings, screenshot 03_supplier_drawings\taobao_lightsource_search_2026-11-25.jpg).
Requirement: SMA905 out, tungsten-halogen covering 450-1000 nm (halogen typically 360-2500), >=10 mW into 200 um fibre, stable PSU.

Shortlist (item id, price, shop, note):
- 鑫锐光 可调卤钨灯光源, item 920724702862 (旗舰店) / 921276753475, 950 CNY, 18+4 sold, Shenzhen/Dongguan. SAME BRAND as our fibre patchcords -> single-vendor consolidation, likely compatible coupling. Adjustable intensity.
- 珊耀 SMA905卤钨光源, item 786931575191, 900 CNY, 7 sold. SAME SHOP as SY-D8 collimator fallback -> can bundle.
- 喵爸光谱仪光学配件, item 1086046304084, 800 CNY, 12-yr shop, Guangzhou.
- BBZM 博贝光学 100/150W SMA905, item 965658568619, 1283 CNY (coupon), 9-yr factory shop. Higher power.
- ULP-150L microscope cold-light source (21V150W halogen), many shops ~220 CNY + 16mm-to-SMA905 adapter (博贝 item 1083355832132, 180 CNY) = ~400 CNY total. TRUE BUDGET PATH, but coupling into a 200 um fibre is unverified (guide-port geometry); brightness adjustment built in.
- 志诚显微光学 item 1092354735086 (150 CNY, "380-2500nm 150W") and 优兰普 item 980398662206 (240 CNY): prices almost certainly for an accessory SKU, not the full unit. Detail page requires Taobao login (blocked, redirected to QR login).
- NOT suitable: 翱宇宸光 3800 CNY 9W (overpriced), LED single-wavelength sources, bare E27/G9 bulbs.

Decision support: 鑫锐光 950 CNY is the recommended default (known brand in our BOM, adjustable, real spectroscopy source); ULP-150L + adapter is the experiment-worthy budget option (~400 CNY) if we accept a coupling-efficiency risk.

## BHGC03 specs CONFIRMED + bait-price checks (2026-11-25 ~12:45, logged-in session)

- Bait pricing confirmed: 优兰普 240 CNY listing = quartz light-guide fibre only (UV 200-1100 / IR 400-2500, core 100-1500 um); 志诚 150 CNY = SMA905 adapter only, actual SMA150 source chassis = 1250 CNY (1800 with fibre). Cheapest real sources stay: 喵爸 800, 珊耀 900, 鑫锐光 950.
- BHGC03 (item 893218445145) detail drawings archived: 03_supplier_drawings\bhgc03_desc1-5.png.
  - BHGC03-101: 304 SS, SMA905, aperture >= 10 mm, f = 20 mm, dia 17, M16x0.5, L 35.
  - BHGC03-102: hard aluminium, SMA905, aperture >= 5 mm, f = 10 mm, 3/8-24UNF barrel (dia ~9.5), hex 15, L 26. <- OUR PICK
  - BHGC03-103/104: aperture >= 10 mm, f = 20 mm, dia 18, M18x0.75 (104 = FC).
  - Title says quartz lens; coating/wavelength range not stated -> verify in knife-edge scan (roadmap 2.1).
- Design check 102: beam dia at lens = 0.45 x f1 = 4.5 mm <= 5 mm aperture (just fits); spot 0.2 x 20/10 = 0.4 mm as designed.
- two_head_clearance.py rerun with dia-13 tube (thread mount on 3/8-24): 10/30 deg layout gap 3.9 mm @ rho 0.5, 5.4 mm @ rho 2.0, beam clearance 5.9 mm -> ~2 mm better than dia-16 assumption. Roadmap 1.1/1.2 DONE.
- No seller message needed; collimator unblocked. Purchase list updated: items #1-#4 ready to order.

## Focusing lens sourcing (2026-11-25 ~12:55)

- Search "K9平凸透镜 直径6mm 焦距20mm": uncoated K9 D6 lenses are 35-90 CNY class.
- 五色光 (item 926192717885, 35 CNY): D6 only stocked in long focal lengths (99.57 mm and up) -> NO D6 f20.
- 四川晶辉达 (item 802628607408, 43 sold): D6 in f = 6 / 10 / 19 / 38 mm. **D6 F-19 = 56 CNY, in stock.** <- OUR PICK, x2 = 112 CNY.
- Coating note: cheap AR options are 350-700 nm or 650-1050 nm; neither spans 450-1000 -> order UNCOATED (~8% Fresnel loss total, acceptable; chromatic focus shift already in the design).
- Design impact of f2 = 19 mm vs 20: spot 0.2 x 19/10 = 0.38 mm (was 0.40), WD 19 mm, collector view patch 0.6 x 10/19 = 0.32 mm. Negligible; note it in the head design.
- Purchase list item #2 updated with link; collimator link also added (item #1).

## Fibre patchcord prices confirmed (2026-11-25 ~14:30, 鑫锐光 item 520665084138)

- SKU grid: cores 50-1500 um, grades UV-VIS (high-OH) and VIS-IR (low-OH), jackets blue PVC or stainless armour, lengths 1/2/3/5 m. All SMA905-SMA905.
- Confirmed prices (page-clicked): 200um VIS-IR blue 1 m = 137.75 (2 m = 190); 600um VIS-IR blue 1 m = 287.85; 600um VIS-IR armour 1 m = 293.55.
- Our picks: #3 illumination = 200um VIS-IR blue 1 m (137.75); #4 collection = 600um VIS-IR 1 m (287.85 blue, or +5.70 armour for durability; armour is stiffer — decide with strain-relief design).
- Low-OH (VIS-IR) chosen so Stage 2 (900-1700 nm OTO) needs no new fibres.
- Order-ready optics subtotal: collimators ~100 + lenses 112 + fibres ~426 = ~638 CNY; with 鑫锐光 lamp 950 -> ~1,588 CNY total.

## Q&A: why not LED instead of halogen (2026-11-25)

- White LED = blue pump + phosphor: sharp 450 nm peak, broad yellow hump, near-zero beyond ~700 nm. Our signal lives at 620-700 nm (anthocyanin wings) and the pigment-free baseline needs 700-1000 nm -> LED physically cannot cover the band.
- Broadband "halogen-replacement" LED bars (machine vision, multi-chip 400-1000) exist but are expensive, lumpy-spectrum, and built for line-scan cameras — not single-point rigs.
- Halogen = smooth thermal spectrum 360-2500 nm, the standard for VIS-NIR reflectance (ASD contact probe uses halogen too). Halogen stays the plan.

## Q&A follow-up: cheap LED directly on collimator (2026-11-25)

- User proposed: <30 CNY white LED mounted directly on the collimator (no lamp fibre), switched on only during measurement.
- Answer: mechanics fine, spectrum fatal. Cheap white LEDs output nothing beyond ~700 nm; our quantitative anthocyanin signal sits at 620-700 nm and the scattering/moisture baseline needs 700-1000 nm. The 450-1000 nm band is the thesis's core (rice kernel mua/mus'/g/n never published) -> halogen stays the measurement source.
- AGREED USE for a cheap LED: alignment/sanity-check source (shine backwards through a head to check spot overlap). Add to purchase list as tool, not source.

## DECISION: DIY bulb+pinhole illuminator replaces commercial lamp (2026-11-25 ~14:50)

- User asked for a very cheap lamp alternative. Design: G4 12V 20W halogen capsule (~10 CNY) + G4 socket (~4) + 12V 3A regulated PSU (~35) + DIY 0.2-0.3 mm pinhole (foil, ~0) + optional fan (~8) = ~60 CNY total, feeding the BHGC03-102 collimator DIRECTLY (no lamp fibre).
- Physics: bare 1-2 mm filament would image to a ~2 mm blob; pinhole shrinks effective source to fibre-like 0.2-0.3 mm -> keeps the 0.4 mm spot. Bulb emits watts; ~10 mW-class through pinhole = same as commercial fibre lamp; MCX says even 1 mW is plenty for the ASD.
- Consequences: purchase item #3 (200 um illumination patchcord, 137.75) DROPPED; item #5 (950 lamp) REPLACED by ~60 CNY parts. Savings ~1,030 CNY.
- Trade-offs accepted: no intensity knob (use ASD integration time), ~5 min warm-up, heat management in printed housing, white-reference protocol unchanged.
- No dead-end: collimator SMA905 port unused but intact; fallback = buy 鑫锐光 lamp + 200 um fibre later.
- Taobao check: commercial pinhole plates are 100+ CNY custom parts -> DIY foil pinhole instead.

## Supervisor deck built (2026-11-25 ~15:10)

- 06_presentations\supervisor_update_2026-11-25\supervisor_update_2026-11-25.pptx (10 pages, visual-first).
- Contents: cover (MCX 3D kernel render), goal+research gap, rig layout (BHGC03-102 dims), virtual kernel (3D + layer construction), MCX photon paths, sweep result (band saturation -> wings), collector comparison (etendue, lens+fibre choice), signal budget table, purchase table (~560 CNY optics+source, 860-1420 total), next steps.
- User-attached kernel 3D image archived at 06_presentations\assets\kernel_model_mcx_3d.png.

## Deck updated with CAD render (2026-11-25 ~15:05)

- User supplied the real 3D CAD design of the rig (dark box + rail + heads + kernel stage): archived at 06_presentations\assets\rig_cad_darkbox_2026-11-25.png.
- Added as new page 4 "The dark box, designed around the optics"; deck now 11 pages; page numbers renumbered.
- Note: after first delivery, Desktop adopts the pptd working copy to Roaming\kimi-desktop\slides-pptx-decks\<hash>\; edits go there, then sync back into the workspace and redeliver (delivery script requires in-workspace source).

## Q&A: what happens after data acquisition (2026-11-25 ~15:10)

Explained the post-rig pipeline per roadmap: (0) calibration to R(lambda, rho); (1) Phase 3 reference chemistry (pH-differential/HPLC, geometry, moisture) = ground truth, startable NOW in parallel; (2) Phase 4 inversion: white rice pins scattering (first-ever rice-kernel optical properties), black rice then yields in-vivo anthocyanin absorption; (3) Phase 5 forward MCX library -> inverse estimator, leave-one-variety-out validation vs chemistry, must beat PLSR baseline; (4) Stage 2 NIR + thesis chapters 4 (novel properties) and 5 (estimator).

---

## Q&A — how do we separate pigment from scattering and moisture? (2026-11-25)

**Q:** Then how do we subtract the scattering and the moisture reflectance from the pigment reflectance?

**A:** We do **not** literally subtract one measured curve from another. The measured reflectance is one mixed signal, so we separate the parts with a **physics model fit (inversion)**:

1. **Moisture is measured independently** (oven/reference method, Phase 3.5). Water absorption vs wavelength is known from literature, so the water term is fixed in the model, not guessed.
2. **Scattering is pinned using white/brown rice first** (no anthocyanin). Their spatially-resolved curves tell MCX what scattering (`mus'`, `g`) the rice matrix has.
3. **Then black rice is fitted with only anthocyanin left free.** Whatever extra wavelength-dependent absorption the simulator needs to match the black-rice curves is assigned to anthocyanin, mainly from the 620-700 nm wing where the signal is not saturated.

Short version: salt is measured, flour behaviour is learned from the plain batch, and the remaining taste in the dark batch is the cocoa.

## Deck update — inversion slide added (2026-11-25)

Added a new visual slide to the supervisor deck explaining that pigment is **not separated by subtraction**: moisture is fixed from independent measurement + literature, scattering is pinned by fitting white/brown rice first, and anthocyanin is the only free variable in the final MCX inversion. Inserted as slide 10; procurement and next-steps slides renumbered to 11 and 12. Delivered as `06_presentations/supervisor_update_2026-11-25/supervisor_update_2026-11-25_v2.pptx`.

---

## Q&A — what does the fit return: reflectance or actual values? (2026-11-25)

**Q:** We fit the moisture and scattering. What do we get in return — anthocyanin reflectance or actual values?

**A:** The fit returns **actual optical values**, not just another reflectance curve. Reflectance is the measured input. After moisture is fixed and scattering is pinned, the black-rice fit returns the anthocyanin absorption spectrum `mua_antho(lambda)`. Because `mua_antho(lambda) = c * epsilon(lambda)`, dividing by the known anthocyanin extinction coefficient gives **concentration c** (e.g. mg/g), ideally with an uncertainty range. Strictly, Stage 1 gives an **effective concentration in the probed kernel volume/bran layer**; converting that to whole-kernel content needs kernel mass/geometry assumptions and validation against pH-differential/HPLC reference chemistry.

---

## Q&A — can we use the original ASD fiber as the collector? (2026-11-25)

**Q:** Can we not use the original ASD optics fiber as collector fiber?

**A:** Maybe, but only if the specific ASD unit has the user-connected SMA905 fiber option; ASD also sells factory-installed/permanent fiber versions. Even when detachable, the original ASD fiber is a matched bundle/foreoptic system, not a free single-core 600 µm collector. ASD VNIR jumper/bundle documentation describes nineteen 100 µm VNIR fibers (≈0.44 mm equivalent core) and permanent standard cables on some instruments, with jumper/matcher losses. For the rig we need a defined 0.3 mm viewed patch at 10° and ρ offsets; the stock ASD foreoptics are made for larger field spots. Recommendation: keep the original ASD fiber untouched as reference/backup, use the cheap replaceable 600 µm SMA jumper for the rig, and only strike the purchased fiber after a bench test proves the stock fiber preserves the 0.3 mm spatial sampling and throughput.

---

## Q&A — does the 600 µm jumper still feed the ASD? (2026-11-25)

**Q:** You know our 600 µm SMA jumper is still going to be feeding the collected light into the ASD device, right?

**A:** Yes. The ASD remains the spectrometer/detector. The 600 µm SMA905 jumper is only the collection light pipe: collector lens images the ~0.3 mm kernel patch onto the fiber face, and the other SMA end feeds the ASD input. Because we are replacing the ASD sampling foreoptic, white-reference and sample spectra must be measured through the same jumper chain; absolute radiometric calibration may change, but the relative reflectance shape used by the inversion is preserved by the same-chain white reference. One hardware check remains: confirm the actual ASD input accepts a single-fiber SMA905 feed with good throughput; if it expects ASD's larger bundle/matcher, use the proper ASD adapter/jumper instead.

## Deck update — optical-chain strip added (2026-11-25)

Added a small four-box chain to slide 3: halogen + pinhole → 0.4 mm spot at 30° → rice kernel → 0.3 mm patch at 10° → 600 µm fibre → ASD, with a caption stating that the ASD remains the spectrometer and the jumper only replaces the sampling foreoptic. Delivered as `06_presentations/supervisor_update_2026-11-25/supervisor_update_2026-11-25_v3.pptx`.

---

## Q&A — is all chat info saved in the folder? (2026-11-25)

**Q:** Are all the info in this chat saved in the folder?

**A:** Not verbatim. The project folder contains the important working record — session Q&A/decisions in `01_chat/session_notes_kimi_work_2026-11-25.md`, purchase list, calculations, simulation outputs, screenshots, and delivered decks — but it is **not** a complete word-for-word chat transcript. If full coverage is desired, maintain a running transcript/summary file from this point onward and export a consolidated session summary at milestones.

---

## Purchase update — G4 tungsten-halogen bulb link found (2026-11-25)

Taobao search `G4 12V20W 卤素灯珠` (logged-in session «卤素光源搜索»). Chosen primary bulb for the DIY illuminator: 缘来家居 "12v20wG4超亮暖光低压卤素灯珠水晶灯吊灯射灯细脚两针插泡小灯泡", ¥6.92, 1万+付款, 5年老店 — https://item.taobao.com/item.htm?id=646451961818 . Optional instrument-grade alternative: DONAR/东南特殊光源 14546 spectrophotometer tungsten lamp 12V20W G4, ~¥30 — https://item.taobao.com/item.htm?id=544514886647 . Purchase list item #5a updated; optics+source subtotal stays ≈ ¥560-570.

---

## Purchase update — G4 socket + 12V3A supply links found (2026-11-25)

Taobao searches in session «卤素光源搜索»: `G4 陶瓷灯座` and `12V3A 电源适配器`.
- Socket primary: ECEB国际照明 wired G4 ceramic lamp holder, ¥8.4, 100+付款, 13年老店 — https://item.taobao.com/item.htm?id=36876698833 . Cheaper universal G4/G5.3 ceramic socket alt: https://item.taobao.com/item.htm?id=571346118864 (~¥2.5).
- PSU primary: 铭品电子商行 12V3A adapter, AC100-240V -> DC12V3A, overload protection, ¥16, 400+付款, 13年老店 — https://item.taobao.com/item.htm?id=584939733922 . High-sales value alt: https://item.taobao.com/item.htm?id=725397368795 (~¥11, choose 12V3A SKU).
Purchase list items #5b/#5c updated. Exact picks keep the DIY source parts cheap (2 bulbs ~¥14 + socket ~¥8.4 + PSU ~¥16 ≈ ¥38 before shipping).

---

## Q&A — how does the bulb connect to the collimator? (2026-11-25)

**Q:** Now how do we connect the bulb to the collimator?

**A:** Electrically: G4 bulb -> ceramic socket -> 12V3A supply (20 W bulb draws ~1.7 A). Optically: the bulb does **not** couple directly into the collimator. The bulb floods a 0.2-0.3 mm foil pinhole with light; the pinhole sits at the collimator's fiber-tip focal plane (ideally carried in an SMA905 male plug/printed carrier screwed into the collimator SMA port). The collimator (f1 = 10 mm) makes that pinhole a near-collimated beam, then the K9 f = 19 mm lens images it to the kernel. Spot size ≈ pinhole × 19/10, so a ~0.2 mm pinhole gives the ~0.38 mm design spot. Focus is set by sliding/shimming the pinhole depth until the 19 mm working-distance spot is smallest/brightest, then locking it. Keep the bulb-pinhole cavity blackened and baffled so only pinhole light enters the collimator.
