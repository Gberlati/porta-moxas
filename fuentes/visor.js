import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {STLLoader} from 'three/examples/jsm/loaders/STLLoader.js';
const get=s=>document.getElementById(s), stage=get('stage'), slider=get('slider'), label=get('label');
const scene=new T.Scene(), cold=new T.Group(), potSet=new T.Group(),molds=new T.Group(), drawer=new T.Group();
scene.add(cold,potSet,molds);cold.add(drawer);
const filament=[0x733b25,0xe5c294,0x1d1f24,0xb8c0ce,0x7bbfe6,0xffc220];
const primary=0, detail=1, paints=[];
function part(group,id,pos,role,cut){
 const bytes=Uint8Array.from(atob(pieces[id]),c=>c.charCodeAt(0));
 const geom=new STLLoader().parse(bytes.buffer),z=geom.attributes.position;
 const color=new T.BufferAttribute(new Float32Array(z.count*3),3);
 const layer=new Uint8Array(z.count/3);
 for(let i=0;i<z.count;i+=3)layer[i/3]=cut&&(z.getZ(i)+z.getZ(i+1)+z.getZ(i+2))>cut*3+.0001?1-role:role;
 paints.push(pair=>{
  for(let i=0;i<z.count;i+=3){
   const tint=pair[layer[i/3]];
   for(let k=0;k<3;k++)color.setXYZ(i+k,tint.r,tint.g,tint.b)
  }
  color.needsUpdate=true
 });
 geom.setAttribute('color',color);
 const obj=new T.Mesh(geom,new T.MeshStandardMaterial({vertexColors:true,roughness:.50,metalness:.10}));
 obj.position.set(...pos);group.add(obj);return obj;
}
part(cold,0,[0,0,0],primary);part(drawer,1,[0,-1.8,2.6],primary);part(drawer,2,[0,-77,21.3],primary,17).rotation.x=Math.PI/2;
const lid=part(cold,3,[0,0,121.8],primary,4);
part(cold,4,[0,0,41],primary);
const halves=[-35,35].map(y=>part(cold,5,[0,y,98.8],detail));
const slides=[];
for(const [x,n,role] of [[-55.3,7,detail],[55.3,8,primary]]){
 part(cold,6,[x,0,43.8],role);part(cold,n,[x,-1.65,90],role,3.6);
 part(potSet,6,[x,0,0],role);slides.push(part(potSet,n,[x,-1.65,46.2],role,3.6));
}
part(molds,5,[0,0,0],detail);
const press=part(molds,5,[0,0,36.8],detail);press.rotation.y=Math.PI;
scene.add(new T.HemisphereLight(0xfff9f4,0xd7e3ff,1.68));
for(let [x,y,z,p] of [[-180,-200,300,2.05],[160,130,220,.94],[80,-150,50,.55]]){const a=new T.DirectionalLight(0xfff4df,p);a.position.set(x,y,z);scene.add(a)}
let mode=0,renderer,controls,cam=new T.OrthographicCamera(-160,160,130,-130,.1,2200);cam.up.set(0,0,1);
function draw(){renderer?.render(scene,cam)}
const options=[
 ['cofre','Cajón',152,0,'Cuatro puros de hasta Ø32 × 200 mm. Solo para guardar en frío.'],
 ['taller','Cajón',152,30,'Las dos mitades del molde descansan sobre los bordes de los botes. Levantalas antes de retirarlos.'],
 ['botes','Apertura',141,46,'500 ml por bote. Dunas para arena limpia y fría. Brote para artemisa. Las tapas no son herméticas.'],
 ['molde','Separación',85,55,'Dos mitades idénticas, con canales de Ø18 y Ø30 mm y marcas cada centímetro.']
];
function size(){
 const w=stage.clientWidth,h=stage.clientHeight,d=+slider.value;
 renderer?.setSize(w,h);const span=Math.max([364+d*.29,364+d*.29,305+d*.33,252][mode],w/h*[304+d*.78,304+d*.78,237+d*.85,165+d*.85][mode]);
 cam.left=-span/2;cam.right=span/2;cam.top=span*h/w/2;cam.bottom=-cam.top;cam.updateProjectionMatrix();draw()
}
function change(reset=false){
 const option=options[mode];
 if(reset){slider.max=option[2];slider.value=option[3];}
 const d=+slider.value;
 cold.visible=mode<2;potSet.visible=mode===2;molds.visible=mode===3;
 lid.visible=mode===0;
 const stored=mode===1&&get('stored').checked;
 halves.forEach(o=>o.visible=mode===0||stored);
 get('stack').hidden=mode!==1;
 if(!renderer)get('foto').src=posters[stored?5:mode?mode+1:0];
 options.forEach(([id],i)=>get(id).classList.toggle('active',mode===i));
 get('info').textContent=option[4];
 get('action').textContent=option[1];
 drawer.position.y= -d;slides.forEach(o=>o.position.y=-1.65-d);press.position.z=36.8+d;
 label.textContent=d+' mm';
 if(controls){
  const next=new T.Vector3(0,mode===3?0:-6-d/2,mode<2?61:mode===2?26:18.4+d/2);
  cam.position.add(next).sub(controls.target);controls.target.copy(next);
  if(reset){cam.position.copy(next).add(new T.Vector3(165,-435,mode===1?602:397));cam.zoom=1;}
  controls.update()
 }
 size()
}
options.forEach(([id],n)=>get(id).onclick=()=>{mode=n;change(true)});
get('reset').onclick=()=>change(true);
get('stored').onchange=()=>change();
function tint(){
 const pair=['base','accent'].map(id=>new T.Color(filament[+get(id).value]));
 paints.forEach(fn=>fn(pair));
 get('chip1').style.background='#'+pair[0].getHexString();
 get('chip2').style.background='#'+pair[1].getHexString();
 draw()
}
get('base').onchange=get('accent').onchange=tint;
get('base').value=0;get('accent').value=5;tint();
slider.oninput=()=>change();
try{
 renderer=new T.WebGLRenderer({antialias:true,alpha:true});renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));stage.appendChild(renderer.domElement);
 controls=new OrbitControls(cam,renderer.domElement);controls.enablePan=false;controls.minZoom=.6;controls.maxZoom=6;controls.addEventListener('change',draw);
 get('foto').hidden=true;
}catch(e){renderer=null;controls=null;get('colors').hidden=true;get('help').textContent='Vistas guardadas · Marrón y amarillo';get('slide').hidden=true;get('reset').hidden=true;}
window.onresize=size;change(true)
