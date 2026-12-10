// 장 넘김·자동 재생·장별 조작. 7장은 data.js(= sim/web JSON 그대로)의 미리 계산한 값만 보여 준다(보간 없음).
(function () {
  var $ = function (s, p) { return (p || document).querySelector(s); };
  var $$ = function (s, p) { return Array.prototype.slice.call((p || document).querySelectorAll(s)); };
  var NS = "http://www.w3.org/2000/svg";
  function sv(tag, a, p) { var e = document.createElementNS(NS, tag); for (var k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
  function txt(p, x, y, s, a) { var t = sv("text", Object.assign({ x: x, y: y }, a || {}), p); t.textContent = s; return t; }
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var N = 7, cur = 1, lock = false, S3 = window.Scene3D;
  var secs = $$(".ch"), wrap = $("#wrap"), pager = $("#pager");
  var NAMES = secs.map(function (s) { return s.dataset.name; });

  // ---------- 메뉴 ----------
  var gnb = $(".gnb"), quick = $(".quick");
  NAMES.forEach(function (n, i) {
    var a = document.createElement("a"); a.href = "#" + (i + 1); a.textContent = n;
    a.addEventListener("click", function (e) { e.preventDefault(); go(i + 1); }); gnb.appendChild(a);
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("aria-label", (i + 1) + "장 " + n);
    b.innerHTML = "<span>" + String(i + 1).padStart(2, "0") + " " + n + "</span>";
    b.addEventListener("click", function () { go(i + 1); }); quick.appendChild(b);
  });
  $$("[data-go]").forEach(function (b) { b.addEventListener("click", function () { go(+b.dataset.go); }); });

  // ---------- 3D ----------
  if (S3 && S3.ok) {
    try { S3.init(); } catch (err) { console.error(err); S3.ok = false; }
  }
  if (!S3 || !S3.ok) $$(".stage").forEach(function (st) {
    var m = document.createElement("div"); m.className = "msg3d";
    m.textContent = "3D 화면을 불러오지 못했습니다. three.js를 인터넷(CDN)에서 받아야 보입니다. 나머지 내용과 조작(탭·버튼)은 그대로 쓸 수 있습니다.";
    st.appendChild(m);
  });
  var has3D = S3 && S3.ok;
  // 3D를 못 띄우면 4·5장은 예전 2D 화면(.old2d, 흰 장)을 그대로 보여 준다
  if (!has3D) $$("#ch4, #ch5").forEach(function (s) { s.classList.add("no3d", "light"); s.classList.remove("dark"); });

  // ---------- 장 이동 ----------
  function go(n, instant) {
    n = Math.max(1, Math.min(N, n));
    var prev = cur; cur = n;
    if (instant) { wrap.style.transition = "none"; }
    wrap.style.transform = "translateY(" + (-(n - 1) * 100) + "vh)";
    if (instant) { wrap.offsetHeight; wrap.style.transition = ""; }
    secs.forEach(function (s, i) { s.classList.toggle("in", i === n - 1); s.setAttribute("aria-hidden", i === n - 1 ? "false" : "true"); });
    $$("a", gnb).forEach(function (a, i) { a.classList.toggle("cur", i === n - 1); if (i === n - 1) a.setAttribute("aria-current", "step"); else a.removeAttribute("aria-current"); });
    $$("button", quick).forEach(function (b, i) { b.classList.toggle("cur", i === n - 1); });
    var flat = !has3D && (n === 4 || n === 5);  // 3D 실패 때의 4·5장 = 흰 2D 화면
    $("#hd").classList.toggle("on", n === 7 || flat || (n === 6 && dr6));  // 6장 헤더는 3~5장처럼 투명, 서랍이 열렸을 때만 검정
    quick.classList.toggle("black", n === 7 || flat);
    pager.className = "pager" + (n === 1 ? " intro" : n >= 6 || flat ? " low" : "") + (n === 7 || flat ? " lt" : "");
    $(".cur", pager).textContent = String(n).padStart(2, "0");
    if (!playing) $(".bar i", pager).style.width = (n / N * 100) + "%";
    if (has3D) { if (n <= 6) S3.attach($(".stage", secs[n - 1]), $(".stage", secs[n - 1]).dataset.mode); else S3.detach(); }
    if (history.replaceState) history.replaceState(null, "", "#" + n + extraHash());
    if (PM[n]) { pmDraw(n); pfit(PINF[n]); }
    if (enter[n]) enter[n](prev);
    if (playing) startChapter(n);
  }
  var extra = "";
  function extraHash() { return extra; }

  // 휠 1번 = 1장(1초 잠금), 3D 위에서도 같다. 확대·축소는 +/− 버튼, Ctrl+휠(노트북 터치패드 핀치도 Ctrl+휠로 온다), 두 손가락 핀치
  window.addEventListener("wheel", function (e) {
    var oc = e.target.closest && e.target.closest(".info.open, .lys, .rows6, .pb6, #dw6 .p6");  // 펼친 "더 보기" 카드(2장)·층 목록(3~6장)·6장 엔진 목록 위에서 넘칠 때만 그 안이 스크롤된다
    if (oc && oc.scrollHeight > oc.clientHeight && !e.ctrlKey) return;
    e.preventDefault();
    if (has3D && cur === 6 && !dr6 && e.target.closest && e.target.closest("#b3d")) { S3.wheel(e.deltaY); return; }  // 6장만: 3D 상자 위 휠 = 확대·축소(끝에 닿아도 장은 안 넘어간다)
    if (e.ctrlKey) { if (has3D && cur <= 6 && cur > 1) S3.wheel(e.deltaY); return; }
    if (lock || Math.abs(e.deltaY) < 4) return;
    lockFor(); go(cur + (e.deltaY > 0 ? 1 : -1));
  }, { passive: false });
  function lockFor() { lock = true; setTimeout(function () { lock = false; }, 1000); }
  window.addEventListener("keydown", function (e) {
    var t = e.target, k = e.key;
    if (t && t.tagName === "INPUT") return;
    if (k === " " && t && (t.tagName === "BUTTON" || t.tagName === "SUMMARY")) return;
    if (cur >= 3 && cur <= 5 && (k === "ArrowLeft" || k === "ArrowRight")) { var ni = PORD.indexOf(PN[pmIds()[cur]]) + (k === "ArrowRight" ? 1 : -1); if (PORD[ni]) pmGo(PORD[ni].id); e.preventDefault(); return; }  // 묶음 끝에서는 옆 장의 노드로
    if (cur === 6 && k === "Escape" && dr6) { drawer6(false); return; }
    if (cur === 6 && (k === "ArrowLeft" || k === "ArrowRight")) { if (!dr6) step6(k === "ArrowRight" ? 1 : -1); e.preventDefault(); return; }  // 6장: ←/→ = 이전/다음 엔진
    var to = null;
    if (k === "ArrowDown" || k === "PageDown" || k === " ") to = cur + 1;
    else if (k === "ArrowUp" || k === "PageUp") to = cur - 1;
    else if (k === "Home") to = 1; else if (k === "End") to = N;
    else if (/^[1-7]$/.test(k)) to = +k;
    if (to !== null) { e.preventDefault(); if (lock && (k.indexOf("Arrow") === 0 || k.indexOf("Page") === 0 || k === " ")) return; lockFor(); go(to); }
  });
  window.addEventListener("hashchange", function () { var h = parseHash(); go(h.n); });

  // ---------- 자동 재생 ----------
  var DUR = [10, 14, 21, 22, 23, 18, 9], playing = false, timers = [], chStart = 0, raf = 0;
  var autoBtn = $("#autoBtn"), introAuto = $("#introAuto");
  function setBtn() { [autoBtn, introAuto].forEach(function (b) { b.textContent = playing ? "일시정지" : "자동 재생"; b.setAttribute("aria-pressed", playing); }); }
  function clearT() { timers.forEach(clearTimeout); timers.length = 0; }
  function at(ms, f) { timers.push(setTimeout(f, ms)); }
  function play() { playing = true; $$("details.more[open]").forEach(function (d) { d.open = false; }); setBtn(); go(cur === N ? 1 : cur); }
  function stop() { if (!playing) return; playing = false; clearT(); cancelAnimationFrame(raf); clearInterval(p7timer); setBtn(); $(".bar i", pager).style.width = (cur / N * 100) + "%"; }
  [autoBtn, introAuto].forEach(function (b) { b.addEventListener("click", function () { playing ? stop() : play(); }); });
  // 사용자가 휠·키·클릭하면 즉시 멈춤
  ["wheel", "keydown", "pointerdown"].forEach(function (ev) {
    window.addEventListener(ev, function (e) { if (playing && e.target !== autoBtn && e.target !== introAuto) stop(); }, true);
  });
  function startChapter(n) {
    clearT(); cancelAnimationFrame(raf); chStart = performance.now();
    var d = DUR[n - 1] * 1000, bar = $(".bar i", pager);
    (function tick() { var k = Math.min(1, (performance.now() - chStart) / d); bar.style.width = (k * 100) + "%"; if (k < 1 && playing) raf = requestAnimationFrame(tick); })();
    if (acts[n]) acts[n]();
    at(d, function () { if (!playing) return; if (n === N) { stop(); return; } go(n + 1); });
  }
  var acts = {
    2: function () { ZONES.forEach(function (z, i) { at(i * 2000, function () { selZone(i); }); }); },
    3: function () { selMod("전체"); at(0, function () { explode(true); }); ["팬", "저압 압축기", "고압 압축기", "연소기", "터빈"].forEach(function (k, i) { at(3500 + i * 3500, function () { selMod(k); }); }); },
    4: function () { [0, 4000, 7500, 11000, 14500, 18000].forEach(function (ms, i) { at(ms, function () { selFlow(i, true); }); }); },  // 05·06은 3초: 숫자 라벨이 다 뜬 뒤 2초 넘게 보이게
    5: function () { [0, 3500, 7000, 11500, 15500, 19000].forEach(function (ms, i) { at(ms, function () { learnGo(i, true); }); }); },  // 정거장 전환 0.75초(scene.js setLearn)를 빼고도 정거장마다 1초 넘게 다 보이게
    // 6장 18초: 묶음 개요(A) → 샘플 엔진 3대(data6.js SAMPLE6, 김파고 규칙) → 서랍(D). 엔진마다 전환 0.6초 뒤 숫자가 2.9초 보인다
    6: function () { drawer6(false); setFd6(SAMPLE6.subset); if (has3D) S3.rulSpin(true); SAMPLE6.units.forEach(function (u, i) { at(3500 + i * 3500, function () { selEng6(u, 1); }); }); at(14000, function () { selScat("ALL"); selP6(0); drawer6(true); }); },
    7: function () { at(reduce ? 0 : 1000, function () { setSub("FD001"); if (reduce) { setP(90); return; } setP(0); var pp = 0; p7timer = setInterval(function () { pp++; setP(pp); if (pp >= 90) clearInterval(p7timer); }, 6000 / 90); }); }
  };
  var p7timer = 0;
  var enter = {};

  // ---------- 02 정비 기지 ----------
  var zTabs = $("#zoneTabs"), zInfo = $("#zoneInfo");
  ZONES.forEach(function (z, i) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.setAttribute("aria-selected", "false");
    b.textContent = "①②③④⑤⑥⑦"[i] + " " + z.name.replace(/\(.*\)/, "").replace("엔진 공장: ", "").replace("엔진 상태 ", "");
    b.addEventListener("click", function () { selZone(i); }); zTabs.appendChild(b);
  });
  // 카드 끝의 접힌 "숫자·근거 더 보기"(2~5장 공통). 출처는 늘 이 안의 마지막 줄이다
  function more(inner, src) { return '<details class="more"><summary>숫자·근거 더 보기</summary>' + inner + '<p class="f">' + src + "</p></details>"; }
  function srcOf(n) { return $("#ch" + n + " .src3").innerHTML; }
  // 펼치면 카드 높이를 (버튼 top − 문장 띠 bottom − 26)으로 막고 카드 안에서 스크롤한다
  document.addEventListener("toggle", function (e) {
    var d = e.target, el = d.closest && d.closest(".info"); if (!el || !d.matches("details.more")) return;
    var sec = el.closest(".ch"), st = $(".fit > .strip", sec), eb = $(".fit > .ex-btns", sec) || $(".fit > .zoom", sec), mh = eb.offsetTop - st.offsetTop - st.offsetHeight - 26;
    el.classList.remove("open");
    if (getComputedStyle(el).top !== "auto") mh = Math.min(mh, sec.clientHeight - el.offsetTop - 20);  // 위에 붙은 카드(1440의 2·3장)는 화면 아래까지만
    el.style.maxHeight = d.open ? mh + "px" : ""; el.classList.toggle("open", d.open);
  }, true);
  function chips(list, cls) { return list.map(function (c) { return '<span class="chip' + (cls ? " " + cls : "") + (c.indexOf("없음") >= 0 ? " none" : "") + '">' + c + "</span>"; }).join(""); }
  function selZone(i) {
    zoneTouched = true;
    $$("button", zTabs).forEach(function (b, k) { b.setAttribute("aria-selected", k === i ? "true" : "false"); });
    var z = ZONES[i];
    zInfo.innerHTML = '<p class="eng">ZONE 0' + z.no + " · " + z.eng + "</p><h3>" + z.name + '</h3><div class="chips">' + chips(z.columns) + '</div><p class="d">' + gtag(z.desc, "g") +
      '</p><p class="f">센서·데이터: ' + z.sensors + (z.failure ? " · " + z.failure : "") + "</p>" + more("", srcOf(2));
    if (has3D) S3.focusZone(i);
  }
  if (has3D) { S3.onPick = function (i) { if (playing) stop(); selZone(i); }; S3.onUser = function () { if (playing) stop(); }; }
  // 처음 들어오면 기지 전체를 보여 주고 구역 순서를 안내
  function siteSummary() {
    zInfo.innerHTML = '<p class="eng">SITE OVERVIEW</p><h3>구역 7개, 한 바퀴 순환</h3><div class="chips">' + chips(["① 비행", "② 감시 센터", "③ 격납고", "④ 입고·분해", "⑤ 모듈 정비", "⑥ 시험동", "⑦ 출고"]) +
      '</div><p class="d">데이터(cycle·sensor)가 연결되는 곳은 ①·② 두 곳뿐이다. 빨간 점 = cycle 기록 한 줄이 감시 센터로 가는 모습. 트럭은 운반 스탠드에 실린 엔진을 ③→④⑤→⑥→⑦로 옮긴다.</p><p class="f">탭이나 건물을 눌러 구역을 고르면 지붕이 반투명해진다 · 배치는 예시(특정 시설 아님)</p>' + more("", srcOf(2));
  }
  var zoneTouched = false;
  enter[2] = function () { if (!zoneTouched) { siteSummary(); if (has3D) S3.overview(0); } };
  $$(".zoom [data-zoom]").forEach(function (b) { b.addEventListener("click", function () { if (has3D) S3.zoom(+b.dataset.zoom); }); });

  // ---------- 03 엔진 해부 ----------
  var mTabs = $("#modTabs"), mInfo = $("#modInfo");
  // ---------- 3~5장 파이프라인 노드 지도 + 패널(4칸·층 목록) — redesign/02_디자인지침.md ----------
  // 값은 content.js PIPE(노드표·짧은 문구)에서만 읽는다. 지도는 세 장이 같은 함수(pmDraw)로 그린다
  var PN = {}, PORD = PIPE.nodes.map(function (a) { var o = { id: a[0], ch: +a[0][0], i: +a[0].slice(2) - (a[0][0] === "3" ? 0 : 1), name: a[1], run: a[2], s: a[3], l: a[4], src: a[5], x: a[6] }; PN[o.id] = o; return o; });
  var PM = { 3: $("#modTabs"), 4: $("#flowTabs"), 5: $("#learnTabs") }, PINF = { 3: $("#modInfo"), 4: $("#flowInfo"), 5: $("#learnInfo") }, modKey = "전체";
  function ic(d) { return '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="' + d + '" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'; }
  var IC = { F: ic("M2.5 6a3.5 3.5 0 1 0 1.2-2.6M2 1.2v2.6h2.6"), N: ic("M6 11V3M2.5 3h7"), P: ic("M6 1.5 10.5 6 6 10.5 1.5 6z"), lock: ic("M3 5.5h6v5H3zM4.3 5.5V4a1.7 1.7 0 0 1 3.4 0v1.5") };
  var BN = { F: ["", "되돌아가 고친 기록"], N: ["막힘 ", "돌아가지 않기로 한 곳"], P: ["규칙 ", "규칙만 있고 실행 안 된 것"] };
  function pmIds() { return { 3: "3-0" + Math.max(0, MODULES.map(function (m) { return m.key; }).indexOf(modKey)), 4: "4-0" + ((flowIdx || 0) + 1), 5: "5-0" + ((learnIdx || 0) + 1) }; }
  function nm(id) { return id === "6" ? "6장 남은 수명" : id.slice(2) + " " + PN[id].name; }
  function pmDraw(c) {
    var box = PM[c], W = box.clientWidth, wide = W >= 1200, g = wide ? 20 : 17, bd = wide ? 40 : 24, id0 = pmIds()[c], P = {}, G = {}, x = 0, h = "", svg = "", dots = "";
    [3, 4, 5].forEach(function (ch) {
      PORD.forEach(function (n) { if (n.ch === ch) P[n.id] = ch === c ? [x + n.i * (92 + g), 30, 92, 48] : wide ? [x + n.i * 36, 40, 28, 28] : [x, 40, 100, 28]; });
      G[ch] = [x, ch === c ? 552 + 5 * g : wide ? 208 : 100]; x += G[ch][1] + (ch < 5 ? bd : 8);
    });
    P["6"] = [x, 30, wide ? 44 : 35, 48];
    function cx(id) { return P[id][0] + P[id][2] / 2; }
    function ex(id) { return id !== "6" && +id[0] === c; }
    function lab(t, x, y, on, pre) { h += '<i class="pm-t' + (on ? " on" : "") + '" style="left:' + Math.round(x) + "px;top:" + y + 'px">' + (pre || "") + t + "</i>"; }
    var nb = {}, segs = [], ticks = {}, ring = {};
    PIPE.lines.forEach(function (l) { if (l[2] === id0) l[1].forEach(function (f) { nb[f] = 1; }); if (l[1].indexOf(id0) >= 0) nb[l[2]] = 1; });
    function path(d, w, cls) { svg += '<path d="' + d + '" class="' + (w ? "w " : "") + (cls || "") + '"/>'; }
    function head(d, w) { svg += '<path d="' + d + '" class="ah' + (w ? " w" : "") + '"/>'; }
    function dot(d) { if (!reduce) dots += '<i class="pm-dot" style="offset-path:path(\'' + d + '\')"></i>'; }
    PIPE.lines.forEach(function (l) {
      var t = l[4], to = l[2], touch = to === id0 || l[1].indexOf(id0) >= 0, d;
      if (t === "adj") {  // 이웃 화살표(B) + 데이터 라벨(C)
        if (!ex(to)) return; var x1 = P[l[1][0]][0] + 92, x2 = P[to][0]; d = "M" + x1 + ",54H" + (x2 - 6);
        path(d, touch); head("M" + (x2 - 6) + ",50l6,4l-6,4z", touch); lab(l[3], (x1 + x2) / 2, 79, touch); if (to === id0) dot(d);
      } else if (t === "col") {  // L1: 3장 센서 → 4-01
        var x41 = P["4-01"][0], bx = G[3][0] + G[3][1] + bd / 2;
        if (c === 3) { d = "M" + cx("3-00") + ",82H" + (x41 - 12) + "V54H" + (x41 - 6); l[1].forEach(function (f) { path("M" + cx(f) + ",78V82", 1); }); path(d, 1); head("M" + (x41 - 6) + ",50l6,4l-6,4z", 1); lab(l[3], bx, 84, 1); }
        else if (touch) { d = "M" + (G[3][0] + G[3][1]) + ",54H" + (x41 - 6); path(d, 1); head("M" + (x41 - 6) + ",50l6,4l-6,4z", 1); lab(l[3], bx, 79, 1); dot(d); }
      } else if (touch || (ex(to) && l[1].every(ex))) segs.push({ l: l, touch: touch, span: Math.max.apply(null, l[1].map(function (f) { return Math.abs(cx(f) - cx(to)); })) });
      else l[1].concat([to]).forEach(function (id) { ticks[id] = 1; });
    });
    // 실제로 건너가는 선(A): 긴 선이 위 단. 같은 노드에 닿는 선은 윗변에서 나란히 벌린다
    var port = {}, used = {}, nl = 0, put = [];
    function pt(id, key) { port[id] = port[id] || []; if (port[id].indexOf(key) < 0) port[id].push(key); }
    segs.sort(function (a, b) { return b.span - a.span; });
    segs.forEach(function (sg, k) { sg.y = [8, 16, 24][k % 3]; sg.key = sg.l[0] + sg.l[2]; sg.l[1].concat([sg.l[2]]).forEach(function (id) { pt(id, sg.key); }); });
    function px(id, key) { var a = port[id], st = P[id][2] === 92 ? 12 : P[id][2] === 100 ? 9 : 6; return Math.round(cx(id) + (a.indexOf(key) - (a.length - 1) / 2) * st); }
    segs.forEach(function (sg) {
      var l = sg.l, to = l[2], dx = px(to, sg.key), dy = P[to][1], isDot = l[4] === "dot", lx = 0, fx = px(l[1][0], sg.key);
      l[1].forEach(function (f) {
        var sx = px(f, sg.key), s = dx > sx ? 1 : -1, d = "M" + sx + "," + P[f][1] + "V" + (sg.y + 6) + "Q" + sx + "," + sg.y + " " + (sx + 6 * s) + "," + sg.y + "H" + (dx - 6 * s) + "Q" + dx + "," + sg.y + " " + dx + "," + (sg.y + 6) + "V" + (dy - (isDot ? 2 : 6));
        path(d, sg.touch && !isDot, isDot ? "dt" : ""); if (to === id0 && !isDot) dot(d); lx += (sx + dx) / 2 / l[1].length;
      });
      if (isDot) svg += '<circle cx="' + dx + '" cy="' + (dy - 2) + '" r="2" class="dc"/>'; else head("M" + (dx - 4) + "," + (dy - 6) + "h8l-4,6z", sg.touch);
      if (sg.touch && !used[l[0]] && nl < 2) {
        var lw = l[3].replace(/[ -~·]/g, "").length * 14 + l[3].replace(/[^ -~·]/g, "").length * 8 + 14 + (l[0] === "L14" ? 15 : 0), ly = Math.max(-2, sg.y - 10), fr = [.5, .3, .7, .2, .8].filter(function (q) { var m = fx + (dx - fx) * q; return !put.some(function (r) { return Math.abs(r[2] - ly) < 20 && m - lw / 2 < r[1] + 6 && m + lw / 2 > r[0] - 6; }); })[0];
        if (fr) { lx = Math.max(lw / 2, Math.min(W - lw / 2, fx + (dx - fx) * fr)); put.push([lx - lw / 2, lx + lw / 2, ly]); used[l[0]] = 1; nl++; lab(l[3], lx, ly, 1, l[0] === "L14" ? IC.lock : ""); }  // 자리가 없으면 라벨 없이(패널 4칸 칩에 나온다)
      }
    });
    Object.keys(ticks).forEach(function (id) { if (P[id][2] !== 100 && !port[id]) svg += '<path d="M' + cx(id) + "," + (P[id][1] - 7) + 'v6" class="w"/>'; });
    // 되돌아간 선(D 아래 단): 출발이 노드인 F5·F6만. 출발은 5-06의 "확인용" 결과다(test에서 출발하는 선은 없다)
    var rl = [];
    PIPE.recs.forEach(function (r) {
      if (!r[5]) return; var f = r[5], to = r[2][0], touch = f === id0 || to === id0; if (!touch && !(ex(f) && ex(to))) return;
      var sx = cx(f) + (ex(f) ? 0 : 0), sy = ex(f) ? 124 : 68, dxx = cx(to), dy = ex(to) ? 124 : 69;
      svg += '<path d="M' + sx + "," + sy + "V129H" + dxx + "V" + (dy + 6) + '" class="w rail"/><path d="M' + (dxx - 4) + "," + (dy + 6) + 'h8l-4,-6z" class="ah w"/>'; rl.push(r[0]); ring[to] = 1;
    });
    if (rl.length) { var rf = "5-06"; if (ex(rf)) lab(rl.join("·") + " · 확인용에서", Math.min(cx(rf), W - 70), 79, 1); else lab(rl.join("·") + " · 확인용에서", G[5][0] + G[5][1] / 2, 101, 1); }
    // 노드·묶음·배지
    PORD.forEach(function (n) {
      var q = P[n.id], st = n.id === id0 ? " cur" : nb[n.id] ? " nb" : "", sel = n.id === id0;
      if (ex(n.id)) {
        h += '<button type="button" role="tab" class="pn' + st + (ring[n.id] ? " ring" : "") + '" data-id="' + n.id + '" aria-selected="' + sel + '" style="left:' + q[0] + 'px"><b>' + n.id.slice(2) + "</b> <span>" + n.name + "</span></button>";
        if (n.run) h += '<i class="pm-run" style="left:' + (q[0] + 38) + 'px">실행 ' + n.run + "</i>";
        if (c === 3) h += '<i class="pm-c" style="left:' + cx(n.id) + 'px">' + PIPE.cnt[n.id] + "</i>";
        var cn = { F: 0, N: 0, P: 0 }, bw = 0, bh = "";
        PIPE.recs.forEach(function (r) { if (r[2].indexOf(n.id) >= 0) cn[r[1]]++; });
        ["F", "N", "P"].forEach(function (k) { if (cn[k]) { bw += (k === "F" ? 38 : 66) + (bw ? 4 : 0); bh += '<button type="button" class="pb ' + k + '" data-id="' + n.id + '" data-ly="rec" aria-label="' + BN[k][1] + " " + cn[k] + '건" title="' + BN[k][1] + " " + cn[k] + '건">' + IC[k] + "<i>" + BN[k][0] + "</i>" + cn[k] + "</button>"; } });
        if (bh) h += '<div class="pm-b' + (bw > 70 ? " cp" : "") + '" style="left:' + cx(n.id) + 'px">' + bh + "</div>";
      } else if (wide) h += '<button type="button" class="pc' + st + (ring[n.id] ? " ring" : "") + '" data-id="' + n.id + '" aria-label="' + nm(n.id) + '" style="left:' + q[0] + 'px"><b>' + n.id.slice(2) + '</b><span class="tip">' + nm(n.id) + "</span></button>";
    });
    [3, 4, 5].forEach(function (ch) {
      if (ch === c) return; var fb = PIPE.fb[ch] ? " " + IC.F + " " + PIPE.fb[ch] : "", any = PORD.some(function (n) { return n.ch === ch && nb[n.id]; });
      if (wide) h += '<i class="pm-g" style="left:' + (G[ch][0] + 104) + 'px">' + PIPE.ch[ch] + fb + "</i>";
      else h += '<button type="button" class="pg' + (any ? " nb" : "") + '" data-ch="' + ch + '" style="left:' + G[ch][0] + 'px">' + PIPE.ch[ch] + "</button>" + (fb ? '<i class="pm-g" style="left:' + (G[ch][0] + 50) + 'px">' + fb + "</i>" : "");
    });
    h += '<span class="pe' + (nb["6"] ? " nb" : "") + '" style="left:' + P["6"][0] + 'px">→ 6장</span>';
    box.classList.toggle("play", playing);
    box.innerHTML = '<svg class="pm-l" width="' + W + '" height="132" aria-hidden="true">' + svg + "</svg>" + h + dots;
  }
  function pmAll() { [3, 4, 5].forEach(pmDraw); }
  function pmGo(id, ly) {
    if (document.activeElement && document.activeElement.blur && (id === "6" || PN[id].ch !== cur)) document.activeElement.blur();  // 다른 장으로 넘어갈 때: 숨는 장에 포커스가 남지 않게
    if (id === "6") { go(6); return; } var n = PN[id]; if (n.ch !== cur) go(n.ch);
    if (n.ch === 3) selMod(MODULES[n.i].key); else if (n.ch === 4) selFlow(n.i); else learnGo(n.i);
    if (ly) lyGo(PINF[n.ch], ly, true);
  }
  [3, 4, 5].forEach(function (c) {
    PM[c].classList.add("pm");
    PM[c].addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; if (b.dataset.ch) go(+b.dataset.ch); else pmGo(b.dataset.id, b.dataset.ly); });
    PINF[c].addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      if (b.dataset.id) pmGo(b.dataset.id); else if (b.dataset.ly) lyGo(PINF[c], b.dataset.ly, b.classList.contains("asm"));
    });
    PINF[c].addEventListener("scroll", function () { lyUpd(PINF[c]); }, true);
    var st = $(".fit:not(.old2d) > .strip", secs[c - 1]), n = $$("li", st).length - 1;  // 좁은 화면: 문장 띠는 첫 문장만 + "+n"
    if (n > 0) { var sm = document.createElement("button"); sm.type = "button"; sm.className = "sm"; sm.textContent = "+" + n; sm.setAttribute("aria-label", "문장 " + n + "개 더 보기"); sm.addEventListener("click", function () { st.classList.toggle("all"); }); $("li", st).appendChild(sm); }
    var cn = document.createElementNS(NS, "svg"); cn.setAttribute("class", "conn"); cn.setAttribute("aria-hidden", "true"); st.parentNode.insertBefore(cn, st.parentNode.firstChild);
  });
  // 등급 글자 → 배지(대괄호 없이). 추정 "?", 해석 보류 "??"는 style.css가 붙인다
  function gb(h) { return h.replace(/<em class="g">\[([^\]]+)\]<\/em>/g, function (m, g) { return '<em class="g gb' + (g === "확인됨" ? " ok" : g === "해석 보류" ? " q2" : g.indexOf("사실") === 0 ? "" : " q1") + '">' + g + "</em>"; }); }
  function cut(t) { var k = t.indexOf(". "); return k < 0 ? [t, ""] : [t.slice(0, k + 1), t.slice(k + 2)]; }
  var LYN = [["more", "핵심"], ["res", "분석"], ["est", "추정"], ["ev", "근거"], ["rec", "기록"]];
  // 패널: 머리(지도와 같은 배지) → 핵심(제목 + 첫 문장) → 4칸 → 층 이름 줄 → 층 목록(핵심 더 / 분석 결과 / 추정·해석 / 근거 데이터 / 기록)
  // o = { eng, title, core, more[], res[], est[], ev[], asm }. 목록 항목은 문장(끝의 [등급]은 배지가 된다) 또는 { h: html }
  function panel(el, id, o) {
    var n = PN[id], ins = [], outs = [];
    PIPE.lines.forEach(function (l) { if (l[4] === "dot") return; if (l[2] === id) l[1].forEach(function (f) { if (ins.indexOf(f) < 0) ins.push(f); }); if (l[1].indexOf(id) >= 0 && outs.indexOf(l[2]) < 0) outs.push(l[2]); });
    if (id === "4-06") ins = ["5-03"].concat(ins.filter(function (f) { return f[0] !== "5"; }));  // "← 5장 모델"이 첫째(학습이 끝난 모델을 쓰는 단계)
    function cp(a, ar) { return a.slice(0, 2).map(function (t) { return '<button type="button" class="nc" data-id="' + t + '" title="' + nm(t) + '" aria-label="' + nm(t) + (ar === "←" ? "에서 받음" : "(으)로 보냄") + '">' + (id === "4-06" && t === "5-03" ? "5장 모델" : t === "6" ? "6장" : t) + "</button>"; }).join("") + (a.length > 2 ? '<span class="nc" title="' + a.slice(2).map(nm).join(", ") + '">+' + (a.length - 2) + "</span>" : ""); }
    function it(x) { return typeof x === "string" ? "<p>" + gtag(x, "g") + "</p>" : x.h; }
    var rec = PIPE.recs.filter(function (r) { return r[2].indexOf(id) >= 0 || r[5] === id; }).map(function (r) {
      return { h: '<p class="rc">' + IC[r[1]] + "<b>" + r[0] + "</b> · " + (r[3] ? r[3] + " · " : "") + r[4] + (r[5] === id ? " (이 노드의 확인용 결과에서 출발 → " + r[2][0] + ")" : r[5] ? " (" + r[5] + " 확인용에서)" : "") + "</p>" }; });
    var LY = { more: o.more, res: o.res, est: o.est, rec: rec,
      ev: ["받는 것(노드표 원문): " + n.l[0], "하는 일(노드표 원문): " + n.l[1], "내보내는 것(노드표 원문): " + n.l[2], "역할(노드표 원문): " + n.l[3]].concat(n.x, o.ev, ["노드표 출처: " + n.src]) };
    el.innerHTML = gb('<div class="ph"><span class="nb"><b>' + id.slice(2) + "</b> " + n.name + '</span><p class="eng">' + o.eng + "</p>" + (o.asm ? '<button type="button" class="asm" data-ly="est">?? 센서 이름 = 가정</button>' : "") + "</div>" +
      "<h3>" + o.title + '</h3><p class="d">' + gtag(o.core, "g") + "</p>" +
      '<div class="io"><div class="io3"><div><b>받는 것</b>' + cp(ins, "←") + "<p>" + n.s[0] + "</p></div><i>→</i><div><b>하는 일</b><p>" + n.s[1] + "</p></div><i>→</i><div><b>내보내는 것</b>" + cp(outs, "→") + "<p>" + n.s[2] + '</p></div></div><p class="role"><b>역할</b>' + n.s[3] + "</p></div>" +
      '<div class="lyt">' + LYN.map(function (k) { return '<button type="button" data-ly="' + k[0] + '"' + (LY[k[0]].length ? "" : " disabled") + ">" + k[1] + " " + LY[k[0]].length + "</button>"; }).join("") + "</div>" +
      '<div class="lyw"><div class="lys" tabindex="0">' + LYN.map(function (k) { return LY[k[0]].length ? '<section class="ly ' + k[0] + '">' + (k[0] === "est" ? "<h4>추정·해석(가정 포함)</h4>" : "") + LY[k[0]].map(it).join("") + "</section>" : ""; }).join("") + '</div><p class="mo">↓ 더 있음</p></div>');
    pfit(el);
  }
  // 패널 높이 = 문장 띠 아래 + 16까지. 층 목록만 남은 높이 안에서 스크롤. 좁은 화면(1100 이하)이나 목록 자리가 48px보다 작으면 접어 두고(fold) 층 이름을 누르면 4칸 자리에 연다
  function pfit(el) {
    var sec = el.closest(".ch"), st = $(".fit > .strip", sec), lyw = $(".lyw", el); if (!lyw) return;
    st.classList.remove("all"); el.classList.remove("fold", "lopen");
    el.style.maxHeight = "none";
    var bot = parseFloat(getComputedStyle(el).bottom) || 16, mh = sec.clientHeight - bot - (st.offsetTop + st.offsetHeight + 16), rest = el.offsetHeight - lyw.offsetHeight;
    el.style.maxHeight = mh + "px";
    if (innerWidth <= 1100 || mh - rest < 48) el.classList.add("fold");
    lyUpd(el);
  }
  function lyGo(el, key, force) {
    var lys = $(".lys", el), sc = $(".ly." + key, el); if (!sc) return;
    if (el.classList.contains("fold")) { if (el.classList.contains("lopen") && el.dataset.ly === key && !force) { el.classList.remove("lopen"); lyUpd(el); return; } el.classList.add("lopen"); }
    el.dataset.ly = key; lys.scrollTop = sc.offsetTop; lyUpd(el, key);
  }
  function lyUpd(el, key) {
    var lys = $(".lys", el); if (!lys) return; var on = key || "";
    if (!on) $$(".ly", lys).forEach(function (sc) { if (sc.offsetTop <= lys.scrollTop + 4) on = sc.className.split(" ")[1]; });
    var shown = !el.classList.contains("fold") || el.classList.contains("lopen");
    $$(".lyt button", el).forEach(function (b) { b.classList.toggle("on", shown && b.dataset.ly === on); });
    $(".lyw", el).classList.toggle("mor", lys.scrollHeight - lys.scrollTop - lys.clientHeight > 4);
  }
  // 장면 ↔ 패널 연결선: 지금 단계 물체(3장은 고른 모듈)의 화면 상자 오른쪽 가운데 → 패널 왼쪽 변(머리 배지 높이). 카메라가 멈춘 뒤에만 보인다
  var cnLast = "";
  setInterval(function () {
    if (!has3D || cur < 3 || cur > 5 || !S3.objBox) return;
    var sec = secs[cur - 1], cn = $(".conn", sec), inf = PINF[cur], b = S3.objBox(), key = b ? b.map(Math.round).join() + "," + inf.offsetTop : "";
    if (!b || key !== cnLast) { cnLast = key; cn.classList.remove("on"); return; }
    var x1 = inf.offsetLeft, y1 = inf.offsetTop + 25, x0 = Math.round(b[2]), y0 = Math.round((b[1] + b[3]) / 2), xm = x1 - 28, pg = pager.getBoundingClientRect();
    if (xm - x0 < 12 || x1 - x0 < 40 || x0 < 0 || y0 < 0 || y0 > sec.clientHeight || (x0 < pg.right + 20 && y0 > pg.top - 10 && y0 < pg.bottom + 10)) { cn.classList.remove("on"); return; }
    cn.innerHTML = '<path d="M' + x0 + "," + y0 + "H" + xm + "L" + x1 + "," + y1 + '" fill="none" stroke="#ccc"/><circle cx="' + x0 + '" cy="' + y0 + '" r="9" fill="rgba(237,28,42,.3)"/><circle cx="' + x0 + '" cy="' + y0 + '" r="4" fill="#ed1c2a"/><circle cx="' + x1 + '" cy="' + y1 + '" r="4" fill="#ed1c2a"/>';
    cn.classList.add("on");
  }, 250);
  function selMod(k) {
    var m = MODULES.filter(function (x) { return x.key === k; })[0] || MODULES[0]; k = m.key; modKey = k;
    // 문장 분류는 노드표 4-1절 그대로. 한 문자열이 갈린 곳은 첫 마침표에서 나눈다(글자는 그대로)
    var mi = MODULES.indexOf(m), d = cut(m.desc), f = cut(m.fail), isTop = function (c) { return /^sensor_(11|4) /.test(c); };
    var o = { eng: m.eng, title: m.title, core: d[0], more: [], res: [], est: [], ev: [], asm: true };
    if (d[1]) (mi === 0 ? o.ev : o.more).push(d[1]);
    // 센서 11·4 = 5장 "모델이 가장 많이 본 센서"
    m.sensors.filter(isTop).forEach(function (c) { o.res.push({ h: '<div class="chips"><span class="chip top">' + c + ' <b>' + (/_4 /.test(c) ? "FD001·002에서 많이 본 센서" : "모델이 가장 많이 본 센서") + "</b></span></div>" }); });
    if (m.top) o.res.push(m.top);
    if (m.margin) o.more = o.more.concat(m.margin.slice(0, 4));
    if (mi === 1) { o.more.push(f[0]); o.res.push(f[1]); } else if (mi === 3) { o.more.push(f[0]); o.est.push(f[1]); } else o.ev.push(m.fail);
    o.est.push("센서 번호와 이름의 대응은 논문 표 순서를 가정한 것이다. [해석 보류]");  // 전체·연소기도 계산값 이름(epr·farB 등)이 보여서 같이 둔다(머리 배지 "센서 이름 = 가정"이 이 칸으로 내려온다)
    if (m.sensors.some(function (c) { return !isTop(c); })) o.ev.unshift({ h: '<div class="chips">' + chips(m.sensors.filter(function (c) { return !isTop(c); })) + "</div>" });
    if (m.calc) o.ev.push("점선 칩 = 제어기·계산값(엔진 표면 센서 아님)", { h: '<div class="chips">' + chips(m.calc, "calc") + "</div>" });
    if (m.margin) o.ev.push(m.margin[4]);
    o.ev.push({ h: "<p>" + srcOf(3) + "</p>" });
    panel(mInfo, "3-0" + mi, o); pmDraw(3);
    if (has3D) S3.setModule(k);
  }
  var exploded = false;
  function explode(on) { exploded = on; if (has3D) S3.explode(on); }
  $("#btnExplode").addEventListener("click", function () { explode(true); });
  $("#btnAssemble").addEventListener("click", function () { explode(false); });
  selMod("전체");

  // ---------- 04 데이터 흐름 ----------
  // 3D 장(탭·설명 카드·리본)이 기본. flowList·trSvg·rowSample은 3D를 못 띄울 때 보이는 예전 2D 화면(.old2d)이다
  var fl = $("#flowList"), fTabs = $("#flowTabs"), fInfo = $("#flowInfo"), flowIdx = 0, selRib = 0;
  var FTAB = ["한 줄", "수신", "상수 빼기", "조건 맞추기", "입력", "예측·경보"];
  FLOW.forEach(function (f, i) {
    var r = document.createElement("div"); r.className = "row"; r.tabIndex = 0;
    r.innerHTML = '<dt><span class="n">0' + (i + 1) + "</span>" + f.t + '<span class="z">' + f.zone + "</span></dt><dd>" + f.s + ' <em class="g7">[' + f.g + "]</em><br><b>컬럼:</b> " + f.cols + "</dd>";
    r.addEventListener("click", function () { selFlow(i); });
    r.addEventListener("keydown", function (e) { if (e.key === "Enter") selFlow(i); });
    fl.appendChild(r);
  });
  // 센서 추세 그림: 전형 엔진(FD004, eval/html_sensor_progress.csv) / 실제 기록 한 대(FD001 unit 10, eval/html_fit_engine_s11.csv)
  var trSvg = $("#trSvg"), trKind = "typ";
  var TRCAP = {
    typ: { t: "열화가 진행될수록 센서 11·4가 오른다 (전형 엔진)", c: ["전형 엔진은 학습 엔진의 중앙값으로 만든 가상 엔진이다. [사실]", "설명용 예시(모델 예측)이고, test 성적이 아니다. [사실]",
      "FD004에서 진행도 0→50→100%일 때 센서 11은 −0.69→−0.13→2.35다. [사실]", "같은 구간에서 예측은 125.0→108.8→5.4 cycle로 내려갔다. [사실]", "세로축 값은 운전 조건별 학습 평균에서 떨어진 정도다(0 = 평균). [사실]"] },
    u10: { t: "실제 기록 한 대: FD001 unit 10 (cycle 1~222)", c: ["학습에 쓴 엔진이라 성능 근거가 아니다. [사실]", "센서 11은 처음 30 cycle 평균 z −1.49에서 마지막 30 cycle 평균 z +1.40이 됐다. [사실]",
      "센서 4는 같은 비교에서 z −1.40에서 +1.35가 됐다. [사실]"] }
  };
  // 문장 끝 [등급]을 등급 글자 모양으로 (어두운 장은 "g", 흰 장은 "g7")
  function gtag(t, c) { return t.replace(/\[([^\]]+)\]$/, '<em class="' + (c || "g7") + '">[$1]</em>'); }
  function drawTrend(k) {
    trKind = k; trSvg.innerHTML = "";
    $$("[data-tr]").forEach(function (b) { b.setAttribute("aria-selected", b.dataset.tr === k ? "true" : "false"); });
    $("#trT").textContent = TRCAP[k].t;
    $("#trCap").innerHTML = TRCAP[k].c.map(function (c) { return "<li>" + gtag(c, "g") + "</li>"; }).join("");
    var L = 46, R = trSvg.clientWidth - 60, T = 26, B = trSvg.clientHeight - 48, F = { fill: "#ccc", "font-size": 14 };
    var rows = k === "typ" ? SENS.FD004.map(function (r) { return [r[0], r[3], r[4]]; }) : FIT10.map(function (r) { return [r[0], r[3], r[5]]; });
    var x0 = rows[0][0], x1 = rows[rows.length - 1][0], ymin = -2.5, ymax = 3.5;
    var X = function (v) { return L + (v - x0) / (x1 - x0) * (R - L); }, Y = function (v) { return B - (v - ymin) / (ymax - ymin) * (B - T); };
    [-2, 0, 2].forEach(function (v) { sv("line", { x1: L, x2: R, y1: Y(v), y2: Y(v), stroke: v === 0 ? "rgba(255,255,255,.35)" : "rgba(255,255,255,.12)" }, trSvg); txt(trSvg, L - 8, Y(v) + 5, v < 0 ? "−" + (-v) : v, Object.assign({ "text-anchor": "end" }, F)); });
    (k === "typ" ? [0, 25, 50, 75, 100] : [1, 50, 100, 150, 200]).forEach(function (v) { txt(trSvg, X(v), B + 20, k === "typ" ? v + "%" : v, Object.assign({ "text-anchor": "middle" }, F)); });
    txt(trSvg, (L + R) / 2, B + 40, k === "typ" ? "열화 진행도 (전형 수명 기준)" : "cycle", Object.assign({ "text-anchor": "middle" }, F));
    txt(trSvg, 12, (T + B) / 2, "z", F);
    sv("polyline", { points: rows.map(function (r) { return X(r[0]) + "," + Y(r[2]); }).join(" "), fill: "none", stroke: "#fff", "stroke-width": 1.5 }, trSvg);
    sv("polyline", { points: rows.map(function (r) { return X(r[0]) + "," + Y(r[1]); }).join(" "), fill: "none", stroke: "#ff6f37", "stroke-width": 2 }, trSvg);
    if (k === "typ") {
      // 0·50·100% 센서 11 값과 예측 (캡션 숫자와 같은 행)
      [0, 50, 100].forEach(function (p) { var r = SENS.FD004[p]; sv("circle", { cx: X(p), cy: Y(r[3]), r: 4, fill: "#ff6f37" }, trSvg); txt(trSvg, X(p) + (p === 100 ? -6 : 6), Y(r[3]) - 14, "남은 수명 예측 " + DEG.FD004.points[p][3].toFixed(1) + " cycle", { fill: "#fff", "font-size": 14, "text-anchor": p === 100 ? "end" : "start" }); });
    } else {
      // 처음·마지막 30 cycle 평균 (README "HTML 비판 반영(김파고 몫)" 1번 값)
      U10M.forEach(function (m) { sv("line", { x1: X(m[0]), x2: X(m[1]), y1: Y(m[2]), y2: Y(m[2]), stroke: "#ff6f37", "stroke-width": 4 }, trSvg); txt(trSvg, X(m[0]) + (m[0] > 100 ? -6 : 30), Y(m[2]) + (m[2] < 0 ? 24 : -10), (m[0] > 100 ? "마지막" : "처음") + " 30 cycle 평균 " + (m[2] > 0 ? "+" : "−") + Math.abs(m[2]).toFixed(2), { fill: "#fff", "font-size": 14, "text-anchor": m[0] > 100 ? "end" : "start" }); });
    }
    var lg = sv("g", { transform: "translate(" + L + ",10)" }, trSvg);
    sv("line", { x1: 0, x2: 18, y1: 0, y2: 0, stroke: "#ff6f37", "stroke-width": 2 }, lg); txt(lg, 24, 5, "센서 11 (Ps30 가정)", { fill: "#fff", "font-size": 14 });
    sv("line", { x1: 170, x2: 188, y1: 0, y2: 0, stroke: "#fff", "stroke-width": 1.5 }, lg); txt(lg, 194, 5, "센서 4 (T50 가정)", { fill: "#fff", "font-size": 14 });
    if (has3D) S3.setTrend(k);
    flowCard();
  }
  // 엔진 전환 버튼: 리본이 안 보이는 단계에서 누르면 05(리본)로 간다
  var trUser = false;
  $$("[data-tr]").forEach(function (b) { b.addEventListener("click", function () { trUser = true; drawTrend(b.dataset.tr); if (has3D && flowIdx < 4) selFlow(4); }); });
  var R = TRAIN_ROW, CONST = ["sensor_1", "sensor_5", "sensor_18", "sensor_19"];
  function shortName(k) { return k.replace("sensor_", "s").replace("op_setting_", "op"); }
  function fz(v, d) { return (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(d); }
  function pf(t) { return '<p class="f">' + gtag(t, "g") + "</p>"; }
  // 한 줄 예시(cmapss_train.csv 첫 행)와 단계별 메모. 2D·3D 카드가 같이 쓴다
  var NOTE = FNOTE;
  function rowCells(i) {
    return Object.keys(R).map(function (k) {
      var cls = "cell";
      if (i === 0 && k !== "subset") cls += " hi";
      if (i === 1 && k === "subset") cls += " hi";
      if (i >= 2 && CONST.indexOf(k) >= 0) cls += " off";
      if (i === 3 && k.indexOf("op_setting") === 0) cls += " hi";
      if (i === 5 && (k === "sensor_11" || k === "sensor_4")) cls += " hi";
      return '<span class="' + cls + '">' + shortName(k) + " " + R[k] + "</span>";
    }).join("");
  }
  // 5단계: 실제 모델 입력 예시 (eval/html_model_input_example.json)
  function inputLines() {
    var m = MINPUT, e = m["입력_예시"];
    return ["원본 센서 값이 아래 입력 숫자로 바뀌어 모델에 들어간다. [사실]",
      "센서 11 — 5 cycle 평균 " + fz(e.sensor_11_m5, 3) + " · 30 cycle 평균 " + fz(e.sensor_11_m30, 3) + " · 기울기 " + fz(e.sensor_11_slope, 4) + " [사실]",
      "센서 4 — 5 cycle 평균 " + fz(e.sensor_4_m5, 3) + " · 30 cycle 평균 " + fz(e.sensor_4_m30, 3) + " · 기울기 " + fz(e.sensor_4_slope, 4) + " [사실]",
      "여기에 누적 cycle " + e.cycle + "을 더한다. 입력은 모두 " + Object.keys(m["전체_입력_46개"]).length + "개이고 화면에는 7개만 보인다. [사실]",
      "누적 cycle은 기록 첫 줄부터 센 수다. [사실]", "정비 뒤 다시 단 엔진의 기록은 데이터에 없어, 그런 엔진에서는 이 모델을 확인한 적이 없다. [사실]",
      "이 시점의 원본 센서 11 값은 " + m["센서11_원값_이 시점"] + "다. [사실]",
      "이 시점 예측은 " + m.rul_pred_clip125 + ", 실제 남은 수명은 " + m.rul_true + "다. 학습 엔진이라 성능 근거가 아니다. [사실]"];
  }
  var MI_TTL = "모델 입력 예시 — FD001 unit " + MINPUT.unit + ", cycle " + MINPUT.cycle + " (학습 엔진)";
  var st4 = $("#ch4 .fit:not(.old2d) > .strip"), ST4 = null;
  function strip4(on) {
    var li = $$("li", st4);
    if (!ST4) ST4 = li.map(function (l) { var c = l.cloneNode(true), s = $(".sm", c); if (s) c.removeChild(s); return c.innerHTML; });
    li.forEach(function (l, k) { var s = $(".sm", l); l.innerHTML = on ? gtag(STRIP402[k], "g") : ST4[k]; if (s) l.appendChild(s); });
  }
  function selFlow(i, auto) {
    flowIdx = i = Math.max(0, Math.min(FLOW.length - 1, i)); strip4(i === 1);
    // 05의 카드 숫자(unit 10, cycle 150)와 화면 리본이 같은 엔진이 되게: 엔진을 직접 고르기 전에는 05만 unit 10
    if (has3D && (auto || !trUser) && trKind !== (i === 4 ? "u10" : "typ")) drawTrend(i === 4 ? "u10" : "typ");
    $$(".row", fl).forEach(function (r, k) { r.classList.toggle("sel", k === i); });
    $("#rowSample").innerHTML = i === 4 ? "<h4>" + MI_TTL + "</h4><ul class=\"mi\">" + inputLines().map(function (t) { return "<li>" + gtag(t, "g") + "</li>"; }).join("") + "</ul>"
      : "<h4>한 줄 예시 — cmapss_train.csv 첫 행(원본 값)</h4><div class=\"cells\">" + rowCells(i) + "</div><p>" + NOTE[i] + "</p>";
    flowCard(); pmDraw(4);
    if (has3D) S3.setFlow(i, auto);
  }
  // 3D 장의 설명 카드(김술술 10_sulsul_ch45_card): STEP·결론 제목·문장 + 그림 읽는 줄. 표·센서 추세 문장(TRCAP)·출처는 접힌 "더 보기" 안
  function flowCard() {
    // 문장 분류는 노드표 4-2절 그대로(주의·한계 문장 = 핵심 더, 예시 값·그림 읽는 법·출처 = 근거 데이터, "가정" = 추정·해석)
    var i = flowIdx, f = FLOW[i], L = inputLines(), T = TRCAP[trKind], tr = i === 1 || i >= 4, src = srcOf(4).split(" · 센서 이름은");
    var LGD = { h: '<p class="f lgd"><i class="o"></i><span>' + (selRib === 11 ? "<b>센서 11 (Ps30 가정)</b>" : "센서 11 (Ps30 가정)") + "</span><i></i><span>" + (selRib === 4 ? "<b>센서 4 (T50 가정)</b>" : "센서 4 (T50 가정)") + "</span></p>" };
    var o = { eng: "STEP 0" + (i + 1) + " · " + f.zone, title: f.h, core: f.s + " [" + f.g + "]", more: [], res: [], est: [{ h: "<p>센서 이름은" + src[1] + "</p>" }], ev: [], asm: tr };
    if (NOTE[i]) o.ev.push(NOTE[i].replace("위 그림의 세로축(z)", "05 리본의 높이(z)"));
    if (i === 3) { o.more.push("평균·표준편차는 학습 엔진 567대로만 구했다. test에는 그 값을 그대로 쓴다(전처리 D8). [사실]"); o.ev.push("화살표는 맞추기 전(원값) → 맞춘 뒤(z점수)다. [사실]"); }
    if (i === 4) { o.more.push(L[4], L[5]); o.ev.push(trKind === "typ" ? MI_TTL.replace("모델 입력 예시", "다른 엔진 예(화면 리본 아님)") : MI_TTL, L[0], L[1], L[2], L[3], L[6], L[7]); }
    o.ev.push("컬럼: " + f.cols);
    if (i !== 4) o.ev.push("한 줄 예시 — cmapss_train.csv 첫 행(원본 값)", { h: '<div class="cells">' + rowCells(i) + "</div>" });
    if (tr) { o.ev.push(LGD, T.t); T.c.forEach(function (c, k) { (k === (trKind === "typ" ? 1 : 0) ? o.more : o.ev).push(c); }); }
    o.ev.push({ h: "<p>" + src[0] + "</p>" });
    panel(fInfo, "4-0" + (i + 1), o);
  }
  // 센서 점(또는 "눌러 보기" 라벨) 클릭: 센서 11·4면 그 리본을 강조하고 05로, 다른 센서면 2초 안내
  function selSensor(key) {
    if (playing) stop();
    var m = /^sensor_(11|4) /.exec(key);
    if (!m) { S3.flowMsg(key); return; }
    selRib = +m[1]; S3.selRibbon(selRib); selFlow(4);
  }
  if (has3D) S3.onSensor = selSensor;
  drawTrend("typ"); selFlow(0);
  enter[4] = function () { if (has3D) S3.setFlow(flowIdx); };

  // ---------- 05 AI 학습 ----------
  // 3D 장(탭·설명 카드·정거장 6곳)이 기본. learnDet·dia5·learnSvg는 3D를 못 띄울 때 보이는 예전 2D 화면(.old2d)이다
  var learnIdx = 0, lSvg = $("#learnSvg"), lSteps = $("#learnSteps"), lTabs = $("#learnTabs"), lInfo = $("#learnInfo");
  var LTAB = ["나누기", "정답", "HGB", "AE", "IQR", "세 번 확인"];
  LEARN.forEach(function (c, i) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.textContent = "0" + (i + 1) + " " + c.tag.split("· ")[1]; b.dataset.n = "0" + (i + 1); b.title = b.textContent;
    b.addEventListener("click", function () { learnGo(i); }); lSteps.appendChild(b);
  });
  // 카드 "더 보기"에 넣는 줄: 예전 2D 도식(.dia5)의 글을 그대로 읽어 온다(원문 한 곳). 0 = 카드에 보이는 줄
  var DIA = $$(".dia5 .dr").map(function (dr) { return $$(".db", dr).map(function (d) { return d.firstChild.textContent + ": " + d.lastChild.textContent; }); });
  var LX = { 0: "test " + $(".split5 .lock").lastChild.textContent, 2: [DIA[0][1]], 3: DIA[1], 5: ["학습 안 검증은 겹 밖 컷 예측을 모아 계산(03 단계의 13.35는 겹 평균)"] };
  function learnGo(i, auto, delay) {
    learnIdx = Math.max(0, Math.min(LEARN.length - 1, i));
    learnDraw(); beatShow(false);
    if (has3D) S3.setLearn(learnIdx, auto, delay);
  }
  function learnDraw() {
    var c = LEARN[learnIdx], n2 = "0" + (learnIdx + 1);
    $("#learnDet").innerHTML = '<p class="tg">' + c.tag + "</p><h3>" + c.title + "</h3>" + c.body.concat(c.more || []).map(function (t) { return "<p>" + gtag(t) + "</p>"; }).join("") + '<p class="src">출처: ' + c.src + "</p>";
    $$("button", lSteps).forEach(function (b, k) { b.setAttribute("aria-selected", k === learnIdx ? "true" : "false"); });
    $("#learnCur").textContent = n2; $("#learnCur3").textContent = n2;
    lSvg.innerHTML = ""; drawLearn(learnIdx, lSvg);
    // 문장 분류는 노드표 4-3절 그대로("가정" 문장 = 추정·해석, 수치·판정 = 분석 결과, 주의 = 핵심 더)
    var k = learnIdx, B = c.body, M = c.more || [], o = { eng: c.tag, title: c.title, core: B[0], more: [], res: [], est: [], ev: [] };
    if (k === 0) { o.more.push(B[1]); o.ev.push(LX[0]); }
    if (k === 1) o.est.push(B[1]);
    if (k === 2) { o.core = DIA[0][1]; o.more.push(B[2]); o.res.push(B[0], B[1]); o.est.push(B[3], M[0]); o.ev.push({ h: '<div class="chips"><span class="chh">FD001 permutation 몫</span>' + chips(K6.FD001.map(function (b) { return b[0] + " " + b[1].toFixed(2); })) + "</div>" }, DIA[0][0], DIA[0][2]); }
    if (k === 3) { o.est.push(B[1]); o.res.push(B[2], B[3]); o.more.push(M[0], DIA[1][1], DIA[1][2]); o.ev.push("FD001 전형 엔진 · 설명용 예시(모델 예측) · 신경망은 FD001 기준 15-8-3-8-15 · 선 굵기는 실제 값 아님", DIA[1][0]); }
    if (k === 4) o.more.push(B[1], B[2]);
    if (k === 5) { o.res.push("FD001 RMSE [HGB, Ridge]: " + CHK3.map(function (b) { return b[0].replace(/\(겹 밖.*\)/, "") + " " + b[1].toFixed(2) + " / " + b[2].toFixed(2); }).join(" · ")); o.est.push(B[1], B[2], B[3]); o.ev.push(LX[5][0]); }
    o.ev.push({ h: "<p>출처: " + c.src + (k === 0 ? " · " + $(".dsrc").innerHTML.replace("g7", "g") : "") + "</p>" });
    panel(lInfo, "5-0" + (k + 1), o); pmDraw(5);
  }
  $("#learnPrev").addEventListener("click", function () { learnGo(learnIdx - 1); });
  $("#learnNext").addEventListener("click", function () { learnGo(learnIdx + 1); });
  $$("[data-lg]").forEach(function (b) { b.addEventListener("click", function () { learnGo(learnIdx + +b.dataset.lg); }); });
  // 03 단계의 두 장면(나무 쌓기 / 오차 비교)을 바로 고르는 버튼. 3D가 장면을 바꾸면(자동 넘김 포함) onBeat가 눌린 표시를 맞춘다
  var beatBtns = $$("[data-beat]");
  function beatShow(b) { beatBtns.forEach(function (x) { x.hidden = !has3D || learnIdx !== 2; x.setAttribute("aria-pressed", (x.dataset.beat === "1") === !!b); }); }
  beatBtns.forEach(function (x) { x.addEventListener("click", function () { if (playing) stop(); S3.setBeat(x.dataset.beat === "1"); }); });
  if (has3D) S3.onBeat = beatShow;
  enter[5] = function () { if (has3D) S3.setLearn(learnIdx, false, 700); };  // 장이 넘어온 뒤에 그 정거장 애니메이션을 다시 튼다
  function axes(g, x0, y0, x1, y1) { sv("line", { x1: x0, y1: y1, x2: x1, y2: y1, stroke: "#666" }, g); sv("line", { x1: x0, y1: y0, x2: x0, y2: y1, stroke: "#666" }, g); }
  // 그래프 좌표는 390×260, 화면에서 1.3배로 보인다 → 글자 11 이상이면 14px 이상
  function drawLearn(i, s) {
    // 화면에서 14px 이상이 되게: 그래프가 1.27배 이상 커지면 11, 작게 보이면(390px) 14
    var fz = lSvg.clientWidth >= 496 ? 11 : 14, F = { fill: "#666", "font-size": fz }, K = { fill: "#000", "font-size": fz };
    if (i === 0) {
      var v = [["학습(fit)", 567, "#ed1c2a"], ["확인용(val)", 142, "#333"], ["test", 707, "#333"]];
      axes(s, 40, 20, 370, 210);
      v.forEach(function (b, k) { var h = b[1] / 707 * 170, x = 70 + k * 105; sv("rect", { x: x, y: 210 - h, width: 60, height: h, fill: b[2] }, s); txt(s, x + 30, 204 - h, b[1] + "대", Object.assign({ "text-anchor": "middle" }, K)); txt(s, x + 30, 228, b[0], Object.assign({ "text-anchor": "middle" }, F)); });
      txt(s, 205, 248, "엔진 대수 (학습·확인용은 학습 데이터 709대를 나눔)", Object.assign({ "text-anchor": "middle" }, F));
      txt(s, 205, 156, "세 번 읽음", Object.assign({ "text-anchor": "middle" }, K)); txt(s, 300, 14, "정답 1번 열람(2026-12-09)", Object.assign({ "text-anchor": "middle", "font-weight": 700 }, K));
    } else if (i === 1) {
      axes(s, 50, 20, 370, 210);
      var X = function (c) { return 50 + c / 200 * 320; }, Y = function (r) { return 210 - r / 200 * 180; };
      sv("line", { x1: X(0), y1: Y(200), x2: X(200), y2: Y(0), stroke: "#000", "stroke-width": 2 }, s);
      sv("polyline", { points: [X(0), Y(125), X(75), Y(125), X(200), Y(0)].join(" "), fill: "none", stroke: "#ed1c2a", "stroke-width": 2, "stroke-dasharray": "6 4" }, s);
      [0, 125, 200].forEach(function (r) { txt(s, 44, Y(r) + 4, r, Object.assign({ "text-anchor": "end" }, F)); });
      [0, 100, 200].forEach(function (c) { txt(s, X(c), 226, c, Object.assign({ "text-anchor": "middle" }, F)); });
      txt(s, 210, 246, "운전 cycle (수명 200인 엔진 예)", Object.assign({ "text-anchor": "middle" }, F));
      sv("line", { x1: 210, y1: 30, x2: 230, y2: 30, stroke: "#000", "stroke-width": 2 }, s); txt(s, 236, 34, "실제 남은 수명", K);
      sv("line", { x1: 210, y1: 48, x2: 230, y2: 48, stroke: "#ed1c2a", "stroke-width": 2, "stroke-dasharray": "6 4" }, s); txt(s, 236, 52, "가르친 정답(125 상한)", K);
    } else if (i === 2) {
      txt(s, 10, 18, "FD001 모델이 많이 본 값 (permutation 몫)", Object.assign({ "font-weight": 700 }, K));
      K6.FD001.forEach(function (b, k) { var w = b[1] / .42 * 170; sv("rect", { x: 80, y: 28 + k * 22, width: w, height: 15, fill: k === 0 ? "#ed1c2a" : "#333" }, s); txt(s, 74, 40 + k * 22, b[0], Object.assign({ "text-anchor": "end" }, F)); txt(s, 86 + w, 40 + k * 22, b[1].toFixed(2), K); });
      txt(s, 10, 118, "오차(125 상한 RMSE): cycle만 vs 센서 추가", Object.assign({ "font-weight": 700 }, K));
      var bx = function (v) { return v / 40 * 150; };
      K2.forEach(function (r, k) {
        var x = 30 + k * 92, yb = 232;
        [[r[1], "#999"], [r[2], "#ed1c2a"]].forEach(function (v, j) { var h = bx(v[0]) * .6; sv("rect", { x: x + j * 30, y: yb - h, width: 26, height: h, fill: v[1] }, s); txt(s, x + j * 30 + 13, yb - h - 4, v[0].toFixed(2), Object.assign({ "text-anchor": "middle" }, K)); });
        txt(s, x + 28, yb + 16, r[0], Object.assign({ "text-anchor": "middle" }, F));
      });
      sv("rect", { x: 250, y: 108, width: 10, height: 10, fill: "#999" }, s); txt(s, 264, 118, "cycle만", K);
      sv("rect", { x: 310, y: 108, width: 10, height: 10, fill: "#ed1c2a" }, s); txt(s, 324, 118, "센서 추가", K);
    } else if (i === 3) {
      var P = DEG.FD001.points, thr = P[0][5], ymax = 2.4;
      axes(s, 50, 20, 370, 210);
      var X3 = function (p) { return 50 + p / 100 * 320; }, Y3 = function (v) { return 210 - Math.min(v, ymax) / ymax * 180; };
      sv("rect", { x: 50, y: 30, width: 320, height: Y3(thr) - 30, fill: "rgba(237,28,42,.15)" }, s);
      sv("polyline", { points: P.map(function (p) { return X3(p[0]) + "," + Y3(p[4]); }).join(" "), fill: "none", stroke: "#000", "stroke-width": 2 }, s);
      sv("line", { x1: 50, y1: Y3(thr), x2: 370, y2: Y3(thr), stroke: "#ed1c2a", "stroke-width": 2, "stroke-dasharray": "6 4" }, s);
      var fa = P.filter(function (p) { return p[6]; })[0];
      if (fa) { var ax = X3(fa[0]), ay = Y3(fa[4]); sv("path", { d: "M" + ax + "," + (ay - 14) + " l-6,10 h12z", fill: "#ed1c2a" }, s); txt(s, ax - 8, ay - 18, "경보 시작 " + fa[0] + "%", Object.assign({ "text-anchor": "end" }, K)); }
      txt(s, 56, 44, "임계값 " + thr.toFixed(3) + " (정상 30 cycle 오차 99퍼센타일)", K);
      [0, 50, 100].forEach(function (p) { txt(s, X3(p), 226, p + "%", Object.assign({ "text-anchor": "middle" }, F)); });
      txt(s, 210, 246, "FD001 전형 엔진 재구성 오차 · 설명용 예시(모델 예측)", Object.assign({ "text-anchor": "middle" }, F));
      txt(s, 44, Y3(0) + 4, "0", Object.assign({ "text-anchor": "end" }, F)); txt(s, 44, Y3(2) + 4, "2", Object.assign({ "text-anchor": "end" }, F));
    } else if (i === 4) {
      // 규칙 그림: 값은 설명용 예시(가상), 칸 = cycle 하나
      txt(s, 10, 18, "규칙 그림 — 칸 하나 = cycle 하나 (설명용 예시, 실제 값 아님)", K);
      sv("rect", { x: 20, y: 34, width: 110, height: 150, fill: "#f0f0f0" }, s); txt(s, 75, 200, "처음 30 cycle", Object.assign({ "text-anchor": "middle" }, F)); txt(s, 75, 214, "정상 범위 잡기", Object.assign({ "text-anchor": "middle" }, F));
      var cnt = IQR5, bw = 22, y0 = 184, run = 0;
      sv("line", { x1: 140, x2: 370, y1: y0 - 3 * 24, y2: y0 - 3 * 24, stroke: "#ed1c2a", "stroke-dasharray": "4 3" }, s); txt(s, 146, y0 - 3 * 24 - 6, "범위 밖 센서 3개", K);
      cnt.forEach(function (c, k) {
        run = c >= 3 ? run + 1 : 0; var x = 146 + k * bw;
        sv("rect", { x: x, y: y0 - c * 24, width: bw - 4, height: c * 24, fill: c >= 3 ? "#ed1c2a" : "#999" }, s);
        if (run === 3) { sv("path", { d: "M" + (x + 9) + "," + (y0 - c * 24 - 6) + " l-6,-10 h12z", fill: "#ed1c2a" }, s); txt(s, x + 9, y0 - c * 24 - 20, "경보", Object.assign({ "text-anchor": "middle", "font-weight": 700 }, K)); }
      });
      txt(s, 255, 200, "3 cycle 연속이면 경보", Object.assign({ "text-anchor": "middle" }, F)); txt(s, 255, 214, "(세로 = 범위 밖 센서 수)", Object.assign({ "text-anchor": "middle" }, F));
    } else {
      var st = CHK3;
      axes(s, 40, 20, 370, 210);
      st.forEach(function (b, k) {
        var x = 62 + k * 105;
        [[b[1], "#ed1c2a"], [b[2], "#333"]].forEach(function (v, j) { var h = v[0] / 20 * 170; sv("rect", { x: x + j * 34, y: 210 - h, width: 30, height: h, fill: v[1] }, s); txt(s, x + j * 34 + 15, 204 - h, v[0].toFixed(2), Object.assign({ "text-anchor": "middle" }, K)); });
        txt(s, x + 32, 228, b[0].replace(/\(겹 밖.*\)/, ""), Object.assign({ "text-anchor": "middle" }, F));
      });
      sv("rect", { x: 250, y: 22, width: 10, height: 10, fill: "#ed1c2a" }, s); txt(s, 264, 32, "HGB", K);
      sv("rect", { x: 310, y: 22, width: 10, height: 10, fill: "#333" }, s); txt(s, 324, 32, "Ridge", K);
      txt(s, 205, 248, "FD001 RMSE (cycle, 125 상한 기준)", Object.assign({ "text-anchor": "middle" }, F));
      txt(s, 44, 14, "학습 안 검증은 겹 밖 컷 예측을 모아 계산", F); txt(s, 44, 30, "(카드 3의 13.35는 겹 평균)", F);
    }
  }
  learnGo(0);

  // ---------- 06 남은 수명 예측: 전체 성능 분석 서랍(예전 6장 화면 그대로) ----------
  // 산점도 기본값 = 전체 707대(주 지표와 같은 집단). 짧은 관측 19대 ○·학습 범위 밖 80대 ◇는 속 빈 표시로 같이 그린다.
  var c6 = $("#cards6"), scat = $("#scatter"), scTabs = $("#scTabs"), scSel = "ALL";
  ["ALL"].concat(CARDS6.map(function (c) { return c.s; })).forEach(function (k) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.dataset.s = k;
    b.textContent = k === "ALL" ? "전체 707대" : k + " " + TEST[k].length + "대";
    b.addEventListener("click", function () { selScat(k); }); scTabs.appendChild(b);
  });
  CARDS6.forEach(function (c, i) {
    var b = document.createElement("button"); b.type = "button"; b.className = "c6"; b.setAttribute("role", "tab"); b.setAttribute("aria-selected", "false");
    b.innerHTML = '<div class="h"><b>' + c.s + '</b><span><em class="g6">[사실]</em><i>' + c.v + '</i></span></div><p class="vb">(기준 모델 대비)</p><div class="r"><strong>RMSE ' + c.rmse + '</strong><span class="tag">125 상한 기준</span></div>' +
      "<p>95% 구간 " + c.ci + "</p><p>상한 없이 " + c.unc + " · Ridge " + c.ridge + "</p><p>Dummy " + c.dummy + "</p><p>±20 안 " + c.hit + " (125 상한 기준)</p>";
    b.addEventListener("click", function () { selScat(c.s); }); c6.appendChild(b);
  });
  function selScat(k) {
    scSel = k;
    $$("button", scTabs).forEach(function (b) { b.setAttribute("aria-selected", b.dataset.s === k ? "true" : "false"); });
    $$(".c6", c6).forEach(function (b, i) { b.setAttribute("aria-selected", CARDS6[i].s === k ? "true" : "false"); });
    scat.style.opacity = 0; setTimeout(function () { drawScatter(k); scat.style.opacity = 1; }, reduce ? 0 : 150);
  }
  function selCard6(i) { selScat(i < 0 ? "ALL" : CARDS6[i].s); }
  function selP6(i) {
    $$("[data-p6]").forEach(function (b) { b.setAttribute("aria-selected", +b.dataset.p6 === i ? "true" : "false"); });
    $$(".p6").forEach(function (d) { d.classList.toggle("on", +d.dataset.p === i); });
    mo6();
  }
  $$("[data-p6]").forEach(function (b) { b.addEventListener("click", function () { selP6(+b.dataset.p6); }); });
  // 탭 판 글이 넘치면 "↓ 더 있음"(3~5장 층 목록과 같은 표시)
  function mo6() { var d = $(".p6.on"); if (d) $(".alarm6").classList.toggle("mor", d.scrollHeight - d.scrollTop - d.clientHeight > 4); }
  $(".alarm6").addEventListener("scroll", mo6, true); window.addEventListener("resize", mo6);
  function drawScatter(sub) {
    scat.innerHTML = "";
    var rows = sub === "ALL" ? [].concat.apply([], CARDS6.map(function (c) { return TEST[c.s]; })) : TEST[sub];
    var nS = rows.filter(function (r) { return r[4]; }).length, nO = rows.filter(function (r) { return r[5]; }).length;
    var xmax = Math.max(200, Math.ceil(Math.max.apply(null, rows.map(function (r) { return r[0]; })) / 50) * 50);
    var L = 60, Rr = scat.clientWidth - 260, Tp = 24, B = scat.clientHeight - 50, X = function (v) { return L + v / xmax * (Rr - L); }, Y = function (v) { return B - v / 140 * (B - Tp); };
    var A = { stroke: "rgba(255,255,255,.3)", "stroke-width": 1 };
    for (var y = 0; y <= 125; y += 25) { sv("line", Object.assign({ x1: L, x2: Rr, y1: Y(y), y2: Y(y) }, A, { stroke: "rgba(255,255,255,.12)" }), scat); txt(scat, L - 8, Y(y) + 5, y, { fill: "#999", "font-size": 14, "text-anchor": "end" }); }
    for (var x = 0; x <= xmax; x += 50) txt(scat, X(x), B + 20, x, { fill: "#999", "font-size": 14, "text-anchor": "middle" });
    sv("line", Object.assign({ x1: L, x2: Rr, y1: B, y2: B }, A), scat); sv("line", Object.assign({ x1: L, x2: L, y1: Tp, y2: B }, A), scat);
    sv("line", { x1: X(125), x2: X(125), y1: Tp, y2: B, stroke: "rgba(255,255,255,.3)", "stroke-dasharray": "4 4" }, scat);
    sv("line", { x1: X(0), y1: Y(0), x2: X(140), y2: Y(140), stroke: "#fff", "stroke-width": 1, "stroke-dasharray": "2 3" }, scat);
    sv("polyline", { points: [X(0), Y(0), X(125), Y(125), X(xmax), Y(125)].join(" "), fill: "none", stroke: "#fff", "stroke-width": 2 }, scat);
    rows.forEach(function (r) { sv("circle", { cx: X(r[0]), cy: Y(r[3]), r: 1.6, fill: "#999" }, scat); });
    rows.forEach(function (r) {
      var cx = X(r[0]), cy = Y(r[2]);
      if (r[4]) sv("circle", { cx: cx, cy: cy, r: 4, fill: "none", stroke: "#fff", "stroke-width": 1.5 }, scat);
      else if (r[5]) sv("path", { d: "M" + cx + "," + (cy - 5) + " l5,5 l-5,5 l-5,-5z", fill: "none", stroke: "#fff", "stroke-width": 1.5 }, scat);
      else if (r[0] > 125) sv("path", { d: "M" + cx + "," + (cy - 4.6) + " l4,7 h-8z", fill: "#ed1c2a" }, scat);
      else sv("circle", { cx: cx, cy: cy, r: 2.6, fill: "#ed1c2a" }, scat);
    });
    txt(scat, (L + Rr) / 2, B + 40, "실제 남은 수명 (상한 없음, cycle)", { fill: "#999", "font-size": 14, "text-anchor": "middle" });
    txt(scat, 14, (Tp + B) / 2, "예측 (cycle, 최대 125)", { fill: "#999", "font-size": 14, "text-anchor": "middle", transform: "rotate(-90 14 " + (Tp + B) / 2 + ")" });
    txt(scat, L, 14, (sub === "ALL" ? "전체" : sub) + " · " + rows.length + "대 (속 빈 표시 " + (nS + nO) + "대 포함)", { fill: "#ccc", "font-size": 14 });
    var lg = sv("g", { transform: "translate(" + (Rr + 24) + "," + (Tp + 8) + ")" }, scat);
    [["line", "정답(125 상한)"], ["dot", "정답(상한 없음)"], ["ridge", "Ridge 예측"], ["hgb", "HGB 예측, 정답 ≤ 125"], ["tri", "HGB 예측, 정답 > 125"], ["o", "○ 관측 32 cycle 이하 " + nS + "대"], ["d", "◇ 학습 범위 밖 " + nO + "대"]].forEach(function (e, k) {
      var yy = k * 18;
      if (e[0] === "line") sv("line", { x1: 0, x2: 20, y1: yy, y2: yy, stroke: "#fff", "stroke-width": 2 }, lg);
      if (e[0] === "dot") sv("line", { x1: 0, x2: 20, y1: yy, y2: yy, stroke: "#fff", "stroke-dasharray": "2 3" }, lg);
      if (e[0] === "ridge") sv("circle", { cx: 10, cy: yy, r: 2, fill: "#999" }, lg);
      if (e[0] === "hgb") sv("circle", { cx: 10, cy: yy, r: 3, fill: "#ed1c2a" }, lg);
      if (e[0] === "tri") sv("path", { d: "M10," + (yy - 4.6) + " l4,7 h-8z", fill: "#ed1c2a" }, lg);
      if (e[0] === "o") sv("circle", { cx: 10, cy: yy, r: 4, fill: "none", stroke: "#fff", "stroke-width": 1.5 }, lg);
      if (e[0] === "d") sv("path", { d: "M10," + (yy - 5) + " l5,5 l-5,5 l-5,-5z", fill: "none", stroke: "#fff", "stroke-width": 1.5 }, lg);
      txt(lg, 28, yy + 5, e[0] === "o" || e[0] === "d" ? e[1].slice(2) : e[1], { fill: "#fff", "font-size": 14 });
    });
    ["속 빈 표시도 주 성적(RMSE 13.34)에", "들어 있다. 이 집단만의 성적은", "해석하지 않는다. [해석 보류]"].forEach(function (t, k) { txt(lg, 0, 7 * 18 + 10 + k * 18, t, { fill: "#ccc", "font-size": 14 }); });
    scat.dataset.sub = sub; scat.dataset.shown = rows.length; scat.dataset.hollow = nS + nO;
  }
  selScat("ALL"); selP6(0);

  // ---------- 06 남은 수명 예측: test 엔진을 한 대씩 본다 (redesign6/02_설계안.md · 04_짧은문구.md) ----------
  // 엔진 값은 data6.js ENG6·META6(= eval/test_predictions.csv 저장 값), 묶음 성적은 content.js CARDS6에서만 읽는다. 여기서 새로 계산하는 값은 없다(±20 적중도 data6.js 열 그대로)
  var FDS = ["FD001", "FD002", "FD003", "FD004"], fd6 = "FD001", u6 = 0, seq6 = false, sum6 = false, dr6 = false, last6 = {}, swT = 0, once6 = {};
  var m6 = $("#m6"), p6n = $("#p6n"), rows6 = $("#rows6"), el6 = $("#el6"), tlS = $("#tlS"), C6 = {};
  COLS6.forEach(function (c, i) { C6[c] = i; });
  function card6(k) { return CARDS6.filter(function (c) { return c.s === k; })[0]; }
  function sgn(v, d) { return (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(d == null ? 1 : d); }
  function mk6(hit) { return '<svg viewBox="0 0 14 14" width="14" height="14" role="img" aria-label="' + (hit ? "±20 안" : "±20 밖") + '"><path d="' + (hit ? "M7 2a5 5 0 1 0 .01 0z" : "M3 3l8 8M11 3l-8 8") + '" fill="none" stroke="#fff" stroke-width="1.5"/></svg>'; }
  var SN6 = ["묶음 선택", "엔진 분석", "순서대로", "전체 비교"];
  SN6.forEach(function (n, i) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.dataset.s6 = i + 1; b.setAttribute("aria-label", "0" + (i + 1) + " " + n);
    b.innerHTML = "<b>0" + (i + 1) + "</b><span>" + n + '</span><i class="tip">0' + (i + 1) + " " + n + "</i>"; $("#step6").appendChild(b);
  });
  FDS.forEach(function (k) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.dataset.fd = k;
    b.innerHTML = "<b>" + k + "</b><span>test " + META6[k].n + "대</span>"; b.addEventListener("click", function () { setFd6(k); }); $("#fdSel6").appendChild(b);
  });
  $("#step6").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return; var n = +b.dataset.s6;
    if (n === 4) { drawer6(true); return; }
    drawer6(false);
    if (n === 1) { u6 = 0; sum6 = false; seq6 = false; draw6(); } else if (n === 2) { seq6 = false; selEng6(last6[fd6] || 1); } else { seq6 = true; selEng6(1); }
  });
  (function () {  // 문장 띠: 좁은 화면에서는 한 줄만 보이고 단추로 펼친다. 연결선 svg는 3~5장과 같은 자리
    var sm = document.createElement("button"); sm.type = "button"; sm.className = "sm"; sm.textContent = "+"; sm.setAttribute("aria-label", "문장 전체 보기");
    sm.addEventListener("click", function () { $("#st6").classList.toggle("all"); if (has3D) S3.resize(); draw6(); }); $("#st6").appendChild(sm);
    var cn = document.createElementNS(NS, "svg"); cn.setAttribute("class", "conn conn6"); cn.setAttribute("aria-hidden", "true"); m6.parentNode.appendChild(cn);
  })();
  function setFd6(k, keep) {
    var chg = k !== fd6; fd6 = k; if (!keep) { u6 = 0; sum6 = false; seq6 = false; }
    rows6.innerHTML = '<p class="rh6" role="presentation"><i>unit</i><b>예측</b><span>±20</span></p>' + ENG6[k].map(function (r) {
      return '<button type="button" role="option" data-u="' + r[0] + '" aria-selected="false"><i>' + String(r[0]).padStart(3, "0") + "</i><b>" + (r[C6.rul_pred] >= 125 ? "125+" : r[C6.rul_pred].toFixed(1)) + "</b>" + mk6(r[C6.hit20]) + "</button>";
    }).join("");
    if (has3D) S3.rulFd(k, chg && cur === 6);
    draw6();
  }
  rows6.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; seq6 = false; el6.classList.remove("open"); selEng6(+b.dataset.u); });
  $$("[data-e6]").forEach(function (b) { b.addEventListener("click", function () { step6(+b.dataset.e6); }); });
  $("#elO").addEventListener("click", function () { el6.classList.toggle("open"); $("#elO").setAttribute("aria-expanded", el6.classList.contains("open")); if (u6) rowSee(); });
  // ←/→: 고른 엔진이 없으면 처음(→)·끝(←)부터. 마지막 엔진에서 →면 묶음 요약(C)
  function step6(d) {
    var N = META6[fd6].n; seq6 = true;
    if (sum6) { if (d < 0) selEng6(N, -1); return; }
    if (!u6) { selEng6(d > 0 ? 1 : N, d); return; }
    if (u6 + d > N) { u6 = 0; sum6 = true; draw6(); if (has3D) S3.rulBack(true); return; }
    if (u6 + d >= 1) selEng6(u6 + d, d);
  }
  // 엔진 전환(B → B): 글자는 150ms에 사라지고 250ms에 바뀐 뒤 다시 나타난다. 3D는 scene.js rulSlide. 600ms 안에 다시 누르면 값만 바꾼다
  function selEng6(u, dir) {
    u = Math.max(1, Math.min(META6[fd6].n, Math.round(u) || 1));
    var now = performance.now(), anim = !reduce && cur === 6 && !dr6 && u6 && u !== u6 && now - swT > 600, was = sum6;
    if (dir == null) dir = u > u6 ? 1 : -1;
    u6 = u; last6[fd6] = u; sum6 = false; swT = now;
    if (was && has3D) S3.rulBack(false);
    if (!anim) { m6.classList.remove("sw6"); draw6(); return; }
    m6.classList.add("sw6"); if (has3D) S3.rulSlide(dir);
    draw6(true); setTimeout(function () { if (u6 === u) { draw6(); m6.classList.remove("sw6"); } }, 250);
  }
  function rowSee() { var r = $('[aria-selected="true"]', rows6); if (r) rows6.scrollTop = r.offsetTop - rows6.offsetTop - rows6.clientHeight / 2 + 16; }
  // listOnly = 전환 중: 목록·노드만 먼저 바꾸고 패널·타임라인·이름표는 250ms 뒤에
  function draw6(listOnly) {
    var N = META6[fd6].n, st = dr6 ? 4 : sum6 || (u6 && seq6) ? 3 : u6 ? 2 : 1;
    $$("button", $("#step6")).forEach(function (b) { b.setAttribute("aria-selected", +b.dataset.s6 === st ? "true" : "false"); });
    $$("button", $("#fdSel6")).forEach(function (b) { b.setAttribute("aria-selected", b.dataset.fd === fd6 ? "true" : "false"); });
    $("#elT").innerHTML = "<b>" + fd6 + "</b> 엔진"; $("#elC").textContent = (u6 || "–") + " / " + N; $("#elO").textContent = fd6 + " · " + (u6 || "–") + " / " + N + " ▾";
    $("#elB").style.width = ((sum6 ? N : u6) / N * 100) + "%"; el6.classList.toggle("seq", seq6);
    $$("button", rows6).forEach(function (b) { b.setAttribute("aria-selected", +b.dataset.u === u6 ? "true" : "false"); }); if (u6) rowSee();
    if (listOnly) return;
    var kl = K6[fd6].map(function (b) { return b[0] === "cycle" ? "cycle" : "센서 " + b[0].replace("sensor_", "") + (/_(11|4)$/.test(b[0]) ? "" : "(계산값, 자리 없음)"); });
    $("#k6line").textContent = "이 묶음 모델이 많이 본 입력: " + kl.join(" · ");
    $("#fl6").textContent = fd6 + " 공통 모형 · " + SUBDESC[fd6].split(" · ").slice(1).join(" · ");
    $("#un6").hidden = !u6; $("#un6").textContent = "unit " + u6;
    if (u6) { engPanel(); drawTl(); } else { sumPanel(); tlS.innerHTML = ""; $("#tlT").textContent = "엔진을 고르면 그 엔진의 기록과 예측이 그려진다"; }
    fit6(); conn6();
  }
  function ly6(L) {  // L = [[키, 이름, 줄 배열, 개수]] → 층 이름 줄 + 층 목록(3~5장 패널과 같은 틀, lyGo·lyUpd를 같이 쓴다)
    return '<div class="lyt">' + L.map(function (k) { return '<button type="button" data-ly="' + k[0] + '">' + k[1] + (k[3] ? " " + k[3] : "") + "</button>"; }).join("") + '<button type="button" class="to7" data-go7="1">값을 바꿔 보려면 → 7장</button></div>' +
      '<div class="lyw"><div class="lys" tabindex="0">' + L.map(function (k) { return '<section class="ly ' + k[0] + '">' + k[2].map(function (t) { return "<p>" + gtag(t, "g") + "</p>"; }).join("") + "</section>"; }).join("") + '</div><p class="mo">↓ 더 있음</p></div>';
  }
  function engPanel() {
    var r = ENG6[fd6][u6 - 1], M = META6[fd6], c = card6(fd6), p = r[C6.rul_pred], t = r[C6.rul_true], e = r[C6.err], ae = r[C6.ae_first_alarm_cycle], ba = r[C6.base_first_alarm_cycle], sh = r[C6.short_obs], oor = r[C6.out_of_range], obs = r[C6.obs_len], cap = p >= 125, over = t > 125, a = Math.abs(e).toFixed(1);
    var ttl = (cap ? "125 cycle 이상 남았다고 예측" : over ? "실제 " + t + " cycle보다 짧게 예측" : a === "0.0" ? "실제와 거의 같게 예측" : "실제보다 " + a + " cycle " + (e < 0 ? "짧게" : "길게") + " 예측") +
      (!over && e > 0 && a !== "0.0" ? '<span class="lt">(정비가 늦어지는 쪽)</span>' : "");  // 꼬리: 실제 125 이하이고 길게 예측한 엔진(반올림 0.0은 뺀다)
    function hb(hit, pre, post) { return '<span class="hb' + (hit ? "" : " no") + '">' + pre + mk6(hit) + post + "</span>"; }
    var badge = over ? hb(r[C6.hit20], "125 상한 기준 ", "") + hb(r[C6.hit20_uncapped], "상한 없이 ", "") : hb(r[C6.hit20], "", r[C6.hit20] ? " ±20 안" : " ±20 밖");
    function chip(hot, t) { return '<span class="' + (hot ? "hot" : "") + '">' + t + "</span>"; }
    // AE 경보가 없는 엔진: 마지막 기록이 임계값을 넘었으면 그 사실을 먼저, FD002~004는 "이 묶음 AE 미달"을 같이 적는다(둘 다 눈여겨볼 쪽 = 흰 테두리)
    var thr = DEG[fd6].points[0][5], aeOv = !sh && ae == null && r[C6.last_recon_error] > thr, aeLow = !sh && ae == null && fd6 !== "FD001";
    var chipsH = (sh ? chip(0, "AE 경보 불가 · 기록 짧음") + chip(0, "단순 규칙 경보 불가 · 기록 짧음") : (ae != null ? chip(1, "AE 첫 경보 " + ae + " cycle") : (aeOv ? chip(1, "AE 마지막 기록 임계값 넘음 · 3연속 아님") : "") + (aeLow ? chip(1, "AE 경보 없음 · 이 묶음 AE 미달") : aeOv ? "" : chip(0, "AE 경보 없음"))) + chip(ba != null, ba != null ? "단순 규칙 첫 경보 " + ba + " cycle" : "단순 규칙 경보 없음")) +
      chip(p <= 30, p <= 30 ? "예측 30 이하" : "예측 30 초과") + chip(sh, (sh ? "짧은 관측 " : "관측 ") + obs + " cycle") + chip(oor, oor ? "학습 범위 밖 " + r[C6.n_oor_rows] + "줄" : "학습 범위 안");
    var ev = [];
    if (sh || oor) ev.push("이 집단만의 성적은 해석하지 않는다. [해석 보류]");
    ev.push("기록 " + obs + " cycle까지 보고 예측했다. [사실]", "마지막 재구성 오차 " + r[C6.last_recon_error].toFixed(3) + " · 임계값 " + thr.toFixed(3) + " [사실]", "재구성 오차 = AE가 다시 그린 값과 실제 값의 차이 [사실]",
      "임계값을 넘은 상태가 3 cycle 이어져야 경보다. 한 번 넘은 것은 경보가 아니다. [사실]");
    if (!sh) ev.push("임계값 넘음 표시는 마지막 기록 하나만 본 것이다. [사실]");
    ev.push("AE 첫 경보 " + (ae != null ? ae + " cycle" : "없음") + " · 단순 규칙 첫 경보 " + (ba != null ? ba + " cycle" : "없음") + " [사실]");
    if (oor) ev.push("학습 범위 밖 줄 " + r[C6.n_oor_rows] + "개 [사실]", "학습 범위 밖 = 학습 엔진에서 보지 못한 범위의 기록 줄 [사실]");
    if (fd6 === "FD001") ev.push("FD001 AE 판정(통과)은 시드 3개 평균으로 냈다. [사실]", "확인용 엔진에서 화면 모델(시드 42)만 보면 리드타임 26.5로 기준 31.0에 못 미친다. [사실]", "리드타임 = 경보가 울린 시점의 남은 수명(cycle) [사실]");
    if (fd6 !== "FD001") ev.push("확인용 엔진에서 AE는 FD002~004가 합격선에 못 미쳤다. [사실]", "test 전체에서 실제 남은 수명 10 이하인데 AE가 안 울린 엔진이 15/49였다. [해석 보류]");
    if (p <= 30) ev.push("예측 30 이하면 앞당겨 점검하는 것은 후보일 뿐, 폭은 정하지 않았다. [해석 보류]");
    var first = !once6.u; once6.u = 1;
    p6n.dataset.k = fd6 + "/" + u6;
    p6n.innerHTML = gb('<div class="ph"><span class="nb"><b>0' + (seq6 ? 3 : 2) + "</b> " + SN6[seq6 ? 2 : 1] + '</span><p class="eng">' + fd6 + " · unit " + u6 + '</p><span class="cn">' + u6 + " / " + M.n + "</span></div>" +
      '<div class="sm6"><b>' + (cap ? "125 cycle 이상 남음(예측)" : p.toFixed(1) + " cycle 남음(예측)") + '</b><span class="hw">' + badge + "</span></div>" +
      '<div class="pb6">' + (first ?'<p class="x">unit = 묶음 안 엔진 번호</p>' : "") + "<h3>" + ttl + '</h3><div class="big6"><strong>' + (cap ? "125" : p.toFixed(1)) + "</strong><span>" + (cap ? "cycle 이상 남음(예측)" : "cycle 남음(예측)") + '</span><div class="hw">' + badge + "</div></div>" +
      '<p class="v">실제 <b>' + t + "</b> cycle · " + (over ? "125로 채점, " : "") + "오차 <b>" + sgn(e) + "</b> (125 상한 기준)" + '</p><p class="x">' + gtag("오차 = 예측 − 실제. +면 실제보다 길게 본 것이다. [사실]", "g") + "</p>" +
      '<p class="v">같은 엔진: Ridge <b>' + r[C6.rul_pred_ridge].toFixed(1) + '</b><span class="xi">Ridge = 단순 선형 모델</span></p>' +
      '<p class="c6h">이 엔진에 저장된 사실 ' + (chipsH.split("<span").length - 1) + '가지</p><div class="ch6">' + chipsH + "</div></div>" +
      ly6([["ev", "근거", ev, oor ? 4 : 3], ["ex", "풀이", ["판정이 아니라 저장된 값을 그대로 옮겼다. [사실]", "AE = 경보 모델. 정상 패턴에서 벗어난 정도를 본다. [사실]", "단순 규칙 = 정상 범위 밖 센서 3개 이상이 3 cycle 이어지면 경보 [사실]", "Dummy " + M.rul_pred_dummy.toFixed(1) + " = 이 묶음 학습 엔진 정답 평균(모든 엔진 같은 값) [사실]"], 4], ["sc", "묶음 성적", [fd6 + " 오차(RMSE) " + c.rmse + " · 95% 구간 " + c.ci + " [사실]", "RMSE = 큰 오차에 무게를 더 준 평균 오차 크기(cycle) [사실]"]],
        ["sr", "출처", ["모델 hgb(시드 " + M.seed + ") · eval/test_predictions.csv · eval/test_conditions.json", "±20 적중(125 상한 기준)은 test를 열기 전에 정한 지표다(README T7). [사실]", "상한 없이 센 적중 [추정]"]]]));
  }
  // 묶음 요약(A·C): 값은 CARDS6 그대로. 막대 3개(HGB만 빨강)와 Dummy 0.7배 점선
  function sumPanel() {
    var c = card6(fd6), N = META6[fd6].n, hit = c.hit.split("/")[0], dm = /^([\d.]+) \(0\.7배 ([\d.]+)\)$/.exec(c.dummy), mx = +dm[1], W = 376, L = 58, R = W - 52;
    var X = function (v) { return L + v / mx * (R - L); }, bars = [["HGB", c.rmse, "#ed1c2a", "#ed1c2a"], ["Ridge", c.ridge, "#999", "#999"], ["Dummy", dm[1], "none", "#999"]], g = "";
    bars.forEach(function (b, i) {
      var y = 16 + i * 19;
      g += '<text x="' + (L - 8) + '" y="' + (y + 12) + '" text-anchor="end" fill="#ccc" font-size="14">' + b[0] + '</text><rect x="' + L + '" y="' + (y + 1) + '" width="' + (X(+b[1]) - L).toFixed(1) + '" height="14" fill="' + b[2] + '" stroke="' + b[3] + '"/><text x="' + (X(+b[1]) + 6).toFixed(1) + '" y="' + (y + 13) + '" fill="#fff" font-size="14" font-weight="' + (i ? 500 : 700) + '">' + b[1] + "</text>";
    });
    g += '<line x1="' + X(+dm[2]).toFixed(1) + '" x2="' + X(+dm[2]).toFixed(1) + '" y1="14" y2="70" stroke="#ccc" stroke-dasharray="4 4"/><text x="' + (X(+dm[2]) + 4).toFixed(1) + '" y="11" fill="#ccc" font-size="14" text-anchor="middle">Dummy 0.7배 ' + dm[2] + "</text>";
    var nx = FDS[FDS.indexOf(fd6) + 1];
    p6n.dataset.k = fd6 + (sum6 ? "/c" : "/a");
    p6n.innerHTML = gb('<div class="ph"><span class="nb"><b>0' + (sum6 ? 3 : 1) + "</b> " + SN6[sum6 ? 2 : 0] + '</span><p class="eng">' + (sum6 ? fd6 + " 요약" : fd6 + " · test " + N + "대") + "</p></div>" +
      '<div class="sm6"><b>' + N + "대 중 " + hit + "대가 ±20 안</b></div>" +
      '<div class="pb6">' + (sum6 ?'<p class="x">본 엔진 수와 상관없이 ' + N + "대 전체 성적</p>" : "") + "<h3>" + N + "대 중 " + hit + "대가 ±20 안</h3>" +
      '<div class="big6 sb6"><strong>' + c.rmse + '</strong><div><span>RMSE (cycle)</span><p><span class="tag">125 상한 기준</span><em class="g">[사실]</em></p></div></div>' +
      '<svg class="bar6" viewBox="0 0 376 72" role="img" aria-label="' + fd6 + " RMSE: HGB " + c.rmse + ", Ridge " + c.ridge + ", Dummy " + dm[1] + '">' + g + "</svg>" +
      '<p class="v">95% 구간 <b>' + c.ci + "</b> · 상한 없이 <b>" + c.unc + "</b> · 판정 " + c.v + '<span class="nw">(기준 모델 대비)</span> <em class="g">[사실]</em></p>' +
      '<p class="v">NASA score HGB <b>' + c.nasa + "</b> · Ridge <b>" + c.nasaR + '</b> (낮을수록 좋음) <em class="g">[사실]</em></p></div>' +
      ly6([["ev", "풀이", ["±20 안 = 예측이 실제와 20 cycle 이내로 맞음 [사실]", "통과 = Dummy의 0.7배 이하이면서 Ridge보다 낮음. 현장 허용 오차와는 별개다. [사실]", "NASA score = 엔진마다 오차 벌점을 더한 값. 늦게 틀리면 벌점이 더 크다. [사실]", "엔진 수가 묶음마다 달라, 다른 묶음 점수와는 견주지 않는다. [사실]", SUBDESC[fd6] + " · HPC = 고압 압축기", "묶음(FD001~004) = 운전 조건 수와 열화 종류가 다른 데이터 4개 [사실]", "test = 학습에 쓰지 않은 채점용 엔진이다. [사실]", "원 논문은 비행 한 번마다 측정 한 줄을 남긴다고 적었다. [사실]", "이 한 줄이 1 cycle이다. 원 논문 기준으로 남은 수명은 남은 비행 횟수다. [사실]", "엔진별 형상·손상 데이터는 없다. [사실]"], 10], ["sr", "출처", ["eval/eval_rul.csv · eval/review_hit.csv"]]]) +
      (sum6 ? '<div class="ac6">' + (nx ? '<button type="button" class="btn" data-fd="' + nx + '">다음 묶음 ' + nx + " →</button>" : "") + '<button type="button" class="btn" data-dw="1">전체 비교 열기</button></div>' : ""));
  }
  p6n.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    if (b.dataset.ly) lyGo(p6n, b.dataset.ly); else if (b.dataset.go7) go(7); else if (b.dataset.fd) setFd6(b.dataset.fd); else if (b.dataset.dw) drawer6(true);
  });
  p6n.addEventListener("scroll", function () { lyUpd(p6n); }, true);
  // 층 목록 자리가 48px보다 작거나 좁은 화면이면 접어 두고, 층 이름을 누르면 값 자리에 연다(3~5장 pfit과 같은 규칙)
  function fit6() { p6n.classList.remove("fold", "lopen"); var lyw = $(".lyw", p6n); if (!lyw) return; if (innerWidth <= 1100 || (u6 && innerHeight <= 820) || lyw.clientHeight < 48) p6n.classList.add("fold");  /* r3: 풀이를 층으로 옮겨 남은 자리는 채우지 않는다(낮은 화면의 엔진 패널은 접어 둔다) */ lyUpd(p6n); }
  // 타임라인: 관측(0~obs) → 지금 → 예측 점(이 그림의 빨강 하나) · 실제 고장 · ±20 띠(채점 정답 기준) · 125 상한 · 첫 경보. 라벨은 빈 자리를 찾아 놓는다
  function drawTl() {
    var r = ENG6[fd6][u6 - 1], obs = r[C6.obs_len], p = r[C6.rul_pred], t = r[C6.rul_true], tc = r[C6.rul_true_capped], cap = p >= 125, over = t > 125, ae = r[C6.ae_first_alarm_cycle], ba = r[C6.base_first_alarm_cycle];
    $("#tlT").textContent = obs + " cycle까지 보고, 그 뒤를 예측했다";
    tlS.innerHTML = ""; var W = tlS.clientWidth, H = tlS.clientHeight, L = 16, R = W - 76, y = Math.round(H * .35), xmax = Math.ceil((obs + Math.max(t, tc, p) + 20) / 50) * 50, X = function (v) { return L + v / xmax * (R - L); };
    var F = { fill: "#ccc", "font-size": 14 }, rowsU = { a: [], b: [], c: [] }, YR = { a: y - 16, b: y + 40, c: y + 56 };  // 축 바로 아래 줄(y + 24)은 눈금 이름 자리
    function tw(s, f) { return (s.replace(/[ -~·±−]/g, "").length * 14 + s.replace(/[^ -~·±−]/g, "").length * 8.5) * (f || 14) / 14 + 6; }
    // 라벨 놓기: 원하는 줄·정렬 순서로 빈 자리를 찾는다. tries = [[줄, "s"|"e"|"m"]]
    function put(s, x, tries, a) {
      var el = txt(tlS, 0, 0, s, Object.assign({}, F, a || {})), w = (el.getComputedTextLength() || tw(s, a && a["font-size"])) + 6, best = null; // 실제 글자 폭으로 잰다(안 그려진 상태면 어림값)
      function hit(r, x0) { return rowsU[r].some(function (u) { return x0 < u[1] + 6 && x0 + w > u[0] - 6; }); }
      var ok = tries.some(function (q) { var x0 = q[1] === "s" ? x + 6 : q[1] === "e" ? x - 6 - w : x - w / 2; x0 = Math.max(0, Math.min(W - w, x0)); if (!best) best = [q[0], x0]; if (!hit(q[0], x0)) { best = [q[0], x0]; return true; } });
      // 자리가 다 찼으면 같은 줄에서 표시에 가장 가까운 빈 곳으로 민다
      if (!ok) tries.some(function (q) { for (var d = 4; d < W; d += 4) for (var sg = -1; sg <= 1; sg += 2) { var x0 = x - w / 2 + sg * d; if (x0 >= 0 && x0 <= W - w && !hit(q[0], x0)) { best = [q[0], x0]; return true; } } });
      rowsU[best[0]].push([best[1], best[1] + w]); el.setAttribute("x", best[1]); el.setAttribute("y", YR[best[0]]); return el;
    }
    sv("line", { x1: L, x2: R, y1: y, y2: y, stroke: "rgba(255,255,255,.3)" }, tlS);
    for (var v = 0; v <= xmax; v += 50) sv("line", { x1: X(v), x2: X(v), y1: y - 3, y2: y + 3, stroke: "#999" }, tlS);
    txt(tlS, L - 4, y + 5, "0", { fill: "#999", "font-size": 14, "text-anchor": "end" }); txt(tlS, R + 6, y + 5, xmax + " cycle", { fill: "#999", "font-size": 14 });
    for (var stp = 50; X(stp) - L < 40;) stp *= 2;  // 눈금 이름 50·100·…: 40px보다 촘촘하면 한 칸씩 건너뛴다
    for (v = stp; v < xmax; v += stp) txt(tlS, X(v), y + 24, v, { fill: "#999", "font-size": 14, "text-anchor": "middle" });
    sv("rect", { x: X(obs + tc - 20), y: y - 12, width: X(40) - L, height: 24, fill: "rgba(255,255,255,.12)" }, tlS);
    sv("line", { x1: L, x2: X(obs), y1: y, y2: y, stroke: "#fff", "stroke-width": 2 }, tlS);
    sv("line", { x1: X(obs), x2: X(obs), y1: y - 12, y2: y + 12, stroke: "#fff", "stroke-width": 2 }, tlS);
    sv("line", { x1: X(obs + t), x2: X(obs + t), y1: y - 12, y2: y + 12, stroke: "#fff" }, tlS);
    if (over) sv("line", { x1: X(obs + 125), x2: X(obs + 125), y1: y - 12, y2: y + 12, stroke: "#999", "stroke-dasharray": "4 4" }, tlS);
    [[ae, "AE 첫 경보 "], [ba, "단순 규칙 첫 경보 "]].forEach(function (a) { if (a[0] != null) sv("path", { d: "M" + X(a[0]) + "," + (y + 3) + "l4,7h-8z", fill: "#ccc" }, tlS); });
    if (cap) sv("path", { d: "M" + (X(obs + p) - 10) + "," + y + "h14m-5,-5l5,5l-5,5", fill: "none", stroke: "#ed1c2a", "stroke-width": 2.5 }, tlS);
    else sv("circle", { cx: X(obs + p), cy: y, r: 5, fill: "#ed1c2a" }, tlS);
    put("지금", X(obs), [["a", "e"], ["a", "s"]]);
    put("예측 " + (cap ? "125 이상" : p.toFixed(1)), X(obs + p), [["a", "m"], ["a", "s"], ["a", "e"]], { fill: "#fff", "font-weight": 700, "font-size": 16 });
    put("관측 " + obs + " cycle", X(obs), [["b", "e"], ["b", "s"]]);
    put("실제 고장 +" + t, X(obs + t), [["b", "s"], ["b", "e"], ["c", "s"], ["c", "e"]]);
    // 경보 이름은 한 덩어리로 적는다(둘을 따로 두면 세 줄에 다 못 놓는 엔진이 있다). 가장 긴 글이라 짧은 풀이 글(±20·125 상한)보다 먼저 놓는다
    var al = [[ae, "AE 첫 경보 "], [ba, "단순 규칙 첫 경보 "]].filter(function (a) { return a[0] != null; });
    if (al.length) put(al.map(function (a) { return a[1] + a[0]; }).join(" · "), X(Math.min.apply(null, al.map(function (a) { return a[0]; }))), [["c", "e"], ["c", "s"], ["b", "e"], ["b", "s"], ["a", "e"], ["a", "s"]]);
    put("±20 안이면 맞힘", X(obs + tc), [["c", "m"], ["c", "s"], ["c", "e"], ["b", "s"], ["b", "e"], ["a", "s"], ["a", "e"]], { fill: "#999" });
    if (over) put("125 상한", X(obs + 125), [["a", "s"], ["a", "e"], ["c", "e"], ["c", "s"], ["b", "s"], ["b", "e"]], { fill: "#999" });
    tlS.dataset.k = fd6 + "/" + u6;
  }
  // 3D 상자 → 패널 머리 배지 연결선(1px #ccc, 양 끝 점 8px. 6장은 빨강 점을 쓰지 않는다). 드래그 중·서랍이 열렸을 때는 숨긴다
  function conn6() {
    var cn = $(".conn6"), b = $("#b3d"); if (!cn) return; var g = $("#g6"), ox = m6.offsetLeft + g.offsetLeft, oy = m6.offsetTop + g.offsetTop;
    var x0 = ox + b.offsetLeft + b.offsetWidth - 10, y0 = oy + p6n.offsetTop + 25, x1 = ox + p6n.offsetLeft;
    cn.innerHTML = '<path d="M' + x0 + "," + y0 + "H" + x1 + '" fill="none" stroke="#ccc"/><circle cx="' + x0 + '" cy="' + y0 + '" r="4" fill="#ccc"/><circle cx="' + x1 + '" cy="' + y0 + '" r="4" fill="#ccc"/>';
    cn.classList.toggle("on", has3D && !dr6);
  }
  $("#b3d").addEventListener("pointerdown", function () { $(".conn6").classList.remove("on"); });
  window.addEventListener("pointerup", function () { if (cur === 6) conn6(); });
  // 서랍(D): 예전 6장 화면. 열리면 3D 렌더를 멈춘다
  function drawer6(on) {
    if (dr6 === on) return; dr6 = on; m6.classList.toggle("d", on); $("#dw6").setAttribute("aria-hidden", !on); $("#hd6").setAttribute("aria-expanded", on);
    $("#hd6").firstChild.textContent = "전체 성능 분석 " + (on ? "▼" : "▲"); el6.classList.remove("open");
    if (has3D) S3.rulHold(on); if (cur === 6) $("#hd").classList.toggle("on", on);
    if (on) { drawScatter(scSel); mo6(); } draw6();
  }
  $("#hd6").addEventListener("click", function () { drawer6(!dr6); });
  $("#dwX").addEventListener("click", function () { drawer6(false); });
  setFd6("FD001");
  if (!has3D) drawer6(true);  // 3D를 못 띄우면 서랍을 연 채로 시작한다(목록·패널은 그대로 동작)
  enter[6] = function () { draw6(); if (has3D) { S3.rulFd(fd6); if (sum6) S3.rulBack(true); } };

  // ---------- 07 직접 해보기 ----------
  // 진행도 슬라이더 하나. 값은 sim/web/degradation_table.json(예측·경보)과 eval/html_sensor_progress.csv(센서 11·4)의 같은 진행도 행 그대로.
  var sub = "FD001", p = 0;
  var pS = $("#pSlider"), tabs7 = $("#subTabs");
  ["FD001", "FD002", "FD003", "FD004"].forEach(function (k) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.textContent = k; b.setAttribute("aria-selected", "false");
    b.addEventListener("click", function () { if (playing) stop(); setSub(k); }); tabs7.appendChild(b);
  });
  function setSub(k) { sub = k; $$("button", tabs7).forEach(function (b) { b.setAttribute("aria-selected", b.textContent === k ? "true" : "false"); }); drawA(); drawB(); render7(); }
  function setP(v) { p = Math.max(0, Math.min(100, Math.round(v))); pS.value = p; render7(); }
  pS.addEventListener("input", function () { p = +pS.value; render7(); });
  pS.addEventListener("keydown", function (e) { e.stopPropagation(); });
  pS.addEventListener("change", function () { $("#live7").textContent = $("#res7").innerText.replace(/\s+/g, " ").slice(0, 200); });
  function fmtPred(v) { return v >= 125 ? "125 이상" : v.toFixed(1); }
  function fmtZ(v) { return (v < 0 ? "−" : "") + Math.abs(v).toFixed(2); }
  function state7() { var q = DEG[sub].points[p]; return { cyc: q[1], typ: q[2], pred: q[3], err: q[4], thr: q[5], alarm: q[6], oor: q[7] }; }
  function render7() {
    var st = state7(), D = DEG[sub], rng = D.train_cycle_range, sn = SENS[sub][p];
    pS.style.setProperty("--fill", p + "%");
    $("#pVal").textContent = p + "%"; $("#pCyc").textContent = " · cycle " + st.cyc;
    pS.setAttribute("aria-valuetext", "열화 진행도 " + p + "%, cycle " + st.cyc);
    $("#subDesc").textContent = SUBDESC[sub] + " · 전형 수명 " + D.life_median + " cycle";
    $("#rS11").textContent = sn[1].toFixed(2) + " psia · z " + fmtZ(sn[3]);
    $("#rS4").textContent = sn[2].toFixed(2) + " °R · z " + fmtZ(sn[4]);
    $("#barNote").innerHTML = "화면에 보이는 예측과 전형 수명의 차이(예: " + sub + " 진행도 70%에서 " + B1_70[sub] + " cycle)는 test 성적이 아니다. test에서 잰 치우침은 6장 숫자를 본다. <em class=\"g7\">[사실]</em>";
    var oor = st.oor === true, nul = st.pred === null;
    $("#rPred").textContent = oor || nul ? "—" : fmtPred(st.pred);
    $("#rUnit").style.display = oor || nul || st.pred >= 125 ? "none" : "";
    $("#rTyp").textContent = oor ? "" : "(전형 수명 기준 " + st.typ + ")";
    $("#rOor").textContent = oor ? "(학습 범위 밖)" : "";
    $("#rErr").textContent = oor || nul ? "— / —" : st.err.toFixed(3) + " / " + st.thr.toFixed(3);
    var over = !oor && !nul && st.err > st.thr;
    $("#rOver").textContent = over ? "임계값 초과" : "";
    var s = $("#rState");
    if (oor || nul) { s.className = "state"; s.textContent = "계산 안 함"; }
    else if (st.alarm) { s.className = "state alarm"; s.textContent = "경보"; }
    else if (over) { s.className = "state warn"; s.textContent = "주의 · 임계값 초과, 3 cycle 연속 전"; }
    else { s.className = "state"; s.textContent = "정상"; }
    $("#r4").classList.toggle("oor", oor);
    $("#rRange").textContent = oor ? "학습 범위 밖 — 계산하지 않음 (cycle " + st.cyc + " > 학습 최대 " + rng[1] + ")" : "범위 안 (cycle " + rng[0] + "~" + rng[1] + " · 센서 조건별 min~max)";
    moveA(); moveB();
  }
  // 그래프 A·B
  var gA = $("#gA"), gB = $("#gB"), AX = {}, BX = {};
  function boxes() { AX = { L: 60, R: gA.clientWidth - 30, T: 16, B: gA.clientHeight - 50 }; BX = { L: 60, R: gB.clientWidth - 30, T: 14, B: gB.clientHeight - 50 }; }
  function axA(min, max, step, fmt, title, box, svg) {
    var X = function (v) { return box.L + (v - min) / (max - min) * (box.R - box.L); };
    for (var v = min; v <= max; v += step) txt(svg, X(v), box.B + 20, fmt(v), { fill: "#999", "font-size": 14, "text-anchor": "middle" });
    txt(svg, (box.L + box.R) / 2, box.B + 40, title, { fill: "#ccc", "font-size": 14, "text-anchor": "middle" });
    return X;
  }
  var curA = {};
  function drawA() {
    boxes();
    gA.innerHTML = ""; var D = DEG[sub], Y = function (v) { return AX.B - v / 200 * (AX.B - AX.T); };
    [0, 50, 100, 150, 200].forEach(function (v) { sv("line", { x1: AX.L, x2: AX.R, y1: Y(v), y2: Y(v), stroke: "rgba(255,255,255,.1)" }, gA); txt(gA, AX.L - 8, Y(v) + 5, v, { fill: "#999", "font-size": 14, "text-anchor": "end" }); });
    sv("line", { x1: AX.L, x2: AX.R, y1: Y(125), y2: Y(125), stroke: "rgba(255,255,255,.3)", "stroke-dasharray": "4 4" }, gA);
    txt(gA, AX.R, Y(125) - 6, "125 상한", { fill: "#ccc", "font-size": 14, "text-anchor": "end" });
    var X = axA(0, 100, 25, function (v) { return v + "%"; }, "열화 진행도 (%)", AX, gA);
    sv("polyline", { points: D.points.map(function (q) { return X(q[0]) + "," + Y(q[2]); }).join(" "), fill: "none", stroke: "#fff", "stroke-width": 2 }, gA);
    sv("polyline", { points: D.points.map(function (q) { return X(q[0]) + "," + Y(q[3]); }).join(" "), fill: "none", stroke: "#ff6f37", "stroke-width": 2, "stroke-dasharray": "6 4" }, gA);
    curA = { X: X, Y: Y, line: sv("line", { y1: AX.T, y2: AX.B, stroke: "#ed1c2a", "stroke-width": 1 }, gA), dw: sv("circle", { r: 4, fill: "#fff" }, gA), do: sv("circle", { r: 4, fill: "#ff6f37" }, gA) };
    moveA();
  }
  function moveA() {
    if (!curA.line) return; var st = state7(), x = curA.X(p);
    curA.line.setAttribute("x1", x); curA.line.setAttribute("x2", x);
    var showO = st.pred !== null && !st.oor; curA.do.style.display = showO ? "" : "none";
    curA.dw.setAttribute("cx", x); curA.dw.setAttribute("cy", curA.Y(st.typ));
    if (showO) { curA.do.setAttribute("cx", x); curA.do.setAttribute("cy", curA.Y(st.pred)); }
  }
  var curB = {};
  function drawB() {
    boxes();
    gB.innerHTML = ""; var P = DEG[sub].points, thr = P[0][5], ymax = Math.max(P[100][4], thr * 1.5);
    var Y = function (v) { return BX.B - v / ymax * (BX.B - BX.T); };
    var X = axA(0, 100, 25, function (v) { return v + "%"; }, "열화 진행도 (%)", BX, gB);
    sv("rect", { x: BX.L, y: BX.T, width: BX.R - BX.L, height: Y(thr) - BX.T, fill: "rgba(237,28,42,.15)" }, gB);
    sv("line", { x1: BX.L, x2: BX.R, y1: BX.B, y2: BX.B, stroke: "rgba(255,255,255,.3)" }, gB);
    [0, ymax / 2, ymax].forEach(function (v) { txt(gB, BX.L - 8, Y(v) + 5, v.toFixed(1), { fill: "#999", "font-size": 14, "text-anchor": "end" }); });
    sv("polyline", { points: P.map(function (q) { return X(q[0]) + "," + Y(q[4]); }).join(" "), fill: "none", stroke: "#ccc", "stroke-width": 2 }, gB);
    sv("line", { x1: BX.L, x2: BX.R, y1: Y(thr), y2: Y(thr), stroke: "#ed1c2a", "stroke-dasharray": "4 4" }, gB);
    txt(gB, BX.L + 6, Y(thr) + 18, "임계값 " + thr.toFixed(3), { fill: "#fff", "font-size": 14 });
    var fa = P.filter(function (q) { return q[6]; })[0];
    if (fa) { var ax = X(fa[0]), ay = Y(fa[4]); sv("path", { d: "M" + ax + "," + (ay - 3) + " l-6,-10 h12z", fill: "#ed1c2a" }, gB); txt(gB, ax - 10, ay - 8, "경보 시작 " + fa[0] + "%", { fill: "#fff", "font-size": 14, "text-anchor": "end" }); }
    else txt(gB, BX.R, BX.T + 34, "100%까지 경보 없음(3 cycle 연속 미충족)", { fill: "#fff", "font-size": 14, "text-anchor": "end" });
    curB = { X: X, Y: Y, line: sv("line", { y1: BX.T, y2: BX.B, stroke: "#ed1c2a" }, gB), dot: sv("circle", { r: 4, fill: "#ccc" }, gB) };
    moveB();
  }
  function moveB() {
    if (!curB.line) return; var x = curB.X(p), st = state7();
    curB.line.setAttribute("x1", x); curB.line.setAttribute("x2", x);
    var ok = st.err !== null && !st.oor; curB.dot.style.display = ok ? "" : "none";
    if (ok) { curB.dot.setAttribute("cx", x); curB.dot.setAttribute("cy", curB.Y(st.err)); }
  }
  setSub("FD001"); setP(0);
  enter[7] = function () { drawA(); drawB(); };

  // ---------- 주소: #장번호(&sub=FD002&p=90&zone=3&mod=고압 압축기&explode=1&card=2&flow=5&tr=u10&sen=11&scat=FD004&p6=3&check=1) ----------
  function parseHash() {
    var h = decodeURIComponent(location.hash.slice(1)).split("&"), o = { n: parseInt(h[0], 10) || 1 };
    h.slice(1).forEach(function (kv) { var a = kv.split("="); o[a[0]] = a[1]; }); return o;
  }
  var H = parseHash();
  go(H.n, true);
  if (H.sub && DEG[H.sub]) setSub(H.sub);
  if (H.p != null && isFinite(+H.p)) setP(+H.p);
  if (H.zone) selZone(+H.zone - 1);
  if (H.explode) explode(true);
  if (H.mod) selMod(H.mod);
  if (H.card) learnGo(+H.card - 1);
  if (H.beat && has3D) S3.setBeat(true);
  if (H.scat && (H.scat === "ALL" || TEST[H.scat])) selScat(H.scat);
  if (H.p6) selP6(+H.p6);
  // 6장: fd=FD002&u=12(엔진) · fd=FD002&st=c(묶음 요약) · st=4(서랍). 캡처·확인용
  if (H.fd && ENG6[H.fd]) setFd6(H.fd);
  if (H.u && isFinite(+H.u)) selEng6(+H.u);
  if (H.seq) { seq6 = true; draw6(); }
  if (H.st === "c") { u6 = 0; sum6 = true; seq6 = true; draw6(); if (has3D && H.n === 6) S3.rulBack(true); }
  if (H.st === "4" || H.scat || H.p6) drawer6(true);
  if (H.ly && PINF[H.n]) setTimeout(function () { lyGo(PINF[H.n], H.ly, true); }, 300);  // ly=more|res|est|ev|rec: 층 목록을 그 칸으로(캡처·확인용)
  if (H.tr === "u10" || H.tr === "typ") { trUser = true; drawTrend(H.tr); }
  if (H.flow) selFlow(+H.flow - 1);
  if (H.sen && has3D) MODULES.forEach(function (m) { m.sensors.forEach(function (k) { if (k.indexOf("sensor_" + H.sen + " ") === 0) selSensor(k); }); });
  if (H.play) play();

  // 검증용: #7&check=1 이면 화면에 보이는 글자를 읽어 #check에 JSON으로 남긴다(브라우저 표시 vs 파이썬 대조용)
  if (H.check) {
    var out = [];
    function read() { return { pred: $("#rPred").textContent, typ: $("#rTyp").textContent, err: $("#rErr").textContent, state: $("#rState").textContent, oorRow: $("#r4").classList.contains("oor"), oorTxt: $("#rOor").textContent, cyc: $("#pCyc").textContent, s11: $("#rS11").textContent, s4: $("#rS4").textContent, note: $("#barNote").textContent }; }
    ["FD001", "FD002", "FD003", "FD004"].forEach(function (k) {
      setSub(k);
      for (var v = 0; v <= 100; v++) { setP(v); out.push(Object.assign(read(), { sub: k, p: v })); }
    });
    var pre = $("#check"); pre.textContent = JSON.stringify(out); pre.hidden = false; document.title = "CHECK_DONE";
  }
  var rz = 0;
  window.addEventListener("resize", function () { clearTimeout(rz); rz = setTimeout(function () { drawTrend(trKind); drawScatter(scSel); drawA(); drawB(); learnDraw(); pmAll(); pfit(mInfo); draw6(); }, 150); });
  window.__app = { go: go, play: play, stop: stop, cur: function () { return cur; } };
})();
