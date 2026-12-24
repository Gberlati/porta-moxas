"""FreeCAD 1.1+ / OCCT. Ejecutar desde la raíz del proyecto, en milímetros."""
import FreeCAD as App, Part, MeshPart
from pathlib import Path
from dragon import dragon, lotus, line, dot, ring, fill, union_all
from math import sqrt
import json,sys
V=App.Vector
O=V(0,0,0)
Z=V(0,0,1)
W,D,H=219.6,154.,41.
wall,base,clear=3.6,2.6,.5
dw,dd,dh=W-2*(wall+clear),D-wall,H-base-1.
front,back,side,bottom,rib=4.2,2.4,2.4,2.4,2.
lane=(dd-front-back-3*rib)/4
ys=[-dd/2+front+lane/2+(lane+rib)*i for i in range(4)]
lid_t,emboss=4.,.8
root=Path('modelos')
report={}
def block(w,d,h,z=0,x=0,y=0):
    return Part.makeBox(w,d,h,V(x-w/2,y-d/2,z))
def rounded(w,d,h,r,z=0,x=0,y=0):
    s=block(w,d,h,z,x,y)
    return s.makeFillet(r,[e for e in s.Edges if e.BoundBox.ZLength>h-.01])
def chamfer(s,z,c):
    return s.makeChamfer(c,c*(.79 if z==0 else 1),[e for e in s.Edges if abs(e.BoundBox.ZMin-z)<.001 and abs(e.BoundBox.ZMax-z)<.001])
def cp(s,x=0,y=0,z=0,a=0):
    s=s.copy()
    if a:s.rotate(O,V(1,0,0),a)
    s.translate(V(x,y,z))
    return s
def trace(g,z,t,dx=0,dy=0):
    def wire(loop):return Part.makePolygon([V(x+dx,dy-y,z) for x,y in loop.coords])
    def solid(p):
        f=Part.makeFace([wire(p.exterior)]+[wire(h) for h in p.interiors],"Part::FaceMakerBullseye")
        return f.extrude(V(0,0,t))
    return [solid(p) for p in g.geoms]
def lid():
    board=chamfer(rounded(W-4.2,D-4.2,lid_t,4.2),lid_t,1.2)
    frame=rounded(W-10,D-10,emboss,7,lid_t).cut(rounded(W-12.8,D-12.8,emboss,5.6,lid_t))
    return board.fuse([frame]+trace(dragon(),lid_t,emboss,-100.7,66))
def body():
    b=chamfer(rounded(W,D,H,3.4),0,1.2)
    b=b.cut(block(W-2*wall,D+2,H,base,y=-wall-1))
    cuts=[Part.makeCylinder(2.5,H,V(i*(W/2+1.75),j*6,0)) for i in (-1,1) for j in range(-11,12)]
    return b.cut(Part.Compound(cuts))
def drawer():
    s=chamfer(rounded(dw,dd,dh,3.5),0,.45)
    s=s.cut(rounded(dw-2*side,dd-front-back,dh,2.2,bottom,y=(front-back)/2))
    cuts=[Part.makeCylinder(2.8,dh,V(i*j*6,-dd/2-1.85,0)) for j in range(4,17) for i in [-1,1]]
    s=s.cut(Part.Compound(cuts))
    stops=[]
    for j in range(3):
        for x in (-65,65):
            p=rounded(55,rib,6.4,.98,bottom,x,(ys[j]+ys[j+1])/2)
            stops.append(chamfer(p,bottom+6.4,.5))
    return s.fuse(stops)
def knob():
    # Cono a menos de 45 grados respecto de la vertical.
    s=Part.makeCylinder(9,7).fuse(Part.makeCone(9,15,6.6,V(0,0,7))).fuse(Part.makeCylinder(15,3.4,V(0,0,13.6)))
    return chamfer(s,17,.7).fuse(trace(lotus(),17,.8))
def save(s,name,folder=None):
    path=root/(folder or '')/name
    print(name,'validando',flush=True)
    assert s.isValid() and s.Volume>0
    if folder: assert len(s.Solids)==1
    s.exportStep(str(path)+'.step')
    a=Part.read(str(path)+'.step')
    assert a.isValid() and len(a.Solids)==len(s.Solids)
    assert abs(s.Volume-a.Volume)<.01
    bb=a.optimalBoundingBox()
    report[name]=dict(solidos=len(a.Solids),volumen_mm3=round(a.Volume,2),mm=[round(n,3) for n in [bb.XLength,bb.YLength,bb.ZLength]],reimportado=True)
    if folder=='Imprimir':
        mesh=MeshPart.meshFromShape(Shape=a,LinearDeflection=.025,AngularDeflection=.12,Relative=False)
        mesh.write(str(path)+'.stl')
    return a
def test(parts):
    for i,a in enumerate(parts):
        for b in parts[i+1:]:
            if a.BoundBox.intersect(b.BoundBox):
                assert a.common(b).Volume<1e-5, (a.BoundBox,b.BoundBox)
# La tabla descansa en un escalón con 0,5 mm de holgura por lado.
seat, ledge, deck=80.8,2.,2.8
tray_h=seat+ledge
pot_y,pot_x=0.,55.3
pot_depth, channel_z, shelf_z=139.6,46.2,55.
form_y=35.0
form_h=18.4
bores=[(-20,9),(11.5,15)]
def workshop():
    out=chamfer(rounded(W,D,tray_h,5.6),0,1.1)
    well=rounded(W-7.6,D-7.6,tray_h,3.8,deck)
    rim=rounded(W-3.2,D-3.2,4,3.8,seat)
    s=out.cut(well).cut(rim)
    # Cuatro tomas para el contenido y dos medias lunas para la tapa.
    for y,r,z in [(-36,21,58),(36,21,58)]:
        s=s.cut(Part.makeCylinder(r,240,V(-120,y,z),V(1,0,0)))
        s=s.cut(block(240,2*r,50,z,y=y))
    s=s.cut(Part.makeCylinder(21,180,V(0,-90,seat+10.4),V(0,1,0)))

    # Mantener 1,6 mm en el borde superior aun con acanaladuras.
    flutes=[Part.makeCylinder(2.5,seat-1.6,V(i*(W/2+1.80),j*6,-.1)) for i in (-1,1) for j in range(-11,12)]
    # Remate inclinado en cada estría.
    flutes=[u.fuse(Part.makeCone(2.5,1.6,1.2,V(u.BoundBox.Center.x,u.BoundBox.Center.y,seat-1.7))) for u in flutes]
    s=s.cut(Part.Compound(flutes))
    return s.fuse(rounded(12,133,12,4,deck))
def mold():
    s=chamfer(rounded(206,66,form_h,2.5),0,.65)
    for y,r in bores:
        s=s.cut(Part.makeCylinder(r,212,V(-106,y,form_h),V(1,0,0)))
    # Dos copias se enfrentan tras voltear una alrededor del eje Y.
    peg=rounded(9,4.2,3,1.5,form_h,83,-7.25)
    s=s.fuse(chamfer(peg,form_h+3,.9))
    s=s.cut(rounded(10,5.2,4,2,form_h-3.6,-83,-7.25))
    # Marcas de centímetro sobre el borde posterior. Cada 5 cm, marca larga.
    marks=[block(1.2 if i%5==0 else 1,3.6 if i%5==0 else 2.1,1.2,form_h-.8,i*10,29.7) for i in range(-10,11)]
    return s.cut(Part.Compound(marks))
def rail(w1,w2,z,h,ymin,ymax):
    t=[V(x,ymin,k) for x,k in [(-w1/2,z),(w1/2,z),(w2/2,z+h),(-w2/2,z+h),(-w1/2,z)]]
    return Part.Face(Part.makePolygon(t)).extrude(V(0,ymax-ymin,0))
def pot():
    # La corredera se mueve bajo dos largueros. Los moldes apoyan en esos
    # largueros sin ejercer presión sobre el relieve ni el tirador.
    s=chamfer(rounded(96,pot_depth,shelf_z,4),0,.8)
    s=s.cut(rounded(85.6,pot_depth-6,shelf_z+1,3.2,2.4))
    s=s.cut(rail(92,86,channel_z,4,-pot_depth/2-2,pot_depth/2-3))
    # Continuar el perfil hasta la coronación, sin peanas ni repisas finas.
    return s.cut(block(86,pot_depth-1,7,channel_z+4,y=-2.5)).removeSplitter()
def symbol(seed):
    if seed:
        strokes=[line('M-15 13 Q-3 8 10 -12',2.4)]
        for path in ['M-8 9 Q-17 5 -17 -6 Q-6 -1 -8 9','M-1 4 Q-7 -5 -3 -13 Q3 -6 -1 4',
                     'M6 -6 Q7 -16 18 -17 Q16 -8 6 -6','M2 0 Q12 -6 20 -1 Q12 5 2 0',
                     'M-7 8 Q5 4 13 11 Q3 15 -7 8']:
            strokes.append(fill(path))
    else:
        strokes=[dot(8,-9,6.7),line('M-24 2 Q-13 -8 1 2 Q12 10 24 2',2.2),
                 line('M-22 10 Q-11 2 0 9 Q12 17 22 10',2.2),line('M-17 -11 L-7 -11',2)]
    return union_all(strokes).buffer(.28).buffer(-.28).simplify(.085)
def slider(seed=False):
    s=rail(90.8,85.4,0,3.6,-68.15,68.15)
    g=symbol(seed)
    if g.geom_type=='Polygon':
        from shapely import MultiPolygon
        g=MultiPolygon([g])
    lip=rounded(34,4.2,3.6,2,3.6,0,-60.5)
    return s.fuse(trace(g,3.6,1.,0,4.)+[chamfer(lip,7.2,.8)])
def upper(p):
    a=p.copy()
    a.rotate(O,V(0,1,0),180)
    return cp(a,z=2*form_h)
def parts():
    recipes=[(body,'01_Caja'),(drawer,'02_Cajon'),(knob,'03_Loto'),(lid,'04_Dragon'),(workshop,'05_Taller'),
             (mold,'06_Molde_x2'),(pot,'07_Bote_x2'),(slider,'08_Dunas'),(lambda:slider(True),'09_Brote')]
    return [save(fn(),n,'Imprimir') for fn,n in recipes]
def assemble(shapes):
    b,d,k,l,t,m,p,dunes,sprout=shapes
    drawer_set=[cp(d,y=-wall/2,z=base),cp(k,y=-D/2,z=base+dh/2,a=90)]
    for stroke in (0,30,75,120,152):
        test([b]+[cp(q,y=-stroke) for q in drawer_set])
    for diam in (18,25,30,32):
        rolls=[Part.makeCylinder(diam/2,200,V(-100,y-wall/2,base+bottom+diam/2),V(1,0,0)) for y in ys]
        test([drawer_set[0]]+rolls)
        assert base+bottom+diam < H and dw-2*side>200
    print('Validando correderas y moldes')
    for cap in (dunes,sprout):
        for shift in [0,45,100,141]:test([p,cp(cap,y=-1.65-shift,z=channel_z)])
    pair=[m,upper(m)]
    test(pair)
    for y,r in bores:
        dummy=Part.makeCylinder(r,200,V(-100,y,form_h),V(1,0,0))
        test(pair+[dummy])
    stored=[cp(m,y=i*form_y,z=deck+shelf_z) for i in (-1,1)]
    tools=[]
    for x,cap in [(-pot_x,dunes),(pot_x,sprout)]:
        tools.extend([cp(p,x,pot_y,deck),cp(cap,x,pot_y-1.65,deck+channel_z)])
    for z in (0,10,45,85):
        for i in (0,2):
            test([t]+[cp(q,z=z) if j in (i,i+1) else q for j,q in enumerate(tools)])
    for form in stored:
        for i in (0,2): assert form.distToShape(tools[i])[0]<.001
        for z in (1,20,43): test([t,cp(form,z=z)])
    tools+=stored
    test([t,cp(l,z=seat)])
    assert max(s.BoundBox.ZMax for s in tools)<seat
    final=[b]+drawer_set+[cp(t,z=H)]+[cp(q,z=H) for q in tools]+[cp(l,z=H+seat)]
    test(final)
    report['ajuste']=dict(largo=dw-2*side,canal=round(lane,2),altura_interior=dh-bottom,holgura_lateral=clear,holgura_superior=1,diametros_probados=[18,25,30,32],aperturas_mm=[0,30,75,120,152],moldes=[18,30],carrera_corredera=[0,45,100,141],holgura_vertical=round(seat-max(s.BoundBox.ZMax for s in tools),2),volumen_interior_bote_ml=round(rounded(85.6,pot_depth-6,channel_z-2.4,3.2).Volume/1000,1))
    return Part.Compound(final)
def gen_step():
    return assemble(parts())
if __name__=='__main__':
    result=gen_step()
    save(result,'Taller_del_dragon')
    Path('control/solidos.json').write_text(json.dumps(report,indent=2))
    print(report)
