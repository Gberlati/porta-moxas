from dragon import dragon
from pathlib import Path
def path(p):
    return ' '.join('M'+' '.join('%.3f,%.3f'%pt for pt in r.coords)+'Z' for r in [p.exterior]+list(p.interiors))
trazo=' '.join(path(p) for p in dragon().geoms)
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
def lettering(t,y,size,font='lato/Lato-Regular',spacing=0,col='#48291b'):
    f=TTFont('/usr/share/fonts/truetype/'+font+'.ttf')
    glyphs=f.getGlyphSet()
    k=size/f['head'].unitsPerEm
    seq=[glyphs[f.getBestCmap()[ord(c)]] for c in t]
    x=1160-(sum(g.width*k for g in seq)+spacing*(len(seq)-1))/2
    pen=SVGPathPen(glyphs,ntos=lambda v:f'{v:.2f}')
    for g in seq:
        g.draw(TransformPen(pen,(k,0,0,-k,x,y)))
        x+=g.width*k+spacing
    return f'<path fill="{col}" d="{pen.getCommands()}"/>'
Path('Tarjeta.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="160mm" height="68mm" stroke="none" stroke-width="0" viewBox="0 0 1600 680">
<rect width="1600" height="680" fill="#fffbef"/>
<rect x="30" y="30" width="1540" height="620" rx="26" stroke="#b58c62" stroke-width="4" fill="none"/>
<g transform="translate(54,114) scale(3.45)"><path fill-rule="evenodd" fill="#733b25" d="{trazo}"/></g>
<path d="M765 160 V520" stroke="#b58c62" stroke-width="3"/>
{lettering('Para mamá',238,94,'liberation2/LiberationSerif-Italic')}
{lettering('Para esas manos que siempre',344,44)}
{lettering('me cuidaron.',400,44)}
{lettering('CON TODO MI AMOR',512,31,'lato/Lato-Bold',5,'#936425')}
</svg>''')
