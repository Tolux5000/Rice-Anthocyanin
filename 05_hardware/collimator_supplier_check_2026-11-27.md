# Collimator supplier check — 2026-11-27

Question: is there a cheaper SMA905 collimator than BHGC03-102 (¥128 + ¥10 ship, 博鸿智达, id 893218445145)?

Required spec: SMA905 interface, f1 ≈ 10 mm, clear aperture ≥ 5 mm, covers 450–1000 nm
(K9 or quartz glass — quartz only strictly needed < 400 nm), slim barrel (~Ø9.5 mm, 3/8-24UNF).
Same head is used for illuminator and collector, so we need 2 identical units.

## Method
Taobao search "SMA905 光纤准直器" (logged-in session), read headline prices, then verified
real SKU prices via the listing pages' sku2info data (headline prices on Taobao are usually
the cheapest accessory SKU, not the collimator itself — this is how the earlier ¥45 error happened).

## Findings

| Listing | Headline | Verdict |
|---|---|---|
| 博鸿智达 BHGC03-102 (current pick) | ¥45 (trap: SM1 adapter SKU) | **¥128 real — specs confirmed from drawings** |
| 西安磊鑫研祥 (11年老店, id 892515023504) | ¥120 | SAME product (same BHGC03 SKU set, same vid codes). Real -102 price: **¥128 + ¥10 ship — identical**. No saving. |
| 金楷轩科技 (天津, 85人付款) | ¥45 | Real collimator SKU but **400–700 nm only** — fails our 450–1000 nm band. |
| 国阳自动化 | ¥6 | Accessory-SKU headline trap. |
| 中光星仪 (厦门) | ¥18 | Accessory headline trap (74-UV listing). |
| 常州新河/上海傲丝 | ¥19.8 | "带调整装置" focusing head — no f/aperture/wavelength specs; near-certain trap. |
| 光纤准直镜机器视觉厂家 (84UV) | ¥65 | 84-UV style, **f = 100 mm** — wrong focal length (we need ≈10 mm). |
| 卓越激光商城 SY-D8 (中山, 22人付款) | ¥73.5 | OD 8 mm focusing coupler; no f/aperture/wavelength published. Only candidate worth a seller message. |
| 耀诚激光超市 | ¥78.44 | D80-interface high-power laser head — wrong product class. |
| 74-UV quartz clones (弘曦/鸿曦, 高利通, 科漫…) | ¥138–150 | Real alternatives (74-UV ≈ f 10 mm, quartz, 3/8-24UNF) but **same or more expensive** than BHGC03-102. |
| 鑫锐光旗舰店 | ¥200 | Same class, more expensive. |

## Conclusion
**Keep BHGC03-102 at ¥128.** It is already the cheapest listing with confirmed drawings
(f1 = 10 mm, aperture ≥ 5 mm, quartz, 3/8-24UNF). The only untested cheaper candidate is
卓越激光 SY-D8 (¥73.5); potential saving ≈ ¥109 for 2 units, but f1/aperture/wavelength are
unknown — a wrong f1 breaks the 0.4 mm spot geometry.

If pursuing SY-D8, ask the seller (copy-paste):
"请问这款 SMA905 准直镜的焦距是多少？通光孔径多少？镜片材质(K9还是石英)？适用波长范围？镜筒外径和螺纹？"
Required answers: f ≈ 10 mm, aperture ≥ 5 mm, K9 or quartz, covers 450–1000 nm, barrel ≤ Ø10 mm.
