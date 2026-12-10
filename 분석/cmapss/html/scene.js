// 3D: three.js 렌더러 하나를 01 인트로 배경(공정 순서대로 나는 카메라)·02 정비 기지(조작)·03 엔진 해부·04 데이터 흐름·05 AI 학습·06 남은 수명(3장 엔진 그대로)이 옮겨 쓴다.
// 톤: 김고와 지침 v1 4절 "3D 공통 톤". 구역 위치·카메라는 content.js ZONES 한 배열.
(function () {
  var S = window.Scene3D = { ok: typeof THREE !== "undefined" };
  if (!S.ok) return;
  var T = THREE, Z = window.ZONES;
  var RED = 0xed1c2a, ORG = 0xff6f37;
  var renderer, camera, siteScene, engScene, host = null, layer, mode = null, clock = new T.Clock();
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------- 공통 재료 ----------
  function std(c, o) { return new T.MeshStandardMaterial(Object.assign({ color: c, roughness: .8, metalness: .1 }, o || {})); }
  var M = {
    ground: std(0x222222, { roughness: 1 }), struct: std(0x333333), metal: std(0xcccccc, { metalness: .55, roughness: .35 }),
    dark: std(0x999999, { metalness: .4, roughness: .5 }), road: std(0x111111, { roughness: 1 }), mark: std(0x777777),
    red: std(RED, { emissive: RED, emissiveIntensity: .8 }), org: std(ORG, { emissive: ORG, emissiveIntensity: .5 }),
    glass: std(0x555555, { transparent: true, opacity: .35 }), white: std(0xffffff, { emissive: 0xffffff, emissiveIntensity: .6 })
  };
  var EDGE = new T.LineBasicMaterial({ color: 0x8a8a8a, transparent: true, opacity: .45 });
  function edges(mesh) { mesh.add(new T.LineSegments(new T.EdgesGeometry(mesh.geometry, 20), EDGE)); return mesh; }
  function box(w, h, d, m, x, y, z, p) { var o = new T.Mesh(new T.BoxGeometry(w, h, d), m); o.position.set(x, y, z); (p || siteScene).add(o); return o; }
  function cyl(rt, rb, h, m, x, y, z, p, seg, open) { var o = new T.Mesh(new T.CylinderGeometry(rt, rb, h, seg || 24, 1, !!open), m); o.position.set(x, y, z); (p || siteScene).add(o); return o; }
  function lights(sc) {
    sc.add(new T.HemisphereLight(0xffffff, 0x333333, 1.0));
    var d = new T.DirectionalLight(0xffffff, 1.2); d.position.set(120, 220, 140); sc.add(d);
    var r = new T.DirectionalLight(ORG, .3); r.position.set(-160, 25, -220); sc.add(r);
  }

  // ---------- 항공기 (특정 기종 아님) ----------
  function aircraft(s) {
    var g = new T.Group(), fus = new T.Mesh(new T.CylinderGeometry(2.2, 2.2, 34, 20), M.metal);
    fus.rotation.z = Math.PI / 2; g.add(fus);
    var nose = new T.Mesh(new T.SphereGeometry(2.2, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2), M.metal); nose.rotation.z = -Math.PI / 2; nose.position.x = 17; nose.scale.y = 1.8; g.add(nose);
    var tail = new T.Mesh(new T.ConeGeometry(2.2, 8, 20), M.metal); tail.rotation.z = Math.PI / 2; tail.position.x = -21; g.add(tail);
    var wingG = new T.BoxGeometry(6, .5, 36);
    var wing = new T.Mesh(wingG, M.dark); wing.position.set(1, -.8, 0); g.add(wing);
    var fin = new T.Mesh(new T.BoxGeometry(5, 7, .4), M.dark); fin.position.set(-21, 4, 0); g.add(fin);
    var hs = new T.Mesh(new T.BoxGeometry(3.5, .3, 13), M.dark); hs.position.set(-22, 1, 0); g.add(hs);
    g.userData.fans = [];
    [-8, 8].forEach(function (zz) {
      var n = new T.Mesh(new T.CylinderGeometry(1.3, 1.1, 5, 16, 1, true), M.metal); n.rotation.z = Math.PI / 2; n.position.set(3.5, -2.3, zz); g.add(n);
      n.material = M.metal;
      var f = new T.Mesh(new T.CylinderGeometry(1.15, 1.15, .2, 8), M.dark); f.rotation.z = Math.PI / 2; f.position.set(5.8, -2.3, zz); g.add(f); g.userData.fans.push(f);
    });
    g.scale.setScalar(s || 1); return g;
  }
  // 운반 스탠드 + 엔진(작은 모형)
  function standEngine(p, x, y, z, rot) {
    var g = new T.Group(); g.position.set(x, y, z); g.rotation.y = rot || 0; p.add(g);
    var base = new T.Mesh(new T.BoxGeometry(7, .5, 3.4), M.dark); base.position.y = .6; g.add(base);
    [-2.4, 2.4].forEach(function (xx) { var c = new T.Mesh(new T.BoxGeometry(.4, 1.6, 2.6), M.dark); c.position.set(xx, 1.6, 0); g.add(c); });
    var e = new T.Mesh(new T.CylinderGeometry(1.5, 1.1, 6, 18), M.metal); e.rotation.z = Math.PI / 2; e.position.y = 3.1; g.add(e);
    g.userData.engine = e; return g;
  }

  // ---------- 정비 기지 ----------
  var plane, pulses = [], pulseT = 0, truck, truckCurve, crane, hoistEng, testFan, binFan, zoneMats = [], pick = [], ring, screens = [], blink = [], cars = [];
  var TOWER = [-85, -122], HANGAR_TOP = 30;
  function buildSite() {
    siteScene = new T.Scene(); siteScene.background = new T.Color(0x000000); siteScene.fog = new T.Fog(0x000000, 520, 1300); lights(siteScene);
    var g = new T.Mesh(new T.PlaneGeometry(460, 380), M.ground); g.rotation.x = -Math.PI / 2; g.position.set(0, 0, -20); siteScene.add(g);
    var out = new T.Mesh(new T.PlaneGeometry(2400, 2400), std(0x0b0b0b, { roughness: 1 })); out.rotation.x = -Math.PI / 2; out.position.y = -.2; siteScene.add(out);
    for (var i = 0; i < 7; i++) zoneMats.push([]);
    // 활주로·유도로·계류장
    box(400, .2, 28, M.road, -10, .1, -150);
    for (var x = -190; x < 180; x += 20) box(10, .25, .8, M.mark, x, .15, -150);
    for (var k = -3; k <= 3; k++) box(6, .25, 1.6, M.mark, -200, .15, -150 + k * 3.5);
    box(14, .2, 60, M.road, 10, .1, -112); box(150, .2, 34, M.road, -20, .1, -86);
    for (var x2 = -205; x2 <= 185; x2 += 15) { blink.push(box(.8, .6, .8, M.org, x2, .4, -165)); blink.push(box(.8, .6, .8, M.org, x2, .4, -135)); }
    // ① 비행 중 엔진: 활주로 위를 도는 항공기
    plane = aircraft(1.15); siteScene.add(plane);
    // ② 감시 센터 (사무동 + 안테나 + 화면)
    var c2 = new T.Group(); siteScene.add(c2);
    var w2 = edges(box(40, 14, 28, M.struct.clone(), -150, 7, -30, c2)); zoneMats[1].push(w2.material);
    for (var s = 0; s < 4; s++) screens.push(box(6, 3.5, .3, std(0x331a10, { emissive: ORG, emissiveIntensity: .25 }), -165 + s * 9, 8, -15.5, c2));
    cyl(.5, .5, 8, M.dark, -140, 18, -35, c2);
    var dish = new T.Mesh(new T.SphereGeometry(5, 20, 10, 0, Math.PI * 2, 0, Math.PI / 3.2), M.metal); dish.position.set(-140, 22, -35); dish.rotation.x = -Math.PI / 2.6; c2.add(dish); S.dish = dish;
    box(20, 2, 26, M.road, -150, .1, 4);
    for (var pc = 0; pc < 6; pc++) box(4, 1.6, 2.2, M.dark, -160 + pc * 4.5, .9, 6);
    // ③ 격납고: 아치 지붕, 북쪽 문 열림, 안에 항공기 + 엔진 호이스트
    var c3 = new T.Group(); siteScene.add(c3);
    var wallM = M.struct.clone(), roofM = std(0x3a3a3a, { side: T.DoubleSide });
    zoneMats[2].push(wallM, roofM);
    edges(box(80, 12, 1, wallM, -60, 6, -12, c3));
    edges(box(1, 12, 56, wallM, -100, 6, -40, c3)); edges(box(1, 12, 56, wallM, -20, 6, -40, c3));
    // 아치 지붕: 축을 z로 눕힌 반원통(위쪽 절반), 높이만 0.42배
    var arch = new T.Group(); arch.position.set(-60, 12, -40); arch.scale.set(1, .42, 1); c3.add(arch);
    var r2 = new T.Mesh(new T.CylinderGeometry(40, 40, 56, 28, 1, true, Math.PI / 2, Math.PI), roofM); r2.rotation.x = Math.PI / 2; arch.add(r2);
    for (var rb = -2; rb <= 2; rb++) { var rib = new T.Mesh(new T.TorusGeometry(40, .35, 6, 28, Math.PI), std(0x555555)); rib.position.z = rb * 13.5; arch.add(rib); }
    var parked = aircraft(.85); parked.rotation.y = Math.PI / 2; parked.position.set(-62, 3.4, -38); c3.add(parked);
    box(1, 18, 1, M.dark, -72, 9, -44, c3); box(1, 18, 1, M.dark, -72, 9, -36, c3); box(1, 1, 10, M.dark, -72, 18, -40, c3);
    hoistEng = standEngine(c3, -72, 0, -40, Math.PI / 2); S.hoistCable = box(.15, 1, .15, M.dark, -72, 12, -40, c3);
    box(60, .2, 6, M.road, -60, .12, -4);
    // ④⑤ 엔진 공장 (한 건물, 두 칸) + 천장 크레인(예시 배치)
    var c4 = new T.Group(); siteScene.add(c4);
    var shopW = M.struct.clone(), shopR = std(0x3a3a3a);
    zoneMats[3].push(shopW, shopR); zoneMats[4].push(shopW, shopR);
    edges(box(130, 18, 1, shopW, 15, 9, 97, c4)); edges(box(1, 18, 44, shopW, -50, 9, 75, c4)); edges(box(1, 18, 44, shopW, 80, 9, 75, c4));
    edges(box(40, 18, 1, shopW, -30, 9, 53, c4)); edges(box(70, 18, 1, shopW, 45, 9, 53, c4));
    edges(box(130, 1, 44, shopR, 15, 18.5, 75, c4));
    box(1, 6, 40, M.dark, 15, 3, 75, c4);
    standEngine(c4, -35, 0, 72, 0); standEngine(c4, -15, 0, 80, 0);
    var mods = [[-22, 64, 1.5], [-12, 64, 1.2], [-2, 64, 1.0]];
    mods.forEach(function (m) { var st = box(3.4, 1.2, 3.4, M.dark, m[0], .6, m[1], c4); cyl(m[2], m[2] * .8, 2.6, M.metal, m[0], 2.6, m[1], c4).rotation.z = Math.PI / 2; });
    binFan = new T.Group(); binFan.position.set(35, 5, 66); c4.add(binFan);
    var hub = new T.Mesh(new T.CylinderGeometry(.8, .8, .8, 16), M.metal); hub.rotation.z = Math.PI / 2; binFan.add(hub);
    for (var b = 0; b < 18; b++) { var bl = new T.Mesh(new T.BoxGeometry(.25, 3.2, .7), M.metal); bl.position.y = 2; var piv = new T.Group(); piv.rotation.x = b / 18 * Math.PI * 2; bl.rotation.y = .4; piv.add(bl); binFan.add(piv); }
    box(3, 3, 3, M.dark, 35, 1.5, 66, c4);
    cyl(1.4, .9, 5, M.metal, 50, 3, 66, c4).rotation.z = Math.PI / 2; box(6, 1, 3, M.dark, 50, .5, 66, c4);
    var tor = new T.Mesh(new T.TorusGeometry(1.6, .5, 10, 24), M.metal); tor.position.set(62, 3, 66); tor.rotation.y = Math.PI / 2; c4.add(tor); box(4, 1, 3, M.dark, 62, .5, 66, c4);
    cyl(2, 2, .6, M.metal, 72, 3, 66, c4).rotation.z = Math.PI / 2; box(4, 1, 3, M.dark, 72, .5, 66, c4);
    for (var bb = 0; bb < 4; bb++) box(8, 2, 3, M.dark, 35 + bb * 12, 1, 86, c4);
    crane = new T.Group(); c4.add(crane);
    var beam = new T.Mesh(new T.BoxGeometry(1.4, 1.4, 42), std(0x555555)); beam.position.set(0, 16, 75); crane.add(beam);
    var hook = new T.Mesh(new T.BoxGeometry(.2, 8, .2), M.dark); hook.position.set(0, 11.5, 75); crane.add(hook);
    var blk = new T.Mesh(new T.BoxGeometry(1.4, 1.4, 1.4), M.org); blk.position.set(0, 7.3, 75); crane.add(blk);
    box(130, .6, .6, M.dark, 15, 15.4, 54.5, c4); box(130, .6, .6, M.dark, 15, 15.4, 95.5, c4);
    // ⑥ 시험동: 흡입 타워 - 시험부(천장 추력대) - 배기 augmenter·굴뚝
    var c6 = new T.Group(); siteScene.add(c6);
    var tW = M.struct.clone(), tR = std(0x3a3a3a); zoneMats[5].push(tW, tR);
    edges(box(1, 14, 60, tW, 127, 7, 10, c6)); edges(box(1, 14, 60, tW, 153, 7, 10, c6)); edges(box(26, 1, 60, tR, 140, 14.5, 10, c6));
    edges(box(26, 28, 12, M.struct, 140, 14, -26, c6));
    for (var lv = 0; lv < 6; lv++) box(24, .6, .8, M.dark, 140, 19 + lv * 1.6, -32.4, c6);
    cyl(5, 5, 10, M.struct, 140, 6, 45, c6).rotation.x = Math.PI / 2;
    edges(cyl(4.5, 5.5, 38, M.struct, 140, 19, 52, c6));
    box(.8, 6, .8, M.dark, 140, 11, 6, c6); box(8, .8, .8, M.dark, 140, 13.6, 6, c6);
    var te = standEngine(c6, 140, 3.2, 6, Math.PI / 2); te.children[0].visible = false; te.children[1].visible = false; te.children[2].visible = false;
    testFan = new T.Mesh(new T.CylinderGeometry(1.3, 1.3, .25, 8), M.dark); testFan.rotation.x = Math.PI / 2; testFan.position.set(140, 6.3, 2.8); c6.add(testFan);
    edges(box(10, 6, 10, M.struct, 162, 3, 0, c6));
    // ⑦ 출고·재장착: 스탠드 줄
    var c7 = new T.Group(); siteScene.add(c7);
    for (var q = 0; q < 3; q++) standEngine(c7, -42 + q * 14, 0, -86, 0);
    // 도로(운반) + 트럭(스탠드+트레일러로 엔진 운반)
    truckCurve = new T.CatmullRomCurve3([
      [-45, -6], [-45, 38], [-15, 44], [50, 44], [112, 40], [118, 10], [112, -40], [80, -60], [35, -66], [0, -62], [-12, -36], [-15, -18]
    ].map(function (p) { return new T.Vector3(p[0], .15, p[1]); }), true, "catmullrom", .3);
    var pts = truckCurve.getSpacedPoints(180);
    for (var r = 0; r < pts.length - 1; r++) {
      var a = pts[r], c = pts[r + 1], len = a.distanceTo(c), seg = new T.Mesh(new T.BoxGeometry(9, .18, len + .6), M.road);
      seg.position.copy(a).lerp(c, .5); seg.lookAt(c.x, seg.position.y, c.z); siteScene.add(seg);
      if (r % 3 === 0) { var d = new T.Mesh(new T.BoxGeometry(.4, .22, len * .6), M.mark); d.position.copy(seg.position); d.rotation.copy(seg.rotation); siteScene.add(d); }
    }
    truck = new T.Group(); siteScene.add(truck);
    var cab = new T.Mesh(new T.BoxGeometry(3.6, 3.6, 3.6), std(0x555555)); cab.position.set(0, 2.2, 7); truck.add(cab);
    var tr = new T.Mesh(new T.BoxGeometry(3.6, .8, 10), M.dark); tr.position.set(0, 1, 0); truck.add(tr);
    var se = standEngine(truck, 0, 1.2, 0, Math.PI / 2); se.scale.setScalar(.8);
    // 주변: 외곽 도로, 차량, 굴뚝(발전동), 관제탑, 나무, 울타리
    box(520, .2, 12, M.road, 0, .1, 150);
    for (var cc = 0; cc < 4; cc++) { var car = box(4.5, 1.8, 2.2, M.dark, -200 + cc * 120, 1, 147 + (cc % 2) * 6); cars.push(car); }
    edges(box(26, 14, 18, M.struct, -185, 7, 105)); var ch = cyl(2.6, 3.4, 52, M.struct, -175, 26, 112);
    for (var bd = 0; bd < 3; bd++) cyl(3.1 - bd * .2, 3.1 - bd * .2, 2, M.red, -175, 46 - bd * 12, 112, null, 20);
    cyl(1.2, 1.6, 30, M.struct, TOWER[0], 15, TOWER[1]); edges(cyl(4, 3, 5, M.glass, TOWER[0], 32, TOWER[1], null, 8));
    for (var t = 0; t < 26; t++) { var tx = -215 + (t * 37) % 430, tz = (t % 2 ? 128 : -188) + (t % 3) * 4; var tree = new T.Mesh(new T.ConeGeometry(2.4, 7, 8), std(0x2b2b2b)); tree.position.set(tx, 3.5, tz); siteScene.add(tree); }
    var fence = new T.LineLoop(new T.BufferGeometry().setFromPoints([[-228, -200], [228, -200], [228, 140], [-228, 140]].map(function (p) { return new T.Vector3(p[0], 1, p[1]); })),
      new T.LineBasicMaterial({ color: 0x555555 })); siteScene.add(fence);
    // 데이터 펄스(사이클마다 한 줄): 비행기 → 감시 센터 안테나
    for (var pp = 0; pp < 5; pp++) { var pu = new T.Mesh(new T.SphereGeometry(1.4, 10, 8), M.red); pu.visible = false; siteScene.add(pu); pulses.push({ m: pu, t: -1 }); }
    // 구역 선택 표시 고리 + 클릭용 상자
    ring = new T.Mesh(new T.RingGeometry(9, 10.5, 48), new T.MeshBasicMaterial({ color: RED, transparent: true, opacity: .9, side: T.DoubleSide }));
    ring.rotation.x = -Math.PI / 2; ring.visible = false; siteScene.add(ring);
    var pickBox = [[0, 0, 0, 0], [44, 20, 32, 0], [84, 30, 60, 0], [60, 22, 46, 0], [60, 22, 46, 0], [30, 40, 80, 0], [52, 12, 34, 0]];
    Z.forEach(function (z, i) {
      var sz = pickBox[i], m;
      if (i === 0) { m = new T.Mesh(new T.BoxGeometry(60, 20, 30), new T.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); plane.add(m); m.scale.setScalar(1 / 1.15); }
      else { m = new T.Mesh(new T.BoxGeometry(sz[0], sz[1], sz[2]), new T.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); m.position.set(z.pos[0], sz[1] / 2, z.pos[2]); siteScene.add(m); }
      m.userData.zone = i; pick.push(m);
    });
  }
  function setFade(i) {
    zoneMats.forEach(function (ms, k) { ms.forEach(function (m) { var on = k === i; m.transparent = on; m.opacity = on ? .14 : 1; m.depthWrite = !on; m.needsUpdate = true; }); });
  }

  // ---------- 엔진 해부 ----------
  var eng, engMods = {}, engBase = {}, shaftsLP = [], shaftsHP = [], sensorDots = [], explodeK = 0, explodeTo = 0, nacelle, modSel = "전체", envT, engShadow, ENG_BOX;
  // 금속 반사용 환경(검정 방 + 위쪽 흰 판 + 옆 회색 판 2개, 1회 생성). 장면 전체가 아니라 엔진 재료에만 붙인다(4장으로 옮겨 가도 같은 모습이고, 다른 물체 색은 안 바뀐다)
  function mkEnv() {
    var sc = new T.Scene(), bm = function (c) { return new T.MeshBasicMaterial({ color: c, side: T.DoubleSide }); };
    sc.add(new T.Mesh(new T.BoxGeometry(120, 120, 120), new T.MeshBasicMaterial({ color: 0x000000, side: T.BackSide })));
    var top = new T.Mesh(new T.PlaneGeometry(40, 10), bm(new T.Color(3, 3, 3))); top.rotation.x = Math.PI / 2; top.position.y = 20; sc.add(top);
    [-1, 1].forEach(function (k) { var sp = new T.Mesh(new T.PlaneGeometry(40, 16), bm(0x777777)); sp.position.set(0, 4, k * 26); sc.add(sp); });
    var pm = new T.PMREMGenerator(renderer); envT = pm.fromScene(sc, .04).texture; pm.dispose();
  }
  function buildEngine() {
    engScene = new T.Scene(); engScene.background = new T.Color(0x000000); lights(engScene); mkEnv();
    var rim = new T.DirectionalLight(0xffffff, .8); rim.position.set(-80, 60, -120); engScene.add(rim);  // 뒤쪽 테두리광
    var fl = new T.Mesh(new T.PlaneGeometry(200, 200), M.ground); fl.rotation.x = -Math.PI / 2; fl.position.y = -5.2; engScene.add(fl);
    var grid = new T.GridHelper(80, 40, 0x333333, 0x2a2a2a); grid.position.y = -5.15; engScene.add(grid);
    eng = new T.Group(); engScene.add(eng);
    function mod(k) { var g = new T.Group(); g.userData.key = k; eng.add(g); engMods[k] = g; engBase[k] = 0; return g; }
    function ax(geo, m, x, p) { var o = new T.Mesh(geo, m); o.rotation.z = Math.PI / 2; o.position.x = x; p.add(o); return o; }
    var fan = mod("팬"), compL = mod("저압 압축기"), compH = mod("고압 압축기"), comb = mod("연소기"), turb = mod("터빈");
    function em(c, me, ro) { return std(c, { metalness: me, roughness: ro, envMap: envT, envMapIntensity: 1 }); }
    var mm = function () { return em(0xc8ccd0, .85, .32); }, tm = function () { return em(0x8c8680, .8, .45); }, dm = function () { var d = M.dark.clone(); d.envMap = envT; return d; };
    var q1 = new T.Quaternion(), q2 = new T.Quaternion(), X1 = V(1, 0, 0), Y1 = V(0, 1, 0);
    // 원판 둘레의 날: 원판 하나에 40개, 회전 묶음마다 InstancedMesh 하나(list = [x, 원판 반지름])
    function blades(grp, mat, list) {
      var m = inst(new T.BoxGeometry(.14, .2, .03), mat, list.length * 40, grp), n = 0;
      list.forEach(function (d) { for (var k = 0; k < 40; k++) { var a = k / 40 * Math.PI * 2; q1.setFromAxisAngle(X1, a); q2.setFromAxisAngle(Y1, .5); m.setMatrixAt(n++, _m.compose(_p.set(d[0], (d[1] + .08) * Math.cos(a), (d[1] + .08) * Math.sin(a)), q1.multiply(q2), _s.set(1, 1, 1))); } });
    }
    // 팬·바이패스
    // 나셀: 반지름(뒤 3.3 → 앞 3.55)·길이(9.5)는 그대로, 흡입구 입술만 둥글게(윤곽 12점을 돌림)
    var NP = [[3.3, -4.75], [3.37, -2.2], [3.44, .4], [3.5, 2.6], [3.55, 4.1], [3.54, 4.45], [3.5, 4.66], [3.45, 4.74], [3.4, 4.66], [3.38, 4.45], [3.38, 4.1], [3.39, 3.6]].map(function (p) { return new T.Vector2(p[0], p[1]); });
    nacelle = ax(new T.LatheGeometry(NP, 40), std(0x999999, { transparent: true, opacity: .2, side: T.DoubleSide, metalness: .3 }), -2.6, fan);
    nacelle.add(new T.LineSegments(new T.EdgesGeometry(new T.CylinderGeometry(3.55, 3.3, 9.5, 16, 1, true), 1), EDGE));
    var spin = ax(new T.ConeGeometry(.85, 1.6, 24), mm(), -7.6, fan); spin.rotation.z = Math.PI / 2;
    var fanRot = new T.Group(); fanRot.position.x = -6.6; fan.add(fanRot); shaftsLP.push(fanRot);
    ax(new T.CylinderGeometry(.9, .9, .7, 24), mm(), 0, fanRot);
    // 팬 날 22개: 날 하나 = 상자 4토막(두께 뿌리 .16 → 끝 .06, 비틀림 0.2 → 0.7rad)
    var fb = inst(new T.BoxGeometry(1, 1, 1), mm(), 88, fanRot);
    for (var i = 0; i < 22; i++) for (var sg = 0; sg < 4; sg++) {
      var fa = i / 22 * Math.PI * 2, fk = sg / 3, fr = .85 + (sg + .5) * .625;
      q1.setFromAxisAngle(X1, fa); q2.setFromAxisAngle(Y1, .2 + .5 * fk);
      fb.setMatrixAt(i * 4 + sg, _m.compose(_p.set(0, fr * Math.cos(fa), fr * Math.sin(fa)), q1.multiply(q2), _s.set(.5, .64, .16 - .1 * fk)));
    }
    ax(new T.CylinderGeometry(1.75, 1.55, 6, 32, 1, true), std(0x777777, { transparent: true, opacity: .35, side: T.DoubleSide }), -3.1, fan);
    // 압축기 (LPC 3단 + HPC 8단)
    var lpc = new T.Group(); compL.add(lpc); shaftsLP.push(lpc);
    for (var a = 0; a < 3; a++) ax(new T.CylinderGeometry(1.5, 1.5, .2, 28), mm(), -5.4 + a * .45, lpc);
    blades(lpc, mm(), [0, 1, 2].map(function (a) { return [-5.4 + a * .45, 1.5]; }));
    var hpc = new T.Group(); compH.add(hpc); shaftsHP.push(hpc);
    for (var h = 0; h < 8; h++) ax(new T.CylinderGeometry(1.3 - h * .05, 1.3 - h * .05, .18, 28), mm(), -3.8 + h * .42, hpc);
    blades(hpc, mm(), [0, 1, 2, 3, 4, 5, 6, 7].map(function (h) { return [-3.8 + h * .42, 1.3 - h * .05]; }));
    ax(new T.CylinderGeometry(.85, .6, 3.4, 24), dm(), -2.2, hpc);
    // 연소기
    var tor = new T.Mesh(new T.TorusGeometry(1.05, .38, 14, 32), em(0x9a9288, .6, .55)); tor.rotation.y = Math.PI / 2; tor.position.x = .3; comb.add(tor);
    for (var c = 0; c < 10; c++) { var can = new T.Mesh(new T.CylinderGeometry(.12, .12, .9, 8), dm()); can.rotation.z = Math.PI / 2; var a2 = c / 10 * Math.PI * 2; can.position.set(.3, Math.cos(a2) * 1.05, Math.sin(a2) * 1.05); comb.add(can); }
    // 터빈 (HPT 2단 + LPT 4단) + 노즐
    var hpt = new T.Group(); turb.add(hpt); shaftsHP.push(hpt);
    for (var t = 0; t < 2; t++) ax(new T.CylinderGeometry(1.05, 1.05, .22, 28), tm(), 1.2 + t * .4, hpt);
    blades(hpt, tm(), [[1.2, 1.05], [1.6, 1.05]]);
    var lpt = new T.Group(); turb.add(lpt); shaftsLP.push(lpt);
    for (var l = 0; l < 4; l++) ax(new T.CylinderGeometry(1.25 + l * .12, 1.25 + l * .12, .22, 28), tm(), 2.2 + l * .42, lpt);
    blades(lpt, tm(), [0, 1, 2, 3].map(function (l) { return [2.2 + l * .42, 1.25 + l * .12]; }));
    ax(new T.CylinderGeometry(1.75, 1.0, 1.8, 32, 1, true), std(0x999999, { side: T.DoubleSide, metalness: .4 }), 4.6, turb);
    var plug = ax(new T.ConeGeometry(.6, 1.6, 20), dm(), 4.9, turb); plug.rotation.z = -Math.PI / 2;
    // 축 2개 (저압축: 팬~LPT 길게, 고압축: HPC~HPT 짧게, 바깥 관)
    var lp = ax(new T.CylinderGeometry(.16, .16, 11.6, 12), std(0x777777), -1.7, eng);
    var hp = ax(new T.CylinderGeometry(.36, .36, 5.6, 16, 1, true), std(0xaaaaaa, { side: T.DoubleSide }), -1.1, eng);
    // 스탠드·크래들
    var st = new T.Group(); st.position.y = -4.2; eng.add(st);
    var bm = M.dark; [[-4, 0], [3, 0]].forEach(function (p) { var u = new T.Mesh(new T.BoxGeometry(.5, 2.4, 4), bm); u.position.set(p[0], 1.3, 0); st.add(u); });
    st.add(new T.Mesh(new T.BoxGeometry(11, .4, 4.6), bm));
    [-4.8, 4.8].forEach(function (x) { [-2, 2].forEach(function (z) { var w = new T.Mesh(new T.CylinderGeometry(.45, .45, .4, 16), M.struct); w.rotation.x = Math.PI / 2; w.position.set(x, -.6, z); st.add(w); }); });
    // 센서 점 (모듈 안 좌표)
    var SP = { "sensor_1 T2": ["팬", -8.3, 1.7, 0], "sensor_5 P2": ["팬", -8.3, -1.5, .8], "sensor_6 P15": ["팬", -1.5, 2.7, .3], "sensor_8 Nf": ["팬", -6.6, .3, 1.0],
      "sensor_2 T24": ["저압 압축기", -4.9, 1.6, .2], "sensor_3 T30": ["고압 압축기", -.6, .95, .3], "sensor_7 P30": ["고압 압축기", -.6, -.95, .3], "sensor_11 Ps30": ["고압 압축기", -.8, .7, .75],
      "sensor_9 Nc": ["고압 압축기", -2.6, .8, .5], "sensor_17 htBleed": ["고압 압축기", -1.6, 1.2, -.5],
      "sensor_4 T50": ["터빈", 3.6, 1.6, .2], "sensor_20 W31": ["터빈", 1.4, 1.1, .5], "sensor_21 W32": ["터빈", 2.7, 1.5, .5] };
    Object.keys(SP).forEach(function (k) {
      var d = new T.Mesh(new T.SphereGeometry(.13, 12, 8), M.red); d.position.set(SP[k][1], SP[k][2], SP[k][3]); engMods[SP[k][0]].add(d);
      var sd = { key: k, mod: SP[k][0], m: d }; sensorDots.push(sd);
      // 6장 "모델이 많이 본 센서 자리" 흰 고리(센서 11·4만). 6장에서만 보인다
      if (/^sensor_(11|4) /.test(k)) { sd.ring = new T.Mesh(new T.RingGeometry(.3, .38, 24), W6); sd.ring.renderOrder = 9; sd.ring.visible = false; d.add(sd.ring); }
    });
    eng.position.y = 0;
    var bb = new T.Box3().setFromObject(eng); ENG_BOX = [bb.min.x, bb.min.y, bb.min.z, bb.max.x, bb.max.y, bb.max.z];
    // 바닥 그림자: 스탠드 아래 둥근 어두운 판 한 장(그림자 맵은 쓰지 않는다). 엔진 묶음 밖에 둔다(3장 물체 상자·연결선 자리가 안 바뀌게)
    var cv = document.createElement("canvas"); cv.width = cv.height = 256; var g2 = cv.getContext("2d"), gr = g2.createRadialGradient(128, 128, 8, 128, 128, 128);
    gr.addColorStop(0, "rgba(0,0,0,1)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g2.fillStyle = gr; g2.fillRect(0, 0, 256, 256);
    engShadow = new T.Mesh(new T.PlaneGeometry(20, 10), new T.MeshBasicMaterial({ map: new T.CanvasTexture(cv), transparent: true, opacity: .5, depthWrite: false }));
    engShadow.rotation.x = -Math.PI / 2; engShadow.position.set(-1, -5.12, 0); engScene.add(engShadow);
  }
  // ---------- 06 남은 수명: 3장 엔진을 조립 상태 그대로 쓴다. 707대가 같은 모형·같은 색·같은 속도다(엔진별 형상·손상 데이터가 없다) ----------
  // 바뀌는 것은 묶음별 센서 점(센서 11, FD001·002는 센서 4도)뿐이다. 점·고리는 흰색이고 모듈에는 색을 칠하지 않는다
  var W6 = new T.MeshBasicMaterial({ color: 0xffffff, depthTest: false, side: T.DoubleSide }), R6 = { fd: "FD001", spin: true, sl: null, turn: null, d0: 0, hold: false };
  function rulDots() {
    var rl = mode === "rul";
    sensorDots.forEach(function (s) {
      var top = rl && (/^sensor_11 /.test(s.key) || (/^sensor_4 /.test(s.key) && /FD00[12]/.test(R6.fd)));
      s.m.visible = !rl || top; s.m.material = rl ? W6 : M.red; s.m.renderOrder = rl ? 9 : 0; if (s.ring) s.ring.visible = top;
    });
  }
  // 엔진 상자가 3D 상자 안(위 34·아래 54·좌우 8px 안쪽)에 들어오는 가장 가까운 거리. 옆에서 볼 때(th 0)가 가장 넓어 그 각도도 같이 본다
  function camRul(dur) {
    if (mode !== "rul") return; var w = host.clientWidth, h = host.clientHeight, c = S.RUL_CAM, d = lim.min, sp = Math.sin(c.ph);
    fcam = fcam || camera.clone(); fcam.aspect = w / h; fcam.clearViewOffset(); fcam.updateProjectionMatrix();
    for (var it = 0; it < 30; it++) {
      var ok = [0, c.th].every(function (th) {
        fcam.position.set(c.tgt[0] + d * sp * Math.sin(th), c.tgt[1] + d * Math.cos(c.ph), c.tgt[2] + d * sp * Math.cos(th)); fcam.lookAt(c.tgt[0], c.tgt[1], c.tgt[2]); fcam.updateMatrixWorld();
        var q = boxPx(ENG_BOX, fcam); return q[0] >= 8 && q[2] <= w - 8 && q[1] >= 34 && q[3] <= h - 54;
      });
      if (ok) break; d *= 1.04;
    }
    R6.d0 = Math.max(lim.min, Math.min(lim.max, d * .6)); flyTo(c.tgt, { dist: R6.d0, th: fly || !orb.rul ? c.th : orb.th, ph: c.ph }, dur); orb.rul = true;
  }
  S.RUL_CAM = { tgt: [-1.3, -1.0, 0], th: .35, ph: 1.3 };
  S.rulFd = function (fd, turn) { R6.fd = fd; rulDots(); if (turn && !reduce && mode === "rul") R6.turn = { t0: performance.now(), o: 0 }; };  // 묶음 전환: 카메라가 0.6rad 돌았다 돌아온다(800ms). 모형은 그대로
  S.rulSlide = function (dir) { if (!reduce && mode === "rul") R6.sl = { t0: performance.now(), dir: dir }; };  // 엔진 전환: 스탠드째 밀려 나가고(250ms) 반대쪽에서 들어온다(350ms)
  S.rulBack = function (on) { R6.back = on; if (mode !== "rul" || !R6.d0) return; flyTo(S.RUL_CAM.tgt, { dist: Math.min(lim.max, R6.d0 * (on ? 1.4 : 1)), th: orb.th, ph: orb.ph }, 800); };  // 묶음 요약(C): 1.4배 물러남
  S.rulSpin = function (on) { R6.spin = on; };
  S.rulHold = function (on) { R6.hold = on; };  // 서랍이 열리면 렌더를 멈춘다
  var EXPLODE = { "팬": -5.2, "저압 압축기": -2.8, "고압 압축기": -.6, "연소기": 1.4, "터빈": 3.8 };
  function hilite(key) {
    Object.keys(engMods).forEach(function (k) {
      engMods[k].traverse(function (o) { if (o.isMesh && o.material !== M.red && o.material.emissive) { o.material.emissive.setHex(k === key ? RED : 0x000000); o.material.emissiveIntensity = k === key ? .35 : 0; } });
    });
  }

  // ---------- 04·05 공통: 바닥, 선(원기둥 토막 묶음), 3D 라벨, 화면 빈 칸에 맞추기 ----------
  var UP = new T.Vector3(0, 1, 0), _m = new T.Matrix4(), _q = new T.Quaternion(), _s = new T.Vector3(), _p = new T.Vector3(), _d = new T.Vector3(), _sa = new T.Vector3(), _sd = new T.Vector3();
  var ZERO = new T.Matrix4().makeScale(0, 0, 0), C9 = new T.Color(0x999999), CO = new T.Color(ORG), C3 = new T.Color(0x333333), CR = new T.Color(RED), C0 = new T.Color(0x000000);
  var REDL = new T.LineBasicMaterial({ color: RED }), WM = std(0xffffff, { metalness: .4, roughness: .5 }), REDG = std(RED, { transparent: true, opacity: .15, depthWrite: false });
  function V(x, y, z) { return new T.Vector3(x, y, z); }
  function k01(v) { return reduce ? 1 : Math.max(0, Math.min(1, v)); }  // 움직임 줄이기 설정이면 늘 끝 상태
  function floorGrid(sc, cx, w, d, y) {  // 3장과 같은 바닥(M.ground) + 2칸 간격 격자
    var fl = new T.Mesh(new T.PlaneGeometry(w, d), M.ground); fl.rotation.x = -Math.PI / 2; fl.position.set(cx, y, 0); sc.add(fl);
    var p = [], x, z;
    for (x = -w / 2; x <= w / 2; x += 2) p.push(cx + x, y + .05, -d / 2, cx + x, y + .05, d / 2);
    for (z = -d / 2; z <= d / 2; z += 2) p.push(cx - w / 2, y + .05, z, cx + w / 2, y + .05, z);
    lineSeg(p, 0x2a2a2a, sc);
  }
  function lineSeg(arr, color, p, op) {
    var g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(arr, 3));
    var l = new T.LineSegments(g, new T.LineBasicMaterial({ color: color, transparent: op != null, opacity: op == null ? 1 : op })); p.add(l); return l;
  }
  function inst(geo, mat, n, p) { var m = new T.InstancedMesh(geo, mat, n); m.frustumCulled = false; p.add(m); return m; }
  // 굵은 선 = 원기둥 토막 n개. count를 늘리면 선이 자란다
  function segLine(n, r, mat, p) { var m = inst(new T.CylinderGeometry(r, r, 1, 8), mat, n, p); m.count = 0; return m; }
  function setSeg(m, i, a, b, rs) {
    _sd.subVectors(b, a); var len = _sd.length() || 1e-4; _q.setFromUnitVectors(UP, _sd.divideScalar(len)); _s.set(rs || 1, len, rs || 1);
    m.setMatrixAt(i, _m.compose(_sa.addVectors(a, b).multiplyScalar(.5), _q, _s));
  }
  function setLine(m, pts, rs) { for (var i = 0; i < pts.length - 1; i++) setSeg(m, i, pts[i], pts[i + 1], rs); m.count = pts.length - 1; m.instanceMatrix.needsUpdate = true; }
  function setDash(m, pts) {  // 0.8 길이 + 0.5 틈
    var n = 0;
    for (var i = 0; i < pts.length - 1; i++) { var len = pts[i].distanceTo(pts[i + 1]); for (var s = 0; s < len && n < m.instanceMatrix.count; s += 1.3) setSeg(m, n++, pts[i].clone().lerp(pts[i + 1], s / len), pts[i].clone().lerp(pts[i + 1], Math.min(len, s + .8) / len)); }
    m.count = n; m.instanceMatrix.needsUpdate = true;
  }
  function glassBox(w, h, d, x, y, z, p) { var b = box(w, h, d, M.glass, x, y, z, p); b.add(new T.LineSegments(new T.EdgesGeometry(b.geometry), REDL)); return b; }
  var dyn = [];  // 4·5장 라벨: {m: 모드, el, pos: Vector3 또는 함수, show: 함수, av: 피할 점(월드 좌표 배열)을 주는 함수. 있으면 겹칠 때 위로 비킨다}
  function lab(md, text, cls, pos, show, click, av) {
    var d = document.createElement("div"); d.className = "lbl " + cls; layer.appendChild(d);
    if (/two|sh|nw/.test(cls)) d.innerHTML = text; else d.textContent = text;  // two = 좁은 화면에서 두 줄, sh = 좁은 화면에서 <i> 안 머리말을 감춤(style.css). 글은 코드 안 고정 문자열·숫자만 넣는다
    if (click) d.addEventListener("click", click);
    dyn.push({ m: md, el: d, pos: pos, show: show, ax: cls.indexOf("ax") === 0, av: av }); return dyn[dyn.length - 1];
  }
  function two(a, sep, b, end) { return "<span>" + a + "</span><i>" + sep + "</i><span>" + b + "</span><i>" + (end || "") + "</i>"; }
  // 지침의 각도(th·ph)와 거리(최소값)는 그대로 두고, 상자(bx)가 글 없는 칸(문장 띠 아래 ~ 버튼 위, 설명 카드 왼쪽)에 들어오게 목표점·거리를 맞춘다
  var fcam;
  function freeRect() {
    var par = host.parentNode, q = function (s) { return par.querySelector(".fit:not(.old2d) > " + s); }, st = q(".strip"), inf = q(".info"), eb = q(".ex-btns");
    return [24, st.offsetTop + st.offsetHeight + 10, inf.offsetLeft - 20, eb.offsetTop - 10];
  }
  // 장 번호(pager) 금지 사각형 = 장 번호 상자를 왼·오 20px, 위·아래 10px 넓힌 것. 보이는 물체의 화면 상자가 여기에 걸리면 안 된다
  function pagerRect() { var p = document.getElementById("pager"); return [p.offsetLeft, p.offsetTop, p.offsetLeft + p.offsetWidth, p.offsetTop + p.offsetHeight]; }
  function forbid() { var P = pagerRect(); return [P[0] - 20, P[1] - 10, P[2] + 20, P[3] + 10]; }
  function hitPx(q, r) { return q[2] > r[0] && q[0] < r[2] && q[3] > r[1] && q[1] < r[3]; }
  function boxPx(bx, cam) {
    var w = host.clientWidth, h = host.clientHeight, o = [1e9, 1e9, -1e9, -1e9];
    for (var k = 0; k < 8; k++) { _p.set(bx[k & 1 ? 3 : 0], bx[k & 2 ? 4 : 1], bx[k & 4 ? 5 : 2]).project(cam); var x = (_p.x + 1) / 2 * w, y = (1 - _p.y) / 2 * h; o[0] = Math.min(o[0], x); o[1] = Math.min(o[1], y); o[2] = Math.max(o[2], x); o[3] = Math.max(o[3], y); }
    return o;
  }
  // objs = 그 단계에 보이는 물체 상자들(없으면 bx). 빈 칸(라벨 자리 위·아래 30 뺌)의 왼쪽·아래를 조금씩 줄인 후보 칸마다 맞춰 보고,
  // 어느 물체도 장 번호 금지 사각형에 안 걸리고, 화면 왼쪽 24px 안으로 안 나가고, 화면 왼쪽 24px 안으로도 안 나가는 후보 중 가장 크게 보이는 것을 쓴다
  function frame(bx, c, off, objs, pts) {
    var w = host.clientWidth, h = host.clientHeight, sp = Math.sin(c.ph), best = null, bestC = null, last = null, INF = host.parentNode.querySelector(".fit:not(.old2d) > .info"), R0 = freeRect(), FB = forbid(), t = R0[1] + 30, b = R0[3] - 30, cands = [], k;
    fcam = fcam || camera.clone(); fcam.aspect = w / h; fcam.setViewOffset(w, h, w * off[0], h * off[1], w, h); fcam.updateProjectionMatrix();
    var bb = Math.min(b, FB[1]), m;  // bb = 장 번호 위 칸의 아래 끝
    for (k = 0; k <= 8; k++) for (m = 0; m <= (bb < b ? 12 : 0); m++) cands.push([R0[0] + (FB[2] - R0[0]) * k / 8, t, R0[2], b + (bb - b) * m / 12]);
    cands.forEach(function (R) {
      var tgt = V((bx[0] + bx[3]) / 2, (bx[1] + bx[4]) / 2, (bx[2] + bx[5]) / 2), dist = c.dist;
      for (var it = 0; it < 8; it++) {
        fcam.position.set(tgt.x + dist * sp * Math.sin(c.th), tgt.y + dist * Math.cos(c.ph), tgt.z + dist * sp * Math.cos(c.th)); fcam.lookAt(tgt); fcam.updateMatrixWorld();
        var q = boxPx(bx, fcam), sc = Math.max((q[2] - q[0]) / (R[2] - R[0]), (q[3] - q[1]) / (R[3] - R[1]));
        if (it < 7) dist = Math.min(lim.max, Math.max(c.dist, dist * sc * 1.01));
        var u = 2 * dist * Math.tan(fcam.fov * Math.PI / 360) / h, e = fcam.matrixWorld.elements;
        tgt.addScaledVector(_d.set(e[0], e[1], e[2]), ((q[0] + q[2]) / 2 - (R[0] + R[2]) / 2) * u).addScaledVector(_d.set(e[4], e[5], e[6]), -((q[1] + q[3]) / 2 - (R[1] + R[3]) / 2) * u);
      }
      fcam.position.set(tgt.x + dist * sp * Math.sin(c.th), tgt.y + dist * Math.cos(c.ph), tgt.z + dist * sp * Math.cos(c.th)); fcam.lookAt(tgt); fcam.updateMatrixWorld();
      last = { tgt: [tgt.x, tgt.y, tgt.z], dist: dist, th: c.th, ph: c.ph };
      var px = (objs || [bx]).map(function (o) { return boxPx(o, fcam); });
      if (!px.every(function (q2) { return !hitPx(q2, FB) && q2[0] >= 23.5; })) return;
      if (!best || dist < best.dist) best = last;
      // pts(4장 리본 점들) 가운데 설명 카드와 가로로 겹치는 점은 카드 위 16px보다 위에 있어야 한다(리본이 카드 글 뒤로 지나가지 않게)
      var cl = INF.offsetLeft, ct = INF.offsetTop - 20;  // 16 + 리본 굵기
      if ((pts || []).every(function (ps) { return ps.every(function (pt, n) { _p.copy(pt).project(fcam); return (_p.x + 1) / 2 * w < cl || (1 - _p.y) / 2 * h <= ct; }); }) && (!bestC || dist < bestC.dist)) bestC = last;
    });
    return bestC || best || last;
  }

  // ---------- 04 데이터 흐름 ----------
  // x축 왼→오: 엔진(3장 엔진을 옮겨 씀, x -30) → 감시 센터 콘솔·행 더미(x 0) → 센서 리본(x 12~52). 리본 높이 = z×2+1
  var flowScene, F = { step: 0, t0: 0, auto: false, kind: "typ", sel: 0, pile: 0, rib: 0, full: false, drop: 0, emits: [], acc: 9, msg: null, win: [V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)], av: [], tray: false };
  var GATHER = V(-20, 3, 0), NCELL = 27, PILE_MAX = 40, FLY_MAX = 20, PART_MAX = 10, OFFC = { 6: 1, 10: 1, 23: 1, 24: 1 }, SHELF_Y = [-3, -1.8, -.6, .6, 1.8, 3], OUT_X = [19, 33, 46], OUT_Y = 8.4, TRAY = V(-29, -4.9, 5.5);
  var cellsM, partM, fScreens = [], RIB = {}, ribMat, marks = [], winM = [], slopeM, shelfG, shelfM = [], shelfDots, outM = [], senPick = [], dotW = [], cenG, zeroL;
  S.FLOW_OFF = [.12, -.10];
  S.FLOW_CAM = [{ dist: 30, th: .35, ph: 1.15 }, { dist: 62, th: .30, ph: 1.20 }, { dist: 30, th: .20, ph: 1.10 }, { dist: 30, th: -.20, ph: 1.10 }, { dist: 52, th: 0, ph: 1.35 }, { dist: 95, th: .15, ph: 1.20 }];
  // 단계마다 화면 빈 칸에 맞출 물체 묶음 [x0,y0,z0,x1,y1,z1]. 01은 엔진~날아가는 행~엔진 앞 행 카드(TRAY)까지. 06은 콘솔~리본(엔진은 화면 왼쪽 밖)
  var FLOW_BOX = [[-38.4, -5.1, -2.4, -19, 4.2, 6.1], [-38.4, -5, -9, 7, 5.6, 4], [-7, -5.2, -9, 7, 5.6, 3.6], [-7, -3.2, 1, 7, 11, 5], [9, -7.3, -3.8, 57, 13, .4], [-7, -7.3, -9, 55, 13, 3.9]];  // 05·06은 축 제목(아래)과 창·출력 이름표(위) 자리까지
  function ribY(z) { return z * 2 + 1; }
  function fz(v, d) { return (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(d); }  // app.js fz와 같은 글자
  function ribData(rows, a, b, cyc) {
    var x0 = rows[0][0], x1 = rows[rows.length - 1][0], X = function (v) { return 12 + (v - x0) / (x1 - x0) * 40; };
    var ys = []; rows.forEach(function (r) { ys.push(ribY(r[a]), ribY(r[b])); });
    return { n: rows.length, X: X, cyc: cyc, box: [12, Math.min.apply(null, ys) - .2, -3.2, 52, Math.max.apply(null, ys) + .2, .2], pts: [a, b].map(function (c, k) { return rows.map(function (r) { return V(X(r[0]), ribY(r[c]), k ? -3 : 0); }); }) };
  }
  function markOn(k, at) { return (F.step === 1 || F.step >= 4) && F.kind === k && F.rib > at; }
  function styleRibs() {  // 고른 센서 리본은 굵게(.22), 다른 리본은 흐리게(.25)
    ["typ", "u10"].forEach(function (k) { RIB[k].m.forEach(function (m, j) { setLine(m, RIB[k].pts[j], F.sel === (j ? 4 : 11) ? 1.47 : 1); }); });
    ribMat.forEach(function (mt, j) { mt.opacity = !F.sel || F.sel === (j ? 4 : 11) ? 1 : .25; });
  }
  function buildFlow() {
    flowScene = new T.Scene(); flowScene.background = new T.Color(0x000000); lights(flowScene);
    floorGrid(flowScene, 5, 400, 240, -5.2);  // 05·06에서 바닥 끝이 화면에 안 들어오게
    // ② 감시 센터 콘솔(바닥에 닿게 y를 내림) + 화면 3장
    // 감시 센터와 리본 눈금은 01(엔진만 보는 단계)에서는 감춘다: 화면 오른쪽 설명 카드 뒤로 비쳐 보여서
    cenG = new T.Group(); flowScene.add(cenG);
    edges(box(14, 8, 10, M.struct, 0, -1.2, -4, cenG));
    for (var s = 0; s < 3; s++) fScreens.push(box(4, 2.4, .2, std(0x331a10, { emissive: ORG, emissiveIntensity: .25 }), -4.5 + s * 4.5, 4.1, -4, cenG));
    // 행 카드: 칸 27개(subset + unit·cycle·op 3·sensor 21). 더미 40장 + 날아가는 카드
    cellsM = inst(new T.BoxGeometry(.42, .12, .9), WM, (PILE_MAX + FLY_MAX) * NCELL, flowScene);
    partM = [[M.red, .12, 13], [M.white, .10, 8], [M.org, .12, 3]].map(function (a) { var m = inst(new T.SphereGeometry(a[1], 10, 8), a[0], a[2] * PART_MAX, flowScene); m.userData.n = a[2]; return m; });
    // 센서 리본(실제 값): 전형 엔진 = SENS.FD004(진행도 0~100%), unit 10 = FIT10(cycle 1~222). app.js drawTrend와 같은 열
    RIB.typ = ribData(SENS.FD004, 3, 4, DEG.FD004.points.map(function (r) { return r[1]; })); RIB.u10 = ribData(FIT10, 3, 5, FIT10.map(function (r) { return r[0]; }));
    ribMat = [std(ORG, { emissive: ORG, emissiveIntensity: .5, transparent: true }), std(0xffffff, { emissive: 0xffffff, emissiveIntensity: .6, transparent: true })];
    ["typ", "u10"].forEach(function (k) {
      var R = RIB[k], g = [];
      R.m = R.pts.map(function (p, j) { return segLine(R.n - 1, .15, ribMat[j], flowScene); });
      (k === "typ" ? [0, 25, 50, 75, 100] : [1, 50, 100, 150, 200]).forEach(function (v) { g.push(R.X(v), ribY(-2.5), -3.8, R.X(v), ribY(3.5), -3.8); });
      [-2, 2].forEach(function (z) { g.push(12, ribY(z), -3.8, 52, ribY(z), -3.8); });
      R.grid = lineSeg(g, 0x555555, flowScene);
    });
    zeroL = lineSeg([12, ribY(0), -3.8, 52, ribY(0), -3.8], 0x999999, flowScene);
    styleRibs();
    // 05에서 숫자 라벨·기울기 라벨이 피할 점: 기울기 선 9점 + 30 cycle 창 윗변 14점(updFlow가 채운다)
    for (var av = 0; av < 23; av++) F.av.push(V(0, 0, 0));
    function AV4() { return F.step === 4 ? F.av : null; }
    // 리본 위 숫자: 전형 엔진 0·50·100% 예측(DEG.FD004), unit 10 처음·마지막 30 cycle 평균(U10M)
    [0, 50, 100].forEach(function (p, i) {
      var pt = RIB.typ.pts[0][p], o = new T.Mesh(new T.SphereGeometry(.25, 12, 8), M.org); o.position.copy(pt); flowScene.add(o); marks.push({ k: "typ", at: p, m: o });
      lab("flow", "남은 수명 예측 " + DEG.FD004.points[p][3].toFixed(1) + " cycle", "num kp", pt.clone().add(V(i === 2 ? -5 : i ? 0 : 3, .7, 0)), function () { return F.step === 5 && markOn("typ", p); });  // 모델이 나오는 06에서만
    });
    [[U10M, 11, .3], [U10M4, 4, -2.7]].forEach(function (S4) { S4[0].forEach(function (u) {
      var on4 = function () { return (F.sel === 4) === (S4[1] === 4); };
      var xa = RIB.u10.X(u[0]), xb = RIB.u10.X(u[1]), o = box(xb - xa, .2, .2, M.org, (xa + xb) / 2, ribY(u[2]), S4[2], flowScene); marks.push({ k: "u10", at: u[1] - 1, m: o, on: on4 });
      lab("flow", (u[0] > 100 ? "마지막" : "처음") + " 30 cycle 평균 " + fz(u[2], 2), "num", V((xa + xb) / 2, ribY(u[2]) + .6, S4[2]), function () { return on4() && markOn("u10", u[1] - 1); }, null, AV4);
    }); });
    // 05 입력: 최근 5·30 cycle 창 + 기울기 선
    [5, 30].forEach(function (w) { var o = edges(box(1, w === 5 ? 4.4 : 3, 1.4, M.glass, 0, 0, 0, flowScene)); o.userData.w = w; winM.push(o); });
    slopeM = segLine(1, .08, M.org, flowScene);
    // 04 조건 맞추기: 선반 6장(설명용 그림, 값 아님)
    shelfG = new T.Group(); shelfG.position.set(0, 7.5, 3); flowScene.add(shelfG);
    SHELF_Y.forEach(function (y) { shelfM.push(edges(box(10, .08, 4, M.glass, 0, y, 0, shelfG))); });
    shelfDots = inst(new T.SphereGeometry(.18, 8, 6), M.white, 36, shelfG);
    // 06 출력 상자 3개
    [M.org, M.white, M.red].forEach(function (m) { outM.push(box(1.6, 1.6, 1.6, m, 0, 0, -2, flowScene)); });
    // 센서 점 클릭용(보이지 않는 큰 구)
    sensorDots.forEach(function (sd) { var p = new T.Mesh(new T.SphereGeometry(.45, 8, 6), new T.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); p.userData.key = sd.key; sd.m.add(p); senPick.push(p); dotW.push(V(0, 0, 0)); });
    // 라벨
    function fl(t, c, p, st, extra, av) { lab("flow", t, c, p, function () { return st.indexOf(F.step) >= 0 && (!extra || extra()); }, null, av); }
    function pileY() { return -3 + F.pile * .16; }
    function UPS() { return []; }  // 피할 점은 없고, 다른 라벨과 겹치면 위로 쌓이게만 한다
    // 안내 문구를 먼저 놓는다: 뒤에 놓으면 다른 라벨에 밀려 카드·장 번호에 걸려 안 보인다
    lab("flow", "추세 값은 센서 11·4만 있음", "st", function () { return _d.copy(dotW[F.msg.ix]).setY(dotW[F.msg.ix].y + .6); }, function () { return !!F.msg && performance.now() < F.msg.until; });
    fl("① 비행 중 엔진(그림은 엔진만 떼어 보여 줌)", "st", V(-30, 4.6, 0), [0, 1], function () { return F.step === 0 || innerWidth > 1100; });
    fl("① 비행 중 엔진", "st", V(-30, 4.6, 0), [1], function () { return innerWidth <= 1100; });  // 좁은 화면 02: 엔진이 화면 왼쪽 끝이라 긴 이름표가 잘린다
    fl("1 cycle = 1행", "st", V(-20, 3.9, 0), [0]);
    // 1100px 이하: 센서 라벨 둘을 "센서 11·4 · 눌러 보기" 하나로 합친다(누르면 센서 11)
    [["sensor_11 Ps30", '<i class="w">센서 11</i><i class="n">센서 11·4</i> · 눌러 보기', "nw kp"], ["sensor_4 T50", "센서 4 · 눌러 보기", ""]].forEach(function (a, k) {
      var ix = sensorDots.map(function (sd) { return sd.key; }).indexOf(a[0]);
      lab("flow", a[1], a[2], function () { return _d.copy(dotW[ix]).setY(dotW[ix].y + 1.2); }, function () { return F.step === 0 && (!k || innerWidth > 1100); }, function () { S.onSensor && S.onSensor(a[0]); });
    });
    // 01 행 카드 칸 묶음 이름(컬럼 칩 대신): 엔진 앞 행 카드의 unit·cycle(칸 1~2) / op_setting(3~5) / sensor(6~26) 위
    [["sensor_1~21", 16], ["unit · cycle", 1.5], ["op_setting_1~3", 4]].forEach(function (a, k) {
      // 1100px 이하: op_setting 이름표는 위에 자리가 없어 행 카드 오른쪽 빈 자리에 둔다
      var p0 = V(TRAY.x + (a[1] - 13) * .46, TRAY.y + .5, TRAY.z), p1 = V(TRAY.x + 29 * .46, TRAY.y + .5, TRAY.z);
      fl(a[0], "num kp", k === 2 ? function () { return innerWidth > 1100 ? p0 : p1; } : p0, [0], function () { return F.tray; }, k === 2 && function () { return innerWidth > 1100 ? [] : null; });
    });
    fl("계산값 · 표면 센서 아님", "st", V(-30, -1.3, 0), [0]);
    fl("② 감시 센터", "st", V(0, 5.6, -4), [1, 5]);
    fl("행 더미", "st", function () { return _d.set(-4, pileY() + .4, 3); }, [1]);
    fl(two(FNOTE[1].split(" / ")[0], " / ", FNOTE[1].split(" / ")[1]), "num two t2 kp", function () { return _d.set(innerWidth <= 1100 ? -1.8 : 0, -4.9, 5); }, [1]);
    fl("sensor_1·5·18·19 제외", "st", V(0, 4.2, 3), [2]);
    fl("설명용 그림 · 값 아님", "st", V(0, 3.4, 3), [3]);
    fl("운전 조건 최대 6가지", "st", V(-3.4, 11.2, 3), [3]);
    fl(two("센서 11–남은 수명 순위상관 크기", " ", "0.16~0.18 → 0.70~0.74 (FD002·004) [확인됨]"), "num two t2 kp", function () { return _d.set(innerWidth <= 1100 ? 1.2 : 0, -4.9, 5); }, [3]);  // 분석 README H6·V5. 선반 그림("값 아님")과 떨어진 행 더미 앞
    fl("op_setting_1~3 → 조건 번호", "num", V(-9.5, 7, 3), [3]);
    fl("조건별 평균으로 맞춤 → z", "st", V(3.4, 8, 3), [3], function () { return performance.now() - F.t0 > 1700 || reduce; });
    [["typ", 0, null], ["u10", 0, "sensor_11"], ["u10", 4, "sensor_4"]].forEach(function (a) {
      var e = MINPUT["입력_예시"], on = function () { return F.kind === a[0] && (!a[2] || (F.sel === 4) === (a[1] === 4)); };
      fl("최근 5 cycle 평균" + (a[2] ? " " + fz(e[a[2] + "_m5"], 3) : ""), "num kp", F.win[0], [4], on, AV4); fl("최근 30 cycle 평균" + (a[2] ? " " + fz(e[a[2] + "_m30"], 3) : ""), "num kp", F.win[1], [4], on);
      fl(a[2] ? "기울기 " + fz(e[a[2] + "_slope"], 4) : "최근 30 cycle 기울기", "num kp", F.win[2], [4], on, AV4);
    });  // 장면이 작아져 작은 이름표(num)로
    // 축 제목에 "설명용 예시"를 같이 적는다(카드 "더 보기"를 닫아 둬도 화면에 남게). 리본 가운데 아래, 1240px 이하에서는 두 줄
    [["typ", "0%", "100%", 100, two("열화 진행도 (전형 수명 기준)", " · ", "설명용 예시(모델 예측), test 성적 아님"), "ax two"], ["u10", "1", "200", 200, "cycle · 학습에 쓴 엔진(성능 근거 아님)", "ax"]].forEach(function (a) {
      var on = function () { return F.kind === a[0]; }, X = RIB[a[0]].X, y = ribY(-2.5) - 1.5;
      var tick = a[0] === "u10" ? function () { return on() && innerWidth > 1100; } : on;
      fl(a[1], "ax", V(12, y, -3.8), [4], tick); fl(a[2], "ax", V(X(a[3]), y, -3.8), [4], tick); fl(a[4], a[5], V(32, y - 1.3, -3.8), [4, 5], on);
    });
    fl("z = 0", "ax", V(10.6, ribY(0) - .4, -3.8), [4]);
    // 06 출력 상자 3개가 닿는 자리(리본 위)에 이름 하나씩. 상자를 따라다니면 라벨끼리 부딪혀 튀어서 도착 자리에 고정한다
    [["rul_pred 0~125", " co"], ["recon_error", ""], ["alarm", " cr"]].forEach(function (a, k) { fl(a[0], "num" + a[1], V(OUT_X[k], OUT_Y + 1.2, -2), [5], null, UPS); });
    fl("→ 5장 · ③ 격납고", "num kp", V(OUT_X[2], OUT_Y + 1.2, -2), [5], null, UPS);  // alarm 이름표 위에 쌓인다
  }
  // 단계마다 보이는 물체 상자: 엔진 / 콘솔+행 더미 / 리본(실제 값 범위) / 06 출력 상자가 나는 길
  var O_ENG = [-38.4, -5.1, -2.6, -21.5, 4.2, 2.6], O_CON = [-7, -5.2, -9, 7, 5.4, 3.9], O_OUT = [4, 3.8, -2.5, 47, 10.6, -1.5], O_TTL = [23, -6.8, -3.8, 41, -4.4, -3.8];  // O_TTL = 05·06 축 제목 자리(장 번호에 걸리면 "설명용 예시" 글이 숨는다)
  function flowObjs() { var st = F.step, rb = RIB[F.kind].box; return st === 0 ? [FLOW_BOX[0]] : st === 1 ? [O_ENG, O_CON, rb] : st === 4 ? [rb, O_TTL] : st === 5 ? [O_CON, rb, O_OUT, O_TTL] : [O_CON, rb]; }
  // 05 unit 10은 창이 리본 가운데(cycle 150)에 멈춰 위쪽 라벨 자리가 덜 든다 → 상자 위를 13 → 9로 낮춰 리본을 키운다
  function flowBox() { var b = FLOW_BOX[F.step]; return F.step === 4 && F.kind === "u10" ? [b[0], b[1], b[2], b[3], 9, b[5]] : b; }
  function camFlow(dur) { if (mode !== "flow") return; var c = frame(flowBox(), S.FLOW_CAM[F.step], S.FLOW_OFF, flowObjs(), F.step ? RIB[F.kind].pts : null); flyTo(c.tgt, c, dur); }
  // 단계 고르기. 03부터는 더미를 채워 두고, 05부터는 리본을 0.8초에 다 키운다(바로 열어도 끝 상태가 보이게)
  S.setFlow = function (i, auto) {
    F.step = i; F.auto = !!auto; F.t0 = performance.now();
    if (auto && i === 0) { F.pile = 0; F.rib = 0; F.full = false; F.emits = []; F.acc = 9; F.tray = false; }
    if (reduce) F.tray = true;
    if (i >= 2 || (reduce && i >= 1)) F.pile = PILE_MAX;
    if (i >= 4 || (reduce && i >= 1)) F.full = true;
    camFlow(auto ? 800 : 900);
  };
  S.setTrend = function (k) { if (F.kind === k) return; F.kind = k; F.rib = 0; F.full = true; camFlow(600); };  // 리본 높이 범위가 달라 다시 맞춘다
  S.selRibbon = function (n) { F.sel = n; styleRibs(); };
  S.flowMsg = function (key) { var ix = sensorDots.map(function (sd) { return sd.key; }).indexOf(key); if (ix >= 0) F.msg = { ix: ix, until: performance.now() + 2000 }; };
  function updFlow(dt, now) {
    var t = (now - F.t0) / 1000, st = F.step, R = RIB[F.kind], i, j, c = 0, np = [0, 0, 0];
    sensorDots.forEach(function (sd, k) { sd.m.getWorldPosition(dotW[k]); });
    // 행 내보내기: 01은 1.5초마다 1행(2장 펄스와 같음), 02부터 0.12초(자동 재생 0.08초). 리본이 다 자라면 다시 1.5초
    // 03부터는 콘솔·리본만 보는 단계라 엔진·입자·날아가는 행을 감춘다(화면 왼쪽으로 밀려 장 번호에 걸리거나 화면 끝에서 잘린다). 리본은 그동안 시간으로 자란다
    // 05는 리본만 본다: 콘솔·행 더미도 감춘다(같이 넣으면 리본이 작아지고, 빼면 화면 왼쪽 끝에서 잘린다)
    var quiet = st >= 2; eng.visible = !quiet;
    if (quiet) { F.emits.length = 0; F.rib = Math.min(R.n, F.rib + dt / .12); }
    F.acc += dt;
    if (!reduce && !quiet && F.acc >= (st === 0 || F.rib >= R.n ? 1.5 : F.auto ? .08 : .12) && F.emits.length < FLY_MAX) { F.acc = 0; F.emits.push(0); }
    if (F.full) F.rib = reduce ? R.n : Math.min(R.n, F.rib + R.n / .8 * dt);
    F.drop = st > 2 ? 1 : st === 2 ? ease(k01(t / .6)) : 0;
    function row(px, py, pz) {
      for (j = 0; j < NCELL; j++, c++) {
        var off = st >= 2 && OFFC[j], hi = st === 0 ? j > 0 : st === 1 ? j === 0 : st === 3 ? j >= 3 && j <= 5 : st === 5 ? j === 16 || j === 9 : false;
        if (j === 0 && st === 0) cellsM.setMatrixAt(c, ZERO); else cellsM.setMatrixAt(c, _m.makeTranslation(px + (j - 13) * .46, py - (off ? .6 * F.drop : 0), pz));
        cellsM.setColorAt(c, off ? C3 : hi ? CO : C9);
      }
    }
    // 01(한 줄)은 행이 엔진 앞 자리(TRAY)에 한 장만 놓인다. 감시 센터 앞 더미는 02부터 보이고 쌓인다
    if (st === 0) { if (F.tray) row(TRAY.x, TRAY.y, TRAY.z); } else if (st !== 4) for (i = 0; i < F.pile; i++) row(0, -3 + i * .16, 3);
    var tx = st ? 0 : TRAY.x, ty = st ? -3 + F.pile * .16 : TRAY.y, tz = st ? 3 : TRAY.z;
    for (i = 0; i < F.emits.length; i++) {
      var a = F.emits[i] += dt;
      if (a < .6) {  // 입자: 센서 점 13(빨강) + 계산값 8(흰색, 엔진 중심) + 운전 조건 3(주황, 엔진 위) → 엔진 앞에 모임
        if (np[0] >= PART_MAX * 13) continue;
        var e = ease(a / .6);
        partM.forEach(function (m, k) {
          for (j = 0; j < m.userData.n; j++) {
            _p.lerpVectors(k === 0 ? dotW[j] : k === 1 ? _d.set(-31.4 + j * .4, 0, 0) : _d.set(-30.5 + j * .5, 5, 0), GATHER, e); _p.y += Math.sin(e * Math.PI) * 1.2;
            m.setMatrixAt(np[k]++, _m.makeTranslation(_p.x, _p.y, _p.z));
          }
        });
      } else if (a < 1.6) {  // 행 카드: 2차 베지어(가운데 y+6)로 1.0초 날아 더미 위로
        var k2 = a - .6, u = 1 - k2;
        row(u * u * GATHER.x + 2 * u * k2 * (GATHER.x + tx) / 2 + k2 * k2 * tx, u * u * GATHER.y + 2 * u * k2 * ((GATHER.y + ty) / 2 + 6) + k2 * k2 * ty, u * u * GATHER.z + 2 * u * k2 * (GATHER.z + tz) / 2 + k2 * k2 * tz);
      } else {  // 도착: 더미가 40장이면 맨 아래 행이 리본 점 하나가 된다
        F.emits.splice(i--, 1);
        if (st === 0) F.tray = true; else if (F.pile < PILE_MAX) F.pile++; else if (!F.full) F.rib = Math.min(R.n, F.rib + 1);
        fScreens.forEach(function (sc) { sc.material.emissiveIntensity = .9; });
      }
    }
    cenG.visible = st > 0 && st !== 4; zeroL.visible = st > 0;
    cellsM.count = c; cellsM.instanceMatrix.needsUpdate = true; if (cellsM.instanceColor) cellsM.instanceColor.needsUpdate = true;
    partM.forEach(function (m, k) { m.count = np[k]; m.instanceMatrix.needsUpdate = true; });
    fScreens.forEach(function (sc) { sc.material.emissiveIntensity = Math.max(.25, sc.material.emissiveIntensity - dt * 1.2); });
    ["typ", "u10"].forEach(function (k) { var on = k === F.kind && st > 0; RIB[k].grid.visible = on; RIB[k].m.forEach(function (m) { m.visible = on; m.count = Math.max(0, Math.floor(F.rib) - 1); }); });
    marks.forEach(function (mk) { mk.m.visible = mk.k === F.kind && F.rib > mk.at && (!mk.on || mk.on()); });
    // 04 선반: 조건 6가지의 점들이 한 판(y=0)으로 모임
    shelfG.visible = st === 3;
    if (st === 3) {
      var ks = ease(k01((t - .5) / 1.2));
      shelfM.forEach(function (o, k) {
        o.position.y = SHELF_Y[k] * (1 - ks);
        for (j = 0; j < 6; j++) shelfDots.setMatrixAt(k * 6 + j, _m.makeTranslation(-4 + j * 1.5 + (k % 2) * .5, o.position.y + .22, Math.sin(k * 7 + j * 3) * 1.4));
      });
      shelfDots.instanceMatrix.needsUpdate = true;
    }
    // 05 창: 리본을 따라 한 번 미끄러진 뒤 멈춤(전형 엔진은 끝, unit 10은 cycle 150). 창 폭은 실제 cycle 수(전형 엔진은 진행도별 cycle, unit 10은 cycle)
    winM.forEach(function (o) { o.visible = st === 4; }); slopeM.visible = st === 4;
    if (st === 4) {
      var pts = R.pts[F.sel === 4 ? 1 : 0], e0 = 0; while (R.cyc[e0] - R.cyc[0] < 29) e0++;
      var end = F.kind === "u10" ? R.cyc.indexOf(MINPUT.cycle) : R.n - 1, en = Math.round(e0 + (end - e0) * ease(k01((t - (F.auto ? .2 : .4)) / (F.auto ? .6 : 2)))), s30 = en;  // unit 10은 카드 숫자의 시점(cycle 150)에 멈춘다
      winM.forEach(function (o, k) {
        var s0 = en, y = 0; while (s0 > 0 && R.cyc[en] - R.cyc[s0 - 1] < o.userData.w) s0--;
        for (j = s0; j <= en; j++) y += pts[j].y; y /= en - s0 + 1;
        var wd = Math.max(.3, pts[en].x - pts[s0].x); o.scale.x = wd; o.position.set(pts[en].x - wd / 2, y, pts[en].z);
        F.win[k].set(k ? o.position.x : pts[en].x, y + (k ? (innerWidth <= 1100 ? -1.3 : -2.2) : 3.6), pts[en].z); s30 = s0;
      });
      setSeg(slopeM, 0, _p.copy(pts[s30]).setY(pts[s30].y + 3), _d.copy(pts[en]).setY(pts[en].y + 3)); slopeM.count = 1; slopeM.instanceMatrix.needsUpdate = true;
      F.win[2].set(pts[s30].x - 8, pts[s30].y + 3.4, pts[en].z);  // 기울기 선 왼쪽 끝의 왼쪽(끝점 위 숫자·5 cycle 라벨과 나란히)
      var w30 = winM[1], wx = w30.position.x - w30.scale.x / 2;
      for (j = 0; j < 9; j++) F.av[j].lerpVectors(_p, _d, j / 8);
      for (j = 0; j < 14; j++) F.av[9 + j].set(wx + w30.scale.x * (j % 7) / 6, w30.position.y + 1.5, w30.position.z + (j < 7 ? .7 : -.7));
    }
    // 06 출력 상자: 콘솔 윗면 +1에서 리본 위로(2차 베지어, 가운데 y+4) 날아가 이름표 자리에서 사라짐
    outM.forEach(function (o, k) {
      o.visible = st === 5; if (st !== 5) return;
      var u2 = reduce ? .85 : ((Math.max(0, t) + k * .6) % 2.4) / 2.4, v2 = 1 - u2, b2 = 2 * u2 * v2;
      o.position.set(v2 * v2 * 4 + b2 * (4 + OUT_X[k]) / 2 + u2 * u2 * OUT_X[k], v2 * v2 * 3.8 + b2 * ((3.8 + OUT_Y) / 2 + 4) + u2 * u2 * OUT_Y, -2); o.scale.setScalar(u2 > .85 ? Math.max(.01, (1 - u2) / .15) : 1);
    });
  }

  // ---------- 05 AI 학습 ----------
  // 정거장 6곳을 x축으로 늘어놓고 카메라가 옆으로 옮겨 간다. 실제 값이 아닌 그림에는 라벨로 "설명용 그림"을 붙인다
  var learnScene, SG, SB, LG = [], L = { step: 0, prev: 0, t0: 0, auto: false, b: false, bm: false, tb: -1e9, alarm: false, arr: true, tc: -1e9, tin: -1e9, delay: 0 }, LU = [], LD = { dist: 34, th: .30, ph: 1.20 };
  S.LEARN_OFF = [.12, -.10];
  S.LEARN_CAM = [{ dist: 52, th: .20, ph: .95 }, LD, LD, LD, LD, LD];
  var LEARN_BOX = [[6, 0, -7.6, 45, 3.2, 7.6], [63, .5, -.5, 87, 16.5, .5], [100, 0, -.5, 127, 16.5, 9.5], [144.2, 0, -4.5, 168, 10, 4.5], [180.5, 0, -1.5, 204, 6.6, 1.5], [226.5, 0, -1.6, 244.5, 14, 1.6], [129, 0, -1, 141, 9.4, 1]];
  function by(r) { return .5 + r / 200 * 16; }  // 세로 판 높이: 남은 수명 0~200 → 16
  function board(x0) { box(24, 16, .1, M.road, x0 + 12, 8.5, -.3, SG); lineSeg([x0, .5, 0, x0 + 24, .5, 0, x0, .5, 0, x0, 16.5, 0, x0, 16.5, 0, x0 + 24, 16.5, 0, x0 + 24, .5, 0, x0 + 24, 16.5, 0, x0, by(125), 0, x0 + 24, by(125), 0], 0x555555, SG); }
  function bar(w, h, d, mat, x, z) { var o = box(w, 1, d, mat, x, 0, z, SG); o.userData.h = h; return o; }
  function grow(o, k) { var h = Math.max(.001, o.userData.h * k); o.scale.y = h; o.position.y = h / 2; }
  var BARG = std(0x8f8f8f);  // 5장 03 "cycle만"·06 Ridge 회색 막대(같은 색). 바닥 대비 3:1 넘게 M.dark보다 밝게
  function beatB(t) { return t - (L.auto ? 1 : 5.5); }  // 03의 둘째 박자(막대)로 저절로 넘어가는 때: 수동 = 나무 4초 + 1.5초 머묾, 자동 재생 = 1.0초. 버튼(S.setBeat)을 누르면 바로 바뀌고 저절로 넘어가지 않는다
  function setB(b, dur) { L.b = b; L.tb = performance.now(); camLearn(dur); S.onBeat && S.onBeat(b); }
  S.setBeat = function (b) { if (L.step !== 2) return; L.bm = true; if (!b) L.t0 = performance.now(); setB(!!b, 900); };
  function buildLearn() {
    learnScene = new T.Scene(); learnScene.background = new T.Color(0x000000); lights(learnScene);
    floorGrid(learnScene, 140, 600, 120, 0);  // 바닥 끝이 화면에 안 들어오게(4장과 같이 2배)
    function grp() { SG = new T.Group(); learnScene.add(SG); LG.push(SG); }
    function ll(t, c, p, st, extra, av) { lab("learn", t, c, p, function () { return L.step === st && L.arr && (!extra || extra()); }, null, av); }
    var i, n = 0, P1 = DEG.FD001.points;
    grp();
    // 01 나누기: 엔진 아이콘 1,416개(칸 수 = 대수). test는 유리 상자 안
    var cg = new T.CylinderGeometry(.18, .18, .5, 8), fitMat = M.red.clone();
    function block(cnt, cols, x0, mat) { var m = inst(cg, mat, cnt, SG), rows = Math.ceil(cnt / cols); for (var q = 0; q < cnt; q++) m.setMatrixAt(q, _m.makeTranslation(x0 + (q % cols) * .5, .25, (Math.floor(q / cols) - (rows - 1) / 2) * .5)); return m; }
    block(SPLIT.fit, 27, 6, fitMat); var valM = block(SPLIT.val, 12, 22, M.dark); block(SPLIT.test, 27, 31, M.white);
    glassBox(15, 3, 15, 37.5, 1.5, 0, SG);
    var lidP = new T.Group(); lidP.position.set(37.5, 3.1, -7.5); SG.add(lidP); box(15, .1, 15, M.glass, 0, 0, 7.5, lidP);
    LU[0] = function (t) {  // 709대 한 덩어리 → 567/142로 갈라짐, 유리 뚜껑이 한 번 열렸다 닫힘
      var D = L.auto ? .6 : 1.5, k = ease(k01(t / D)); valM.position.x = -2 * (1 - k); fitMat.color.copy(C9).lerp(CR, k); fitMat.emissive.copy(C0).lerp(CR, k);
      lidP.rotation.x = -Math.sin(Math.PI * k01((t - D) / .6)) * .9;
    };
    ll("학습(fit) " + SPLIT.fit + "대 · 만들고 고르기", "st", V(12.5, 1, -5.5), 0); ll("확인용 " + SPLIT.val + "대 · 세 번 읽음", "st", V(24.8, 1, -3.2), 0);
    ll("test " + SPLIT.test + "대 · 최종 채점", "st", V(37.5, 3.4, -7.5), 0); ll("정답 1번 열람 " + SPLIT.opened, "st", V(37.5, 3.2, 7.5), 0);
    grp();
    // 02 정답: 실제 남은 수명(흰 선)과 125 상한 정답(빨간 점선). 수명 200 cycle 엔진 예(설명용 그림)
    board(63);
    var X2 = function (c) { return 63 + c / 200 * 24; }, dashM = segLine(40, .15, M.red, SG), plate = box(24, .12, 2.4, M.glass, 75, 0, .3, SG);
    setLine(segLine(1, .15, M.white, SG), [V(X2(0), by(200), .1), V(X2(200), by(0), .1)]);
    LU[1] = function (t) { var cap = 200 - 75 * ease(k01(t / (L.auto ? .6 : 1.2))); setDash(dashM, [V(X2(0), by(cap), .35), V(X2(200 - cap), by(cap), .35), V(X2(200), by(0), .35)]); plate.position.y = by(cap) + .25; };
    ll("수명 200 cycle 엔진 예(설명용 그림)", "st", V(75, -1.6, 0), 1);
    ll("실제 남은 수명", "st", V(X2(22), by(182), .1), 1); ll("가르친 정답(125 상한)", "st", V(X2(60), by(96), .35), 1);
    [0, 125, 200].forEach(function (r) { ll(String(r), "ax", V(62, by(r) - .5, 0), 1); });
    grp();
    // 03 HGB: 판단 나무 12그루(나무 수·중간 선은 설명용 그림). 예측 판의 마지막 선만 실제 값(DEG.FD001 예측)
    board(103);
    var X3 = function (p) { return 103 + p / 100 * 24; }, flat = P1.reduce(function (a, r) { return a + r[3]; }, 0) / P1.length, predM = segLine(100, .15, M.org, SG), kLast = -1;
    setLine(segLine(100, .12, M.white, SG), P1.map(function (r) { return V(X3(r[0]), by(Math.min(r[2], 125)), .1); }));
    var nodeM = inst(new T.SphereGeometry(.3, 10, 8), M.metal, 84, SG), tl = [], TP = [[0, 6], [-1, 4.4], [1, 4.4], [-1.5, 2.8], [-.5, 2.8], [.5, 2.8], [1.5, 2.8]];
    for (i = 0; i < 12; i++) {
      var tx = 101.5 + i * 1.1, tz = 9 - i * .55;
      TP.forEach(function (p) { nodeM.setMatrixAt(n++, _m.makeTranslation(tx + p[0], p[1], tz)); });
      [[0, 1], [0, 2], [1, 3], [1, 4], [2, 5], [2, 6]].forEach(function (e) { tl.push(tx + TP[e[0]][0], TP[e[0]][1], tz, tx + TP[e[1]][0], TP[e[1]][1], tz); });
    }
    var treeL = lineSeg(tl, 0x999999, SG), k2M = [], SA = SG; SB = SG = new T.Group(); learnScene.add(SB);
    K2.forEach(function (r, k) {
      [[r[1], BARG], [r[2], M.red]].forEach(function (v, j) {
        var h = v[0] / 40 * 8, x = 130 + k * 3 + j * 1.3; k2M.push(bar(1.2, h, 1.2, v[1], x, 0));
        ll(v[0].toFixed(2), "num nr", V(x, h + .3, 0), 2, function () { return L.b; });
      });
    });
    LU[2] = function (t) {
      var DA = L.auto ? 1 : 4, k = k01(t / DA), nt = reduce ? 12 : Math.max(0, Math.min(12, Math.floor(t / (DA / 12)) + 1));
      nodeM.count = nt * 7; treeL.geometry.setDrawRange(0, nt * 12);
      if (k !== kLast) { kLast = k; setLine(predM, P1.map(function (r) { return V(X3(r[0]), by(flat + (r[3] - flat) * k), .35); })); }
      k2M.forEach(function (o) { grow(o, ease(k01((performance.now() - L.tb) / (L.auto ? 500 : 1000)))); });
    };
    SG = SA;
    var A3 = function () { return !L.b; }, B3 = function () { return L.b; };
    // "설명용" 이름표 둘을 먼저 놓는다(좁은 화면에서 자리가 모자라도 남게)
    ll(two("나무 수·중간 선은 설명용 그림", " · ", "실제는 300그루 · 나무마다 잎 최대 15개"), "st two", function () { return _d.set(108.4, innerWidth <= 1100 ? -2.1 : -1.6, 9); }, 2, A3); ll(two("모델 예측(설명용 예시", " · ", "학습 엔진 중앙값, 성능 근거 아님)"), "st two", function () { return innerWidth <= 1100 ? _d.set(105.5, 6.6, 8) : _d.set(X3(64), by(P1[64][3]) + 1.6, .35); }, 2, A3);  // 두 줄 라벨은 폭이 넓어 장 번호에 안 걸리게 오른쪽으로
    ll("판단 나무를 차례로 쌓는다", "st", V(104, innerWidth <= 1300 ? 9.2 : 7.4, 8), 2, function () { return !L.b && innerWidth > 1100; }); ll("출력: 남은 수명 0~125 cycle", "num kp", V(123, 17, 0), 2, A3);  // 좁은 화면: "판단 나무" 자리에 "모델 예측(설명용 예시…)"을 둔다(김고와 16 R2)
    ll("전형 남은 수명(125 상한)", "st", V(X3(30), by(125) + .4, .1), 2, A3);
    ll(two("입력: 센서 15~17개", " ", "5·30 평균, 30 기울기 + 누적 cycle"), "num two t12 kp", function () { return innerWidth <= 1100 ? _d.set(86.3, 5, 9) : innerWidth <= 1240 ? _d.set(98.5, 4, 9) : innerWidth <= 1300 ? _d.set(112.4, -4.8, 9) : _d.set(110.6, -4.5, 9); }, 2, A3);  // 넓은 화면: 나무 줄 아래 "설명용 그림" 이름표 밑
    ll("FD001 → FD004 (왼쪽부터)", "st", V(135.2, -1.2, 1), 2, B3); ll("회색 = cycle만 · 빨강 = 센서 추가", "st kp", function () { return _d.set(135.2, innerWidth <= 1100 ? 9.8 : 8.6, 0); }, 2, B3);
    grp();
    // 04 AE: 15-8-3-8-15 신경망(FD001 기준: 입력·출력 = 센서 15개, 은닉층 8-3-8. 선 굵기는 실제 값 아님) + 오차 막대 101개(DEG.FD001 재구성 오차) + 임계값 판
    var thr = P1[0][5], HB = function (v) { return Math.min(v, 2.4) / 2.4 * 8; }, fa = (P1.filter(function (r) { return r[6]; })[0] || [P1.length])[0], XB = function (q) { return 142.5 + q * .25; };
    var errM = inst(new T.BoxGeometry(.2, 1, .2), WM, P1.length, SG);
    P1.forEach(function (r, q) { var h = Math.max(.03, HB(r[4])); errM.setMatrixAt(q, _m.compose(V(XB(q), h / 2, -4), _q.identity(), V(1, h, 1))); errM.setColorAt(q, q >= fa ? CR : r[4] > thr ? CO : C9); });
    var thrP = box(25.6, .04, 1.6, REDG, 155, HB(thr), -4, SG); thrP.add(new T.LineSegments(new T.EdgesGeometry(thrP.geometry), REDL));
    var ringM = new T.MeshBasicMaterial({ color: RED, side: T.DoubleSide }), ring4 = new T.Mesh(new T.RingGeometry(.5, .8, 32), ringM); ring4.rotation.x = -Math.PI / 2; ring4.position.set(XB(fa), .08, -4); SG.add(ring4);
    var ln = [], NL = [15, 8, 3, 8, 15].map(function (cnt, c) { var a = []; for (i = 0; i < cnt; i++) a.push(V(145 + c * 2, 4.85 + (i - (cnt - 1) / 2) * (cnt > 8 ? .55 : .85), 4)); return a; });
    var nIn = NL[0], nMid = NL[2], nOut = NL[4], NAV = [].concat.apply([], NL);
    var sg = new T.SphereGeometry(.24, 12, 8), nw = inst(sg, M.white, 46, SG), nm = inst(sg, M.org, 3, SG);
    NL[0].concat(NL[1], NL[3], NL[4]).forEach(function (p, q) { nw.setMatrixAt(q, _m.makeTranslation(p.x, p.y, p.z)); }); nMid.forEach(function (p, q) { nm.setMatrixAt(q, _m.makeTranslation(p.x, p.y, p.z)); });
    for (i = 0; i < 4; i++) NL[i].forEach(function (a) { NL[i + 1].forEach(function (p) { ln.push(a.x, a.y, a.z, p.x, p.y, p.z); }); });
    lineSeg(ln, 0x555555, SG, .35);
    var netP = inst(new T.SphereGeometry(.16, 8, 6), M.red, 8, SG);
    LU[3] = function (t) {  // 입자가 다섯 층을 0.8초에 지남. 막대는 왼→오로 자라고, 경보 시작 자리에 고리가 깜빡인다
      errM.count = Math.round(k01(t / (L.auto ? .9 : 3)) * P1.length); ring4.visible = errM.count > fa && (reduce || Math.floor(t * 4) % 2 === 0);
      var u = reduce ? 1 : (Math.max(0, t) % 1.2) / .8;
      for (var j = 0; j < 8; j++) {
        if (u >= 1) { netP.setMatrixAt(j, ZERO); continue; }
        var sgm = Math.min(3, Math.floor(u * 4)), pa = NL[sgm], pb = NL[sgm + 1];
        _p.lerpVectors(pa[j * 2 % pa.length], pb[j * 2 % pb.length], u * 4 - sgm); netP.setMatrixAt(j, _m.makeTranslation(_p.x, _p.y, _p.z));
      }
      netP.instanceMatrix.needsUpdate = true;
    };
    // 라벨 4개(나머지 둘은 카드 p.f로). 노드 구를 가리지 않게 노드 자리를 피할 점으로 준다
    var nav = function () { return NAV; };
    L.bars = [XB(0) - .1, 0, -4.1, XB(P1.length - 1) + .1, HB(Math.max.apply(null, P1.map(function (r) { return r[4]; }))), -3.9];
    ll("입력: 한 cycle 센서 z", "st", V(145, 9.3, 4), 3, null, nav); ll("다시 그린 값", "st", V(153, .2, 5), 3);  // 출력 층 아래(위는 임계값 라벨 자리)
    ll(two("임계값 " + thr.toFixed(3), " (", "정상 30 cycle 오차 99퍼센타일", ")"), "num two", V(160.5, 8.4, -4), 3);
    if (fa < P1.length) ll("경보 시작 " + P1[fa][0] + "%", "num", V(XB(fa), HB(P1[fa][4]) + .5, -4), 3, function () { return errM.count > fa; });
    grp();
    // 05 IQR: 규칙 그림(IQR5 = 설명용 예시, 실제 값 아님). 큐브 1개 = 범위 밖 센서 1개, 기둥 1개 = cycle 1개
    edges(box(6, 6, 3, M.glass, 186.5, 3, 0, SG));
    var tot = IQR5.reduce(function (a, c) { return a + c; }, 0), cubes = inst(new T.BoxGeometry(.94, .94, .94), WM, tot, SG), pre = [0], run = 0, alarmAt = -1, XC = function (q) { return 191.5 + q * 1.3; };
    n = 0;
    IQR5.forEach(function (c, q) {
      run = c >= 3 ? run + 1 : 0; if (run === 3 && alarmAt < 0) alarmAt = q;
      for (var l = 0; l < c; l++) { cubes.setMatrixAt(n, _m.makeTranslation(XC(q), .5 + l, 0)); cubes.setColorAt(n++, c >= 3 ? CR : C9); }
      pre.push(n);
    });
    var pl5 = box(13.4, .04, 2, REDG, XC(4.5), 2.5, 0, SG); pl5.add(new T.LineSegments(new T.EdgesGeometry(pl5.geometry), REDL));
    var ring5 = new T.Mesh(new T.RingGeometry(.8, 1.1, 32), ringM); ring5.rotation.x = -Math.PI / 2; ring5.position.set(XC(alarmAt), .08, 0); SG.add(ring5);
    LU[4] = function (t) {
      var nc = reduce ? IQR5.length : Math.max(0, Math.min(IQR5.length, Math.floor(t / (L.auto ? .1 : .15)) + 1));
      cubes.count = pre[nc]; L.alarm = nc > alarmAt && (reduce || Math.floor(t * 3) % 2 === 0); ring5.visible = L.alarm;
    };
    ll("설명용 예시, 실제 값 아님", "st", V(XC(2.5), 5.2, 0), 4);  // 먼저 놓는다(좁은 화면에서도 남게)
    ll(two("학습 엔진 처음 30 cycle", " · ", "정상 범위 잡기"), "st two", V(185, 6.2, 0), 4); ll("범위 밖 센서 3개", "st", V(XC(1.2), 3.1, 0), 4); ll("3 cycle 연속이면 경보", "st", V(XC(8), -1.3, 1), 4); ll("경보", "num", V(XC(alarmAt), IQR5[alarmAt] + .4, 0), 4, function () { return L.alarm; });
    grp();
    // 06 세 번 확인: FD001 RMSE 막대 3쌍(CHK3). test 쌍은 01과 같은 유리 상자 안
    var b6 = [];
    // 1100px 이하: 막대 숫자에서 HGB·Ridge 머리말이 빠지므로 색 뜻을 적은 범례 하나를 먼저 놓는다
    ll("FD001 RMSE(125 상한) · 빨강 HGB · 회색 Ridge", "num kp", V(233.2, 14.6, 0), 5, function () { return innerWidth <= 1100; });
    CHK3.forEach(function (r, k) {
      var x = 229 + k * 6;
      [[r[1], M.red, "HGB "], [r[2], BARG, "Ridge "]].forEach(function (v, j) {
        var h = v[0] / 20 * 10, o = bar(2, h, 2, v[1], x - 1.1 + j * 2.2, 0); if (j) edges(o); b6.push(o);
        ll("<i>" + v[2] + "</i>" + v[0].toFixed(2), "num sh" + (j ? "" : " cr"), V(x - 1.1 + j * 2.2, h + .4, 0), 5, function () { return o.scale.y > h * .98; }, j && function () { return []; });  // Ridge(더 높은 막대) 숫자는 겹치면 HGB 숫자 위로
      });
      ll(r[0].replace("(val)", "").replace(/^(.+)(\(.+\))$/, "<span>$1</span><span>$2</span>"), "ax bk two", V(x, -.9, 2.5), 5);  // 막대 앞 바닥(빨간 막대 위에 얹히면 대비가 모자람)
    });
    glassBox(5.6, 10.4, 3.2, 241, 5.2, 0, SG);
    LU[5] = function (t) { var D = (L.auto ? .6 : 1.5) / 6; b6.forEach(function (o, q) { grow(o, ease(k01((t - q * D) / D))); }); };
    ll("FD001 RMSE, 125 상한 기준", "st", V(235, 13, 0), 5, function () { return innerWidth > 1100; });
    var a0 = L.auto; LU.forEach(function (f) { f(99); }); L.auto = a0;  // 처음엔 모든 정거장을 끝 상태로
    // 정거장마다 재료를 따로 복사해 둔다(정거장 단위로 흐려지게). fitMat은 LU[0]이 색을 바꾸므로 그대로 쓴다
    LG.concat(SB).forEach(function (g) {
      var mp = new Map(); g.userData.mats = []; g.userData.o = 1;
      g.traverse(function (o) {
        if (!o.material) return; var m = o.material;
        if (m !== fitMat) { if (!mp.has(m)) mp.set(m, m.clone()); m = o.material = mp.get(m); }
        if (g.userData.mats.every(function (r) { return r.m !== m; })) g.userData.mats.push({ m: m, op: m.opacity, tr: m.transparent });
      });
    });
  }
  function camLearn(dur) { if (mode !== "learn") return; var b = L.step === 2 && L.b ? 6 : L.step, c = frame(LEARN_BOX[b], S.LEARN_CAM[L.step], S.LEARN_OFF); flyTo(c.tgt, c, dur); }
  // 단계를 바꾸면 그 정거장 애니메이션을 처음부터 다시 튼다. delay = 장이 넘어오는 동안 기다릴 시간(ms)
  // 정거장이 바뀌면: 이전 정거장이 200ms에 사라지고 다음 정거장이 300ms에 나타난다(시각은 아래 주석)
  S.setLearn = function (i, auto, delay) {
    var now = performance.now(), chg = i !== L.step;
    if (chg) { L.prev = L.step; L.tc = now; L.arr = false; }
    L.step = i; L.auto = !!auto; L.b = false; L.bm = false; L.delay = delay || 0; L.t0 = L.arr ? now + L.delay : now + 1e7;
    // 자동 재생: 이전 정거장 사라짐(200ms)과 카메라 이동(600ms)을 같이 시작하고, 다음 정거장은 520ms부터 230ms에 나타난다(750ms에 다 보임 → 그때 애니메이션 시작)
    // 직접 넘길 때: 이전 정거장이 다 사라진 뒤(200ms) 카메라가 출발한다(같이 출발하면 뒤로 갈 때 사라지는 정거장이 카드 쪽으로 들어온다)
    if (!chg) camLearn(auto ? 800 : 900);
    else if (auto) { L.tinAt = now + 520; camLearn(600); }  // 450ms에 띄우면 카메라가 덜 와서 다음 정거장이 카드 쪽에 걸쳐 보인다 → 520ms부터 230ms
    else { L.tinAt = 0; setTimeout(function () { if (L.step === i && mode === "learn") camLearn(700); }, 200); }
  };
  function setOp(g, o) {
    g.visible = o > 0; if (g.userData.o === o) return; g.userData.o = o;
    g.userData.mats.forEach(function (r) { var tr = r.tr || o < 1; r.m.opacity = r.op * o; if (r.m.transparent !== tr) { r.m.transparent = tr; r.m.needsUpdate = true; } });
  }
  function updLearn(now) {
    if (!L.arr && (L.tinAt ? now >= L.tinAt : !fly && !(now - L.tc < 300))) { L.arr = true; L.tin = now; L.t0 = now + L.delay + (L.tinAt ? 230 : 0); }
    var t = (now - L.t0) / 1000; LU[L.step](t);
    LG.forEach(function (g, i) { setOp(g, i === L.step ? (L.arr ? k01((now - L.tin) / (L.tinAt ? 230 : 300)) : 0) : i === L.prev ? 1 - k01((now - L.tc) / 200) : 0); });
    setOp(SB, L.step === 2 && L.b ? LG[2].userData.o : 0); if (L.step === 2 && L.b && !fly) LG[2].visible = false;  // 막대는 둘째 박자에서만(높이 0인 막대가 카드 뒤로 비친다)
    if (L.step === 2 && !L.b && !L.bm && (reduce || beatB(t) >= 0)) setB(true, L.auto ? 400 : 900);
  }

  // ---------- 카메라 (직접 만든 궤도 조작) ----------
  var orb = { tgt: new T.Vector3(), dist: 300, th: .5, ph: .95 }, fly = null, lim = { min: 40, max: 520 };
  function sph(off) { var d = Math.hypot(off[0], off[1], off[2]); return { dist: d, th: Math.atan2(off[0], off[2]), ph: Math.acos(off[1] / d) }; }
  function flyTo(tgt, s, dur) {
    if (reduce || dur === 0) { orb.tgt.set(tgt[0], tgt[1], tgt[2]); orb.dist = s.dist; orb.th = s.th; orb.ph = s.ph; fly = null; return; }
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
  // 인트로: 공정 순서(①→⑦)대로 구역을 2s씩 지나는 경로, 구간마다 1.1→1배로 다가감
  var introT0 = 0, INTRO_SEG = 10000 / 7;
  function introCam(now) {
    var n = Z.length, u = ((now - introT0) / INTRO_SEG) % n, i = Math.floor(u), f = u - i, j = (i + 1) % n;
    var e = ease(Math.min(1, f / .6));  // 구간의 60%는 이동, 남은 40%는 머묾
    var ta = i === 0 ? plane.position.clone() : new T.Vector3().fromArray(Z[i].pos);
    var tb = j === 0 ? plane.position.clone() : new T.Vector3().fromArray(Z[j].pos);
    var off = new T.Vector3().fromArray(Z[i].cam).lerp(new T.Vector3().fromArray(Z[j].cam), e).multiplyScalar(1.7 * (1.1 - .1 * f));
    var tg = ta.lerp(tb, e);
    camera.position.copy(tg).add(off); camera.lookAt(tg);
    var iz = e < .5 ? i : j; if (iz !== S.introZone) { S.introZone = iz; setFade(iz); }
  }

  // ---------- 라벨 ----------
  var zLabels = [], sLabels = {};
  function mkLabels() {
    Z.forEach(function (z, i) {
      var d = document.createElement("div"); d.className = "lbl"; d.textContent = "①②③④⑤⑥⑦"[i] + " " + z.name.replace("(시뮬레이션)", "");
      d.addEventListener("click", function () { S.onPick && S.onPick(i); }); layer.appendChild(d); zLabels.push(d);
    });
    sensorDots.forEach(function (s) { var d = document.createElement("div"); d.className = "lbl sen"; d.textContent = s.key; layer.appendChild(d); sLabels[s.key] = d; });
  }
  var v3 = new T.Vector3();
  function place(el, wp, av, how) {
    v3.copy(wp).project(camera);
    var w = host.clientWidth, h = host.clientHeight;
    if (v3.z > 1 || Math.abs(v3.x) > 1.1 || Math.abs(v3.y) > 1.1) { el.style.display = "none"; return; }
    var x = (v3.x + 1) / 2 * w, y = (1 - v3.y) / 2 * h, v3y = v3.y;
    el.style.display = ""; var hw = el.offsetWidth / 2, hh = el.offsetHeight;
    // 6장 이름표: 원래 자리(점 위 1.3)가 안내 줄에 막혔을 때의 다음 자리. wp = 점. ±1 = 점 바로 위, ±2 = 점 옆(−왼쪽, +오른쪽), ±3 = 점 아래
    if (how) { var ah = Math.abs(how); if (ah === 1) y -= 12; else if (ah === 2) { x += (how < 0 ? -1 : 1) * (hw + 14); y += hh / 2; } else y += 12 + hh; }
    // 이미 놓은 라벨과 겹치면 아래로 비킴
    // +37: 36이면 부동소수 오차로 다시 걸려 무한 반복된다
    // av(피할 점)가 있는 라벨은 그 점들에서 8px 넘게 떨어지도록 위로 올리고, 다른 라벨과 겹쳐도 위로 비킨다
    if (av) {
      var ap = av.map(function (p) { v3.copy(p).project(camera); return [(v3.x + 1) / 2 * w, (1 - v3.y) / 2 * h]; });
      for (var n3 = 0, hit = true; hit && n3 < 20; n3++) { hit = false; ap.forEach(function (a) { if (a[0] > x - hw - 8 && a[0] < x + hw + 8 && a[1] > y - hh - 8 && a[1] < y + 8) { y = a[1] - 9; hit = true; } }); }
    }
    for (var k = 0, n = 0; k < placed.length && n < 50; k++) {
      var q = placed[k]; if (Math.abs(q[0] - x) >= q[2] + hw) continue;
      if (!pgMode) { if (Math.abs(q[1] - y) < 36) { y = q[1] + 37; k = -1; n++; } }  // 2·3장: 예전 그대로
      else if (y - hh < q[1] + 8 && y > q[1] - q[3] - 8) { y = av ? q[1] - q[3] - 9 : q[1] + hh + 9; k = -1; n++; }  // 4·5장: 라벨끼리 8px 넘게 띄움
    }
    // 화면 밖이거나 글·조작부(제목·탭·문장·설명 묶음·버튼·장 번호·점 메뉴)와 겹치면 띄우지 않음
    // 04·05 라벨: 장 번호(pager)와 겹치면 숨기지 않고 그 위로 올린다. 축 눈금(.ax)은 그대로 둔다
    var pm = 10;
    if (pgMode && pgBlk && x + hw > pgBlk[0] - pm && x - hw < pgBlk[2] + pm && y > pgBlk[1] - pm && y - hh < pgBlk[3] + pm) {
      if (pgMode === 2) { el.style.display = "none"; return; }  // 축 눈금이 장 번호 글자 위에 얹히면 숨김
      y = pgBlk[1] - pm;  // 올린 자리에 다른 라벨이 있으면 그 위로 한 칸씩 더 올림
      for (var k2 = 0, n2 = 0; k2 < placed.length && n2 < 50; k2++) { var q2 = placed[k2]; if (Math.abs(q2[0] - x) < (q2[2] + hw) && y - hh < q2[1] + 8 && y > q2[1] - q2[3] - 8) { y = q2[1] - q2[3] - 9; k2 = -1; n2++; } }
    }
    if (pgMode && !el.classList.contains("kp") && Math.abs(y - (1 - v3y) / 2 * h) > 60) { el.style.display = "none"; return; }  // 4·5장: 밀려서 제자리에서 60px 넘게 벗어난 라벨은 엉뚱한 물체를 가리키므로 숨김
    var bm = el.classList.contains("l6") ? 8 : 6;  // 6장 이름표는 3D 상자 안 안내 줄과 8px 넘게 띄운다
    var hide = x - hw < 0 || x + hw > w || y - hh < 0 || y > h || blocks.some(function (r) { if (pgMode && r === pgBlk) return false; return x + hw > r[0] - bm && x - hw < r[2] + bm && y > r[1] - bm && y - hh < r[3] + bm; });
    if (hide) { el.style.display = "none"; return; }
    placed.push([x, y, hw, hh]); el.style.left = x + "px"; el.style.top = y + "px";
  }
  var placed = [], pgMode = 0, pgBlk = null;
  var blocks = [], BLOCK = "h1,h2,.eng,.site-tag,.facts li,.btns,.tabs,.strip li,.info,.zoom,.ex-btns,.src3,.intro-src,.ov6";
  function updLabels() {
    placed = []; blocks = [];
    var hr = host.getBoundingClientRect(), add = function (e) { var r = e.getBoundingClientRect(); if (r.width) blocks.push([r.left - hr.left, r.top - hr.top, r.right - hr.left, r.bottom - hr.top]); };
    host.parentNode.querySelectorAll(BLOCK).forEach(add); ["#pager", ".quick", "#hd"].forEach(function (q) { var e = document.querySelector(q); if (e) add(e); if (q === "#pager") pgBlk = blocks[blocks.length - 1]; });
    var site = mode === "site" || mode === "intro";
    zLabels.forEach(function (d, i) {
      var show = mode === "site" || (mode === "intro" && S.introZone === i);
      if (!show) { d.style.display = "none"; return; }
      var p = i === 0 ? plane.position.clone().add(new T.Vector3(0, 4, 0)) : new T.Vector3(Z[i].pos[0], Z[i].pos[1] + 16, Z[i].pos[2]);
      if (i === 4) p.x += 8; if (i === 3) p.x -= 8;
      place(d, p); d.classList.toggle("sel", S.zone === i);
    });
    sensorDots.forEach(function (s) {
      var d = sLabels[s.key];
      if (mode !== "engine" || modSel === "전체" || s.mod !== modSel) { d.style.display = "none"; return; }
      s.m.getWorldPosition(v3); place(d, v3.clone().add(new T.Vector3(0, .25, 0)));
    });
    if (!site) zLabels.forEach(function (d) { d.style.display = "none"; });
    dyn.forEach(function (o) { if (o.m !== mode || !o.show()) { o.el.style.display = "none"; return; } pgMode = o.ax ? 2 : 1; place(o.el, typeof o.pos === "function" ? o.pos() : o.pos, o.av && o.av());
      for (var hw2 = 1; o.alt && o.el.style.display === "none" && hw2 <= 3; hw2++) place(o.el, o.alt(), null, hw2 * o.side); });  // r5: 위 자리가 안내 줄에 막히면(3D 상자가 낮을 때) 점 아래로
    pgMode = 0;
  }

  // ---------- 조작 ----------
  var drag = null, ray = new T.Raycaster(), ndc = new T.Vector2();
  function bindInput(cv) {
    var pts = {}, pinch = 0;
    function gap() { var p = Object.keys(pts).map(function (k) { return pts[k]; }); return Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]); }
    cv.addEventListener("pointerdown", function (e) {
      if (mode === "intro") return; pts[e.pointerId] = [e.clientX, e.clientY];
      if (mode === "rul") { R6.spin = false; R6.turn = null; }  // 조작하면 자동 회전이 멈춘다
      if (Object.keys(pts).length === 2) { drag = null; pinch = gap(); return; }
      drag = { x: e.clientX, y: e.clientY, moved: false }; cv.setPointerCapture(e.pointerId); S.onUser && S.onUser();
    });
    ["pointerup", "pointercancel"].forEach(function (ev) { cv.addEventListener(ev, function (e) { delete pts[e.pointerId]; pinch = 0; }); });
    cv.addEventListener("pointermove", function (e) {
      if (pts[e.pointerId]) pts[e.pointerId] = [e.clientX, e.clientY];
      // 두 손가락 핀치 = 확대·축소
      if (pinch && Object.keys(pts).length === 2) { var g = gap(); fly = null; orb.dist = Math.max(lim.min, Math.min(lim.max, orb.dist * pinch / g)); pinch = g; return; }
      if (!drag) {
        if (mode === "site") { var hit = hitZone(e); cv.style.cursor = hit >= 0 ? "pointer" : "grab"; }
        if (mode === "flow") cv.style.cursor = hitSensor(e) ? "pointer" : "grab";
        return;
      }
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
      fly = null; orb.th -= dx * .005; orb.ph = Math.max(.15, Math.min(1.45, orb.ph - dy * .005)); drag.x = e.clientX; drag.y = e.clientY;
    });
    cv.addEventListener("pointerup", function (e) {
      if (drag && !drag.moved && mode === "site") { var z = hitZone(e); if (z >= 0 && S.onPick) S.onPick(z); }
      if (drag && !drag.moved && mode === "flow") { var sk = hitSensor(e); if (sk && S.onSensor) S.onSensor(sk); }  // 04: 센서 점 클릭
      drag = null;
    });
  }
  function setRay(e) {
    var r = renderer.domElement.getBoundingClientRect();
    ndc.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
    ray.setFromCamera(ndc, camera);
  }
  function hitZone(e) { setRay(e); var h = ray.intersectObjects(pick, false); return h.length ? h[0].object.userData.zone : -1; }
  function hitSensor(e) { setRay(e); var h = ray.intersectObjects(senPick, false); return h.length ? h[0].object.userData.key : null; }

  // ---------- 공개 함수 ----------
  S.init = function () {
    renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    camera = new T.PerspectiveCamera(40, 16 / 9, .5, 3000);
    layer = document.createElement("div"); layer.className = "lbl-layer";
    buildSite(); buildEngine(); buildFlow(); buildLearn(); mkLabels(); bindInput(renderer.domElement);
    // 6장 센서 점 이름(번호만. 센서 이름은 가정이라 적지 않는다)
    [["sensor_11 Ps30", "센서 11 (고압 압축기)", -1], ["sensor_4 T50", "센서 4 (터빈)", 1]].forEach(function (a) {
      var sd = sensorDots.filter(function (s) { return s.key === a[0]; })[0];
      lab("rul", a[1], "st l6 kp", function () { sd.m.getWorldPosition(_d); _d.y += 1.3; return _d; }, function () { return sd.m.visible && !R6.sl && !R6.back; }).alt = function () { sd.m.getWorldPosition(_d); return _d; }; dyn[dyn.length - 1].side = a[2];  // 이름표는 엔진 위로 띄운다(엔진을 가리지 않게). 물러난 요약 화면에서는 숨긴다
    });
    window.addEventListener("resize", S.resize);
    introT0 = performance.now();
    renderer.setAnimationLoop(loop);
  };
  S.attach = function (stage, m) {
    host = stage; mode = m; stage.appendChild(renderer.domElement); stage.appendChild(layer);
    renderer.domElement.style.opacity = ""; R6.sl = R6.turn = null; orb.rul = orb.rul && m === "rul"; rulDots();
    // 04는 3장 엔진을 그대로 옮겨 쓴다(분해 0, 강조 끔). 다른 장으로 가면 제자리로
    var fl = m === "flow"; (fl ? flowScene : engScene).add(eng); eng.position.x = fl ? -30 : 0; eng.visible = true;
    if (fl) { lim = { min: 15, max: 220 }; hilite(null); }
    if (m === "learn") lim = { min: 15, max: 200 };
    S.resize();
    if (m === "intro") { introT0 = performance.now(); S.introZone = -1; ring.visible = false; }
    if (m === "site") { lim = { min: 40, max: 800 }; setFade(S.zone == null ? -1 : S.zone); if (S.zone == null) S.overview(0); }
    if (m === "engine") { lim = { min: 8, max: 100 }; S.setModule(modSel, 0); }
    if (m === "rul") { lim = { min: 14, max: 40 }; hilite(null); camRul(0); }
  };
  S.detach = function () { mode = null; };
  S.resize = function () {
    if (!host) return; var w = host.clientWidth, h = host.clientHeight; renderer.setSize(w, h); camera.aspect = w / h;
    // 글 놓이는 구역을 비움: 인트로는 물체를 오른쪽으로, 02·03은 물체 중심을 y≈560으로
    if (mode === "intro") camera.setViewOffset(w, h, -w * .17, 0, w, h);
    else if (mode === "engine") camera.setViewOffset(w, h, w * S.ENG_OFF[0], h * S.ENG_OFF[1], w, h);
    else if (mode === "flow") camera.setViewOffset(w, h, w * S.FLOW_OFF[0], h * S.FLOW_OFF[1], w, h);
    else if (mode === "learn") camera.setViewOffset(w, h, w * S.LEARN_OFF[0], h * S.LEARN_OFF[1], w, h);
    else if (mode === "rul") camera.clearViewOffset();  // 6장: 3D 상자 한가운데
    else camera.setViewOffset(w, h, w * S.SITE_OFF[0], h * S.SITE_OFF[1], w, h);
    camera.updateProjectionMatrix();
    camFlow(0); camLearn(0); camRul(0);  // 04·05·06은 창 크기가 바뀌면 다시 맞춘다
  };
  // 화면 가운데에서 물체를 옮기는 비율(글 놓이는 자리를 비움). 값은 1440×900 캡처로 맞춤
  S.SITE_OFF = [.18, -.22]; S.ENG_OFF = [.17, -.14]; S.ENG_DIST = [58, 80]; S.OV = { tgt: [0, 0, -15], dist: 760, th: .15, ph: .9 };
  S.overview = function (dur) { S.zone = null; setFade(-1); ring.visible = false; flyTo(S.OV.tgt, S.OV, dur); };
  S.focusZone = function (i, dur) {
    S.zone = i; var z = Z[i]; setFade(i);
    var tgt = i === 0 ? [plane.position.x, plane.position.y, plane.position.z] : z.pos;
    ring.visible = i !== 0; if (i !== 0) ring.position.set(z.pos[0], .4, z.pos[2]);
    flyTo(tgt, sph(z.cam.map(function (v) { return v * 1.5; })), dur == null ? 1000 : dur);
  };
  S.setModule = function (key, dur) {
    modSel = key; hilite(key === "전체" ? null : key);
    var x = key === "전체" ? -1.5 : { "팬": -6, "저압 압축기": -4.5, "고압 압축기": -2, "연소기": .3, "터빈": 2.8 }[key] + (explodeTo ? EXPLODE[key] : 0);
    flyTo([x, 0, 0], key === "전체" ? { dist: explodeTo ? S.ENG_DIST[1] : S.ENG_DIST[0], th: .55, ph: 1.15 } : { dist: 46, th: .45, ph: 1.12 }, dur == null ? 1000 : dur);
  };
  S.explode = function (on) { explodeTo = on ? 1 : 0; S.setModule(modSel); };
  S.zoom = function (dir) { fly = null; if (mode === "rul") R6.spin = false; var n = orb.dist * (dir > 0 ? 1.2 : 1 / 1.2); orb.dist = Math.max(lim.min, Math.min(lim.max, n)); };
  // Ctrl+휠·핀치: 연속 확대·축소 (휠 단독은 장 넘김)
  S.wheel = function (dy) { if (!mode || mode === "intro") return; fly = null; if (mode === "rul") R6.spin = false; orb.dist = Math.max(lim.min, Math.min(lim.max, orb.dist * Math.exp(dy * .002))); };
  // 장면 ↔ 패널 연결선용(r1): 지금 단계 물체 묶음의 화면 상자 [왼, 위, 오, 아래]px. 3장은 고른 모듈의 가운데 점(전체 = 엔진 상자)
  S.objBox = function () {
    if (mode === "flow") return boxPx(flowBox(), camera);
    if (mode === "learn") return boxPx(LEARN_BOX[L.step === 2 && L.b ? 6 : L.step], camera);
    if (mode !== "engine") return null;
    if (modSel === "전체") { var b = new T.Box3().setFromObject(eng); return boxPx([b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z], camera); }
    var x = { "팬": -6, "저압 압축기": -4.5, "고압 압축기": -2, "연소기": .3, "터빈": 2.8 }[modSel] + (explodeTo ? EXPLODE[modSel] : 0);
    return boxPx([x, 0, 0, x, 0, 0], camera);
  };
  // 검증용: 화면 좌표(px)로 엔진 외곽·구역 라벨·관제탑·격납고 지붕 꼭대기
  S.debug = function () {
    function scr(v) { var q = v.clone().project(camera); return [Math.round((q.x + 1) / 2 * host.clientWidth), Math.round((1 - q.y) / 2 * host.clientHeight)]; }
    var o = {};
    if (mode === "flow" || mode === "learn") {
      // 지금 단계 물체 묶음의 화면 상자(px), 글 없는 칸(px), 보이는 라벨, 마지막 프레임의 그리기 호출·삼각형 수
      var fw = mode === "flow"; o.step = (fw ? F.step : L.step) + 1; o.beatB = !fw && L.b;
      o.box = boxPx(fw ? flowBox() : LEARN_BOX[L.step === 2 && L.b ? 6 : L.step], camera).map(Math.round); o.free = freeRect(); o.pager = pagerRect(); o.forbid = forbid();
      // 보이는 물체별 화면 상자(장 번호 금지 사각형·왼쪽 24px 판정용). 5장은 투명도 0.05 이상인 정거장만 센다
      o.objs = (fw ? flowObjs() : LG.map(function (g, i) { return g.userData.o >= .05 ? LEARN_BOX[i === 2 && L.b ? 6 : i] : null; }).filter(Boolean)).map(function (b) { return boxPx(b, camera).map(Math.round); });
      if (fw && F.step > 0) {
        o.ribPx = boxPx(RIB[F.kind].box, camera).map(Math.round);
        // 리본 점 가운데 설명 카드와 가로로 겹치는 점들의 가장 아래 y(없으면 null): 카드 top − 16보다 위여야 한다
        var inf = host.parentNode.querySelector(".fit:not(.old2d) > .info"), yb = null;
        RIB[F.kind].pts.forEach(function (ps) { ps.slice(0, Math.floor(F.rib)).forEach(function (pt) { var q = scr(pt); if (q[0] >= inf.offsetLeft && q[0] <= inf.offsetLeft + inf.offsetWidth && q[0] <= host.clientWidth) yb = Math.max(yb === null ? -1e9 : yb, q[1]); }); });
        o.ribCardY = yb;
      }
      if (!fw) { o.fade = LG.map(function (g) { return +g.userData.o.toFixed(2); }); o.arr = L.arr; o.vis = LG.map(function (g, i) { return g.userData.o >= .05 ? boxPx(LEARN_BOX[i], camera).map(Math.round) : null; }); if (L.step === 3) o.bars = boxPx(L.bars, camera).map(Math.round); }
      else if (F.step === 5) o.out = outM.map(function (m) { return scr(m.position); });
      o.cam = { dist: +orb.dist.toFixed(1), tgt: orb.tgt.toArray().map(function (v) { return +v.toFixed(1); }), th: orb.th, ph: orb.ph };
      o.labels = dyn.filter(function (d) { return d.el.style.display !== "none"; }).map(function (d) { var r = d.el.getBoundingClientRect(); return [d.el.textContent, Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; });
      o.draw = { calls: renderer.info.render.calls, triangles: renderer.info.render.triangles };
      if (fw) { o.pile = F.pile; o.rib = Math.floor(F.rib); o.kind = F.kind; o.sel = F.sel; o.sensors = {}; sensorDots.forEach(function (sd, k) { o.sensors[sd.key] = scr(dotW[k]); }); }
    } else if (mode === "engine" || mode === "rul") {
      if (mode === "rul") { o.cam = { dist: +orb.dist.toFixed(1), th: +orb.th.toFixed(3) }; o.draw = { calls: renderer.info.render.calls, triangles: renderer.info.render.triangles }; o.dots = sensorDots.filter(function (s) { return s.m.visible; }).map(function (s) { return s.key; }); o.x = +eng.position.x.toFixed(2); }
      var b = new T.Box3().setFromObject(eng), xs = [], ys = [];
      [b.min.x, b.max.x].forEach(function (x) { [b.min.y, b.max.y].forEach(function (y) { [b.min.z, b.max.z].forEach(function (z) { var p = scr(new T.Vector3(x, y, z)); xs.push(p[0]); ys.push(p[1]); }); }); });
      o.engine = [Math.min.apply(null, xs), Math.min.apply(null, ys), Math.max.apply(null, xs), Math.max.apply(null, ys)];
    } else {
      o.labels = zLabels.map(function (d) { if (d.style.display === "none") return null; var r = d.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; });
      o.tower = scr(new T.Vector3(TOWER[0], 15, TOWER[1])); o.hangarTop = Math.min.apply(null, [-28, 0, 28].map(function (dz) { return scr(new T.Vector3(Z[2].pos[0], HANGAR_TOP, Z[2].pos[2] + dz))[1]; }));
    }
    return o;
  };

  var lastExp = 0;
  function loop() {
    if (!mode || !host || (mode === "rul" && R6.hold)) return;
    var dt = Math.min(.05, clock.getDelta()), now = performance.now(), tt = now / 1000;
    // 비행기 순환 경로
    var a = tt / 26 * Math.PI * 2, px = -20 + Math.cos(a) * 135, pz = -150 + Math.sin(a) * 25, py = 32 + Math.sin(a) * 10;
    var a2 = a + .02, nx = -20 + Math.cos(a2) * 135, nz = -150 + Math.sin(a2) * 25, ny = 32 + Math.sin(a2) * 10;
    plane.position.set(px, py, pz); plane.lookAt(nx, ny, nz); plane.rotateY(-Math.PI / 2); plane.rotateX(.18);
    plane.userData.fans.forEach(function (f) { f.rotation.x += dt * 25; });
    // 사이클마다 한 줄: 1.5초마다 펄스 하나
    pulseT += dt;
    if (pulseT > 1.5) { pulseT = 0; var free = pulses.find(function (p) { return p.t < 0; }); if (free) { free.t = 0; free.from = plane.position.clone(); } }
    var dishP = new T.Vector3(-140, 24, -35);
    pulses.forEach(function (p) {
      if (p.t < 0) { p.m.visible = false; return; }
      p.t += dt / 1.3; var k = Math.min(1, p.t), mid = p.from.clone().lerp(dishP, .5); mid.y += 30;
      var q = p.from.clone().multiplyScalar((1 - k) * (1 - k)).add(mid.multiplyScalar(2 * k * (1 - k))).add(dishP.clone().multiplyScalar(k * k));
      p.m.position.copy(q); p.m.visible = true;
      if (k >= 1) { p.t = -1; screens.forEach(function (s) { s.material.emissiveIntensity = .9; }); }
    });
    screens.forEach(function (s) { s.material.emissiveIntensity = Math.max(.25, s.material.emissiveIntensity - dt * 1.2); });
    // 운반 트럭
    var u = (tt / 34) % 1, tp = truckCurve.getPointAt(u), tn = truckCurve.getPointAt((u + .002) % 1);
    truck.position.copy(tp); truck.lookAt(tn.x, tp.y, tn.z);
    // 천장 크레인·호이스트·시험 엔진·밸런싱 팬
    crane.position.x = -30 + (Math.sin(tt * .35) + 1) * 50;
    var hy = 3.1 + (Math.sin(tt * .8) + 1) * 1.2; hoistEng.userData.engine.position.y = hy; S.hoistCable.scale.y = Math.max(.1, 15 - hy - 3); S.hoistCable.position.y = 18 - (15 - hy - 3) / 2;
    testFan.rotation.y += dt * 30; binFan.rotation.x += dt * 1.5;
    blink.forEach(function (b, i) { b.visible = ((Math.floor(tt * 2) + i) % 6) !== 0; });
    cars.forEach(function (c, i) { c.position.x += dt * (i % 2 ? -14 : 14); if (c.position.x > 250) c.position.x = -250; if (c.position.x < -250) c.position.x = 250; });
    if (ring.visible) ring.material.opacity = .55 + .35 * Math.sin(tt * 4);
    if (S.zone === 0 && mode === "site" && !fly && !drag) orb.tgt.lerp(plane.position, .08);
    // 엔진 회전·분해
    shaftsLP.forEach(function (g) { g.rotation.x += dt * 2.2; }); shaftsHP.forEach(function (g) { g.rotation.x += dt * 4.5; });
    if (explodeK !== explodeTo) {
      var step = reduce ? 1 : dt / 2; explodeK = explodeTo > explodeK ? Math.min(explodeTo, explodeK + step) : Math.max(explodeTo, explodeK - step);
    }
    var ek = mode === "flow" || mode === "rul" ? 0 : ease(explodeK);  // 04·06에서는 늘 조립 상태
    if (mode === "rul") {
      if (R6.spin && !drag && !fly && !reduce) orb.th += dt * .105;  // 6°/초 자동 회전
      if (R6.turn) { var kt = Math.min(1, (now - R6.turn.t0) / 800), off = .6 * Math.sin(Math.PI * ease(kt)); orb.th += off - R6.turn.o; R6.turn.o = off; if (kt >= 1) R6.turn = null; }
      if (R6.sl) {
        var ks = now - R6.sl.t0, ke = ks < 250 ? ks / 250 : ease(Math.min(1, (ks - 250) / 350));
        eng.position.x = ks < 250 ? 16 * R6.sl.dir * ke : -16 * R6.sl.dir * (1 - ke); renderer.domElement.style.opacity = ks < 250 ? 1 - ke : ke;
        if (ks >= 600) { eng.position.x = 0; renderer.domElement.style.opacity = ""; R6.sl = null; }
      }
      sensorDots.forEach(function (s) { if (s.ring && s.ring.visible) s.ring.quaternion.copy(camera.quaternion); });
    }
    engShadow.position.x = eng.position.x - 1;
    Object.keys(EXPLODE).forEach(function (k) { engMods[k].position.x = EXPLODE[k] * ek; });
    nacelle.position.z = -9 * ek; nacelle.material.opacity = .2 - .08 * ek;
    if (mode === "intro" && !reduce) introCam(now); else applyOrb();
    if (mode === "flow") updFlow(dt, now); else if (mode === "learn") updLearn(now);
    renderer.render(mode === "engine" || mode === "rul" ? engScene : mode === "flow" ? flowScene : mode === "learn" ? learnScene : siteScene, camera);
    updLabels();
  }
})();
