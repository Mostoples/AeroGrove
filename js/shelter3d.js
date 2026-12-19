// Halte AeroGrove 3D untuk hero: atap surya, dinding 6 × 2 kaset, bangku marmer, tanaman, tirai air, dan aliran udara.
// Pemakaian: const v = mountShelter(el); v.focus('air' | 'surya' | 'tanaman' | null); v.scroll(0..1)
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { rnd, speckle, leafGeo, heart, oval } from './cassette3d.js';

const COLS = 6, ROWS = 2, BASE = .5, WZ = -.25, R = .145, P = 1 / 3;
const HOT = new THREE.Color('#f0813a'), COOL = new THREE.Color('#2fb5c9');
// arah kamera, titik pandang, dan jarak (dikalikan faktor lebar layar)
const VIEWS = {
  home: { dir: [.68, .36, 1], at: [.15, 1.62, 0], d: 14 },
  air: { dir: [.5, .08, 1], at: [.6, 1.45, 0], d: 4.6 },
  surya: { dir: [.45, .85, 1], at: [0, 2.7, 0], d: 11 },
  tanaman: { dir: [-.55, .12, 1], at: [-1.5, 1.6, .1], d: 3.4 }
};

function canvasTex(w, h, paint) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); paint(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.userData = { g, w, h }; return t;
}

export function mountShelter(host) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .92;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const el = renderer.domElement; el.style.touchAction = 'pan-y'; host.appendChild(el);
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const scene = new THREE.Scene(), root = new THREE.Group(); scene.add(root);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .55;
  const cam = new THREE.PerspectiveCamera(30, 1, .1, 60), ctl = new OrbitControls(cam, el);
  Object.assign(ctl, { enableDamping: true, enablePan: false, enableZoom: false, minPolarAngle: .55, maxPolarAngle: 1.54, autoRotate: !still, autoRotateSpeed: .7 });
  const sun = new THREE.DirectionalLight('#fff0d8', 2.7); sun.position.set(4.5, 7, 6.5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0005; sun.shadow.normalBias = .025; sun.shadow.radius = 4;
  Object.assign(sun.shadow.camera, { left: -5.5, right: 5.5, top: 5, bottom: -4, near: 1, far: 22 });
  root.add(sun, sun.target, new THREE.HemisphereLight('#eafff5', '#9a8a6c', .55));

  // ---- alat bantu
  const std = (color, roughness = .6, metalness = 0, x = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...x });
  const add = (geo, mat, x = 0, y = 0, z = 0, g = root) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
  const box = (w, h, d, mat, x, y, z, g) => add(new THREE.BoxGeometry(w, h, d), mat, x, y, z, g);
  const V = (x, y, z) => new THREE.Vector3(x, y, z), o = new THREE.Object3D(), UP = V(0, 1, 0);
  const at = (x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.scale.set(sx, sy, sz); o.updateMatrix(); return o.matrix.clone(); };
  const inst = (geo, mat, list, shadow = true) => { const m = new THREE.InstancedMesh(geo, mat, list.length); list.forEach((x, i) => m.setMatrixAt(i, x)); m.castShadow = m.receiveShadow = shadow; m.frustumCulled = false; root.add(m); return m; };

  // ---- lantai & bangku marmer
  const ground = new THREE.Mesh(new THREE.CircleGeometry(9, 56), new THREE.ShadowMaterial({ opacity: .2 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; root.add(ground);
  const marble = canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#f5f4f1'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) { let x = rnd(0, w), y = 0; g.strokeStyle = `rgba(120,126,130,${rnd(.12, .42)})`; g.lineWidth = rnd(.6, 2.6); g.beginPath(); g.moveTo(x, y); while (y < h) { x += rnd(-16, 16); y += rnd(8, 24); g.lineTo(x, y); } g.stroke(); }
  });
  const mMarble = std('#e6e2da', .22, 0, { map: marble });
  box(6.9, BASE, 1.35, mMarble, 0, BASE / 2, .2); for (const s of [-1, 1]) box(.28, .42, .9, mMarble, s * 3.31, BASE + .21, .1);

  // ---- tiang kayu & atap
  const wood = std('#c98a63', .6), terra = std('#c9714c', .7), dark = std('#23282a', .45, .35), alu = std('#cdd3d0', .35, .85);
  for (const s of [-1, 1]) for (const z of [.95, -1.05]) box(.2, 3.05, .2, wood, s * 3.72, 1.52, z);
  const roof = new THREE.Group(); roof.position.set(0, 3.12, 0); roof.rotation.x = .075; root.add(roof);
  for (const z of [-1.5, 1.5]) box(8.5, .13, .1, terra, 0, 0, z, roof); for (const s of [-1, 1]) box(.1, .13, 3.1, terra, s * 4.2, 0, 0, roof);
  const pv = canvasTex(256, 512, (g, w, h) => {
    const a = g.createLinearGradient(0, 0, w, h); a.addColorStop(0, '#22408f'); a.addColorStop(1, '#152a66'); g.fillStyle = a; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(190,210,245,.55)'; g.lineWidth = 2; for (let x = 0; x <= w; x += w / 4) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y <= h; y += h / 8) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = '#dfe6ea'; g.lineWidth = 9; g.strokeRect(0, 0, w, h);
  });
  const mPv = new THREE.MeshPhysicalMaterial({ map: pv, roughness: .18, metalness: .25, clearcoat: 1, clearcoatRoughness: .08 });
  for (let i = 0; i < 6; i++) box(1.33, .035, 2.86, mPv, (i - 2.5) * 1.38, .02, 0, roof);
  for (let i = 0; i < 19; i++) box(.075, .15, 3.2, terra, (i - 9) * .46, .13, 0, roof);
  const warm = new THREE.MeshBasicMaterial({ color: '#ffdca6', toneMapped: false }); for (const x of [-2.4, -.8, .8, 2.4]) box(1.1, .02, .05, warm, x, -.08, .55, roof);
  const pipe = (pts, r) => add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, r, 10), dark);
  pipe([V(-1.9, 3.28, .2), V(-1, 3.62, .1), V(0, 3.74, 0), V(1, 3.62, .1), V(1.9, 3.28, .2)], .035);
  for (const s of [-1, 1]) pipe([V(s * 3.05, 3.08, -.5), V(s * 3.42, 2.75, -.5), V(s * 3.5, 2, -.5), V(s * 3.42, 1.1, -.45), V(s * 3.3, .92, -.4)], .04);

  // ---- dinding modular
  const clay = speckle('#c46d40', ['#8f4522', '#e3a06f', '#e9c79a'], 700); clay.repeat.set(3, 1);
  const mOut = std('#ffffff', .82, 0, { map: clay }), mIn = std('#8d4524', .95, 0, { side: THREE.BackSide }), mBam = std('#dcb868', .42), mSlat = std('#e7d3a0', .55);
  const tubes = [], lips = [], bamY = [], bamX = [], slats = [], bolts = [], pots = [];
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const cx = c - 2.5, cy = BASE + .5 + r;
    for (const s of [-1, 1]) for (const z of [-.13, .13]) { bamY.push(at(cx + s * .475, cy, WZ + z)); bamX.push(at(cx, cy + s * .475, WZ + z, 0, 0, Math.PI / 2)); }
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) bolts.push(at(cx + sx * .475, cy + sy * .475, WZ + .165, Math.PI / 2));
    for (let i = 0; i < 6; i++) slats.push(at(cx - .4 + i * .16, cy, WZ - .17));
    for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) {
      const x = cx + (b - 1) * P * .93, y = cy + (1 - a) * P * .93;
      tubes.push(at(x, y, WZ)); lips.push(at(x, y, WZ + .15)); if ((a + b) % 2 === 0) pots.push([x, y - .07, WZ + .13, a * 3 + b]);
    }
  }
  const cyl = (r, l, n, open) => new THREE.CylinderGeometry(r, r, l, n, 1, open).rotateX(Math.PI / 2);
  inst(cyl(R, .3, 28, true), mOut, tubes); inst(cyl(R - .024, .3, 28, true), mIn, tubes, false); inst(new THREE.TorusGeometry(R - .012, .0135, 8, 28), mOut, lips);
  const pole = new THREE.CylinderGeometry(.024, .024, 1, 12); inst(pole, mBam, bamY); inst(pole, mBam, bamX); inst(new THREE.BoxGeometry(.045, .95, .012), mSlat, slats); inst(new THREE.CylinderGeometry(.014, .014, .03, 6), dark, bolts);
  box(6.2, .13, .42, std('#d9dedb', .4, .3), 0, BASE + ROWS + .08, WZ);                       // talang air

  // ---- tirai air: lapisan tipis di belakang tabung dan tetes di depan dinding
  const film = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: { value: 0 } },
    vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform float t; varying vec2 u; float h(float n){ return fract(sin(n*127.1)*43758.5); }
      void main(){ float c=floor(u.x*210.), f=fract(u.x*210.)-.5, y=fract(u.y*2.2+t*(.35+h(c)*.5)+h(c+9.)), r=smoothstep(0.,.06,y)*smoothstep(.7,.06,y)*smoothstep(.5,.05,abs(f));
        gl_FragColor=vec4(mix(vec3(.45,.78,.9),vec3(.94,.99,1.),r),.12+r*.6); }`
  });
  const curtain = new THREE.Mesh(new THREE.PlaneGeometry(5.95, 1.98), film); curtain.position.set(0, BASE + 1, WZ - .155); root.add(curtain);
  const DN = 150, drops = new THREE.InstancedMesh(new THREE.SphereGeometry(.011, 6, 6), new THREE.MeshPhysicalMaterial({ color: '#9adcf2', roughness: .05, transparent: true, opacity: .85 }), DN); drops.frustumCulled = false; root.add(drops);
  const dp = Array.from({ length: DN }, () => ({ x: rnd(-2.95, 2.95), z: WZ + rnd(.17, .2), u: rnd(), v: rnd(.35, .6) }));

  // ---- tanaman: sirih belanda menjuntai, serai, dan peppermint
  const wT = { value: 0 }, leafMat = () => {
    const m = std('#8fa585', .55, 0, { side: THREE.DoubleSide, vertexColors: true });
    m.onBeforeCompile = s => { s.uniforms.wT = wT; s.vertexShader = 'uniform float wT;\n' + s.vertexShader.replace('#include <project_vertex>', `
      #ifdef USE_INSTANCING
        vec3 ip=instanceMatrix[3].xyz; float w=position.y*position.y; transformed.x+=sin(wT*2.1+ip.x*7.+ip.y*11.)*.12*w; transformed.z+=(sin(wT*2.7+ip.y*9.)*.1+.06)*w;
      #endif
      #include <project_vertex>`); };
    return m;
  };
  const hearts = [], mint = [], grass = [], X = V(0, 0, 0), Y = V(0, 0, 0), Z = V(0, 0, 0);
  const leaf = (bin, x, y, z, dir, n, s) => { Y.copy(dir).normalize(); Z.copy(n).addScaledVector(Y, -n.dot(Y)).normalize(); X.crossVectors(Y, Z); bin.push(new THREE.Matrix4().makeBasis(X, Y, Z).scale(V(s, s, s)).setPosition(x, y, z)); };
  for (const [x, y, z, k] of pots) {
    if (k === 4) for (let i = 0; i < 16; i++) { const a = i * 2.4; leaf(mint, x + Math.cos(a) * .05, y + (i % 4) * .035, z + .02 + Math.sin(a) * .03, V(Math.cos(a), .7, Math.sin(a) + .3), V(0, .6, 1), rnd(.06, .085)); }
    else if (k === 8) for (let i = 0; i < 20; i++) { const a = i * 2.4, q = rnd(.1, .6); leaf(grass, x + Math.cos(a) * .02, y, z + .02, V(Math.cos(a) * q, 1, Math.sin(a) * q + .25), V(0, 0, 1), rnd(.17, .27)); }
    else {
      for (let i = 0; i < 6; i++) leaf(hearts, x + rnd(-.07, .07), y, z + rnd(.02, .06), V(rnd(-1, 1), rnd(-.1, .9), .35), V(rnd(-.3, .3), .5, 1), rnd(.07, .1));
      for (let v = 0; v < 2; v++) { const n = 4 + Math.floor(rnd(0, 5)), sx = (v - .5) * .12; for (let j = 0; j < n; j++) { const s = j % 2 ? 1 : -1; leaf(hearts, x + sx + Math.sin(j) * .012, y - .03 - j * .042, z + .08, V(s * .8, -.6, .2), V(s * .3, .4, 1), .08 * (1.05 - .4 * j / n)); } }
    }
  }
  inst(leafGeo(heart(), { inner: '#5aa043', outer: '#2c7a38', streak: '#d3d672', bend: .22, fold: .16, seg: 4 }), leafMat(), hearts);
  inst(leafGeo(oval(.62), { inner: '#58b06a', outer: '#2f8a4e', bend: .3, fold: .25, seg: 4 }), leafMat(), mint);
  inst(leafGeo(oval(.075), { inner: '#a9c95f', outer: '#86ae48', bend: .5, fold: 0, seg: 5 }), leafMat(), grass);

  // ---- papan nama
  const sign = canvasTex(512, 720, (g, w, h) => {
    g.fillStyle = '#fffdf8'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f8a5e'; g.fillRect(0, 500, w, 220); g.textAlign = 'center';
    g.fillStyle = '#17694a'; g.font = '700 74px Fraunces, Georgia, serif'; g.fillText('AeroGrove', w / 2, 420); g.fillStyle = '#fff'; g.font = '600 46px Fraunces, Georgia, serif'; g.fillText('Eco-Modular', w / 2, 595); g.fillText('Cooling Wall', w / 2, 650);
  });
  const logo = new Image(); logo.onload = () => { const k = Math.min(300 / logo.width, 240 / logo.height), w = logo.width * k, h = logo.height * k; sign.userData.g.drawImage(logo, (512 - w) / 2, 80 + (240 - h) / 2, w, h); sign.needsUpdate = true; if (still) draw(0); }; logo.src = 'assets/logo-mark.svg';
  const gs = new THREE.Group(); gs.position.set(-4.05, 0, 1.25); gs.rotation.y = .18; root.add(gs);
  add(new THREE.CylinderGeometry(.04, .04, 1.1, 14), alu, 0, .55, -.03, gs); box(.84, 1.16, .05, alu, 0, 1.6, -.005, gs); add(new THREE.PlaneGeometry(.76, 1.08), std('#ffffff', .5, 0, { map: sign }), 0, 1.6, .025, gs);

  // ---- aliran udara
  const N = 150, air = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.009, .2, 3, 6).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, opacity: .4, depthWrite: false, toneMapped: false }), N); air.frustumCulled = false; root.add(air);
  const ap = Array.from({ length: N }, () => { const t = tubes[Math.floor(rnd(0, tubes.length - .01))].elements; return { x: t[12] + rnd(-.07, .07), y: t[13] + rnd(-.07, .07), u: rnd(), v: rnd(.1, .18), p: rnd(0, 6.28) }; }), col = new THREE.Color();

  // ---- kamera
  let W = 0, H = 0, goal = null, turn = 0, time = 0, first = true, frames = 0; const mouse = [0, 0], want = V(0, 0, 0);
  const fit = () => Math.max(1, 1.28 / cam.aspect);
  function place(name, now) {
    const v = VIEWS[name]; goal = { pos: V(...v.dir).normalize().multiplyScalar(v.d * (name === 'home' || name === 'surya' ? fit() : 1)).add(V(...v.at)), at: V(...v.at) };
    if (now) { cam.position.copy(goal.pos); ctl.target.copy(goal.at); goal = null; ctl.update(); }
  }
  function size() { const w = Math.round(host.clientWidth * 1.14), h = host.clientHeight;   // kanvas sedikit lebih lebar dari kartu (lihat .hero-visual.gl canvas)
     if (!w || !h || (w === W && h === H)) return; W = w; H = h; renderer.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); if (first || view === 'home') place('home', first); first = false; }
  let view = 'home';
  el.addEventListener('pointerdown', () => { goal = null; });
  if (matchMedia('(hover: hover)').matches) addEventListener('pointermove', e => { mouse[0] = e.clientX / innerWidth - .5; mouse[1] = e.clientY / innerHeight - .5; });

  function draw(dt) {
    size(); if (!W) return; time += dt; const k = still ? 1 : 1 - Math.exp(-dt * 2.8);
    root.rotation.y += (mouse[0] * .22 - turn - root.rotation.y) * k; root.rotation.x += (mouse[1] * .05 - root.rotation.x) * k;    // mengikuti kursor dan gulir
    if (goal) { cam.position.lerp(goal.pos, k); ctl.target.lerp(goal.at, k); if (cam.position.distanceTo(goal.pos) < .03) goal = null; }
    else if (ctl.autoRotate) { const a = ctl.getAzimuthalAngle(), s = Math.abs(ctl.autoRotateSpeed); const m = view === 'tanaman' ? -.5 : .55; if (a > m + .3) ctl.autoRotateSpeed = s; else if (a < m - .3) ctl.autoRotateSpeed = -s; }
    ctl.update(dt); wT.value = film.uniforms.t.value = time;
    for (let i = 0; i < DN; i++) { const d = dp[i]; d.u = (d.u + dt * d.v) % 1; o.position.set(d.x, BASE + 2 - d.u * d.u * 2, d.z); o.rotation.set(0, 0, 0); o.scale.set(1, 1.8, 1); o.updateMatrix(); drops.setMatrixAt(i, o.matrix); } drops.instanceMatrix.needsUpdate = true;
    for (let i = 0; i < N; i++) {
      const p = ap[i]; p.u = (p.u + dt * p.v) % 1; const z = -1.3 + 2.9 * p.u, f = Math.max(0, z - .1);
      o.position.set(p.x + Math.sin(time + p.p) * .05 * f, p.y - f * .06 + Math.sin(time * 1.2 + p.p + z * 2) * .05 * f, z); o.rotation.set(0, 0, 0); o.scale.setScalar(Math.sin(Math.PI * p.u)); o.updateMatrix();
      air.setMatrixAt(i, o.matrix); air.setColorAt(i, col.copy(HOT).lerp(COOL, Math.min(1, Math.max(0, (z - WZ + .2) / .45))));
    } air.instanceMatrix.needsUpdate = true; air.instanceColor.needsUpdate = true;
    if (++frames > 3) renderer.shadowMap.autoUpdate = false;                  // bayangan statis: cukup dihitung sekali
    renderer.render(scene, cam);
  }
  let last = 0, seen = false; const loop = t => { const dt = Math.min(.05, (t - last) / 1000); last = t; draw(dt); };
  const run = () => { last = performance.now(); if (still) draw(0); else renderer.setAnimationLoop(seen && !document.hidden ? loop : null); };
  new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; run(); }).observe(host); document.addEventListener('visibilitychange', run);
  new ResizeObserver(() => { if (still) draw(0); else size(); }).observe(host); if (still) ctl.addEventListener('change', () => renderer.render(scene, cam));
  draw(0);

  return {
    focus(name) { view = VIEWS[name] ? name : 'home'; ctl.autoRotate = !still; place(view, still); if (still) draw(0); return view; },
    scroll(p) { turn = .35 * Math.min(1, Math.max(0, p)); }
  };
}
