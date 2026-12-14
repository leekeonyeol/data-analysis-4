// 7장 경보 탭 안 작은 3D(12 고도화지침 6절): 3장 06 스캐너 바 부품을 정면에서 10° 위로 본다.
// 점·띠·바 테두리 색은 app.js가 G_ALARM7.rows의 상태 번호를 넘겨 바꾼다. 이 파일에는 값이 없다
(function () {
  "use strict";
  var S = window.Scene3D; if (!S.ok) return;
  var K = S._, T = K.T, B = K.B, P = S.parts, D = window;
  // 상태 4색(12 지침 5-1). 색 값은 style.css --a0~--a3과 같다
  var AC = [0x2ecc71, 0xf5c518, 0xff8c1a, 0xff3b30], PT, dots = [], bands = [], rings = [], ord = {}, edge, pulse, worst = -1, sel = -1, t0 = -1e9, box;
  function bm(c, o) { return new T.MeshBasicMaterial(Object.assign({ color: c, toneMapped: false }, o || {})); }
  function build() {
    var sc = new T.Scene(), d = P.dim, MY = d.MY, k = K.kit(new T.Group()), i; sc.background = new T.Color(0x000000); sc.add(k.g);
    PT = D.G_POINTS; D.G_ALARM7.point_order.forEach(function (p, j) { ord[p] = j; });
    K.night(sc, [(d.BX0 + d.BX1) / 2, MY, 0], 12, 512);
    var xs = PT.map(function (p, n) { return P.ptX(n); }), gap = xs[1] - xs[0], RY0 = MY + 1.4, RY1 = MY - 1.8;
    k.mesh(new T.PlaneGeometry(d.RX1 - d.RX0, RY0 - RY1), B.sheet, (d.RX0 + d.RX1) / 2, (RY0 + RY1) / 2, 0);   // 리본 한 토막: 식은 판 색(녹은 유리 주황은 경고 색과 헷갈려 쓰지 않는다)
    [d.RX0 + .5, d.RX1 - .5].forEach(function (x) { [-.24, .24].forEach(function (z) { k.cyl(.2, .2, .9, B.roller, x, MY + 1.0, z, 14).rotation.z = Math.PI / 2; }); });   // 그 위 당김 롤(판 양 끝만 문다)
    P.scanBar(k, xs); K.bake(k.g);
    edge = new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(d.BX1 - d.BX0 + .06, .46, .46)), new T.LineBasicMaterial({ color: 0xffffff, toneMapped: false })); edge.position.set((d.BX0 + d.BX1) / 2, MY, 1.8); sc.add(edge);
    var sg = new T.SphereGeometry(.12, 14, 10), rg = new T.TorusGeometry(.12, .02, 6, 20), pg = new T.PlaneGeometry(gap * .7, (RY0 - RY1) * .6), hit = new T.SphereGeometry(.34, 8, 6), picks = [];
    PT.forEach(function (p, n) {
      var x = xs[n], el = ord[p.point] != null, m = new T.Mesh(sg, bm(0x666666)); m.position.set(x, MY, 2.06); sc.add(m); dots.push(m);
      var r = new T.Mesh(rg, bm(0xffffff, { transparent: true, opacity: .5 })); r.position.copy(m.position); r.visible = false; sc.add(r); rings.push(r);   // 값 없음 = 흰 .5 빈 고리
      var b = new T.Mesh(pg, bm(0xffffff, { transparent: true, opacity: .45, depthWrite: false })); b.position.set(x, RY1 + (RY0 - RY1) * .3, .03); b.visible = false; sc.add(b); bands.push(b);
      if (!el) [-1, 1].forEach(function (s) { var c = new T.Mesh(new T.BoxGeometry(.3, .05, .05), bm(0x666666)); c.position.set(x, MY + .42, 2.06); c.rotation.z = s * Math.PI / 4; sc.add(c); });   // 부적격 6곳 = #666 + 위 ×
      else { var h = new T.Mesh(hit, bm(0, { visible: false })); h.position.copy(m.position); h.userData.key = p.point; sc.add(h); picks.push(h); }   // 누를 자리는 점보다 넉넉하게
    });
    pulse = new T.Mesh(new T.RingGeometry(.2, .26, 28), bm(AC[3], { transparent: true, depthTest: false })); pulse.visible = false; pulse.renderOrder = 9; sc.add(pulse);
    box = [d.BX0, RY1, 0, d.BX1, RY0 + .1, 2.1];
    function fit(dur) { if (K.mode() !== "alarm") return; var c = K.frame(box, { th: 0, ph: Math.PI / 2 - Math.PI / 18 }, [8, 30, 8, 6]); K.flyTo(c.tgt, c, dur || 0); }
    K.reg("alarm", { scene: sc, lim: [6, 60], fit: fit, enter: function () { fit(0); }, pick: function () { return picks; }, dbg: function () { return K.boxPx(box).map(Math.round); },
      upd: function (dt, now) {   // 위험일 때만: 가장 나쁜 점에서 고리가 1.0초에 1번, 2번 퍼지고 멈춘다(계속 깜빡이지 않음)
        var u = (now - t0) / 1000; pulse.visible = !K.reduce && worst >= 0 && u < 2;
        if (pulse.visible) { var q = u % 1; pulse.position.copy(dots[worst].position); pulse.position.z += .05; pulse.scale.setScalar(1 + q * 5); pulse.material.opacity = 1 - q; }
      } });
  }
  // per = 9곳의 상태 번호(point_order 순. null = 값 없음), line = 라인 상태, wp = 가장 나쁜 지점 번호, sp = 고른 지점 번호
  S.alarmSet = function (per, line, wp, sp) {
    if (!dots.length) return; var w = -1;
    PT.forEach(function (p, n) {
      var j = ord[p.point], st = j == null ? -1 : per[j], d = dots[n]; if (j == null) return;
      d.visible = st != null; rings[n].visible = st == null; if (st != null) d.material.color.setHex(AC[st]);
      bands[n].visible = st > 0; if (st > 0) bands[n].material.color.setHex(AC[st]);   // 정상은 띠를 그리지 않는다(평소 화면을 조용히)
      if (p.point === wp && line != null) w = n; d.scale.setScalar(p.point === wp && line != null ? 1.6 : p.point === sp ? 1.3 : 1);
    });
    edge.material.color.setHex(line == null ? 0xffffff : AC[line]); edge.material.opacity = line == null ? .5 : 1; edge.material.transparent = line == null;
    if (line === 3 && w >= 0) { if (w !== worst || t0 < -1e8 || S._alLine !== 3) t0 = performance.now(); worst = w; } else { worst = -1; t0 = -1e9; }
    S._alLine = line;
  };
  S.alarmPx = function () { return PT.map(function (p, n) { var d = dots[n].position, q = K.boxPx([d.x, d.y, d.z, d.x, d.y, d.z]); return Math.round((q[0] + q[2]) / 2); }); };   // 점 15개의 화면 x(px): 지점 번호 줄 자리
  S.alarmDbg = function () { return { worst: worst, pulse: pulse.visible, edge: "#" + edge.material.color.getHexString(), dots: dots.map(function (d, n) { return d.visible ? "#" + d.material.color.getHexString() : rings[n].visible ? "ring" : "-"; }), bands: bands.filter(function (b) { return b.visible; }).length }; };
  S.builders = (S.builders || []).concat([build]);
})();
