# Fusion 360 script — simplified rig, simple 3D starting bodies
# Fixed kernel chamber (Z only), FIXED collector, MOVING illuminator.
# Run: Fusion 360 → Utilities → Scripts and Add-Ins → Scripts → + → select this file → Run.
# Coordinates: x = along kernel, y = front-to-back depth, z = up. All input dimensions below are mm.

import adsk.core
import adsk.fusion
import traceback
import math

MM = 0.1  # Fusion API uses cm internally

def V(mm_value):
    return adsk.core.ValueInput.createByReal(mm_value * MM)

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Open or create a Fusion design first, then run this script.')
            return
        root = design.rootComponent

        def sketch_xz(name):
            sk = root.sketches.add(root.xZConstructionPlane)
            sk.name = name
            return sk

        def Pxz(x_mm, z_mm):
            return adsk.core.Point3D.create(x_mm * MM, 0, z_mm * MM)

        def add_line(sk, p1, p2, construction=False):
            ln = sk.sketchCurves.sketchLines.addByTwoPoints(Pxz(*p1), Pxz(*p2))
            ln.isConstruction = construction
            return ln

        def add_rect(sk, x1, z1, x2, z2):
            return sk.sketchCurves.sketchLines.addTwoPointRectangle(Pxz(x1, z1), Pxz(x2, z2))

        def add_ellipse_profile(sk, center, rx, rz):
            try:
                return sk.sketchCurves.sketchEllipses.add(
                    Pxz(*center), Pxz(center[0] + rx, center[1]), Pxz(center[0], center[1] + rz))
            except Exception:
                return sk.sketchCurves.sketchCircles.addByCenterRadius(Pxz(*center), rx * MM)

        def first_profile(sk):
            if sk.profiles.count == 0:
                raise RuntimeError('No closed profile in sketch ' + sk.name)
            return sk.profiles.item(0)

        def extrude(sk, depth_mm, body_name):
            prof = first_profile(sk)
            exs = root.features.extrudeFeatures
            inp = exs.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
            inp.setDistanceExtent(False, V(depth_mm))
            ext = exs.add(inp)
            try:
                ext.name = body_name
                if ext.bodies.count > 0:
                    ext.bodies.item(0).name = body_name
            except Exception:
                pass
            return ext

        def unit_head_vector(angle_from_vertical_deg, side):
            a = math.radians(angle_from_vertical_deg)
            return (side * math.sin(a), math.cos(a))  # (x,z), from target toward head

        def add_rotated_head_body(name, target, angle_deg, side, tip_dist=19.0, length=26.0, width=9.5, depth=12.0):
            ux, uz = unit_head_vector(angle_deg, side)
            vx, vz = (uz, -ux)  # in-plane perpendicular
            tip = (target[0] + tip_dist * ux, target[1] + tip_dist * uz)
            end = (target[0] + (tip_dist + length) * ux, target[1] + (tip_dist + length) * uz)
            hw = width / 2.0
            pts = [
                (tip[0] + hw * vx, tip[1] + hw * vz),
                (end[0] + hw * vx, end[1] + hw * vz),
                (end[0] - hw * vx, end[1] - hw * vz),
                (tip[0] - hw * vx, tip[1] - hw * vz),
            ]
            sk = sketch_xz(name)
            for i in range(4):
                add_line(sk, pts[i], pts[(i + 1) % 4], False)
            extrude(sk, depth, name)
            return tip, end

        def add_axis_ghost(name, target, angle_deg, side):
            sk = sketch_xz(name)
            ux, uz = unit_head_vector(angle_deg, side)
            tip = (target[0] + 19.0 * ux, target[1] + 19.0 * uz)
            end = (target[0] + 45.0 * ux, target[1] + 45.0 * uz)
            add_line(sk, end, tip, True)
            add_line(sk, tip, target, True)

        # Base slab: top at z = -6 mm, below the kernel seat.
        sk = sketch_xz('base_plate')
        add_rect(sk, -60, -12, 80, -6)
        extrude(sk, 60, 'base_plate')

        # Kernel seat pedestal and simple kernel (elliptical cylinder; top of kernel at z=0).
        sk = sketch_xz('kernel_seat')
        add_rect(sk, -4, -6, 4, -4.4)
        extrude(sk, 16, 'kernel_seat')
        sk = sketch_xz('kernel_reference')
        add_ellipse_profile(sk, (0, -2.2), 3.5, 2.2)
        extrude(sk, 3.6, 'kernel_reference')

        # FIXED collector at 10 deg, viewing the origin (rho reference).
        add_rotated_head_body('collector_FIXED_10deg', (0, 0), 10.0, -1, tip_dist=19.0, length=26.0, width=9.5, depth=12.0)

        # MOVING illuminator at 30 deg, shown at rho = 1.0 mm; ghosts show rho limits.
        add_rotated_head_body('illuminator_MOVING_30deg_rho1', (1.0, 0), 30.0, +1, tip_dist=19.0, length=26.0, width=9.5, depth=12.0)
        add_axis_ghost('illuminator_rho_0p25_ghost', (0.25, 0), 30.0, +1)
        add_axis_ghost('illuminator_rho_2p00_ghost', (2.0, 0), 30.0, +1)

        # Simple linear rail reference for the moving illuminator carriage.
        sk = sketch_xz('illuminator_rail_reference')
        add_rect(sk, 8.0, 14.0, 14.0, 15.5)
        extrude(sk, 14, 'illuminator_rail_reference')

        # Rho travel reference line at the surface.
        sk = sketch_xz('rho_travel_reference')
        add_line(sk, (0.25, -3.0), (2.0, -3.0), True)
        add_line(sk, (0, 0), (1.0, 0), True)

        ui.messageBox('Created simple 3D starting bodies: base, seat, kernel reference, FIXED collector, MOVING illuminator at rho=1.0, rail reference, and ghost axes for rho=0.25/2.0. Optical target is the origin; kernel top is z=0; dimensions are mm.')
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
