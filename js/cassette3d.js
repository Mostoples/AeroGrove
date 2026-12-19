// Kaset AeroGrove 3D (three.js): kipas → tirai air + terakota → rangka bambu → tanaman.
// Pemakaian: const v = mountCassette(el, { labels, onSelect }); v.explode(true); v.select(1); v.setState({ fan: 60, water: true })
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const PITCH = 1 / 3, R = 0.145, L = 0.3;
const CLOSED = [-0.33, 0, 0, 0], OPEN = [-0.98, -0.28, 0.36, 0.86];   // posisi z tiap lapisan
const HOT = new THREE.Color('#f0813a'), COOL = new THREE.Color('#2fb5c9');

// acak berbiji supaya bentuk tanaman sama di setiap kunjungan
let seed = 7;
export const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * (seed / 2147483647); };

export function speckle(base, dots, n, size = 256) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d'); g.fillStyle = base; g.fillRect(0, 0, size, size);
  for (let i = 0; i < n; i++) {                       // serat sabut kelapa di badan terakota
    g.strokeStyle = dots[i % dots.length]; g.globalAlpha = rnd(.15, .5); g.lineWidth = rnd(.6, 1.8);
    const x = rnd(0, size), y = rnd(0, size), a = rnd(0, 6.28), l = rnd(3, 14);
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}

// daun dari Shape, dilengkungkan; warna tepi/tengah lewat vertex color
export function leafGeo(shape, { seg = 10, bend = .25, fold = .2, inner = '#4f9d55', outer = '#2f7d42', streak = null } = {}) {
  const g = new THREE.ShapeGeometry(shape, seg), p = g.attributes.position, col = [];
  const a = new THREE.Color(inner), b = new THREE.Color(outer), s = streak && new THREE.Color(streak), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i);
    p.setZ(i, -bend * y * y + fold * Math.abs(x));
    c.copy(a).lerp(b, Math.min(1, Math.abs(x) * 2.2));
    if (s && Math.sin(x * 23 + y * 9) > .35) c.lerp(s, .75);
    col.push(c.r, c.g, c.b);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
export const heart = () => { const s = new THREE.Shape(); s.moveTo(0, .06); s.bezierCurveTo(.12, -.1, .5, -.06, .5, .3); s.bezierCurveTo(.5, .62, .16, .82, 0, 1.08); s.bezierCurveTo(-.16, .82, -.5, .62, -.5, .3); s.bezierCurveTo(-.5, -.06, -.12, -.1, 0, .06); return s; };
export const oval = w => { const s = new THREE.Shape(); s.moveTo(0, 0); s.quadraticCurveTo(w, .45, 0, 1); s.quadraticCurveTo(-w, .45, 0, 0); return s; };

export function mountCassette(host, { labels = [], onSelect, fan = 60, water = true } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });   // melempar galat bila WebGL tidak ada
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  host.appendChild(renderer.domElement);
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .55;
  const cam = new THREE.PerspectiveCamera(30, 1, .1, 30);
  const ctl = new OrbitControls(cam, renderer.domElement);
  Object.assign(ctl, { enableDamping: true, enablePan: false, enableZoom: false, minPolarAngle: .7, maxPolarAngle: 1.75, autoRotateSpeed: 1.4 });
  renderer.domElement.style.touchAction = 'pan-y';                             // gulir halaman tetap jalan di HP

  const sun = new THREE.DirectionalLight('#fff1dc', 2.6); sun.position.set(2.2, 3.2, 2.6); sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024); sun.shadow.bias = -.0006; sun.shadow.normalBias = .012; sun.shadow.radius = 5;
  Object.assign(sun.shadow.camera, { left: -1.7, right: 1.7, top: 1.7, bottom: -1.7, near: .5, far: 9 });
  scene.add(sun, new THREE.HemisphereLight('#e9fff5', '#8a7a5c', .5));
  const floor = new THREE.Mesh(new THREE.CircleGeometry(3, 48), new THREE.ShadowMaterial({ opacity: .2 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -.56; floor.receiveShadow = true; scene.add(floor);

  const groups = [0, 1, 2, 3].map(i => { const g = new THREE.Group(); g.userData.layer = i; g.position.z = CLOSED[i]; scene.add(g); return g; });
  const [gFan, gTerra, gBam, gPlant] = groups;
  const std = (color, roughness = .6, metalness = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
  const add = (g, geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
  const tubes = []; for (let r = 0; r < 3; r++) for (let k = 0; k < 3; k++) tubes.push({ x: (k - 1) * PITCH, y: (1 - r) * PITCH, planted: (r + k) % 2 === 0 });

  // ---- 1. kipas
  const dark = std('#2c3331', .4, .6), steel = std('#b9c2be', .3, .9), blade = std('#eef3f0', .35, 0, { side: THREE.DoubleSide });
  const plate = new THREE.Shape(); plate.moveTo(-.42, -.42); plate.lineTo(.42, -.42); plate.lineTo(.42, .42); plate.lineTo(-.42, .42); plate.closePath();
  plate.holes.push(new THREE.Path().absarc(0, 0, .35, 0, Math.PI * 2, true));
  add(gFan, new THREE.ExtrudeGeometry(plate, { depth: .09, bevelEnabled: true, bevelSize: .012, bevelThickness: .012, bevelSegments: 2, curveSegments: 48 }), dark, 0, 0, -.05);
  const rotor = new THREE.Group(); gFan.add(rotor);
  add(rotor, new THREE.CylinderGeometry(.075, .085, .09, 28).rotateX(Math.PI / 2), dark);
  const bs = new THREE.Shape(); bs.moveTo(.06, -.04); bs.quadraticCurveTo(.2, -.13, .325, -.07); bs.quadraticCurveTo(.345, .05, .3, .13); bs.quadraticCurveTo(.17, .1, .06, .05);
  const bladeGeo = new THREE.ShapeGeometry(bs, 12); { const p = bladeGeo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getY(i) * .42); bladeGeo.computeVertexNormals(); }
  for (let i = 0; i < 7; i++) add(rotor, bladeGeo, blade).rotation.z = i / 7 * Math.PI * 2;
  for (const r of [.13, .21, .29]) add(gFan, new THREE.TorusGeometry(r, .0045, 6, 56), steel, 0, 0, -.075);
  for (let i = 0; i < 4; i++) add(gFan, new THREE.CylinderGeometry(.005, .005, .72, 6), steel, 0, 0, -.075).rotation.z = i * Math.PI / 4;

  // ---- 2. terakota + tirai air
  const clay = speckle('#c46d40', ['#8f4522', '#e3a06f', '#e9c79a'], 900); clay.repeat.set(3, 1);
  const mOut = std('#ffffff', .82, 0, { map: clay }), mIn = std('#8d4524', .95, 0, { side: THREE.BackSide });
  const gOut = new THREE.CylinderGeometry(R, R, L, 48, 1, true).rotateX(Math.PI / 2), gIn = new THREE.CylinderGeometry(R - .026, R - .026, L, 48, 1, true).rotateX(Math.PI / 2);
  const lip = new THREE.TorusGeometry(R - .013, .0145, 12, 48);
  for (const t of tubes) { add(gTerra, gOut, mOut, t.x, t.y); add(gTerra, gIn, mIn, t.x, t.y); add(gTerra, lip, mOut, t.x, t.y, L / 2); add(gTerra, lip, mOut, t.x, t.y, -L / 2); }
  add(gTerra, new THREE.CylinderGeometry(.018, .018, 1, 16).rotateZ(Math.PI / 2), steel, 0, .53, -.2);
  const film = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: { value: 0 }, on: { value: 1 } },
    vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform float t,on; varying vec2 u;
      float h(float n){ return fract(sin(n*127.1)*43758.5); }
      void main(){ float c=floor(u.x*46.), f=fract(u.x*46.)-.5, s=.35+h(c)*.5;
        float y=fract(u.y*1.4+t*s+h(c+9.)), run=smoothstep(.0,.06,y)*smoothstep(.75,.06,y)*smoothstep(.5,.05,abs(f));
        gl_FragColor=vec4(mix(vec3(.45,.78,.9),vec3(.93,.99,1.),run),(.13+run*.62)*on*smoothstep(0.,.03,u.y)); }`
  });
  const curtain = new THREE.Mesh(new THREE.PlaneGeometry(.94, 1.02), film); curtain.position.set(0, .01, -.2); gTerra.add(curtain);

  // ---- 3. rangka bambu bulat dengan ruas
  const mBam = std('#d8b262', .42), mNode = std('#a87d38', .5);
  const pole = (len, axis, x, y, z, r = .026) => {
    const g = new THREE.Group(); g.position.set(x, y, z); if (axis === 'x') g.rotation.z = Math.PI / 2; if (axis === 'z') g.rotation.x = Math.PI / 2; gBam.add(g);
    add(g, new THREE.CylinderGeometry(r, r, len, 20), mBam);
    const n = Math.max(1, Math.round(len / .26)); for (let i = 0; i < n; i++) add(g, new THREE.TorusGeometry(r, .0042, 8, 24).rotateX(Math.PI / 2), mNode, 0, -len / 2 + (i + .5) * len / n);
  };
  for (const z of [-.15, .15]) for (const s of [-1, 1]) { pole(1.1, 'x', 0, s * .515, z); pole(1.0, 'y', s * .515, 0, z + .03 * Math.sign(z)); }
  for (const x of [-1, 1]) for (const y of [-1, 1]) { pole(.42, 'z', x * .515, y * .515, 0, .02); add(gBam, new THREE.CylinderGeometry(.013, .013, .03, 6).rotateX(Math.PI / 2), steel, x * .515, y * .515, .215); }

  // ---- 4. tanaman (instanced, bergoyang di vertex shader)
  const wind = { value: 0 }, gust = { value: 1 };
  const leafMat = () => {
    const m = std('#ffffff', .48, 0, { side: THREE.DoubleSide, vertexColors: true });
    m.onBeforeCompile = s => { s.uniforms.wT = wind; s.uniforms.wG = gust;
      s.vertexShader = 'uniform float wT,wG;\n' + s.vertexShader.replace('#include <project_vertex>', `
        #ifdef USE_INSTANCING
          vec3 ip=instanceMatrix[3].xyz; float w=position.y*position.y*wG;
          transformed.x+=sin(wT*2.1+ip.x*17.+ip.y*11.)*.07*w; transformed.z+=(sin(wT*2.7+ip.y*19.)*.07+.05)*w;
        #endif
        #include <project_vertex>`); };
    return m;
  };
  const bins = {
    sirih: leafGeo(heart(), { inner: '#5aa043', outer: '#2c7a38', streak: '#d3d672', bend: .22, fold: .16 }),
    mint: leafGeo(oval(.62), { inner: '#58b06a', outer: '#2f8a4e', bend: .3, fold: .25 }),
    blade: leafGeo(oval(.075), { inner: '#a9c95f', outer: '#86ae48', bend: .5, fold: 0 }),
    fern: leafGeo(oval(.3), { inner: '#4ea04f', outer: '#357f3c', bend: .2 }),
    spider: leafGeo(oval(.1), { inner: '#c3d98a', outer: '#3f8f41', bend: .62, fold: 0 })
  };
  const mats = Object.fromEntries(Object.keys(bins).map(k => [k, []])), dummy = new THREE.Object3D(), up = new THREE.Vector3(0, 1, 0);
  const face = (bin, pos, dir, size, n) => {                                  // daun dengan sisi lebar menghadap n
    const y = dir.clone().normalize(), z = n.clone().addScaledVector(y, -n.dot(y)).normalize(), x = new THREE.Vector3().crossVectors(y, z);
    dummy.matrix.makeBasis(x, y, z).scale(new THREE.Vector3(size, size, size)).setPosition(pos); mats[bin].push(dummy.matrix.clone());
  };
  const leaf = (bin, pos, dir, size, roll = 0) => { dummy.position.copy(pos); dummy.quaternion.setFromUnitVectors(up, dir.clone().normalize()); dummy.rotateY(roll); dummy.scale.setScalar(size); dummy.updateMatrix(); mats[bin].push(dummy.matrix.clone()); };
  const V = (x, y, z) => new THREE.Vector3(x, y, z), stemM = std('#6f9a4a', .6), coir = std('#5d4128', 1);
  const stem = (pts, r = .004) => { const c = new THREE.CatmullRomCurve3(pts); add(gPlant, new THREE.TubeGeometry(c, 26, r, 6), stemM); return c; };
  const [pSirih, pFern, pMint, pSpider, pSerai] = tubes.filter(t => t.planted).map(t => V(t.x, t.y - .055, .12));
  for (const p of [pSirih, pFern, pMint, pSpider, pSerai]) { const c = add(gPlant, new THREE.SphereGeometry(.095, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), coir, p.x, p.y - .045, p.z - .02); c.scale.y = .5; }

  for (let i = 0; i < 4; i++) {                                                // sirih belanda: sulur menjuntai
    const sx = (i - 1.5) * .055, len = [.3, .5, .42, .24][i];
    const c = stem([p3(pSirih, sx * .4, 0, 0), p3(pSirih, sx, .03, .09), p3(pSirih, sx * 1.3, -.12, .125), p3(pSirih, sx * 1.3 + .02, -len, .11)]);
    const n = Math.round(len * 22); for (let j = 1; j <= n; j++) { const q = c.getPoint(j / n), s = j % 2 ? 1 : -1; face('sirih', q, V(s * rnd(.5, 1), rnd(-.9, -.35), rnd(.05, .4)), rnd(.08, .105) * (1.1 - .35 * j / n), V(s * .35, rnd(.2, .6), 1)); }
  }
  for (let i = 0; i < 7; i++) face('sirih', p3(pSirih, rnd(-.06, .06), .01, rnd(.02, .07)), V(Math.sin(i * .9 - 2.7) * .9, rnd(.1, .9), rnd(.1, .5)), rnd(.095, .125), V(rnd(-.3, .3), .5, 1));
  for (let i = 0; i < 13; i++) {                                               // Boston fern: pelepah melengkung
    const a = i / 13 * Math.PI * 2, dx = Math.cos(a) * .15, dz = .05 + Math.abs(Math.sin(a)) * .13;
    const c = stem([p3(pFern, 0, 0, 0), p3(pFern, dx * .55, .09, dz * .6), p3(pFern, dx, rnd(-.04, .03), dz)], .0025);
    for (let j = 3; j < 17; j++) { const q = c.getPoint(j / 17), tan = c.getTangent(j / 17), side = V(0, 1, 0).cross(tan).normalize(); for (const s of [-1, 1]) leaf('fern', q, side.clone().multiplyScalar(s).add(tan.clone().multiplyScalar(.45)), .036 * Math.sin(j / 17 * Math.PI * .85 + .35)); }
  }
  for (let i = 0; i < 9; i++) {                                                // peppermint: batang tegak, daun berpasangan
    const a = i / 9 * Math.PI * 2, dx = Math.cos(a) * .075, dz = .03 + Math.sin(a) * .05, h = rnd(.1, .17);
    const c = stem([p3(pMint, dx * .5, 0, dz * .4), p3(pMint, dx, h, dz + .045)], .0032);
    for (let j = 1; j <= 5; j++) { const q = c.getPoint(j / 5), t = j * 1.57 + i; for (const s of [0, Math.PI]) leaf('mint', q, V(Math.cos(t + s), .45, Math.sin(t + s)), .062 * (1.15 - j * .11)); }
  }
  for (let i = 0; i < 34; i++) { const a = i * 2.4, o = rnd(.15, .75); leaf('spider', p3(pSpider, Math.cos(a) * .02, 0, Math.sin(a) * .02 + .02), V(Math.cos(a) * o, .75, Math.sin(a) * o + .35), rnd(.17, .25), a); }
  for (let i = 0; i < 46; i++) { const a = i * 2.4, o = rnd(.05, .42); leaf('blade', p3(pSerai, Math.cos(a) * .03, 0, Math.sin(a) * .03 + .01), V(Math.cos(a) * o, 1, Math.sin(a) * o + .2), rnd(.2, .31), a); }
  function p3(p, x, y, z) { return V(p.x + x, p.y + y, p.z + z); }
  for (const k in bins) { const m = new THREE.InstancedMesh(bins[k], leafMat(), mats[k].length); mats[k].forEach((x, i) => m.setMatrixAt(i, x)); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; gPlant.add(m); }

  // ---- aliran udara: panas (belakang) → sejuk (depan)
  const N = 110, air = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.0062, .11, 3, 6).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, opacity: .8, depthWrite: false, toneMapped: false }), N);
  air.frustumCulled = false; scene.add(air);
  const parts = Array.from({ length: N }, (_, i) => { const t = tubes[i % 9], a = rnd(0, 6.28), r = Math.sqrt(rnd()) * .09; return { x: t.x + Math.cos(a) * r, y: t.y + Math.sin(a) * r, u: rnd(), v: rnd(.75, 1.25), p: rnd(0, 6.28) }; });
  // ---- tetes air jatuh dari tabung
  const D = 60, drops = new THREE.InstancedMesh(new THREE.SphereGeometry(.0065, 8, 8), new THREE.MeshPhysicalMaterial({ color: '#8fd6ee', roughness: .05, transparent: true, opacity: .85 }), D);
  drops.frustumCulled = false; gTerra.add(drops);
  const dps = Array.from({ length: D }, () => ({ x: rnd(-.46, .46), z: rnd(-.22, -.17), u: rnd(), v: rnd(.7, 1.1) }));

  // ---- label HTML
  const tags = labels.map((txt, i) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'l3-tag'; b.textContent = txt; b.onclick = () => pick(i); host.appendChild(b); return b; });
  const ANCHOR = [[0, .66], [0, -.68], [0, .68], [0, -.68]];

  // ---- keadaan & interaksi
  const st = { open: 0, want: 0, sel: -1, fan, water, wetK: water ? 1 : 0, spd: fan / 100, vis: [1, 1, 1, 1], film: true };
  function pick(i) { api.select(i); onSelect && onSelect(i); }
  const ray = new THREE.Raycaster(), m2 = new THREE.Vector2(); let down = null, azGoal = null;
  const hit = e => { const b = renderer.domElement.getBoundingClientRect(); m2.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2); ray.setFromCamera(m2, cam); const h = ray.intersectObjects(groups.filter(g => g.visible), true)[0]; if (!h) return -1; let o = h.object; while (o.userData.layer == null) o = o.parent; return o.userData.layer; };
  renderer.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; azGoal = null; });
  renderer.domElement.addEventListener('click', e => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5) { const i = hit(e); if (i >= 0) pick(i); } });

  const dir = new THREE.Vector3(1.15, .55, 2.2).normalize(); cam.position.copy(dir).multiplyScalar(3); ctl.update();
  let W = 0, H = 0;
  function size() { const w = host.clientWidth, h = host.clientHeight; if (!w || !h || (w === W && h === H)) return; W = w; H = h; renderer.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); }
  new ResizeObserver(() => { size(); if (still) draw(0); }).observe(host);

  const v = new THREE.Vector3(), col = new THREE.Color(), tgt = new THREE.Vector3(); let time = 0;
  function draw(dt) {
    size(); if (!W) return; time += dt; const ease = still ? 1 : 1 - Math.exp(-dt * 3.2);
    st.open += (st.want - st.open) * ease; st.spd += (st.fan / 100 - st.spd) * ease; st.wetK += ((st.water && st.film ? 1 : 0) - st.wetK) * ease;
    groups.forEach((g, i) => {
      g.position.z = CLOSED[i] + (OPEN[i] - CLOSED[i]) * st.open; g.visible = !!st.vis[i];
      const s = 1 + (st.sel === i ? .035 : 0); g.scale.lerp(v.set(s, s, s), ease);
    });
    rotor.rotation.z -= dt * st.spd * 16; wind.value = time; gust.value = .35 + st.spd * 1.5;
    film.uniforms.t.value = time; film.uniforms.on.value = st.wetK;
    // udara
    const z0 = gFan.position.z - .45, z1 = gPlant.position.z + .95, zc = gTerra.position.z;
    for (let i = 0; i < N; i++) {
      const p = parts[i]; p.u = (p.u + dt * st.spd * .42 * p.v) % 1; const z = z0 + (z1 - z0) * p.u, after = Math.max(0, z - zc - .15), k = Math.min(1, Math.max(0, (z - zc + .15) / .35));
      dummy.position.set(p.x * (1 + after * .25) + Math.sin(time * 1.4 + p.p) * .03 * after, p.y * (1 + after * .12) + Math.sin(time * 1.1 + p.p + z * 3) * .035 * after, z);
      dummy.rotation.set(0, 0, 0); dummy.scale.setScalar(st.spd < .02 ? 0 : Math.sin(Math.PI * p.u) * (.7 + st.spd * .5)); dummy.updateMatrix();
      air.setMatrixAt(i, dummy.matrix); air.setColorAt(i, col.copy(HOT).lerp(COOL, st.wetK > .5 ? k : k * .15));
    }
    air.instanceMatrix.needsUpdate = true; air.instanceColor.needsUpdate = true;
    for (let i = 0; i < D; i++) { const d = dps[i]; d.u = (d.u + dt * d.v * .8) % 1; dummy.position.set(d.x, .5 - d.u * d.u * 1.05, d.z); dummy.scale.set(1, 1.6, 1).multiplyScalar(st.wetK); dummy.updateMatrix(); drops.setMatrixAt(i, dummy.matrix); }
    drops.instanceMatrix.needsUpdate = true;
    // kamera: mundur saat terurai, sesuaikan dengan layar sempit
    if (azGoal != null) {                                                       // putar ke sisi yang memperlihatkan semua lapisan
      const s = new THREE.Spherical().setFromVector3(cam.position), d = Math.atan2(Math.sin(azGoal - s.theta), Math.cos(azGoal - s.theta));
      s.theta += d * ease; cam.position.setFromSpherical(s); if (Math.abs(d) < .03) azGoal = null;
    } else if (ctl.autoRotate) {                                                // berayun di sisi depan, bukan berputar sampai punggung
      const a = ctl.getAzimuthalAngle(); if (a > 1.15) ctl.autoRotateSpeed = Math.abs(ctl.autoRotateSpeed); else if (a < -.55) ctl.autoRotateSpeed = -Math.abs(ctl.autoRotateSpeed);
    }
    const dist = (3 + 1.35 * st.open) * Math.max(1, 1.12 / cam.aspect); cam.position.sub(ctl.target).setLength(dist).add(ctl.target);
    ctl.target.lerp(tgt.set(0, -.02, 0), ease); ctl.update(dt); renderer.render(scene, cam);
    tags.forEach((b, i) => {
      v.set(ANCHOR[i][0], ANCHOR[i][1], groups[i].position.z).project(cam);
      const hw = b.offsetWidth / 2 + 4, x = Math.min(W - hw, Math.max(hw, (v.x + 1) / 2 * W)), y = Math.min(H - 16, Math.max(16, (1 - v.y) / 2 * H));
      b.style.transform = `translate(${x}px,${y}px) translate(-50%,-50%)`; const o = st.vis[i] ? Math.max(0, st.open * 2 - 1) : 0; b.style.opacity = o; b.style.pointerEvents = o > .5 ? 'auto' : 'none'; b.tabIndex = o > .5 ? 0 : -1; b.classList.toggle('active', st.sel === i);
    });
  }
  let last = 0, seen = false;
  const loop = t => { const dt = Math.min(.05, (t - last) / 1000); last = t; draw(dt); };
  const run = () => { if (still) { draw(0); return; } renderer.setAnimationLoop(seen && !document.hidden ? loop : null); };
  new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; last = performance.now(); run(); }).observe(host);   // hemat baterai: berhenti di luar layar
  document.addEventListener('visibilitychange', () => { last = performance.now(); run(); });
  if (still) ctl.addEventListener('change', () => renderer.render(scene, cam));

  const api = {
    explode(on) { if (on && !st.want) azGoal = .95; st.want = on ? 1 : 0; if (still) draw(0); },
    select(i) { st.sel = +i; if (still) draw(0); },
    spin(on) { ctl.autoRotate = on && !still; },
    setState(s) { Object.assign(st, s); if (still) draw(0); },
    showLayer(i, on) { st.vis[i] = on; if (still) draw(0); },
    setLabel(i, txt) { if (tags[i]) tags[i].textContent = txt; }
  };
  return api;
}
