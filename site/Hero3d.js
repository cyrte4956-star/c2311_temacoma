/* 3D-жалюзі на головному екрані */
(async () => {

const stage = document.querySelector('.bl3d-stage');
try {
const CDN = 'https://cdn.jsdelivr.net/npm/three@0.170.0';
const THREE = await import(CDN + '/+esm');
const { RoomEnvironment } = await import(CDN + '/examples/jsm/environments/RoomEnvironment.js/+esm');
const V = (x=0,y=0,z=0) => new THREE.Vector3(x,y,z);

const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
stage.append(renderer.domElement);

const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture;
scene.environmentIntensity = .75;
const sun = new THREE.DirectionalLight(0xfff4e6, 1.6);
sun.position.set(-6, 9, 12);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, {left:-10,right:10,top:12,bottom:-10,far:40});
sun.shadow.bias = -.0004;
scene.add(sun);
const camera = new THREE.PerspectiveCamera(28, 1, .1, 200);
const model = new THREE.Group();
scene.add(model);

/* Материалы */
const mat = (color, metalness, roughness, extra={}) =>
  new THREE.MeshPhysicalMaterial({color, metalness, roughness, ...extra});
const alu = mat(0x9ba2ab, .75, .34, {clearcoat:.3});
const rail = mat(0xa3a9b1, .8, .3);
const steel = mat(0xc9ccd0, 1, .25);
const plastic = mat(0x8d939a, .1, .5);
const white = mat(0xe4e6e8, 0, .4);
const cordMat = mat(0xd5d8dc, 0, .7);
const clear = mat(0xffffff, 0, .08, {transparent:true, opacity:.45});

function mesh(geo, m, parent=model, x=0, y=0, z=0) {
  const o = new THREE.Mesh(geo, m);
  o.position.set(x,y,z);
  o.castShadow = o.receiveShadow = true;
  parent.add(o);
  return o;
}
const box = (w,h,d,m,p,x,y,z) => mesh(new THREE.BoxGeometry(w,h,d), m, p, x,y,z);
const cyl = (r,len,m,p,x,y,z,axis='y',seg=20) => {
  const o = mesh(new THREE.CylinderGeometry(r,r,len,seg), m, p, x,y,z);
  if (axis==='x') o.rotation.z = Math.PI/2;
  if (axis==='z') o.rotation.x = Math.PI/2;
  return o;
};
/* Профиль в плоскости (z,y), вытянутый по ширине (x) */
function extrudeX(points, width, bevel=0) {
  const s = new THREE.Shape(points.map(([z,y]) => new THREE.Vector2(z,y)));
  const g = new THREE.ExtrudeGeometry(s, {depth:width, bevelEnabled:bevel>0,
    bevelSize:bevel, bevelThickness:bevel, bevelSegments:2});
  g.translate(0,0,-width/2);
  g.rotateY(Math.PI/2);
  return g;
}

/* Деталь: исходная позиция + вектор разлёта + интервал на шкале разборки */
const parts = [];
function part(x,y,z, off, from=0, to=1) {
  const g = new THREE.Group();
  g.position.set(x,y,z);
  model.add(g);
  parts.push({g, home:V(x,y,z), off:V(...off), from, to});
  return g;
}

const W = 9, LX = 2.6, TOP = 5, N = 28, PITCH = .33;

/* Верхний карниз: U-образный профиль */
const head = part(0,TOP,0, [0,3,0], .1,.85);
mesh(extrudeX([[-.28,.27],[-.28,-.27],[.28,-.27],[.28,.27],[.23,.27],[.23,-.21],[-.23,-.21],[-.23,.27]], W, .012), rail, head);

for (const s of [-1,1]) {
  const cap = part(s*(W/2+.07),TOP,0, [s*1.4,3,0], .1,.9);
  box(.14,.58,.6,plastic,cap);
  box(.08,.44,.46,rail,cap,-s*.1);

  const br = part(s*3.6,TOP+.34,0, [0,4.3,-.5], 0,.8);
  box(.45,.07,.7,steel,br);
  box(.45,.5,.07,steel,br,0,.22,-.36);
  box(.45,.2,.06,steel,br,0,-.09,.34);
  for (const dz of [-.15,.15]) cyl(.07,.03,plastic,br,0,.05,dz);
}

/* Вал поворота (шестигранный) */
const rod = part(0,TOP,0, [0,1.9,0], .15,.85);
cyl(.055,W-.6,steel,rod,0,0,0,'x',6);

/* Опоры барабанов лестничных шнуров */
for (const s of [-1,1]) {
  const d = part(s*LX,TOP-.04,0, [0,1,.5], .1,.8);
  box(.55,.1,.44,plastic,d,0,-.17);
  for (const dx of [-.2,.2]) {
    const arm = box(.08,.4,.34,plastic,d,dx,.02);
    arm.rotation.z = -dx*.9;
  }
  cyl(.13,.3,white,d,0,0,0,'x');
  for (const dx of [-.15,.15]) cyl(.16,.03,steel,d,dx,0,0,'x');
}

/* Механизм поворота слева (под жезл) */
const tilt = part(-3.45,TOP,0, [-.8,1,.7], .2,.85);
box(.45,.34,.42,plastic,tilt);
cyl(.14,.12,white,tilt,0,0,.25,'z');
cyl(.04,.3,steel,tilt,0,-.2,.28);
box(.34,.22,.05,steel,tilt,0,.05,.32);

/* Фиксатор подъёмного шнура справа */
const lock = part(3.45,TOP,0, [.8,1,.7], .2,.85);
box(.5,.34,.42,steel,lock);
for (const dx of [-.11,.11]) cyl(.085,.08,plastic,lock,dx,-.02,.24,'z');

/* Ламели: выпуклый профиль 25 мм, слегка повёрнуты */
const arc = [];
for (let i=0;i<=8;i++){ const t=i/8*2-1; arc.push([t*.2, .045*(1-t*t)]); }
const slatGeo = extrudeX([...arc, ...arc.slice().reverse().map(([z,y])=>[z,y-.012])], W);
const slats = [], ladders = [];
for (let i=0;i<N;i++) {
  const s = mesh(slatGeo, alu);
  s.rotation.x = .3;
  slats.push(s);
  for (const x of [-LX,LX]) {
    const rung = cyl(.009,.42,cordMat,model,x,0,0,'z',6);
    ladders.push({rung,i});
  }
}

/* Нижний карниз, заглушки и фиксаторы шнуров */
const BY = TOP - .6 - N*PITCH;
const bottom = part(0,BY,0, [0,-1.6,0], .15,.9);
mesh(extrudeX([[-.26,-.05],[-.2,-.11],[.2,-.11],[.26,-.05],[.26,.05],[.2,.11],[-.2,.11],[-.26,.05]], W, .015), rail, bottom);
for (const s of [-1,1]) {
  const cap = part(s*(W/2+.06),BY,0, [s*1.4,-1.6,0], .15,1);
  cyl(.135,.12,white,cap,0,0,.11,'x');
  cyl(.135,.12,white,cap,0,0,-.11,'x');
  box(.12,.27,.24,white,cap);

  const plug = part(s*LX,BY-.15,0, [0,-2.5,.6], .3,1);
  cyl(.11,.08,white,plug);
  for (let k=0;k<3;k++) {
    const ring = mesh(new THREE.TorusGeometry(.07,.014,8,20), cordMat, plug, 0,.14+k*.055,.28);
    ring.rotation.x = Math.PI/2;
  }
}

/* Жезл и шнур управления */
const wand = part(-3.45,TOP-.35,.4, [-1.6,-.2,1.4], .25,1);
cyl(.05,.35,white,wand,0,-.05);
cyl(.065,7.6,clear,wand,0,-4,0,'y',6);

const pull = part(3.45,TOP-.2,.34, [1.6,-.2,1.4], .25,1);
const curve = new THREE.CatmullRomCurve3([V(),V(.08,-1.5,.08),V(.16,-3.6,.1),V(.05,-5.2,.08)]);
mesh(new THREE.TubeGeometry(curve,40,.022,8), cordMat, pull);
mesh(new THREE.CylinderGeometry(.04,.13,.34,16), white, pull, .05,-5.37,.08);

/* Шнуры, натянутые между деталями */
const lines = [];
const unit = new THREE.CylinderGeometry(1,1,1,6);
const line = (r, a, b) => lines.push({o:mesh(unit,cordMat), r, a, b});
const at = (g,dx=0,dy=0,dz=0) => () => g.position.clone().add(V(dx,dy,dz));
const drums = parts.filter(p => Math.abs(p.home.x)===LX && p.home.y>0).map(p=>p.g);
drums.forEach(d => {
  const x = d.position.x;
  for (const z of [-.21,.21]) line(.011, at(d,0,0,z), () => V(x, bottom.position.y, z));
  line(.015, at(d,0,-.15), () => V(x, bottom.position.y-.1, 0));
  line(.015, at(d,0,-.15), at(lock,0,-.1));
});

const UP = V(0,1,0), ease = t => t*t*(3-2*t), clamp = THREE.MathUtils.clamp;
function pose(p) {
  for (const q of parts)
    q.g.position.copy(q.home).addScaledVector(q.off, ease(clamp((p-q.from)/(q.to-q.from),0,1)));
  const e = ease(p);
  slats.forEach((s,i) => s.position.y = TOP - .55 - .35*e - i*PITCH*(1+.1*e));
  ladders.forEach(({rung,i}) => rung.position.y = slats[i].position.y - .02);
  for (const l of lines) {
    const a = l.a(), d = l.b().sub(a), len = d.length();
    l.o.position.copy(a).addScaledVector(d,.5);
    l.o.scale.set(l.r, len, l.r);
    l.o.quaternion.setFromUnitVectors(UP, d.normalize());
  }
}

/* Камера: вписывает всю модель при любом повороте и размере */
let az = -.45, el = .08, zoom = 1;
const bb = new THREE.Box3();
function frame() {
  model.updateMatrixWorld(true);
  bb.setFromObject(model);
  const c = bb.getCenter(V());
  const dir = V(Math.sin(az)*Math.cos(el), Math.sin(el), Math.cos(az)*Math.cos(el));
  const right = V().crossVectors(UP,dir).normalize();
  const up = V().crossVectors(dir,right);
  const tv = Math.tan(THREE.MathUtils.degToRad(camera.fov/2)), th = tv*camera.aspect;
  let dist = 0;
  for (let i=0;i<8;i++) {
    const v = V(i&1?bb.max.x:bb.min.x, i&2?bb.max.y:bb.min.y, i&4?bb.max.z:bb.min.z).sub(c);
    dist = Math.max(dist, v.dot(dir) + Math.max(Math.abs(v.dot(right))/th, Math.abs(v.dot(up))/tv));
  }
  camera.position.copy(c).addScaledVector(dir, dist*1.02/zoom);
  camera.lookAt(c);
}

/* Управление */
const slider = document.querySelector('.hero3d input');
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
let target = 0, current = 0, dirty = true, visible = true;
const setTarget = v => { target = clamp(v,0,1); slider.value = target*1000; };
const fromX = x => {
  const r = stage.getBoundingClientRect();
  setTarget(((x-r.left)/r.width - .1) / .8);   // по 10% запаса у краёв
};
const rotate = (dx,dy) => { az = clamp(az-dx*.006,-1.2,1.2); el = clamp(el+dy*.004,-.35,.6); dirty = true; };
const setZoom = k => { zoom = clamp(zoom*k,1,2.5); dirty = true; };
const ptr = new Map();

stage.addEventListener('pointerdown', e => {
  ptr.set(e.pointerId,{x:e.clientX,y:e.clientY});
  stage.setPointerCapture(e.pointerId);
});
stage.addEventListener('pointermove', e => {
  const old = ptr.get(e.pointerId);
  if (!old) { if (e.pointerType==='mouse') fromX(e.clientX); return; }
  if (ptr.size===2) {
    const o = [...ptr.entries()].find(([id])=>id!==e.pointerId)[1];
    setZoom(Math.hypot(e.clientX-o.x,e.clientY-o.y) / (Math.hypot(old.x-o.x,old.y-o.y)||1));
    rotate((e.clientX-old.x)/2, (e.clientY-old.y)/2);
  } else if (e.pointerType==='mouse') rotate(e.clientX-old.x, e.clientY-old.y);
  else fromX(e.clientX);
  ptr.set(e.pointerId,{x:e.clientX,y:e.clientY});
});
for (const t of ['pointerup','pointercancel']) stage.addEventListener(t, e => ptr.delete(e.pointerId));
/* Ctrl + колесо или щипок тачпада: обычная прокрутка страницы не перехватывается */
stage.addEventListener('wheel', e => {
  if (!e.ctrlKey) return;
  e.preventDefault();
  setZoom(Math.exp(-e.deltaY*.01));
}, {passive:false});
slider.addEventListener('input', () => target = slider.value/1000);
document.querySelectorAll('.hero3d [data-z]').forEach(b => b.onclick = () => setZoom(+b.dataset.z));

new ResizeObserver(() => {
  if (!stage.clientWidth) return;   // головна сторінка прихована
  renderer.setSize(stage.clientWidth, stage.clientHeight);
  camera.aspect = stage.clientWidth/stage.clientHeight;
  camera.updateProjectionMatrix();
  dirty = true;
}).observe(stage);
new IntersectionObserver(([e]) => visible = e.isIntersecting).observe(stage);

let last = performance.now();
(function tick(now=last) {
  requestAnimationFrame(tick);
  const dt = Math.min((now-last)/1000, .05); last = now;
  if (!visible) return;
  const moving = Math.abs(target-current) > .0005;
  if (!moving && !dirty) return;
  current = moving && !still ? current + (target-current)*(1-Math.exp(-dt*8)) : target;
  pose(current);
  frame();
  renderer.render(scene, camera);
  dirty = false;
})();
} catch (err) {
  console.error(err);
  stage.textContent = 'Не вдалося завантажити 3D-модель. Оновіть сторінку або відкрийте її в іншому браузері.';
}
})();