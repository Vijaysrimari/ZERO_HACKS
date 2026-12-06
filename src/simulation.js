
document.querySelector('header').style.display='none';
document.querySelector('aside').style.display='none';
document.querySelector('main').style.cssText='display:block;height:100vh';
stage.style.cssText='width:100vw;height:100vh';
document.body.classList.add('export-mode');
for(const i of [0,1]){meshes[i].material.transparent=true;meshes[i].material.needsUpdate=true;}
const hud=document.createElement('div');
hud.style.cssText='position:fixed;inset:0;pointer-events:none;font-family:Segoe UI;color:#173e4e';
hud.innerHTML='<div style="position:absolute;left:42px;top:28px;font-size:16px;letter-spacing:3px">SKYREACH / DIGITAL ENGINEERING DEMO</div><div id="question" style="position:absolute;left:42px;top:65px;font-size:32px;font-weight:650"></div><div id="detail" style="position:absolute;left:42px;bottom:95px;font-size:23px;background:#fffffff0;padding:16px 22px;border-radius:8px"></div><div style="position:absolute;left:42px;bottom:62px;font-size:14px;background:#fffffff0;padding:4px 8px;border-radius:4px">Rigid-body motion and slicer evidence · Physical grip, retention and strength await testing</div><div id="controls" style="pointer-events:auto;position:absolute;bottom:16px;left:42px;right:42px;display:flex;gap:16px"><button id="play">Pause</button><input id="seek" type="range" min="0" max="58" step="0.01" style="width:80%"><span id="stamp"></span></div>';
document.body.appendChild(hud);
function solidBox(size,position,color){
 const m=new THREE.Mesh(new THREE.BoxGeometry(...size),new THREE.MeshStandardMaterial({color,roughness:.8}));
 m.position.set(...position);m.castShadow=true;m.receiveShadow=true;scene.add(m);return m;
}
const desk=solidBox([400,600,23],[-200,0,-11.5],0xb68d62);
const grain=document.createElement('canvas');grain.width=512;grain.height=128;
const ctx=grain.getContext('2d');ctx.fillStyle='#c59d72';ctx.fillRect(0,0,512,128);
for(let i=0;i<128;i++){ctx.strokeStyle='rgba(85,50,25,'+(0.03+(i%7)*.008)+')';ctx.beginPath();ctx.moveTo(0,i);ctx.bezierCurveTo(140,i+3,310,i-4,512,i);ctx.stroke();}
desk.material.map=new THREE.CanvasTexture(grain);desk.material.map.colorSpace=THREE.SRGBColorSpace;
const phone=new THREE.Group();scene.add(phone);
const shell=solidBox([9,74,150],[178.5,0,127],0x172b36);scene.remove(shell);phone.add(shell);
const screen=solidBox([.3,68,139],[183.15,0,127],0x80c8de);scene.remove(screen);phone.add(screen);
const grav=new THREE.ArrowHelper(new THREE.Vector3(0,0,-1),new THREE.Vector3(178.5,0,127),48,0xdc6545,9,5);scene.add(grav);
const bed=solidBox([250,210,2],[125,105,-1],0x45565d);bed.visible=false;
const grid=new THREE.GridHelper(250,25,0x9db4bd,0x6b8089);grid.rotation.x=Math.PI/2;grid.position.set(125,105,.1);scene.add(grid);grid.visible=false;
const frameMesh=new THREE.Mesh(meshes[0].geometry.clone(),meshes[0].material.clone());scene.add(frameMesh);
const supportObjects=orientationData.map(row=>{
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(row.support_lines,3));
 const line=new THREE.LineSegments(g,new THREE.LineBasicMaterial({color:0xd76a37,transparent:true,opacity:.65}));
 scene.add(line);return line;
});
const easing=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
const phase=(t,a,b)=>easing((t-a)/(b-a));
function poseAngle(deg){
 const q=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),deg*Math.PI/180);
 const pivot=new THREE.Vector3(132,0,35),offset=pivot.clone().sub(pivot.clone().applyQuaternion(q));
 meshes[3].quaternion.copy(q);meshes[3].position.copy(offset);
 phone.quaternion.copy(q);phone.position.copy(offset);
 const rad=deg*Math.PI/180;
 for(const i of [5,7]){meshes[i].position.x+=22*Math.sin(rad);meshes[i].position.z+=22*(Math.cos(rad)-1);}
 grav.position.copy(new THREE.Vector3(178.5,-57,127).applyQuaternion(q).add(offset));
}
window.simulationFrame=function(t){
 t=Math.min(58,Math.max(0,t));
 for(const m of meshes){m.visible=true;m.position.set(0,0,0);m.quaternion.identity();}
 for(const i of [0,1]){meshes[i].material.opacity=t>=6&&t<11?.18:1;meshes[i].material.depthWrite=!(t>=6&&t<11);}
 phone.position.set(0,0,0);phone.quaternion.identity();phone.visible=false;grav.visible=false;
 desk.visible=t<34||t>=49;desk.scale.y=t>=6&&t<11?.5:1;desk.position.y=t>=6&&t<11?150:0;bed.visible=t>=34&&t<49;grid.visible=bed.visible;
 frameMesh.visible=bed.visible;supportObjects.forEach(o=>o.visible=false);
 ground.visible=false;yaw=-1.0;elevation=.28;span=340;pan.set(10,0,30);
 let question='',detail='';
 if(t<19){
   question='Can I install it as shown?';
   const mount=80*(1-phase(t,1,5)),wedge=16*(1-phase(t,6,10)),pin=-30*(1-phase(t,11,15));
   meshes.forEach(m=>m.position.x+=mount);
   meshes[1].position.y=wedge;meshes[2].position.z=-wedge/10;meshes[8].position.x+=pin;
   phone.visible=t>16;phone.position.z=65*(1-phase(t,16,18.5));
   detail=t<6?'Slide the preassembled saddle over the 23 mm desk':t<11?'Cutaway · sideways wedge travel raises the pressure shoe':t<16?'Insert the horizontal lock below the desk':'Sampled installation path passed · nominal contact achieved';
   if(t>5&&t<16){pan.set(-100,0,-50);span=190;yaw=-2.05;elevation=-.15;}
 }else if(t<34){
   question='What keeps the phone seated when tilted?';
   let deg=t<22?0:t<25?-20*phase(t,22,24):t<28?-20:-20-20*phase(t,29,31);
   poseAngle(deg);
   // Remove the phone and locking components while the cradle is repositioned.
   const moving=(t>=21&&t<25)||(t>=27&&t<31);
   const cycle=t<27?t-19:t-27;
   const lift=phase(cycle,0,.6)*(1-phase(cycle,5.8,6.8));
   const withdraw=phase(cycle,.9,1.5)*(1-phase(cycle,5.1,5.5));
   const keeperLift=phase(cycle,.6,.9)*(1-phase(cycle,5.5,5.8));
   meshes[5].position.y+=90*withdraw;
   meshes[7].position.z+=24*keeperLift;
   phone.visible=lift<.99;
   phone.position.add(new THREE.Vector3(0,0,170*lift).applyQuaternion(phone.quaternion));
   grav.visible=lift<.01;
   pan.set(60,0,65);span=320;yaw=-1.3;elevation=.18;
   detail=moving?'Support cradle · remove phone and index pin · reposition':t<25?'Rearward tilt seats the phone against the backrest':'Backrest, lower lip and side rails locate the phone · 20° / 40°';
 }else if(t<49){
   question='Why this print orientation?';
   meshes.forEach(m=>m.visible=false);phone.visible=false;
   const side=t>=41,index=side?0:1,row=orientationData[index];
   frameMesh.quaternion.identity();frameMesh.position.set(0,0,0);
   if(side)frameMesh.rotation.x=Math.PI/2;
   frameMesh.updateMatrixWorld(true);
   const bb=new THREE.Box3().setFromObject(frameMesh),c=bb.getCenter(new THREE.Vector3());
   frameMesh.position.set(125-c.x,105-c.y,-bb.min.z);
   supportObjects[index].visible=!(t>=38&&t<41);
   pan.set(67,105,-5);span=305;yaw=-1.0;elevation=.65;
   detail=(side?'Selected side orientation':'Upright alternative')+' · '+row['filament used [g]']+' g · '+row['estimated printing time (normal mode)']+'<br><span style="font-size:17px">'+(side?'Truss webs lie in the layer plane. Orange lines are actual support toolpaths.':'Orange support toolpaths show surfaces that need support during printing.')+'</span>';
   if(t>=38&&t<41)detail='Supports hidden · suspended layers would print into open space<br><span style="font-size:17px">Predicted risk: sagging surfaces and impaired fit. Physical failure has not been tested.</span>';
 }else{
   question='Digital checks passed. Ready for fitting trials.';
   poseAngle(-20);phone.visible=true;grav.visible=true;
   pan.set(15,0,35);span=340;yaw=-1.0+(t-49)*.035;
   detail='9 valid solids · 25 sampled motion states · 3 indexed positions<br><span style="font-size:17px">Confirm grip, pin retention, layer strength and creep on a physical print.</span>';
 }
 document.querySelector('#question').textContent=question;
 document.querySelector('#detail').innerHTML=detail;
 document.querySelector('#seek').value=t;document.querySelector('#stamp').textContent=t.toFixed(1)+' / 58 s';
 draw();
};
let playing=true,start=performance.now(),position=0;
document.querySelector('#play').onclick=()=>{playing=!playing;start=performance.now();document.querySelector('#play').textContent=playing?'Pause':'Play';};
document.querySelector('#seek').oninput=e=>{position=Number(e.target.value);start=performance.now();simulationFrame(position);};
function animate(now){if(playing&&!window.captureMode){let t=position+(now-start)/1000;if(t>58){position=0;start=now;t=0;}simulationFrame(t);}requestAnimationFrame(animate);}
resize();requestAnimationFrame(animate);window.simulationReady=true;
