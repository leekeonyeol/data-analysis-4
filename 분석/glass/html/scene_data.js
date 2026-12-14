// 4장 데이터 흐름(설비·센서 → 수집함·서버 → 처리 정거장 8곳 → 모델·예측), 5장 AI 학습(정거장 6곳, 03은 지도/비지도 두 갈래).
// 장면의 수는 전부 glass_data.js에서 읽는다(G_ZONES·G_ENV·G_INPUTS·G_POINTS·G_FLOW4·G_SPLIT·G_LEARN5·G_PRED6). 5장 나무·층 그림은 개념 시각화.
(function () {
  var S = window.Scene3D; if (!S.ok) return;
  var K = S._, T = K.T, B = K.B, V = K.V, RED = K.RED, C = window.C, D = window;
  function fl(t) { return S.fill ? S.fill(t) : t; }
  function bm(c, o) { return new T.MeshBasicMaterial(Object.assign({ color: c, toneMapped: false }, o || {})); }   // 데이터 색은 톤 매핑에서 뺀다(12 지침 1-1)
  var CELL = new T.BoxGeometry(.34, .34, .34), W = new T.Color(0xffffff), DIM = new T.Color(0x333333), G9 = new T.Color(0x999999), GC = new T.Color(0xcccccc), CR = new T.Color(RED), G6 = new T.Color(0x666666), G2 = new T.Color(0x222222);
  function grid(im, i0, n, cx, cy, per, pitch, colf, z) {  // 칸 n개를 per개씩 줄바꿈해 놓는다(가운데 = cx, cy)
    var rows = Math.ceil(n / per), w = (Math.min(n, per) - 1) * pitch, h = (rows - 1) * pitch;
    for (var i = 0; i < n; i++) { K.put(im, i0 + i, cx - w / 2 + (i % per) * pitch, cy + h / 2 - Math.floor(i / per) * pitch, z || 0, 1); im.setColorAt(i0 + i, colf(i)); }
    return [cx - w / 2 - .2, cy - h / 2 - .2, cx + w / 2 + .2, cy + h / 2 + .2];
  }

  // ================= 4장(12 고도화지침 4절) =================
  // 왼쪽 → 오른쪽: A 설비(3장 모형 0.6배 + 실제 컬럼이 있는 센서만) → B 현장 수집함 → 기록 서버 → C 처리 정거장 01~08 → D 모델(5장) → 예측(6장).
  // 입력 길 = 실선(흰 .45), 정답 쪽 길(스캐너 바) = 점선(z를 1.2 앞으로). 길 위로 꾸러미(데이터 조각)와 V자가 6 단위/초로 흐른다. 수집함·서버·길 모양은 설명용 예시다
  var fs, F = { step: 0, sen: "scan", eq: null, hov: null, shown: false }, PX = -30, PS = .6, FY4 = -8.4, strip, SX0 = -50, SP = .3, sPts = {}, rings = {}, ST = [], STX = function (i) { return i * 22; }, RANGE = {}, COLS = {};
  var HX = -9.5, RX = -5.5, TY = 4.4, TZ = 3.4, PYL = -2.3, PZL = 1.9, VEL = 6, TRUNK, ANS, pk, pkS, chev, selLine, hovRing, EQB = {}, hubPick = [], gatePiece, END;
  var SENK = ["env", "prop", "feed", "t1", "t2", "t3"];   // 입력 쪽 센서(실선). scan은 정답 쪽(점선)
  function sw(p) { return V(PX + p.x * PS, p.y * PS, p.z * PS); }
  function cellX(no) { return SX0 + (no - 1) * SP; }
  function plen(pts) { var L = 0; for (var i = 0; i < pts.length - 1; i++) L += pts[i].distanceTo(pts[i + 1]); return L; }
  function at(pts, d, out) { for (var i = 0; i < pts.length - 1; i++) { var l = pts[i].distanceTo(pts[i + 1]); if (d <= l || i === pts.length - 2) return out.copy(pts[i]).lerp(pts[i + 1], l ? Math.min(1, d / l) : 0); d -= l; } }
  function buildFlow() {
    fs = new T.Scene(); fs.background = new T.Color(0x000000); fs.fog = new T.Fog(0x000000, 80, 220); K.night(fs, [-30, 0, 0], 45, 1024); K.floor(fs, 60, 0, 340, 80, FY4);
    var Z = D.G_ZONES, FL = D.G_FLOW4, IN = D.G_INPUTS, i, s;
    RANGE = { env: D.G_ENV.col_ranges[0], prop: Z[0].col_ranges[0], feed: Z[0].col_ranges[0], t1: Z[1].col_ranges[0], t2: Z[2].col_ranges[0], t3: Z[3].col_ranges[0], scan: Z[5].col_ranges[0], out: [Z[6].col_ranges[0][0], Z[6].col_ranges[1][1]] };
    S.flowRange = RANGE;
    // 센서가 채우는 칸: 원료 성질 단말·공정 값 계기 상자는 같은 3~38번을 묶음(G_INPUTS.group)으로 나눈다
    Object.keys(RANGE).forEach(function (k) { COLS[k] = function (no) { return no >= RANGE[k][0] && no <= RANGE[k][1]; }; });
    COLS.prop = function (no) { var r = IN[no - 1]; return !!r && r.machine !== "-" && /물성/.test(r.group); }; COLS.feed = function (no) { var r = IN[no - 1]; return !!r && r.machine !== "-" && !/물성/.test(r.group); };
    S.flowCols = function (k) { var n = 0; for (var q = 1; q <= D.G_META.data_cols; q++) if (COLS[k](q)) n++; return n; };
    // 115칸 한 줄(설비 앞 바닥). 칸 색 = 고른 센서(수집) 또는 그 단계에서 쓰는 칸
    var k = K.kit(new T.Group()); fs.add(k.g);
    k.box(D.G_META.data_cols * SP + .6, .12, 1.2, B.struct, SX0 + (D.G_META.data_cols - 1) * SP / 2, FY4 + .3, 7);
    strip = new T.InstancedMesh(new T.BoxGeometry(.24, .7, .7), bm(0xffffff), D.G_META.data_cols); strip.frustumCulled = false; fs.add(strip);
    for (i = 0; i < D.G_META.data_cols; i++) K.put(strip, i, cellX(i + 1), FY4 + .75, 7, 1);
    // B 모으기: 케이블 받침(작업대 위 2) → 현장 수집함(문에 흰 표시등 3) → 기록 서버 랙(앞면 흰 표시등 8). 크기는 지침 값의 2배(장면에서 알아볼 수 있게)
    k.box(44, .08, .5, B.struct, -31, TY - .1, TZ); k.box(44, .08, .5, B.struct, -31, TY - .1, TZ + 1.2); for (i = 0; i < 6; i++) k.box(.15, TY - FY4, .15, B.struct, -52 + i * 8.4, (TY + FY4) / 2 - .1, TZ + .6);
    k.box(8.4, .2, 3, B.struct, -7.5, -2.7, 0).receiveShadow = S.SHADOW; for (i = 0; i < 4; i++) k.box(.2, FY4 * -1 - 2.8, .2, B.struct, -11 + (i % 2) * 7, (FY4 - 2.8) / 2, i < 2 ? -1.2 : 1.2);
    k.edge(k.box(1.6, 4, 1, B.cab, HX, -.6, 0, true)); for (i = 0; i < 3; i++) k.box(.16, .16, .04, B.white, HX - .4 + i * .4, .8, .52); k.box(.08, 1, .04, B.joint, HX + .55, -.6, .52);
    k.edge(k.box(1.2, 4, 2, B.joint, RX, -.6, 0, true)); for (i = 0; i < 8; i++) k.box(.1, .1, .04, B.white, RX - .42 + i * .12, 1.0, 1.02); for (i = 0; i < 5; i++) k.box(1, .04, .04, B.cab, RX, .5 - i * .55, 1.02);
    K.bake(k.g);
    // 길: 센서 → 세로 내림선 → 케이블 받침 → 수집함 / 수집함 → 서버 → 정거장 01~08 → 모델(5장) → 예측(6장)
    END = STX(7) + 7.5;
    Object.keys(S.sens).forEach(function (key) { var w = sw(S.sens[key].p), tz = key === "scan" ? TZ + 1.2 : TZ, hz = key === "scan" ? .4 : 0; sPts[key] = [w, V(w.x, w.y, tz), V(w.x, TY, tz), V(HX, TY, tz), V(HX, TY, hz), V(HX, 1.4, hz)]; });
    TRUNK = [V(HX + .8, 0, 0), V(RX, 0, 0), V(-4.2, 0, 0), V(-3.6, 0, PZL), V(-3.6, PYL, PZL), V(END, PYL, PZL)];
    ANS = sPts.scan.concat([V(HX + .8, 0, .6), V(-3.6, 0, PZL + 1.2), V(-3.6, PYL, PZL + 1.2), V(END, PYL, PZL + 1.2), V(END + .6, PYL, PZL)]);
    var LM = bm(0xffffff, { transparent: true, opacity: .45, toneMapped: false }), solid = K.segLine(60, .06, LM, fs), n = 0, _a = V(0, 0, 0), _b = V(0, 0, 0);
    function seg(m, a, b) { K.setLine(m, [a, b]); }
    var segs = []; SENK.forEach(function (q) { for (i = 0; i < sPts[q].length - 1; i++) segs.push([sPts[q][i], sPts[q][i + 1]]); }); for (i = 0; i < TRUNK.length - 1; i++) segs.push([TRUNK[i], TRUNK[i + 1]]); segs.push([V(END + 1.6, PYL, PZL), V(END + 5, PYL, PZL)]);
    var allp = []; segs.forEach(function (sg) { allp.push(sg[0], sg[1]); });
    (function () { var UP = V(0, 1, 0), m4 = new T.Matrix4(), q4 = new T.Quaternion(), s4 = V(1, 1, 1), d4 = V(0, 0, 0), c4 = V(0, 0, 0);
      function put(m, idx, a, b) { d4.subVectors(b, a); var len = d4.length() || 1e-4; q4.setFromUnitVectors(UP, d4.divideScalar(len)); s4.set(1, len, 1); m.setMatrixAt(idx, m4.compose(c4.addVectors(a, b).multiplyScalar(.5), q4, s4)); }
      segs.forEach(function (sg, q) { put(solid, q, sg[0], sg[1]); }); solid.count = segs.length; solid.instanceMatrix.needsUpdate = true;
      var AL = plen(ANS), nd = Math.floor(AL / .7), dash = K.segLine(nd, .06, LM, fs); for (i = 0; i < nd; i++) put(dash, i, at(ANS, i * .7, _a).clone(), at(ANS, i * .7 + .4, _b).clone()); dash.count = nd; dash.instanceMatrix.needsUpdate = true;   // 정답 쪽 길: 0.4 칠하고 0.3 비우는 점선
      selLine = K.segLine(1, .09, bm(RED, { toneMapped: false }), fs); S._selSeg = function (x0, x1) { put(selLine, 0, V(x0, PYL, PZL), V(x1, PYL, PZL)); selLine.count = 1; selLine.instanceMatrix.needsUpdate = true; };
    })();
    // 꾸러미: 작은 판(센서~수집함, 정답 쪽 길) / 115칸 띠 꾸러미(수집함 뒤. 72번부터는 범위 밖이라 어둡게) / 길 위 V자
    pk = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), bm(0xffffff, { toneMapped: false }), 60); pk.frustumCulled = false; fs.add(pk);
    var sc = document.createElement("canvas"); sc.width = D.G_META.data_cols; sc.height = 1; var sx = sc.getContext("2d"); for (i = 0; i < D.G_META.data_cols; i++) { sx.fillStyle = i + 1 >= RANGE.out[0] ? "#555" : (i % 2 ? "#fff" : "#ddd"); sx.fillRect(i, 0, 1, 1); }
    var stx = new T.CanvasTexture(sc); stx.encoding = T.sRGBEncoding; stx.magFilter = T.NearestFilter;
    pkS = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), bm(0xffffff, { map: stx, toneMapped: false }), 12); pkS.frustumCulled = false; fs.add(pkS);
    var vg = new T.BufferGeometry(); vg.setAttribute("position", new T.Float32BufferAttribute([-.125, .125, 0, -.065, .125, 0, .125, 0, 0, -.125, .125, 0, .125, 0, 0, .065, 0, 0, -.125, -.125, 0, .065, 0, 0, .125, 0, 0, -.125, -.125, 0, .125, 0, 0, -.065, -.125, 0], 3));
    chev = new T.InstancedMesh(vg, bm(0xffffff, { side: T.DoubleSide, toneMapped: false, transparent: true, opacity: .8 }), 100); chev.frustumCulled = false; fs.add(chev);
    hovRing = new T.Mesh(new T.TorusGeometry(1, .03, 8, 48), bm(RED, { toneMapped: false })); hovRing.rotation.x = Math.PI / 2; hovRing.visible = false; fs.add(hovRing);
    // 센서의 빨강 고리(1.5초마다 퍼짐)
    Object.keys(S.sens).forEach(function (key) { var rg = new T.Mesh(new T.RingGeometry(.55, .7, 28), bm(RED, { transparent: true, side: T.DoubleSide, depthTest: false, toneMapped: false })); rg.position.copy(sPts[key][0]); rg.renderOrder = 8; fs.add(rg); rings[key] = rg; });
    // 설비 상자(누르면 패널·카메라): 3장 상자를 0.6배 장면 좌표로. 환경 센서 벽 조각과 수집함·서버는 따로
    ["feed", "melt", "fine", "stir", "form", "meas"].forEach(function (q) { var b = S.plantBox(q); EQB[q] = [PX + b[0] * PS, b[1] * PS, b[2] * PS, PX + b[3] * PS, b[4] * PS, b[5] * PS]; });
    EQB.env = [PX - 37.6 * PS, 4 * PS, -4.4 * PS, PX - 36.4 * PS, 9 * PS, 2.4 * PS]; EQB.hub = [HX - 1.2, -2.8, -1.2, RX + 1, 1.6, 1.2];
    var hp = new T.Mesh(new T.BoxGeometry(6.6, 4.8, 2.6), bm(0, { visible: false })); hp.position.set(-7.5, -.6, 0); hp.userData.key = "hub"; fs.add(hp); hubPick.push(hp);
    // 처리 정거장 8곳: 처리 전 칸 묶음 | 문(처리) | 처리 후 칸 묶음
    var dimIn = {}, dimR9 = {}; IN.forEach(function (r) { if (r.drop === "fit 상수") dimIn[r.no] = 1; if (!r.used_main && r.drop !== "fit 상수") dimR9[r.no] = 1; });
    var in38 = IN.filter(function (r) { return r.drop !== "fit 상수"; }), files = Object.keys(FL[5].files).map(function (f) { return FL[5].files[f]; });
    var gk = K.kit(new T.Group()); fs.add(gk.g);
    for (s = 0; s < 8; s++) {
      var x = STX(s), im = new T.InstancedMesh(CELL, bm(0xffffff), 300); im.frustumCulled = false; fs.add(im); var n0 = 0, st = { im: im, x: x, lab: [] }, f = FL[s], bb, ab;
      gk.box(s === 5 ? 21 : 13.6, .2, 3, B.struct, x + (s === 5 ? 3.6 : 0), -2.6, 0).receiveShadow = S.SHADOW; gk.box(.15, 5.6, .15, B.dark, x - .6, .3, -1.8); gk.box(.15, 5.6, .15, B.dark, x - .6, .3, -.9); gk.box(.2, .2, 1.1, B.dark, x - .6, 3.1, -1.35);
      for (i = 0; i < 2; i++) gk.box(.2, 2.2, .2, B.struct, x - 3.3 + i * 6.6, -1.5, 0);
      var nb = s < 3 || s === 5 ? D.G_META.cols : f.before_cols;
      bb = grid(im, 0, nb, x - 3.3, .6, 12, .44, function () { return W; }); n0 = nb;
      if (s === 5) { ab = [1e9, 0, -1e9, 0]; files.forEach(function (fi, q) { var b = grid(im, n0, fi[1], x + 2.6 + q * 4, .6, 8, .44, function () { return q === 2 ? CR : q ? GC : W; }); n0 += fi[1]; ab = [Math.min(ab[0], b[0]), -1, Math.max(ab[2], b[2]), 2.4]; }); }
      else if (s === 7) { ab = grid(im, n0, f.after_cols, x + 3.3, .6, 12, .44, function (q) { return q < 36 ? W : q < 72 ? GC : G9; }); n0 += f.after_cols; }
      else {
        var na = s < 3 ? D.G_META.cols : f.before_cols;   // 뺀 칸은 자리를 남기고 어둡게(전후 차이가 보이게)
        ab = grid(im, n0, na, x + 3.3, .6, 12, .44, function (q) { return s === 3 ? (dimIn[q + 1] ? DIM : W) : s === 4 ? (D.G_POINTS[q].eligible ? (q === 0 ? CR : W) : DIM) : s === 6 ? (dimR9[in38[q].no] ? DIM : W) : W; }); n0 += na;
      }
      if (s === 2) {  // 시간 나누기: 후 묶음 아래에 fit·val·test 길이 막대(행 수 비율)
        var R = D.G_SPLIT.rows, tot = R.fit + R.val + R.test, x0 = x + 3.3 - 2.65; [["fit", 0xffffff], ["val", 0x999999], ["test", 0x666666]].forEach(function (a) { var w = R[a[0]] / tot * 5.3; gk.mesh(new T.BoxGeometry(w - .04, .25, .25), bm(a[1]), x0 + w / 2, -2.15, 0); x0 += w; });
      }
      im.count = n0; im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true;
      st.box = [x - 6.3, -2.7, -1.3, x + (s === 5 ? 12.7 : s === 7 ? 9.5 : 6.3), 3.4, 1.3]; st.plate = [bb[0], Math.min(bb[1], ab[1]), 0, ab[2], Math.max(bb[3], ab[3]), 0]; st.bx = (bb[0] + bb[2]) / 2; st.ax = (ab[0] + ab[2]) / 2; st.top = Math.max(bb[3], ab[3]);
      (function (s2, st2) {
        var parts = fl(C.flow4[s2].ba).split(" → ");
        if (parts.length === 2) { K.lab("flow", "전 " + parts[0], V(st2.bx, st2.top + .2, 0), function () { return F.step === s2 + 1; }); K.lab("flow", "후 " + parts[1], V(st2.ax, st2.top + .2, 0), function () { return F.step === s2 + 1; }); }
        else K.lab("flow", parts[0], V(st2.x, 3.5, 0), function () { return F.step === s2 + 1; });
      })(s, st);
      ST.push(st);
    }
    gatePiece = new T.InstancedMesh(new T.BoxGeometry(.5, .32, .06), bm(RED, { toneMapped: false }), 5); gatePiece.frustumCulled = false; fs.add(gatePiece);
    // 멈춤 표시 "×"(흰, 크기 .4): 04 앞(1호 원료 성질 3칸), 07 앞(환경 2칸)
    [3, 6].forEach(function (q) { [-1, 1].forEach(function (sd) { var c = gk.box(.5, .08, .08, B.white, STX(q) - 6.9, PYL + .5, PZL); c.rotation.z = sd * Math.PI / 4; }); });
    // 끝: 모델(5장) 상자 → 예측(6장) 문. 값은 없고 길만 있다
    var dx = END + .8; gk.edge(gk.box(1.6, 2.4, 2.4, B.joint, dx, PYL + 1.1, 0, true)); for (i = 0; i < 3; i++) gk.box(.04, .1, 1.6, B.white, dx - .82, PYL + .6 + i * .6, 0);
    var px6 = END + 5.6; gk.box(.3, 5, .3, B.dark, px6, 0, -1.4); gk.box(.3, 5, .3, B.dark, px6, 0, 1.4); gk.box(.3, .3, 3.1, B.dark, px6, 2.5, 0); gk.box(.06, 4.6, 2.5, B.white, px6 + .1, 0, 0);
    K.bake(gk.g);
    K.lab("flow", fl(C.tail4[1]), V(dx, PYL + 2.6, 0), function () { return F.step === 8; }, function () { S.onPick && S.onPick("flow", "next"); });
    K.lab("flow", fl(C.end4), V(px6, 2.9, 0), function () { return F.step === 8; }, function () { S.onPick && S.onPick("flow", "next6"); });
    K.lab("flow", fl(C.ans4[0]), V(STX(4), PYL + .3, PZL + 1.2), function () { return F.step === 5; }, null, "dash", function (w, h, px, py, hw, hh) { return [px, h - 40 - (S.hintPad || 0)]; });
    K.lab("flow", fl(C.ans4[1]), V(STX(6) + 2, PYL + .3, PZL + 1.2), function () { return F.step === 7; }, null, "dash", function (w, h, px, py, hw, hh) { return [px + 40, h - 40 - (S.hintPad || 0)]; });
    K.lab("flow", fl(C.x4), V(STX(6) - 6.9, PYL + .8, PZL), function () { return F.step === 7; }, null, "dash", function (w, h, px, py, hw, hh) { return [Math.max(12 + hw, px), h - 40 - (S.hintPad || 0)]; });
    // 수집 화면 이름표: 수집함·서버(늘), 고른 센서(올리거나 누른 뒤에만), 범위 밖 칸
    K.lab("flow", fl(C.hub4[0]), V(HX, 1.5, 0), function () { return F.step === 0 && !F.eq; }, null, "", function (w, h, px, py, hw, hh) { return [Math.min(px - 30, w - 16 - hw), (S.topPad || 44) + 8 + hh]; });
    K.lab("flow", fl(C.hub4[1]), V(RX, 1.5, 0), function () { return F.step === 0 && !F.eq; }, null, "", function (w, h, px, py, hw, hh) { return [w - 16 - hw, (S.topPad || 44) + 48 + hh]; });
    S.flowSenLbl = K.lab("flow", "", function () { return sPts[F.hov || F.sen][0].clone().add(V(0, .9, 0)); }, function () { return F.step === 0 && (F.shown || F.hov) && !F.eq; }, null, "", function (w, h, px, py, hw, hh) { return [Math.max(16 + hw, Math.min(px, w - 16 - hw)), h - 80 - (S.hintPad || 0)]; });
    K.lab("flow", fl("{G_ZONES.6.col_ranges.0.0}~{G_ZONES.6.col_ranges.1.1}번 · " + C.sensors4.out), V(cellX(94), FY4 + 1.5, 7), function () { return F.step === 0 && !F.eq; }, null, "dash", function (w, h, px, py, hw, hh) { return [w - 16 - hw, h - 40 - (S.hintPad || 0)]; });
    K.reg("flow", { scene: fs, upd: updFlow, lim: [10, 260], pick: function () { return F.step === 0 ? S.sensPick : []; }, pick2: function () { return F.step === 0 ? S.equipPick.concat(hubPick) : []; }, fit: camFlow,
      enter: function () { S.plantTo(PS, fs, PX, 0); paint(); camFlow(0); }, leave: function () { hovRing.visible = false; F.hov = null; }, dbg: function () { return K.boxPx(F.step ? ST[F.step - 1].plate : flowBox()).map(Math.round); } });   // 단계 화면의 주인공 = 전·후 판
  }
  function flowBox() { return F.step === 0 ? (F.eq ? EQB[F.eq] : [-53, FY4, -3, -4, 8.8, 7.6]) : ST[F.step - 1].box; }
  function camFlow(dur) { if (K.mode() !== "flow") return; var c = K.frame(flowBox(), F.step === 0 ? (F.eq ? { th: .35, ph: 1.2 } : { th: .25, ph: 1.22 }) : { th: .22, ph: 1.32 }, F.step === 0 ? (F.eq ? [70, 100, 70, 70] : [28, 96, 28, 44]) : [12, 56, 12, 28]); K.flyTo(c.tgt, c, dur); }
  // 115칸 색: 수집 = 고른 센서 칸만 흰색, 단계 = 그 단계에서 쓰는 칸만 흰색. 범위 밖(72~115)은 가장 어둡게
  function used(step, no) {
    var IN = D.G_INPUTS[no - 1];
    if (step <= 3 || step === 6) return true; if (step === 4) return no <= 41; if (step === 5) return no >= RANGE.scan[0] && no <= RANGE.scan[1];
    return !!(IN && IN.used_main);
  }
  function paint() {
    for (var i = 0; i < D.G_META.data_cols; i++) { var no = i + 1, on = F.step === 0 ? COLS[F.sen](no) : used(F.step, no); strip.setColorAt(i, on ? W : no >= RANGE.out[0] ? G2 : G6); }
    strip.instanceColor.needsUpdate = true;
    if (F.step > 0) S._selSeg(ST[F.step - 1].box[0], ST[F.step - 1].box[3]); selLine.visible = F.step > 0;
  }
  var _v = V(0, 0, 0), _m4 = new T.Matrix4(), _q4 = new T.Quaternion(), _s4 = new T.Vector3(), XA = new T.Vector3(1, 0, 0), _d4 = new T.Vector3(), _w = V(0, 0, 0);
  function updFlow(dt, now, tt) {
    S.plantUpd(dt, now, tt);
    var t = K.reduce ? 0 : tt, n = 0, ns = 0, cx = K.orb.tgt.x, sx0 = F.step ? ST[F.step - 1].box[0] : 1e9, sx1 = F.step ? ST[F.step - 1].box[3] : 1e9, d, j, gap = VEL * 1.5;
    function near(p) { return Math.abs(p.x - cx) < 45; }   // 화면 가까이만 그린다(한꺼번에 60개 이하)
    function col(im, i, p) { im.setColorAt(i, p.x >= sx0 && p.x <= sx1 ? CR : W); }
    // 센서 → 수집함: 센서마다 1.5초에 1개. 환경 센서는 흐리게(주 모델에서 뺌)
    SENK.forEach(function (q, qi) { var L = plen(sPts[q]); for (d = (t * VEL + qi * 1.7) % gap; d < L && n < 44; d += gap) { at(sPts[q], d, _v); if (!near(_v)) continue; K.putS(pk, n, _v.x, _v.y, _v.z, .3, .2, .05); pk.setColorAt(n, q === "env" ? G6 : W); n++; } });
    // 정답 쪽 길(점선): 05에서 15곳 → 9곳(작아짐), 모델(5장)에서 합류
    var AL = plen(ANS); for (d = (t * VEL) % gap; d < AL && n < 52; d += gap) { at(ANS, d, _v); if (!near(_v)) continue; var sm = _v.x > STX(4) ? .6 : 1; K.putS(pk, n, _v.x, _v.y, _v.z, .3 * sm, .2, .05); col(pk, n, _v); n++; }
    // 수집함 뒤: 115칸 띠 꾸러미가 1초에 1개. 04를 지나면 38칸, 07을 지나면 36칸 길이로 줄고, 08을 지나면 3층(108)
    var TL = plen(TRUNK); for (d = (t * VEL) % VEL; d < TL; d += VEL) { at(TRUNK, d, _v); if (!near(_v)) continue; var x = _v.x;
      if (x < STX(3)) { if (ns < 12) { K.putS(pkS, ns, x, _v.y, _v.z, 2.3, .25, .05); col(pkS, ns, _v); ns++; } }
      else { var len = 2.3 * (x < STX(6) ? D.G_FLOW4[3].after_cols : D.G_FLOW4[6].after_cols) / D.G_META.data_cols, lay = x >= STX(7) ? 3 : 1; for (j = 0; j < lay && n < 60; j++) { K.putS(pk, n, x, _v.y + j * .3, _v.z, len, .25, .05); col(pk, n, _v); n++; } }
      [3, 6].forEach(function (q) { var k = (x - STX(q)) / (VEL * .5); if (k >= 0 && k < 1 && n < 60) { K.putS(pk, n, STX(q) - 6.9, PYL + .5, PZL, .5 * (1 - k), .25 * (1 - k), .05); pk.setColorAt(n, W); n++; } });   // 멈춘 조각: × 자리에서 0.5초 동안 줄어들며 사라진다
    }
    pk.count = n; pkS.count = ns; pk.instanceMatrix.needsUpdate = true; pkS.instanceMatrix.needsUpdate = true; if (pk.instanceColor) pk.instanceColor.needsUpdate = true; if (pkS.instanceColor) pkS.instanceColor.needsUpdate = true;
    // V자(크기 .25, 간격 2.0)가 꾸러미 속도로 흐른다
    var nc = 0; for (d = (t * VEL) % 2; d < TL - .2 && nc < 100; d += 2) { at(TRUNK, d, _v); if (!near(_v)) continue; at(TRUNK, d + .2, _w); _d4.subVectors(_w, _v).normalize(); _q4.setFromUnitVectors(XA, _d4); _s4.set(1, 1, 1); _v.z += .1; chev.setMatrixAt(nc++, _m4.compose(_v, _q4, _s4)); }
    chev.count = nc; chev.instanceMatrix.needsUpdate = true;
    Object.keys(rings).forEach(function (k) { var u = (t / 1.5) % 1, rg = rings[k]; rg.scale.setScalar(.6 + u * 1.6); rg.material.opacity = (1 - u) * (k === F.sen ? 1 : .45); rg.quaternion.copy(K.camera().quaternion); rg.visible = F.step === 0; });
    gatePiece.visible = F.step > 0;
    if (F.step > 0) { var st = ST[F.step - 1]; for (var i = 0; i < 5; i++) { var q = (t / 2.5 + i / 5) % 1; K.put(gatePiece, i, st.bx + (st.ax - st.bx) * q, -1.9 + Math.sin(q * Math.PI) * .5, 0, 1); } gatePiece.instanceMatrix.needsUpdate = true; }
  }
  function isEq(k) { return !!EQB[k]; }
  S.setFlow = function (i, dur) { F.step = i; if (i) { F.eq = null; hovRing.visible = false; } paint(); camFlow(dur == null ? 1000 : dur); };
  S.flowSensor = function (key, text, show) { F.sen = key; if (show) F.shown = true; S.flowSenLbl.el.textContent = text; paint(); };
  // 설비 고르기(누르면 카메라가 1.0초 동안 그 설비로). null이면 수집 전체 구도로
  S.flowEquip = function (key, dur) { F.eq = key && isEq(key) ? key : null; camFlow(dur == null ? 1000 : dur); };
  S.flowHover = function (key, isSensor, text) {   // 올리면: 센서 = 이름표, 설비 = 바닥 빨강 고리
    F.hov = isSensor && key ? key : null; if (F.hov && text) S.flowSenLbl.el.textContent = text;
    var b = !isSensor && key ? EQB[key] : null; hovRing.visible = !!b && F.step === 0; if (b) { hovRing.position.set((b[0] + b[3]) / 2, b[1] + .08, (b[2] + b[5]) / 2); hovRing.scale.setScalar(Math.hypot(b[3] - b[0], b[5] - b[2]) / 2 * 1.1); }
  };
  S.flowPt = function () { var b = flowBox(), q = K.boxPx(F.step || F.eq ? b : (function () { var p = sPts[F.sen][0]; return [p.x, p.y, p.z, p.x, p.y, p.z]; })()); return [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; };
  S.flowDbg = function () { return { packets: pk.count + pkS.count, chev: chev.count, trunk: +plen(TRUNK).toFixed(1), ans: +plen(ANS).toFixed(1), vel: VEL }; };

  // ================= 5장 =================
  var ls, L = { step: 0, lane: "both" }, LX = function (i) { return i * 60; }, lanes = {}, dotsL, LB = [];
  function buildLearn() {
    ls = new T.Scene(); ls.background = new T.Color(0x000000); K.lights(ls, [150, 0, 0], 190); K.floor(ls, 150, 0, 420, 80, -7, 2);
    var k = K.kit(new T.Group()), i, x; ls.add(k.g);
    var SPt = D.G_SPLIT, L5 = D.G_LEARN5, P6 = D.G_PRED6, lb = C.lbl5;
    function on(n) { return function () { return L.step === n; }; }
    // 01 입력: 36 × (지금·60초 평균·300초 평균) = 108칸
    x = LX(0); var NI = D.G_META.n_inputs, im = new T.InstancedMesh(new T.BoxGeometry(.26, .8, .26), bm(0xffffff), D.G_META.n_features); im.frustumCulled = false; ls.add(im);
    for (i = 0; i < D.G_META.n_features; i++) { K.put(im, i, x - (NI - 1) * .17 + (i % NI) * .34, 1.4 - Math.floor(i / NI) * 1.4, 0, 1); im.setColorAt(i, [W, GC, G9][Math.floor(i / NI)]); }
    im.instanceColor.needsUpdate = true; k.box(NI * .34 + .6, .15, 1.2, B.struct, x, -2.2, 0); LB[0] = [x - 6.6, -2.4, -.8, x + 6.6, 2.2, .8];
    K.lab("learn", fl(lb.in1), V(x, 2.2, 0), on(0), null, "", function (w, h, px, py) { return [px, py - 16]; });   // 판 줄 위 바깥 가운데(위 끝 − 16px)
    // 02 데이터 나누기: 시간 띠(길이 = 행 수). 경계(purge)는 어둡게, test는 자물쇠, fit 위에 4겹(학습 → 확인)
    x = LX(1); var TL = 24, sc = TL / D.G_META.rows, X0 = x - TL / 2;
    function seg(a, b, mat, y, h, d) { var w = (b - a + 1) * sc; return k.edge(k.box(Math.max(.05, w - .04), h || 1.4, d || 1.2, mat, X0 + a * sc + w / 2, y || 0, 0, true)); }
    seg(SPt.fit[0], SPt.fit[1], B.p1); seg(SPt.val_purge[0], SPt.val_purge[1], B.struct); seg(SPt.val_eval[0], SPt.val_eval[1], B.p2); seg(SPt.test_purge[0], SPt.test_purge[1], B.struct); seg(SPt.test_eval[0], SPt.test_eval[1], B.p3);
    seg(SPt.test_eval[0], SPt.test_eval[1], B.lid, 0, 2, 1.8);
    var lx = X0 + (SPt.test_eval[0] + SPt.test_eval[1]) / 2 * sc; k.box(1, .8, .4, B.white, lx, 1.9, 0); var shk = k.mesh(new T.TorusGeometry(.32, .08, 8, 16, Math.PI), B.white, lx, 2.3, 0);
    SPt.folds.forEach(function (f, n) { seg(0, f.train_t_lt - 1, B.grey6, 1.3 + n * .42, .16, .3); seg(f.check[0], f.check[1], B.white, 1.3 + n * .42, .16, .3); });
    k.box(TL + 1, .15, 2, B.struct, x, -1.6, 0); LB[1] = [x - TL / 2 - .5, -1.8, -1, x + TL / 2 + .5, 3.4, 1];
    function up(lv) { return function (w, h, px, py, hw, hh) { return [px, K.boxPx(LB[1])[1] - 8 - lv * 38]; }; }
    K.lab("learn", fl(lb.fit), V(X0 + SPt.fit[1] / 2 * sc, .7, 0), on(1), null, "", up(0)); K.lab("learn", fl(lb.val), V(X0 + (SPt.val_eval[0] + SPt.val_eval[1]) / 2 * sc, .7, 0), on(1), null, "", up(1));
    K.lab("learn", fl(lb.test), V(lx, 2.6, 0), on(1), null, "", up(0)); K.lab("learn", fl(lb.purge), V(X0 + (SPt.val_purge[0] + SPt.val_purge[1]) / 2 * sc, -.7, 1), on(1), null, "dash", function (w, h, px, py, hw, hh) { return [px, K.boxPx(LB[1])[3] + 8 + hh]; });
    // 03 학습: 위 = 지도학습(입력 판 → 나무 → 출력 판, 정답 판에서 출력으로 빨강 선) / 아래 = 비지도(입력 → 좁아졌다 넓어지는 층 → 복원, 정답 자리는 빈 점선)
    x = LX(2); var sup = K.kit(new T.Group()), uns = K.kit(new T.Group()); ls.add(sup.g); ls.add(uns.g); lanes = { sup: sup.g, unsup: uns.g };
    var YS = 3.8, YU = -3.6;
    sup.edge(sup.box(.25, 3, 2.2, B.p1, x - 9, YS, 0, true)); sup.edge(sup.box(.25, 2, 1.6, B.p1, x + 8, YS, 0, true));
    sup.edge(sup.box(.25, 2, 1.6, B.p1, x + 8, YS + 3.2, 0)); sup.box(.22, 1.1, .22, B.red, x + 8, YS + 1.75, 0); sup.mesh(new T.ConeGeometry(.42, .6, 12), B.red, x + 8, YS + 1.2, 0).rotation.x = Math.PI;
    var tl = K.segLine(60, .05, B.dark.clone(), sup.g), tp = [], tn = 0;
    for (var t = 0; t < 5; t++) {   // 나무 5그루(개수는 설명용): 뿌리 1 → 가지 2 → 잎 4
      var tx = x - 5.4 + t * 2.7, lv = [[V(tx, YS + 1.4, 0)], [V(tx - .6, YS + .2, .3), V(tx + .6, YS + .2, -.3)], [V(tx - .9, YS - 1, .5), V(tx - .3, YS - 1, 0), V(tx + .3, YS - 1, 0), V(tx + .9, YS - 1, -.5)]];
      lv.forEach(function (row, d) { row.forEach(function (p, q) { sup.mesh(new T.SphereGeometry(d === 2 ? .2 : .26, 12, 10), d === 2 ? B.p2 : B.p1, p.x, p.y, p.z); if (d) tp.push([lv[d - 1][Math.floor(q / 2)], p]); }); });
    }
    tp.forEach(function (pr) { setSegL(tl, tn++, pr[0], pr[1]); }); tl.count = tn; tl.instanceMatrix.needsUpdate = true;
    sup.box(1.2, .08, .08, B.p2, x - 7.8, YS, 0); sup.box(1.2, .08, .08, B.p2, x + 6.6, YS, 0);
    var LAY = [NI, 16, 4, 16, NI], nodes = [], nl = 0; LAY.forEach(function (n) { nl += n; });   // 실제 은닉층 16-4-16, 입력·복원 36
    var nm = new T.InstancedMesh(new T.SphereGeometry(.17, 10, 8), uns.m(B.p1), nl); nm.frustumCulled = false; uns.g.add(nm); var ni = 0;
    LAY.forEach(function (n, li) { var per = Math.ceil(Math.sqrt(n)), row = []; for (var q = 0; q < n; q++) { var p = V(x - 8 + li * 4, YU + (Math.floor(q / per) - (per - 1) / 2) * (li === 2 ? .7 : .5), ((q % per) - (per - 1) / 2) * (li === 2 ? .7 : .5)); K.put(nm, ni++, p.x, p.y, p.z, li === 2 ? 1.5 : 1); row.push(p); } nodes.push(row); });
    var links = 0; for (i = 0; i < 4; i++) links += LAY[i] * LAY[i + 1];
    var lk = K.segLine(links, .012, uns.m(B.grey6), uns.g), li2 = 0;
    for (i = 0; i < 4; i++) nodes[i].forEach(function (a) { nodes[i + 1].forEach(function (b) { setSegL(lk, li2++, a, b); }); }); lk.count = li2; lk.instanceMatrix.needsUpdate = true;
    var dg = new T.EdgesGeometry(new T.BoxGeometry(.25, 2, 1.6)), dl = new T.LineSegments(dg, new T.LineDashedMaterial({ color: 0xffffff, dashSize: .2, gapSize: .15, transparent: true, opacity: .6 })); dl.computeLineDistances(); dl.position.set(x + 11, YU, 0); uns.g.add(dl);
    k.box(24, .04, .04, B.grey6, x, 0, 0);
    LB[2] = [x - 10, -6.4, -1.5, x + 12, 10.6, 1.5]; LB.sup = [x - 10, 1.6, -1.2, x + 9.5, 10.6, 1.2]; LB.unsup = [x - 9.5, -6.2, -1.5, x + 12, -.8, 1.5];
    function lane(a) { return function () { return L.step === 2 && (L.lane === "both" || L.lane === a); }; }
    function laneLab(text, pos, a, gapY) {   // 넓은 칸: 두 줄로 접어 왼쪽 바깥 + 지시선 / 좁은 칸: 위 띠(나란히일 때 비지도는 아래 띠) 왼쪽
      var x0 = x, o = K.lab("learn", text, pos, null, null, "", function (w, h, px, py, hw, hh) { return w > 600 ? [16 + hw, py + hh / 2] : [16 + hw, L.lane === "both" && gapY != null ? h - 50 : 50 + hh]; });   // x는 뒤에서 다시 쓰이므로 x0으로 잡아 둔다
      var sh = lane(a); o.show = function () { o.el.classList.toggle("wrap", K.host().clientWidth > 600); return sh(); };
    }
    laneLab(fl(lb.sup), V(x - 9.2, YS, 0), "sup"); var xa = x;   // 정답 이름표 2개도 주인공 상자 밖: 넓은 칸은 갈래 이름 위·아래, 좁은 칸은 같은 띠의 둘째 줄
    K.lab("learn", fl(lb.ans), V(x + 8, YS + 3.2, 0), lane("sup"), null, "", function (w, h, px, py, hw, hh) { return [16 + hw, w > 600 ? K.boxPx([xa, YS, 0, xa, YS, 0])[1] - 40 : 88 + hh]; });
    laneLab(fl(lb.unsup), V(x - 8.4, YU, 0), "unsup", .4); K.lab("learn", fl(lb.noans), V(x + 11, YU - 1.2, 0), lane("unsup"), null, "dash", function (w, h, px, py, hw, hh) { return [16 + hw, w > 600 ? K.boxPx([xa, YU, 0, xa, YU, 0])[1] + 40 + hh : L.lane === "both" ? h - 12 : 88 + hh]; });
    K.lab("learn", fl(lb.chip), V(x - 2, YU - 2.2, 0), function () { return L.step === 2 && L.lane === "unsup"; }, null, "", function (w, h, px, py, hw, hh) { return [px, K.boxPx(LB.unsup)[3] + 8 + hh]; });
    // 04 예측: test 평가 처음 12점(10초 평균)의 실제·HGB·직전 값 유지. 세로 = 학습 정답 범위(확대하지 않음). 실제↔HGB 사이 막대 = 오차
    x = LX(3); var ser = P6.series.slice(0, 12), ya = P6.y_axis, Y = function (v) { return -3 + (v - ya[0]) / (ya[1] - ya[0]) * 6; }, pl = [];
    k.box(14, .08, .08, B.grey6, x, -3, 0); k.box(.08, 6, .08, B.grey6, x - 7, 0, 0); var ZR = 1.8, x3 = x, RING = new T.TorusGeometry(.2, .03, 8, 24), RINGM = bm(0xffffff, { transparent: true, opacity: .6 });   // 앞 → 뒤: 실제(흰 구)·HGB(빨강 구)·직전 값 유지(속 빈 고리). 값(높이)은 그대로
    S.rowGap5 = function () { return Math.round(K.boxPx([x3, 0, ZR, x3, 0, ZR])[1] - K.boxPx([x3, 0, 0, x3, 0, 0])[1]); };   // 검사용: 줄 사이 화면 간격(px)
    ser.forEach(function (r, q) { var px = x - 6 + q * 1.1; k.mesh(new T.SphereGeometry(.2, 12, 10), B.p1, px, Y(r[1]), ZR); k.mesh(new T.SphereGeometry(.2, 12, 10), B.red, px, Y(r[3]), 0); k.g.add(new T.Mesh(RING, RINGM).translateX(px).translateY(Y(r[2])).translateZ(-ZR));
      k.g.add(new T.Line(new T.BufferGeometry().setFromPoints([V(px, Y(r[1]), ZR), V(px, Y(r[3]), 0)]), new T.LineBasicMaterial({ color: 0x999999 }))); pl = r; });   // 실제↔HGB 잇는 선 = 오차
    LB[3] = [x - 7.4, -3.2, -ZR - .3, x + 6.3, 3.2, ZR + .3]; var lxp = x - 6 + 11 * 1.1;
    // 이름표는 각 줄의 마지막 점 오른쪽 바깥 + 지시선(좁은 칸에서 서로 안 겹치게 앞 줄은 14px 내리고 뒤 줄은 22px 올린다)
    [[3, lb.hgb, 0, 0], [1, lb.act, ZR, 14], [2, lb.per, -ZR, -22]].forEach(function (a) { K.lab("learn", fl(a[1]), V(lxp, Y(pl[a[0]]), a[2]), on(3), null, "", function (w, h, px, py, hw, hh) { return [px + 28 + hw, py + hh / 2 + a[3]]; }); });
    K.lab("learn", fl(lb.axY), V(x - 7, 3, 0), on(3), null, "ax", function (w, h, px, py, hw, hh) { return [px + hw, py - 6]; });
    K.lab("learn", fl(lb.axX), V(x + 7, -3, 0), on(3), null, "ax", function (w, h, px, py, hw, hh) { return [px - hw, py + hh + 6]; });
    // 05 평가: 지점 0 test 평균 오차 막대(0에서 시작, mm). 높이 = 값 × 50
    x = LX(4); var M = L5.metrics.MAE.p0_test, H = 50;
    var xb = x; k.edge(k.box(2.4, M.hgb * H, 2.4, B.red, x - 2, -3 + M.hgb * H / 2, 0, true)); k.edge(k.box(2.4, M.persist * H, 2.4, B.p1, x + 2, -3 + M.persist * H / 2, 0, true));
    S.barsPx = function () { return [[xb - 3.2, -3, -1.2, xb - .8, -3 + M.hgb * H, 1.2], [xb + .8, -3, -1.2, xb + 3.2, -3 + M.persist * H, 1.2]].map(function (b) { return K.boxPx(b).map(Math.round); }); };   // 검사용: 막대 2개의 화면 상자
    k.box(7.6, .12, 3.4, B.struct, x, -3.06, 0); k.box(.08, 5.2, .08, B.grey6, x - 3.7, -.4, 1.7); k.g.add(new T.Mesh(new T.BoxGeometry(7.6, .04, .04), bm(0xffffff, { transparent: true, opacity: .5 })).translateX(x).translateY(-2.98).translateZ(1.72));   // 0 기준선
    LB[4] = [x - 4, -3.2, -1.7, x + 4, 2.2, 1.7];
    function topLab(w, h, px, py) { return [px, py - 12]; }   // 막대 위(뒤 모서리) 끝 + 12px
    K.lab("learn", fl(lb.bHgb), V(x - 2, -3 + M.hgb * H, -1.2), on(4), null, "", topLab); K.lab("learn", fl(lb.bPer), V(x + 2, -3 + M.persist * H, -1.2), on(4), null, "", topLab); K.lab("learn", fl(lb.axis), V(x - 3.7, 2.2, 1.7), on(4), null, "ax", function (w, h, px, py, hw, hh) { return [px + hw, py - 40]; });
    // 06 활용: 6장·7장으로 가는 문
    x = LX(5); [-3.4, 3.4].forEach(function (dx, q) { k.box(.3, 5, .3, B.dark, x + dx - 1.4, -.5, 0); k.box(.3, 5, .3, B.dark, x + dx + 1.4, -.5, 0); k.box(3.1, .3, .3, B.dark, x + dx, 2, 0); var dr = k.box(2.5, 4.6, .06, bm(0x333333), x + dx, -.6, -.1); dr.add(new T.LineSegments(new T.EdgesGeometry(dr.geometry), new T.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: .5 })));
      var gx = x + dx - 1, gy = -1.6, i2;
      if (!q) { var s6 = P6.series_pts[0], yv = [0, P6.axis_pts[0].err_max]; for (i2 = 0; i2 < 24; i2++) { var r6 = s6[Math.floor(i2 * (s6.length - 1) / 23)]; [[5, 0xffffff], [6, RED]].forEach(function (a) { k.g.add(new T.Mesh(new T.BoxGeometry(.07, .07, .04), bm(a[1])).translateX(gx + i2 * 2 / 23).translateY(gy + (r6[a[0]] - yv[0]) / (yv[1] - yv[0]) * 2.4).translateZ(-.04)); }); } }   // 6장: 지점 0 오차 선(흰 = 직전 값 유지, 빨강 = HGB)
      else { var T7 = D.G_TRY7, ci = T7.cols.indexOf("n_out"), mxo = 1; T7.rows.forEach(function (r7) { mxo = Math.max(mxo, r7[ci]); }); for (i2 = 0; i2 < 24; i2++) { var v7 = T7.rows[Math.floor(i2 * (T7.rows.length - 1) / 23)][ci] / mxo * 2.2; if (v7) k.g.add(new T.Mesh(new T.BoxGeometry(.06, v7, .04), bm(0xffffff)).translateX(gx + i2 * 2 / 23).translateY(gy + v7 / 2).translateZ(-.04)); } }   // 7장: 못 본 입력 수 막대
      K.lab("learn", fl(q ? lb.to7 : lb.to6), V(x + dx, 2.4, 0), on(5), function () { S.onPick && S.onPick("learn", q ? 7 : 6); }); });
    k.box(10, .12, 3, B.struct, x, -3.06, 0); LB[5] = [x - 5.4, -3.2, -1, x + 5.4, 2.2, 1];
    K.reg("learn", { scene: ls, upd: function () {},
      lim: [10, 200], fit: camLearn, enter: function () { camLearn(0); }, dbg: function () { return K.boxPx(learnBox()).map(Math.round); } });
  }
  var UPv = new T.Vector3(0, 1, 0), _m = new T.Matrix4(), _q = new T.Quaternion(), _s = new T.Vector3(), _a = new T.Vector3(), _d = new T.Vector3();
  function setSegL(m, i, a, b) { _d.subVectors(b, a); var len = _d.length() || 1e-4; _q.setFromUnitVectors(UPv, _d.divideScalar(len)); _s.set(1, len, 1); m.setMatrixAt(i, _m.compose(_a.addVectors(a, b).multiplyScalar(.5), _q, _s)); }
  function learnBox() { return L.step === 2 && L.lane !== "both" ? LB[L.lane] : LB[L.step]; }
  function camLearn(dur) { if (K.mode() !== "learn") return; var wide = K.host().clientWidth > 600, pad = L.step === 1 ? [20, 130, 20, 92] : L.step === 2 ? (wide ? [224, 50, 24, L.lane === "unsup" ? 56 : 16] : [20, 132, 20, L.lane === "both" ? 96 : L.lane === "unsup" ? 56 : 16]) : L.step === 3 ? [24, 60, 150, 50] : L.step === 4 ? [20, 112, 20, 24] : L.step === 5 ? [20, 104, 20, 16] : [20, 100, 20, 16];
    var c = K.frame(learnBox(), { th: L.step === 2 ? .3 : .22, ph: L.step === 3 ? 1.05 : 1.32 }, pad); K.flyTo(c.tgt, c, dur); }
  S.setLearn = function (i, dur) { L.step = i; camLearn(dur == null ? 1000 : dur); };
  S.learnLane = function (a) { L.lane = a; lanes.sup.visible = a !== "unsup"; lanes.unsup.visible = a !== "sup"; camLearn(800); };
  S.learnPt = function () { var q = K.boxPx(learnBox()); return [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; };

  S.builders = (S.builders || []).concat([buildFlow, buildLearn]);
})();
