// 3장 성형 설비(공정 모형 + 흐름 애니메이션), 6장 예측(성형부·스캐너 바만 다시 씀). 4장은 이 모형을 0.6배로 옮겨 쓰고(scene_data.js), 1·2장 건물 안에는 같은 부품 함수(S.parts)를 1.0배로 한 번 더 짓는다(scene.js).
// 형상 근거: html_plan/01_김샅샅_현장확인.md, 10_김샅샅_설비외형.md, 12_김고와_고도화지침.md 3절. 크기·비율은 시각적 근사(사양 아님). 왼쪽 → 오른쪽으로 흐르고 성형부에서 아래로 꺾인다.
(function () {
  var S = window.Scene3D; if (!S.ok) return;
  var K = S._, T = K.T, B = K.B, V = K.V, RED = K.RED, HOT = K.HOT, MELT = K.MELT, PT = window.G_POINTS, C = window.C;
  var scene, plant, G = {}, KEYS = ["feed", "melt", "fine", "stir", "form", "meas", "cool"], baseK, A3 = { streams: [], spin: [] };
  var sel = "all", explodeK = 0, explodeTo = 0, playing = true, ft = 0, flowTex, ring6, pickP = [], sensG, P6 = { pt: 0, spin: true };
  var FY = -14, PY = 4, FYc = PY + 4, SX = -1;  // 바닥·작업대 높이, 청징관 중심 높이, 교반조 x
  var X0 = 6, X1 = 22, LEN = X1 - X0, TOP = 1.7, SH = -.3, ROOT = -2.3, HW = 1.15, RX0 = 7.2, RX1 = 20.8, RB = -13.2, MY = -8.7, BX0 = RX0 - .68, BX1 = RX1 + .68;   // 아이소파이프·리본·스캐너 바(바 = 리본 폭보다 10% 넓게)
  var SUP = K.std(0x8c8c8c);
  // 묶음별 맞춤 상자 [x0,y0,z0,x1,y1,z1], 카메라 각도, 분해 때 밀리는 양 [dx, dy]
  var BOX = { all: [-35, -14, -4.5, 24, 14.5, 4.5], feed: [-35, 3, -4.5, -21, 14.5, 4.5], melt: [-29, 2, -4.5, -9, 13.5, 4.5], fine: [-16, 4, -2.5, 0, 12, 2.5], stir: [-7, 3, -2.5, 5, 14.5, 2.5], form: [4.5, -7.6, -1.6, 23.5, 3.6, 1.6], meas: [5.5, -11, -1.5, 22.5, -5.5, 2.5], cool: [5.5, -14, -2, 22.5, -9.5, 2.5] };
  var CAM = { all: { th: .22, ph: 1.36 }, feed: { th: .45, ph: 1.2 }, melt: { th: .4, ph: 1.15 }, fine: { th: .3, ph: 1.25 }, stir: { th: .35, ph: 1.3 }, form: { th: .35, ph: 1.2 }, meas: { th: .12, ph: 1.4 }, cool: { th: .2, ph: 1.35 } };
  var EX = { feed: [-11, 2.5], melt: [-7, 0], fine: [-3, 2], stir: [0, 4], form: [7, 1], meas: [7, -3.2], cool: [7, -7.4] };   // 분해: 설비 사이를 넓게 벌리고 위아래로도 엇갈린다
  S.PLANT_BOX = BOX;

  function mkFlowTex() {  // 아래로 흐르는 줄무늬(면 위 유리 흐름). offset.y를 움직인다
    var c = document.createElement("canvas"); c.width = 64; c.height = 64; var x = c.getContext("2d");
    x.fillStyle = "#F37321"; x.fillRect(0, 0, 64, 64);
    for (var i = 0; i < 26; i++) { x.fillStyle = i % 2 ? "rgba(251,181,132,.75)" : "rgba(180,70,10,.55)"; x.fillRect(K.rnd(i, 3) * 64, K.rnd(i, 4) * 64, 2 + K.rnd(i, 5) * 3, 10 + K.rnd(i, 6) * 26); }
    var t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(6, 1); return t;
  }
  function uvMul(o, a, b) { var uv = o.geometry.attributes.uv; for (var i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * a, uv.getY(i) * b); return o; }
  var _q = null, _e = null, _m = null, _s = null, _p = null;
  function _put(im, j, x, y, z, s, turned) {  // 흐름 토막: 홈통에서는 x 방향, 넘친 뒤에는 흐르는 방향(세로)으로 눕힌다
    if (!_q) { _q = new T.Quaternion(); _e = new T.Euler(); _m = new T.Matrix4(); _s = new T.Vector3(); _p = new T.Vector3(); }
    _e.set(0, 0, turned ? Math.PI / 2 : 0); _q.setFromEuler(_e); _s.set(s, s, s); im.setMatrixAt(j, _m.compose(_p.set(x, y, z), _q, _s));
  }
  // 리본(루트 → 스캐너 바까지 유리 색 → 식은 회색). 가장자리 띠는 1.5배 두껍게
  var GL = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .13, side: T.DoubleSide, depthWrite: false });
  function ribbon(kk, y0, y1, op) {
    var g = new T.PlaneGeometry(RX1 - RX0, y0 - y1, 1, 10), col = [], ca = new T.Color(MELT), cb = new T.Color(0xcccccc), cc = new T.Color(), py = (y0 + y1) / 2;
    for (var n = 0; n < g.attributes.position.count; n++) { cc.copy(ca).lerp(cb, K.k01((ROOT - (py + g.attributes.position.getY(n))) / 6.2)); col.push(cc.r, cc.g, cc.b); }
    g.setAttribute("color", new T.Float32BufferAttribute(col, 3));
    var mt = new T.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: op, side: T.DoubleSide, depthWrite: false }); kk.mesh(g, mt, (RX0 + RX1) / 2, py, 0);
    [[.27, .16], [.66, .07]].forEach(function (a) { kk.mesh(new T.PlaneGeometry((RX1 - RX0) * a[1], y0 - y1), GL, RX0 + (RX1 - RX0) * a[0], py, .03); });   // 판 유리 느낌: 세로로 비친 빛 두 줄
    [RX0, RX1].forEach(function (x) { var e = kk.mesh(new T.BoxGeometry(.3, y0 - y1, .09), mt, x, py, 0); e.geometry.setAttribute("color", new T.Float32BufferAttribute(new Array(24 * 3).fill(0).map(function (v, q) { var yy = py + e.geometry.attributes.position.getY(Math.floor(q / 3)); cc.copy(ca).lerp(cb, K.k01((ROOT - yy) / 6.2)); return [cc.r, cc.g, cc.b][q % 3]; }), 3)); });
  }

  // ================= 부품 함수(3장 좌표 그대로). k = 묶음 도구(K.kit), A = { streams, spin, site } — 움직이는 것을 여기에 모은다 =================
  var P = S.parts = {};
  // ----- 01 원료 투입: 골강판 호퍼 3(보강 띠) → 스크루 투입기(아래 2/3 홈통 + 위 1/3 투명 창, 0.5바퀴/초) → 한 투입구. 둘레 발판·난간 -----
  P.feed = function (k, A) {
    var PM = [B.p1, B.p2, B.p3];
    [-2.6, 0, 2.6].forEach(function (z, n) {
      var hp = k.cyl(1.5, .4, 2.6, B.wall, -31, 11.2, z, 4, false); hp.rotation.y = Math.PI / 4; k.edge(k.boxT(2.1, 1.4, 2.1, B.wall, -31, 13.2, z, 4, 0, true));
      [12.85, 13.55].forEach(function (y) { k.box(2.26, .08, 2.26, B.struct, -31, y, z); });   // 보강 띠 2줄
      k.cyl(.4, .4, .9, B.dark, -31, 9.5, z, 12);
      k.cyl(.42, .42, 6, B.trough, -28.4, 9, z, 16, true, Math.PI * 5 / 6, Math.PI * 4 / 3).rotation.z = Math.PI / 2;   // 아래 2/3: 불투명 홈통
      k.cyl(.42, .42, 6, B.lid, -28.4, 9, z, 12, true, Math.PI / 6, Math.PI * 2 / 3).rotation.z = Math.PI / 2;           // 위 1/3: 스크루가 보이는 투명 창
      k.edge(k.box(1, .9, .9, B.struct, -32.3, 9, z)); k.cylx(.3, .5, B.yellow, -31.6, 9, z, 12);  // 구동부 상자 + 커플링 덮개(측정 장치 없음)
      var sc = new T.Group(); sc.position.set(-28.4, 9, z); k.g.add(sc); A.spin.push({ o: sc, ax: "x", w: Math.PI });
      var sh = new T.Mesh(new T.CylinderGeometry(.07, .07, 6, 8), k.m(B.dark)); sh.rotation.z = Math.PI / 2; sc.add(sh);
      for (var j = 0; j < 14; j++) { var fl = new T.Mesh(new T.CylinderGeometry(.33, .33, .04, 14), k.m(B.dark)); fl.position.x = -2.8 + j * .43; fl.rotation.set(j * .9, 0, Math.PI / 2 - .45); sc.add(fl); }
      K.bake(sc);
      for (j = 0; j < 4; j++) { var lx = -31 + (j % 2 ? .9 : -.9), lz = z + (j < 2 ? .9 : -.9); k.box(.12, 5.6, .12, B.struct, lx, 7, lz); k.box(.6, .05, .6, B.struct, lx, PY + .1, lz); }   // 다리 + 받침판
      var geo = [new T.BoxGeometry(.16, .16, .16), new T.SphereGeometry(.1, 8, 6), new T.TetrahedronGeometry(.14)][n], im = k.inst(geo, PM[n], 26);
      A.streams.push({ im: im, n: 26, per: 4, f: function (u, j2) {  // 원료 입자: 호퍼 안을 내려와 스크루 통을 지나 투입구로
        var a = K.rnd(j2, n) * 6.28, r = K.rnd(j2, n + 7) * .22, q;
        if (u < .3) { q = u / .3; K.put(im, j2, -31 + Math.cos(a) * r * 3 * (1 - q), 12.4 - q * 3.4, z + Math.sin(a) * r * 3 * (1 - q), 1, a, a); }
        else { q = (u - .3) / .7; K.put(im, j2, -31 + q * 6.2, 9 + Math.sin(a + q * 20) * r - (q > .93 ? (q - .93) * 9 : 0), z + Math.cos(a + q * 20) * r, 1, a + q * 9, a); }
      } });
    });
    k.edge(k.box(.7, 1.6, 7.4, B.struct, -25.1, 8.9, 0));  // 합류 투입구
    k.grate(8.4, 8.8, -30.7, PY + .06, 0); k.rail(-34.9, -4.4, -34.9, 4.4, PY); k.rail(-34.9, -4.4, -26.5, -4.4, PY); k.rail(-34.9, 4.4, -26.5, 4.4, PY);   // 발판 + 노랑 난간(높이 1.1)
  };
  // ----- 02 용해로: 내화벽돌 탱크(앞벽 투명), 아치 천장, 버크스테이 + 묶음 봉, 투입구 돌출부, 버너 3쌍 + 가스 배관, 바닥 전극 4 -----
  P.melt = function (k, A) {
    var i, R = 7.6, cy = PY + 8 - R * Math.cos(Math.PI / 6);
    k.edge(k.boxT(12, .6, 7.6, B.brick, -19, PY + .3, 0, 1, 1, true)); k.edge(k.boxT(12, 7.4, .5, B.brick, -19, PY + 4.3, -3.55, 1, 1, true));
    k.edge(k.boxT(.5, 7.4, 7.6, B.brick, -24.75, PY + 4.3, 0, 1, 1, true)); k.edge(k.boxT(.5, 7.4, 7.6, B.brick, -13.25, PY + 4.3, 0, 1, 1, true));
    k.edge(k.box(12, 7.4, .3, B.lid, -19, PY + 4.3, 3.65));   // 앞벽 투명 .3(안이 보이게)
    var ar = uvMul(k.cyl(R, R, 12.4, B.brickD, -19, cy, 0, 16, true, Math.PI / 3, Math.PI / 3), 8, 12); ar.rotation.z = Math.PI / 2; ar.castShadow = S.SHADOW;   // 아치 천장(60°)
    var gs = new T.Shape(); for (i = 0; i <= 12; i++) { var a = -Math.PI / 6 + i * Math.PI / 36; i ? gs.lineTo(R * Math.sin(a), cy + R * Math.cos(a)) : gs.moveTo(R * Math.sin(a), cy + R * Math.cos(a)); }
    [-25, -13].forEach(function (x) { k.mesh(new T.ShapeGeometry(gs), B.brickD, x, 0, 0).rotation.y = -Math.PI / 2; });   // 아치 양 끝 막음
    for (i = 0; i < 8; i++) { var bx = -24.6 + i * 1.6; [-4.05, 4.05].forEach(function (z) { k.box(.3, 9.4, .3, B.stay, bx, PY + 4.7, z); }); k.cyl(.04, .04, 8.4, B.stay, bx, PY + 9.3, 0, 6).rotation.x = Math.PI / 2; }   // 버크스테이(1.6 간격) + 위 가로 묶음 봉
    k.edge(k.boxT(1.2, 1.5, 3, B.brick, -25.6, PY + 5.6, 0, 1, 1, true));   // 투입구 돌출부
    k.box(11, 5.2, 6.6, B.hot, -19, PY + 3.2, 0);   // 녹은 유리(액면 y = PY + 5.8)
    for (i = 0; i < 3; i++) { [-3.55, 3.75].forEach(function (z) { var b = k.cyl(.24, .24, .9, B.dark, -22.5 + i * 3.4, PY + 7, z, 12); b.rotation.x = Math.PI / 2; k.mesh(new T.SphereGeometry(.14, 10, 8), B.melt, -22.5 + i * 3.4, PY + 7, z * .9); k.cyl(.05, .05, .5, B.yellow, -22.5 + i * 3.4, PY + 7.4, z < 0 ? -4.3 : 4.3, 6); }); }
    [-4.3, 4.3].forEach(function (z) { k.cylx(.05, 10.6, B.yellow, -19.1, PY + 7.65, z, 8); });   // 벽을 따라가는 가스 배관
    [[-22, -1.5], [-22, 1.5], [-17, -1.5], [-17, 1.5]].forEach(function (p) { k.cyl(.14, .14, 3.4, B.dark, p[0], PY - .9, p[1], 10); k.box(.5, .3, .5, SUP, p[0], PY - 2.7, p[1]); });   // 바닥 전극 + 받침
    var im = k.inst(new T.SphereGeometry(.42, 10, 8), B.p2, 34), cg = new T.Color(0x999999), ch = new T.Color(HOT), cc = new T.Color();
    A.streams.push({ im: im, n: 34, per: 9, col: true, f: function (u, j) {  // 가루 더미가 액면에 떠서 녹아 줄어든다(회색 → 유리 색)
      var z = (K.rnd(j, 11) - .5) * 5.6; K.putS(im, j, -24 + u * 9.5, PY + 5.85 + (1 - u) * .12, z, (1 - u) * 1.5 + .05, (1 - u) * .7 + .03, (1 - u) * 1.3 + .05); im.setColorAt(j, cc.copy(cg).lerp(ch, K.k01(u * 1.6)));
    } });
  };
  // ----- 03 청징조: 가로 백금 관(아래 절반은 내화벽돌 외피, 위 절반은 잘라 낸 모습), 양 끝 플랜지 + 구리 버스바, 기포가 떠올라 빠짐 -----
  P.fine = function (k, A) {
    k.cylx(.75, 2, B.pt, -12, FYc, 0, 20); k.cylx(.75, 5.4, B.ptGlass, -8.3, FYc, 0, 20, true); k.cylx(.75, 1.6, B.pt, -4.8, FYc, 0, 20);
    k.cylx(.55, 5.4, B.hot, -8.3, FYc, 0, 16);
    k.edge(k.boxT(9.6, 1.3, 2.3, B.brick, -8.5, FYc - .65, 0, 1, 1, true));   // 내화벽돌 외피(아래 절반)
    [-12.6, -4.4].forEach(function (x) { k.cylx(1.2, .16, B.dark, x, FYc, 0, 24); k.edge(k.box(.3, 1.5, .6, B.dark, x, FYc + 1.8, 0)); k.box(.25, .08, 1.5, B.copper, x, FYc + 2.4, -1.05); k.box(.25, 1.3, .08, B.copper, x, FYc + 1.8, -1.8); });   // 플랜지 + 구리 버스바(이름표 없음)
    [-11, -5.6].forEach(function (x) { k.edge(k.box(.5, 3.2, 1.6, B.struct, x, PY + 1.6, 0)); });   // 받침 철골
    k.cyl(.16, .16, 1.6, B.pt, -8.3, FYc + 1.5, 0, 10, true);  // 기포가 나가는 관
    var im = k.inst(new T.SphereGeometry(.09, 8, 6), B.p1, 26);
    A.streams.push({ im: im, n: 26, per: 3.2, f: function (u, j) { var x = -10.8 + K.rnd(j, 21) * 5, q = K.k01(u * 1.4); K.put(im, j, x + (-8.3 - x) * q * q * (u > .5 ? 1 : .2), FYc - .45 + u * 2.6, (K.rnd(j, 22) - .5) * .5 * (1 - q), u > .9 ? (1 - u) * 10 : .6 + K.rnd(j, 23) * .7); } });
  };
  // ----- 04 교반조: 백금 통 + 바깥 단열 원통(벽돌, 앞 1/4 잘라 냄), 백금 축 + 날개 4단, 문형 철골 위 구동부. 0.15바퀴/초 -----
  P.stir = function (k, A) {
    var i;
    k.tube([[-4, FYc, 0], [-3.4, FYc + .2, 0], [-3.1, FYc + 1.8, 0], [-2.2, FYc + 2.2, 0]], .5, B.pt);   // 청징조 → 교반조 위쪽 입구
    k.cyl(1.6, 1.6, 6, B.pt, SX, PY + 4.6, 0, 32, true, Math.PI / 4, Math.PI * 1.5).material.side = T.DoubleSide;
    uvMul(k.cyl(2.16, 2.16, 6, B.brickD, SX, PY + 4.6, 0, 32, true, Math.PI / 4, Math.PI * 1.5), 10, 6).castShadow = S.SHADOW;   // 바깥 단열 원통(지름 1.35배)
    k.cyl(1.6, 1.6, .2, B.pt, SX, PY + 1.6, 0, 32); k.cyl(1.4, 1.4, 5.4, B.meltIn, SX, PY + 4.4, 0, 28);
    k.edge(k.box(3.6, 1.5, 3.6, B.struct, SX, PY + .75, 0));
    var st = new T.Group(); st.position.set(SX, 0, 0); k.g.add(st); A.spin.push({ o: st, ax: "y", w: Math.PI * 2 * .15 });
    var shf = new T.Mesh(new T.CylinderGeometry(.13, .13, 7.6, 10), k.m(B.pt)); shf.position.y = PY + 5.9; st.add(shf);
    for (i = 0; i < 4; i++) for (var b2 = 0; b2 < 2; b2++) { var bl = new T.Mesh(new T.BoxGeometry(2.3, .1, .55), k.m(B.pt)); bl.position.y = PY + 2.6 + i * 1.2; bl.rotation.set(.5, i * Math.PI / 4 + b2 * Math.PI / 2, 0); st.add(bl); }
    K.bake(st);
    k.edge(k.box(1.5, 1.2, 1.5, B.struct, SX, PY + 10.2, 0, true)); k.cyl(.5, .5, .7, B.dark, SX, PY + 9.3, 0, 14); k.edge(k.box(5.6, .25, .6, B.struct, SX, PY + 8.9, 0));   // 구동부(겉모습만) + 문형 프레임 보
    [-2.65, 2.65].forEach(function (dx) { k.box(.25, 8.9, .25, B.struct, SX + dx, PY + 4.45, 0); });
    var im = k.inst(new T.SphereGeometry(.15, 8, 6), B.p1, 44), ca = new T.Color(HOT), cb = new T.Color(0x9a3d06), cm = new T.Color(MELT), cc = new T.Color();
    A.streams.push({ im: im, n: 44, per: 7, col: true, f: function (u, j) {  // 밝기가 다른 두 줄무늬가 돌며 내려가 한 색으로 섞인다
      var a = u * 9 + j * 2.4 + (A.ft || 0) * .94, r = .55 + K.rnd(j, 31) * .65; K.put(im, j, SX + Math.sin(a) * r, PY + 7.1 - u * 5.2, Math.cos(a) * r, 1); im.setColorAt(j, cc.copy(j % 2 ? ca : cb).lerp(cm, K.k01(u * 1.25)));
    } });
  };
  // ----- 05 성형부(주인공): (보울 → 다운커머 →) 입구 관 → 머플 덮개 안 아이소파이프(위 U 홈통 + 아래 쐐기) → 루트 → 리본, 엣지 디렉터, 엣지 롤·당김 롤 -----
  P.form = function (k, A) {
    var i, x6 = new T.Group(); k.g.add(x6); A.x6 = x6;   // x6 = 6장에서 숨기는 것(머플 위판·탑 기둥·발판)
    function toX(f) { var n0 = k.g.children.length; f(); k.g.children.slice(n0).forEach(function (o) { x6.add(o); }); }
    if (!A.site) {
      k.tube([[SX, PY + 1.5, 0], [SX + .2, PY + .9, 0], [1.6, PY + .9, 0], [2.6, PY + 1.0, 0]], .42, B.pt);    // 교반조 바닥 → 보울
      k.cyl(1, .8, 1.5, B.pt, 3, PY + .9, 0, 24); k.cyl(1.1, 1.1, .12, B.dark, 3, PY + 1.7, 0, 24);
      k.cyl(.4, .4, 2.6, B.pt, 3, PY - 1.1, 0, 16); k.tube([[3, PY - 2.3, 0], [3.1, 1.5, 0], [3.9, 1.15, 0], [6.1, 1.15, 0]], .4, B.pt);
    } else k.tube([[5.7, 2.4, 0], [5.7, 1.5, 0], [6.1, 1.15, 0]], .4, B.pt);   // 부지: 다운커머가 위에서 내려온다(scene.js)
    k.cylx(.62, .14, B.dark, 5.7, 1.15, 0, 20);
    var shp = new T.Shape(); [[-HW, TOP], [-.8, TOP], [-.8, .7], [.8, .7], [.8, TOP], [HW, TOP], [HW, SH], [0, ROOT], [-HW, SH]].forEach(function (p, n) { n ? shp.lineTo(p[0], p[1]) : shp.moveTo(p[0], p[1]); });
    var iso = k.mesh(new T.ExtrudeGeometry(shp, { depth: LEN, bevelEnabled: false }), B.stone, X0, 0, 0, true); iso.rotation.y = Math.PI / 2; k.edge(iso, 30);
    [X0 - .2, X1 + .2].forEach(function (x) { k.edge(k.boxT(.4, 4.6, 2.9, B.brick, x, -.2, 0, 1, 1, true)); });   // 양 끝 받침 블록(벽돌)
    [X0 - .42, X1 + .42].forEach(function (x) { var ol = new T.LineLoop(new T.BufferGeometry().setFromPoints(shp.getPoints().map(function (p) { return V(x, p.y, p.x); })), k.m(new T.LineBasicMaterial({ color: 0xcccccc }))); k.g.add(ol); });   // 끝 면에 쐐기 단면 외곽선
    var eds = new T.Shape(); eds.moveTo(-HW - .12, SH + .2); eds.lineTo(HW + .12, SH + .2); eds.lineTo(0, ROOT - .3); eds.lineTo(-HW - .12, SH + .2);
    [X0 + .02, X1 - .08].forEach(function (x) { k.mesh(new T.ExtrudeGeometry(eds, { depth: .06, bevelEnabled: false }), B.pt, x, 0, 0).rotation.y = Math.PI / 2; });   // 엣지 디렉터(백금 삼각판)
    k.box(LEN - .3, .95, 1.56, B.melt, (X0 + X1) / 2, 1.22, 0);   // 홈통에 찬 유리
    // 머플 덮개(SiC): 길이 +10%, 높이 +60%. 뒷벽·양 끝은 불투명, 위판은 투명 .25, 앞판은 .15. 안쪽 벽 히터 띠 4줄
    var mc = (X0 + X1) / 2, ML = LEN * 1.1, MH = (TOP - ROOT) * 1.6, my = 3.7 - MH / 2;
    k.box(ML, MH, .12, B.muffle, mc, my, -1.6, true); [mc - ML / 2, mc + ML / 2].forEach(function (x) { k.box(.12, MH, 3.2, B.muffle, x, my, 0, true); });
    A.mfront = k.keep(k.box(ML, MH, .06, B.muffleF, mc, my, 1.6));   /* 앞판 .15: .25에서는 루트선이 흐려져 내렸다(12 지침 3절 단서) */ toX(function () { k.keep(k.box(ML, .06, 3.2, B.muffleG, mc, 3.7, 0)); });
    for (i = 0; i < 4; i++) k.box(ML - .6, .3, .06, B.heater, mc, my - MH / 2 + .9 + i * 1.5, -1.5);
    // 넘쳐 흐르는 면: 둑 위 → 옆면 → 쐐기면 → 루트(양쪽). 줄무늬가 아래로 0.3/초
    flowTex = flowTex || mkFlowTex();
    var fm = K.std(0xffffff, { map: flowTex, emissive: 0xffffff, emissiveMap: flowTex, emissiveIntensity: .7, transparent: true, opacity: .85, side: T.DoubleSide });
    [-1, 1].forEach(function (sd) {
      var prof = [[.8, TOP + .06], [HW + .05, TOP + .06], [HW + .06, SH], [.02, ROOT - .03]], pos = [], uv = [], idx = [], len = 0, d = [0];
      for (i = 1; i < prof.length; i++) { len += Math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]); d.push(len); }
      prof.forEach(function (p, n) { pos.push(X0 + .15, p[1], sd * p[0], X1 - .15, p[1], sd * p[0]); uv.push(0, 1 - d[n] / len, 1, 1 - d[n] / len); if (n) { var a = n * 2; idx.push(a - 2, a - 1, a, a - 1, a + 1, a); } });
      var g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); k.keep(k.mesh(g, fm));
    });
    k.keep(k.box(LEN - .2, .14, .16, B.white, (X0 + X1) / 2, ROOT - .02, 0)).material.emissive.setHex(HOT);   // 루트: 두 막이 한 장으로 합쳐지는 선
    ribbon(k, ROOT, -7.2, .62);
    // 엣지 롤 한 쌍(판 양 끝만 잡는다, 지름 .35) + 당김 롤 2단. 축은 밖으로 나가 끝에 구동 상자(겉모습만)
    var ROLLM = k.m(new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .5 }));
    [[-3.5, .175, 1.3], [-5, .28, 1.7], [-6.3, .28, 1.7]].forEach(function (r, n) { [RX0 + .1, RX1 - .1].forEach(function (x, e) { [-1, 1].forEach(function (sd) {
      var rl = k.cylx(r[1], r[2], n ? B.dark : B.pt, x + (e ? .3 : -.3), r[0], sd * (r[1] + .05), 14); A.spin.push({ o: rl, ax: "x", w: sd * Math.PI }); if (!A.roll) A.roll = rl;
      for (var mk = 0; mk < 3; mk++) { var an = mk * Math.PI * 2 / 3, s1 = new T.Mesh(new T.BoxGeometry(.04, r[2], .04), ROLLM), s2 = new T.Mesh(new T.BoxGeometry(r[1] * .8, .02, .1), ROLLM); s1.position.set(Math.cos(an) * r[1], 0, Math.sin(an) * r[1]); s2.position.set(Math.cos(an) * r[1] * .5, (e ? 1 : -1) * (r[2] / 2 + .01), Math.sin(an) * r[1] * .5); s2.rotation.y = -an; rl.add(s1); rl.add(s2); }
      K.bake(rl); rl.userData.keep = true;
      k.cylx(.07, 1.6, B.dark, x + (e ? 1.6 : -1.6), r[0], sd * (r[1] + .05), 8);
    }); k.edge(k.box(.8, .9, 1.5, B.struct, x + (e ? 2.5 : -2.5), r[0], 0)); }); });
    // 탑 철골 기둥·보 + 그레이팅 발판 + 노랑 난간(부지에서는 탑 건물이 대신한다)
    if (!A.site) toX(function () {
      [X0 - 1.6, X1 + 1.6].forEach(function (x) { [-2.2, 2.2].forEach(function (z) { k.box(.35, 3.4 - FY, .35, B.struct, x, (3.4 + FY) / 2, z); }); k.box(.3, .3, 4.4, B.struct, x, 3.3, 0); k.box(.3, .3, 4.4, B.struct, x, -6.9, 0); });
      k.box(LEN + 3.4, .3, .3, B.struct, (X0 + X1) / 2, 3.3, -2.2);
      k.grate(LEN + 3, 1.5, (X0 + X1) / 2, -6.72, -3.1); k.box(LEN + 3.4, .2, .2, B.struct, (X0 + X1) / 2, -6.9, -3.85); k.rail(X0 - 1.5, -3.85, X1 + 1.5, -3.85, -6.7);
    });
    K.bake(x6);
    var im = k.inst(new T.SphereGeometry(.22, 10, 8), B.melt, 14), path = A.site ? [V(5.7, 5, 0), V(5.7, 1.5, 0), V(6.2, 1.15, 0)] : [V(SX, PY + 1.4, 0), V(SX + .2, PY + .9, 0), V(3, PY + .9, 0), V(3, 1.6, 0), V(3.6, 1.15, 0), V(6.2, 1.15, 0)], p = V(0, 0, 0);
    A.streams.push({ im: im, n: 14, per: 5, f: function (u, j) { K.polyAt(path, u, p); K.put(im, j, p.x, p.y, p.z, 1); } });
    // 홈통을 따라가다 양쪽 둑을 넘어 쐐기면을 타고 루트에서 만나 리본으로
    var im2 = k.inst(new T.BoxGeometry(.5, .07, .16), B.hot, 85);
    A.streams.push({ im: im2, n: 85, per: 8, f: function (u, j) {
      var xe = X0 + .5 + K.rnd(j, 41) * (LEN - 1), sd = j % 2 ? 1 : -1, x, y, z, q, s = 1;
      if (u < .28) { q = u / .28; x = X0 + .3 + (xe - X0 - .3) * q; y = TOP + .02; z = sd * .35; }
      else if (u < .4) { q = (u - .28) / .12; x = xe; y = TOP + .08; z = sd * (.35 + q * (HW - .3)); }
      else if (u < .58) { q = (u - .4) / .18; x = xe; y = TOP - q * (TOP - SH); z = sd * (HW + .09); }
      else if (u < .82) { q = (u - .58) / .24; x = xe; y = SH + q * (ROOT - SH); z = sd * (HW + .09) * (1 - q); }
      else { q = (u - .82) / .18; x = xe; y = ROOT - q * 2.6; z = 0; s = 1 - q; }
      _put(im2, j, x, y, z, s, u >= .28);
    } });
  };
  // 스캐너 바 몸체(3장 06 부품. 7장 경보 장면도 같이 쓴다): 바 + 측정 머리 15개(리본을 향함, 머리 면 흰 emissive) + 바 위 케이블 체인 12토막
  P.scanBar = function (k, xs) {
    var body = k.edge(k.box(BX1 - BX0, .4, .4, B.stay, (BX0 + BX1) / 2, MY, 1.8, true)); [BX0 + .3, BX1 - .3].forEach(function (x) { k.box(.3, .3, .9, B.struct, x, MY, 1.3); });
    xs.forEach(function (x) { k.cyl(.08, .08, .36, B.stay, x, MY, 1.44, 10).rotation.x = Math.PI / 2; k.cyl(.08, .08, .02, B.headW, x, MY, 1.25, 10).rotation.x = Math.PI / 2; });
    for (var i = 0; i < 12; i++) k.box(1.06, .1, .2, B.joint, BX0 + .68 + i * 1.2, MY + .26, 1.96);
    return body;
  };
  P.ptX = function (n) { return RX0 + .6 + n * (RX1 - RX0 - 1.2) / (PT.length - 1); };
  P.dim = { MY: MY, RX0: RX0, RX1: RX1, BX0: BX0, BX1: BX1 };
  // ----- 06 성형 직후 측정: 차폐 벽 + 가로 슬릿 + 스캐너 바 하나 + 데이터 표시점 15 -----
  P.meas = function (k, A) {
    ribbon(k, -7.2, -10, .5);
    k.edge(k.box(BX1 - BX0 + .4, 1.05, .2, B.struct, (BX0 + BX1) / 2, MY + .68, .9, true)); k.edge(k.box(BX1 - BX0 + .4, 1.05, .2, B.struct, (BX0 + BX1) / 2, MY - .68, .9, true));
    P.scanBar(k, PT.map(function (p, n) { return P.ptX(n); }));
    A.scan = [k.keep(k.box(.5, .6, .3, B.white, BX0, MY, 2.05)), k.keep(k.box(.09, 1.5, .04, B.white, BX0, MY, .08))];   // 머리 + 판 위 스캔선(움직임만 보인다. 값은 6·7장)
    A.dots = [];
    PT.forEach(function (p, n) {
      var x = P.ptX(n), mt = p.representative ? B.red : p.eligible ? B.p1 : B.grey6, d = k.keep(k.mesh(new T.SphereGeometry(.17, 12, 10), mt, x, MY + .42, 1.8));
      if (!p.eligible) [-1, 1].forEach(function (s) { var c = k.box(.5, .07, .07, B.grey6, x, MY + .86, 1.8); c.rotation.z = s * Math.PI / 4; });   // × 표시
      A.dots.push(d);
    });
  };
  // ----- 범위 밖: 서냉로(양쪽 판형 히터 + 안내 롤 6쌍, 판 양 끝만) + 절단(회색 .25 + 외곽선) -----
  P.cool = function (k, A) {
    ribbon(k, -10, RB, .25);
    [-1.4, 1.4].forEach(function (z) { k.edge(k.box(BX1 - BX0 + .6, 2.4, .2, B.out, (BX0 + BX1) / 2, -11.3, z)); });
    var gr = k.inst(new T.CylinderGeometry(.1, .1, 1.2, 8).rotateZ(Math.PI / 2), B.out, 24), n = 0;
    for (var i = 0; i < 6; i++) [RX0 + .3, RX1 - .3].forEach(function (x) { [-.16, .16].forEach(function (z) { K.put(gr, n++, x, -10.35 + i * .38, z, 1); }); }); gr.instanceMatrix.needsUpdate = true;
    k.edge(k.box(BX1 - BX0, .3, .3, B.out, (BX0 + BX1) / 2, -12.9, .5)); k.edge(k.box(.7, .6, .6, B.out, 12, -12.9, .9));
    k.edge(k.box(RX1 - RX0, .08, 2.6, B.out, (RX0 + RX1) / 2, FY + .3, 2.4));
  };
  // 움직임 한 번(입자·회전·주사선). ft = 그 장면의 흐름 시간
  S.partsUpd = function (A, t) {
    A.ft = t;
    A.streams.forEach(function (s) { for (var j = 0; j < s.n; j++) s.f((t / s.per + j / s.n + K.rnd(j, 99) * .15) % 1, j); s.im.instanceMatrix.needsUpdate = true; if (s.col && s.im.instanceColor) s.im.instanceColor.needsUpdate = true; });
    A.spin.forEach(function (s) { if (s.ax === "y") s.o.rotation.y = t * s.w; else s.o.rotation.x = t * s.w; });
    if (flowTex) flowTex.offset.y = t * .3;
    if (A.scan) { var sx = 6.52 + ((t / 2) % 1) * 14.96; A.scan[0].position.x = sx; A.scan[1].position.x = sx; }   // 주사선: 2초에 한 번
  };

  function build(renderer) {
    scene = new T.Scene(); scene.background = new T.Color(0x000000); scene.fog = new T.Fog(0x000000, 80, 220); K.night(scene, [-5, 0, 0], 45, 1024);
    K.floor(scene, -5, 0, 160, 80, FY);
    K.glow(scene, -19, 14, 3, 20); K.glow(scene, 14, -4, 4, 26);
    plant = new T.Group(); scene.add(plant);
    KEYS.forEach(function (k) { var g = new T.Group(); plant.add(g); G[k] = K.kit(g); });
    var bg = new T.Group(); plant.add(bg); baseK = K.kit(bg);
    var i;
    // 작업대(용해~교반이 올라앉은 층) + 다리, 바닥 방향 화살표 띠
    baseK.box(42, .3, 10, B.struct, -15.5, PY - .15, 0).receiveShadow = S.SHADOW;
    for (i = 0; i < 8; i++) baseK.box(.4, PY - FY, .4, B.struct, -36 + (i % 4) * 13.6, (PY + FY) / 2, i < 4 ? -4.6 : 4.6);
    // v6: 작업대 뒤 난간·배관 받침대(가스·냉각수·공기 3줄)·바닥 안전선·현장 조작반(겉모습만, 설명용 예시)
    baseK.rail(-36.4, -4.9, 5.4, -4.9, PY); baseK.box(13.4, .03, .14, B.yellow, -19, PY + .02, 4.75);
    for (i = 0; i < 5; i++) { baseK.box(.25, 11.2, .25, B.struct, -34 + i * 9.6, PY + 5.6, -5.5); baseK.box(.2, .2, 1.5, B.struct, -34 + i * 9.6, PY + 10.5, -4.9); }
    [[B.yellow, -4.4], [B.pipeB, -4.9], [B.pipeA, -5.3]].forEach(function (a) { baseK.cylx(.14, 40.4, a[0], -14.8, PY + 10.75, a[1], 10); });
    [-22.5, -19.1, -15.7].forEach(function (x) { baseK.cyl(.05, .05, 3.1, B.yellow, x, PY + 9.2, -4.4, 6); });   // 버너로 내려가는 가스 가지관
    baseK.box(.9, 1.1, .5, B.cab, 2.9, PY + .55, 3.9, true); baseK.box(.8, .5, .06, B.headW, 2.9, PY + 1.45, 3.9).rotation.x = -.35;
    K.bake(bg);
    S.arrows = baseK.inst(new T.ConeGeometry(.7, 1.6, 3), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .5, toneMapped: false }), 14);
    // 누를 자리(설비 → 노드 선택). 설비 상자보다 사방 10% 크게
    KEYS.forEach(function (k) { var b = BOX[k], m = new T.Mesh(new T.BoxGeometry((b[3] - b[0]) * 1.1, (b[4] - b[1]) * 1.1, (b[5] - b[2]) * 1.1), new T.MeshBasicMaterial({ visible: false })); m.position.set((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2); m.userData.key = k; G[k].g.add(m); pickP.push(m); });
    KEYS.forEach(function (k) { P[k](G[k], A3); K.bake(G[k].g); });
    S._roll = A3.roll;
    ring6 = new T.Mesh(new T.TorusGeometry(.34, .05, 8, 28), new T.MeshBasicMaterial({ color: RED, depthTest: false, toneMapped: false })); ring6.renderOrder = 9; ring6.visible = false; G.meas.g.add(ring6);
    // 4장에서만 보이는 센서(실제 컬럼이 있는 것만 — 03 결정 27·31): 벽 환경 센서 상자, 원료 성질 기록 단말 3, 공정 값 계기 상자 3, 온도계 봉 3, (스캐너 바는 위에 있음)
    // 크기는 12 지침 4-2 값(0.6배 장면 단위)을 장면에서 알아볼 수 있게 1.5배로 키웠다
    sensG = new T.Group(); plant.add(sensG); var sk = K.kit(sensG); sensG.visible = false; S.sens = {}; S.sensPick = [];
    function sens(key, x, y, z, r) { var m = new T.Mesh(new T.SphereGeometry(r || 1.1, 8, 6), new T.MeshBasicMaterial({ visible: false })); m.position.set(x, y, z); m.userData.key = key; sensG.add(m); if (!S.sens[key]) S.sens[key] = { p: V(x, y, z) }; S.sensPick.push(m); }
    sk.edge(sk.boxT(.3, 5, 6.7, B.wall, -37.2, PY + 2.5, -1, 4, 0)); sk.edge(sk.box(.3, 1, .75, B.p1, -36.9, PY + 3.6, -1)); for (i = 0; i < 4; i++) sk.box(.04, .06, .6, B.joint, -36.74, PY + 3.3 + i * .2, -1); sens("env", -36.9, PY + 3.6, -1);
    [2.6, 0, -2.6].forEach(function (z) {
      sk.box(.12, 2.5, .12, B.struct, -33.8, PY + 1.25, z + 1); var sc = sk.box(1, .75, .1, B.joint, -33.8, PY + 2.7, z + 1); sc.rotation.x = -.5; sk.box(.84, .6, .02, B.headW, -33.8, PY + 2.73, z + 1.06).rotation.x = -.5; sens("prop", -33.8, PY + 2.7, z + 1, .9);   // 원료 성질 기록 단말(기둥 + 기울어진 화면)
      sk.edge(sk.box(1.25, 1, .38, B.cab, -29, 10.3, z + .72)); for (var d = 0; d < 3; d++) sk.cyl(.13, .13, .03, B.headW, -29.4 + d * .4, 10.3, z + .93, 12).rotation.x = Math.PI / 2; sk.cyl(.05, .05, .9, B.struct, -29, 9.6, z + .6, 6); sens("feed", -29, 10.3, z + .8, .9);   // 공정 값 계기 상자(원형 눈금판 3)
    });
    function probe(key, x, y, z, a) { var g = new T.Group(); g.position.set(x, y, z); g.rotation.x = a; sensG.add(g); var rod = new T.Mesh(new T.CylinderGeometry(.06, .06, 2.5, 8), sk.m(B.pt)); rod.position.y = .65; g.add(rod); var hd = new T.Mesh(new T.BoxGeometry(.38, .38, .38), sk.m(B.cab)); hd.position.y = 2.05; g.add(hd); sens(key, x, y + 2.05 * Math.cos(a), z + 2.05 * Math.sin(a)); }   // 온도계 봉(벽에 30° 꽂힘) + 머리 상자
    probe("t1", -17, PY + 8.7, 2.4, Math.PI / 3); probe("t2", -5.6, FYc + .5, .3, Math.PI / 6); probe("t3", SX + 1.2, PY + 6.6, 1.8, Math.PI / 3);
    K.bake(sensG);
    S.sens.scan = { p: V((BX0 + BX1) / 2, MY, 1.9) }; var sp = new T.Mesh(new T.BoxGeometry(BX1 - BX0, 1, 1), new T.MeshBasicMaterial({ visible: false })); sp.position.copy(S.sens.scan.p); sp.userData.key = "scan"; sensG.add(sp); S.sensPick.push(sp);
    S.equipPick = pickP;

    // 이름표(한 번에 4개 이하): 고른 설비에 따라
    function fl(t) { return S.fill ? S.fill(t) : t; }
    K.lab("plant", fl(C.lbl3.feed), V(-31, 13.9, 0), function () { return sel === "all" || sel === "feed"; }, null, "", function (w, h, px, py, hw, hh) { return [16 + hw, 50 + hh]; });
    K.lab("plant", fl(C.lbl3.meas), V(BX0 + .6, MY, 1.9), function () { return sel === "meas" || sel === "form"; }, null, "", function (w, h, px, py, hw, hh) { return [16 + hw, h - 12]; });   // 칸 왼쪽 아래 빈 바닥 → 스캐너 바
    K.lab("plant", fl(C.lbl3.cool), V(BX1 + .3, -11.3, 1.5), function () { return sel === "all" || sel === "meas"; }, null, "dash", function (w, h, px, py, hw, hh) { return [w - 20 - hw, Math.min(h - 12, py + 40 + hh)]; });   // 서냉 구간 오른쪽 바깥
    C.nodes3.slice(1, 7).forEach(function (n) { var b = BOX[n.key];   /* 01~06 이름표(전체 보기) */ K.lab("plant", n.id + " " + n.name, V((b[0] + b[3]) / 2, n.key === "form" ? 4.6 : b[4] + .3, 0), function () { return sel === "all"; }, function () { S.onPick && S.onPick("plant", n.key); }); });

    K.reg("plant", { scene: scene, upd: upd, lim: [8, 200], pick: function () { return pickP; }, fit: function (d) { cam(d); }, enter: function () { home(1); sensG.visible = !explodeTo; S.setNode(sel, 0); }, dbg: function () { return K.boxPx(shift(BOX[sel === "all" ? "form" : sel], sel === "all" ? "form" : sel)).map(Math.round); } });
    K.reg("pred", { scene: scene, upd: upd, lim: [4, 120], fit: function (d) { cam6(d); }, enter: function () { home(1); KEYS.forEach(function (q) { G[q].g.visible = q === "form" || q === "meas"; K.edgeOp(G[q].g, .12); K.fade(G[q].g, 1); }); baseK.g.visible = false; A3.x6.visible = false; ring6.visible = true; P6.spin = true; S.predPoint(P6.pt); cam6(0); },
      leave: function () { KEYS.forEach(function (q) { G[q].g.visible = true; }); baseK.g.visible = true; A3.x6.visible = true; ring6.visible = false; }, dbg: function () { return K.boxPx(BOX6).map(Math.round); } });
  }
  var BOX6 = [7.2, -9.1, 1.4, 20.8, -7.4, 2.2];   // 6장 주인공 = 측정 바(측정점 15개·고리·×)
  function home(sc) { if (plant.parent !== scene) scene.add(plant); plant.scale.setScalar(sc); plant.position.set(0, 0, 0); sensG.visible = false; }
  function shift(b, k) { var e = EX[k], q = explodeTo; return e ? [b[0] + e[0] * q, b[1] + e[1] * q, b[2], b[3] + e[0] * q, b[4] + e[1] * q, b[5]] : (q ? [b[0] - 11, b[1] - 7.4, b[2], b[3] + 7, b[4] + 4, b[5]] : b); }
  function cam(dur) { if (K.mode() !== "plant") return; var c = K.frame(shift(BOX[sel], sel), CAM[sel], sel === "all" ? [6, 46, 6, 40] : sel === "form" ? [16, 48, 16, 40] : sel === "feed" ? [40, 90, 40, 48] : [36, 54, 36, 46]); K.flyTo(c.tgt, c, dur); }
  function cam6(dur) { if (K.mode() !== "pred") return; var c = K.frame(BOX6, { th: 0, ph: 1.3 }, [12, 20, 12, 44]); if (P6.spin && K.orb.rul) c.th = K.orb.th; K.orb.rul = true; K.flyTo(c.tgt, c, dur); }
  function upd(dt, now, tt) {
    if (playing && !K.reduce) ft += dt;
    S.partsUpd(A3, ft);
    for (var i = 0; i < 14; i++) { var a = (i + (ft * 1.5) % 1) * 4.2 - 34; K.put(S.arrows, i, a, FY + .08, 6.2, 1, 0, 0); }   // 바닥 화살표 띠(왼 → 오)
    S.arrows.instanceMatrix.needsUpdate = true; S.arrows.rotation.set(0, 0, 0);
    if (explodeK !== explodeTo) { var st = K.reduce ? 1 : dt / 1.2; explodeK = explodeTo > explodeK ? Math.min(explodeTo, explodeK + st) : Math.max(explodeTo, explodeK - st); }
    var ek = K.mode() === "plant" ? K.ease(explodeK) : 0; KEYS.forEach(function (k) { G[k].g.position.set(EX[k][0] * ek, EX[k][1] * ek, 0); });
    if (K.mode() === "pred") { if (P6.spin && !K.dragging() && !K.flying() && !K.reduce) { P6.sw = (P6.sw || 0) + dt * .26; K.orb.th += dt * .065 * Math.cos(P6.sw); } ring6.quaternion.copy(K.camera().quaternion); }   // 좌우 ±0.25rad로 천천히 흔든다(최대 3.7°/초). 한 바퀴 돌리면 바가 옆으로 서서 측정점이 안 보인다
  }
  // 화살표 원뿔을 +x로 눕힌다(한 번)
  S.builders = (S.builders || []).concat([function (r) { build(r); S.arrows.geometry.rotateZ(-Math.PI / 2); }]);

  // ---------- 공개 함수 ----------
  // 고른 설비만 또렷하게(.14로 흐림). 테두리 선은 평소 .12, 고른 설비·분해 때 .45
  function look() { KEYS.forEach(function (k) { K.edgeOp(G[k].g, explodeTo || sel === k ? .45 : .12); K.fade(G[k].g, sel === "all" || sel === k ? 1 : .14); }); if (sel === "all") K.fade(G.cool.g, 1); }
  S.setNode = function (key, dur) { sel = key; look(); cam(dur == null ? 1000 : dur); };
  S.explode = function (on) { explodeTo = on ? 1 : 0; if (K.mode() === "plant") sensG.visible = !on; look(); cam(1000); };   // 센서 자리 표시는 분해 때 숨긴다(설비와 같이 밀리지 않는다)
  S.flowPlay = function (on) { playing = on; };
  S.plantPt = function () { var b = shift(BOX[sel === "all" ? "form" : sel], sel === "all" ? "form" : sel), q = K.boxPx(b); return [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; };
  S.predPoint = function (pt) { P6.pt = pt; var d = A3.dots[pt]; if (d) { ring6.position.copy(d.position); } };
  S.predSpin = function (on) { P6.spin = on; };
  S.predPx = function () { var a = A3.dots[0].position, b = A3.dots[A3.dots.length - 1].position, p = ring6.position, q = K.boxPx([a.x, a.y, a.z, b.x, b.y, b.z]), r = K.boxPx([p.x, p.y - .39, p.z, p.x, p.y + .39, p.z]); return [Math.round(q[2] - q[0]), Math.round(r[3] - r[1])]; };   // 검증용: 측정점 15개 폭, 고리 지름(px)
  S.rollRot = function () { return +S._roll.rotation.x.toFixed(3); };   // 검증용: 롤 회전 각
  S.muffleFront = function (op) { A3.mfront.material.opacity = op; A3.mfront.material.userData.op = op; };   // 머플 앞판 투명도(루트선이 가려지면 .15로)
  S.rootPx = function () { return K.boxPx([X0, ROOT - .1, 0, X1, ROOT + .1, 0]).map(Math.round); };   // 검증용: 루트선 화면 상자
  // 4장이 모형을 옮겨 쓸 때
  S.plantTo = function (sc, parent, x, y) { parent.add(plant); plant.scale.setScalar(sc); plant.position.set(x, y, 0); sensG.visible = true; KEYS.forEach(function (k) { G[k].g.visible = true; G[k].g.position.set(0, 0, 0); K.edgeOp(G[k].g, .12); K.fade(G[k].g, 1); }); baseK.g.visible = true; A3.x6.visible = true; };
  S.plantBox = function (k) { return BOX[k]; };
  S.plantUpd = upd;
})();
