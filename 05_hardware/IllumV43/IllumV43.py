# Fusion 360 script - ILLUMINATOR v4.3 (measured collimator: thread 5, hex 3.5; no access slots), 2026-12-08
# Fixes from the 2026-12-07 review of v3:
#  1  Lamp chamber now OPEN at +Z with a removable END PLATE (P4) that carries the socket clamp:
#     bulb + socket + clamp slide out as one cartridge (bulb change, alignment).
#  2  Condenser retained by a boss ring on the chamber front wall (no free play).
#  3  Pinhole disc stays on the SMA end; collimator is focus-adjustable (collar screw slides/turns),
#     so access slots for the collar screw and the cap screw are added (+/-2.5 mm travel).
#  4  Second collimator set screw at the thread bore (same side as the hex screw -> no tilt).
#  5  Chamber extended 3 mm on -Z (bulb tip 8 mm from wall); rear wall 4 mm (hanger screws).
#  6  No fan: passive cooling. Inlet slots on -Y with internal light baffle, outlet slots on +Y
#     under an external light-trap hood (exits at the Z ends).
#  7  Nose D9 (wall 1.45 mm), lens recessed 0.5 mm. Clearance rechecked: body gap 4.1 mm,
#     beam gap 5.2 mm at rho 0.25 (collector 10 deg opposite, nose 20).
#  8  30-deg hanger is a separate bolt-on part (P6, rig only); bench stand P7 for tests.
# ESTIMATED dimensions (no caliper yet): collimator thread 7 / hex 7 / collar D12x4 / neck D8x2 /
# SMA 6.35x6; lens edge 1.83; condenser D12.5 H3.6; bulb glass D8x22; socket D11x15.
# v4.2: socket D8 x 15 and bulb D8 x 30 (8 mm pins) from the listings; clamp bore D8.2; P8 sleeve dropped.
# v4.1 fixes (full mistake check 2026-12-07):
#  A  optics body split into P1 (nose + collimator hub, open D18 rear) and P9 (condenser tube):
#     in v4 the collimator (17.3 mm hex corners) and cap (D14) could not pass the D11 baffle /
#     D12.6 condenser seat. P9 spigot plugs into P1 and is held by 2 radial M3x6.
#  B  pinhole cap split into P2 body (D8.2 x 1.0 recess open to the rear) + P10 retainer
#     (D8.0 x 0.95 spigot, D3 hole, 2 x M2x5): in v4 the disc pocket was trapped.
#
# Shows three copies: ASSEMBLED (Y=0), HALF-SECTION (Y-80, +Z half removed), EXPLODED (Y+90).
# Every part has its own colour. Local frame: optical axis X, spot X=0, lamp at +X, mm.
# Run: Shift+S -> + -> Script from device -> IllumV4Bench -> Run.

import adsk.core
import adsk.fusion
import traceback
import math
import os

MM = 0.1
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
AUDIT = os.path.join(HW, 'illum_v43_audit_2026-12-08.txt')
STL_DIR = os.path.join(HW, 'illum_v43_stl_2026-12-08')

COLORS = {  # r, g, b
    'P1': (30, 90, 200),    # optics body - blue
    'P2': (240, 140, 20),   # pinhole cap - orange
    'P3': (200, 40, 40),    # lamp chamber - red
    'P4': (235, 200, 30),   # end plate - yellow
    'P5': (40, 170, 70),    # socket clamp - green
    'P6': (130, 60, 180),   # hanger - purple
    'P7': (150, 150, 150),  # bench stand - grey
    'P8': (30, 190, 200),   # socket sleeve - cyan
    'P9': (20, 40, 120),    # condenser tube - navy
    'P10': (255, 105, 180), # pinhole retainer - pink
    'R_Collimator': (25, 25, 25),
    'R_Pinhole': (200, 200, 210),
    'R_Socket': (245, 245, 235),
    'R_Screw': (110, 110, 120),
    'R_Kernel': (230, 210, 160),
}


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.DirectDesignType
        root = design.rootComponent
        tbm = adsk.fusion.TemporaryBRepManager.get()
        UNION = adsk.fusion.BooleanTypes.UnionBooleanType
        CUT = adsk.fusion.BooleanTypes.DifferenceBooleanType
        INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

        def P(x, y=0.0, z=0.0):
            return adsk.core.Point3D.create(x * MM, y * MM, z * MM)

        def Vec(x, y, z):
            return adsk.core.Vector3D.create(x, y, z)

        def cyl(p1, p2, r1, r2=None):
            r2 = r1 if r2 is None else r2
            return tbm.createCylinderOrCone(P(*p1), r1 * MM, P(*p2), r2 * MM)

        def cx(x1, x2, r, y=0.0, z=0.0, r2=None):
            return cyl((x1, y, z), (x2, y, z), r, r2)

        def cy(x, z, y1, y2, r):
            return cyl((x, y1, z), (x, y2, z), r)

        def cz(x, y, z1, z2, r):
            return cyl((x, y, z1), (x, y, z2), r)

        def box(x1, x2, y1, y2, z1, z2):
            obb = adsk.core.OrientedBoundingBox3D.create(
                P((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2), Vec(1, 0, 0), Vec(0, 1, 0),
                abs(x2 - x1) * MM, abs(y2 - y1) * MM, abs(z2 - z1) * MM)
            return tbm.createBox(obb)

        def rbox_x(xc, yc, zc, L, w, h, ang):
            a = math.radians(ang)
            obb = adsk.core.OrientedBoundingBox3D.create(
                P(xc, yc, zc), Vec(1, 0, 0), Vec(0, math.cos(a), math.sin(a)), L * MM, w * MM, h * MM)
            return tbm.createBox(obb)

        def hex_x(x1, x2, af):
            res = None
            for a in (0, 60, 120):
                b = rbox_x((x1 + x2) / 2, 0, 0, abs(x2 - x1), af, af * 3, a)
                if res is None:
                    res = b
                else:
                    tbm.booleanOperation(res, b, INTER)
            return res

        def U(t, *tools):
            for x in tools:
                tbm.booleanOperation(t, x, UNION)
            return t

        def C(t, *tools):
            for x in tools:
                tbm.booleanOperation(t, x, CUT)
            return t

        def radial_slot(xc, half_len, r, ang_deg, r_out=14.0):
            # slot through a tube wall along local direction at angle (0 = +Y, 90 = +Z), length along X
            a = math.radians(ang_deg)
            obb = adsk.core.OrientedBoundingBox3D.create(
                P(xc, math.cos(a) * r_out / 2, math.sin(a) * r_out / 2), Vec(1, 0, 0),
                Vec(0, math.cos(a), math.sin(a)), (2 * half_len + 2 * r) * MM, r_out * MM, 2 * r * MM)
            return tbm.createBox(obb)

        def screw_x(x_head, direction, length, y, z, r=1.2, head_r=2.75, head_h=3.0):
            # M3 socket-head screw along X; head at x_head, shank toward `direction` (+1/-1)
            if direction > 0:
                s = cx(x_head - head_h, x_head, head_r, y, z)
                U(s, cx(x_head, x_head + length, r, y, z))
            else:
                s = cx(x_head, x_head + head_h, head_r, y, z)
                U(s, cx(x_head - length, x_head, r, y, z))
            return s

        def screw_z(z_head, direction, length, x, y, r=1.2, head_r=2.75, head_h=3.0):
            if direction > 0:
                s = cz(x, y, z_head - head_h, z_head, head_r)
                U(s, cz(x, y, z_head, z_head + length, r))
            else:
                s = cz(x, y, z_head, z_head + head_h, head_r)
                U(s, cz(x, y, z_head - length, z_head, r))
            return s

        parts = []   # (temp body, name, key, explode (dx,dy,dz), copies)

        def add(tb, name, key, ex=(0, 0, 0), copies='ASE'):
            parts.append((tb, name, key, ex, copies))

        # ---------------- key axial stations (mm from spot) ----------------
        NOSE0 = 17.0            # nose tip (lens recessed 0.5)
        LENS = 17.5             # lens flat face
        HUB0 = 25.5             # hub start (nose 8.5 incl. recess)
        T0 = 27.5               # collimator front thread face
        HEX0, HEX1 = T0 + 5.0, T0 + 8.5           # MEASURED: thread 5, hex 3.5 -> hex 32.5-36.0
        COL0, COL1 = HEX1, HEX1 + 7.0             # collar with 3 lock screws (est.) 36.0-43.0
        SMA0, PIN = COL1 + 2.0, COL1 + 10.5       # neck 2, sliding SMA barrel 8.5 (est.); pinhole 53.5 nominal
        HUB1 = HUB0 + 22.0                        # 47.5
        COND_C = PIN + 21.0                       # 74.5
        STEP = COND_C + 0.2                       # 74.7 condenser edge seat
        FL1 = STEP + 7.0                          # 81.7 flange rear face
        FIL = COND_C + 19.0                       # 93.5 filament
        X0, X1 = FL1, FIL + 14.0                  # chamber 81.7-107.5
        ZA, ZB = -18.0, 36.0                      # chamber Z extent (open at ZB)
        RW = 4.0                                  # rear wall thickness

        # ======================= P1 OPTICS HEAD (nose + collimator hub) =======================
        JOINT = 64.0            # P1 / P9 joint; P9 spigot enters P1 bore from 60 to 64
        p1 = cx(NOSE0, HUB0, 4.5)
        U(p1, cx(HUB0, HUB1, 11.0), cx(HUB1, JOINT, 12.0))
        C(p1,
          cx(NOSE0 - 0.1, 19.35, 3.05),            # lens seat D6.1 (lens 17.5-19.33, recessed 0.5)
          cx(19.3, T0 + 0.1, 2.8),                 # beam bore D5.6
          cx(T0, HEX0, 4.875),                     # 3/8-24 slip bore D9.75
          hex_x(HEX0, HEX0 + 4.0, 15.25),          # hex pocket 15.25 AF x 4.0 (hex 3.5)
          cx(HEX0 + 3.9, JOINT + 0.1, 9.0),        # D18 open to the rear: collimator + cap go in here
          cy(T0 + 2.5, 0.0, 0.0, 12.0, 1.25),      # M3 set screw #1 (thread bore, mid of 5 mm thread)
          cy(HEX0 + 1.75, 0.0, 0.0, 12.0, 1.25),   # M3 set screw #2 (centre of 3.5 mm hex flat), same side
          # v4.3: no access slots - focus is set on the bench BEFORE the collimator goes in (fewer light leaks)
          cz(62.0, 0.0, 8.9, 12.1, 1.7), cz(62.0, 0.0, -12.1, -8.9, 1.7))   # joint screws M3 clearance
        add(p1, 'P1_OpticsHead (nose + collimator hub)', 'P1')

        # ======================= P9 CONDENSER TUBE (bolts to chamber, plugs into P1) =======================
        p9 = cx(JOINT, FL1, 12.0)
        U(p9, cx(60.0, JOINT + 0.01, 8.9), box(FL1 - 3.0, FL1, -15.0, 15.0, -15.0, 15.0))
        C(p9, cx(59.9, PIN + 13.9, 6.0),           # D12 light path in spigot
          cx(PIN + 13.9, STEP + 0.1, 5.5),         # D11 baffle
          cx(STEP, FL1 + 0.1, 6.3),                # condenser seat D12.6 (loaded from rear)
          cz(62.0, 0.0, 5.9, 9.0, 1.25), cz(62.0, 0.0, -9.0, -5.9, 1.25))   # joint screws M3 tap
        for (fy, fz) in ((12, 12), (12, -12), (-12, 12), (-12, -12)):
            C(p9, cx(FL1 - 3.1, FL1 + 0.1, 1.7, fy, fz))      # M3 clearance to chamber
        add(p9, 'P9_CondenserTube (spigot into P1, flange to P3)', 'P9', (70.0, 0, 0))

        # ======================= P2 PINHOLE CAP BODY + P10 RETAINER =======================
        PIN = PIN - 0.1                            # disc sits on the recess floor (53.4)
        p2 = cx(PIN - 4.0, PIN + 1.0, 7.0)          # v4.3: grips only the last 4 mm of the SMA barrel
        C(p2, cx(PIN - 4.1, PIN + 0.01, 3.25),     # slips over 1/4-36 SMA thread
          cx(PIN, PIN + 1.1, 4.1),                 # D8.2 x 1.0 recess OPEN TO THE REAR (disc drops in)
          cy(PIN - 2.0, 0.0, 0.0, 8.0, 1.25))      # M3 set screw onto SMA thread
        for zz in (5.5, -5.5):
            C(p2, cx(PIN - 3.5, PIN + 1.1, 0.8, 0.0, zz))      # M2 tap for retainer
        add(p2, 'P2_PinholeCapBody (slides on SMA end)', 'P2', (60.3, 0, 0))
        p10 = cx(PIN + 1.0, PIN + 2.5, 7.0)
        U(p10, cx(PIN + 0.05, PIN + 1.01, 4.0))     # D8.0 x 0.95 spigot presses the disc (faces stay ~0.05 apart)
        C(p10, cx(PIN, PIN + 2.6, 1.5))             # D3 light hole
        for zz in (5.5, -5.5):
            C(p10, cx(PIN + 0.9, PIN + 2.6, 1.1, 0.0, zz))     # M2 clearance
        add(p10, 'P10_PinholeRetainer (2 x M2x5)', 'P10', (66.5, 0, 0))
        for zz in (5.5, -5.5):
            s2 = cx(PIN + 2.5, PIN + 3.8, 1.9, 0.0, zz)
            U(s2, cx(PIN - 2.5, PIN + 2.5, 0.75, 0.0, zz))
            add(s2, 'R_Screw M2x5 retainer', 'R_Screw', (66.5, 0, 0))

        # ======================= P3 LAMP CHAMBER =======================
        p3 = box(X0, X1, -15.0, 15.0, ZA, ZB)
        C(p3, box(X0 + 2.0, X1 - RW, -13.0, 13.0, ZA + 2.0, ZB + 0.1),   # hollow, OPEN at +Z
          cx(X0 - 0.1, X0 + 2.1, 5.25))                                 # D10.5 light entry (inside boss)
        U(p3, cx(STEP + 1.8, X0 + 0.01, 6.2), box(X0, X0 + 2.0, -15.0, 15.0, ZA, ZB))
        C(p3, cx(STEP + 1.7, X0 + 2.1, 5.25))                          # boss bore D10.5
        for (fy, fz) in ((12, 12), (12, -12), (-12, 12), (-12, -12)):
            C(p3, cx(X0 - 0.1, X0 + 8.0, 1.25, fy, fz))               # M3 tap, front wall
        # corner columns for end-plate screws (Z 20-36)
        cols = ((X0 + 2.0, X0 + 6.0, 9.0, 13.0), (X0 + 2.0, X0 + 6.0, -13.0, -9.0),
                (X1 - RW - 4.0, X1 - RW, 9.0, 13.0), (X1 - RW - 4.0, X1 - RW, -13.0, -9.0))
        for (a, b, c, d) in cols:
            U(p3, box(a, b, c, d, 20.0, ZB))
            C(p3, cz((a + b) / 2, (c + d) / 2, ZB - 10.0, ZB + 0.1, 1.25))
        # inlet vents -Y with internal baffle
        for vz in (-10.0, -4.0, 2.0, 8.0, 14.0, 20.0, 26.0):
            C(p3, box(FIL - 5.5, FIL + 5.5, -15.1, -12.9, vz - 1.25, vz + 1.25))
        U(p3, box(FIL - 7.5, FIL + 7.5, -10.5, -9.5, ZA + 2.0, 30.0))
        # outlet vents +Y under an external light-trap hood (open at both Z ends)
        for vz in (-10.0, -4.0, 2.0, 8.0, 14.0, 20.0, 26.0):
            C(p3, box(FIL - 5.5, FIL + 5.5, 12.9, 15.1, vz - 1.25, vz + 1.25))
        hood = box(FIL - 8.0, FIL + 8.0, 15.0, 20.0, -14.0, 31.0)
        C(hood, box(FIL - 6.5, FIL + 6.5, 14.9, 18.5, -14.1, 31.1))
        U(p3, hood)
        # tapped holes in the 4 mm rear wall for the hanger (P6)
        HANG = ((10.0, 0.0), (-10.0, 0.0), (10.0, 24.0), (-10.0, 24.0))
        for (hy, hz) in HANG:
            C(p3, cx(X1 - RW - 0.1, X1 + 0.1, 1.25, hy, hz))
        add(p3, 'P3_LampChamber (open end, vents + light traps)', 'P3', (98.5, 0, 0))

        # ======================= P4 END PLATE =======================
        p4 = box(X0, X1, -15.0, 15.0, ZB, ZB + 3.0)
        for (a, b, c, d) in cols:
            C(p4, cz((a + b) / 2, (c + d) / 2, ZB - 0.1, ZB + 3.1, 1.7))
        CL = ((FIL - 6.0, 5.0), (FIL + 6.0, -5.0))           # clamp screw positions
        for (sx, sy) in CL:
            C(p4, box(sx - 3.7, sx + 3.7, sy - 2.95, sy + 2.95, ZB - 0.1, ZB + 3.1))  # +/-2 X, +/-1.25 Y
        C(p4, cz(FIL + 2.0, 10.0, ZB - 0.1, ZB + 3.1, 2.5))  # lamp-wire grommet hole
        add(p4, 'P4_EndPlate (carries socket clamp, removable)', 'P4', (98.5, 0, 30.0))

        # ======================= P5 SOCKET CLAMP =======================
        p5 = box(FIL - 8.5, FIL + 8.5, -7.5, 7.5, 21.0, 29.0)
        C(p5, cz(FIL, 0.0, 20.9, 29.1, 4.1))          # D8.2 bore: ceramic G4 socket is D8 x 15
        for (sx, sy) in CL:
            C(p5, cz(sx, sy, 23.0, 29.1, 1.25))                     # M3 tap (spring = Z adjust)
        C(p5, cx(FIL + 3.0, FIL + 8.6, 1.25, 0.0, 25.0))            # M3 set screw on socket
        add(p5, 'P5_SocketClamp (3-axis adjust)', 'P5', (98.5, 0, 48.0))

        # ======================= P6 HANGER (rig only) =======================
        S30, C30 = 0.5, math.sqrt(3) / 2
        Mi = adsk.core.Matrix3D.create()
        Mi.setWithCoordinateSystem(P(0), Vec(S30, C30, 0), Vec(-C30, S30, 0), Vec(0, 0, 1))
        Mi_inv = Mi.copy()
        Mi_inv.invert()
        y_top = C30 * X1 + S30 * 20.0
        y_low = C30 * X1 - S30 * 15.0
        PY0 = y_top + 3.0
        PY1 = PY0 + 5.0
        xr = S30 * X1
        zc = (ZA + ZB) / 2
        wedge = box(xr - 18.0, xr + 18.0, y_low - 2.0, PY0 + 0.01, ZA, ZB)
        half = box(X1, X1 + 300, -300, 300, -300, 300)
        tbm.transform(half, Mi)
        tbm.booleanOperation(wedge, half, INTER)
        plate = box(xr - 25.0, xr + 25.0, PY0, PY1, zc - 30.5, zc + 30.5)
        for (hx, hz) in ((-15, -15), (-15, 15), (15, -15), (15, 15)):
            C(plate, cy(xr + hx, zc + hz, PY0 - 0.1, PY1 + 0.1, 1.7))
        U(wedge, plate)
        tbm.transform(wedge, Mi_inv)
        for (hy, hz) in HANG:
            C(wedge, cx(X1 - 0.1, X1 + 80.0, 1.7, hy, hz), cx(X1 + 8.0, X1 + 80.0, 3.2, hy, hz))
        add(wedge, 'P6_Hanger 30deg (rig only, bolts to rear wall)', 'P6', (128.5, 0, 0), 'E')

        # ======================= P7 BENCH STAND =======================
        p7 = box(20.0, 110.0, -24.0, -20.0, -20.0, 20.0)
        U(p7, box(30.0, 44.0, -20.0, -6.0, -10.0, 10.0), box(55.0, 74.0, -20.0, -6.0, -10.0, 10.0),
          box(X0 + 0.5, X0 + 3.0, -20.0, -15.0, -18.0, 18.0), box(X1 - 3.0, X1 - 0.5, -20.0, -15.0, -18.0, 18.0))
        C(p7, cx(29.9, 44.1, 11.1), cx(54.9, 74.1, 12.1))
        for sx in (37.0, 64.5):
            C(p7, box(sx - 2.0, sx + 2.0, -19.0, -16.5, -10.1, 10.1))   # zip-tie tunnels through cradles
        add(p7, 'P7_BenchStand (cradles + air gap under inlet vents)', 'P7', (0, 0, 0), 'AS')

        # ======================= REFERENCE PARTS =======================
        lens = cx(LENS, 19.33, 3.0)
        sp = tbm.createSphere(P(19.80 - 9.82), 9.82 * MM)
        tbm.booleanOperation(sp, cx(19.33, 19.9, 3.0), INTER)
        U(lens, sp)
        add(lens, 'R_Lens K9 D6 f19', 'R_Lens', (-12.0, 0, 0))
        col = cx(T0, HEX0, 4.765)
        U(col, hex_x(HEX0, HEX1, 15.0), cx(COL0, COL1, 6.0), cx(COL1, SMA0, 4.0), cx(SMA0, PIN, 3.175))
        for ang in (0.0, 120.0, 240.0):                              # 3 collar lock screws (positions est.)
            a = math.radians(ang)
            C(col, cyl(((COL0 + COL1) / 2, 4.0 * math.cos(a), 4.0 * math.sin(a)), ((COL0 + COL1) / 2, 6.1 * math.cos(a), 6.1 * math.sin(a)), 1.0))
        add(col, 'R_Collimator BHGC03-102 (dims estimated)', 'R_Collimator', (47.5, 0, 0))
        add(cx(PIN, PIN + 0.05, 4.0), 'R_PinholeDisc D8 0.2', 'R_Pinhole', (63.6, 0, 0))
        cond = cx(STEP, STEP + 1.6, 6.25)
        U(cond, cx(STEP - 1.8, STEP, 3.0, 0, 0, 5.4))
        add(cond, 'R_Condenser D12.5 H3.6 F10 (flat side to bulb)', 'R_Condenser', (87.0, 0, 0))
        bulb = cz(FIL, 0.0, -9.0, 13.0, 4.0)       # glass D8 x 22 (filament ~13 mm above socket face, est.)
        U(bulb, cyl((FIL - 2, 0, 13), (FIL - 2, 0, 21), 0.4), cyl((FIL + 2, 0, 13), (FIL + 2, 0, 21), 0.4))
        add(bulb, 'R_Bulb G4 12V10W (sideways)', 'R_Bulb', (98.5, 0, 48.0))
        sock = cz(FIL, 0.0, 13.0, 28.0, 4.0)
        C(sock, cyl((FIL - 2, 0, 12.9), (FIL - 2, 0, 21.1), 0.45), cyl((FIL + 2, 0, 12.9), (FIL + 2, 0, 21.1), 0.45))
        add(sock, 'R_Socket G4 ceramic D8x15 (listing)', 'R_Socket', (98.5, 0, 48.0))
        # screws
        for (fy, fz) in ((12, 12), (12, -12), (-12, 12), (-12, -12)):
            add(screw_x(FL1 - 3.0, +1, 8.0, fy, fz), 'R_Screw M3x8 flange->chamber', 'R_Screw', (70.0, 0, 0))
        add(screw_z(12.0, -1, 6.0, 62.0, 0.0), 'R_Screw M3x6 joint P9->P1', 'R_Screw')
        add(screw_z(-12.0, +1, 6.0, 62.0, 0.0), 'R_Screw M3x6 joint P9->P1', 'R_Screw')
        for (a, b, c, d) in cols:
            add(screw_z(ZB + 3.0, -1, 8.0, (a + b) / 2, (c + d) / 2), 'R_Screw M3x8 endplate->column', 'R_Screw', (98.5, 0, 40.0))
        for (sx, sy) in CL:
            add(screw_z(ZB + 3.0, -1, 14.0, sx, sy), 'R_Screw M3x14 endplate->clamp (+spring)', 'R_Screw', (98.5, 0, 58.0))
        for (hy, hz) in HANG:
            add(screw_x(X1 + 8.0, -1, 12.0, hy, hz), 'R_Screw M3x12 hanger->rear wall', 'R_Screw', (143.5, 0, 0), 'E')
        add(cx(0.3, LENS - 0.1, 0.2, 0, 0, 2.7), 'R_Beam to spot', 'R_Beam', (0, 0, 0), 'AS')
        add(cyl((-6, 0, -4), (6, 0, -4), 0.05) if False else box(-1.5, 0.0, -4.0, 4.0, -4.0, 4.0),
            'R_Card / kernel plane at spot (X=0)', 'R_Kernel', (0, 0, 0), 'AS')

        # ======================= BUILD COPIES =======================
        def shifted(tb, dx, dy, dz):
            c = tbm.copy(tb)
            m = adsk.core.Matrix3D.create()
            m.translation = adsk.core.Vector3D.create(dx * MM, dy * MM, dz * MM)
            tbm.transform(c, m)
            return c

        made = []   # (body, key, copy)
        # STL export first (assembled print parts in local frame)
        stl_ok, msgs = 0, []
        for tb, name, key, ex, copies in parts:
            if 'A' in copies:
                b = root.bRepBodies.add(tbm.copy(tb))
                b.name = name
                made.append((b, key, 'A'))
        try:
            os.makedirs(STL_DIR, exist_ok=True)
            em = design.exportManager
            for b, key, cp in made:
                if key.startswith('P'):
                    opt = em.createSTLExportOptions(b, os.path.join(STL_DIR, b.name.split(' ')[0] + '.stl'))
                    opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                    em.execute(opt)
                    stl_ok += 1
            for tb, name, key, ex, copies in parts:   # P6, P8 are not in the assembled copy
                if key in ('P6', 'P8'):
                    tmp = root.bRepBodies.add(tbm.copy(tb))
                    tmp.name = name
                    opt = em.createSTLExportOptions(tmp, os.path.join(STL_DIR, name.split(' ')[0] + '.stl'))
                    opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                    em.execute(opt)
                    stl_ok += 1
                    tmp.deleteMe()
        except Exception:
            msgs.append('STL export: ' + traceback.format_exc())
        for tb, name, key, ex, copies in parts:
            if 'S' in copies:
                sec = tbm.copy(tb)
                tbm.booleanOperation(sec, box(-60, 500, -400, 400, 0.0, 400), CUT)
                try:
                    if sec.volume > 1e-9:
                        b = root.bRepBodies.add(shifted(sec, 0, -80, 0))
                        b.name = 'SEC_' + name
                        made.append((b, key, 'S'))
                except Exception:
                    pass
            if 'E' in copies:
                b = root.bRepBodies.add(shifted(tb, ex[0], 90 + ex[1], ex[2]))
                b.name = 'EXP_' + name
                made.append((b, key, 'E'))

        # ======================= COLOURS =======================
        try:
            lib = app.materialLibraries.itemByName('Fusion Appearance Library') or \
                app.materialLibraries.itemByName('Fusion 360 Appearance Library')
            base = None
            for n in ('Plastic - Matte (White)', 'Plastic - Glossy (White)', 'Paint - Enamel Glossy (White)',
                      'Plastic - Matte (Black)'):
                try:
                    base = lib.appearances.itemByName(n)
                except Exception:
                    base = None
                if base:
                    break
            glass = None
            if glass:
                glass = design.appearances.itemByName('Glass - Clear') or design.appearances.addByCopy(glass, 'Glass - Clear')
            cache = {}

            def colour(key):
                if key in cache:
                    return cache[key]
                rgb = COLORS.get(key)
                if rgb is None or base is None:
                    return None
                ap = design.appearances.addByCopy(base, 'v4_' + key)
                for i in range(ap.appearanceProperties.count):
                    prop = ap.appearanceProperties.item(i)
                    cp = adsk.core.ColorProperty.cast(prop)
                    if cp and cp.value is not None:
                        try:
                            cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
                        except Exception:
                            pass
                cache[key] = ap
                return ap
            for b, key, cp in made:
                if key in ('R_Lens', 'R_Condenser', 'R_Bulb', 'R_Beam'):
                    if glass:
                        b.appearance = glass
                    continue
                a = colour(key)
                if a:
                    b.appearance = a
        except Exception:
            msgs.append('colour: ' + traceback.format_exc())

        # ======================= AUDIT =======================
        lines = ['Illuminator v4.3 bench audit 2026-12-07 (local: axis X, spot X=0; ASSEMBLED Y=0, SECTION Y-80, EXPLODED Y+90)',
                 'Stations: nose tip {:.1f}, lens flat {:.1f}, hub {:.1f}-{:.1f}, collimator {:.1f}-{:.1f} (collar 36-43), pinhole {:.1f}, condenser centre {:.1f}, filament {:.1f}, chamber {:.1f}-{:.1f}'.format(
                     NOSE0, LENS, HUB0, HUB1, T0, PIN, PIN, COND_C, FIL, X0, X1), '']
        for b, key, cp in made:
            if cp != 'A':
                continue
            bb = b.boundingBox
            lines.append('{} | x {:.1f}..{:.1f} | y {:.1f}..{:.1f} | z {:.1f}..{:.1f} | vol {:.0f} mm3'.format(
                b.name, bb.minPoint.x / MM, bb.maxPoint.x / MM, bb.minPoint.y / MM, bb.maxPoint.y / MM,
                bb.minPoint.z / MM, bb.maxPoint.z / MM, b.volume * 1000.0))
        lines += ['', 'INTERFERENCE in the assembled copy (> 0.5 mm3):']
        asm = [b for b, key, cp in made if cp == 'A']
        n = 0
        for i in range(len(asm)):
            for j in range(i + 1, len(asm)):
                if not asm[i].boundingBox.intersects(asm[j].boundingBox):
                    continue
                try:
                    a = tbm.copy(asm[i])
                    ok = tbm.booleanOperation(a, tbm.copy(asm[j]), INTER)
                    v = a.volume * 1000.0 if ok else 0.0
                except Exception:
                    v = 0.0
                if v > 0.5:
                    n += 1
                    lines.append('  {:.1f} mm3 : {} <-> {}'.format(v, asm[i].name, asm[j].name))
        if n == 0:
            lines.append('  none')
        lines += msgs
        with open(AUDIT, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        app.activeViewport.fit()
        ui.messageBox('Illuminator v4.3 built: {} bodies, {} STL, {} interference pairs.'.format(len(made), stl_ok, n))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
