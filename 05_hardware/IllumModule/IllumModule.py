# Fusion 360 script - ILLUMINATION MODULE case (2026-12-01)
# Builds, in a NEW document, the case that holds the DIY illuminator parts
# on one optical axis, plus grey reference copies of each part.
#
# Frame (this module only): optical axis = global X. Spot on kernel at X=0,
# light travels from +X (lamp) toward X=0 (kernel). Y = up, Z = sideways. mm.
#
#   X = 0         spot (0.38 mm)
#   X = 17.5      lens flat face = nose tip (back focal length ~17.5 for f=19 K9)
#   X = 17.5-19.8 K9 plano-convex D6 f19 (curved side toward collimator)
#   X = 46-72     BHGC03-102 collimator (3/8-24 thread forward, SMA905 back)
#   X = 72        pinhole disc D8 x 0.05 on the SMA thread end (PROVISIONAL:
#                 true focus is the fibre-tip plane inside the SMA bore)
#   X = 80-102    G4 12V20W bulb glass, socket 102-117 in a cradle
#   X = 145-147   switch/DC-socket panel (LN-06, cut-out 32.9 x 18)
#
# Built with TemporaryBRepManager in direct-modelling mode: every body is
# created from global coordinates, so there is no sketch-plane orientation
# ambiguity. Writes a bounding-box audit and STL files of the printable parts.
#
# Run: Shift+S -> + -> "Script or add-in from device" -> IllumModule -> Run.

import adsk.core
import adsk.fusion
import traceback
import math
import os

MM = 0.1  # Fusion API units are cm
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)  # ...\05_hardware
AUDIT = os.path.join(HW, 'illum_module_audit_2026-12-01.txt')
STL_DIR = os.path.join(HW, 'illum_module_stl_2026-12-01')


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

        def P(x, y=0.0, z=0.0):
            return adsk.core.Point3D.create(x * MM, y * MM, z * MM)

        def Vec(x, y, z):
            return adsk.core.Vector3D.create(x, y, z)

        # ---------- primitive builders (global mm) ----------
        def cyl_x(x1, x2, r, y=0.0, z=0.0, r2=None):
            r2 = r if r2 is None else r2
            return tbm.createCylinderOrCone(P(x1, y, z), r * MM, P(x2, y, z), r2 * MM)

        def cyl_y(x, z, y1, y2, r):
            return tbm.createCylinderOrCone(P(x, y1, z), r * MM, P(x, y2, z), r * MM)

        def box(x1, x2, y1, y2, z1, z2):
            c = P((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2)
            obb = adsk.core.OrientedBoundingBox3D.create(
                c, Vec(1, 0, 0), Vec(0, 1, 0),
                abs(x2 - x1) * MM, abs(y2 - y1) * MM, abs(z2 - z1) * MM)
            return tbm.createBox(obb)

        def hex_x(x1, x2, af):
            # hexagonal prism along X, across-flats = af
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

        def sphere(x, r):
            return tbm.createSphere(P(x), r * MM)

        UNION = adsk.fusion.BooleanTypes.UnionBooleanType
        CUT = adsk.fusion.BooleanTypes.DifferenceBooleanType
        INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

        def U(target, *tools):
            for t in tools:
                tbm.booleanOperation(target, t, UNION)
            return target

        def C(target, *tools):
            for t in tools:
                tbm.booleanOperation(target, t, CUT)
            return target

        added = []

        def add(body, name, kind):
            b = root.bRepBodies.add(body)
            b.name = name
            added.append((b, kind))
            return b

        # =====================================================================
        # PRINTED PART 1 - OPTICS BODY: nose + collimator hub + base + panel
        # =====================================================================
        ob = cyl_x(17.5, 44.0, 4.0)                 # slim nose D8
        U(ob, cyl_x(44.0, 66.0, 11.0))              # collimator hub D22
        U(ob, box(46.0, 64.0, -17.0, -9.0, -8.0, 8.0))      # hub support
        U(ob, box(40.0, 149.0, -20.0, -17.0, -20.0, 20.0))  # base plate 3 mm
        U(ob, box(145.0, 147.0, -17.0, 15.0, -20.0, 20.0))  # switch panel
        U(ob, box(141.0, 145.0, -17.0, -13.0, -20.0, -16.0))  # panel gusset
        U(ob, box(141.0, 145.0, -17.0, -13.0, 16.0, 20.0))    # panel gusset
        C(ob,
          cyl_x(17.4, 19.35, 3.05),      # lens seat D6.1, lens flush with tip
          cyl_x(19.3, 46.1, 2.8),        # beam bore D5.6 (collimated beam ~5 mm)
          cyl_x(46.0, 53.0, 4.875),      # 3/8-24UNF thread slip bore D9.75
          hex_x(53.0, 60.5, 15.25),      # hex pocket 15.25 AF (anti-rotation)
          cyl_x(60.5, 66.1, 6.2),        # rear flange/neck clearance D12.4
          cyl_y(56.75, 0.0, 0.0, 12.0, 1.25),   # M3 set-screw (tap D2.5) into hex
          box(144.9, 147.1, -7.0, 11.0, -16.45, 16.45))  # switch cut-out 32.9 x 18
        for (hx, hz) in ((52.0, 14.0), (52.0, -14.0), (70.0, 14.0), (70.0, -14.0),
                         (135.0, 14.0), (135.0, -14.0)):
            C(ob, cyl_y(hx, hz, -21.0, -16.9, 1.7))  # M3 clearance D3.4 holes
        add(ob, 'CASE_OpticsBody (print black PETG/ASA)', 'print')

        # =====================================================================
        # PRINTED PART 2 - PINHOLE CAP on the SMA905 end of the collimator
        # =====================================================================
        cap = cyl_x(66.2, 75.0, 7.0)
        C(cap,
          cyl_x(66.1, 72.0, 3.25),       # slips over 1/4-36 SMA thread (D6.35)
          cyl_x(72.0, 72.3, 4.075),      # recess for D8 x 0.05 pinhole disc
          cyl_x(72.2, 75.1, 1.5),        # D3 aperture toward lamp
          cyl_y(69.0, 0.0, 0.0, 8.0, 1.25))  # M3 set screw onto SMA thread
        add(cap, 'CASE_PinholeCap (print or turn in aluminium)', 'print')

        # =====================================================================
        # PART 3 - LAMP BOX (heat: aluminium or high-temp resin, NOT PLA)
        # =====================================================================
        lb = box(75.5, 125.5, -17.0, 17.0, -17.0, 17.0)
        C(lb,
          box(77.5, 123.5, -15.0, 15.0, -15.0, 15.0),  # hollow, 2 mm walls
          cyl_x(75.4, 77.6, 2.5),                      # D5 light exit to pinhole
          cyl_x(123.4, 125.6, 2.5),                    # rear wire exit D5
          cyl_y(91.0, 0.0, 14.9, 17.1, 14.0))          # fan opening D28 on top
        for (fx, fz) in ((79.0, 12.0), (79.0, -12.0), (103.0, 12.0), (103.0, -12.0)):
            C(lb, cyl_y(fx, fz, 14.9, 17.1, 1.6))       # 30 mm fan screws (24 mm pitch)
        for sx in (82.0, 88.0, 94.0, 100.0, 106.0, 112.0, 118.0):
            C(lb, box(sx - 1.25, sx + 1.25, -10.0, 10.0, -17.1, 17.1))  # side vents
        cradle = box(106.0, 114.0, -15.0, 0.0, -7.0, 7.0)
        C(cradle, cyl_x(105.9, 114.1, 5.6))             # D11.2 socket cradle
        U(lb, cradle)
        add(lb, 'CASE_LampBox (aluminium / high-temp)', 'print')

        # =====================================================================
        # REFERENCE PARTS (not printed) - to check fit and distances
        # =====================================================================
        lens = cyl_x(17.5, 19.33, 3.0)
        cap_sph = sphere(19.80 - 9.82, 9.82)
        tbm.booleanOperation(cap_sph, cyl_x(19.33, 19.9, 3.0), INTER)
        U(lens, cap_sph)
        add(lens, 'REF_Lens K9 D6 f19', 'ref')

        col = cyl_x(46.0, 53.0, 4.765)
        U(col, hex_x(53.0, 60.0, 15.0), cyl_x(60.0, 63.0, 6.0),
          cyl_x(63.0, 65.0, 4.0), cyl_x(65.0, 72.0, 3.175))
        add(col, 'REF_Collimator BHGC03-102 (hex/flange lengths approx)', 'ref')

        add(cyl_x(72.0, 72.05, 4.0), 'REF_PinholeDisc D8 x0.05 (0.2 hole)', 'ref')

        bulb = cyl_x(80.0, 100.0, 4.0)
        U(bulb, cyl_x(100.0, 102.0, 3.0),
          cyl_x(102.0, 110.0, 0.4, 0.0, 2.0), cyl_x(102.0, 110.0, 0.4, 0.0, -2.0))
        add(bulb, 'REF_Bulb G4 12V20W', 'ref')
        add(cyl_x(102.0, 117.0, 5.5), 'REF_G4 ceramic socket (approx)', 'ref')
        add(box(76.0, 106.0, 17.0, 27.0, -15.0, 15.0), 'REF_Fan 30x30x10 (optional)', 'ref')
        sw = box(147.0, 149.0, -8.1, 12.1, -17.48, 17.48)
        U(sw, box(132.5, 147.0, -7.0, 11.0, -16.4, 16.4))
        add(sw, 'REF_Switch+DC socket LN-06', 'ref')
        add(cyl_x(0.0, 17.5, 0.19, 0.0, 0.0, 2.7), 'REF_Beam cone to spot', 'ref')
        add(sphere(0.0, 0.3), 'REF_Spot on kernel X=0', 'ref')

        # ---------- simple colours (ignored if names not in library) ----------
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
            alu = appearance(['Aluminum - Satin', 'Aluminum - Brushed'])
            glass = appearance(['Glass - Clear', 'Glass (Clear)'])
            for b, kind in added:
                if 'LampBox' in b.name and alu:
                    b.appearance = alu
                elif kind == 'print' and black:
                    b.appearance = black
                elif ('Lens' in b.name or 'Bulb' in b.name or 'Beam' in b.name) and glass:
                    b.appearance = glass
        except Exception:
            pass

        # ---------- audit + STL export ----------
        lines = ['Illumination module audit 2026-12-01 (mm, optical axis = X, spot at X=0)']
        for b, kind in added:
            bb = b.boundingBox
            lines.append('{:5s} | {} | x {:.2f}..{:.2f} | y {:.2f}..{:.2f} | z {:.2f}..{:.2f} | vol {:.1f} mm3'.format(
                kind, b.name, bb.minPoint.x / MM, bb.maxPoint.x / MM,
                bb.minPoint.y / MM, bb.maxPoint.y / MM,
                bb.minPoint.z / MM, bb.maxPoint.z / MM, b.volume * 1000.0))
        stl_ok = 0
        try:
            os.makedirs(STL_DIR, exist_ok=True)
            em = design.exportManager
            for b, kind in added:
                if kind != 'print':
                    continue
                fn = os.path.join(STL_DIR, b.name.split(' ')[0] + '.stl')
                opt = em.createSTLExportOptions(b, fn)
                opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                em.execute(opt)
                stl_ok += 1
        except Exception:
            lines.append('STL export failed: ' + traceback.format_exc())
        with open(AUDIT, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        app.activeViewport.fit()
        ui.messageBox('Illumination module built: {} bodies, {} STL files.\nAudit: {}'.format(
            len(added), stl_ok, AUDIT))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
