# Purchase list — reflectance rig Stage 1 (2026-11-25)

Design baseline (roadmap 2026-11-20 + collector simulation 2026-11-25):
- Illuminator: 200 µm NA 0.22 fibre -> SMA905 collimator (f1 ~ 10 mm) -> plano-convex lens
  (f2 = 20 mm, dia 6) -> ~0.4 mm spot, 20 mm working distance, 30 deg incidence, slim dia-8 nose.
- Collector: identical head at 10 deg; views ~0.3 mm patch (600 µm fibre x 0.5 demagnification);
  600 µm fibre -> ASD HandHeld 2 (SMA905 input).
- MCX collector comparison (collector_geometry_compare_2026-11-25.csv): all fibre-coupled
  collectors are etendue-limited at ~1e-4..1e-3 per photon; 600 µm fibre is ~8-9x better than
  200 µm; plenty of signal at 10 mW illumination.
- Buy low-OH fibre and K9-or-better optics so Stage 2 (900-1700 nm, OTO) needs no new optics.

## To order now

| # | Item | Qty | Key spec | Role | Candidate source (Taobao) | Est. price (CNY) | Status |
|---|------|-----|----------|------|---------------------------|------------------|--------|
| 1 | Fibre collimator | 2 | SMA905, f1 = 10 mm, quartz, aperture >= 5 mm | illuminator + collector heads | **BHGC03-102 铝合金905接口** (博鸿智达) https://item.taobao.com/item.htm?id=893218445145 — SPECS CONFIRMED 2026-11-25 from listing drawings: f1 = 10 mm, aperture >= 5 mm, quartz lens, 3/8-24UNF barrel. PRICE CORRECTED 2026-11-27: ¥128 each + ¥10 ship = 266 for 2 (the ¥45 listing headline is the SM1-adapter SKU; other SKUs: 101 stainless ¥178, 103/104 ¥198, 105/105B ¥280, 101A ¥598) | 266 | READY TO ORDER |
| 2 | Plano-convex lens | 2 | f = 19 mm (closest stock to 20), dia 6 mm, K9, UNCOATED (no single AR coating spans 450-1000 nm) | focusing element, both heads | 四川晶辉达 K9 D6 F-19, 56 each, in stock https://item.taobao.com/item.htm?id=802628607408 | 112 | READY TO ORDER; spot becomes 0.38 mm, WD 19 mm |
| 3 | ~~Patch cord, illumination~~ | 0 | DROPPED 2026-11-25: illuminator is now direct bulb+pinhole (see #5); collimator SMA port stays as fallback | — | — | 0 | dropped |
| 4 | Patch cord, collection | 1 | 600 µm core, NA 0.22, VIS-IR (low-OH), SMA905-SMA905, 1 m | collector head -> ASD | 鑫锐光 "600um VIS-IR蓝色" 287.85 or 不锈钢铠装 293.55 https://item.taobao.com/item.htm?id=520665084138 | 287.85-293.55 | READY TO ORDER (600 µm per 25 Nov simulation) |
| 5a | Halogen bulb G4 12V 20W | 2 | tungsten-halogen capsule, warm-white ~3000 K, 450-1000 nm+ | illumination (DIY source) | 缘来家居 "12v20wG4超亮暖光低压卤素灯珠" https://item.taobao.com/item.htm?id=646451961818 — ¥6.92, 1万+付款, found 2026-11-25 | ~7 | READY TO ORDER; optional instrument-grade alt: DONAR 14546 spectrophotometer lamp https://item.taobao.com/item.htm?id=544514886647 (~¥30) |
| 5b | G4 ceramic socket, wired | 1 | G4 ceramic lamp holder with leads, high-temp | bulb mount | ECEB国际照明 "G4灯座线陶瓷灯座带线插座耐高温g4灯泡灯插头12V" https://item.taobao.com/item.htm?id=36876698833 — ¥8.4, 100+付款, 13年老店, found 2026-11-25 | ~8 | READY TO ORDER; cheaper universal G4/G5.3 socket alt https://item.taobao.com/item.htm?id=571346118864 (~¥2.5) |
| 5c | 12V 3A regulated DC supply | 1 | AC100-240V -> DC 12V3A switching adapter, overload protection; stable voltage = stable spectrum | bulb power | 铭品电子商行 "12v3a电源适配器12伏3安" https://item.taobao.com/item.htm?id=584939733922 — ¥16, 400+付款, 13年老店, found 2026-11-25 | ~16 | READY TO ORDER; high-sales value alt https://item.taobao.com/item.htm?id=725397368795 (~¥11, choose 12V3A SKU) |
| 5d | Pinhole 0.2-0.3 mm | 1 | DIY: aluminium foil + fine needle, in printed housing | defines 0.4 mm spot | DIY | ~0 | make in lab |
| 5e | 12V fan ~30 mm (optional) | 1 | heat relief | housing cooling | Taobao | ~8 | optional |
| 5f | DC socket + lighted rocker switch combo, wired | 1 | 5.5×2.1 mm DC socket + 3-pin lighted rocker switch, 15-20 cm leads (matches the 12V3A adapter plug, centre +) | PSU -> bulb wiring; lamp on/off at the housing; lit switch = visible hot-lamp reminder | 乐清市弘康电子厂 "CE认证 DC电源插座5.5*2.1/2.5针DC二合一带开关" — pick SKU 长方形 3脚带灯开关 (5.5×2.1针) https://item.taobao.com/item.htm?id=1004892661063 — ¥3.8 + ¥10 ship, verified 2026-11-27 | ~14 | READY TO ORDER; alt: plain wired socket 蓝天电子 id 577339075357 (¥5.9 包邮) + separate KCD1 rocker; added 2026-11-27 after wiring question; chain: wall -> adapter -> DC socket -> switch -> G4 socket -> bulb |
| 6 | Manual linear stage (rho slide) | 1 | travel >= 30 mm, micrometer drive, carries both heads | sets source-detector distance rho 0.25-2.0 mm | Taobao manual X-stage | 100-300 | spec set, source TBD |
| 7 | Z lift / kernel stage | 1 | small lab jack or z-stage, ~10 mm travel | kernel height setting (0.75 mm rho error per mm height) | Taobao | 50-150 | spec set, source TBD |
| 8 | Black PLA or resin | 1 roll | matte black | 3D-print 2 slim-nose heads + carriages | any | 50-100 | assumes printer access |
| 9 | Light-tight box materials | 1 set | black acrylic sheet or aluminium profile + black lining | enclosure | local/Taobao | 100-300 | design TBD |
| 10 | SMA905 adapters, strain relief, screws, posts | 1 set | — | mechanics | Taobao | 50-100 | with head design |

## Cheap consumables for the glare/stray-light tests (roadmap 1.6)

| # | Item | Qty | Purpose | Est. price |
|---|------|-----|---------|-----------|
| 11 | Glossy black glass plate | 1 | worst-case specular reference | ~20 |
| 12 | Black varnish / matte black paint | 1 | black-varnished kernel test | ~20 |
| 13 | Lapping film set (3 / 1 / 0.3 µm) | 1 set | only if any fibre end needs repolishing | ~30 |
| 14 | Small white/colour LED + battery holder | 1 | ALIGNMENT TOOL ONLY (not a measurement source): shine backwards through a head to check spot overlap | ~30 |

## Defer to Phase 2 (calibration)

| # | Item | Note | Est. price |
|---|------|------|-----------|
| 15 | White reference | Spectralon (~1-2k) or sintered PTFE block (~100) | 100-2000 |

## Already have — do not buy

- ASD HandHeld 2 spectrometer (SMA905 input; own jumper core size to be confirmed, else item #4 covers it)
- USB microscope (alignment + spot checks)
- Workstation with RTX 3060 (simulations complete)

## Blocking action — RESOLVED 2026-11-25

- BHGC03-102 specs confirmed from the listing's dimension drawings (no seller message needed):
  f1 = 10 mm, clear aperture >= 5 mm, quartz lens, 3/8-24UNF barrel (dia ~9.5 mm), length 26 mm.
  Clearance rerun passed (gap 3.9 mm at rho = 0.5, 10/30 deg layout).
- Lamp question resolved 2026-11-25: DIY bulb+pinhole illuminator (#5a-5e, ~60 CNY) replaces the
  950 CNY commercial source; illumination patchcord dropped. Collimator SMA port kept as fallback.
  ALL optics now order-ready: #1 + #2 + #4 + #5a-5e ≈ 700 CNY total
  (collimator price corrected to 2 × ¥128 + ¥10 ship = 266 on 2026-11-27; was ~100).
