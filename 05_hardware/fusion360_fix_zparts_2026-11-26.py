# Fusion 360 script — repair Z-placed parts (lid, z-press rod/foot/knob)
# that landed at negative Z after the RigComplete build, by measuring each
# body's bounding box and translating it to its design Z range.
import adsk.core
import adsk.fusion
import traceback

MM = 0.1

EXPECTED = {
    'lid':          (70.0, 78.0),
    'z_press_rod':  (-3.0, 78.0),
    'z_press_foot': (-4.4, -3.0),
    'z_press_knob': (78.0, 84.0),
}

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Open a design first.')
            return
        root = design.rootComponent
        report = []
        for i in range(root.bRepBodies.count):
            body = root.bRepBodies.item(i)
            if body.name not in EXPECTED:
                continue
            exp_min, exp_max = EXPECTED[body.name]
            cur_min = body.boundingBox.minPoint.z / MM
            dz = exp_min - cur_min
            if abs(dz) < 0.01:
                report.append(body.name + ': already OK')
                continue
            coll = adsk.core.ObjectCollection.create()
            coll.add(body)
            mat = adsk.core.Matrix3D.create()
            mat.translation = adsk.core.Vector3D.create(0, 0, dz * MM)
            inp = root.features.moveFeatures.createInput(coll, mat)
            root.features.moveFeatures.add(inp)
            report.append('{}: moved {:+.1f} mm in Z'.format(body.name, dz))
        ui.messageBox('Z-fix report:\n' + ('\n'.join(report) if report else 'no matching bodies found'))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
