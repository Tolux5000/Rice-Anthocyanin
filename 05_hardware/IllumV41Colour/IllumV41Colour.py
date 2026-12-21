# Colour the bodies of the ACTIVE illuminator v4 document by part key (P1..P8, R_*).
import adsk.core
import adsk.fusion
import traceback

COLORS = {
    'P1': (30, 90, 200), 'P2': (240, 140, 20), 'P3': (200, 40, 40), 'P4': (235, 200, 30),
    'P5': (40, 170, 70), 'P6': (130, 60, 180), 'P7': (160, 160, 160), 'P8': (30, 190, 200),
    'P9': (20, 40, 120), 'P10': (255, 105, 180),
    'R_Collimator': (25, 25, 25), 'R_Pinhole': (205, 205, 215), 'R_Socket': (245, 245, 235),
    'R_Screw': (120, 120, 130), 'R_Card': (255, 255, 255),
    'R_Lens': (170, 220, 255), 'R_Condenser': (170, 220, 255), 'R_Bulb': (255, 240, 170),
    'R_Beam': (255, 230, 90),
}


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent

        def safe(coll, name):
            try:
                return coll.itemByName(name)
            except Exception:
                return None

        base = None
        for lib in app.materialLibraries:
            try:
                n = lib.appearances.count
            except Exception:
                continue
            for want in ('Plastic - Matte (White)', 'Plastic - Glossy (White)', 'Paint - Enamel Glossy (White)',
                         'Plastic - Matte (Black)', 'Paint - Enamel Glossy (Black)'):
                base = safe(lib.appearances, want)
                if base:
                    break
            if base:
                break
        if base is None:   # fall back: first appearance that has a colour property
            for lib in app.materialLibraries:
                try:
                    for i in range(min(lib.appearances.count, 300)):
                        a = lib.appearances.item(i)
                        for j in range(a.appearanceProperties.count):
                            if adsk.core.ColorProperty.cast(a.appearanceProperties.item(j)):
                                base = a
                                break
                        if base:
                            break
                except Exception:
                    pass
                if base:
                    break
        cache = {}

        def ap_for(key):
            if key in cache:
                return cache[key]
            name = 'v41col_' + key
            a = safe(design.appearances, name) or design.appearances.addByCopy(base, name)
            rgb = COLORS[key]
            for j in range(a.appearanceProperties.count):
                cp = adsk.core.ColorProperty.cast(a.appearanceProperties.item(j))
                if cp:
                    try:
                        cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
                    except Exception:
                        pass
            cache[key] = a
            return a

        done = 0
        for i in range(root.bRepBodies.count):
            b = root.bRepBodies.item(i)
            n = b.name
            for pre in ('SEC_', 'EXP_'):
                if n.startswith(pre):
                    n = n[len(pre):]
            key = None
            if len(n) >= 2 and n[0] == 'P' and n[1].isdigit():
                k = 1
                while k < len(n) and n[k].isdigit():
                    k += 1
                key = n[:k]
            else:
                for k in COLORS:
                    if k.startswith('R_') and n.startswith(k):
                        key = k
                        break
            if key and base:
                b.appearance = ap_for(key)
                done += 1
        ui.messageBox('Coloured {} bodies.'.format(done))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
