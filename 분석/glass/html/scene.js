// 3D 공통부 + 1·2장 부지. three.js 렌더러 하나를 장마다 옮겨 쓴다(C-MAPSS scene.js의 궤도 카메라·굵은 선·라벨·상자 맞춤을 옮겨 옴).
// 장면은 scene_plant.js(3·6장 설비), scene_data.js(4·5장), scene_alarm.js(7장 경보)가 K.reg로 등록한다. 색·재료·조명 값은 김고와 지침 05의 1-2·1-3과 12 고도화지침 1절.
(function () {
  var S = window.Scene3D = { ok: typeof THREE !== "undefined" };
  if (!S.ok) return;
  var T = THREE, RED = 0xed1c2a, HOT = 0xfbb584, MELT = 0xF37321;
  var renderer, camera, host = null, layer, mode = null, clock = new T.Clock();
  // 움직임은 기본으로 켠다(OS의 "애니메이션 효과 끔"은 따르지 않는다: 이 보고서는 움직임이 내용이다). 끄고 켜기는 머리줄 "움직임 끄기" 단추(app.js setMotion → S.motion), 선택은 localStorage glassMotion에 남는다
  var reduce = false; try { reduce = localStorage.getItem("glassMotion") === "0"; } catch (e) {}
  var MODES = {}, K = S._ = { T: T, RED: RED, HOT: HOT, MELT: MELT, reduce: reduce };
  S.SHADOW = true;  // 그림자 맵(지침 1-3). 느리면 false로
  S.PR12 = 1.5;     // 1·2장 pixelRatio 상한

  // ---------- 캔버스 무늬(12 고도화지침 1-2. 외부 그림 파일 없음) ----------
  function rnd(i, k) { var x = Math.sin(i * 127.1 + (k || 0) * 311.7) * 43758.5453; return x - Math.floor(x); }   // 번호로 정해지는 고정 난수(매번 같은 그림)
  function tex(w, h, draw) { var c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); var t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; return t; }
  function noise(x, w, h, n, amp, k) { for (var i = 0; i < n; i++) { var v = (rnd(i, k) - .5) * 2 * amp; x.fillStyle = v > 0 ? "rgba(255,255,255," + v + ")" : "rgba(0,0,0," + (-v) + ")"; var s = 1 + rnd(i, k + 1) * 2; x.fillRect(rnd(i, k + 2) * w, rnd(i, k + 3) * h, s, s); } }
  var TX = K.TX = {
    conc: tex(1024, 1024, function (x, w, h) { x.fillStyle = "#5a5a58"; x.fillRect(0, 0, w, h); noise(x, w, h, 4000, .06, 1); x.fillStyle = "#3f3f3d"; x.fillRect(0, 0, w, 2); x.fillRect(0, 0, 2, h); }),
    asph: tex(512, 512, function (x, w, h) { x.fillStyle = "#2a2a2c"; x.fillRect(0, 0, w, h); noise(x, w, h, 2500, .04, 5); }),
    corr: tex(256, 64, function (x, w, h) { for (var i = 0; i < 16; i++) { x.fillStyle = "#7a828a"; x.fillRect(i * 16, 0, 8, h); x.fillStyle = "#5c636a"; x.fillRect(i * 16 + 8, 0, 8, h); } var g = x.createLinearGradient(0, h * .8, 0, h); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,.25)"); x.fillStyle = g; x.fillRect(0, h * .8, w, h * .2); }),
    brick: tex(256, 256, function (x, w, h) { x.fillStyle = "#6e5f50"; x.fillRect(0, 0, w, h); for (var r = 0; r < 8; r++) for (var c = -1; c < 4; c++) { var v = Math.round((rnd(r * 5 + c, 9) - .5) * 2 * .05 * 255); x.fillStyle = "rgb(" + (154 + v) + "," + (134 + v) + "," + (112 + v) + ")"; x.fillRect(c * 64 + (r % 2 ? 32 : 0) + 1.5, r * 32 + 1.5, 61, 29); } }),
    grate: tex(128, 128, function (x, w, h) { x.fillStyle = "#000"; x.fillRect(0, 0, w, h); x.fillStyle = "#fff"; for (var i = 0; i < w; i += 16) { x.fillRect(i, 0, 4, h); x.fillRect(0, i, w, 4); } }),   // alphaMap(흰 = 보임)
    fence: tex(128, 128, function (x, w, h) { x.strokeStyle = "#8a8a8a"; x.lineWidth = 1.5; for (var i = -h; i < w + h; i += 16) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i + h, h); x.stroke(); x.beginPath(); x.moveTo(i, h); x.lineTo(i + h, 0); x.stroke(); } }),
    pool: (function () { var t = tex(64, 64, function (x) { var g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(255,240,214,1)"); g.addColorStop(1, "rgba(255,240,214,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); }); return t; })()
  };

  // ---------- 재료(12 고도화지침 1-3. 금속 광택 상한 metalness ≤ .6, roughness ≥ .35, 유리 판만 예외) ----------
  function std(c, o) { return new T.MeshStandardMaterial(Object.assign({ color: c, roughness: .8, metalness: .1 }, o || {})); }
  var B = K.B = {
    ground: std(0x111111, { roughness: .9 }), struct: std(0x3d4247, { metalness: .5, roughness: .5 }), dark: std(0x999999, { metalness: .5, roughness: .45 }),
    brick: std(0xffffff, { map: TX.brick, roughness: .95, metalness: 0 }), stone: std(0x777777, { roughness: .8 }),
    pt: std(0xcccccc, { metalness: .6, roughness: .35, emissive: MELT, emissiveIntensity: .15 }),
    ptGlass: std(0xcccccc, { metalness: .6, roughness: .35, emissive: MELT, emissiveIntensity: .15, transparent: true, opacity: .4, side: T.DoubleSide, depthWrite: false }),
    hot: std(HOT, { emissive: HOT, emissiveIntensity: .9, transparent: true, opacity: .9 }),
    melt: std(MELT, { emissive: MELT, emissiveIntensity: .7, transparent: true, opacity: .85 }), meltIn: std(MELT, { emissive: MELT, emissiveIntensity: .7, transparent: true, opacity: .45, depthWrite: false }),
    lid: std(0x555555, { transparent: true, opacity: .3, depthWrite: false, side: T.DoubleSide }),
    out: std(0x333333, { transparent: true, opacity: .25, depthWrite: false }),
    white: std(0xffffff, { emissive: 0xffffff, emissiveIntensity: 1, toneMapped: false }), red: std(RED, { emissive: RED, emissiveIntensity: .8, toneMapped: false }),
    grey6: std(0x666666), p1: std(0xffffff), p2: std(0x999999), p3: std(0x666666), road: std(0xffffff, { map: TX.asph, roughness: 1, metalness: 0 }), mark: std(0xd0d0d0, { roughness: 1 }),
    // 고도화: 부지·건물·설비 겉모습
    conc: std(0xffffff, { map: TX.conc, roughness: .95, metalness: 0 }), wall: std(0xffffff, { map: TX.corr, roughness: .6, metalness: .3 }), roof: std(0x4a4f55, { metalness: .3, roughness: .7 }),
    yellow: std(0xc9a227, { metalness: .2, roughness: .55 }), stay: std(0x2b2f33, { metalness: .5, roughness: .5 }), copper: std(0xb87333, { metalness: .6, roughness: .4 }),
    brickD: std(0xffffff, { map: TX.brick, roughness: .95, metalness: 0, side: T.DoubleSide }), trough: std(0x3d4247, { metalness: .5, roughness: .5, side: T.DoubleSide }),
    muffle: std(0x4a4a4a, { metalness: .1, roughness: .8 }), muffleG: std(0x4a4a4a, { metalness: .1, roughness: .8, transparent: true, opacity: .25, depthWrite: false, side: T.DoubleSide }), muffleF: std(0x4a4a4a, { metalness: .1, roughness: .8, transparent: true, opacity: .15, depthWrite: false, side: T.DoubleSide }),
    heater: std(MELT, { emissive: MELT, emissiveIntensity: .3 }), headW: std(0xffffff, { emissive: 0xffffff, emissiveIntensity: .2 }),
    sheet: std(0xa9c4c8, { metalness: .1, roughness: .15, transparent: true, opacity: .35, depthWrite: false, side: T.DoubleSide }),
    robot: std(0xd8d8d8, { metalness: .2, roughness: .5 }), joint: std(0x2b2b2b, { metalness: .2, roughness: .5 }), roller: std(0x9a9a9a, { metalness: .5, roughness: .45 }), cab: std(0x9aa0a6, { metalness: .3, roughness: .5 }),
    stack: std(0x6a6a68, { metalness: 0, roughness: .9 }), tcab: std(0x8a8f95, { metalness: .3, roughness: .5 }), tbox: std(0xbfc3c7, { metalness: .3, roughness: .5 }), wheel: std(0x151515, { roughness: .9 }),
    leaf: std(0x2e3a2c, { metalness: 0, roughness: 1 }), trunk: std(0x3a2e24, { metalness: 0, roughness: 1 }), body: std(0x3a4450, { metalness: 0, roughness: .8 }), helmet: std(0xe6e6e6, { metalness: 0, roughness: .8 }),
    win: std(0x2a2620, { emissive: 0xffe2b8, emissiveIntensity: .35 }), sky: std(0x2a2620, { emissive: 0xffe2b8, emissiveIntensity: .2 }), winOff: std(0x1c2026, { roughness: .4 }), lamp: std(0xffffff, { emissive: 0xffffff, emissiveIntensity: .8 }),
    grate: std(0x5a5f64, { alphaMap: TX.grate, alphaTest: .5, side: T.DoubleSide, metalness: .5, roughness: .5 }), fence: std(0xffffff, { map: TX.fence, transparent: true, alphaTest: .25, side: T.DoubleSide }),
    pipeA: std(0x8a8f95, { metalness: .5, roughness: .5 }), pipeB: std(0x6b8fa3, { metalness: .5, roughness: .5 }), gravel: std(0x3a3a38, { roughness: 1 })
  };
  K.std = std;
  var EDGE = new T.LineBasicMaterial({ color: 0x8a8a8a, transparent: true, opacity: .12 });   // 테두리 선: 평소 .12, 분해·선택 때 .45(K.edgeOp)
  var _bp = new T.Vector3();
  // 상자 UV를 실제 크기로 늘린다: tu = 가로 한 번에 몇 m, tv = 세로(0이면 면 높이에 1번)
  function uvBox(g, w, h, d, tu, tv) { var uv = g.attributes.uv, dm = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]]; for (var f = 0; f < 6; f++) for (var i = 0; i < 4; i++) { var n = f * 4 + i; uv.setXY(n, uv.getX(n) * dm[f][0] / tu, tv ? uv.getY(n) * dm[f][1] / tv : uv.getY(n)); } return g; }
  // 묶음(group)마다 재료를 따로 복제해 둔다 → 묶음 단위로 흐리게(.14) 할 수 있다
  function kit(g) {
    g.userData.mats = []; var cache = {};
    function m(base) { var c = cache[base.uuid]; if (!c) { c = cache[base.uuid] = base.clone(); c.userData = { op: base.opacity, tr: base.transparent, dw: base.depthWrite, edge: base === EDGE }; g.userData.mats.push(c); } return c; }
    function put(o, x, y, z, sh) { o.position.set(x || 0, y || 0, z || 0); if (sh && S.SHADOW) o.castShadow = true; g.add(o); return o; }
    var k = { g: g, m: m,
      mesh: function (geo, base, x, y, z, sh) { return put(new T.Mesh(geo, m(base)), x, y, z, sh); },
      box: function (w, h, d, base, x, y, z, sh) { return put(new T.Mesh(new T.BoxGeometry(w, h, d), m(base)), x, y, z, sh); },
      boxT: function (w, h, d, base, x, y, z, tu, tv, sh) { return put(new T.Mesh(uvBox(new T.BoxGeometry(w, h, d), w, h, d, tu || 1, tv == null ? tu || 1 : tv), m(base)), x, y, z, sh); },
      cyl: function (rt, rb, h, base, x, y, z, seg, open, ts, tl) { return put(new T.Mesh(new T.CylinderGeometry(rt, rb, h, seg || 24, 1, !!open, ts || 0, tl == null ? Math.PI * 2 : tl), m(base)), x, y, z); },
      // 가로(x축) 원기둥
      cylx: function (r, len, base, x, y, z, seg, open) { var o = k.cyl(r, r, len, base, x, y, z, seg, open); o.rotation.z = Math.PI / 2; return o; },
      tube: function (pts, r, base) { var c = new T.CatmullRomCurve3(pts.map(function (p) { return new T.Vector3(p[0], p[1], p[2] || 0); }), false, "catmullrom", .1); return put(new T.Mesh(new T.TubeGeometry(c, pts.length * 10, r, 12, false), m(base))); },
      edge: function (mesh, ang) { mesh.add(new T.LineSegments(new T.EdgesGeometry(mesh.geometry, ang || 20), m(EDGE))); return mesh; },
      inst: function (geo, base, n) { var im = new T.InstancedMesh(geo, m(base), n); im.frustumCulled = false; g.add(im); return im; },
      // 난간(노랑, 높이 1.1): 위·가운데 가로대 + 1.5 m 간격 기둥
      rail: function (x0, z0, x1, z1, y, base) { var len = Math.hypot(x1 - x0, z1 - z0), ry = -Math.atan2(z1 - z0, x1 - x0), n = Math.max(1, Math.round(len / 1.5)), b = base || B.yellow; [1.1, .55].forEach(function (h) { k.box(len, .06, .06, b, (x0 + x1) / 2, y + h, (z0 + z1) / 2).rotation.y = ry; }); for (var i = 0; i <= n; i++) k.box(.06, 1.1, .06, b, x0 + (x1 - x0) * i / n, y + .55, z0 + (z1 - z0) * i / n); },
      // 그레이팅 발판(가로 w × 세로 d, 1 m마다 무늬 1번)
      grate: function (w, d, x, y, z) { var o = k.boxT(w, .06, d, B.grate, x, y, z, 1, 1); o.receiveShadow = S.SHADOW; return o; },
      keep: function (o) { o.userData.keep = true; return o; }
    };
    return k;
  }
  function fade(g, kf) { g.userData.mats.forEach(function (c) { var tr = c.userData.tr || kf < 1; c.opacity = c.userData.op * kf; c.depthWrite = kf >= 1 && c.userData.dw; if (c.transparent !== tr) { c.transparent = tr; c.needsUpdate = true; } }); }
  K.kit = kit; K.fade = fade;
  K.edgeOp = function (g, op) { g.userData.mats.forEach(function (c) { if (c.userData.edge) { c.opacity = c.opacity / c.userData.op * op; c.userData.op = op; } }); };
  // 같은 재료의 고정 물체를 한 덩어리로 합친다(그리기 호출 줄이기). 움직이는 것(keep)·누를 자리(key)·입자·정점 색 물체는 그대로 둔다
  function bake(g) {
    var by = {}, ln = {}, ks = [];
    g.children.slice().forEach(function (o) {
      if (!o.isMesh || o.isInstancedMesh || o.userData.keep || o.userData.key != null || o.material.visible === false || o.geometry.attributes.color || !o.geometry.attributes.normal) return;
      if (o.children.some(function (c) { return !c.isLineSegments; })) return;
      o.updateMatrix();
      o.children.forEach(function (c) { var e = ln[c.material.uuid] || (ln[c.material.uuid] = { m: c.material, p: [] }), a = c.geometry.attributes.position; for (var i = 0; i < a.count; i++) { _bp.fromBufferAttribute(a, i).applyMatrix4(o.matrix); e.p.push(_bp.x, _bp.y, _bp.z); } });
      var key = o.material.uuid + (o.castShadow ? "c" : "") + (o.receiveShadow ? "r" : "") + o.renderOrder;
      if (!by[key]) ks.push(by[key] = { m: o.material, c: o.castShadow, r: o.receiveShadow, ro: o.renderOrder, p: [], n: [], u: [] });
      var e2 = by[key], gg = (o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone()).applyMatrix4(o.matrix), A = gg.attributes, i2;
      for (i2 = 0; i2 < A.position.count; i2++) { e2.p.push(A.position.getX(i2), A.position.getY(i2), A.position.getZ(i2)); e2.n.push(A.normal.getX(i2), A.normal.getY(i2), A.normal.getZ(i2)); e2.u.push(A.uv ? A.uv.getX(i2) : 0, A.uv ? A.uv.getY(i2) : 0); }
      g.remove(o);
    });
    ks.forEach(function (e) { var geo = new T.BufferGeometry(); geo.setAttribute("position", new T.Float32BufferAttribute(e.p, 3)); geo.setAttribute("normal", new T.Float32BufferAttribute(e.n, 3)); geo.setAttribute("uv", new T.Float32BufferAttribute(e.u, 2)); var me = new T.Mesh(geo, e.m); me.castShadow = e.c; me.receiveShadow = e.r; me.renderOrder = e.ro; me.frustumCulled = false; g.add(me); });
    Object.keys(ln).forEach(function (q) { var geo = new T.BufferGeometry(); geo.setAttribute("position", new T.Float32BufferAttribute(ln[q].p, 3)); var l = new T.LineSegments(geo, ln[q].m); l.frustumCulled = false; g.add(l); });
    return g;
  }
  K.bake = bake;
  // 5장: 옛 조명 그대로(12 지침 8절 — 5장은 캡처만 다시)
  function lights(sc, tgt, span) {
    sc.add(new T.HemisphereLight(0xffffff, 0x222222, .6));
    var d = new T.DirectionalLight(0xffffff, 1.2); d.position.set(tgt[0] - span, tgt[1] + span * 1.4, tgt[2] + span); d.target.position.set(tgt[0], tgt[1], tgt[2]); sc.add(d); sc.add(d.target);
    if (S.SHADOW) { d.castShadow = true; d.shadow.mapSize.set(1024, 1024); d.shadow.bias = -.0005; var c = d.shadow.camera; c.left = -span; c.right = span; c.top = span; c.bottom = -span; c.near = 1; c.far = span * 5; }
    var r = new T.DirectionalLight(0xffffff, .5); r.position.set(tgt[0] + span, tgt[1] + span * .4, tgt[2] - span * 1.5); sc.add(r);
  }
  K.lights = lights;
  // 밤 조명(12 지침 1-4): 반구광 + 달빛(그림자 1개) + 뒤 테두리광. span = 그림자 카메라 반폭, map = 그림자 맵 크기
  K.night = function (sc, tgt, span, map) {
    sc.add(new T.HemisphereLight(0x8ea0b5, 0x0a0a0a, .35));
    var f = span / 160, d = new T.DirectionalLight(0xc8d4e6, .9); d.position.set(tgt[0] - 120 * f, tgt[1] + 180 * f, tgt[2] + 140 * f); d.target.position.set(tgt[0], tgt[1], tgt[2]); sc.add(d); sc.add(d.target);
    if (S.SHADOW) { d.castShadow = true; d.shadow.mapSize.set(map, map); d.shadow.bias = -.0004; d.shadow.normalBias = .02; var c = d.shadow.camera; c.left = -span; c.right = span; c.top = span; c.bottom = -span; c.near = 1; c.far = span * 5; }
    var r = new T.DirectionalLight(0xffffff, .35); r.position.set(tgt[0] + span, tgt[1] + span * .4, tgt[2] - span * 1.5); sc.add(r); return d;
  };
  K.glow = function (sc, x, y, z, dist, k) { var p = new T.PointLight(MELT, k || .6, dist); p.position.set(x, y, z); sc.add(p); return p; };
  // 바닥: 콘크리트 무늬(8 m마다 1번). 격자선은 없앴다(12 지침 0-1)
  K.floor = function (sc, cx, cz, w, d, y) {
    var g = new T.PlaneGeometry(w, d), uv = g.attributes.uv; for (var i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / 8, uv.getY(i) * d / 8);
    var fl = new T.Mesh(g, B.conc); fl.rotation.x = -Math.PI / 2; fl.position.set(cx, y, cz); fl.receiveShadow = S.SHADOW; sc.add(fl); return fl;
  };
  // 금속 반사용 환경(백금 재료에만 붙인다)
  K.env = function () {
    var sc = new T.Scene(), bm = function (c) { return new T.MeshBasicMaterial({ color: c, side: T.DoubleSide }); };
    sc.add(new T.Mesh(new T.BoxGeometry(120, 120, 120), new T.MeshBasicMaterial({ color: 0x000000, side: T.BackSide })));
    var top = new T.Mesh(new T.PlaneGeometry(40, 10), bm(new T.Color(3, 3, 3))); top.rotation.x = Math.PI / 2; top.position.y = 20; sc.add(top);
    [-1, 1].forEach(function (k) { var sp = new T.Mesh(new T.PlaneGeometry(40, 16), bm(0x777777)); sp.position.set(0, 4, k * 26); sc.add(sp); });
    var pm = new T.PMREMGenerator(renderer), t = pm.fromScene(sc, .04).texture; pm.dispose(); return t;
  };

  // ---------- 굵은 선(원기둥 토막 묶음)·입자 도구 ----------
  var UP = new T.Vector3(0, 1, 0), _m = new T.Matrix4(), _q = new T.Quaternion(), _s = new T.Vector3(), _p = new T.Vector3(), _d = new T.Vector3(), _sa = new T.Vector3(), _sd = new T.Vector3(), _e = new T.Euler();
  function V(x, y, z) { return new T.Vector3(x, y, z); }
  K.V = V;
  K.segLine = function (n, r, mat, p) { var m = new T.InstancedMesh(new T.CylinderGeometry(r, r, 1, 8), mat, n); m.frustumCulled = false; m.count = 0; p.add(m); return m; };
  function setSeg(m, i, a, b) { _sd.subVectors(b, a); var len = _sd.length() || 1e-4; _q.setFromUnitVectors(UP, _sd.divideScalar(len)); _s.set(1, len, 1); m.setMatrixAt(i, _m.compose(_sa.addVectors(a, b).multiplyScalar(.5), _q, _s)); }
  K.setLine = function (m, pts) { for (var i = 0; i < pts.length - 1; i++) setSeg(m, i, pts[i], pts[i + 1]); m.count = pts.length - 1; m.instanceMatrix.needsUpdate = true; };
  // 입자 하나 놓기: 위치·크기(0이면 안 보임)·회전
  K.put = function (im, i, x, y, z, s, rx, ry) { _e.set(rx || 0, ry || 0, 0); _q.setFromEuler(_e); _s.set(s, s, s); im.setMatrixAt(i, _m.compose(_p.set(x, y, z), _q, _s)); };
  K.putS = function (im, i, x, y, z, sx, sy, sz) { _q.set(0, 0, 0, 1); _s.set(sx, sy, sz); im.setMatrixAt(i, _m.compose(_p.set(x, y, z), _q, _s)); };
  K.rnd = rnd;
  // 인스턴스 하나 놓기(축별 크기 + y축 회전)
  K.putM = function (im, i, x, y, z, sx, sy, sz, ry) { _e.set(0, ry || 0, 0); _q.setFromEuler(_e); _s.set(sx, sy == null ? sx : sy, sz == null ? sx : sz); im.setMatrixAt(i, _m.compose(_p.set(x, y, z), _q, _s)); };
  K.k01 = function (v) { return Math.max(0, Math.min(1, v)); };
  K.polyAt = function (pts, u, out) {  // 꺾은선 위 u(0~1) 지점
    var L = 0, i, ls = []; for (i = 0; i < pts.length - 1; i++) { ls.push(pts[i].distanceTo(pts[i + 1])); L += ls[i]; }
    var d = u * L; for (i = 0; i < ls.length; i++) { if (d <= ls[i] || i === ls.length - 1) return out.copy(pts[i]).lerp(pts[i + 1], ls[i] ? Math.min(1, d / ls[i]) : 0); d -= ls[i]; }
  };

  // ---------- 카메라(직접 만든 궤도 조작) ----------
  var orb = K.orb = { tgt: new T.Vector3(), dist: 300, th: .5, ph: .95 }, fly = null, lim = { min: 40, max: 520 };
  function sph(off) { var d = Math.hypot(off[0], off[1], off[2]); return { dist: d, th: Math.atan2(off[0], off[2]), ph: Math.acos(off[1] / d) }; }
  function flyTo(tgt, s, dur) {
    if (K.reduce || dur === 0) { orb.tgt.set(tgt[0], tgt[1], tgt[2]); orb.dist = s.dist; orb.th = s.th; orb.ph = s.ph; fly = null; return; }
    var th = s.th; while (th - orb.th > Math.PI) th -= 2 * Math.PI; while (orb.th - th > Math.PI) th += 2 * Math.PI;
    fly = { t0: performance.now(), dur: dur || 1000, a: { tgt: orb.tgt.clone(), dist: orb.dist, th: orb.th, ph: orb.ph }, b: { tgt: new T.Vector3(tgt[0], tgt[1], tgt[2]), dist: s.dist, th: th, ph: s.ph } };
  }
  function ease(t) { return t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
  function applyOrb() {
    if (fly) {
      var k = Math.min(1, (performance.now() - fly.t0) / fly.dur), e = ease(k);
      orb.tgt.lerpVectors(fly.a.tgt, fly.b.tgt, e); orb.dist = fly.a.dist + (fly.b.dist - fly.a.dist) * e;
      orb.th = fly.a.th + (fly.b.th - fly.a.th) * e; orb.ph = fly.a.ph + (fly.b.ph - fly.a.ph) * e; if (k >= 1) fly = null;
    }
    var s = Math.sin(orb.ph);
    camera.position.set(orb.tgt.x + orb.dist * s * Math.sin(orb.th), orb.tgt.y + orb.dist * Math.cos(orb.ph), orb.tgt.z + orb.dist * s * Math.cos(orb.th));
    camera.lookAt(orb.tgt);
  }
  K.flyTo = flyTo; K.ease = ease; K.sph = sph; K.flying = function () { return !!fly; }; K.dragging = function () { return !!drag; };
  K.setLim = function (a, b) { lim = { min: a, max: b }; };
  // 상자 [x0,y0,z0,x1,y1,z1]의 화면 상자(px)
  var fcam;
  function boxPx(bx, cam) {
    var w = host.clientWidth, h = host.clientHeight, o = [1e9, 1e9, -1e9, -1e9];
    for (var k = 0; k < 8; k++) { _p.set(bx[k & 1 ? 3 : 0], bx[k & 2 ? 4 : 1], bx[k & 4 ? 5 : 2]).project(cam); var x = (_p.x + 1) / 2 * w, y = (1 - _p.y) / 2 * h; o[0] = Math.min(o[0], x); o[1] = Math.min(o[1], y); o[2] = Math.max(o[2], x); o[3] = Math.max(o[3], y); }
    return o;
  }
  K.boxPx = function (bx) { return boxPx(bx, camera); };
  // 각도(th·ph)는 그대로 두고 상자가 3D 칸 안쪽(pad = [왼, 위, 오, 아래] px 여백)에 꽉 차게 목표점·거리를 맞춘다
  function frame(bx, c, pad) {
    var w = host.clientWidth, h = host.clientHeight, sp = Math.sin(c.ph); pad = pad || [28, 52, 28, 28]; if (mode !== "pred" && mode !== "alarm") pad = [pad[0], Math.max(pad[1], (S.topPad || 44) + 8), pad[2], pad[3] + (S.botPad || 0)];
    var R = [pad[0], pad[1], w - pad[2], h - pad[3]], tgt = V((bx[0] + bx[3]) / 2, (bx[1] + bx[4]) / 2, (bx[2] + bx[5]) / 2), dist = 60;
    fcam = fcam || camera.clone(); fcam.aspect = w / h; fcam.clearViewOffset(); fcam.updateProjectionMatrix();
    for (var it = 0; it < 12; it++) {
      fcam.position.set(tgt.x + dist * sp * Math.sin(c.th), tgt.y + dist * Math.cos(c.ph), tgt.z + dist * sp * Math.cos(c.th)); fcam.lookAt(tgt); fcam.updateMatrixWorld();
      var q = boxPx(bx, fcam), sc = Math.max((q[2] - q[0]) / (R[2] - R[0]), (q[3] - q[1]) / (R[3] - R[1]));
      if (it < 11) dist = Math.max(lim.min, Math.min(lim.max, dist * sc * 1.005));
      var u = 2 * dist * Math.tan(fcam.fov * Math.PI / 360) / h, e = fcam.matrixWorld.elements;
      tgt.addScaledVector(_d.set(e[0], e[1], e[2]), ((q[0] + q[2]) / 2 - (R[0] + R[2]) / 2) * u).addScaledVector(_d.set(e[4], e[5], e[6]), -((q[1] + q[3]) / 2 - (R[1] + R[3]) / 2) * u);
    }
    return { tgt: [tgt.x, tgt.y, tgt.z], dist: dist, th: c.th, ph: c.ph };
  }
  K.frame = frame; K.reduce = reduce; S.motion = function (on) { K.reduce = !on; };

  // ---------- 3D 이름표(DOM). 바탕 #000, 한 번에 4개 이하(등록한 순서대로 앞의 4개만) ----------
  var dyn = [];
  // pos = Vector3 또는 함수, show = 함수, click = 함수(있으면 누를 수 있다), cls = 모양 클래스
  // fix = function (w, h, px, py, hw, hh) → [x, y]: 이름표를 칸의 정한 자리(주인공 상자 밖)에 두고 1px 지시선으로 대상을 가리킨다
  K.lab = function (md, text, pos, show, click, cls, fix) {
    var d = document.createElement(click ? "button" : "div"); d.className = "lbl " + (cls || ""); d.textContent = text; layer.appendChild(d);
    if (click) { d.type = "button"; d.addEventListener("click", click); }
    var o = { m: md, el: d, pos: pos, show: show || function () { return true; }, fix: fix, ax: /\bax\b/.test(cls || "") }; dyn.push(o);
    if (fix) { o.lead = document.createElement("i"); o.lead.className = "lead"; layer.insertBefore(o.lead, layer.firstChild); }
    return o;
  };
  var placed = [];
  function place(el, wp) {
    _p.copy(wp).project(camera); var w = host.clientWidth, h = host.clientHeight;
    if (_p.z > 1) { el.style.display = "none"; return false; }
    el.style.display = ""; var hw = el.offsetWidth / 2, hh = el.offsetHeight, full = mode === "intro";   // 화면 전체 3D는 인트로뿐(2장은 v7부터 3D 칸)
    if ((full || mode === "site") && (Math.abs(_p.x) > 1 || Math.abs(_p.y) > 1)) { el.style.display = "none"; return false; }   // 화면 전체 3D: 화면 밖 구역 이름표는 숨긴다
    var x = Math.max(hw + 8, Math.min(w - hw - 8, (_p.x + 1) / 2 * w)), y = (1 - _p.y) / 2 * h - 10, y0 = y;
    for (var k = 0, n = 0; k < placed.length && n < 30; k++) { var q = placed[k]; if (Math.abs(q[0] - x) < q[2] + hw + 8 && y - hh < q[1] + 8 && y > q[1] - q[3] - 8) { y = q[1] - q[3] - 9; k = -1; n++; } }
    var top = full ? blockTop : mode === "site" ? 4 : (S.topPad || 44);  // 3D 칸: 왼쪽 위 예시 이름표 자리 아래
    if (y - hh < top) { y = y0; for (k = 0, n = 0; k < placed.length && n < 30; k++) { q = placed[k]; if (Math.abs(q[0] - x) < q[2] + hw + 8 && y - hh < q[1] + 8 && y > q[1] - q[3] - 8) { y = q[1] + hh + 9; k = -1; n++; } } }
    if (y - hh < top || y > h - 4 || blocks.some(function (r) { return x + hw > r[0] - 8 && x - hw < r[2] + 8 && y > r[1] - 8 && y - hh < r[3] + 8; })) { el.style.display = "none"; return false; }
    placed.push([x, y, hw, hh]); el.style.left = x + "px"; el.style.top = y + "px"; return true;
  }
  function placeFix(o, wp) {
    _p.copy(wp).project(camera); var w = host.clientWidth, h = host.clientHeight, el = o.el; el.style.display = "";
    var hw = el.offsetWidth / 2, hh = el.offsetHeight, px = (_p.x + 1) / 2 * w, py = (1 - _p.y) / 2 * h, a = o.fix(w, h, px, py, hw, hh);
    var x = Math.max(hw + 8, Math.min(w - hw - 8, a[0])), y = Math.max(hh + 4, Math.min(h - 6, a[1]));
    el.style.left = x + "px"; el.style.top = y + "px"; placed.push([x, y, hw, hh]);
    var cx = Math.max(x - hw, Math.min(x + hw, px)), cy = Math.max(y - hh, Math.min(y, py)), dx = px - cx, dy = py - cy, len = Math.hypot(dx, dy), ld = o.lead.style;   // 지시선: 이름표 가장자리 → 대상
    ld.display = len > 6 ? "" : "none"; ld.left = cx + "px"; ld.top = cy + "px"; ld.width = len + "px"; ld.transform = "rotate(" + Math.atan2(dy, dx) + "rad)";
  }
  var blocks = [], blockTop = 0, BLOCK = ".intro-txt, .eye, h2, .intro-src";
  function updLabels() {
    placed = []; blocks = []; blockTop = 0;
    if (mode === "intro") {  // 화면 전체가 3D인 장: 글·조작부 상자를 피한다
      var hr = host.getBoundingClientRect(); host.parentNode.querySelectorAll(BLOCK).forEach(function (e) { var r = e.getBoundingClientRect(); if (r.width) blocks.push([r.left - hr.left, r.top - hr.top, r.right - hr.left, r.bottom - hr.top]); });
      ["#pager", ".quick"].forEach(function (q) { var e = document.querySelector(q), r = e.getBoundingClientRect(); blocks.push([r.left, r.top, r.right, r.bottom]); });
      blockTop = document.getElementById("hd").offsetHeight;
    }
    var n = 0, on = [];
    dyn.forEach(function (o) { var s = o.m === mode && o.show(); if (!s) { o.el.style.display = "none"; if (o.lead) o.lead.style.display = "none"; } else on.push(o); });
    on.forEach(function (o) { if (o.fix) { placeFix(o, typeof o.pos === "function" ? o.pos() : o.pos); if (!o.ax) n++; } });   // 고정 자리 먼저(다른 이름표가 피한다). 축 이름(ax)은 4개 제한에서 뺀다
    on.forEach(function (o) { if (o.fix) return; if (n >= (mode === "site" ? 8 : mode === "plant" ? 9 : 4)) { o.el.style.display = "none"; return; } if (place(o.el, typeof o.pos === "function" ? o.pos() : o.pos)) n++; });
  }

  // ---------- 조작 ----------
  var drag = null, ray = new T.Raycaster(), ndc = new T.Vector2();
  function hit(e) {
    var md = MODES[mode]; if (!md || !md.pick) return null; var r = renderer.domElement.getBoundingClientRect();
    ndc.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1); ray.setFromCamera(ndc, camera);
    var h = ray.intersectObjects(md.pick(), false), sec = false; if (!h.length && md.pick2) { h = ray.intersectObjects(md.pick2(), false); sec = true; }   // pick2 = 뒤 순위(센서를 먼저 잡고, 없으면 설비 상자)
    S.hit2 = sec; return h.length ? h[0].object.userData.key : null;
  }
  function bindInput(cv) {
    var pts = {}, pinch = 0, lastH = null, lastS = false;
    function gap() { var p = Object.keys(pts).map(function (k) { return pts[k]; }); return Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]); }
    cv.addEventListener("pointerdown", function (e) {
      if (mode === "intro") return; pts[e.pointerId] = [e.clientX, e.clientY];
      if (Object.keys(pts).length === 2) { drag = null; pinch = gap(); return; }
      drag = { x: e.clientX, y: e.clientY, moved: false }; cv.setPointerCapture(e.pointerId); S.onUser && S.onUser();
    });
    ["pointerup", "pointercancel"].forEach(function (ev) { cv.addEventListener(ev, function (e) { delete pts[e.pointerId]; pinch = 0; }); });
    cv.addEventListener("pointermove", function (e) {
      if (pts[e.pointerId]) pts[e.pointerId] = [e.clientX, e.clientY];
      if (pinch && Object.keys(pts).length === 2) { var g = gap(); fly = null; orb.dist = Math.max(lim.min, Math.min(lim.max, orb.dist * pinch / g)); pinch = g; return; }
      if (!drag) { var hk = hit(e); cv.style.cursor = hk != null ? "pointer" : "grab"; if (hk !== lastH || S.hit2 !== lastS) { lastH = hk; lastS = S.hit2; S.onHover && S.onHover(mode, hk, S.hit2); } return; }
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
      fly = null; orb.th -= dx * .005; orb.ph = Math.max(.15, Math.min(1.5, orb.ph - dy * .005)); drag.x = e.clientX; drag.y = e.clientY;
    });
    cv.addEventListener("pointerup", function (e) { if (drag && !drag.moved) { var k = hit(e); if (k != null && S.onPick) S.onPick(mode, k, S.hit2); } drag = null; });
  }

  // ---------- 1·2장 부지(12 고도화지침 2절. 단위 m, x = 동, z = 남, y = 위). 밤 공장: 왼쪽 위 단 = 원료·용해·청징·교반(고온동), 가운데 = 성형 탑, 오른쪽 아래 단 = 후공정동 ----------
  // 배치·크기·높이 비율은 특허 공정 순서에 맞춘 설명용 예시다(실제 크기 확인 안 됨, 10_김샅샅_설비외형.md). 높이 숫자는 화면에 쓰지 않는다
  var Z = window.C.zones, site, pickS = [], ring, movers = [], heat, pulses = [], pulseT = 0, truckG, truckCurve, sheetIM, SK = {}, siteA = { streams: [], spin: [], site: true }, sft = 0;
  var TH = 52, HY = 41.3, HZ = -31, FS = 40.2, HH = 58, CH = 72;   // 탑 높이, 고온동 설비를 올린 높이(3장 작업대 4 → 45.3. 교반조 바닥 관 y = 보울 y 46.2 → 유리가 수평으로 간 뒤 내려간다. 3장과 같은 방향), 설비 z, 성형부를 올린 높이(아이소파이프가 탑 72~85%), 고온동 높이, 굴뚝 높이
  // 구역별 카메라(목표, 거리, th, ph)·투명하게 할 건물·바닥 고리(중심 x, y, z, 반지름 = 설비 상자 대각선 × 1.1 ÷ 2)
  var ZV = [
    { v: [70, .75, 1.05], fade: ["batch"], ring: [-85, .3, -33, 22] }, { v: [55, .45, 1.10], fade: ["hot", "hotF"], ring: [-39, HY + 4.2, -31, 8] }, { v: [40, .40, 1.15], fade: ["hot", "hotF"], ring: [-19, HY + 4.2, -31, 5.5] },
    { v: [35, .35, 1.15], fade: ["hot", "hotF"], ring: [-6, HY + 4.2, -31, 4] }, { v: [45, .30, 1.25], fade: ["tUp", "tUpF", "tLow", "tLowF"], ring: [15, 37.5, -32, 10.5] }, { v: [35, .20, 1.35], fade: ["tUp", "tUpF", "tLow", "tLowF"], ring: [15, 29.2, -32, 9.5] },
    { v: [95, .45, 1.20], fade: ["tLow", "tLowF", "post"], ring: [15, .3, -18, 46] }];
  function buildSite() {
    site = new T.Scene(); site.background = new T.Color(0x000000); site.fog = new T.Fog(0x000000, 220, 600); K.night(site, [0, 10, -10], 160, 2048);
    K.glow(site, -39, HY + 12, HZ, 60, 1.2); K.glow(site, 15, 38, -30, 40, 1.0);
    var i, j, base = kit(new T.Group()); site.add(base.g);
    ["batch", "hot", "hotF", "tUp", "tUpF", "tLow", "tLowF", "post", "in"].forEach(function (n) { var g = new T.Group(); site.add(g); SK[n] = kit(g); });
    function pick(key, x0, x1, y0, y1, z0, z1) { var m = new T.Mesh(new T.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), new T.MeshBasicMaterial({ visible: false })); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); m.userData.key = key; site.add(m); pickS.push(m); }
    // 골강판 벽 4면 + 지붕. 남쪽(앞) 벽은 따로 묶어 인트로에서 그 벽만 투명하게 할 수 있다
    function shed(k, kf, x0, x1, z0, z1, y0, y1, roof) {
      var w = x1 - x0, d = z1 - z0, h = y1 - y0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, cy = (y0 + y1) / 2;
      k.boxT(w, h, .3, B.wall, cx, cy, z0, 4, 0, true); kf.boxT(w, h, .3, B.wall, cx, cy, z1, 4, 0, true); k.boxT(.3, h, d, B.wall, x0, cy, cz, 4, 0, true); k.boxT(.3, h, d, B.wall, x1, cy, cz, 4, 0, true);
      if (roof !== false) k.box(w + .6, .4, d + .6, B.roof, cx, y1 + .2, cz, true);
    }
    // --- 바닥: 부지 밖 어두운 땅(안개로 흐려짐) + 콘크리트 부지 300×200 + 도로 고리(폭 8) ---
    var far = new T.Mesh(new T.PlaneGeometry(1600, 1600), B.road.clone()); far.material.map = TX.asph.clone(); far.material.map.repeat.set(266, 266); far.material.map.needsUpdate = true; far.material.color.setHex(0x888888); far.rotation.x = -Math.PI / 2; far.position.y = -.06; site.add(far);
    K.floor(site, 0, 0, 300, 200, 0);
    function road(x0, x1, z0, z1) { var o = base.boxT(x1 - x0, .04, z1 - z0, B.road, (x0 + x1) / 2, .03, (z0 + z1) / 2, 6, 6); o.receiveShadow = S.SHADOW; }
    road(-142, 142, -95, -87); road(-142, 142, 84, 92); road(-142, -134, -87, 84); road(134, 142, -87, 84); road(-4, 4, 92, 122); road(-300, 300, 122, 130); road(85, 134, -16, 28); road(-98, -74, 13, 42);
    var dash = [], edgeL = []; for (i = -138; i <= 135; i += 6) { dash.push([i + 1.5, -91, 0], [i + 1.5, 88, 0]); } for (i = -84; i <= 81; i += 6) { dash.push([-138, i + 1.5, 1], [138, i + 1.5, 1]); }
    var dm = base.inst(new T.BoxGeometry(3, .02, .15), B.mark, dash.length); dash.forEach(function (p, n) { K.putM(dm, n, p[0], .06, p[1], 1, 1, 1, p[2] ? Math.PI / 2 : 0); }); dm.instanceMatrix.needsUpdate = true;
    [[-95.2, 0], [-86.8, 0], [84.2, 0], [91.8, 0]].forEach(function (e) { base.box(284, .02, .12, B.yellow, 0, .06, e[0]); }); [-141.8, -134.2, 134.2, 141.8].forEach(function (x) { base.box(.12, .02, 171, B.yellow, x, .06, -1.5); });
    // --- 울타리 300×200(기둥 3 m 간격, 높이 2.4, 철망 무늬) + 정문·경비동 ---
    var posts = []; for (i = -150; i <= 150; i += 3) { posts.push([i, -100]); if (Math.abs(i) > 6) posts.push([i, 100]); } for (i = -97; i <= 97; i += 3) posts.push([-150, i], [150, i]);
    var pim = base.inst(new T.CylinderGeometry(.05, .05, 2.4, 6), B.struct, posts.length); posts.forEach(function (p, n) { K.putM(pim, n, p[0], 1.2, p[1], 1); }); pim.instanceMatrix.needsUpdate = true;
    function mesh(x0, z0, x1, z1) { var len = Math.hypot(x1 - x0, z1 - z0), g = new T.PlaneGeometry(len, 2.4), uv = g.attributes.uv; for (var q = 0; q < uv.count; q++) uv.setXY(q, uv.getX(q) * len / 2, uv.getY(q) * 1.2); var o = base.mesh(g, B.fence, (x0 + x1) / 2, 1.2, (z0 + z1) / 2); o.rotation.y = -Math.atan2(z1 - z0, x1 - x0); o.userData.keep = true; }
    mesh(-150, -100, 150, -100); mesh(-150, 100, -6, 100); mesh(6, 100, 150, 100); mesh(-150, -100, -150, 100); mesh(150, -100, 150, 100);
    base.boxT(6, 3.2, 4, B.conc, 11, 1.6, 95, 8, 8, true); base.box(6.6, .3, 4.6, B.roof, 11, 3.35, 95); base.box(.1, 1.2, 2.4, B.win, 7.95, 2, 95); base.box(6.5, .12, .12, B.mark, 2.2, 1.1, 99.5); base.box(.3, 1.2, .3, B.struct, 5.6, .6, 99.5);
    // --- ① 원료: 사일로 3(지름 7, 몸통 16, 원뿔 4, 다리 6) + 배합동 + 덮개 컨베이어 ---
    [-45, -33, -21].forEach(function (sz) {
      var sx = -100; base.cyl(3.5, 3.5, 16, B.wall, sx, 18, sz, 24).castShadow = S.SHADOW; base.cyl(3.5, .6, 4, B.wall, sx, 8, sz, 24); base.cyl(3.6, 3.6, .3, B.roof, sx, 26.15, sz, 24);
      for (j = 0; j < 4; j++) base.box(.35, 10, .35, B.struct, sx + (j % 2 ? 2.4 : -2.4), 5, sz + (j < 2 ? 2.4 : -2.4), true);
      var rl = base.mesh(new T.TorusGeometry(3.4, .05, 6, 32), B.yellow, sx, 27.4, sz); rl.rotation.x = Math.PI / 2; for (j = 0; j < 10; j++) base.box(.06, 1.1, .06, B.yellow, sx + Math.cos(j * .628) * 3.4, 26.85, sz + Math.sin(j * .628) * 3.4);
      base.box(.5, 16, .06, B.struct, sx + 3.6, 18, sz); for (j = 0; j < 6; j++) { var hp = base.mesh(new T.TorusGeometry(.4, .03, 6, 12, Math.PI), B.yellow, sx + 3.6, 13 + j * 2.4, sz); hp.rotation.set(Math.PI / 2, 0, -Math.PI / 2); }   // 세로 사다리 + 등받이 고리 6
      base.box(2, 2, 2, B.cab, sx - 1, 27.3, sz, true);   // 집진기
    });
    shed(SK.batch, SK.batch, -90, -70, -44, -22, 0, 18); [-39, -33, -27].forEach(function (vz) { SK.batch.cyl(.8, .8, 1.2, B.roof, -80, 19, vz, 12); }); SK.batch.box(.2, 4.5, 4, B.roof, -69.8, 2.25, -33);   // 지붕 환기구 3, 셔터 문
    [-39, -33, -27].forEach(function (vz, n) { SK.in.cyl(1.8, .5, 3, B.dark, -83, 9, vz, 4).rotation.y = Math.PI / 4; SK.in.box(3.4, 2, 3.4, B.dark, -83, 11.5, vz); for (j = 0; j < 4; j++) SK.in.box(.2, 8, .2, B.struct, -83 + (j % 2 ? 1.5 : -1.5), 4, vz + (j < 2 ? 1.5 : -1.5)); SK.in.mesh(new T.ConeGeometry(1.2, 1.4, 12), [B.p1, B.p2, B.p3][n], -83, 6.2, vz).rotation.x = Math.PI; });
    SK.in.box(4, 3, 14, B.struct, -75, 1.5, -33); SK.in.cylx(1.4, 3, B.dark, -75, 4.2, -33, 16);   // 계량·혼합기
    var cv = new T.Group(); cv.position.set(-62.5, 17, -33); cv.rotation.z = Math.atan2(2, 15); site.add(cv); var cvk = kit(cv);
    cvk.box(15.2, .25, 3, B.roof, 0, 1.5, 0, true); cvk.box(15.2, .2, 3, B.struct, 0, -1.5, 0, true); [-1.5, 1.5].forEach(function (z) { cvk.boxT(15.2, 1.3, .1, B.wall, 0, -.85, z, 4, 0); for (j = 0; j < 5; j++) { var dg = cvk.box(3.4, .12, .12, B.struct, -6.1 + j * 3.05, .65, z); dg.rotation.z = j % 2 ? .46 : -.46; } });
    cvk.box(15, .15, 2, B.joint, 0, -1.2, 0);
    for (i = 0; i < 6; i++) movers.push({ m: cvk.keep(cvk.box(1.1, .6, 1.2, [B.p1, B.p2, B.p3][i % 3], 0, -.8, 0)), o: i / 6 });
    bake(cv); [-66, -59].forEach(function (x) { base.box(.4, 16.5, .4, B.struct, x, 8.2, -33, true); });
    // 원료를 고온동 맨 위층까지 올리는 세로 승강기(덮개 상자, 겉모습만) → 머리 상자 → 건물 안 슈트 → 호퍼 3개 위 분배 홈통. 설명용 예시
    base.boxT(2.4, HH - 14, 3, B.wall, -56.4, (HH + 14) / 2, -33, 4, 0, true); base.box(3, 2.4, 3.4, B.roof, -56.1, HH + .3, -33, true); for (j = 0; j < 4; j++) base.box(.3, 14, .3, B.struct, j % 2 ? -57.4 : -55.5, 7, j < 2 ? -34.3 : -31.7, true);
    SK.in.box(4.8, .6, 1.2, B.struct, -53, HY + 15, -33).rotation.z = -.15; SK.in.box(.8, .6, 6.4, B.struct, -51, HY + 14.4, -33);
    // --- ②③④ 고온동(x −55~5, z −48~−14, 높이 HH): 긴 환기 지붕, 층마다 불 켜진 창 띠, 안 설비는 맨 위층(바닥 y HY + 4 — 성형부 보울보다 높다. 10_김샅샅_설비외형.md 2절) ---
    shed(SK.hot, SK.hotF, -55, 5, -48, -14, 0, HH);
    SK.hot.box(56, 3, 6, B.roof, -25, HH + 2, HZ, true); SK.hot.box(57, .3, 7, B.roof, -25, HH + 3.6, HZ); [-1, 1].forEach(function (sd) { for (j = 0; j < 3; j++) SK.hot.box(55, .25, .08, B.joint, -25, HH + 1 + j * .8, HZ + sd * 3.02); });
    [12, 27, HH - 6.5, HH - 3.5].forEach(function (wy) { SK.hotF.box(54, 1.2, .1, B.win, -25, wy, -13.8); SK.hot.box(54, 1.2, .1, B.win, -25, wy, -48.2); }); SK.hotF.box(4, 4.5, .12, B.roof, -30, 2.25, -13.8);
    [15, 30, HY + 3.85].forEach(function (fy) { SK.in.box(59.4, .3, 33.4, B.struct, -25, fy, HZ).receiveShadow = S.SHADOW; }); for (i = 0; i < 12; i++) SK.in.box(.8, HY + 3.7, .8, B.struct, -52 + (i % 6) * 10.8, (HY + 3.7) / 2, i < 6 ? -45 : -17);   // 층 바닥 3(맨 위 = 설비 층) + 기둥
    var PT = S.parts, pk = {};
    [["feed", -20], ["melt", -20], ["fine", -10.7], ["stir", -5]].forEach(function (a) { var g = new T.Group(); g.position.set(a[1], HY, HZ); site.add(g); pk[a[0]] = kit(g); PT[a[0]](pk[a[0]], siteA); bake(g); });
    SK.in.cylx(.5, 9.6, B.pt, -28.5, HY + 8, HZ, 16); SK.in.boxT(9.2, 2.6, 1.6, B.brick, -28.5, HY + 5.3, HZ, 1, 1); SK.in.cylx(.5, 6.6, B.pt, -12.2, HY + 8, HZ, 16); SK.in.boxT(6, 2.6, 1.6, B.brick, -12.2, HY + 5.3, HZ, 1, 1);   // 연결관(백금) + 벽돌 받침
    SK.in.box(13, .9, .9, B.muffle, .6, HY + 4.9, HZ);   // 교반조 바닥 → 보울: 가열 덮개를 씌운 수평 이송관(보울과 같은 높이. 3장 scene_plant.js P.form과 같은 방향)
    pick(1, -55, -27, 0, HH, -48, -14); pick(2, -27, -11, 0, HH, -48, -14); pick(3, -11, 5, 0, HH, -48, -14); pick(0, -104, -66, 0, 28, -49, -17);
    // 굴뚝 2(지름 3, 높이 CH — 고온동 지붕보다 높게, 맨 위 2 m 어두운 띠) + 연도 상자, 열기 입자(흰 .2)
    [-40, -25].forEach(function (cx) { base.cyl(1.5, 1.7, CH - 2, B.stack, cx, (CH - 2) / 2, -52, 24).castShadow = S.SHADOW; base.cyl(1.52, 1.5, 2, B.joint, cx, CH - 1, -52, 24); base.boxT(4, 4, 4, B.brick, cx, 2, -50.2, 1, 1); });
    heat = new T.InstancedMesh(new T.SphereGeometry(1, 8, 6), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .2, depthWrite: false, toneMapped: false, fog: false }), 24); heat.frustumCulled = false; site.add(heat);
    // --- ⑤⑥ 성형 탑(x 5~25, z −44~−20, 부지에서 가장 높다). 위 2/3·아래 1/3, 앞벽·나머지로 나눠 묶는다 ---
    var TL = TH / 3;
    shed(SK.tLow, SK.tLowF, 5, 25, -44, -20, 0, TL, false); shed(SK.tUp, SK.tUpF, 5, 25, -44, -20, TL, TH);
    [9, 13, 17, 21].forEach(function (wx) { SK.tUpF.box(.8, 30, .1, B.win, wx, 34, -19.8); SK.tLowF.box(.8, 11, .1, B.win, wx, 10.5, -19.8); });   // 세로 좁은 창 띠 4줄
    for (i = 1; i < 6; i++) { var by = i * TH / 6, kk = by < TL ? [SK.tLow, SK.tLowF] : [SK.tUp, SK.tUpF]; kk[0].box(20.6, .5, .2, B.struct, 15, by, -44.2); kk[1].box(20.6, .5, .2, B.struct, 15, by, -19.8); kk[0].box(.2, .5, 24.6, B.struct, 4.8, by, -32); kk[0].box(.2, .5, 24.6, B.struct, 25.2, by, -32); }
    for (i = 0; i < 4; i++) base.box(.3, TH, .3, B.struct, i % 2 ? 28.3 : 25.5, TH / 2, i < 2 ? -40 : -35.5, true);   // 바깥 계단탑
    for (i = 0; i < 12; i++) { var ly = (i + 1) * TH / 12; base.box(3, .12, 1.6, B.struct, 26.9, ly, i % 2 ? -36.3 : -39.2); var fg = base.box(.9, .1, 5.4, B.struct, i % 2 ? 26.2 : 27.6, ly - TH / 24, -37.75); fg.rotation.x = (i % 2 ? -1 : 1) * Math.atan2(TH / 12, 3.4); base.box(.05, .05, 5.4, B.yellow, i % 2 ? 25.7 : 28.1, ly - TH / 24 + 1, -37.75).rotation.x = fg.rotation.x; }
    // 탑 안(위 → 아래): 보울 → 다운커머 → 머플 안 아이소파이프 → 엣지 롤 → 당김 롤 → 스캐너 바 → 서냉로 → 금 긋기·로봇 → 컨베이어
    [["form", 1], ["meas", 1]].forEach(function (a) { var g = new T.Group(); g.position.set(a[1], FS, -32); site.add(g); pk[a[0]] = kit(g); PT[a[0]](pk[a[0]], siteA); bake(g); });
    SK.in.cyl(1, .8, 1.5, B.pt, 6.7, 46.2, -32, 24); SK.in.cyl(1.1, 1.1, .12, B.dark, 6.7, 47, -32, 24); SK.in.cyl(.7, .7, 3.4, B.muffle, 6.7, 43.6, -32, 16);   // 보울 + 다운커머(바깥 가열 덮개)
    for (i = 0; i < 4; i++) SK.in.box(.4, TH, .4, B.struct, i % 2 ? 24 : 6, TH / 2, i < 2 ? -43 : -21);
    [5.2, 10.4, 20, 29.2, 37.5, 44.4].forEach(function (fy) { [-41, -23].forEach(function (fz) { SK.in.grate(18.4, 4, 15, fy, fz); SK.in.box(18.4, .2, .2, B.struct, 15, fy - .15, fz + (fz < -32 ? 2 : -2)); SK.in.rail(6, fz + (fz < -32 ? 2 : -2), 24, fz + (fz < -32 ? 2 : -2), fy); }); });
    var CT = FS - 10, CB = 10.4;   // 서냉로(분석 범위 밖이라 흐리게): 양쪽 판형 히터 + 안내 롤 6쌍(판 양 끝만)
    [-1.5, 1.5].forEach(function (dz) { SK.in.edge(SK.in.box(15.6, CT - CB, .3, B.out, 15, (CT + CB) / 2, -32 + dz)); });
    for (i = 0; i < 6; i++) [8.6, 21.4].forEach(function (rx) { [-1, 1].forEach(function (sd) { SK.in.cylx(.22, 1.6, B.out, rx, CB + 1.6 + i * 3.2, -32 + sd * .3, 10); }); });
    var rbs = new T.Mesh(new T.PlaneGeometry(13.6, CT - 6.6), B.sheet); rbs.position.set(15, (CT + 6.6) / 2, -32); site.add(rbs);   // 식은 리본(서냉로 → 판 아래쪽 끝)
    SK.in.box(15.4, .5, .5, B.stay, 15, 8.6, -31.4); [7.6, 22.4].forEach(function (rx) { SK.in.box(.3, 5, .3, B.struct, rx, 8, -31); });   // 금 긋기 장치(리본과 함께 내려가는 받침)
    SK.in.cyl(.9, 1.1, 1.6, B.robot, 20.5, .8, -26, 16); SK.in.cyl(.45, .45, .9, B.joint, 20.5, 2, -26, 12); var ua = SK.in.box(.6, 4.2, .6, B.robot, 19.4, 3.9, -27.2); ua.rotation.set(.45, 0, .5); var fa = SK.in.box(.45, 4, .45, B.robot, 17, 5.6, -29.4); fa.rotation.set(1.05, 0, 1.2);
    SK.in.mesh(new T.SphereGeometry(.42, 12, 8), B.joint, 18.4, 5.6, -28.3); SK.in.mesh(new T.SphereGeometry(.35, 12, 8), B.joint, 15.4, 5.6, -30.7); SK.in.box(5, 3.4, .12, B.stay, 15, 4.6, -31.1); for (i = 0; i < 6; i++) SK.in.cyl(.15, .15, .15, B.joint, 13 + (i % 3) * 2, 3.6 + Math.floor(i / 3) * 2, -31.25, 8).rotation.x = Math.PI / 2;
    var gs = new T.Mesh(new T.PlaneGeometry(6, 4.4), B.sheet); gs.position.set(15, 4.6, -31.4); site.add(gs);   // 로봇이 떼어 낸 판
    pick(4, 5, 25, 33, TH, -44, -20); pick(5, 5, 25, 26, 33, -44, -20); pick(6, 5, 25, 0, 26, -44, -20); pick(6, 5, 85, 0, 16, -20, 30);
    // --- ⑦ 후공정동(x 5~85, z −20~30, 높이 12): 톱날 지붕 4줄, 동쪽 출하문 4 + 덮개. 안: 컨베이어 → 면취 → 세정 → 검사 → 포장 ---
    shed(SK.post, SK.post, 5, 85, -20, 30, 0, 12, false);
    var sawS = new T.Shape(); sawS.moveTo(0, 0); sawS.lineTo(12.5, 0); sawS.lineTo(12.5, 3); sawS.lineTo(0, 0); /* 톱날: 남쪽 끝이 수직 채광창 */ var sawG = new T.ExtrudeGeometry(sawS, { depth: 80, bevelEnabled: false });
    for (i = 0; i < 4; i++) { var sw = SK.post.mesh(sawG, B.roof, 5, 12, -20 + i * 12.5, true); sw.rotation.y = -Math.PI / 2; sw.position.x = 85; SK.post.box(79, 2.4, .08, B.sky, 45, 13.4, -20 + (i + 1) * 12.5 + .06); }
    [-12, 0, 12, 24].forEach(function (dz) { SK.post.box(.2, 5, 5, B.roof, 85.2, 2.5, dz); SK.post.box(3, .25, 6, B.struct, 86.6, 5.6, dz, true); });
    var CVP = [V(15, 1.2, -29), V(15, 1.2, -2), V(80, 1.2, -2)];   // 컨베이어 길(탑 아래 → 후공정동 → 포장)
    SK.in.box(1, 1.1, 27, B.struct, 11.8, .55, -15.5); SK.in.box(1, 1.1, 27, B.struct, 18.2, .55, -15.5); SK.in.box(66, 1.1, .3, B.struct, 48, .55, -5.2); SK.in.box(66, 1.1, .3, B.struct, 48, .55, 1.2);
    var rol = []; for (i = 0; i < 44; i++) rol.push([15, -28.4 + i * .6, 0]); for (i = 0; i < 104; i++) rol.push([18.6 + i * .6, -2, 1]);
    var rim = SK.in.inst(new T.CylinderGeometry(.12, .12, 6.2, 8), B.roller, rol.length); rol.forEach(function (p, n) { _e.set(p[2] ? Math.PI / 2 : 0, 0, p[2] ? 0 : Math.PI / 2); _q.setFromEuler(_e); _s.set(1, 1, 1); rim.setMatrixAt(n, _m.compose(_p.set(p[0], 1.05, p[1]), _q, _s)); }); rim.instanceMatrix.needsUpdate = true;
    sheetIM = SK.in.inst(new T.BoxGeometry(5.6, .06, 4.4), B.sheet, 8);
    [-5.6, 1.6].forEach(function (gz) { SK.in.box(4, 2.2, 1.2, B.cab, 28, 1.6, gz, true); SK.in.cylx(.5, .5, B.roller, 28, 1.5, gz + (gz < -2 ? .8 : -.8), 16); });   // 면취(가장자리 연삭)
    SK.in.box(9, 3.2, 8.4, B.cab, 42, 2.3, -2, true); SK.in.box(9.2, .8, 6.6, B.joint, 42, 1.2, -2); [39, 42, 45].forEach(function (px) { SK.in.cyl(.15, .15, 2, B.pipeB, px, 4.8, -2, 8); });   // 세정·건조
    [-6, 2].forEach(function (gz) { SK.in.box(.4, 4.4, .4, B.struct, 58, 2.2, gz); }); SK.in.box(.5, .5, 8.6, B.stay, 58, 4.4, -2); SK.in.box(.2, .12, 6.4, B.lamp, 58, 4.1, -2); SK.in.box(1.4, 2, .8, B.cab, 60.5, 1, 3.4);   // 검사(온라인 두께 측정기: 설비 모양만, 데이터 연결 없음)
    [70, 75, 80].forEach(function (px, n) { SK.in.box(3.4, .3, 5.2, B.struct, px, .15, 8 + n * 0); var af = SK.in.box(.2, 5, 5, B.struct, px, 2.6, 8); af.rotation.z = .12; for (j = 0; j < 4; j++) { var ps = new T.Mesh(new T.PlaneGeometry(4.6, 4.6), SK.in.m(B.sheet)); ps.position.set(px + .5 + j * .22, 2.7, 8); ps.rotation.set(0, Math.PI / 2, 0); ps.rotation.z = 0; SK.in.g.add(ps); } });   // 포장(판을 띄워 세워 담는 틀)
    // --- 사무·제어동(30×10×14): 창 격자 3층, 불 켜진 칸 60%(고정 난수) ---
    base.boxT(30, 10, 14, B.conc, -60, 5, 20, 8, 8, true); base.box(30.6, .4, 14.6, B.roof, -60, 10.2, 20);
    var wOn = [], wOff = []; for (i = 0; i < 3; i++) for (j = 0; j < 12; j++) [13, 27].forEach(function (wz, q) { (rnd(i * 31 + j * 7 + q, 61) < .6 ? wOn : wOff).push([-73.8 + j * 2.5, 2.2 + i * 3, wz + (q ? .06 : -.06)]); });
    [[wOn, B.win], [wOff, B.winOff]].forEach(function (a) { var im = base.inst(new T.BoxGeometry(1.7, 1.5, .1), a[1], a[0].length); a[0].forEach(function (p, n) { K.putM(im, n, p[0], p[1], p[2], 1); }); im.instanceMatrix.needsUpdate = true; });
    // --- 가스·산소 탱크 3(누운 원통 지름 3, 길이 12) + 배관 받침대(6 m 간격 철골 문, 배관 3줄) + 변전 마당 ---
    [-74, -70, -66].forEach(function (tz) { base.cylx(1.5, 11, B.tbox, -62, 2.6, tz, 20).castShadow = S.SHADOW; [-67.5, -56.5].forEach(function (ex) { base.mesh(new T.SphereGeometry(1.5, 16, 10), B.tbox, ex, 2.6, tz).scale.x = .5; }); [-65, -59].forEach(function (bx) { base.box(.6, 1.3, 2.4, B.conc, bx, .65, tz); }); });
    [-64, -58, -52].forEach(function (rz) { [-47.6, -44.4].forEach(function (rx) { base.box(.3, 5, .3, B.struct, rx, 2.5, rz, true); }); base.box(3.5, .3, .3, B.struct, -46, 5, rz); });
    [[B.pipeA, -47], [B.yellow, -46], [B.pipeB, -45]].forEach(function (a) { var pp = base.cyl(.2, .2, 18, a[0], a[1], 5.35, -57, 8); pp.rotation.x = Math.PI / 2; base.cylx(.2, 9, a[0], a[1] - 4.5, 5.35, -66, 8); });
    base.box(20, .06, 14, B.gravel, -20, .04, -75); [[-30, -82, -10, -82], [-30, -68, -10, -68], [-30, -82, -30, -68], [-10, -82, -10, -68]].forEach(function (f) { mesh(f[0], f[1], f[2], f[3]); });
    [-24, -16].forEach(function (tx) { base.box(3.4, 3.2, 2.6, B.cab, tx, 1.6, -75, true); for (j = 0; j < 6; j++) base.box(.08, 2.4, 1, B.stay, tx - 1.4 + j * .56, 1.6, -73.2); [-.8, 0, .8].forEach(function (bz) { base.cyl(.12, .16, .9, B.stone, tx + bz, 3.6, -75, 8); }); });
    // --- 주차(차 14대), 가로등 16(기둥 8 m + 빛 웅덩이), 나무 24, 사람 6, 트럭 3, 지게차 2 ---
    for (i = 0; i <= 7; i++) [19, 36].forEach(function (cz) { base.box(.1, .02, 5, B.mark, -96 + i * 2.8, .07, cz); });
    var carL = base.inst(new T.BoxGeometry(1.8, .75, 4.5), B.tcab, 14), carU = base.inst(new T.BoxGeometry(1.6, .75, 2.4), B.joint, 14), cc = new T.Color();
    for (i = 0; i < 14; i++) { var cx2 = -94.6 + (i % 7) * 2.8, cz2 = i < 7 ? 19 : 36; K.putM(carL, i, cx2, .6, cz2, 1); K.putM(carU, i, cx2, 1.3, cz2 - .2, 1); carL.setColorAt(i, cc.setScalar(.35 + rnd(i, 71) * .65)); }
    carL.castShadow = S.SHADOW;
    var lamps = []; for (i = 0; i < 6; i++) lamps.push([-125 + i * 50, -85.5], [-125 + i * 50, 82.5]); [-50, 0, 50, 20].slice(0, 2).forEach(function (lz) { lamps.push([-132.5, lz], [132.5, lz]); });
    var lp = base.inst(new T.CylinderGeometry(.09, .13, 8, 8), B.struct, 16), lh = base.inst(new T.BoxGeometry(1.4, .18, .5), B.lamp, 16), pool = new T.InstancedMesh(new T.CircleGeometry(6, 24), new T.MeshBasicMaterial({ map: TX.pool, transparent: true, opacity: .22, blending: T.AdditiveBlending, depthWrite: false }), 16);
    pool.frustumCulled = false; site.add(pool); lamps.forEach(function (p, n) { K.putM(lp, n, p[0], 4, p[1], 1); K.putM(lh, n, p[0], 8, p[1] + (Math.abs(p[1]) > 80 ? (p[1] < 0 ? -.6 : .6) : 0), 1, 1, 1, Math.abs(p[1]) > 80 ? Math.PI / 2 : 0); _e.set(-Math.PI / 2, 0, 0); _q.setFromEuler(_e); _s.set(1, 1, 1); pool.setMatrixAt(n, _m.compose(_p.set(p[0], .09, p[1] + (Math.abs(p[1]) > 80 ? (p[1] < 0 ? -3 : 3) : 0)), _q, _s)); });
    var tr = base.inst(new T.CylinderGeometry(.22, .3, 3, 6), B.trunk, 24), lf = base.inst(new T.IcosahedronGeometry(1.8, 1), B.leaf, 66), ln = 0;
    for (i = 0; i < 24; i++) { var tx = -141 + i * 12.2 + (Math.abs(-141 + i * 12.2) < 8 ? 10 : 0), s0 = .8 + rnd(i, 81) * .4; K.putM(tr, i, tx, 1.5, 96, 1); for (j = 0; j < (i % 4 ? 3 : 2); j++) K.putM(lf, ln++, tx + (rnd(i * 3 + j, 82) - .5) * 1.4, 3.6 + j * 1.1, 96 + (rnd(i * 3 + j, 83) - .5) * 1.4, s0 * (1 - j * .18)); }
    lf.count = ln; lf.castShadow = S.SHADOW;
    var ppl = [[88, -9], [89.5, 9], [-97, -27], [-28, -11.5], [-84, 27], [-80, 29]], pb = base.inst(new T.CapsuleGeometry(.25, 1.1, 4, 8), B.body, 6), ph = base.inst(new T.SphereGeometry(.17, 10, 8), B.helmet, 6);
    ppl.forEach(function (p, n) { K.putM(pb, n, p[0], .8, p[1], 1); K.putM(ph, n, p[0], 1.6, p[1], 1); });
    [lp, lh, tr, lf, pb, ph, carL, carU].forEach(function (im) { im.instanceMatrix.needsUpdate = true; }); pool.instanceMatrix.needsUpdate = true;
    function truck(x, z, ry) { var g = new T.Group(), k = kit(g); k.box(16, 2.8, 2.5, B.tbox, -3, 2.7, 0, true); k.box(2.4, 2.6, 2.4, B.tcab, 6.8, 2.1, 0, true); k.box(18.4, .3, 1, B.joint, -1.8, 1.1, 0); for (var q = 0; q < 10; q++) { var wx = [7, 4.2, 3, -8, -9.4][Math.floor(q / 2)]; k.cyl(.5, .5, .35, B.wheel, wx, .5, q % 2 ? 1.15 : -1.15, 12).rotation.x = Math.PI / 2; } bake(g); g.position.set(x, 0, z); g.rotation.y = ry; site.add(g); return g; }
    truck(96, -12, Math.PI); truck(96, 12, Math.PI); truckG = truck(0, 0, 0);
    truckCurve = new T.CatmullRomCurve3([V(-138, 0, 90), V(138, 0, 90), V(138, 0, -89), V(-138, 0, -89)], true, "catmullrom", .05);
    [[92, 0], [94, 23]].forEach(function (f) { base.box(2.5, 1.2, 1.3, B.yellow, f[0], .9, f[1], true); base.box(1.1, 1.1, 1.2, B.joint, f[0] + .3, 2, f[1]); base.box(.15, 3, 1.1, B.stay, f[0] - 1.4, 1.6, f[1]); base.box(1.2, .08, .9, B.stay, f[0] - 2, .35, f[1]); for (var q = 0; q < 4; q++) base.cyl(.32, .32, .3, B.wheel, f[0] + (q % 2 ? .9 : -.9), .32, f[1] + (q < 2 ? .6 : -.6), 10).rotation.x = Math.PI / 2; });
    bake(base.g); ["batch", "hot", "hotF", "tUp", "tUpF", "tLow", "tLowF", "post", "in"].forEach(function (n) { bake(SK[n].g); });
    // 선택 고리 + 데이터 펄스
    ring = new T.Mesh(new T.TorusGeometry(1, .02, 8, 64), new T.MeshBasicMaterial({ color: RED, transparent: true, toneMapped: false, depthTest: false })); ring.rotation.x = Math.PI / 2; ring.visible = false; ring.renderOrder = 7; site.add(ring);
    for (i = 0; i < 6; i++) { var pm = new T.Mesh(new T.SphereGeometry(.7, 10, 8), new T.MeshBasicMaterial({ color: RED, toneMapped: false })); pm.visible = false; site.add(pm); pulses.push({ m: pm, t: -1, from: V(0, 0, 0) }); }
    // 구역을 고르면 그 구역 이름표 하나만, 빨간 고리 가운데에 띄운다(인트로와 같은 방식). 전체 보기에서는 구역마다 제자리
    Z.forEach(function (z, i) { var p = i > 0 && i < 4 ? V(z.pos[0], 36, -14) : V(z.pos[0], z.pos[1] + (i === 4 ? 6 : i === 5 ? -4 : 8), z.pos[2]);   /* 전체 보기: 고온동 설비는 맨 위층이라 이름표가 탭 줄에 가린다 → 남쪽 벽 가운데 높이에 둔다 */ K.lab("site", "①②③④⑤⑥⑦"[i] + " " + z.tab, function () { return S.zone === i ? ring.position : p; }, function () { return S.zone == null || S.zone === i; }, function () { S.onPick && S.onPick("site", i); }, "zl"); });
    // v6: 현장 운영 장면(scene_ops.js)이 같은 부지에 작업자·경계·조작반을 더한다. 누를 자리는 작업자(pickW)가 구역 상자보다 먼저다
    K.siteX = { scene: site, HY: HY, ZV: ZV, ring: ring, cut: gs, pickW: [], hooks: [], fade: setFadeZ, fadeAll: function (k) { ["batch", "hot", "hotF", "tUp", "tUpF", "tLow", "tLowF", "post"].forEach(function (n) { fade(SK[n].g, k); }); } };
    Z.forEach(function (z, i) { K.lab("intro", "①②③④⑤⑥⑦"[i] + " " + z.tab, V(z.pos[0], z.pos[1] + 6, z.pos[2]), function () { return S.introZone === i; }, null, "zl"); });
  }
  function setFadeZ(i, k) { var on = i >= 0 ? ZV[i].fade : []; ["batch", "hot", "hotF", "tUp", "tUpF", "tLow", "tLowF", "post"].forEach(function (n) { fade(SK[n].g, on.indexOf(n) >= 0 ? (k || .14) : 1); }); }
  // 1장 인트로 비행 10초(12 지침 2-4): 위치·목표 둘 다 CatmullRom, 전체 ease-in-out. 끝나면 전체 구도에서 4초 머문 뒤 다시 돈다
  var IT = [0, 2, 3.5, 5, 6.5, 8, 9, 10], introT0 = 0, IP, IG;
  function introPath() {
    var p = [[-170, 70, 60], [-110, 50, 20], [-62, HY + 22, 6], [-28, HY + 20, 4], [-6, 55, 8], [42, 22, 36], [112, 30, 72], [-40, 140, 230]], g = [[-95, 15, -33], [-60, 30, -31], [-39, HY + 6, -31], [-8, HY + 6, -31], [15, TH * .78, -32], [30, 6, 0], [75, 5, 10], [0, 10, -10]];
    function cv(a) { return new T.CatmullRomCurve3(a.map(function (q) { return V(q[0], q[1], q[2]); }), false, "catmullrom", .5); } IP = cv(p); IG = cv(g);
  }
  var _it = new T.Vector3();
  function introCam(now) {
    var te = S.introFreeze != null ? Math.min(10, S.introFreeze) : 10 * ease(Math.min(1, ((now - introT0) / 1000 % 14) / 10)), i = 0; while (i < 6 && te > IT[i + 1]) i++;
    var u = (i + (te - IT[i]) / (IT[i + 1] - IT[i])) / 7; IP.getPoint(u, camera.position); IG.getPoint(u, _it); camera.lookAt(_it);
    // 고온동 남쪽 벽 3.0~5.5초, 탑 앞벽 6.0~8.0초 투명 .3. (추가) 후공정동·탑 아래 7.4~9.2초 투명 .3 — 로봇·컨베이어가 보이게
    fade(SK.hotF.g, te >= 3 && te <= 5.5 ? .3 : 1); fade(SK.tUpF.g, te >= 6 && te <= 8 ? .3 : 1); var lo = te >= 7.4 && te <= 9.2 ? .3 : 1; fade(SK.tLowF.g, te >= 6 && te <= 9.2 ? .3 : 1); fade(SK.post.g, lo);
    S.introZone = te < 2.6 ? 0 : te < 4.3 ? 1 : te < 5 ? 2 : te < 5.8 ? 3 : te < 7 ? 4 : te < 7.4 ? 5 : te < 9.5 ? 6 : -1;
  }
  function updSite(dt, now, tt) {
    if (!K.reduce) sft += dt; S.partsUpd(siteA, sft);
    movers.forEach(function (o) { o.m.position.x = -6.8 + ((tt / 9 + o.o) % 1) * 13.6; });
    for (var i = 0; i < 8; i++) { var u = (tt / 40 + i / 8) % 1, d = u * 92; if (d < 27) { _e.set(0, 0, 0); _p.set(15, 1.25, -29 + d); } else { _e.set(0, Math.PI / 2, 0); _p.set(15 + d - 27, 1.25, -2); } _q.setFromEuler(_e); _s.set(1, 1, 1); sheetIM.setMatrixAt(i, _m.compose(_p, _q, _s)); }
    sheetIM.instanceMatrix.needsUpdate = true;
    for (i = 0; i < 24; i++) { u = (tt / 7 + i / 24) % 1; var cx = i % 2 ? -40 : -25; K.put(heat, i, cx + Math.sin(i + tt) * 1.5 * u, CH + 1 + u * 20, -52 + Math.cos(i * 2 + tt) * 1.5 * u, .5 + u * 1.3); }
    heat.instanceMatrix.needsUpdate = true;
    var tu = (tt / 90) % 1, tp = truckCurve.getPointAt(tu), tq = truckCurve.getPointAt((tu + .004) % 1); truckG.position.copy(tp); truckG.rotation.y = Math.atan2(-(tq.z - tp.z), tq.x - tp.x);
    // 1.5초마다 데이터 펄스: 고른 구역(없으면 차례로) → 측정 지점(⑥)
    pulseT += dt;
    if (pulseT > 1.5) { pulseT = 0; var fr = pulses.find(function (p) { return p.t < 0; }), zi = S.zone != null ? S.zone : Math.floor(tt / 1.5) % 5; if (fr && zi !== 5 && window.G_ZONES[zi].n_cols) { fr.t = 0; fr.from.fromArray(Z[zi].pos); } }
    var to = V(0, 0, 0).fromArray(Z[5].pos);
    pulses.forEach(function (p) { if (p.t < 0) { p.m.visible = false; return; } p.t += dt / 1.3; var k = Math.min(1, p.t); p.m.position.copy(p.from).lerp(to, k); p.m.position.y += Math.sin(k * Math.PI) * 16; p.m.visible = mode === "site"; if (k >= 1) p.t = -1; });
    if (ring.visible) ring.material.opacity = .55 + .35 * Math.sin(tt * 4);
    K.siteX.hooks.forEach(function (f) { f(dt, tt); });
  }
  S.OV = { tgt: [-5, 14, -8], dist: 215, th: .55, ph: 1.0 };
  S.overview = function (dur) { S.zone = null; setFadeZ(-1); if (S.ovFade) K.siteX.fadeAll(S.ovFade); ring.visible = false; flyTo(S.OV.tgt, S.OV, dur); };
  S.focusZone = function (i, dur) { S.zone = i; setFadeZ(i); var z = Z[i], v = ZV[i]; ring.visible = true; ring.position.set(v.ring[0], v.ring[1], v.ring[2]); ring.scale.setScalar(v.ring[3]); flyTo(z.pos, { dist: v.v[0], th: v.v[1], ph: v.v[2] }, dur == null ? 1000 : dur); };

  // ---------- 장면 등록·공개 함수 ----------
  K.reg = function (name, o) { MODES[name] = o; };
  K.mode = function () { return mode; }; K.host = function () { return host; }; K.camera = function () { return camera; };
  S.init = function () {
    renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); renderer.shadowMap.enabled = S.SHADOW; renderer.shadowMap.type = T.PCFSoftShadowMap;
    renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.outputEncoding = T.sRGBEncoding;   // 12 지침 1-1
    camera = new T.PerspectiveCamera(40, 16 / 9, .5, 4000);
    layer = document.createElement("div"); layer.className = "lbl-layer";
    var env = K.env(); B.pt.envMap = env; B.ptGlass.envMap = env;
    buildSite(); introPath();
    K.reg("intro", { scene: site, upd: updSite, cam: introCam, enter: function () { introT0 = performance.now(); S.introZone = -1; ring.visible = false; setFadeZ(-1); }, leave: function () { setFadeZ(-1); } });
    K.reg("site", { scene: site, upd: updSite, lim: [25, 520], pick: function () { return K.siteX.pickW; }, pick2: function () { return pickS; }, enter: function () { setFadeZ(S.zone == null ? -1 : S.zone); if (S.zone == null) S.overview(0); } });
    (S.builders || []).forEach(function (b) { b(renderer); });
    Object.keys(MODES).forEach(function (k) { renderer.compile(MODES[k].scene, camera); });   // 셰이더를 미리 만들어 장에 처음 들어갈 때 멈칫하지 않게
    bindInput(renderer.domElement); window.addEventListener("resize", S.resize); renderer.setAnimationLoop(loop);
  };
  S.attach = function (stage, m) {
    if (MODES[mode] && MODES[mode].leave) MODES[mode].leave();
    host = stage; mode = m; stage.appendChild(renderer.domElement); stage.appendChild(layer); dyn.forEach(function (o) { o.el.style.display = "none"; if (o.lead) o.lead.style.display = "none"; });
    var md = MODES[m]; if (md.lim) lim = { min: md.lim[0], max: md.lim[1] };
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, m === "intro" || m === "site" ? S.PR12 : 2));   // 1·2장만 최대 1.5(12 지침 1-1)
    S.resize(true); if (md.enter) md.enter();
  };
  S.detach = function () { if (MODES[mode] && MODES[mode].leave) MODES[mode].leave(); mode = null; };
  S.resize = function (noFit) {
    if (!host) return; var w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; renderer.setSize(w, h); camera.aspect = w / h;
    // 글 자리를 비움: 인트로는 물체를 오른쪽으로, 2장은 왼쪽·아래로(값은 1280×800 캡처로 맞춤)
    if (mode === "intro") camera.setViewOffset(w, h, -w * .17, 0, w, h); else camera.clearViewOffset();   // 2장은 3D 칸이라 가운데 그대로 본다
    camera.updateProjectionMatrix();
    if (noFit !== true && MODES[mode] && MODES[mode].fit) MODES[mode].fit(0);
  };
  S.zoom = function (dir) { fly = null; S.onUser && S.onUser(); orb.dist = Math.max(lim.min, Math.min(lim.max, orb.dist * (dir > 0 ? 1.2 : 1 / 1.2))); };
  S.wheel = function (dy) { if (!mode || mode === "intro") return; fly = null; S.onUser && S.onUser(); orb.dist = Math.max(lim.min, Math.min(lim.max, orb.dist * Math.exp(dy * .002))); };
  // 검증용: 마지막 프레임 정보와 보이는 이름표
  S.debug = function () {
    var md = MODES[mode] || {}; return { mode: mode, cam: { dist: +orb.dist.toFixed(1), th: +orb.th.toFixed(3), ph: +orb.ph.toFixed(3) }, draw: { calls: renderer.info.render.calls, triangles: renderer.info.render.triangles },
      labels: dyn.filter(function (d) { return d.m === mode && d.el.style.display !== "none"; }).map(function (d) { return d.el.textContent; }), box: md.dbg ? md.dbg() : null, ms: S.frameMs };
  };
  var acc = 0, cnt = 0, fN = 0, fT = 0;
  S.fps = function () { var n = fN, t = fT; fN = 0; fT = performance.now(); return t ? +(n / ((fT - t) / 1000)).toFixed(1) : 0; };   // 검증용: 지난번 부른 뒤의 평균 fps
  function loop() {
    var md = MODES[mode]; if (!md || !host || S.hold) return;
    var dt = Math.min(.05, clock.getDelta()), now = performance.now(), t0 = now;
    md.upd(dt, now, now / 1000);
    if (md.cam && !K.reduce) md.cam(now); else applyOrb();
    renderer.render(md.scene, camera); updLabels();
    fN++; acc += performance.now() - t0; if (++cnt === 30) { S.frameMs = +(acc / 30).toFixed(1); acc = cnt = 0; }
  }
})();
