# Fusion 360 script - ILLUMINATION MODULE v2 (2026-12-02)
# Changes vs v1 (IllumModule, 2026-12-01):
#  - Condenser optics: G4 12V 10W bulb -> glass aspheric condenser D12.5 H3.6 F10
#    -> 0.2 mm pinhole (approx 1:1, filament ~19 mm before lens, pinhole ~21 mm after).
#  - Base plate and switch panel REMOVED. The module HANGS from a moving carriage
#    under the top cover, axis 30 deg from vertical, nose looking down at the kernel.
#    A 30-deg wedge + flat mounting plate on the lamp end bolts to the carriage.
#  - Switch / DC socket move to the rig wall (only 2 lamp wires go to the module).
#
# Local build frame (also the STL frame): optical axis = X, spot at X = 0, lamp at +X.
#   0          spot on kernel
#   17.5-19.8  K9 D6 f19 focusing lens (nose tip)
#   44-66      collimator hub, collimator 46-72
#   66.2-75    pinhole cap, pinhole disc at X = 72 (provisional plane)
#   66-100     condenser tube: D18 bore, D11 baffle 86-93.2, condenser seat 93.2-100
#   91.4-94.8  condenser lens (dome toward pinhole, flat side toward bulb, centre ~X93)
#   100-150    lamp chamber: front wall D12 aperture, bulb glass 104-126 (filament ~112),
#              socket 126-141 in an adjustable clamp, fan on +Y face, side vents
#   >150       30-deg wedge + horizontal mounting plate (carriage interface)
# Final pose: local axis rotated to 30 deg from vertical (Fusion Y = up), spot at origin.
#
# Run: Shift+S -> + -> "Script or add-in from device" -> IllumModule_v2 -> Run.

import adsk.core
import adsk.fusion
import traceback
import math
import os

MM = 0.1
TILT = 30.0  # deg from vertical
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
AUDIT = os.path.join(HW, 'illum_module_v2_audit_2026-12-02.txt')
STL_DIR = os.path.join(HW, 'illum_module_v2_stl_2026-12-02')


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

        s = math.sin(math.radians(TILT))
        c = math.cos(math.radians(TILT))

        def P(x, y=0.0, z=0.0):
            return adsk.core.Point3D.create(x * MM, y * MM, z * MM)

        def Vec(x, y, z):
            return adsk.core.Vector3D.create(x, y, z)

        # local -> Fusion: local X -> (s, c, 0) (up and sideways), local Y -> (-c, s, 0), Z -> Z
        R = adsk.core.Matrix3D.create()
        R.setWithCoordinateSystem(P(0), Vec(s, c, 0), Vec(-c, s, 0), Vec(0, 0, 1))
        Rinv = R.copy()
        Rinv.invert()

        def cyl_x(x1, x2, r, y=0.0, z=0.0, r2=None):
            r2 = r if r2 is None else r2
            return tbm.createCylinderOrCone(P(x1, y, z), r * MM, P(x2, y, z), r2 * MM)

        def cyl_y(x, z, y1, y2, r):
            return tbm.createCylinderOrCone(P(x, y1, z), r * MM, P(x, y2, z), r * MM)

        def cyl_z(x, y, z1, z2, r):
            return tbm.createCylinderOrCone(P(x, y, z1), r * MM, P(x, y, z2), r * MM)

        def box(x1, x2, y1, y2, z1, z2):
            obb = adsk.core.OrientedBoundingBox3D.create(
                P((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2), Vec(1, 0, 0), Vec(0, 1, 0),
                abs(x2 - x1) * MM, abs(y2 - y1) * MM, abs(z2 - z1) * MM)
            return tbm.createBox(obb)

        def hex_x(x1, x2, af):
            res = None
            for a in (0, 60, 120):
                ra = math.radians(a)
                obb = adsk.core.OrientedBoundingBox3D.create(
                    P((x1 + x2) / 2), Vec(1, 0, 0), Vec(0, math.cos(ra), math.sin(ra)),
                    abs(x2 - x1) * MM, af * MM, af * 3 * MM)
                b = tbm.createBox(obb)
                if res is None:
                    res = b
                else:
                    tbm.booleanOperation(res, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            return res

        UNION = adsk.fusion.BooleanTypes.UnionBooleanType
        CUT = adsk.fusion.BooleanTypes.DifferenceBooleanType
        INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

        def U(t, *tools):
            for x in tools:
                tbm.booleanOperation(t, x, UNION)
            return t

        def C(t, *tools):
            for x in tools:
                tbm.booleanOperation(t, x, CUT)
            return t

        parts = []  # (temp body in LOCAL frame, name, kind)

        # ============ 1. OPTICS BODY: nose + hub + condenser tube + flange ============
        ob = cyl_x(17.5, 44.0, 4.0)
        U(ob, cyl_x(44.0, 66.0, 11.0))
        U(ob, cyl_x(66.0, 100.0, 12.0))                   # condenser tube D24
        U(ob, box(97.0, 100.0, -17.0, 17.0, -17.0, 17.0))  # square flange to lamp chamber
        C(ob,
          cyl_x(17.4, 19.35, 3.05),       # lens seat
          cyl_x(19.3, 46.1, 2.8),         # beam bore D5.6
          cyl_x(46.0, 53.0, 4.875),       # 3/8-24 slip bore
          hex_x(53.0, 60.5, 15.25),       # hex pocket
          cyl_x(60.5, 86.0, 9.0),         # D18 bore: collimator + cap pass in from the rear
          cyl_x(85.9, 93.3, 5.5),         # D11 baffle aperture (cone r ~5 here)
          cyl_x(93.2, 100.1, 6.3),        # condenser seat D12.6: lens edge on step at 93.2
          cyl_y(56.75, 0.0, 0.0, 12.0, 1.25),   # M3 collimator set screw
          cyl_y(69.0, 0.0, 0.0, 13.0, 1.75))    # D3.5 access hole to cap set screw
        for (fy, fz) in ((13.0, 13.0), (13.0, -13.0), (-13.0, 13.0), (-13.0, -13.0)):
            C(ob, cyl_x(96.9, 100.1, 1.7, fy, fz))   # M3 clearance, flange -> chamber
        parts.append((ob, 'CASE_OpticsBody (ASA/PETG black)', 'print'))

        # ============ 2. PINHOLE CAP ============
        cap = cyl_x(66.2, 75.0, 7.0)
        C(cap, cyl_x(66.1, 72.0, 3.25), cyl_x(72.0, 72.3, 4.075),
          cyl_x(72.2, 75.1, 1.5), cyl_y(69.0, 0.0, 0.0, 8.0, 1.25))
        parts.append((cap, 'CASE_PinholeCap (ASA/PETG or Al)', 'print'))

        # ============ 3. LAMP CHAMBER + 30 deg WEDGE + MOUNT PLATE ============
        X0, X1 = 100.0, 150.0
        lc = box(X0, X1, -17.0, 17.0, -17.0, 17.0)
        C(lc,
          box(X0 + 2, X1 - 2, -15.0, 15.0, -15.0, 15.0),
          cyl_x(X0 - 0.1, X0 + 2.1, 6.0),                 # D12 aperture to condenser
          cyl_y(115.0, 0.0, 14.9, 17.1, 13.5))            # fan opening (30 mm fan on +Y)
        for (fx, fz) in ((103.0, 12.0), (103.0, -12.0), (127.0, 12.0), (127.0, -12.0)):
            C(lc, cyl_y(fx, fz, 14.9, 17.1, 1.6))
        for (fy, fz) in ((13.0, 13.0), (13.0, -13.0), (-13.0, 13.0), (-13.0, -13.0)):
            C(lc, cyl_x(X0 - 0.1, X0 + 2.1, 1.25, fy, fz))  # M3 tap holes for tube flange
        for sx in (106.0, 112.0, 118.0, 124.0, 130.0, 136.0, 142.0):
            C(lc, box(sx - 1.25, sx + 1.25, -10.0, 10.0, -17.1, 17.1))  # side vents (baffle!)
        for zz in (7.0, -7.0):
            C(lc, cyl_x(X1 - 2.1, X1 + 0.1, 2.75, 0.0, zz))  # D5.5 oversize: clamp screws (+/-1 mm adjust)
        # wedge + plate, defined in the FUSION frame then mapped back to local
        xr_f = s * X1                    # horizontal position of rear-face centre
        y_top_face = c * X1 + s * 17.0   # highest point of the rear face
        y_low_face = c * X1 - s * 17.0
        plate_y0 = y_top_face + 3.0
        plate_y1 = plate_y0 + 5.0
        wedge_f = box(xr_f - 16.0, xr_f + 16.0, y_low_face - 2.0, plate_y0 + 0.01, -17.0, 17.0)
        half_local = box(X1 - 0.5, X1 + 300.0, -300.0, 300.0, -300.0, 300.0)
        tbm.transform(half_local, R)      # half-space x_local >= X1-0.5 in Fusion frame
        tbm.booleanOperation(wedge_f, half_local, INTER)
        plate_f = box(xr_f - 25.0, xr_f + 25.0, plate_y0, plate_y1, -22.0, 22.0)
        for (hx, hz) in ((-15.0, -15.0), (-15.0, 15.0), (15.0, -15.0), (15.0, 15.0)):
            C(plate_f, cyl_y(xr_f + hx, hz, plate_y0 - 0.1, plate_y1 + 0.1, 1.7))  # M3 to carriage (match stage!)
        U(wedge_f, plate_f)
        tbm.transform(wedge_f, Rinv)      # into local frame
        U(lc, wedge_f)
        C(lc, cyl_x(X1 - 2.1, X1 + 120.0, 2.5))  # D5 wire channel up the axis through wedge/plate
        parts.append((lc, 'CASE_LampChamber+Mount (PC/ASA + Al-foil liner)', 'print'))

        # ============ 4. ADJUSTABLE SOCKET CLAMP ============
        cl = box(133.0, 141.0, -9.0, 9.0, -9.0, 9.0)
        C(cl, cyl_x(132.9, 141.1, 5.6))                    # D11.2 socket bore
        for zz in (7.0, -7.0):
            C(cl, cyl_x(132.9, 141.1, 1.25, 0.0, zz))      # M3 tap, screws from rear wall
        C(cl, cyl_y(137.0, 0.0, 0.0, 9.1, 1.25))           # M3 set screw on socket
        parts.append((cl, 'CASE_SocketClamp (PC/ASA)', 'print'))

        # ============ REFERENCE PARTS ============
        lens = cyl_x(17.5, 19.33, 3.0)
        sph = tbm.createSphere(P(19.80 - 9.82), 9.82 * MM)
        tbm.booleanOperation(sph, cyl_x(19.33, 19.9, 3.0), INTER)
        U(lens, sph)
        parts.append((lens, 'REF_FocusLens K9 D6 f19', 'ref'))
        col = cyl_x(46.0, 53.0, 4.765)
        U(col, hex_x(53.0, 60.0, 15.0), cyl_x(60.0, 63.0, 6.0), cyl_x(63.0, 65.0, 4.0),
          cyl_x(65.0, 72.0, 3.175))
        parts.append((col, 'REF_Collimator BHGC03-102', 'ref'))
        parts.append((cyl_x(72.0, 72.05, 4.0), 'REF_PinholeDisc D8 (0.2 hole)', 'ref'))
        cond = cyl_x(93.2, 94.8, 6.25)                    # edge + flat face toward bulb
        U(cond, cyl_x(91.4, 93.2, 3.0, 0.0, 0.0, 5.4))    # rough aspheric dome toward pinhole
        parts.append((cond, 'REF_Condenser D12.5 H3.6 F10', 'ref'))
        bulb = cyl_x(104.0, 124.0, 4.0)
        U(bulb, cyl_x(124.0, 126.0, 3.0),
          cyl_x(126.0, 134.0, 0.4, 0.0, 2.0), cyl_x(126.0, 134.0, 0.4, 0.0, -2.0))
        parts.append((bulb, 'REF_Bulb G4 12V10W (filament ~X112)', 'ref'))
        parts.append((cyl_x(126.0, 141.0, 5.5), 'REF_G4 socket', 'ref'))
        parts.append((box(100.0, 130.0, 17.0, 27.0, -15.0, 15.0), 'REF_Fan 30x30x10', 'ref'))
        parts.append((cyl_x(0.0, 17.5, 0.19, 0.0, 0.0, 2.7), 'REF_Beam to spot', 'ref'))
        parts.append((cyl_x(72.0, 93.0, 0.1, 0.0, 0.0, 6.0), 'REF_Condenser cone to pinhole', 'ref'))

        # ---------- add in LOCAL frame, export STL (print frame) ----------
        added = []
        for tb, name, kind in parts:
            b = root.bRepBodies.add(tb)
            b.name = name
            added.append((b, name, kind))
        stl_ok = 0
        msgs = []
        try:
            os.makedirs(STL_DIR, exist_ok=True)
            em = design.exportManager
            for b, name, kind in added:
                if kind != 'print':
                    continue
                opt = em.createSTLExportOptions(b, os.path.join(STL_DIR, name.split(' ')[0] + '.stl'))
                opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                em.execute(opt)
                stl_ok += 1
        except Exception:
            msgs.append('STL export failed: ' + traceback.format_exc())

        # ---------- re-pose: hang at 30 deg from vertical ----------
        posed = []
        for b, name, kind in added:
            tb = tbm.copy(b)
            tbm.transform(tb, R)
            b.deleteMe()
            nb = root.bRepBodies.add(tb)
            nb.name = name
            posed.append((nb, kind))
        # kernel reference at the spot (top of kernel = Fusion Y 0)
        kref = tbm.createCylinderOrCone(P(0, -0.5, 0), 3.5 * MM, P(0, 0, 0), 3.5 * MM)
        kb = root.bRepBodies.add(kref)
        kb.name = 'REF_Kernel top plane (Y=0)'
        posed.append((kb, 'ref'))

        try:
            lib = app.materialLibraries.itemByName('Fusion Appearance Library') or \
                app.materialLibraries.itemByName('Fusion 360 Appearance Library')
            def appearance(names):
                for n in names:
                    try:
                        a = lib.appearances.itemByName(n)
                        if a:
                            return design.appearances.itemByName(n) or design.appearances.addByCopy(a, n)
                    except Exception:
                        pass
                return None
            black = appearance(['Plastic - Matte (Black)', 'Paint - Enamel Glossy (Black)'])
            glass = appearance(['Glass - Clear', 'Glass (Clear)'])
            for b, kind in posed:
                if kind == 'print' and black:
                    b.appearance = black
                elif any(k in b.name for k in ('Lens', 'Condenser', 'Bulb', 'Beam')) and glass:
                    b.appearance = glass
        except Exception:
            pass

        lines = ['Illumination module v2 audit 2026-12-02. Fusion frame: Y up, spot at origin, axis 30 deg from vertical.',
                 'Mount plate underside height above kernel top: {:.1f} mm; top: {:.1f} mm'.format(plate_y0, plate_y1),
                 'Mount plate centre horizontal offset from spot: {:.1f} mm (Fusion +X)'.format(xr_f)]
        for b, kind in posed:
            bb = b.boundingBox
            lines.append('{:5s} | {} | x {:.1f}..{:.1f} | y {:.1f}..{:.1f} | z {:.1f}..{:.1f} | vol {:.0f} mm3'.format(
                kind, b.name, bb.minPoint.x / MM, bb.maxPoint.x / MM, bb.minPoint.y / MM,
                bb.maxPoint.y / MM, bb.minPoint.z / MM, bb.maxPoint.z / MM, b.volume * 1000.0))
        lines += msgs
        with open(AUDIT, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        app.activeViewport.fit()
        ui.messageBox('Illumination module v2 built: {} bodies, {} STL files.\nPlate underside {:.0f} mm above kernel.'.format(
            len(posed), stl_ok, plate_y0))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
