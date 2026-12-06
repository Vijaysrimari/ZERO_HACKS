document.querySelector('header').style.display = 'none';
document.querySelector('aside').style.display = 'none';
document.querySelector('main').style.cssText = 'display:block;height:100vh';
stage.style.cssText = 'width:100vw;height:100vh';
document.body.classList.add('export-mode');
ground.visible = false;
renderer.setClearColor(0xe8edf0, 1);
const overlay = document.createElement('div');
overlay.style.cssText = 'position:fixed;inset:0;pointer-events:none;font-family:Segoe UI;color:#173e4e';
overlay.innerHTML = '<div style="position:absolute;left:64px;top:44px;font-size:24px;letter-spacing:5px">SKYREACH</div><div id="usage-title" style="position:absolute;left:64px;top:90px;font-size:40px;font-weight:600"></div><div id="usage-caption" style="position:absolute;left:64px;bottom:85px;padding:16px 24px;background:#ffffffed;border-radius:10px;font-size:27px"></div><div style="position:absolute;left:64px;bottom:40px;background:#ffffffed;padding:5px 10px;font-size:18px">Animated use concept · Physical performance awaits testing</div>';
document.body.appendChild(overlay);
function material(color) { return new THREE.MeshStandardMaterial({color, roughness:.75}); }
const skin = material(0xc58f6e), shirt = material(0x496c78), trousers = material(0x293a46);
function box(size, position, color) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(...size), material(color));
  mesh.position.set(...position); mesh.castShadow=true; mesh.receiveShadow=true; scene.add(mesh); return mesh;
}
function oval(scale, position, mat, parent=scene) {
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1,32,24),mat);
  mesh.scale.set(...scale);mesh.position.set(...position);mesh.castShadow=true;parent.add(mesh);return mesh;
}
function limb(a,b,radius,mat) {
  const start=new THREE.Vector3(...a), end=new THREE.Vector3(...b);
  const mesh=new THREE.Mesh(new THREE.CylinderGeometry(radius,radius,start.distanceTo(end),24),mat);
  mesh.position.copy(start).add(end).multiplyScalar(.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),end.sub(start).normalize());
  mesh.castShadow=true;scene.add(mesh);return mesh;
}
box([520,660,23],[-260,0,-11.5],0xc89f76);
for(const x of [-465,-55]) for(const y of [-240,280]) box([30,30,650],[x,y,-348],0x54616a);
box([1800,1800,10],[-100,0,-680],0xd9dddf);
box([330,300,45],[-260,-700,-420],0x3c535e);
box([320,40,350],[-260,-835,-245],0x3c535e);
oval([145,100,195],[-260,-695,-135],shirt);
oval([125,85,65],[-260,-695,-335],trousers);
for(const x of [-350,-170]) {
  limb([x,-665,-350],[x,-485,-430],53,trousers);
  limb([x,-485,-430],[x,-525,-620],38,trousers);
  oval([48,90,28],[x,-495,-642],material(0x26323a));
}
limb([-260,-690,20],[-260,-685,100],35,skin);
const head=new THREE.Group();head.position.set(-260,-685,170);scene.add(head);
oval([65,60,85],[0,0,0],skin,head);
oval([67,58,45],[0,-8,58],material(0x302823),head);
oval([15,20,17],[0,58,-5],skin,head);
for(const x of [-25,25]) {
  oval([11,5,8],[x,53,19],material(0xf5f4ed),head);
  oval([4,3,5],[x,58,19],material(0x26333b),head);
}
oval([19,4,3],[0,56,-34],material(0x794b40),head);
const hands=[];
for(const [shoulder,elbow,wrist] of [
  [[-395,-680,15],[-385,-510,-60],[-315,-350,12]],
  [[-125,-680,15],[-135,-510,-60],[-205,-350,12]]
]) {
  limb(shoulder,elbow,43,shirt);limb(elbow,wrist,25,skin);
  const hand=new THREE.Group();hand.position.set(...wrist);scene.add(hand);
  oval([32,42,14],[0,10,0],skin,hand);
  for(let i=0;i<4;i++) oval([6,26,6],[-22+i*14,42,0],skin,hand);
  hands.push(hand);
}
box([245,165,7],[-260,-245,4],0x4a5157);
for(let row=0;row<5;row++) for(let col=0;col<11;col++) box([16,12,2],[-359+col*20,-293+row*18,9],0xc4cbd0);
box([240,7,145],[-260,-160,80],0x36454e);
box([221,1,126],[-260,-164,80],0x9bb8c3);
for(let row=0;row<6;row++) box([130-(row%3)*20,1,3],[-277,-165,120-row*14],0xe4eff2);
box([105,140,2],[-420,-130,2],0xf2eee5);
limb([-460,-170,6],[-390,-95,6],3,material(0xb67d40));
const phone=new THREE.Group();scene.add(phone);
for(const [size,pos,color] of [[[9,74,150],[178.5,0,127],0x182e3b],[[.4,68,139],[183.2,0,127],0x87c5d3]]) {
  const mesh=box(size,pos,color);scene.remove(mesh);phone.add(mesh);
}
for(let row=0;row<6;row++) {
  const mesh=box([.5,48,3],[183.6,0,173-row*15],0xe9f6f8);scene.remove(mesh);phone.add(mesh);
}
const pivot=new THREE.Vector3(132,0,35);
const rotation=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),-20*Math.PI/180);
const offset=pivot.clone().sub(pivot.clone().applyQuaternion(rotation));
meshes[3].quaternion.copy(rotation);meshes[3].position.copy(offset);
phone.quaternion.copy(rotation);phone.position.copy(offset);
for(const i of [5,7]) meshes[i].position.set(22*Math.sin(-20*Math.PI/180),0,22*(Math.cos(-20*Math.PI/180)-1));
// Mount on the front edge so both screens face the seated person.
const mountedAssembly = new THREE.Group();
scene.add(mountedAssembly);
for(const mesh of meshes) mountedAssembly.add(mesh);
mountedAssembly.add(phone);
mountedAssembly.rotation.z = -Math.PI/2;
mountedAssembly.position.set(-65,-330,0);
window.usageFrame=function(t) {
  const looking=t>=8&&t<16;
  const blend=Math.min(1,Math.max(0,(t-8)/1.5))*Math.min(1,Math.max(0,(16-t)/1.5));
  head.rotation.z=-.70*blend;head.rotation.x=-.15*(1-blend);
  hands.forEach((hand,i)=>{hand.position.z=12+(looking?0:2.3*Math.sin(t*8+i*2));});
  if(t<8) {
    yaw=-1.05;elevation=.48;span=1200;pan.set(-300,-360,-180);
    document.querySelector('#usage-title').textContent='A screen within reach. Room to work.';
    document.querySelector('#usage-caption').textContent='Type and take notes with the phone supported beside the desk.';
  } else if(t<16) {
    yaw=-1.05;elevation=.40;span=760;pan.set(-290,-470,0);
    document.querySelector('#usage-title').textContent='Look up. Follow the next step.';
    document.querySelector('#usage-caption').textContent='The backward cradle tilt presents instructions while the backrest supports the phone.';
  } else {
    yaw=-.85;elevation=.44;span=1200;pan.set(-300,-360,-180);
    document.querySelector('#usage-title').textContent='Keep working with both hands free.';
    document.querySelector('#usage-caption').textContent='An all-printed desk-edge perch for a focused workspace.';
  }
  draw();
};
resize();usageFrame(0);window.usageReady=true;
