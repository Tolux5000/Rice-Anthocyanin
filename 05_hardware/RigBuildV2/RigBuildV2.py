# Fusion 360 script — COMPLETE rig v2 (2026-11-26)
# Creates a NEW clean document and builds the full simplified rig:
# enclosure (base + 3 walls + back wall + lid), fixed kernel chamber with
# Z press, FIXED 10 deg collector on post, MOVING 30 deg illuminator on
# X carriage (guide bars + lead screw + knob), lamp housing, rho ghosts.
# Axis lesson learned from v1: in this Fusion install, sketches on the
# XZ construction plane map (x, z) -> (global X, global Y=UP) and extrude
# along global -Z. So EVERYTHING here is built from XZ sketches; no offset
# planes, no XY circles. Z-press parts are square bars (layout grade).
# Run: Shift+S -> + -> "Script or add-in from device" -> RigBuildV2 -> Run.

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

        # Fresh document so re-runs never duplicate bodies.
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Could not create a new design document.')
            return
        root = design.rootComponent

        # ---------------- helpers ----------------
        def sketch_xz(name):
            sk = root.sketches.add(root.xZConstructionPlane)
            sk.name = name
            return sk

        def Pxz(x_mm, z_mm):
            # On xZConstructionPlane this maps to (global X, global Y-up).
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

        def move_body(ext, dx_mm, dy_mm, dz_mm):
            body = ext.bodies.item(0)
            coll = adsk.core.ObjectCollection.create()
            coll.add(body)
            mat = adsk.core.Matrix3D.create()
            mat.translation = adsk.core.Vector3D.create(dx_mm * MM, dy_mm * MM, dz_mm * MM)
            inp = root.features.moveFeatures.createInput(coll, mat)
            root.features.moveFeatures.add(inp)

        def unit_head_vector(angle_from_vertical_deg, side):
            a = math.radians(angle_from_vertical_deg)
            return (side * math.sin(a), math.cos(a))  # (x, up), from target toward head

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
            return extrude(sk, depth, name)

        def add_axis_ghost(name, target, angle_deg, side):
            sk = sketch_xz(name)
            ux, uz = unit_head_vector(angle_deg, side)
            tip = (target[0] + 19.0 * ux, target[1] + 19.0 * uz)
            end = (target[0] + 45.0 * ux, target[1] + 45.0 * uz)
            add_line(sk, end, tip, True)
            add_line(sk, tip, target, True)

        # ---------------- enclosure ----------------
        box_xz('base_plate', -70, -12, 70, -6, 100)
        box_xz('wall_left', -70, -6, -60, 70, 100)
        box_xz('wall_right', 60, -6, 70, 70, 100)

        # Back wall: extrude 5, then verify bbox and slide to global z = -100..-95.
        bw = box_xz('wall_back', -70, -6, 70, 70, 5)
        try:
            bb = bw.bodies.item(0).boundingBox
            dz_needed = (-100.0) - (bb.minPoint.z / MM)
            if abs(dz_needed) > 0.01:
                move_body(bw, 0, 0, dz_needed)
        except Exception:
            pass

        # Lid: plain XZ box at height 70..78 — no offset plane needed.
        box_xz('lid', -70, 70, 70, 78, 100)

        # ---------------- kernel chamber (fixed XY, Z press) ----------------
        box_xz('kernel_seat', -6, -6, 6, -4.4, 12)
        sk = sketch_xz('kernel_reference')
        add_ellipse_profile(sk, (0, -2.2), 3.5, 2.2)
        extrude(sk, 3.6, 'kernel_reference')

        # Z press as square bars (layout grade): rod, foot, knob.
        box_xz('z_press_rod', -3, -3, 3, 78, 12)
        box_xz('z_press_foot', -4, -4.4, 4, -3, 8)
        box_xz('z_press_knob', -10, 78, 10, 84, 20)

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
            'Complete rig v2 built in a NEW document.\n\n'
            'Enclosure + lid, fixed kernel chamber with Z press,\n'
            'FIXED 10 deg collector, MOVING 30 deg illuminator on\n'
            'X carriage (bars + screw + knob), lamp housing.\n\n'
            'Ghost axes: illuminator at rho=0.25 / 2.0 mm.\n'
            'You can close the old Untitled tab WITHOUT saving.\n'
            'Remember to save this new document (Ctrl+S).')
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
