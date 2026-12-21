# READ-ONLY: report the dimensions of the ACTIVE Fusion design (parameters, bodies, cylinders, planes).
# Writes 05_hardware/measure_<docname>.txt. Changes nothing in the design.
import adsk.core
import adsk.fusion
import traceback
import os

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        doc = app.activeDocument.name
        um = design.unitsManager
        L = []

        def mm(v):
            return v * 10.0

        L.append('Measurement of active design: {}'.format(doc))
        L.append('')
        L.append('== Parameters (user + model) ==')
        try:
            for i in range(design.allParameters.count):
                p = design.allParameters.item(i)
                try:
                    L.append('  {:12s} = {:20s} -> {:.4f} {}'.format(p.name, p.expression, p.value * (10.0 if p.unit == 'mm' else 1.0), p.unit))
                except Exception:
                    L.append('  {} = {}'.format(p.name, p.expression))
        except Exception:
            L.append('  (no parameters)')

        def bodies_of(comp):
            out = []
            for i in range(comp.bRepBodies.count):
                out.append(comp.bRepBodies.item(i))
            return out

        comps = [design.rootComponent] + [design.allComponents.item(i) for i in range(design.allComponents.count)
                                          if design.allComponents.item(i) != design.rootComponent]
        for comp in comps:
            for b in bodies_of(comp):
                bb = b.boundingBox
                L.append('')
                L.append('== Body "{}" in component "{}" =='.format(b.name, comp.name))
                L.append('  bbox X {:.3f}..{:.3f}  Y {:.3f}..{:.3f}  Z {:.3f}..{:.3f} mm'.format(
                    mm(bb.minPoint.x), mm(bb.maxPoint.x), mm(bb.minPoint.y), mm(bb.maxPoint.y), mm(bb.minPoint.z), mm(bb.maxPoint.z)))
                L.append('  size {:.3f} x {:.3f} x {:.3f} mm, volume {:.2f} mm3'.format(
                    mm(bb.maxPoint.x - bb.minPoint.x), mm(bb.maxPoint.y - bb.minPoint.y), mm(bb.maxPoint.z - bb.minPoint.z),
                    b.volume * 1000.0))
                cyls, planes, others = [], [], 0
                for f in b.faces:
                    g = f.geometry
                    fb = f.boundingBox
                    ext = 'face bbox X {:.3f}..{:.3f} Y {:.3f}..{:.3f} Z {:.3f}..{:.3f}'.format(
                        mm(fb.minPoint.x), mm(fb.maxPoint.x), mm(fb.minPoint.y), mm(fb.maxPoint.y), mm(fb.minPoint.z), mm(fb.maxPoint.z))
                    if isinstance(g, adsk.core.Cylinder):
                        a = g.axis
                        o = g.origin
                        # convex (boss) vs concave (hole): normal at a face point points away from axis?
                        kind = 'cyl'
                        try:
                            ok, n = f.evaluator.getNormalAtPoint(f.pointOnFace)
                            pf = f.pointOnFace
                            v = adsk.core.Vector3D.create(pf.x - o.x, pf.y - o.y, pf.z - o.z)
                            ax = a.copy()
                            ax.normalize()
                            d = v.dotProduct(ax)
                            radial = adsk.core.Vector3D.create(v.x - ax.x * d, v.y - ax.y * d, v.z - ax.z * d)
                            kind = 'OUTER (boss)' if radial.dotProduct(n) > 0 else 'INNER (hole)'
                        except Exception:
                            pass
                        cyls.append('  CYL {} D={:.3f} mm  axis ({:.2f},{:.2f},{:.2f}) through ({:.3f},{:.3f},{:.3f})  {}'.format(
                            kind, mm(2 * g.radius), a.x, a.y, a.z, mm(o.x), mm(o.y), mm(o.z), ext))
                    elif isinstance(g, adsk.core.Plane):
                        n = g.normal
                        planes.append('  PLANE normal ({:.2f},{:.2f},{:.2f}) area {:.2f} mm2  {}'.format(n.x, n.y, n.z, f.area * 100.0, ext))
                    else:
                        others += 1
                L += cyls
                L += planes
                L.append('  other faces: {}'.format(others))

        L.append('')
        L.append('== Sketch dimensions ==')
        for comp in comps:
            for i in range(comp.sketches.count):
                sk = comp.sketches.item(i)
                L.append('  Sketch "{}" (component {}):'.format(sk.name, comp.name))
                for j in range(sk.sketchDimensions.count):
                    d = sk.sketchDimensions.item(j)
                    try:
                        L.append('    {} : {}'.format(d.parameter.name, d.parameter.expression))
                    except Exception:
                        pass
        fn = os.path.join(HW, 'measure_{}.txt'.format(''.join(ch if ch.isalnum() or ch in '-_' else '_' for ch in doc)))
        with open(fn, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(L))
        ui.messageBox('Measured "{}". Report written to:\n{}'.format(doc, fn))
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
