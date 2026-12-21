# Fusion 360 script — dump every body name + bounding box to a text file.
import adsk.core
import adsk.fusion
import traceback

MM = 0.1
OUT = r"C:\Users\Tolux\Desktop\Rice_Kernel_Spectroscopy_Project\05_hardware\rig_audit_2026-11-26.txt"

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
        lines = []
        for i in range(root.bRepBodies.count):
            b = root.bRepBodies.item(i)
            bb = b.boundingBox
            lines.append('{} | x {:.1f}..{:.1f} | y {:.1f}..{:.1f} | z {:.1f}..{:.1f}'.format(
                b.name,
                bb.minPoint.x / MM, bb.maxPoint.x / MM,
                bb.minPoint.y / MM, bb.maxPoint.y / MM,
                bb.minPoint.z / MM, bb.maxPoint.z / MM))
        with open(OUT, 'w') as f:
            f.write('\n'.join(lines))
        ui.messageBox('Audit written: {} bodies.'.format(len(lines)))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
