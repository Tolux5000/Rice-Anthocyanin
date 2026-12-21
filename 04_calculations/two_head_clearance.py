# Clearance between two focused-spot lens heads (illuminator + non-contact collector).
# Needs: pip install numpy shapely   (matplotlib only for --plot)
# 2D view in the plane that contains rho. Origin = collector viewing spot on the
# kernel surface, z up. Collector axis tilted alpha to the left, illuminator beam
# axis tilted theta to the right, illumination spot at (+rho, 0).
# Same head convention as lens_head_clearance.py: nose front 4 mm in front of the
# focusing lens (s0 = f2 - 4), 35 deg cone from nose to tube.
import math, sys
import numpy as np
from shapely.geometry import Polygon

F1, F2, CORE, NA = 10.0, 20.0, 0.2, 0.22
HALF_CONE = math.degrees(math.atan(F1 * math.tan(math.asin(NA)) / F2))  # ~6.4 deg


def head(origin_x, tilt_deg, nose_r, tube_r, nose_len, f2=F2, tube_len=40):
    """Head polygon and beam-cone polygon. tilt_deg > 0 leans right, < 0 left.
    nose_len = length of the slim nose before it widens to the tube."""
    t = math.radians(tilt_deg)
    u = np.array([math.sin(t), math.cos(t)])      # along axis, away from kernel
    p = np.array([math.cos(t), -math.sin(t)])     # across axis
    o = np.array([origin_x, 0.0])
    pt = lambda s, r: tuple(o + s * u + r * p)
    s0 = f2 - 4
    s1 = s0 + nose_len
    s2 = s1 + (tube_r - nose_r) / math.tan(math.radians(35))
    s3 = s2 + tube_len
    body = Polygon([pt(s0, -nose_r), pt(s0, nose_r), pt(s1, nose_r), pt(s2, tube_r),
                    pt(s3, tube_r), pt(s3, -tube_r), pt(s2, -tube_r), pt(s1, -nose_r)])
    rb = f2 * math.tan(math.radians(HALF_CONE))
    cone = Polygon([pt(0, -CORE * f2 / F1 / 2), pt(0, CORE * f2 / F1 / 2), pt(f2, rb), pt(f2, -rb)])
    lowest = min(y for _, y in body.exterior.coords)
    return body, cone, lowest


def run(alpha, theta, rho, nose_r, tube_r, nose_len):
    cb, cc, clow = head(0.0, -alpha, nose_r, tube_r, nose_len)
    ib, ic, ilow = head(rho, theta, nose_r, tube_r, nose_len)
    gap = cb.distance(ib)                       # body to body
    beam = min(cb.distance(ic), ib.distance(cc))  # one head to the other's light cone
    return gap, beam, min(clow, ilow)


HEADS = {  # name: (nose radius, tube radius, slim nose length)
    "cone nose 8->16 (current)": (4.0, 8.0, 0.0),
    "slim nose 8 x 30, tube 16": (4.0, 8.0, 30.0),
    "slim nose 10 x 30, tube 16": (5.0, 8.0, 30.0),
    # BHGC03-102 (specs 2026-11-25): f1 = 10 mm, aperture >= 5 mm, 3/8-24UNF barrel
    # (dia ~9.5 mm), hex 15 short section -> printed tube can be dia 13 (thread mount)
    "slim nose 8 x 30, tube 13 (BHGC03-102)": (4.0, 6.5, 30.0),
}
LAYOUTS = [(15, 15), (20, 20), (25, 25), (30, 30), (10, 30), (15, 30), (0, 30), (0, 35), (10, 25)]

if __name__ == "__main__":
    print(f"half cone {HALF_CONE:.1f} deg, spot {CORE*F2/F1:.2f} mm, f2 {F2:.0f} mm")
    for name, (nr, tr, nl) in HEADS.items():
        print(f"\n{name}")
        print(" coll  beam | gap rho=0.5  gap rho=2.0 | beam gap | head height | rho err/mm | spot stretch")
        for a, th in LAYOUTS:
            g1, b1, low = run(a, th, 0.5, nr, tr, nl)
            g2, _, _ = run(a, th, 2.0, nr, tr, nl)
            sens = math.tan(math.radians(a)) + math.tan(math.radians(th))
            stretch = 1 / math.cos(math.radians(max(a, th)))
            print(f"  {a:>3}  {th:>4} | {g1:11.1f}  {g2:11.1f} | {b1:8.1f} | {low:11.1f} |"
                  f" {sens:10.2f} | {stretch:6.2f}")

    if "--plot" in sys.argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Polygon as MP, Ellipse
        a, th, rho = 10, 30, 1.0
        nr, tr, nl = HEADS["slim nose 8 x 30, tube 16"]
        cb, cc, _ = head(0.0, -a, nr, tr, nl)
        ib, ic, _ = head(rho, th, nr, tr, nl)
        fig, (ax, az) = plt.subplots(1, 2, figsize=(14, 8.5), constrained_layout=True, gridspec_kw={"width_ratios": [1.5, 1]})
        for A in (ax, az):
            A.add_patch(Ellipse((0.5, -1.0), 6.5, 2.0, fc="#c9b8d8", ec="#5b4a6b", lw=1))
            A.add_patch(MP(list(ic.exterior.coords), fc="#f2c14e", ec="none", alpha=0.7))
            A.add_patch(MP(list(cc.exterior.coords), fc="#6aa9d8", ec="none", alpha=0.6))
            A.add_patch(MP(list(ib.exterior.coords), fc="#444444", ec="black", alpha=0.85))
            A.add_patch(MP(list(cb.exterior.coords), fc="#888888", ec="black", alpha=0.85))
            A.set_aspect("equal"); A.grid(alpha=0.25); A.set_xlabel("along rho (mm)")
        ax.axvline(0, color="grey", lw=0.6, ls=":")
        ax.set_xlim(-60, 54); ax.set_ylim(-4, 88); ax.set_ylabel("z (mm)")
        ax.set_title(f"Two lens heads, to scale: collector {a} deg, beam {th} deg, rho = {rho} mm")
        ax.annotate("collector head (to spectrometers)\ntube dia 16 holds the SMA\ncollimator, f1 = 10", (-19, 70), (-59, 58),
                    arrowprops=dict(arrowstyle="->"), fontsize=9)
        ax.annotate("illuminator head\n(from halogen lamp),\nsame parts", (27, 48), (30, 22),
                    arrowprops=dict(arrowstyle="->"), fontsize=9)
        ax.annotate("slim nose, dia 8,\nfocusing lens f2 = 20 inside", (9.5, 19), (18, 6),
                    arrowprops=dict(arrowstyle="->"), fontsize=9)
        g, _, _ = run(a, th, rho, nr, tr, nl)
        ax.text(-59, 4, f"smallest gap between heads: {g:.1f} mm", fontsize=9)
        az.set_xlim(-4.5, 5.5); az.set_ylim(-2.5, 6)
        az.set_title("Close-up at the kernel")
        az.annotate("", (rho, -0.35), (0, -0.35), arrowprops=dict(arrowstyle="<->"))
        az.text(rho / 2, -0.75, "rho", ha="center", fontsize=10)
        az.text(-4.2, 4.6, "collector view\n0.4 mm, +/-6.4 deg", color="#2b6c9c", fontsize=9)
        az.text(2.6, 2.0, "light spot\n0.4 mm", color="#8a6a00", fontsize=9)
        az.text(0.5, -1.7, "kernel", ha="center", fontsize=9)
        fig.savefig(sys.argv[sys.argv.index("--plot") + 1], dpi=130)
