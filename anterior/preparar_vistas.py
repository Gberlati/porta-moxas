"""Generar las mallas temporales de acero para las vistas y el HTML. No imprimir."""
import FreeCAD, Part, MeshPart
from pathlib import Path
tmp=Path('/tmp/moxa-fc')
tmp.mkdir(exist_ok=True)
for f in Path('modelos/Acero').glob('*.step'):
    a=Part.read(str(f))
    MeshPart.meshFromShape(Shape=a,LinearDeflection=.025,AngularDeflection=.1,Relative=False).write(str(tmp/(f.stem+'.stl')))
