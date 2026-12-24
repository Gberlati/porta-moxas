"""Estudio de forma para taller de cerámica refractaria. Sin STL de impresión."""
from cofre import *
def cenicero():
    # Radios grandes y dos puentes de igual espesor que la pared.
    t=rounded(236,112,21,34).cut(rounded(224,100,24,28,6))
    t=t.makeFillet(2.1,[e for e in t.Edges if e.BoundBox.ZLength<.01])
    for x in [-38,38]:
        arch=rounded(7,95,32,3,6,x)
        for y in (-24,24):
            arch=arch.cut(Part.makeCylinder(17,12,V(x-6,y,42),V(1,0,0)))
        arch=arch.makeFillet(1.1,[e for e in arch.Edges if e.BoundBox.ZMin>24])
        t=t.fuse(arch)
    return t
def luna():
    points=[(0,0),(44,0),(44,6),(36,14),(36,69),(37,71),(37,76),(28,76),(28,9),(0,9),(0,0)]
    profile=Part.Face(Part.makePolygon([V(x,0,z) for x,z in points]))
    u=profile.revolve(O,Z,360)
    return u.makeFillet(2,[e for e in u.Edges if e.BoundBox.XLength>0 and e.BoundBox.ZMin not in (69,71)])
if __name__=='__main__':
    folder='Ceramica_opcional'
    basin=save(cenicero(),'Nube',folder)
    cup=save(luna(),'Luna',folder)
    for diameter in (18,25,30,32):
        rolls=[Part.makeCylinder(diameter/2,200,V(-100,y,25+diameter/2),V(1,0,0)) for y in (-24,24)]
        test([basin]+rolls)
        for rod in rolls:
            assert rod.distToShape(basin)[0]<.001
    # La vista muestra arena a 60 mm por encima del piso interior.
    report['capacidad_hasta_60_mm_ml']=round(3.14159*28**2*60/1000,1)
    report['diametros_probados']=[18,25,30,32]
    Path('control/ceramica.json').write_text(json.dumps(report,indent=2))
    tmp=Path('/tmp/moxa-fc')
    tmp.mkdir(exist_ok=True)
    for name,q in [('Luna',cup),('Nube',basin)]:
        MeshPart.meshFromShape(Shape=q,LinearDeflection=.02,AngularDeflection=.1,Relative=False).write(str(tmp/(name+'.stl')))
