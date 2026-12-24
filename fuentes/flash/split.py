from pathlib import Path
import FreeCAD,Part,MeshPart
import trimesh
from pathlib import Path
for n,h in [(3,17),(8,3.6),(9,3.6),(4,4)]:
 f=next(Path('modelos/Imprimir').glob(f'{n:02}*.step'))
 s=Part.read(str(f))
 plane=Part.makeBox(300,300,50,FreeCAD.Vector(-150,-150,h))
 a,b=s.cut(plane).removeSplitter(),s.common(plane)
 assert a.isValid() and b.isValid() and len(a.Solids)==1 and abs(a.Volume+b.Volume-s.Volume)<0.01
 for idx,g in enumerate([a,b]):
  fn=str(Path(__file__).resolve().parent)+'/'+str(n)+'_'+str(idx)+'.stl'
  MeshPart.meshFromShape(Shape=g,LinearDeflection=.019,AngularDeflection=.1,Relative=False).write(fn)
  t=trimesh.load(fn);print(fn,t.is_volume,t.bounds, len(g.Solids),flush=True);assert t.is_volume
