// 2장 현장 운영(1장 인트로와 같은 부지에 얹는다): 작업자 7명·구역 경계(고열·청정)·조작반·경광등·안전 통로·계단·승강기·출동 경로 + 서냉로 색·판 이동(성형 → 서냉 → 절단 → 반송).
// 전부 설명용 예시다(원래 데이터에 작업자·경계·운전 상태 없음. 사람 크기는 보이게 2.2배로 키웠다). 여기에는 값이 없다 — 운전 상태(0 정상 가동 / 1 주의 / 2 이상 대응 / -1 값 없음)와 대상 구역은 app.js가 S.opsSet으로 넘긴다.
// 센서 자리 표시(◆)는 실제 기록 칸이 있는 것만 둔다(온도 3칸·스캐너 바·벽 습도·온도·투입 공정 값. 03 결정 27·31). 자리 자체는 예시다. 진동 같은 없는 센서는 그리지 않는다.
(function () {
  var S = window.Scene3D; if (!S.ok) return;
  var K = S._, T = K.T, B = K.B, V = K.V, C = window.C;
  var X, Y1, STN, W = [], mode = 0, zone = 5, follow = -1, rate = 1, SC = 2.2, SZ = -21.8;   // SZ = 성형 탑 계단 줄(z)
  var COL = [0x2ECC71, 0xF5C518, 0xFF3B30], WHITE = new T.Color(0xffffff), _c = new T.Color(), _v = new T.Vector3(), _v2 = new T.Vector3(), _q = new T.Quaternion(), UP = new T.Vector3(0, 1, 0);   // 상태 색 = style.css --a0·--a1·--a3
  var ot = 0, mark, lens, scr, disc, dots, cab, sens, wlab, routeV = {}, SN = [], LV = {}, marks, cutS, cutL, flowIM, flowV, wasFar = false;

  // ---------- 동선 노드: 자리(x, y = 발 높이, z) + 멈춤(task = content.js crew[].tasks 번호, anim, dur 초, 보는 쪽 lx·lz) ----------
  function n(x, y, z, task, anim, dur, lx, lz) { return { x: x, y: y, z: z, task: task == null ? -1 : task, anim: anim, dur: dur || 0, lx: lx, lz: lz }; }
  function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z); }
  function same(a, b) { return a.x === b.x && a.y === b.y && a.z === b.z; }
  // 성형 탑 계단(남쪽 발판 줄 안, 지그재그): 발판 층(0·5.2·10.4·20·29.2·37.5)마다 x=10.5 쪽 층참에서 내린다
  function stairBuild() { var lv = [0, 5.2, 10.4, 20, 29.2, 37.5], x = 10.5; SN.push(n(x, 0, SZ)); LV[0] = 0; for (var i = 1; i < lv.length; i++) { var m = 2 * Math.ceil((lv[i] - lv[i - 1]) / 5.3); for (var j = 1; j <= m; j++) { x = x > 8 ? 6.6 : 10.5; SN.push(n(x, lv[i - 1] + (lv[i] - lv[i - 1]) * j / m, SZ)); } LV[lv[i]] = SN.length - 1; } }
  function stair(y0, y1) { var a = LV[y0], b = LV[y1], o = []; if (a < b) for (var i = a + 1; i <= b; i++) o.push(SN[i]); else for (i = a - 1; i >= b; i--) o.push(SN[i]); return o; }
  // 출동조 길: 제어동 앞 → 안전 통로 → (고온동은 승강기, 성형 탑은 계단) → 그 구역 점검 자리 옆. 청정 구역(⑦)은 방진복이 없어 출입문 앞에서 멈춘다
  function rpoly(r, z) {
    var o = r ? 1 : -1, st = STN[z], a = [n(-60 + o * 2, 0, 30.2, 0, "radio", 0, -60, 27), n(-42, 0, 31), n(-42, 0, 6)];
    if (z === 0) a.push(n(-64, 0, -12));
    else {
      a.push(n(-3.4, 0, -9));
      if (z <= 3) a.push(n(-3.4 + o * .85, 0, -16.6), n(-3.4 + o * .85, Y1, -16.6), n(-3.4, Y1, -23));
      else if (z < 6) { a.push(n(10.5, 0, -9), SN[0]); a = a.concat(stair(0, st[1])); }
      else { a.push(n(8.5, 0, -9), n(8.5, 0, 5.6), n(31, 0, 7 + o * 1.3, 1, "radio", 0, 36, 7)); return a; }
    }
    a.push(n(st[0] - 3 + o * 1.3, st[1], st[2] + (st[1] ? .9 : 1.2), 1, r ? "panel" : "kneel", 0, st[3], st[4]));
    return a;
  }

  // ---------- 작업자 모형: 윗몸(조끼·머리·안전모를 정점 색으로 한 덩어리) + 팔 2 + 다리 2. 청정 구역 담당은 흰 방진복·두건 ----------
  function merged(list) {
    var p = [], nr = [], col = [];
    list.forEach(function (a) { var g = a[0].toNonIndexed(); g.translate(a[1], a[2], a[3]); _c.setHex(a[4]); var P = g.attributes.position, N = g.attributes.normal; for (var i = 0; i < P.count; i++) { p.push(P.getX(i), P.getY(i), P.getZ(i)); nr.push(N.getX(i), N.getY(i), N.getZ(i)); col.push(_c.r, _c.g, _c.b); } });
    var geo = new T.BufferGeometry(); geo.setAttribute("position", new T.Float32BufferAttribute(p, 3)); geo.setAttribute("normal", new T.Float32BufferAttribute(nr, 3)); geo.setAttribute("color", new T.Float32BufferAttribute(col, 3)); return geo;
  }
  var mUp, mLimb, mLimbW, gLeg, gArm;
  function fig(vest, helm, clean) {
    var g = new T.Group(), up = new T.Group(); up.position.y = .85; g.add(up);
    var parts = clean ? [[new T.BoxGeometry(.46, .62, .27), 0, .3, 0, vest], [new T.SphereGeometry(.185, 12, 8), 0, .75, 0, helm], [new T.BoxGeometry(.2, .1, .06), 0, .74, .16, 0x9fc7d8]]
      : [[new T.BoxGeometry(.44, .6, .25), 0, .3, 0, vest], [new T.BoxGeometry(.46, .1, .27), 0, .28, 0, 0xe8e8e8], [new T.SphereGeometry(.13, 10, 8), 0, .74, 0, 0xd9a37c], [new T.SphereGeometry(.165, 12, 6, 0, Math.PI * 2, 0, 1.55), 0, .77, 0, helm]];
    var body = new T.Mesh(merged(parts), mUp); body.castShadow = S.SHADOW; up.add(body);
    function limb(geo, par, x, y) { var m = new T.Mesh(geo, clean ? mLimbW : mLimb); m.position.set(x, y, 0); par.add(m); return m; }
    var o = { g: g, up: up, lL: limb(gLeg, g, -.11, .85), lR: limb(gLeg, g, .11, .85), aL: limb(gArm, up, -.29, .56), aR: limb(gArm, up, .29, .56) };
    g.scale.setScalar(SC); return o;
  }

  function build() {
    X = K.siteX; Y1 = X.HY + 4; S.ovFade = .32;   // Y1 = 고온동 맨 위층 바닥. 전체 보기는 벽을 비치게 해 안이 보인다
    // 구역별 점검 자리 [x, 발 높이, z, 보는 쪽 x, z]
    STN = [[-68, 0, -19.5, -72, -30], [-39, Y1, -24.6, -39, -31], [-19, Y1, -24.6, -19, -31], [-6, Y1, -24.6, -6, -31], [15, 37.5, -23.8, 15, -32], [15, 29.2, -23.8, 15, -32], [40, 0, 4.8, 42, -2]];
    stairBuild();
    var sc = X.scene, g0 = new T.Group(), k = K.kit(g0), i, j; sc.add(g0);
    var M = { green: K.std(0x1f6f49, { roughness: 1 }), glass: K.std(0x9fc7d8, { metalness: .1, roughness: .2, transparent: true, opacity: .16, depthWrite: false, side: T.DoubleSide }), blue: K.std(0x8fc4e0, { emissive: 0x8fc4e0, emissiveIntensity: .45 }) };
    function lane(a, b, w, mat, y) { var len = Math.hypot(b[0] - a[0], b[1] - a[1]), o = k.box(len + w, .03, w, mat, (a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2); o.rotation.y = -Math.atan2(b[1] - a[1], b[0] - a[0]); o.receiveShadow = S.SHADOW; }
    function fenceP(x0, z0, x1, z1, y, h) { var len = Math.hypot(x1 - x0, z1 - z0), ge = new T.PlaneGeometry(len, h), uv = ge.attributes.uv; for (var q = 0; q < uv.count; q++) uv.setXY(q, uv.getX(q) * len / 2, uv.getY(q) * h / 2); var o = k.mesh(ge, B.fence, (x0 + x1) / 2, y + h / 2, (z0 + z1) / 2); o.rotation.y = -Math.atan2(z1 - z0, x1 - x0); o.userData.keep = true; [[x0, z0], [x1, z1]].forEach(function (p) { k.box(.1, h, .1, B.yellow, p[0], y + h / 2, p[1]); }); }

    // --- 안전 통로(초록 바닥 띠): 제어동 앞 → 고온동 승강기·성형 탑 계단·후공정동·원료 구역 ---
    [[[-60, 30.6], [-42, 31]], [[-42, 31], [-42, 6]], [[-42, 6], [-3.4, -9]], [[-3.4, -9], [-3.4, -13.6]], [[-3.4, -9], [4.6, -9]], [[-42, 6], [-64, -12]], [[-64, -12], [-68, -18.6]]].forEach(function (s) { lane(s[0], s[1], 2, M.green, .06); });
    // 제어동 앞 상황판(출동조 대기 자리)
    k.box(.16, 4, .16, B.struct, -62.4, 2, 28.2); k.box(.16, 4, .16, B.struct, -57.6, 2, 28.2); k.box(5, 2.2, .1, B.joint, -60, 3.2, 28.2); k.box(4.6, 1.8, .04, B.headW, -60, 3.2, 28.27);

    // --- 고열 구역(고온동 맨 위층): 노란 난간 + 바닥 선 + 주황 바닥 색. 감시 자리 3곳은 난간이 트여 있다 ---
    [[-46, -41], [-37, -21], [-17, -8], [-4, -2.2]].forEach(function (r) { k.rail(r[0], -25.7, r[1], -25.7, Y1); });
    k.box(43.8, .03, .3, B.yellow, -24.1, Y1 + .03, -25.2); k.box(.3, .03, 11.6, B.yellow, -46, Y1 + .03, -31); k.box(.3, .03, 11.6, B.yellow, -2.2, Y1 + .03, -31);
    var heatM = new T.MeshBasicMaterial({ color: K.MELT, transparent: true, opacity: .22, depthWrite: false, toneMapped: false });
    var hz = new T.Mesh(new T.PlaneGeometry(43.8, 11.6), heatM); hz.rotation.x = -Math.PI / 2; hz.position.set(-24.1, Y1 + .04, -31); sc.add(hz);
    var hz2 = new T.Mesh(new T.PlaneGeometry(18, 3.4), heatM); hz2.rotation.x = -Math.PI / 2; hz2.position.set(15, 37.58, -26.6); sc.add(hz2);   // 성형부 발판 안쪽(가열 덮개 앞)
    k.box(18, .03, .3, B.yellow, 15, 37.56, -24.9);
    // 고온동 사람 승강기(뼈대 4 + 문틀): 지상 남쪽 문 → 맨 위층 통로. 두 명이 같이 탄다
    [[-5.4, -18.6], [-1.4, -18.6], [-5.4, -14.6], [-1.4, -14.6]].forEach(function (p) { k.box(.22, Y1 + 5.6, .22, B.struct, p[0], (Y1 + 5.6) / 2, p[1]); });
    k.box(4.3, .22, 4.3, B.struct, -3.4, Y1 + 5.7, -16.6); k.box(3.6, 4.8, .14, B.roof, -3.4, 2.4, -13.75); k.box(3.8, .2, .22, B.yellow, -3.4, 4.9, -13.7);
    cab = new T.Mesh(new T.BoxGeometry(3.6, 4.7, 3.6), B.cab.clone()); cab.material.transparent = true; cab.material.opacity = .5; cab.material.depthWrite = false; sc.add(cab);
    // 성형 탑 계단(지상 → 성형부 발판): 지그재그 디딤판 + 층참 + 난간 기둥. 발판 쇠살 바닥을 그대로 지난다(구멍은 그리지 않았다)
    for (i = 0; i < SN.length - 1; i++) { var a = SN[i], b = SN[i + 1], len = Math.hypot(b.x - a.x, b.y - a.y), fl = k.box(len, .12, 1.1, B.struct, (a.x + b.x) / 2, (a.y + b.y) / 2 - .06, SZ); fl.rotation.z = Math.atan2(b.y - a.y, b.x - a.x); var hr = k.box(len, .06, .06, B.yellow, (a.x + b.x) / 2, (a.y + b.y) / 2 + 2.2, SZ + .55); hr.rotation.z = fl.rotation.z; k.box(1.3, .1, 1.2, B.struct, b.x + (b.x > 8 ? .6 : -.6), b.y - .05, SZ); }
    [5.9, 11.2].forEach(function (px) { k.box(.14, 39.8, .14, B.yellow, px, 19.9, SZ + .6); });
    // 탑 아래 로봇 둘레 보호 펜스(철망, 3면)
    fenceP(18.9, -29.6, 23.8, -29.6, 0, 2.4); fenceP(23.8, -29.6, 23.8, -23.6, 0, 2.4); fenceP(18.9, -23.6, 23.8, -23.6, 0, 2.4);
    // --- 청정 구역(후공정동 세정~포장): 유리 칸막이 + 뼈대 + 바닥 선 + 서쪽 출입문(바람으로 먼지를 터는 방). 범위는 설명용 예시 ---
    var CR = [35, -8.6, 84, 11.6], CH = 4.6;
    function gw(x0, z0, x1, z1) { var len = Math.hypot(x1 - x0, z1 - z0), o = k.box(len, CH, .08, M.glass, (x0 + x1) / 2, CH / 2, (z0 + z1) / 2); o.rotation.y = -Math.atan2(z1 - z0, x1 - x0); var t = k.box(len, .12, .14, B.struct, (x0 + x1) / 2, CH, (z0 + z1) / 2); t.rotation.y = o.rotation.y; var f = k.box(len, .03, .25, M.blue, (x0 + x1) / 2, .05, (z0 + z1) / 2); f.rotation.y = o.rotation.y; }
    gw(CR[0], CR[1], CR[2], CR[1]); gw(CR[0], CR[3], CR[2], CR[3]); gw(CR[2], CR[1], CR[2], CR[3]); gw(CR[0], CR[1], CR[0], -5.6); gw(CR[0], 1.6, CR[0], 5.4); gw(CR[0], 8.6, CR[0], CR[3]);
    for (i = 0; i <= 7; i++) [CR[1], CR[3]].forEach(function (z) { k.box(.14, CH, .14, B.struct, CR[0] + i * 7, CH / 2, z); });
    k.box(2.6, 4.6, 3, B.cab, 34, 2.3, 7); k.box(2.7, .14, 3.1, M.blue, 34, 4.68, 7);
    // --- 배관: 가스·산소 받침대 → 고온동 북쪽 벽을 타고 버너 높이까지(3줄) ---
    [[B.pipeA, -47], [B.yellow, -46], [B.pipeB, -45]].forEach(function (a) { k.cyl(.2, .2, Y1 + 2, a[0], a[1], (5.35 + Y1 + 7.35) / 2, -48.55, 8); });
    for (i = 0; i < 5; i++) k.box(3.4, .16, .3, B.struct, -46, 10 + i * 10, -48.45);
    // --- 구역마다 현장 조작반(받침 + 화면)과 경광등 기둥. 사람 크기에 맞춰 같이 키웠다 ---
    scr = new T.InstancedMesh(new T.PlaneGeometry(1.25, .8), new T.MeshBasicMaterial({ toneMapped: false, side: T.DoubleSide }), 7); lens = new T.InstancedMesh(new T.CylinderGeometry(.27, .27, .34, 12), new T.MeshBasicMaterial({ toneMapped: false }), 21);
    STN.forEach(function (st, z) {
      var nz = st[4] < st[2] ? -1 : 1, cx = st[0] + 2.6, cz = st[2] + nz * (st[1] ? .75 : 1.3), y = st[1];
      k.box(1.4, 1.9, .7, B.cab, cx, y + .95, cz, true); k.box(1.5, .1, .8, B.joint, cx, y + 1.95, cz);
      K.putM(scr, z, cx, y + 2.5, cz, 1, 1, 1, nz < 0 ? 0 : Math.PI); k.box(1.4, .95, .08, B.joint, cx, y + 2.5, cz + nz * .06);
      k.cyl(.07, .07, 4, B.struct, cx + 1.2, y + 2, cz, 8);
      for (j = 0; j < 3; j++) K.putM(lens, z * 3 + j, cx + 1.2, y + 4.15 + j * .38, cz, 1);   // 아래부터 초록·노랑·빨강
    });
    [scr, lens].forEach(function (im) { im.frustumCulled = false; im.instanceMatrix.needsUpdate = true; for (i = 0; i < im.count; i++) im.setColorAt(i, WHITE); sc.add(im); });
    K.bake(g0);

    // --- 서냉로(분석 범위 밖): 위는 뜨겁고 아래로 갈수록 식는 색 띠. 온도 실측이 아니라 "천천히 식힌다"를 보이는 설명용 색이다 ---
    var LT = 30.2, LB = 10.4, lg = new T.PlaneGeometry(15.2, LT - LB, 1, 10), lc = [], lp = lg.attributes.position, hot = new T.Color(K.MELT), cool = new T.Color(0x5f8fb0);
    for (i = 0; i < lp.count; i++) { _c.copy(cool).lerp(hot, (lp.getY(i) + (LT - LB) / 2) / (LT - LB)); lc.push(_c.r, _c.g, _c.b); } lg.setAttribute("color", new T.Float32BufferAttribute(lc, 3));
    var lm = new T.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: .34, depthWrite: false, side: T.DoubleSide, toneMapped: false });
    [-1.3, 1.3].forEach(function (dz) { var m = new T.Mesh(lg, lm); m.position.set(15, (LT + LB) / 2, -32 + dz); sc.add(m); });
    // 판 이동: 리본 위 가로 줄이 아래로 내려가고(성형 → 서냉), 맨 아래에서 판 한 장이 떨어져 눕고(절단), 컨베이어 판으로 이어진다(반송. scene.js sheetIM과 5초 주기를 맞춘다)
    marks = new T.InstancedMesh(new T.BoxGeometry(13.4, .07, .05), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .55, toneMapped: false }), 9); marks.frustumCulled = false; sc.add(marks);
    if (X.cut) X.cut.visible = false;
    cutS = new T.Mesh(new T.PlaneGeometry(6, 4.4), B.sheet.clone()); cutS.material.opacity = .5; sc.add(cutS);
    cutL = new T.Mesh(new T.BoxGeometry(6.4, .1, .1), new T.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); sc.add(cutL);   // 금 긋는 순간의 흰 선
    // ⑦을 골랐을 때 세 자리 이름표: 서냉로(탑 안) / 절단(탑 맨 아래) / 청정 구역(후공정동)
    [[15, 22, -30], [15, 7, -28], [56, 6, 2]].forEach(function (p, q) { K.lab("site", C.sub7[q], V(p[0], p[1], p[2]), function () { return S.zone === 6 && follow < 0; }, null, "zl"); });
    // 전체 보기 흐름 화살표(① → ⑦): 원료 → 승강기 → 고온동 맨 위층 → 탑 꼭대기 → 아래로 → 컨베이어 → 출하
    flowV = [V(-98, 9, -33), V(-66, 9, -33), V(-58, Y1 + 7, -31), V(-6, Y1 + 7, -31), V(15, 47, -32), V(15, 5, -30), V(15, 4, -2), V(82, 4, -2)];
    flowIM = new T.InstancedMesh(new T.ConeGeometry(1.3, 4.6, 10), new T.MeshBasicMaterial({ color: K.MELT, transparent: true, opacity: .9, depthTest: false, depthWrite: false, toneMapped: false, fog: false }), 18); flowIM.frustumCulled = false; flowIM.renderOrder = 7; flowIM.visible = false; sc.add(flowIM);

    // --- 센서 자리 표시(◆ 흰 팔면체): 기록 칸이 실제로 있는 곳만 ---
    var SM = [[-37, Y1 + 10.4, -27.6], [-16.3, Y1 + 6.9, -30.2], [-4.8, Y1 + 9, -28.6], [7.6, 32.4, -30.2], [22.4, 32.4, -30.2], [-49, Y1 + 7.6, -27.4], [-52, 6, -13.4]];   // 온도 1·2·3, 스캐너 바 양 끝, 투입 공정 값, 벽 습도·온도
    sens = new T.InstancedMesh(new T.OctahedronGeometry(.6), new T.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }), SM.length); sens.frustumCulled = false; sens.userData.p = SM; sc.add(sens);

    // --- 작업자 ---
    mUp = new T.MeshStandardMaterial({ vertexColors: true, roughness: .8, metalness: 0 }); mLimb = K.std(0x2c3644, { roughness: .85, metalness: 0 }); mLimbW = K.std(0xeef1f4, { roughness: .9, metalness: 0 });
    gLeg = new T.BoxGeometry(.18, .85, .2).translate(0, -.425, 0); gArm = new T.BoxGeometry(.12, .62, .13).translate(0, -.31, 0);
    var VEST = 0xb9c832, defs = [
      { key: "raw", zn: { 0: 0 }, poly: [n(-68, 0, -19.5, 0, "panel", 4, -65.4, -20.8), n(-93.5, 0, -19.5), n(-93.5, 0, -33, 1, "look", 4, -100, -33), n(-93.5, 0, -46.5)] },
      { key: "hot", zn: { 1: 1, 2: 2, 3: 3 }, poly: [n(-47, Y1, -24.6), n(-39, Y1, -24.6, 0, "look", 5, -39, -31), n(-19, Y1, -24.6, 1, "panel", 4, -16.4, -25.4), n(-6, Y1, -24.6, 2, "kneel", 4, -6, -31)] },
      { key: "form", zn: { 4: 1 }, poly: [n(20.5, 37.5, -23.8, 0, "look", 5, 20.5, -32), n(15, 37.5, -23.8, -1, "look", 0, 15, -32)].concat(stair(37.5, 37.5), [SN[LV[37.5]]], stair(37.5, 29.2), [n(12.8, 29.2, -23.8, 1, "panel", 4, 12.8, -32)]) },
      { key: "meas", zn: { 5: 1 }, poly: [n(8.6, 29.2, -23.9, 0, "kneel", 4, 8.6, -32), n(15, 29.2, -23.8, -1, "look", 0, 15, -32), n(17, 29.2, -23.5, 1, "panel", 5, 17.6, -24.6)] },
      { key: "post", clean: true, zn: { 6: 0 }, poly: [n(40, 0, 4.8, 0, "panel", 4, 42.6, 3.5), n(57, 0, 4.8, 1, "look", 4, 58, -2), n(73, 0, 4.2, 2, "look", 4, 75, 8)] }];
    defs.forEach(function (d, q) { var f = d.clean ? fig(0xf4f6f8, 0xf4f6f8, true) : fig(VEST, q === 3 ? 0x3f7fd0 : 0xf2f2f2); W.push({ i: q, chip: q, key: d.key, zn: d.zn, poly: d.poly, f: f, s: 0, dir: 1, goal: null, hold: d.poly[0].dur * (.3 + q * .2), at: 0, act: "task", ph: q, ry: 0 }); });
    [0, 1].forEach(function (r) { var R = STN.map(function (st, z) { return rpoly(r, z); }), f = fig(0xe2742a, 0xf0c020); W.push({ i: 5 + r, chip: 5, key: "crew", resp: true, R: R, poly: R[5], f: f, s: 0, dir: 1, goal: 0, hold: 0, at: 0, act: "wait", ph: r * 2, ry: Math.PI, wt: 0 }); });
    W.forEach(function (w) { sc.add(w.f.g); var pk = new T.Mesh(new T.SphereGeometry(3.4, 8, 6), new T.MeshBasicMaterial({ visible: false })); pk.userData.key = "w" + w.chip; sc.add(pk); w.pk = pk; X.pickW.push(pk); pose(w, 0, 0); });
    STN.forEach(function (st, z) { routeV[z] = W[5].R[z].map(function (p) { return V(p.x, p.y + .8, p.z); }); });
    // 머리 위 표시(▼, 늘 앞에 보임): 흰색 = 순회, 노랑 = 점검, 빨강 = 출동
    mark = new T.InstancedMesh(new T.CircleGeometry(1, 3, -Math.PI / 2), new T.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false, toneMapped: false, fog: false }), W.length); mark.frustumCulled = false; mark.renderOrder = 8; W.forEach(function (w, q) { mark.setColorAt(q, WHITE); }); sc.add(mark);
    // 대상 구역 바닥 빛(주의 = 노랑, 이상 대응 = 빨강) + 출동 경로 점
    disc = new T.Mesh(new T.CircleGeometry(1, 40), new T.MeshBasicMaterial({ map: K.TX.pool, transparent: true, opacity: .5, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false })); disc.rotation.x = -Math.PI / 2; disc.visible = false; disc.renderOrder = 6; sc.add(disc);
    dots = new T.InstancedMesh(new T.SphereGeometry(.55, 8, 6), new T.MeshBasicMaterial({ color: COL[2], toneMapped: false, fog: false, depthTest: false, transparent: true }), 36); dots.frustumCulled = false; dots.visible = false; dots.renderOrder = 7; sc.add(dots);
    wlab = K.lab("site", "", function () { var p = W[follow].f.g.position; return _v2.set(p.x, p.y + 2.6 * SC, p.z); }, function () { return follow >= 0; }, null, "sel");
    X.hooks.push(upd); paint(0);
  }

  // ---------- 움직임 ----------
  function setGoal(w, poly, goal) { if (poly === w.poly) { w.pend = null; w.goal = goal; } else { w.pend = poly; w.pgoal = goal; var c = 0; while (c < poly.length && c < w.poly.length && same(poly[c], w.poly[c])) c++; w.pc = c - 1; } if (goal != null) w.hold = 0; }
  function step(w, dt) {
    var P = w.poly, last, tgt = w.goal;
    if (w.pend) { if (w.s <= w.pc + 1e-6) { w.poly = P = w.pend; w.pend = null; tgt = w.goal = w.pgoal; } else tgt = w.pc; }
    last = P.length - 1;
    if (tgt == null && w.hold > 0) { w.hold -= dt; w.act = "task"; return; }
    if (tgt != null && Math.abs(tgt - w.s) < 1e-6) { w.at = tgt; w.act = w.resp && tgt === 0 ? "wait" : w.pend ? w.act : "hold"; return; }
    var dir = tgt != null ? (tgt > w.s ? 1 : -1) : w.dir, a = dir > 0 ? Math.floor(w.s + 1e-9) : Math.ceil(w.s - 1e-9) - 1;
    if (a < 0 || a >= last) { w.dir = -dir; return; }
    var p = P[a], q = P[a + 1], kind = Math.abs(p.x - q.x) + Math.abs(p.z - q.z) < .01 ? "lift" : Math.abs(p.y - q.y) > .01 ? "stair" : "walk", L = dist(p, q) || 1e-3, v = kind === "lift" ? 9 : kind === "stair" ? (w.eng ? 6.5 : 4) : w.eng ? (w.resp ? 7 : 4.6) : 3, end = dir > 0 ? a + 1 : a;
    if (kind === "lift" && w.resp && Math.abs(w.s - (dir > 0 ? a : a + 1)) < 1e-6) {   // 승강기는 출동조 두 명이 다 탄 뒤에 움직인다(6초까지만 기다림)
      var o = W[w.i === 5 ? 6 : 5]; if (!o.pend && o.poly.length === P.length && (dir > 0 ? o.s < a - 1e-6 : o.s > a + 1 + 1e-6) && (w.wt += dt) < 6) { w.act = "lift"; w.kind = "wait"; return; }
    }
    w.wt = 0; w.s += dir * v * dt / L; w.kind = kind; w.mdir = dir; w.act = kind !== "walk" ? kind : w.eng ? (w.resp ? "run" : "go") : w.resp ? "back" : "walk";
    if ((dir > 0 && w.s >= end) || (dir < 0 && w.s <= end)) { w.s = end; w.at = end; if (tgt == null) { if (P[end].task >= 0 && P[end].dur) w.hold = P[end].dur; if (end === 0 || end === last) w.dir = -dir; } }
  }
  function turn(w, ry, dt) { var d = ry - w.ry; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; w.ry += dt ? d * Math.min(1, dt * 8) : d; w.f.g.rotation.y = w.ry; }
  function pose(w, dt, tt) {
    var P = w.poly, a = Math.max(0, Math.min(P.length - 2, Math.floor(w.s))), fr = w.s - a, p = P[a], q = P[a + 1], f = w.f, g = f.g, act = w.act, nd = P[Math.round(w.s)];
    var x = p.x + (q.x - p.x) * fr, y = p.y + (q.y - p.y) * fr, z = p.z + (q.z - p.z) * fr, an = "", sw;
    f.lL.rotation.set(0, 0, 0); f.lR.rotation.set(0, 0, 0); f.aL.rotation.set(0, 0, 0); f.aR.rotation.set(0, 0, 0); f.up.rotation.x = 0;
    if (act === "walk" || act === "go" || act === "run" || act === "back" || act === "stair") {
      w.ph += dt * (act === "run" ? 12 : 8); sw = Math.sin(w.ph); var k = act === "run" ? .85 : act === "stair" ? .7 : .55;
      f.lL.rotation.x = sw * k; f.lR.rotation.x = -sw * k; f.aL.rotation.x = -sw * k * .8; f.aR.rotation.x = sw * k * .8; f.up.rotation.x = act === "run" ? .16 : act === "stair" ? .12 : .03; y += Math.abs(Math.cos(w.ph)) * .05 * SC;
      turn(w, Math.atan2((q.x - p.x) * w.mdir, (q.z - p.z) * w.mdir), dt);
    } else if (act === "lift") turn(w, 0, dt);
    else { an = nd.anim || "look"; if (nd.lx != null) turn(w, Math.atan2(nd.lx - x, nd.lz - z), dt); }
    if (an === "look") { f.up.rotation.x = .22; f.aL.rotation.x = -.3; f.aR.rotation.x = -.3; f.aR.rotation.z = .12; f.aL.rotation.z = -.12; }
    else if (an === "panel") { f.aR.rotation.x = -1.25 + Math.sin(tt * 7 + w.i) * .09; f.aL.rotation.x = -.9; f.up.rotation.x = .08; }
    else if (an === "kneel") { y -= .42 * SC; f.lL.rotation.x = -1.45; f.lR.rotation.x = -.55; f.up.rotation.x = .45; f.aL.rotation.x = -1.2 + Math.sin(tt * 3 + w.i) * .12; f.aR.rotation.x = -1.0; }
    else if (an === "radio") { f.aR.rotation.x = -2.5; f.aR.rotation.z = -.45; f.up.rotation.x = Math.sin(tt * .7 + w.i) * .03; }
    g.position.set(x, y, z); w.pk.position.set(x, y + 1 * SC, z);
  }
  function upd(dt, tt) {
    var md = K.mode(), cam = K.camera(), site = md === "site", i, w, lift = 0, nl = 0, blink = Math.sin(tt * 7) > 0, m = Math.max(0, mode);
    if (!K.reduce) ot += dt; tt = ot;   // 움직임을 끄면 판·화살표·깜박임은 멈추고, 작업자는 걷는 모습 없이 가야 할 자리로 바로 옮겨 간다
    for (i = 0; i < W.length; i++) { w = W[i]; var sd = K.reduce ? (w.goal != null || w.pend ? 5 : 0) : dt * rate; step(w, sd); pose(w, K.reduce ? 0 : sd, tt); if (w.act === "lift") { lift += w.f.g.position.y; nl++; } }
    cab.position.set(-3.4, (nl ? lift / nl : 0) + 2.35, -16.6);
    // 머리 위 표시: 화면에서 일정한 크기(가까이 가면 작게)
    mark.visible = site;
    if (site) { for (i = 0; i < W.length; i++) { w = W[i]; var p = w.f.g.position, d = cam.position.distanceTo(p), s = Math.max(.7, Math.min(6, d * .016)) * (w.chip === follow ? 1.4 : 1); _v.set(p.x, p.y + 1.95 * SC + s * 1.2, p.z); mark.setMatrixAt(i, K._mq(_v, cam.quaternion, s)); mark.setColorAt(i, w.eng && m ? _c.setHex(COL[m]) : WHITE); } mark.instanceMatrix.needsUpdate = true; mark.instanceColor.needsUpdate = true; }
    sens.visible = site; if (site) { sens.userData.p.forEach(function (q, k) { K.putM(sens, k, q[0], q[1] + Math.sin(tt * 2 + k) * .12, q[2], 1, 1.3, 1, tt * .8); }); sens.instanceMatrix.needsUpdate = true; }
    // 경광등·조작반 화면: 대상 구역만 깜박인다(정상 = 초록 켜짐, 값 없음 = 전부 꺼짐)
    for (i = 0; i < 7; i++) { var hot = m && i === zone, on = [mode >= 0 && !hot, hot && m === 1 && blink, hot && m === 2 && blink]; for (var j = 0; j < 3; j++) lens.setColorAt(i * 3 + j, _c.setHex(COL[j]).multiplyScalar(on[j] ? 1 : .12)); scr.setColorAt(i, hot ? _c.setHex(COL[m]).multiplyScalar(blink ? 1 : .45) : _c.setHex(mode < 0 ? 0x555555 : 0x86b7d6)); }
    lens.instanceColor.needsUpdate = true; scr.instanceColor.needsUpdate = true;
    // 구역 고리 색: 정상·값 없음 = 흰색, 주의 = 노랑, 이상 대응 = 빨강(빨강을 "고름" 표시로 쓰지 않는다). 작업자를 보는 동안에는 끈다
    if (site && X.ring) { X.ring.material.color.setHex(m && S.zone === zone ? COL[m] : 0xffffff); if (follow >= 0) X.ring.visible = false; }
    disc.visible = m > 0 && site; if (disc.visible) { var r = X.ZV[zone].ring; disc.position.set(r[0], r[1] + .12, r[2]); disc.scale.setScalar(r[3] * (1.25 + .15 * Math.sin(tt * (m === 2 ? 6 : 3)))); }
    dots.visible = m === 2 && site; if (dots.visible) { var rv = routeV[zone]; for (i = 0; i < 36; i++) { K.polyAt(rv, (i / 36 + tt * .03) % 1, _v); K.put(dots, i, _v.x, _v.y, _v.z, 1); } dots.instanceMatrix.needsUpdate = true; }
    // 판 이동(성형 → 서냉 → 절단 → 반송)
    for (i = 0; i < 9; i++) { var u = (tt / 14 + i / 9) % 1; K.putM(marks, i, 15, 30 - u * 23.2, -31.96, 1); } marks.instanceMatrix.needsUpdate = true;
    var cu = (tt / 5) % 1;
    if (cu < .55) { var e0 = cu / .55; cutS.position.set(15, 8.9 - 4.3 * e0, -31.4); cutS.rotation.set(0, 0, 0); cutL.visible = cu > .47; cutL.position.set(15, cutS.position.y + 2.2, -31.3); }
    else { var e1 = (cu - .55) / .45; e1 = e1 * e1 * (3 - 2 * e1); cutS.position.set(15, 4.6 - 3.35 * e1, -31.4 + 2.4 * e1); cutS.rotation.set(-Math.PI / 2 * e1, 0, 0); cutL.visible = false; }
    // 전체 보기 흐름 화살표
    flowIM.visible = site && S.zone == null && follow < 0;
    if (flowIM.visible) { for (i = 0; i < 18; i++) { var t = (i / 18 + tt * .025) % 1; K.polyAt(flowV, t, _v); K.polyAt(flowV, Math.min(1, t + .004), _v2); _v2.sub(_v); if (_v2.lengthSq() < 1e-8) _v2.set(1, 0, 0); _q.setFromUnitVectors(UP, _v2.normalize()); flowIM.setMatrixAt(i, K._mq(_v, _q, 1)); } flowIM.instanceMatrix.needsUpdate = true; }
    // 작업자 따라가기: 평소에는 당겨서, 출동 중인 출동조는 건물 밖 먼 자리에서 경로와 목적지가 같이 보이게
    if (follow >= 0 && site && !K.flying()) {
      var fw = W[follow], fp = fw.f.g.position, st = STN[zone], far = follow === 5 && mode === 2 && fw.act !== "hold";
      if (far) { _v.set((fp.x + st[0]) / 2, (fp.y + st[1]) / 2 + 2, (fp.z + st[2]) / 2); var want = Math.max(75, Math.hypot(fp.x - st[0], fp.y - st[1], fp.z - st[2]) * 1.2 + 50); K.orb.tgt.lerp(_v, Math.min(1, dt * 3)); K.orb.dist += (want - K.orb.dist) * Math.min(1, dt * 2.5); }
      else if (wasFar) K.flyTo([fp.x, fp.y + 3, fp.z], { dist: 34, th: K.orb.th, ph: 1.12 }, 900);
      else K.orb.tgt.lerp(_v.set(fp.x, fp.y + 3, fp.z), Math.min(1, dt * 4));
      wasFar = far;
    }
  }
  var _m4 = new T.Matrix4(), _s3 = new T.Vector3();
  K._mq = function (pos, quat, s) { return _m4.compose(pos, quat, _s3.set(s, s, s)); };
  function paint(m) { disc.material.color.setHex(COL[m] || COL[1]); }

  // ---------- 공개 함수(app.js가 부른다) ----------
  // 운전 상태 m(0 정상 가동 / 1 주의 / 2 이상 대응 / -1 값 없음)과 대상 구역 z. 주의: 그 구역 담당 + 계측 담당이 점검 자리로. 이상 대응: 거기에 출동조 2명이 더 간다. ov = 전체 보기 중(이상이면 벽을 더 흐리게)
  S.opsSet = function (m, z, ov) {
    mode = m; zone = z; paint(Math.max(0, m)); var mm = Math.max(0, m);
    W.forEach(function (w) {
      if (w.resp) { w.eng = mm === 2; if (w.eng) setGoal(w, w.R[z], w.R[z].length - 1); else setGoal(w, w.poly, 0); return; }
      var g = mm && w.zn[z] != null ? w.zn[z] : mm && w.key === "meas" ? 2 : null; w.eng = g != null; setGoal(w, w.poly, g);
    });
    if (ov && K.mode() === "site") X.fadeAll(mm ? .14 : S.ovFade);
  };
  // 주의·이상 대응으로 바뀌면 그 구역 점검 자리(작업자가 모이는 곳)가 화면 가운데 오게 다가간다
  S.opsLook = function (z) { var st = STN[z]; if (K.mode() === "site" && follow < 0) K.flyTo([st[0], st[1] + 3, st[2]], { dist: 62, th: K.orb.th, ph: 1.1 }, 900); };
  S.opsFollow = function (c) {
    follow = c == null ? -1 : c; wasFar = false; if (follow < 0 || K.mode() !== "site") return;
    wlab.el.textContent = C.ops.crew[follow].name; X.fadeAll(.14); var p = W[follow].f.g.position; K.flyTo([p.x, p.y + 3, p.z], { dist: follow === 5 && mode === 2 ? 110 : 34, th: K.orb.th, ph: 1.12 }, 900);
  };
  S.opsRate = function (r) { rate = r || 1; };   // 자동 재생에서 출동 장면만 빠르게 보여 줄 때
  // 작업자 c가 지금 하는 일: act(walk·go·run·back·stair·lift·task·hold·wait), task = 멈춘 자리의 일 번호
  S.opsInfo = function (c) { var w = W[c]; if (!w) return null; var nd = w.poly[Math.round(w.s)]; return { act: w.act, task: nd.task, eng: !!w.eng, own: !!(w.zn && w.zn[zone] != null) }; };
  S.opsSkip = function (sec) { for (var t = 0; t < sec; t += .1) W.forEach(function (w) { step(w, .1); }); W.forEach(function (w) { pose(w, 0, 0); turn(w, w.ry, 0); }); };   // 캡처용: 그리지 않고 시간을 앞으로
  S.opsDbg = function () { return { mode: mode, zone: zone, follow: follow, crew: W.map(function (w) { var p = w.f.g.position; return [w.key, w.act, +w.s.toFixed(2), Math.round(p.x), Math.round(p.y), Math.round(p.z)]; }) }; };
  S.builders = (S.builders || []).concat([build]);
})();
