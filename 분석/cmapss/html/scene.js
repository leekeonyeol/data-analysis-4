// 3D: three.js 렌더러 하나를 01 인트로 배경(공정 순서대로 나는 카메라)·02 정비 기지(조작)·03 엔진 해부가 옮겨 쓴다.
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
  var eng, engMods = {}, engBase = {}, shaftsLP = [], shaftsHP = [], sensorDots = [], explodeK = 0, explodeTo = 0, nacelle, modSel = "전체";
  function buildEngine() {
    engScene = new T.Scene(); engScene.background = new T.Color(0x000000); lights(engScene);
    var fl = new T.Mesh(new T.PlaneGeometry(200, 200), M.ground); fl.rotation.x = -Math.PI / 2; fl.position.y = -5.2; engScene.add(fl);
    var grid = new T.GridHelper(80, 40, 0x333333, 0x2a2a2a); grid.position.y = -5.15; engScene.add(grid);
    eng = new T.Group(); engScene.add(eng);
    function mod(k) { var g = new T.Group(); g.userData.key = k; eng.add(g); engMods[k] = g; engBase[k] = 0; return g; }
    function ax(geo, m, x, p) { var o = new T.Mesh(geo, m); o.rotation.z = Math.PI / 2; o.position.x = x; p.add(o); return o; }
    var fan = mod("팬"), compL = mod("저압 압축기"), compH = mod("고압 압축기"), comb = mod("연소기"), turb = mod("터빈");
    var mm = function () { return M.metal.clone(); }, dm = function () { return M.dark.clone(); };
    // 팬·바이패스
    nacelle = ax(new T.CylinderGeometry(3.55, 3.3, 9.5, 40, 1, true), std(0x999999, { transparent: true, opacity: .2, side: T.DoubleSide, metalness: .3 }), -2.6, fan);
    nacelle.add(new T.LineSegments(new T.EdgesGeometry(new T.CylinderGeometry(3.55, 3.3, 9.5, 16, 1, true), 1), EDGE));
    var spin = ax(new T.ConeGeometry(.85, 1.6, 24), mm(), -7.6, fan); spin.rotation.z = Math.PI / 2;
    var fanRot = new T.Group(); fanRot.position.x = -6.6; fan.add(fanRot); shaftsLP.push(fanRot);
    ax(new T.CylinderGeometry(.9, .9, .7, 24), mm(), 0, fanRot);
    for (var i = 0; i < 22; i++) { var piv = new T.Group(); piv.rotation.x = i / 22 * Math.PI * 2; var bl = new T.Mesh(new T.BoxGeometry(.5, 2.5, .12), mm()); bl.position.y = 2.1; bl.rotation.y = .5; piv.add(bl); fanRot.add(piv); }
    ax(new T.CylinderGeometry(1.75, 1.55, 6, 32, 1, true), std(0x777777, { transparent: true, opacity: .35, side: T.DoubleSide }), -3.1, fan);
    // 압축기 (LPC 3단 + HPC 8단)
    var lpc = new T.Group(); compL.add(lpc); shaftsLP.push(lpc);
    for (var a = 0; a < 3; a++) ax(new T.CylinderGeometry(1.5, 1.5, .2, 28), mm(), -5.4 + a * .45, lpc);
    var hpc = new T.Group(); compH.add(hpc); shaftsHP.push(hpc);
    for (var h = 0; h < 8; h++) ax(new T.CylinderGeometry(1.3 - h * .05, 1.3 - h * .05, .18, 28), mm(), -3.8 + h * .42, hpc);
    ax(new T.CylinderGeometry(.85, .6, 3.4, 24), dm(), -2.2, hpc);
    // 연소기
    var tor = new T.Mesh(new T.TorusGeometry(1.05, .38, 14, 32), std(0xb0b0b0, { metalness: .5, roughness: .4 })); tor.rotation.y = Math.PI / 2; tor.position.x = .3; comb.add(tor);
    for (var c = 0; c < 10; c++) { var can = new T.Mesh(new T.CylinderGeometry(.12, .12, .9, 8), dm()); can.rotation.z = Math.PI / 2; var a2 = c / 10 * Math.PI * 2; can.position.set(.3, Math.cos(a2) * 1.05, Math.sin(a2) * 1.05); comb.add(can); }
    // 터빈 (HPT 2단 + LPT 4단) + 노즐
    var hpt = new T.Group(); turb.add(hpt); shaftsHP.push(hpt);
    for (var t = 0; t < 2; t++) ax(new T.CylinderGeometry(1.05, 1.05, .22, 28), mm(), 1.2 + t * .4, hpt);
    var lpt = new T.Group(); turb.add(lpt); shaftsLP.push(lpt);
    for (var l = 0; l < 4; l++) ax(new T.CylinderGeometry(1.25 + l * .12, 1.25 + l * .12, .22, 28), mm(), 2.2 + l * .42, lpt);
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
      sensorDots.push({ key: k, mod: SP[k][0], m: d });
    });
    eng.position.y = 0;
  }
  var EXPLODE = { "팬": -5.2, "저압 압축기": -2.8, "고압 압축기": -.6, "연소기": 1.4, "터빈": 3.8 };
  function hilite(key) {
    Object.keys(engMods).forEach(function (k) {
      engMods[k].traverse(function (o) { if (o.isMesh && o.material !== M.red && o.material.emissive) { o.material.emissive.setHex(k === key ? RED : 0x000000); o.material.emissiveIntensity = k === key ? .35 : 0; } });
    });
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
    layer = document.createElement("div"); layer.className = "lbl-layer";
    Z.forEach(function (z, i) {
      var d = document.createElement("div"); d.className = "lbl"; d.textContent = "①②③④⑤⑥⑦"[i] + " " + z.name.replace("(시뮬레이션)", "");
      d.addEventListener("click", function () { S.onPick && S.onPick(i); }); layer.appendChild(d); zLabels.push(d);
    });
    sensorDots.forEach(function (s) { var d = document.createElement("div"); d.className = "lbl sen"; d.textContent = s.key; layer.appendChild(d); sLabels[s.key] = d; });
  }
  var v3 = new T.Vector3();
  function place(el, wp) {
    v3.copy(wp).project(camera);
    var w = host.clientWidth, h = host.clientHeight;
    if (v3.z > 1 || Math.abs(v3.x) > 1.1 || Math.abs(v3.y) > 1.1) { el.style.display = "none"; return; }
    var x = (v3.x + 1) / 2 * w, y = (1 - v3.y) / 2 * h;
    el.style.display = ""; var hw = el.offsetWidth / 2, hh = el.offsetHeight;
    // 이미 놓은 라벨과 겹치면 아래로 비킴
    // +37: 36이면 부동소수 오차로 다시 걸려 무한 반복된다
    for (var k = 0, n = 0; k < placed.length && n < 50; k++) { var q = placed[k]; if (Math.abs(q[0] - x) < (q[2] + hw) && Math.abs(q[1] - y) < 36) { y = q[1] + 37; k = -1; n++; } }
    // 화면 밖이거나 글·조작부(제목·탭·문장·설명 묶음·버튼·장 번호·점 메뉴)와 겹치면 띄우지 않음
    var hide = x - hw < 0 || x + hw > w || y - hh < 0 || y > h || blocks.some(function (r) { return x + hw > r[0] - 6 && x - hw < r[2] + 6 && y > r[1] - 6 && y - hh < r[3] + 6; });
    if (hide) { el.style.display = "none"; return; }
    placed.push([x, y, hw]); el.style.left = x + "px"; el.style.top = y + "px";
  }
  var placed = [];
  var blocks = [], BLOCK = "h1,h2,.eng,.site-tag,.facts li,.btns,.tabs,.strip li,.info,.zoom,.ex-btns,.src3,.intro-src";
  function updLabels() {
    placed = []; blocks = [];
    var hr = host.getBoundingClientRect(), add = function (e) { var r = e.getBoundingClientRect(); if (r.width) blocks.push([r.left - hr.left, r.top - hr.top, r.right - hr.left, r.bottom - hr.top]); };
    host.parentNode.querySelectorAll(BLOCK).forEach(add); ["#pager", ".quick", "#hd"].forEach(function (q) { var e = document.querySelector(q); if (e) add(e); });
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
  }

  // ---------- 조작 ----------
  var drag = null, ray = new T.Raycaster(), ndc = new T.Vector2();
  function bindInput(cv) {
    var pts = {}, pinch = 0;
    function gap() { var p = Object.keys(pts).map(function (k) { return pts[k]; }); return Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]); }
    cv.addEventListener("pointerdown", function (e) {
      if (mode === "intro") return; pts[e.pointerId] = [e.clientX, e.clientY];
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
        return;
      }
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
      fly = null; orb.th -= dx * .005; orb.ph = Math.max(.15, Math.min(1.45, orb.ph - dy * .005)); drag.x = e.clientX; drag.y = e.clientY;
    });
    cv.addEventListener("pointerup", function (e) {
      if (drag && !drag.moved && mode === "site") { var z = hitZone(e); if (z >= 0 && S.onPick) S.onPick(z); }
      drag = null;
    });
  }
  function hitZone(e) {
    var r = renderer.domElement.getBoundingClientRect();
    ndc.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
    ray.setFromCamera(ndc, camera); var h = ray.intersectObjects(pick, false);
    return h.length ? h[0].object.userData.zone : -1;
  }

  // ---------- 공개 함수 ----------
  S.init = function () {
    renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    camera = new T.PerspectiveCamera(40, 16 / 9, .5, 3000);
    buildSite(); buildEngine(); mkLabels(); bindInput(renderer.domElement);
    window.addEventListener("resize", S.resize);
    introT0 = performance.now();
    renderer.setAnimationLoop(loop);
  };
  S.attach = function (stage, m) {
    host = stage; mode = m; stage.appendChild(renderer.domElement); stage.appendChild(layer); S.resize();
    if (m === "intro") { introT0 = performance.now(); S.introZone = -1; ring.visible = false; }
    if (m === "site") { lim = { min: 40, max: 800 }; setFade(S.zone == null ? -1 : S.zone); if (S.zone == null) S.overview(0); }
    if (m === "engine") { lim = { min: 8, max: 100 }; S.setModule(modSel, 0); }
  };
  S.detach = function () { mode = null; };
  S.resize = function () {
    if (!host) return; var w = host.clientWidth, h = host.clientHeight; renderer.setSize(w, h); camera.aspect = w / h;
    // 글 놓이는 구역을 비움: 인트로는 물체를 오른쪽으로, 02·03은 물체 중심을 y≈560으로
    if (mode === "intro") camera.setViewOffset(w, h, -w * .17, 0, w, h);
    else if (mode === "engine") camera.setViewOffset(w, h, w * S.ENG_OFF[0], h * S.ENG_OFF[1], w, h);
    else camera.setViewOffset(w, h, w * S.SITE_OFF[0], h * S.SITE_OFF[1], w, h);
    camera.updateProjectionMatrix();
  };
  // 화면 가운데에서 물체를 옮기는 비율(글 놓이는 자리를 비움). 값은 1440×900 캡처로 맞춤
  S.SITE_OFF = [.18, -.22]; S.ENG_OFF = [.11, -.13]; S.ENG_DIST = [58, 80]; S.OV = { tgt: [0, 0, -15], dist: 760, th: .15, ph: .9 };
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
  S.zoom = function (dir) { fly = null; var n = orb.dist * (dir > 0 ? 1.2 : 1 / 1.2); orb.dist = Math.max(lim.min, Math.min(lim.max, n)); };
  // Ctrl+휠·핀치: 연속 확대·축소 (휠 단독은 장 넘김)
  S.wheel = function (dy) { if (mode !== "site" && mode !== "engine") return; fly = null; orb.dist = Math.max(lim.min, Math.min(lim.max, orb.dist * Math.exp(dy * .002))); };
  // 검증용: 화면 좌표(px)로 엔진 외곽·구역 라벨·관제탑·격납고 지붕 꼭대기
  S.debug = function () {
    function scr(v) { var q = v.clone().project(camera); return [Math.round((q.x + 1) / 2 * host.clientWidth), Math.round((1 - q.y) / 2 * host.clientHeight)]; }
    var o = {};
    if (mode === "engine") {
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
    if (!mode || !host) return;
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
    var ek = ease(explodeK);
    Object.keys(EXPLODE).forEach(function (k) { engMods[k].position.x = EXPLODE[k] * ek; });
    nacelle.position.z = -9 * ek; nacelle.material.opacity = .2 - .08 * ek;
    if (mode === "intro" && !reduce) introCam(now); else applyOrb();
    renderer.render(mode === "engine" ? engScene : siteScene, camera);
    updLabels();
  }
})();
