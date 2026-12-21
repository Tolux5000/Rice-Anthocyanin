# Clearance between the focused-spot lens head and the collector needle.
# Needs: pip install numpy shapely
# 2D side view (y-z plane). Origin = kernel surface point. Collector tilted alpha
# to the left, beam axis theta to the right. Head = cone nose + tube.
import numpy as np, math
from shapely.geometry import Polygon, LineString

def run(f2, alpha, theta, nose_r0, tube_r, L_needle=35, R_needle=0.5, R_handle=3.175):
    a, th = math.radians(alpha), math.radians(theta)
    cu = np.array([-math.sin(a), math.cos(a)])
    bu = np.array([math.sin(th), math.cos(th)])
    bp = np.array([math.cos(th), -math.sin(th)])
    pt = lambda s, r: tuple(s * bu + r * bp)
    s0 = f2 - 4
    s1 = s0 + (tube_r - nose_r0) / math.tan(math.radians(35))
    s2 = s1 + 40
    head = Polygon([pt(s0,-nose_r0), pt(s0,nose_r0), pt(s1,tube_r),
                    pt(s2,tube_r), pt(s2,-tube_r), pt(s1,-tube_r)])
    needle = LineString([(0,0), tuple(L_needle*cu)]).buffer(R_needle)
    handle = LineString([tuple(L_needle*cu), tuple((L_needle+40)*cu)]).buffer(R_handle)
    return head.distance(needle), head.distance(handle)

if __name__ == "__main__":
    for f2, nr in [(20, 4), (15, 3.5)]:
        for alpha, theta in [(10, 20), (0, 25), (0, 30)]:
            for tr in (8, 10):
                n, h = run(f2, alpha, theta, nr, tr)
                print(f"f2={f2} collector={alpha} beam={theta} head_r={tr}: "
                      f"needle gap {n:.1f} mm, handle gap {h:.1f} mm")
