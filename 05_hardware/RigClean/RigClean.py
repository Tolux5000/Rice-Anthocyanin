# Fusion 360 script — hide construction planes created by the rig builder.
import adsk.core
import adsk.fusion
import traceback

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
        n = 0
        for i in range(root.constructionPlanes.count):
            cp = root.constructionPlanes.item(i)
            try:
                cp.isLightBulbOn = False
                n += 1
            except Exception:
                pass
        ui.messageBox('Hid {} construction planes. Sketches kept visible (rho ghost references).'.format(n))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
