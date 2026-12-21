# Fusion 360 script — COMPLETE rig, simplified design v2 (2026-11-26)
# Fixed kernel chamber (Z-only press), FIXED collector head, MOVING illuminator
# head on an X carriage with guide bars + lead screw + knob, lamp housing,
# enclosure with lid. Run: Shift+S -> + -> "Script or add-in from device"
# -> select folder 05_hardware/RigComplete -> Run "RigComplete".
# Coordinates: x = illuminator travel axis, y = front-to-back depth, z = up.
# All dimensions in mm. Kernel top surface at z=0; optical target = origin.

import adsk.core
import adsk.fusion
import traceback
import math

MM = 0.1  # Fusion API works in cm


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

        # ---------------- helpers ----------------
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

        def box_xz(name, x1, z1, x2, z2, depth):
            sk = sketch_xz(name)
            add_rect(sk, x1, z1, x2, z2)
            return extrude(sk, depth, name)

        def offset_xy_plane(z_mm):
            inp = root.constructionPlanes.createInput()
            inp.setByOffset(root.xYConstructionPlane, V(z_mm))
            return root.constructionPlanes.add(inp)

        def cylinder_z(name, cx_mm, cy_mm, z_start_mm, radius_mm, height_mm):
            plane = offset_xy_plane(z_start_mm)
            sk = root.sketches.add(plane)
            sk.name = name
            sk.sketchCurves.sketchCircles.addByCenterRadius(
                adsk.core.Point3D.create(cx_mm * MM, cy_mm * MM, z_start_mm * MM), radius_mm * MM)
            return extrude(sk, height_mm, name)

        def move_body_y(ext, dy_mm):
            try:
                body = ext.bodies.item(0)
                coll = adsk.core.ObjectCollection.create()
                coll.add(body)
                mat = adsk.core.Matrix3D.create()
                mat.translation = adsk.core.Vector3D.create(0, dy_mm * MM, 0)
                minp = root.features.moveFeatures.createInput(coll, mat)
                root.features.moveFeatures.add(minp)
            except Exception:
                pass  # cosmetic placement only

        def unit_head_vector(angle_from_vertical_deg, side):
            a = math.radians(angle_from_vertical_deg)
            return (side * math.sin(a), math.cos(a))  # (x,z), from target toward head

        def add_rotated_head_body(name, target, angle_deg, side, tip_dist=19.0,
                                  length=26.0, width=9.5, depth=12.0):
            ux, uz = unit_head_vector(angle_deg, side)
            vx, vz = (uz, -ux)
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
            ext = extrude(sk, depth, name)
            return tip, end

        def add_axis_ghost(name, target, angle_deg, side):
            sk = sketch_xz(name)
            ux, uz = unit_head_vector(angle_deg, side)
            tip = (target[0] + 19.0 * ux, target[1] + 19.0 * uz)
            end = (target[0] + 45.0 * ux, target[1] + 45.0 * uz)
            add_line(sk, end, tip, True)
            add_line(sk, tip, target, True)

        # ---------------- enclosure ----------------
        base_ext = box_xz('base_plate', -70, -12, 70, -6, 100)
        box_xz('wall_left', -70, -60, -60, 70, 100)
        box_xz('wall_right', 60, -6, 70, 70, 100)

        # Back wall: extrude 5 then slide to the back edge using the base bbox.
        bw = box_xz('wall_back', -70, -6, 70, 70, 5)
        try:
            base_body = base_ext.bodies.item(0)
            bw_body = bw.bodies.item(0)
            base_max_y = base_body.boundingBox.maxPoint.y
            bw_max_y = bw_body.boundingBox.maxPoint.y
            move_body_y(bw, (base_max_y - bw_max_y) / MM)
        except Exception:
            pass

        # Lid: horizontal plate at z=70, 8 mm thick.
        lid_plane = offset_xy_plane(70)
        sk = root.sketches.add(lid_plane)
        sk.name = 'lid'
        sk.sketchCurves.sketchLines.addTwoPointRectangle(
            adsk.core.Point3D.create(-70 * MM, 0, 70 * MM),
            adsk.core.Point3D.create(70 * MM, 100 * MM, 70 * MM))
        extrude(sk, 8, 'lid')

        # ---------------- kernel chamber (fixed XY, Z press) ----------------
        box_xz('kernel_seat', -6, -6, 6, -4.4, 12)
        sk = sketch_xz('kernel_reference')
        add_ellipse_profile(sk, (0, -2.2), 3.5, 2.2)
        extrude(sk, 3.6, 'kernel_reference')

        cylinder_z('z_press_rod', 0, 6, -3.0, 3.0, 81.0)     # z -3 .. 78 (through lid)
        cylinder_z('z_press_foot', 0, 6, -4.4, 4.0, 1.4)     # foot above kernel
        cylinder_z('z_press_knob', 0, 6, 78.0, 10.0, 6.0)    # knob above lid

        # ---------------- FIXED collector (10 deg) ----------------
        box_xz('collector_post', -14, -6, -4, 24, 12)
        add_rotated_head_body('collector_FIXED_10deg', (0, 0), 10.0, -1)

        # ---------------- MOVING illuminator (30 deg) ----------------
        box_xz('rail_post_left', 10, -6, 14, 22, 30)
        box_xz('rail_bar_lower', 12, 10, 60, 12, 30)
        box_xz('rail_bar_upper', 12, 18, 60, 20, 30)
        box_xz('carriage', 20, 8, 40, 22, 30)
        box_xz('head_bracket', 20, 20, 26, 42, 12)
        add_rotated_head_body('illuminator_MOVING_30deg_rho1', (1.0, 0), 30.0, +1)
        box_xz('lead_screw', 26, 14, 60, 16, 12)
        box_xz('screw_knob', 60, 11, 66, 19, 16)

        # ---------------- lamp housing behind illuminator ----------------
        box_xz('lamp_post', 26, 22, 30, 38, 20)
        box_xz('lamp_housing', 24, 38, 32, 50, 20)

        # ---------------- reference ghosts ----------------
        add_axis_ghost('illuminator_rho_0p25_ghost', (0.25, 0), 30.0, +1)
        add_axis_ghost('illuminator_rho_2p00_ghost', (2.0, 0), 30.0, +1)
        sk = sketch_xz('rho_travel_reference')
        add_line(sk, (0.25, -3.0), (2.0, -3.0), True)
        add_line(sk, (0, 0), (1.0, 0), True)

        ui.messageBox(
            'Complete simplified rig built.\n\n'
            'Fixed kernel chamber with Z press (rod + foot + knob through the lid),\n'
            'FIXED 10 deg collector on its post, MOVING 30 deg illuminator on an\n'
            'X carriage with guide bars + lead screw + knob, lamp housing,\n'
            'enclosure with lid.\n\n'
            'Ghost axes show illuminator at rho=0.25 / 2.0 mm.\n'
            'Target = origin; kernel top = z=0; units = mm.')
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
