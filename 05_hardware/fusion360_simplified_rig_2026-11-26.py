# Fusion 360 script — simplified rice-kernel rig layout
# Fixed kernel chamber (Z only), FIXED collector, MOVING illuminator.
# How to use: Fusion 360 → Utilities → Scripts and Add-Ins → Scripts → + → select this file → Run.
# The script creates a 2D sketch on the XY plane. Sketch X = rig x (along kernel), sketch Y = rig z (up).
# Geometry is written in mm; Fusion's API uses cm internally, so values are converted below.

import adsk.core
import adsk.fusion
import traceback
import math

MM = 0.1  # 1 mm = 0.1 cm in Fusion API length units

def P(x_mm, z_mm):
    return adsk.core.Point3D.create(x_mm * MM, z_mm * MM, 0)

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
        sketch = root.sketches.add(root.xYConstructionPlane)
        sketch.name = 'Simplified_Rig_Fixed_Collector_2026-11-26'
        curves = sketch.sketchCurves
        lines = curves.sketchLines
        circles = curves.sketchCircles

        def line(p1, p2, construction=False):
            ln = lines.addByTwoPoints(P(*p1), P(*p2))
            ln.isConstruction = construction
            return ln

        def circle(center, r_mm, construction=False):
            c = circles.addByCenterRadius(P(*center), r_mm * MM)
            c.isConstruction = construction
            return c

        def ellipse(center, rx_mm, rz_mm):
            # Kernel outline; falls back to a circle if the ellipse API changes.
            try:
                return curves.sketchEllipses.add(P(*center), P(center[0] + rx_mm, center[1]), P(center[0], center[1] + rz_mm))
            except Exception:
                return circle(center, rx_mm)

        def ray_tip(target, angle_from_vertical_deg, dist_mm, side):
            a = math.radians(angle_from_vertical_deg)
            return (target[0] + side * dist_mm * math.sin(a),
                    target[1] + dist_mm * math.cos(a))

        def head(target, angle_from_vertical_deg, side, construction=False):
            # Working distance 19 mm from kernel surface point to head tip; body shown 12 mm beyond tip.
            tip = ray_tip(target, angle_from_vertical_deg, 19.0, side)
            end = ray_tip(target, angle_from_vertical_deg, 31.0, side)
            line(end, tip, construction)
            line(tip, target, construction)
            circle(tip, 0.35, construction)
            return tip, end

        # Surface reference and kernel/seat
        line((-7, 0), (14, 0), True)
        ellipse((0, 0), 3.5, 2.2)
        line((-3.2, -4.6), (0, -2.2), False)
        line((0, -2.2), (3.2, -4.6), False)
        line((5.2, -5.2), (5.2, -1.0), True)  # Z motion reference

        # FIXED collector: left side, 10 deg from vertical, views the origin (rho reference).
        head((0, 0), 10.0, -1, False)
        circle((0, 0), 0.15, False)  # fixed ~0.3 mm view patch

        # MOVING illuminator: right side, 30 deg from vertical. Ghosts show rho limits.
        head((0.25, 0), 30.0, +1, True)
        head((2.00, 0), 30.0, +1, True)
        head((1.00, 0), 30.0, +1, False)
        circle((1.0, 0), 0.19, False)  # ~0.38 mm illumination spot at rho = 1.0

        # Illuminator travel for rho 0.25 -> 2.0 mm.
        line((0.25, -3.0), (2.0, -3.0), True)

        ui.messageBox('Created sketch: fixed kernel seat + fixed collector; only the illuminator moves for rho. Sketch X = rig x, sketch Y = rig z. Body lengths are shortened for layout; key dimensions: WD 19 mm, collector 10 deg, illuminator 30 deg, rho 0.25-2.0 mm.')
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
