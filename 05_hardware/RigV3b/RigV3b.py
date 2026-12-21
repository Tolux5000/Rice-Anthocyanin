# Fusion 360 script - COMPLETE PORTABLE RIG v3 (2026-12-02)
#
# Whole spatially-resolved reflectance rig, rebuilt around:
#  * Illuminator v3: 10 W G4 halogen mounted SIDEWAYS (bulb axis across the optical axis),
#    glass aspheric condenser D12.5 F10 imaging the filament onto the 0.2 mm pinhole,
#    BHGC03-102 collimator, K9 D6 f19 focusing lens, SHORT 8 mm nose.  Hangs at 30 deg
#    from vertical from an X stage under the top deck (rho scan).
#  * Collector: same lens + collimator, 20 mm nose, FIXED at 10 deg on the opposite side,
#    600 um fibre leaves straight up through a light-tight grommet in the deck.
#  * Optics deck: one rigid 6 mm aluminium top plate carrying stage, illuminator and
#    collector -> heads stay aligned to each other; lift the deck off as one unit.
#  * Light-tight box: 2020 corner posts + 3 mm black panels, kernel DRAWER at the front
#    with a magnetic kinematic insert (kernel seat or white reference), rear panel with
#    DC jack + lit switch (and optional USB-C PD 12 V input), baffled lamp vents, handle.
#
# Frame (Fusion): X = along kernel = rho direction, Y = UP, Z = front(-)/back(+), mm.
# Kernel top / collection spot = origin. Illumination spot shown at rho = 1.0 mm.
# Head clearance (2D, plane of incidence, 2026-12-02): illum nose 8 / collector nose 20
#   -> body gap 4.2 mm at rho 0.25, 5.9 mm at rho 2.0; beam gap >= 5.9 mm.
#
# Run: Shift+S -> + -> "Script or add-in from device" -> RigV3 -> Run.

import adsk.core
import adsk.fusion
import traceback
import math
import os

MM = 0.1
RHO = 1.0
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
AUDIT = os.path.join(HW, 'rig_v3_audit_2026-12-02.txt')
STL_DIR = os.path.join(HW, 'rig_v3_stl_2026-12-02')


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
            # box with length along X, rotated by ang (deg) about X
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

        def sphere(c, r):
            return tbm.createSphere(P(*c), r * MM)

        def U(t, *tools):
            for x in tools:
                tbm.booleanOperation(t, x, UNION)
            return t

        def C(t, *tools):
            for x in tools:
                tbm.booleanOperation(t, x, CUT)
            return t

        def pose(tilt_deg, lean, origin_x):
            # local X (optical axis, away from spot) -> up, leaning +X (lean=+1) or -X (lean=-1)
            s, c = math.sin(math.radians(tilt_deg)), math.cos(math.radians(tilt_deg))
            m = adsk.core.Matrix3D.create()
            if lean > 0:
                m.setWithCoordinateSystem(P(origin_x), Vec(s, c, 0), Vec(-c, s, 0), Vec(0, 0, 1))
            else:
                m.setWithCoordinateSystem(P(origin_x), Vec(-s, c, 0), Vec(-c, -s, 0), Vec(0, 0, 1))
            return m

        parts = []   # (temp body, name, kind, matrix or None)

        def add(tb, name, kind, m=None):
            parts.append((tb, name, kind, m))

        # common optical front end (local frame), nose length Ln
        def front_end(Ln):
            n1 = 17.5 + Ln
            h0 = n1                 # hub start
            t0 = h0 + 2.0           # collimator front (thread) face
            b = cx(17.5, n1, 4.0)
            U(b, cx(h0, h0 + 22.0, 11.0))
            C(b, cx(17.4, 19.35, 3.05), cx(19.3, t0 + 0.1, 2.8), cx(t0, t0 + 7.0, 4.875),
              hex_x(t0 + 7.0, t0 + 14.5, 15.25),
              cy(t0 + 10.75, 0.0, 0.0, 12.0, 1.25))   # M3 set screw into hex
            return b, h0, t0

        def lens_ref():
            l = cx(17.5, 19.33, 3.0)
            sp = sphere((19.80 - 9.82, 0, 0), 9.82)
            tbm.booleanOperation(sp, cx(19.33, 19.9, 3.0), INTER)
            return U(l, sp)

        def collimator_ref(t0):
            col = cx(t0, t0 + 7.0, 4.765)
            return U(col, hex_x(t0 + 7.0, t0 + 14.0, 15.0), cx(t0 + 14.0, t0 + 17.0, 6.0),
                     cx(t0 + 17.0, t0 + 19.0, 4.0), cx(t0 + 19.0, t0 + 26.0, 3.175))

        # =========================== ILLUMINATOR v3 ===========================
        S30, C30 = math.sin(math.radians(30)), math.cos(math.radians(30))
        Mi = pose(30, +1, RHO)
        ib, ih0, it0 = front_end(8.0)        # hub 25.5-47.5, collimator 27.5-53.5
        pin = it0 + 26.0                     # pinhole plane 53.5
        tube1 = ih0 + 22.0                   # 47.5
        cond_c = pin + 21.0                  # condenser centre ~74.5
        step = cond_c + 0.2                  # lens edge rests here
        fl1 = step + 7.0                     # flange rear face 81.7
        U(ib, cx(tube1, fl1, 12.0), box(fl1 - 3.0, fl1, -15.0, 15.0, -15.0, 15.0))
        C(ib, cx(it0 + 14.4, pin + 14.0, 9.0),                      # D18: collimator + cap pass in from rear
          cx(pin + 13.9, step + 0.1, 5.5),                          # D11 baffle aperture
          cx(step, fl1 + 0.1, 6.3),                                 # condenser seat D12.6
          cy(pin - 3.0, 0.0, 0.0, 13.0, 1.75))                      # access to cap set screw
        for (fy, fz) in ((12, 12), (12, -12), (-12, 12), (-12, -12)):
            C(ib, cx(fl1 - 3.1, fl1 + 0.1, 1.7, fy, fz))
        add(ib, 'P1_Illum_OpticsBody', 'print', Mi)

        cap = cx(tube1 + 0.2, pin + 3.0, 7.0)
        C(cap, cx(tube1 + 0.1, pin, 3.25), cx(pin, pin + 0.3, 4.075), cx(pin + 0.2, pin + 3.1, 1.5),
          cy(pin - 3.0, 0.0, 0.0, 8.0, 1.25))
        add(cap, 'P2_Illum_PinholeCap', 'print', Mi)

        # lamp chamber, bulb sideways (bulb axis = local Z), filament at local X = fil
        fil = cond_c + 19.0                  # ~93.5
        X0, X1 = fl1, fil + 14.0             # 81.7 .. 107.5
        ZA, ZB = -15.0, 36.0
        lc = box(X0, X1, -15.0, 15.0, ZA, ZB)
        C(lc, box(X0 + 2, X1 - 2, -13.0, 13.0, ZA + 2, ZB - 2),
          cx(X0 - 0.1, X0 + 2.1, 6.0),                               # D12 light entry
          cy(fil - 1.0, 10.5, 12.9, 15.1, 11.5))                     # 25 mm fan opening (+Y)
        for (fy, fz) in ((12, 12), (12, -12), (-12, 12), (-12, -12)):
            C(lc, cx(X0 - 0.1, X0 + 2.1, 1.25, fy, fz))
        for (dx, dz) in ((-10, 0.5), (10, 0.5), (-10, 20.5), (10, 20.5)):
            C(lc, cy(fil - 1.0 + dx, dz, 12.9, 15.1, 1.6))
        for vz in (-8.0, -2.0, 4.0, 10.0, 16.0, 22.0, 28.0):         # inlet vents on -Y face
            C(lc, box(fil - 5.5, fil + 5.5, -15.1, -12.9, vz - 1.25, vz + 1.25))
        U(lc, box(fil - 7.5, fil + 7.5, -10.5, -9.5, ZA + 2, ZB - 2))  # internal light baffle over vents
        for sy in (6.0, -6.0):                                        # focus/centring slots, +Z wall
            C(lc, box(fil - 3.5, fil + 3.5, sy - 2.75, sy + 2.75, ZB - 2.1, ZB + 0.1))
        C(lc, cz(X1 - 6.0, 9.0, ZB - 2.1, ZB + 0.1, 2.5))             # lamp-wire exit (grommet)
        # 30 deg wedge + mount plate, built in Fusion frame then mapped to local
        y_top = C30 * X1 + S30 * 15.0
        y_low = C30 * X1 - S30 * 15.0
        PLATE_Y0 = y_top + 3.0
        PLATE_Y1 = PLATE_Y0 + 5.0
        xr = RHO + S30 * X1
        zc = (ZA + ZB) / 2
        wedge = box(xr - 16.0, xr + 16.0, y_low - 2.0, PLATE_Y0 + 0.01, ZA, ZB)
        half = box(X1 - 0.5, X1 + 300, -300, 300, -300, 300)
        tbm.transform(half, Mi)
        tbm.booleanOperation(wedge, half, INTER)
        plate = box(xr - 25.0, xr + 25.0, PLATE_Y0, PLATE_Y1, zc - 30.5, zc + 30.5)
        for (hx, hz) in ((-15, -15), (-15, 15), (15, -15), (15, 15)):
            C(plate, cy(xr + hx, zc + hz, PLATE_Y0 - 0.1, PLATE_Y1 + 0.1, 1.7))
        U(wedge, plate)
        Mi_inv = Mi.copy()
        Mi_inv.invert()
        tbm.transform(wedge, Mi_inv)
        U(lc, wedge)
        add(lc, 'P3_Illum_LampChamber+Mount', 'print', Mi)

        clamp = box(fil - 9.0, fil + 9.0, -9.0, 9.0, 21.0, 29.0)
        C(clamp, cz(fil, 0.0, 20.9, 29.1, 5.6))
        for sy in (6.0, -6.0):
            C(clamp, cz(fil, sy, 23.0, 29.1, 1.25))       # M3 tap from +Z wall slots (spring = Z adjust)
        C(clamp, cx(fil + 3.0, fil + 9.1, 1.25, 0.0, 25.0))   # set screw on socket
        add(clamp, 'P4_Illum_SocketClamp', 'print', Mi)

        add(lens_ref(), 'R_Illum_FocusLens_K9_D6_f19', 'ref', Mi)
        add(collimator_ref(it0), 'R_Illum_Collimator_BHGC03-102', 'ref', Mi)
        add(cx(pin, pin + 0.05, 4.0), 'R_Illum_PinholeDisc_0.2', 'ref', Mi)
        cond = cx(step, step + 1.6, 6.25)
        U(cond, cx(step - 1.8, step, 3.0, 0, 0, 5.4))
        add(cond, 'R_Illum_Condenser_D12.5_F10', 'ref', Mi)
        bulb = cz(fil, 0.0, -8.0, 14.0, 4.0)
        U(bulb, cz(fil, 0.0, 14.0, 16.0, 3.0), cyl((fil - 2, 0, 16), (fil - 2, 0, 24), 0.4),
          cyl((fil + 2, 0, 16), (fil + 2, 0, 24), 0.4))
        add(bulb, 'R_Illum_Bulb_G4_10W_sideways', 'ref', Mi)
        sock = cz(fil, 0.0, 16.0, 31.0, 5.5)
        C(sock, cyl((fil - 2, 0, 15.9), (fil - 2, 0, 24.1), 0.45), cyl((fil + 2, 0, 15.9), (fil + 2, 0, 24.1), 0.45))
        add(sock, 'R_Illum_G4_Socket', 'ref', Mi)
        add(box(fil - 1 - 12.5, fil - 1 + 12.5, 15.0, 25.0, -2.0, 23.0), 'R_Illum_Fan_25x25x10', 'ref', Mi)
        add(cx(0.5, 17.4, 0.25, 0, 0, 2.7), 'R_Illum_Beam', 'ref', Mi)

        # X stage, inverted under the deck
        STAGE_H = 13.0
        DECK_Y0 = PLATE_Y1 + STAGE_H
        DECK_Y1 = DECK_Y0 + 6.0
        stg = box(xr - 20.0, xr + 20.0, PLATE_Y1, DECK_Y0, zc - 20.0, zc + 20.0)
        add(stg, 'R_XStage_40x40_(XLBS40 placeholder)', 'ref')
        mic = cx(xr + 20.0, xr + 50.0, 4.0, (PLATE_Y1 + DECK_Y0) / 2, zc)
        U(mic, cx(xr + 50.0, xr + 72.0, 8.0, (PLATE_Y1 + DECK_Y0) / 2, zc))
        add(mic, 'R_XStage_Micrometer', 'ref')

        # =========================== COLLECTOR ===========================
        S10, C10 = math.sin(math.radians(10)), math.cos(math.radians(10))
        Mc = pose(10, -1, 0.0)
        cb, ch0, ct0 = front_end(20.0)      # hub 37.5-59.5, collimator 39.5-65.5
        C(cb, hex_x(ct0 + 14.4, ch0 + 22.1, 15.25))   # hex pocket open to the rear (insert collimator)
        add(cb, 'P5_Collector_Head', 'print', Mc)
        add(lens_ref(), 'R_Coll_FocusLens_K9_D6_f19', 'ref', Mc)
        add(collimator_ref(ct0), 'R_Coll_Collimator_BHGC03-102', 'ref', Mc)
        sma = cx(ct0 + 18.5, ct0 + 31.0, 4.5)
        U(sma, cx(ct0 + 31.0, ct0 + 55.0, 2.5))
        C(sma, cx(ct0 + 18.4, ct0 + 26.1, 3.25))       # nut threads over the collimator SMA end
        add(sma, 'R_Coll_SMA905_plug+boot', 'ref', Mc)
        fib_end = (DECK_Y1 + 40.0) / C10
        add(cx(ct0 + 55.0, fib_end, 1.5), 'R_Coll_Fibre_600um_to_ASD', 'ref', Mc)
        add(cx(0.5, 17.4, 0.2, 0, 0, 2.7), 'R_Coll_ViewCone', 'ref', Mc)
        # collector hanger: column from hub side up to the deck (Fusion frame)
        hub_mid = ch0 + 11.0
        hx, hy = -S10 * hub_mid, C10 * hub_mid
        hang = box(hx - 6.0, hx + 6.0, hy - 4.0, DECK_Y0, 9.0, 21.0)
        U(hang, box(hx - 14.0, hx + 14.0, DECK_Y0 - 4.0, DECK_Y0, 5.0, 25.0))
        hubcut = cx(ch0 - 1.0, ch0 + 23.0, 11.05)
        tbm.transform(hubcut, Mc)
        C(hang, hubcut)                                      # saddle that hugs the hub
        for dx in (-9.0, 9.0):
            C(hang, cy(hx + dx, 15.0, DECK_Y0 - 4.1, DECK_Y0 + 0.1, 2.2))   # M4 to deck
        add(hang, 'P6_Collector_Hanger (bond/screw to P5)', 'print')

        # =========================== KERNEL, SEAT, DRAWER ===========================
        ker = cx(-2.3, 2.3, 1.2, -1.2, 0.0)
        U(ker, sphere((-2.3, -1.2, 0), 1.2), sphere((2.3, -1.2, 0), 1.2))
        add(ker, 'R_Kernel_7x2.4 (top at Y=0)', 'ref')
        seat = box(-10.0, 10.0, -12.0, -1.9, -10.0, 10.0)
        apex = -1.2 - 1.2 * math.sqrt(2.0)
        C(seat, rbox_x(0.0, apex + 3.0 * math.sqrt(2.0), 0.0, 30.0, 6.0, 6.0, 45.0))  # 90 deg V-groove
        U(seat, box(-4.6, -3.6, -2.4, -0.6, -2.0, 2.0))      # end stop
        for mz in (-6.0, 6.0):
            C(seat, cy(0.0, mz, -12.1, -9.0, 3.1))             # D6 x3 magnets
        add(seat, 'P7_KernelSeat_Insert (V-groove + end stop)', 'print')
        kin = box(-15.0, 15.0, -16.0, -12.0, -15.0, 15.0)
        for mz in (-6.0, 6.0):
            C(kin, cy(0.0, mz, -13.1, -11.9, 3.1))
        add(kin, 'P8_Kinematic_Base (3 balls + magnets)', 'print')
        add(box(-20.0, 20.0, -30.0, -16.0, -20.0, 20.0), 'R_Z_Stage_40x40 (kernel height)', 'ref')
        wref = box(-10.0, 10.0, -30.0, -18.0, -58.0, -38.0)
        add(wref, 'R_WhiteRef_Insert (PTFE, parked)', 'ref')

        FLOOR = -46.0
        drawer = box(-34.0, 34.0, -34.0, -30.0, -65.0, 40.0)                 # tray
        U(drawer, box(-50.0, 50.0, FLOOR, -6.0, -74.0, -68.0))               # front plate
        U(drawer, box(-34.0, 34.0, -34.0, -30.0, -68.1, -64.9))              # tray-front link
        U(drawer, box(-34.0, -30.0, FLOOR + 0.5, -30.0, -65.0, 40.0),
          box(30.0, 34.0, FLOOR + 0.5, -30.0, -65.0, 40.0))                  # side runners
        add(drawer, 'P9_Drawer (tray + light-sealed front)', 'print')
        add(cz(0.0, -26.0, -86.0, -74.0, 6.0), 'R_Drawer_Knob', 'ref')
        for rx in (-41.0, 35.0):
            add(box(rx, rx + 6.0, FLOOR, -28.0, -64.0, 62.0), 'P10_Drawer_Rail', 'print')

        # =========================== ENCLOSURE ===========================
        XL, XR, ZF, ZBK = -70.0, 100.0, -65.0, 65.0
        T = 3.0
        for (px, pz) in ((XL, ZF), (XR - 20, ZF), (XL, ZBK - 20), (XR - 20, ZBK - 20)):
            add(box(px, px + 20.0, FLOOR, DECK_Y0, pz, pz + 20.0), 'S_Post_2020', 'frame')
        add(box(XL - T, XR + T, FLOOR - T, FLOOR, ZF - T, ZBK + T), 'S_Panel_Floor', 'panel')
        lp = box(XL - T, XL, FLOOR, DECK_Y0, ZF - T, ZBK + T)
        add(lp, 'S_Panel_Left', 'panel')
        rp = box(XR, XR + T, FLOOR, DECK_Y0, ZF - T, ZBK + T)
        C(rp, cx(XR - 0.1, XR + T + 0.1, 6.0, (PLATE_Y1 + DECK_Y0) / 2, zc))   # micrometer port
        add(rp, 'S_Panel_Right (micrometer port)', 'panel')
        bp = box(XL, XR, FLOOR, DECK_Y0, ZBK, ZBK + T)
        C(bp, box(20.0, 52.9, 40.0, 58.0, ZBK - 0.1, ZBK + T + 0.1))   # LN-06 DC jack + lit switch
        C(bp, box(-20.0, -11.0, 45.0, 48.5, ZBK - 0.1, ZBK + T + 0.1)) # optional USB-C PD 12 V input
        add(bp, 'S_Panel_Back (DC jack+switch, USB-C)', 'panel')
        fp = box(XL, XR, FLOOR, DECK_Y0, ZF - T, ZF)
        C(fp, box(-45.0, 45.0, -44.0, -10.0, ZF - T - 0.1, ZF + 0.1))  # drawer opening
        add(fp, 'S_Panel_Front (drawer opening)', 'panel')

        deck = box(XL - T, XR + T, DECK_Y0, DECK_Y1, ZF - T, ZBK + T)
        for (hx2, hz2) in ((-15, -15), (-15, 15), (15, -15), (15, 15)):
            C(deck, cy(xr + hx2, zc + hz2, DECK_Y0 - 0.1, DECK_Y1 + 0.1, 1.7))   # stage (placeholder)
        for dx in (-9.0, 9.0):
            C(deck, cy(hx + dx, 15.0, DECK_Y0 - 0.1, DECK_Y1 + 0.1, 2.2))       # collector hanger M4
        fx = -math.tan(math.radians(10)) * DECK_Y0
        C(deck, cy(fx - 1.0, 0.0, DECK_Y0 - 0.1, DECK_Y1 + 0.1, 6.0))            # fibre grommet D12
        for vx in (20.0, 28.0, 36.0, 44.0, 52.0, 60.0, 68.0):
            C(deck, box(vx - 1.5, vx + 1.5, DECK_Y0 - 0.1, DECK_Y1 + 0.1, 40.0, 58.0))  # lamp heat vents
        add(deck, 'S_OpticsDeck_6mm_Al (lift-off unit)', 'deck')
        vc = box(15.0, 73.0, DECK_Y1, DECK_Y1 + 12.0, 36.0, 62.0)
        C(vc, box(17.0, 71.0, DECK_Y1 - 0.1, DECK_Y1 + 10.0, 38.0, 60.0))
        C(vc, box(15.0 - 0.1, 17.1, DECK_Y1 + 2.0, DECK_Y1 + 8.0, 40.0, 58.0))   # side exit only
        add(vc, 'P11_Vent_LightTrap_Cap', 'print')
        grom = cy(fx - 1.0, 0.0, DECK_Y1, DECK_Y1 + 10.0, 6.0)
        C(grom, cy(fx - 1.0, 0.0, DECK_Y1 - 0.1, DECK_Y1 + 10.1, 3.5))
        add(grom, 'R_Fibre_Grommet (foam split)', 'ref')
        hnd = box(-45.0, -37.0, DECK_Y1, DECK_Y1 + 35.0, -45.0, -37.0)
        U(hnd, box(-45.0, -37.0, DECK_Y1, DECK_Y1 + 35.0, 37.0, 45.0),
          box(-45.0, -37.0, DECK_Y1 + 27.0, DECK_Y1 + 35.0, -45.0, 45.0))
        add(hnd, 'P12_Carry_Handle', 'print')
        for (fx2, fz2) in ((XL + 10, ZF + 10), (XR - 10, ZF + 10), (XL + 10, ZBK - 10), (XR - 10, ZBK - 10)):
            add(cy(fx2, fz2, FLOOR - T - 6.0, FLOOR - T, 6.0), 'R_Rubber_Foot', 'ref')

        # =========================== ADD / EXPORT / POSE ===========================
        stl_ok, msgs = 0, []
        added = []
        for tb, name, kind, m in parts:
            b = root.bRepBodies.add(tb)
            b.name = name
            added.append((b, name, kind, m))
        try:
            os.makedirs(STL_DIR, exist_ok=True)
            em = design.exportManager
            done = set()
            for b, name, kind, m in added:
                if kind != 'print':
                    continue
                fn = name.split(' ')[0]
                if fn in done:
                    continue
                done.add(fn)
                opt = em.createSTLExportOptions(b, os.path.join(STL_DIR, fn + '.stl'))
                opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                em.execute(opt)
                stl_ok += 1
        except Exception:
            msgs.append('STL export failed: ' + traceback.format_exc())
        final = []
        for b, name, kind, m in added:
            if m is None:
                final.append((b, kind))
                continue
            tb = tbm.copy(b)
            tbm.transform(tb, m)
            b.deleteMe()
            nb = root.bRepBodies.add(tb)
            nb.name = name
            final.append((nb, kind))

        # colours
        try:
            lib = app.materialLibraries.itemByName('Fusion Appearance Library') or \
                app.materialLibraries.itemByName('Fusion 360 Appearance Library')

            def ap(names):
                for n in names:
                    try:
                        a = lib.appearances.itemByName(n)
                        if a:
                            return design.appearances.itemByName(n) or design.appearances.addByCopy(a, n)
                    except Exception:
                        pass
                return None
            black = ap(['Plastic - Matte (Black)', 'Paint - Enamel Glossy (Black)'])
            alu = ap(['Aluminum - Satin', 'Aluminum - Brushed'])
            glass = ap(['Glass - Clear', 'Glass (Clear)'])
            smoke = ap(['Plastic - Translucent Matte (Gray)', 'Acrylic - Transparent (Gray)', 'Glass - Smoked'])
            for b, kind in final:
                n = b.name
                if kind in ('deck', 'frame') and alu:
                    b.appearance = alu
                elif kind == 'panel' and (smoke or black):
                    b.appearance = smoke or black
                elif kind == 'print' and black:
                    b.appearance = black
                elif any(k in n for k in ('Lens', 'Condenser', 'Bulb', 'Beam', 'ViewCone')) and glass:
                    b.appearance = glass
        except Exception:
            pass

        # =========================== AUDIT ===========================
        lines = ['RIG v3 audit 2026-12-02 (Fusion frame: X along kernel/rho, Y up, Z front-/back+, mm; spot at origin, rho shown = {:.1f})'.format(RHO),
                 'Illuminator mount plate top Y = {:.1f}; X-stage {:.0f} mm; deck underside Y = {:.1f}; deck top Y = {:.1f}'.format(PLATE_Y1, STAGE_H, DECK_Y0, DECK_Y1),
                 'Outer box approx X {:.0f}..{:.0f}, Y {:.0f}..{:.0f} (+handle), Z {:.0f}..{:.0f}'.format(XL - T, XR + T, FLOOR - T - 6, DECK_Y1, ZF - T - 6, ZBK + T),
                 '']
        for b, kind in final:
            bb = b.boundingBox
            lines.append('{:6s} | {} | x {:.1f}..{:.1f} | y {:.1f}..{:.1f} | z {:.1f}..{:.1f} | vol {:.0f}'.format(
                kind, b.name, bb.minPoint.x / MM, bb.maxPoint.x / MM, bb.minPoint.y / MM, bb.maxPoint.y / MM,
                bb.minPoint.z / MM, bb.maxPoint.z / MM, b.volume * 1000.0))
        # interference check (intersection volume between every pair whose boxes overlap)
        lines.append('')
        lines.append('INTERFERENCE (pairs with intersection volume > 0.5 mm3):')
        nclash = 0
        for i in range(len(final)):
            bi = final[i][0]
            for j in range(i + 1, len(final)):
                bj = final[j][0]
                if not bi.boundingBox.intersects(bj.boundingBox):
                    continue
                try:
                    a = tbm.copy(bi)
                    ok = tbm.booleanOperation(a, tbm.copy(bj), INTER)
                    v = a.volume * 1000.0 if ok else 0.0
                except Exception:
                    v = 0.0
                if v > 0.5:
                    nclash += 1
                    lines.append('  {:.1f} mm3 : {}  <->  {}'.format(v, bi.name, bj.name))
        if nclash == 0:
            lines.append('  none')
        lines += msgs
        with open(AUDIT, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        app.activeViewport.fit()
        ui.messageBox('Rig v3 built: {} bodies, {} STL files, {} interference pairs.\nAudit: {}'.format(
            len(final), stl_ok, nclash, AUDIT))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
