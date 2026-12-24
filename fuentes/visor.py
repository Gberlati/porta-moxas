import os
from pathlib import Path
import base64,json,io
from PIL import Image
def b64(w):return base64.b64encode(w).decode()
def jpg(f):
    buf=io.BytesIO()
    Image.open('vistas/'+f+'.png').convert('RGB').save(buf,'JPEG',quality=85)
    return 'data:image/jpeg;base64,'+b64(buf.getvalue())
tmp=Path('/tmp/moxa-fc')
p=[b64(f.read_bytes()) for f in sorted(Path('modelos/Imprimir').glob('*.stl'))]
h="""<!doctype html><html lang="es"><meta charset="utf-8"><title>El taller del dragón</title><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}body{margin:0;color:#48291b;background:#f9f6ee;font:16px system-ui;display:flex;flex-direction:column;height:100dvh}header,footer{padding:18px 5vw;display:flex;gap:12px;flex-wrap:wrap;align-items:center;justify-content:space-between}h1{font:normal clamp(26px,3vw,46px) Georgia;margin:0}
button{cursor:pointer;color:inherit;border:1px solid #5e301e;background:transparent;padding:10px 15px;border-radius:30px;font-size:14px}.active{color:#fff9ec;background:#5e301e}#stage{position:relative;flex:1;min-height:240px;overflow:hidden;background:radial-gradient(#f7f2e6,#ddd5c8)}canvas{cursor:grab;display:block}canvas:active{cursor:grabbing}#foto{width:100%;height:100%;object-fit:contain;position:absolute}input{accent-color:#966425;width:clamp(120px,23vw,310px);vertical-align:middle}#label{display:inline-block;min-width:63px;text-align:right}#info{max-width:520px;font-size:15px}small{color:#746348;font-size:13px;display:block;margin-top:6px}#slide{font-size:14px;font-weight:600}nav{display:flex;gap:6px;flex-wrap:wrap}
#toolbox{padding:9px 5vw;background:#ede5d7;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px} #colors label,#stack{font-size:14px;margin-right:14px;white-space:nowrap}
select{background:#fffcf6;color:#48291b;padding:6px 9px;border:1px solid #c7bba7;border-radius:7px;font-size:14px}
i{display:inline-block;border-radius:50%;vertical-align:middle;width:17px;height:17px;box-shadow:inset 0 0 0 1px #0002;margin:0 6px}input[type=checkbox]{width:auto}#colors:not([hidden]){display:flex;flex-wrap:wrap;gap:8px}
@media(max-width:620px){button{padding:7px 10px;font-size:12px}header,footer{padding:10px 3vw}#toolbox{padding:8px 3vw}#colors label{font-size:12px;margin:0}select{font-size:12px;padding:5px}#stage{min-height:270px}}
</style>
<header><div><h1>El taller del dragón</h1><small id="help">Arrastrá para girar · Usá la rueda para acercarte</small></div><nav><button id="cofre" class="active">Cofre</button><button id="taller">Taller</button><button id="botes">Botes</button><button id="molde">Molde</button><button id="reset">Restablecer</button></nav></header>
<div id="toolbox"><div id="colors"><label>Base<i id="chip1"></i><select id="base"><option value="0">Marrón</option><option value="1">Beige</option><option value="2">Negro</option><option value="3">Plateado</option><option value="4">Celeste</option><option value="5">Amarillo</option></select></label><label>Relieve<i id="chip2"></i><select id="accent"><option value="0">Marrón</option><option value="1">Beige</option><option value="2">Negro</option><option value="3">Plateado</option><option value="4">Celeste</option><option value="5">Amarillo</option></select></label></div><label id="stack" hidden><input id="stored" type="checkbox"> Mostrar moldes guardados</label></div>
<div id="stage"><img id="foto" alt="Vista del conjunto" src="POSTER"></div>
<footer><div id="info"></div><label id="slide"><span id="action">Cajón</span> <input id="slider" type="range" min="0" max="152" value="0"><span id="label">0 mm</span></label></footer>""".replace('POSTER',jpg('Cofre'))
h+='<script>const pieces='+json.dumps(p)+', posters='+json.dumps([jpg(f) for f in ['Cofre','Abierto','Interior','Frascos','Molde','Guardado']])+';</script>'
h+='<!--'+(Path(os.getenv('NODE_PATH','node_modules'))/'three/LICENSE').read_text()+'--><script>'+(tmp/'visor.js').read_text().replace('</script','<\\/script')+'</script></html>'
Path('Dragon.html').write_text(h)
