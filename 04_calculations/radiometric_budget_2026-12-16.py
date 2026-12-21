"""Radiometric budget: G4 halogen -> 0.2 mm pinhole -> kernel -> collector -> ASD HandHeld 2.
Assumptions: filament 2900 K, emissivity 0.45; condenser fills the pinhole at collimator NA 0.25 with 70 % coil fill;
optics transmissions: illum 0.7*0.92*0.9*0.92, collection 0.92*0.9*0.95*0.9; R(rho) from MCX spectrum sweep
2026-11-25 (fraction of incident power leaving a 0.2 mm-radius disk at rho; Lambertian exit);
ASD HH2 NEdL 5e-9 W/cm2/nm/sr @700 nm (datasheet); fibre output assumed to fill the HH2 entrance (no area dilution)."""
import math
h, C, k = 6.626e-34, 3e8, 1.381e-23
def B(lnm, T):
    l = lnm * 1e-9
    return 2 * h * C ** 2 / l ** 5 / (math.exp(h * C / (l * k * T)) - 1)
T, eps = 2900, 0.45
T_ill = 0.7 * 0.92 * 0.9 * 0.92
T_col = 0.92 * 0.9 * 0.95 * 0.9
Adisk = math.pi * 0.2 ** 2
NEdL, sun700 = 5e-9, 4.5e-5
R = {(0, 650): [0.04685, 0.0242, 0.00855, 0.00204], (0, 700): [0.04343, 0.02313, 0.008535, 0.002328],
     (33, 650): [0.00768, 0.00249, 0.000647, 9.27e-5], (33, 700): [0.01595, 0.00667, 0.001916, 0.000335]}
for d in (0.2, 0.3, 0.4):
    G = math.pi * (d / 2) ** 2 * math.pi * 0.25 ** 2
    tot = sum(eps * B(l, T) * 1e-15 * G * T_ill for l in range(450, 1001))
    print(f"pinhole {d} mm: {tot*1e3:.2f} mW (450-1000 nm) on a {d*1.9:.2f} mm spot")
    for (conc, wl), vals in R.items():
        P = eps * B(wl, T) * 1e-15 * G * T_ill
        row = []
        for rho, r in zip((0.25, 0.5, 1, 2), vals):
            Ld = r * P / Adisk / math.pi * 100 * T_col
            row.append(f"rho{rho}: {Ld:.1e} W/cm2/nm/sr (x{Ld/NEdL:,.0f} NEdL)")
        print(f"  anth {conc} mg/g, {wl} nm: " + " | ".join(row))
