# Spectrometer module options — Taobao survey, 2026-12-16

Requirement: cover ~450–970 nm (anthocyanin dip 530 nm, reference 850 nm, water band 970 nm).
Primary instrument remains the ASD HandHeld 2 (350–1075 nm, calibrated). These are bench/dev/backup options.

## Bare spectral engines (DIY)
| Module | id | Price | Sensor / range | Notes |
|---|---|---|---|---|
| TCD1304 linear CCD module, WiFi, 16-bit | 773960509332 (华军设备, 10yr) | ¥45 | Toshiba TCD1304 3648px, ~300–1100 nm | cheapest engine; needs own grating/optics |
| TCD1304 USB+serial module, Python | 601888611206 (青岛辉火, 15yr) | ¥228 | same | classic DIY spectrometer heart, 91 buyers |
| Hamamatsu C12880MA module | 901970832441 (华军设备) | ¥200 | C12880MA, 340–850 nm | ⚠️ no 850–970 nm |
| S11639/C12880MA universal USB-C board | 1003480131072 (嘉多宜) | ¥460 | S11639 = 200–1000 nm ✅ | verify which sensor fitted |

## Complete DIY spectrometers
| Product | id | Price | Notes |
|---|---|---|---|
| 窗台小圃 DIY spectrometer | 764091175759 | ¥388 | 500+ buyers, absorption spectra; verify NIR reach |
| 窗台小圃 high-sensitivity | 1036394796646 | ¥788 | weak light / fluorescence |
| 盗火者 H1 (open-source) | 777529481039 / 1020223288943 | ¥733 | Hamamatsu-alternative MEMS; maker community |
| 盗火者 T3 | 777512879235 | ¥1179 | compound spectral sensor, FOV interface |
| Raspberry Pi spectrometer | 724634257813 (大脑实验室, 13yr) | ¥791 | VIS/UV/IR claimed |

## Research grade
| Product | id | Price | Notes |
|---|---|---|---|
| Ocean Optics USB2000+ used, calibrated | 1058697241716 | ¥2,400 | SMA905 input — our 600 µm fiber plugs in directly; seller calibrates (可过计量) |
| 翱宇宸光 AYCoptics (manufacturer) | shop via 694009937113 | ask | ask for cheapest 400–1000 nm OEM unit |

## Key verification question for any cheap unit
Does it genuinely resolve 900–1000 nm? (grating + sensor window, not just sensor silicon response).
C12880MA-based units stop at 850 nm — unsuitable as the main instrument (misses water band).
