import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const $ = (id) => document.getElementById(id), box = $('stage');
const r = new THREE.WebGLRenderer({ antialias: true }); r.setPixelRatio(Math.min(devicePixelRatio, 2)); box.appendChild(r.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xeef1f6);
scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment()).texture; scene.environmentIntensity = 0.62;
const sun = new THREE.DirectionalLight(0xffffff, 0.25); sun.position.set(1, 2, 2); scene.add(sun);
const floor = new THREE.Mesh(new THREE.CircleGeometry(0.45, 64), new THREE.MeshBasicMaterial({ color: 0xdde3ee })); floor.rotation.x = -Math.PI / 2; floor.position.y = -0.002; scene.add(floor);
const cam = new THREE.PerspectiveCamera(28, 1, 0.01, 20), ctl = new OrbitControls(cam, r.domElement);
ctl.enableDamping = true; ctl.minDistance = 0.3; ctl.maxDistance = 5; ctl.enablePan = false;
const narrow = () => box.clientWidth / box.clientHeight < 0.55;
const dist = (face) => face ? 0.52 : narrow() ? 2.9 : 2.35;
function view(az, face) { const a = az * Math.PI / 180, d = dist(face), y = face ? 0.925 : 0.5; ctl.target.set(0, y, 0); cam.position.set(Math.sin(a) * d, y + 0.02, Math.cos(a) * d); ctl.update(); }
function size() { const w = box.clientWidth, h = box.clientHeight; r.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); }
addEventListener('resize', size); size(); view(20);
let mixer, clips = {}, cur, mesh, tex; const clay = new THREE.MeshStandardMaterial({ color: 0xb9bcc4, roughness: 0.75 });
function play(n) { if (cur) cur.fadeOut(0.3); cur = clips[n] ? mixer.clipAction(clips[n]).reset().fadeIn(0.3).play() : null; }
const src = $('model')?.textContent.trim();
const load = src ? Promise.resolve(Uint8Array.from(atob(src), (c) => c.charCodeAt(0)).buffer) : fetch(document.body.dataset.model).then((x) => x.arrayBuffer());
load.then((b) => new GLTFLoader().parseAsync(b, '')).then((g) => {
  g.scene.traverse((o) => { if (o.isMesh) { mesh = o; o.frustumCulled = false; tex = o.material; if (tex.map) tex.map.anisotropy = 8; } }); scene.add(g.scene);
  mixer = new THREE.AnimationMixer(g.scene); g.animations.forEach((c) => clips[c.name] = c); play('Idle'); $('msg').hidden = true;
  $('tri').textContent = Math.round(mesh.geometry.index.count / 3).toLocaleString('vi-VN');
}).catch((e) => { $('msg').textContent = 'Không tải được mô hình: ' + e.message; });
const group = (sel, fn) => document.querySelectorAll(sel).forEach((b) => b.onclick = () => { document.querySelectorAll(sel).forEach((x) => x.setAttribute('aria-pressed', x === b)); fn(b); });
group('[data-az]', (b) => { ctl.autoRotate = false; $('spin').setAttribute('aria-pressed', false); view(+b.dataset.az, b.dataset.face); });
group('[data-clip]', (b) => mixer && play(b.dataset.clip));
group('[data-mat]', (b) => { if (mesh) mesh.material = b.dataset.mat === 'clay' ? clay : tex; });
$('spin').onclick = (e) => { ctl.autoRotate = !ctl.autoRotate; e.target.setAttribute('aria-pressed', ctl.autoRotate); };
const ck = new THREE.Clock(); let n = 0, t0 = performance.now();
r.setAnimationLoop(() => { mixer?.update(ck.getDelta()); ctl.update(); r.render(scene, cam); if (++n % 60 === 0) { const t = performance.now(); $('fps').textContent = Math.round(60000 / (t - t0)); t0 = t; } });
window.__view = view;
