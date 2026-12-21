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
AUDIT = os.path.join(HW, 'illum_review_2026-12-07.txt')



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


        # ---------- build: whole (local frame) + half-section copy shifted -70 in Y ----------
        out = []
        for tb, name, kind, m in parts:
            if 'Beam' in name:
                continue
            b = root.bRepBodies.add(tb)
            b.name = name
            out.append((b, kind))
            sec = tbm.copy(tb)
            tbm.booleanOperation(sec, box(-50, 400, -400, 400, 0.0, 400), CUT)   # remove +Z half
            mv = adsk.core.Matrix3D.create()
            mv.translation = adsk.core.Vector3D.create(0, -70 * MM, 0)
            tbm.transform(sec, mv)
            try:
                sb = root.bRepBodies.add(sec)
                sb.name = 'SECTION_' + name
                out.append((sb, kind))
            except Exception:
                pass
        try:
            lib = app.materialLibraries.itemByName('Fusion Appearance Library') or \
                app.materialLibraries.itemByName('Fusion 360 Appearance Library')
            def ap(n):
                a = lib.appearances.itemByName(n)
                return (design.appearances.itemByName(n) or design.appearances.addByCopy(a, n)) if a else None
            dark = ap('Plastic - Matte (Black)')
            glass = ap('Glass - Clear')
            for b, kind in out:
                if kind == 'print' and dark:
                    b.appearance = dark
                elif any(k in b.name for k in ('Lens', 'Condenser', 'Bulb')) and glass:
                    b.appearance = glass
        except Exception:
            pass
        lines = ['Illuminator review build 2026-12-07 (local frame: axis X, spot X=0; section copy at Y-70, +Z half removed)']
        for b, kind in out:
            if b.name.startswith('SECTION_'):
                continue
            bb = b.boundingBox
            lines.append('{:5s} | {} | x {:.1f}..{:.1f} | y {:.1f}..{:.1f} | z {:.1f}..{:.1f} | vol {:.0f}'.format(
                kind, b.name, bb.minPoint.x / MM, bb.maxPoint.x / MM, bb.minPoint.y / MM, bb.maxPoint.y / MM,
                bb.minPoint.z / MM, bb.maxPoint.z / MM, b.volume * 1000.0))
        with open(AUDIT, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        app.activeViewport.fit()
        ui.messageBox('Illuminator review model built ({} bodies).'.format(len(out)))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
