"""Dibujo original para una sola pausa de color. Coordenadas en mm."""
from shapely import Point, LineString, Polygon, box, union_all
import numpy as np
from math import pi, sin, cos
import re

def curve(path):
    tokens=iter(re.findall('[MLCQZ]|[-.0-9]+',path))
    def p(): return np.array([float(next(tokens)),float(next(tokens))])
    data=[]
    for s in tokens:
        if s in 'ML': data.append(p())
        elif s=='Z':data.append(data[0])
        else:
            a,b,c=data[-1],p(),p()
            if s=='C': d=p()
            else: b,c,d=(a+2*b)/3,(2*b+c)/3,c
            for t in np.linspace(0,1,31)[1:]:
                u=1-t
                data.append(a*u**3+3*b*t*u*u+3*c*t*t*u+d*t**3)
    return np.array(data)
def fill(s): return Polygon(curve(s)).buffer(0)
def line(s,w=1.45): return LineString(curve(s)).buffer(w/2,quad_segs=6)
def dot(x,y,r): return Point(x,y).buffer(r)
def ring(x,y,r,w):return dot(x,y,r)-dot(x,y,r-w)
def star(x,y,r):return Polygon([(x+cos(i*pi/4)*r*(.37 if i%2 else 1),y+sin(i*pi/4)*r*(.37 if i%2 else 1)) for i in range(8)])
def clean(g):
    g=g.buffer(.34,quad_segs=4).buffer(-.68,quad_segs=4).buffer(.34,quad_segs=4).simplify(.105)
    return union_all([Polygon(p.exterior,[r for r in p.interiors if Polygon(r).area>1.1]) for p in g.geoms if p.area>1.15])

def dragon():
    spine=LineString(curve('M65 47 C82 65 51 81 69 96 C85 110 101 90 104 65 C108 30 126 19 145 31 C166 45 132 73 150 91 C166 107 186 90 177 69'))
    def xy(d,n):
        p=spine.interpolate(d)
        a=np.array(spine.interpolate(min(d+.55,spine.length)).coords[0])-np.array(spine.interpolate(max(d-.55,0)).coords[0])
        return np.array(p.coords[0])+n*np.array([a[1],-a[0]])/np.linalg.norm(a)
    def radius(d): return 11.6-7.4*(d/spine.length)**1.8
    def stripe(lo,hi):
        ds=np.linspace(0,spine.length,390)
        return Polygon([xy(d,radius(d)*lo) for d in ds]+[xy(d,radius(d)*hi) for d in ds[::-1]]).buffer(0)
    skin=stripe(-1,1)
    parts=[skin-skin.buffer(-1.6),stripe(-.58,-.44).buffer(.11)]
    for d in np.arange(7,spine.length-4,5.0):
        r=radius(d)
        parts.append(LineString([xy(d,-r*.93),xy(d-1.3,-r*.51)]).buffer(.58))
    scales=[]
    for d in np.arange(10,spine.length-12,7.1):
        r=radius(d)
        for o in ((-.18,.43) if r>7 else (.16,)):
            h=.31 if r>7 else .54
            t=d+(3.55 if o<0 else 0)
            scales.append(LineString([xy(t+3.3*sin(u),r*(o+h*cos(u))) for u in np.linspace(0,pi,12)]).buffer(.63,quad_segs=4))
    parts.append(union_all(scales)&stripe(-.52,.92))
    for d in np.arange(19,spine.length-26,8.4):
        r=radius(d)
        parts.append(Polygon([xy(d-3.8,r*.93),xy(d-.9,r+1.9),xy(d+6,r+min(5.5,r*.6)),xy(d+3.4,r+.9),xy(d+3.9,r*.92)]).buffer(.26))
    parts+= [fill('M175 79 C162 65 178 53 170 42 Q180 46 179 58 Q187 51 185 40 C199 56 182 61 181 79 Z')-line('M178 72 Q178 66 183 60',1.55),
             fill('M175 70 Q160 64 168 53 Q167 61 177 64 Z')]
    # Patas con garras de tres dedos
    def paw(s,claws):
        return union_all([line(s,6)-line(s,2.7)]+[line(k,2.25) for k in claws])
    foot=paw('M64 73 Q54 69 53 82 L38 89', ['M39 87 Q31 83 28 89','M39 89 Q32 90 32 97','M39 91 Q35 97 41 99'])
    rear=paw('M145 67 Q131 63 133 77 L124 91',['M125 90 Q117 88 116 94','M124 92 Q118 97 122 101','M126 92 Q124 101 131 99'])
    body=union_all(parts)-union_all([foot,rear]).buffer(1.05)
    body=body|foot|rear
    # Cuernos de ciervo, melena y barbas
    horns=union_all([line('M55 38 Q53 23 72 14',2.8),line('M59 25 Q55 23 56 17',2.3),
                     line('M62 38 C70 22 83 28 90 14',3),line('M75 26 L78 17',2.4)])
    mane=fill('M59 37 C67 32 79 37 88 26 Q86 36 76 39 Q86 43 96 35 Q93 46 80 47 Q86 53 94 48 Q88 60 76 55 Q82 64 77 70 L64 57 L56 48 Z')
    mane-=union_all([line('M66 39 Q72 41 79 36'),line('M67 43 Q76 48 86 43'),line('M67 47 Q73 52 80 52'),line('M65 50 L74 59')])
    face=fill('M30 51 Q28 44 37 46 L46 42 Q47 37 43 31 Q50 32 54 36 Q64 31 69 42 Q74 52 62 56 Q56 57 52 54 L41 56 L39 61 L36 56 Q30 56 30 51 Z')
    face-=union_all([dot(34,50,1.55),line('M47 44 Q55 37 63 41',1.6),fill('M48 46 Q53 43 60 44 Q55 52 48 46 Z'),line('M61 46 Q67 44 67 40'),line('M57 51 Q64 52 65 48')])
    face|=dot(53,45.4,1.32)
    jaw=fill('M35 65 Q45 67 51 56 L59 55 Q52 59 51 65 Q49 74 40 77 Q43 74 43 70 Q36 71 35 65 Z')
    whiskers=union_all([line('M40 53 C23 64 15 41 27 35 C37 30 41 40 34 41',1.55),
                       line('M33 54 C20 56 19 48 11 51',1.45),line('M49 66 Q49 75 38 80',1.5)])
    head=face|jaw|whiskers|mane|horns
    art=(body-head.buffer(1.1))|head
    # Perla, cintas de nube y estrellas
    art|=dot(21,70,6.3)|ring(21,70,10.35,1.45)
    for x,y,k in [(13,25,.88),(95,119,.65),(142,118,.94),(155,17,.55),(11,116,.75)]:
        path=curve('M0 0 L26 0 C35 0 35 -8 29 -8 Q26 -16 19 -12 Q16 -10 16 -7 C10 -11 7 -4 12 -4 L23 -4')
        art|=LineString(path*k+[x,y]).buffer(.8,quad_segs=5)
        art|=LineString([(x+4,y+3.6),(x+18,y+3.6)]).buffer(.68)
    for x,y,r in [(15,37,3),(47,19,3.6),(95,26,3.6),(108,14,2.8),(166,75,3),(183,21,4.3),(53,102,4),(123,111,3.4),(131,50,3.4),(17,91,2.6),(188,111,3.3),(87,76,3.8)]:
        art|=star(x,y,r).buffer(.29)
    for x,y in [(40,29),(88,65),(136,15),(179,30),(190,102),(85,118),(59,108),(128,56),(46,115),(11,83),(131,106)]:
        art|=dot(x,y,1.1)
    return clean(art)

def lotus():
    a=fill('M0 7 Q-6 1 0 -6 Q6 1 0 7Z')
    b=fill('M1 7 Q4 -1 10 -1 Q9 6 1 7 Z')
    from shapely.affinity import scale
    return (ring(0,0,13.35,1.8)| (a-a.buffer(-1.6)) | (b-b.buffer(-1.55))|scale(b-b.buffer(-1.55),xfact=-1,origin=(0,0)) | line('M-6 9 L6 9',1.65)).buffer(.38,quad_segs=4).buffer(-.72,quad_segs=4).buffer(.40,quad_segs=4).simplify(.065)
if __name__=='__main__':
    g=dragon()
    print(g.bounds,len(g.geoms),g.length)
    open('control/trazo.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 130" width="1200" height="780"><rect fill="#103e38" width="200" height="130"/>'+g.svg().replace('#66cc99','#edc77f').replace('opacity="0.6"','opacity="1"').replace('stroke-width="2.0"','stroke-width="0"').replace('stroke="#555555"','stroke="none"')+'</svg>')
