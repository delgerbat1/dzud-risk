// site_ger.js - stylized opening scene: a herder family's winter camp at dusk.
// Look: flat colours and paper-cut hills (illustrated, not realistic). Depth comes from
// gentle camera movement as the reader scrolls.
// Data link: as the reader scrolls, the share of sheep that died in the worst winter
// (2009/10: 23.4%) lie down and turn grey.
import * as THREE from './vendor/three/three.module.js';

export function startGer(canvas, opts) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true }); } catch (e) { return null; }
  let PR = Math.min(devicePixelRatio || 1, 1.5);   // flat illustrated scene: 1.5x looks the same as 2x and costs about half
  renderer.setPixelRatio(PR);
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const C = {                       // one palette for the whole scene
    zenith: 0x141f38, upper: 0x2c3a62, band: 0x8a6f8f, horizon: 0xe6ad86,
    ridges: [0xc49a95, 0x9a8399, 0x6f6c8c, 0x4c5476],
    snow: 0xdfe6f0, snowShade: 0xc7d1e0, felt: 0xfaf6ee, roof: 0xece5d8, rope: 0x3a3030,
    door: 0xc4522f, warm: 0xffc58a, wood: 0x4e3b30, wool: 0xfbf6ec, face: 0x2a2220, dead: 0x8a8f9e
  };
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 1200);

  // sky: smooth dusk gradient on a dome
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { a: { value: new THREE.Color(C.zenith) }, b: { value: new THREE.Color(C.upper) }, c: { value: new THREE.Color(C.band) }, d: { value: new THREE.Color(C.horizon) } },
    vertexShader: 'varying float h; void main(){ h = normalize(position).y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 a,b,c,d; varying float h;
      void main(){ float t = clamp(h, -0.05, 1.0);
        vec3 col = mix(d, c, smoothstep(0.0, 0.07, t)); col = mix(col, b, smoothstep(0.07, 0.25, t)); col = mix(col, a, smoothstep(0.25, 0.7, t));
        gl_FragColor = vec4(col, 1.0); }`
  })));

  // stars and moon
  const sp = [];
  let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 420; i++) {
    const az = rnd() * Math.PI * 2, el = 0.18 + rnd() * 1.2, r = 850;
    sp.push(Math.cos(el) * Math.sin(az) * r, Math.sin(el) * r, -Math.cos(el) * Math.cos(az) * r);
  }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
  scene.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xdfe6ff, size: 1.6, sizeAttenuation: false, transparent: true, opacity: 0.75 })));
  const moon = new THREE.Mesh(new THREE.CircleGeometry(16, 48), new THREE.MeshBasicMaterial({ color: 0xf6ecd8 }));
  moon.position.set(-60, 175, -700); moon.lookAt(0, 0, 0); scene.add(moon);
  const halo = new THREE.Mesh(new THREE.CircleGeometry(48, 48), new THREE.MeshBasicMaterial({ color: 0xf6ecd8, transparent: true, opacity: 0.08 }));
  halo.position.copy(moon.position).multiplyScalar(1.001); halo.lookAt(0, 0, 0); scene.add(halo);

  // paper-cut ridges: flat silhouettes at four depths, warmer and lighter with distance
  const ridgeLayers = [];
  [[-520, 44, 0.006, 0], [-360, 34, 0.009, 1], [-230, 22, 0.013, 2], [-140, 11, 0.02, 3]].forEach(([z, amp, freq, k]) => {
    const s = new THREE.Shape(), W = 1400, step = 10;
    s.moveTo(-W, -30);
    for (let x = -W; x <= W; x += step) {
      const y = amp * (0.55 + 0.25 * Math.sin(x * freq + k * 1.7) + 0.15 * Math.sin(x * freq * 2.3 + k) + 0.05 * Math.sin(x * freq * 5.1));
      s.lineTo(x, y);
    }
    s.lineTo(W, -30); s.lineTo(-W, -30);
    const m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: C.ridges[k] }));
    m.position.z = z; scene.add(m); ridgeLayers.push(m);
  });

  // snowfield with a few soft drifts
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(2400, 2400), new THREE.MeshBasicMaterial({ color: C.snow }));
  ground.rotation.x = -Math.PI / 2; scene.add(ground);

  // toon shading: three flat tones per material, like an illustration
  const ramp = new THREE.DataTexture(new Uint8Array([168, 168, 168, 255, 215, 215, 215, 255, 255, 255, 255, 255]), 3, 1);
  ramp.minFilter = ramp.magFilter = THREE.NearestFilter; ramp.needsUpdate = true;
  const toon = c => new THREE.MeshToonMaterial({ color: c, gradientMap: ramp });
  scene.add(new THREE.AmbientLight(0xb4c0dc, 1.55));
  const key = new THREE.DirectionalLight(0xfff2e4, 1.25); key.position.set(-40, 30, 30); scene.add(key);

  // the ger
  const ger = new THREE.Group();
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 1.7, 72, 1, true), toon(C.felt)); wall.position.y = 0.85;
  const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 3.2, 1.1, 72, 1, true), toon(C.roof)); roof.position.y = 2.25;
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.52, 0.12, 32), toon(C.wood)); crown.position.y = 2.82;
  const ropeMat = new THREE.MeshBasicMaterial({ color: C.rope });
  [0.35, 0.95, 1.5].forEach(y => { const r = new THREE.Mesh(new THREE.TorusGeometry(3.02, 0.028, 6, 120), ropeMat); r.rotation.x = Math.PI / 2; r.position.y = y; ger.add(r); });
  const eave = new THREE.Mesh(new THREE.TorusGeometry(3.2, 0.05, 6, 120), ropeMat); eave.rotation.x = Math.PI / 2; eave.position.y = 1.7;
  const door = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 1.3), new THREE.MeshBasicMaterial({ color: C.door })); door.position.set(0, 0.68, 3.02);
  const doorLine = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 1.3), new THREE.MeshBasicMaterial({ color: C.warm })); doorLine.position.set(0.0, 0.68, 3.03);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.0, 12), new THREE.MeshBasicMaterial({ color: 0x33363c })); pipe.position.set(0.25, 3.25, 0.15);
  ger.add(wall, roof, crown, eave, door, doorLine, pipe);
  scene.add(ger);
  // warm pool of light on the snow in front of the door
  // soft round glow, computed pixel by pixel (a canvas-drawn gradient showed coloured speckles in Safari)
  const glowTex = (() => {
    const N = 64, d = new Uint8Array(N * N * 4);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const r = Math.hypot(x + 0.5 - N / 2, y + 0.5 - N / 2) / (N / 2), a = Math.max(0, 1 - r), i = (y * N + x) * 4;
      d[i] = d[i + 1] = d[i + 2] = 255; d[i + 3] = Math.round(255 * a * a * (3 - 2 * a));
    }
    const t = new THREE.DataTexture(d, N, N); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
  })();
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), new THREE.MeshBasicMaterial({ map: glowTex, color: C.warm, transparent: true, opacity: 0.75, depthWrite: false }));
  pool.rotation.x = -Math.PI / 2; pool.position.set(0, 0.02, 4.4); scene.add(pool);
  const shadowMat = new THREE.MeshBasicMaterial({ map: glowTex, color: 0x5a6788, transparent: true, opacity: 0.35, depthWrite: false });
  const gerShadow = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), shadowMat); gerShadow.rotation.x = -Math.PI / 2; gerShadow.position.set(0.8, 0.015, -0.6); scene.add(gerShadow);

  // corral and sheep
  const cc = new THREE.Vector3(-9, 0, -3.5), cr = 4.2;
  const postG = new THREE.CylinderGeometry(0.06, 0.06, 1.0, 6), postM = new THREE.MeshBasicMaterial({ color: C.wood });
  for (let i = 0; i < 26; i++) {
    const a = i / 26 * Math.PI * 2; if (Math.abs(a - 0.4) < 0.15) continue;
    const p = new THREE.Mesh(postG, postM); p.position.set(cc.x + Math.cos(a) * cr, 0.5, cc.z + Math.sin(a) * cr); scene.add(p);
  }
  const rail = new THREE.Mesh(new THREE.TorusGeometry(cr, 0.03, 4, 120, Math.PI * 2 - 0.3), postM);
  rail.rotation.x = Math.PI / 2; rail.rotation.z = 0.55; rail.position.set(cc.x, 0.82, cc.z); scene.add(rail);

  const sheepN = opts.sheep || 24, lostN = Math.round(sheepN * (opts.lostShare || 0.234));
  const bodyG = new THREE.SphereGeometry(0.36, 20, 14); bodyG.scale(1.45, 1, 1);
  const headG = new THREE.SphereGeometry(0.15, 14, 10); headG.scale(1.4, 1, 0.9);
  const legG = new THREE.CylinderGeometry(0.045, 0.04, 0.3, 6); legG.translate(0, -0.15, 0);   // pivot at the hip
  const legM = new THREE.MeshBasicMaterial({ color: C.face });
  const blob = new THREE.PlaneGeometry(1.4, 0.9);
  const DEAD = new THREE.Color(C.dead), sheep = [];
  for (let i = 0; i < sheepN; i++) {
    const g = new THREE.Group();
    const wool = toon(C.wool); const body = new THREE.Mesh(bodyG, wool); body.position.y = 0.52;
    const face = new THREE.MeshBasicMaterial({ color: C.face });
    const head = new THREE.Mesh(headG, face); head.position.set(0.56, 0.64, 0);
    const legs = [[0.3, 0.12], [0.3, -0.12], [-0.3, 0.12], [-0.3, -0.12]].map(([lx, lz]) => {
      const l = new THREE.Mesh(legG, legM); l.position.set(lx, 0.32, lz); g.add(l); return l; });
    g.add(body, head);
    const sh = new THREE.Mesh(blob, new THREE.MeshBasicMaterial({ map: glowTex, color: 0x6b7799, transparent: true, opacity: 0.4, depthWrite: false }));
    sh.rotation.x = -Math.PI / 2;
    let x, z;
    do { const a = rnd() * Math.PI * 2, r = Math.sqrt(rnd()) * (cr - 0.9); x = cc.x + Math.cos(a) * r; z = cc.z + Math.sin(a) * r; }
    while (sheep.some(o => Math.hypot(o.g.position.x - x, o.g.position.z - z) < 1.0));
    g.position.set(x, 0, z); g.rotation.y = rnd() * Math.PI * 2; sh.position.set(x, 0.02, z);
    scene.add(g, sh); sheep.push({ g, body, head, legs, wool, base: wool.color.clone(), sh });
  }
  // the sheep that die are spread around the corral and lean to the side facing the viewer,
  // so each one can be seen (order is fixed, not random, so every visit looks the same)
  const lost = sheep.slice().sort((a, b) => (b.g.position.z - b.g.position.x * 0.3) - (a.g.position.z - a.g.position.x * 0.3))
    .filter((s, i) => i % 2 === 0).slice(0, lostN);
  lost.forEach((s, i) => { s.g.rotation.y = (i % 2 ? Math.PI : 0) + (i % 3 - 1) * 0.35; });   // side-on to the viewer
  function lieDown(s, f) {           // f: 0 standing, 1 lying dead in the snow
    const e = f * f * (3 - 2 * f);
    s.body.position.y = 0.52 - e * 0.34; s.body.scale.set(1 + e * 0.05, 1 - e * 0.38, 1 + e * 0.12);
    s.head.position.set(0.56 + e * 0.1, 0.64 - e * 0.5, 0); s.head.rotation.z = -e * 0.6;
    s.legs.forEach(l => { l.scale.y = 1 - e * 0.95; });
    s.g.rotation.z = e * 0.12;
    s.wool.color.copy(s.base).lerp(DEAD, e);
    s.sh.material.opacity = 0.4 + e * 0.25;
  }

  // light snowfall and a thread of smoke
  const flakes = reduce ? 0 : 900, fp = new Float32Array(flakes * 3), fv = new Float32Array(flakes);
  for (let i = 0; i < flakes; i++) { fp[i * 3] = (rnd() - 0.5) * 80; fp[i * 3 + 1] = rnd() * 30; fp[i * 3 + 2] = (rnd() - 0.5) * 60; fv[i] = 0.5 + rnd(); }
  const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(fp, 3));
  const snow = new THREE.Points(fg, new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0.7 }));
  scene.add(snow);
  const puffs = [];
  for (let i = 0; i < 12; i++) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xd9dde8, transparent: true, depthWrite: false, opacity: 0 })); m.userData.t = i / 12; scene.add(m); puffs.push(m); }

  // labels pinned to the scene
  const ANCHORS = { ger: new THREE.Vector3(0, 3.1, 0), corral: new THREE.Vector3(cc.x, 1.15, cc.z - 1.2) };

  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h;
    camera.fov = w / h < 0.8 ? 44 : 28;
    if (w > 900) camera.setViewOffset(w, h, -w * 0.23, 0, w, h); else camera.clearViewOffset();   // laptops: camp sits right of the headline
    camera.updateProjectionMatrix();
    if (reduce && started) frame(0);   // no animation loop: redraw after a resize
  }
  new ResizeObserver(resize).observe(canvas); resize();
  let visible = true; new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible) loop(); }).observe(canvas);

  let progress = 0, t = 0, running = false, last = 0;
  // two camera shots: a low establishing view of the camp, then a higher view that looks
  // down into the corral for the moment the sheep die
  const SHOT = {
    wide: { pos: new THREE.Vector3(8, 3.6, 26), at: new THREE.Vector3(-4.2, 1.1, -1.5) },
    corral: { pos: new THREE.Vector3(-0.6, 9.1, 20), at: new THREE.Vector3(-6.9, 0.3, -3.1) },
    corralPhone: { pos: new THREE.Vector3(-6.5, 11, 19), at: new THREE.Vector3(-8.6, 0.2, -3.2) }   // tall screens: corral centred
  };
  if (window.__shot) Object.assign(SHOT.corral, window.__shot);
  const camPos = new THREE.Vector3(), camAt = new THREE.Vector3();
  const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
  function frame(dt) {
    t += dt;
    const sway = reduce ? 0 : Math.sin(t * 0.18) * 0.25;
    const k = ease((progress - 0.22) / 0.3);            // crane up while beat 2 plays
    const end = camera.aspect < 0.8 ? SHOT.corralPhone : SHOT.corral;
    camPos.lerpVectors(SHOT.wide.pos, end.pos, k); camPos.x += sway + (1 - k) * progress * 5;
    camAt.lerpVectors(SHOT.wide.at, end.at, k);
    camera.position.copy(camPos); camera.lookAt(camAt); camera.updateMatrixWorld();   // labels must use this frame's camera, not the last one
    ridgeLayers.forEach((m, j) => { m.position.x = -progress * (j + 1) * 6; });   // parallax
    // deaths: one sheep after another, in step with the counter on the page
    const n = lostN * Math.min(1, Math.max(0, (progress - 0.5) / 0.3));
    lost.forEach((s, i) => lieDown(s, Math.min(1, Math.max(0, (n - i) * 1.6))));
    if (flakes) {
      const p = snow.geometry.attributes.position.array;
      for (let i = 0; i < flakes; i++) { p[i * 3 + 1] -= fv[i] * dt * 1.2; p[i * 3] += dt * 0.3; if (p[i * 3 + 1] < 0) { p[i * 3 + 1] = 30; p[i * 3] = (rnd() - 0.5) * 80; } }
      snow.geometry.attributes.position.needsUpdate = true;
      puffs.forEach(m => { m.userData.t = (m.userData.t + dt * 0.05) % 1; const k = m.userData.t;
        m.position.set(0.25 + k * 2.6, 3.8 + k * 2.4, 0.15 - k * 0.8); m.scale.setScalar(0.3 + k * 1.3); m.material.opacity = Math.sin(k * Math.PI) * 0.22; });
    }
    if (opts.labels) {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      for (const [k, el] of Object.entries(opts.labels)) {
        const v = ANCHORS[k].clone().project(camera);
        const x = (v.x + 1) / 2 * w, y = (1 - v.y) / 2 * h;
        el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
        el.style.visibility = (x < 90 || x > w - 110 || y < 80 || y > h - 40) ? 'hidden' : '';   // never half off-screen
      }
    }
    if (progress < 0.995) renderer.render(scene, camera);   // fully covered by the page at the end: skip drawing
  }
  function loop() {
    if (running || reduce) return; running = true; last = performance.now();
    let slow = 0, seen = 0;
    const step = now => {
      if (!visible) { running = false; return; }
      const dt = (now - last) / 1000;
      // if this computer struggles (frames slower than ~45 per second), draw at 1x: smooth beats sharp
      if (PR > 1 && ++seen > 30) { slow = slow * 0.95 + (dt > 0.022 ? 0.05 : 0); if (slow > 0.6) { PR = 1; renderer.setPixelRatio(1); resize(); } }
      frame(Math.min(0.05, dt)); last = now; requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  function setProgress(p) { progress = Math.min(1, Math.max(0, p)); if (reduce) frame(0); }
  var started = true;                  // (var, so resize() can check it before this line runs)
  frame(0); loop();
  return { setProgress, lostN, sheepN };
}
