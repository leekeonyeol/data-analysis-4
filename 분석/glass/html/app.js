// 장 넘김·자동 재생·장별 조작(C-MAPSS app.js의 넘김·자동 재생·주소 해석 틀을 옮겨 옴). 문장 = content.js, 숫자 = glass_data.js.
// 7장은 G_TRY7.rows(김파고가 model/predict.py로 미리 계산한 표)의 값을 그대로 보여 준다(보간·재계산 없음).
(function () {
  var $ = function (s, p) { return (p || document).querySelector(s); };
  var $$ = function (s, p) { return Array.prototype.slice.call((p || document).querySelectorAll(s)); };
  var NS = "http://www.w3.org/2000/svg";
  function sv(tag, a, p) { var e = document.createElementNS(NS, tag); for (var k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
  function txt(p, x, y, s, a) { var t = sv("text", Object.assign({ x: x, y: y }, a || {}), p); t.textContent = s; return t; }
  var W = window, C = W.C, M = W.G_META, SP = W.G_SPLIT, P6 = W.G_PRED6, T7 = W.G_TRY7, N = 7, cur = 1, lock = false, S3 = W.Scene3D;
  var secs = $$(".ch"), wrap = $("#wrap"), pager = $("#pager");

  // ---------- 계산한 값(전부 glass_data.js에서. 문장 안에서는 {V.이름}) ----------
  var mx = 0; Object.keys(T7.summary.n_out_by_part).forEach(function (k) { mx = Math.max(mx, T7.summary.n_out_by_part[k][1]); });
  var span = Math.round(M.span_sec / 60);
  W.V = {
    fitMin: Math.round(SP.rows.fit / 60), testMin: Math.round(SP.rows.test / 60), valEvalMin: Math.round(SP.rows.val_eval / 60), purgeMin: SP.purge / 60, maxOut: mx,
    nConst: W.G_INPUTS.filter(function (r) { return r.drop === "fit 상수"; }).length, endTime: M.end.split(" ")[1], spanTxt: "약 " + Math.floor(span / 60) + "시간 " + (span % 60) + "분",
    spZero: +(/setpoint 0 행 (\d+)개/.exec(W.G_FLOW4[2].example) || [])[1], missCells: W.G_POINTS.reduce(function (a, p) { return a + p.missing_cells; }, 0),
    eligList: W.G_POINTS.filter(function (p) { return p.eligible; }).map(function (p) { return p.point; }).join("·"),
    f6: Object.keys(W.G_FLOW4[5].files).map(function (k) { return W.G_FLOW4[5].files[k]; }), flagPct: Math.round(W.G_LEARN5.unsupervised.flag_test * 100),
    s0: P6.series[0][0], s1: SP.test_eval[1] - SP.h, nWorse: P6.points.filter(function (p) { return p.hgb_worse; }).length,
    spMin: Math.min.apply(null, W.G_POINTS.map(function (p) { return p.setpoint; })), spMax: Math.max.apply(null, W.G_POINTS.map(function (p) { return p.setpoint; })),
    evalMin: Math.round((SP.rows.val_eval + SP.rows.test_eval) / 60), nProc: W.G_INPUTS.filter(function (r) { return r.group === "공정 변수" && r.used_main; }).length,
    // 끝 낙하는 10초 평균 칸 값(last_bin)으로 적는다. 1초 원본값(end_drop.y)은 화면에 내지 않는다(03 결정 26)
    dropFrom: P6.last_bin[0].y_prev.toFixed(2), dropTo: P6.last_bin[0].y_last.toFixed(2), dropSec: P6.last_bin[0].n,
    // p1Miss는 glass_data.js에 숫자 키가 없어 김파고 문장(points[1].text)에서 숫자만 읽는다
    p1Miss: (/(\d+)%/.exec(P6.points.filter(function (p) { return !p.n_rows; })[0].text) || [])[1],
    // 마지막 칸에서 지점 0처럼 값이 떨어진 다른 지점(바로 앞 칸보다 1mm 넘게 낮음. 나머지는 0.14mm 미만 — 07 8-3)
    dropAlso: Object.keys(P6.last_bin).filter(function (k) { return k !== "0" && P6.last_bin[k].y_prev - P6.last_bin[k].y_last > 1; }).join("·")
  };
  function num(v) { return typeof v === "number" && Number.isInteger(v) && Math.abs(v) >= 1000 ? v.toLocaleString("ko-KR") : String(v); }
  function val(tok) {
    var a = tok.split("|"), v = W; a[0].split(".").forEach(function (k) { v = v == null ? v : v[k]; });
    if (v == null) { console.error("content.js 경로 없음: " + tok); return "?"; }
    return a[1] === "j" ? v.join("·") : a[1] ? v.toFixed(+a[1]) : num(v);
  }
  // 문장 채우기. html = false면 글자만(3D 이름표용)
  // 가운뎃점이 줄 맨 앞에 오지 않게: 띄운 " · " 앞 공백은 U+00A0, 붙은 "·" 앞에는 U+2060(줄은 가운뎃점 뒤에서만 바뀐다)
  function nb(s) { return s.replace(/ · /g, "\u00A0· ").replace(/([^\s\u2060>])·(?=[^\s<])/g, "$1\u2060·"); }
  function fill(s, html) {
    return nb(String(s).replace(/\{([^}]+)\}([.,]?)/g, function (m, t, dot) {
      if (t.indexOf("i:") !== 0) return val(t) + dot;
      var w = t.slice(2), g = w.indexOf("확인") === 0 ? "확인" : w.indexOf("추정") === 0 ? "추정" : "해석 보류";   // 등급 낱말은 앞부분으로 맞춘다("해석 보류다" → "해석 보류")
      return html === false ? w + dot : '<span class="nw">' + w + '<button type="button" class="gi" data-tip="' + C.grade[g] + '" aria-label="' + C.gradeBtn + '">i</button>' + dot + "</span>";   // 아이콘은 낱말과 마침표 사이, 혼자 줄을 넘기지 않게 묶는다
    }));
  }
  function gi(s, tip) { return s.replace(/(\S+?)(\.?)$/, function (m, w, d) { return '<span class="nw">' + w + '<button type="button" class="gi" data-tip="' + tip + '" aria-label="자세히">i</button>' + d + "</span>"; }); }   // "자세히" 아이콘: 마지막 낱말 뒤·마침표 앞
  if (S3) S3.fill = function (s) { return fill(s, false); };
  function set(sel, s, p) { var e = typeof sel === "string" ? $(sel, p) : sel; e.innerHTML = fill(s); return e; }

  // ---------- 메뉴·제목 ----------
  $(".lg-l").textContent = C.site; $(".lg-s").textContent = C.siteShort;
  var gnb = $(".gnb"), quick = $(".quick");
  C.names.forEach(function (n, i) {
    secs[i].dataset.name = n;
    var a = document.createElement("a"); a.href = "#" + (i + 1); a.textContent = n; a.addEventListener("click", function (e) { e.preventDefault(); go(i + 1); }); gnb.appendChild(a);
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("aria-label", (i + 1) + "장 " + n); b.innerHTML = "<span>" + String(i + 1).padStart(2, "0") + " " + n + "</span>";
    b.addEventListener("click", function () { go(i + 1); }); quick.appendChild(b);
    $(".eye", secs[i]).textContent = String(i + 1).padStart(2, "0") + " " + n;
    if (i) set($("h2", secs[i]), C.h2[i + 1]);
  });
  set("#ch1 h1", C.h1.join("<br>")); $("#ch1 .facts").innerHTML = C.facts.map(function (f) { return "<li>" + fill(f) + "</li>"; }).join(""); $(".intro-src").innerHTML = "<span>" + fill(C.src1) + "</span>"; set("#ch1 .sub1", C.sub1);
  [3, 4, 5].forEach(function (n) { $("#ch" + n + " .tag").textContent = C.tag[n]; set("#help" + n, C["help" + n]); }); $("#tag6").textContent = C.tag[6];
  $$("[data-go]").forEach(function (b) { b.addEventListener("click", function () { go(+b.dataset.go); }); });

  // ---------- 3D ----------
  if (S3 && S3.ok) { try { S3.init(); } catch (err) { console.error(err); S3.ok = false; } }
  var has3D = S3 && S3.ok;
  if (!has3D) $$(".stage").forEach(function (st) { var m = document.createElement("div"); m.className = "msg3d"; m.textContent = C.no3d; st.appendChild(m); });

  // ---------- 장 이동 ----------
  function go(n, instant) {
    n = Math.max(1, Math.min(N, n)); var prev = cur; cur = n;
    if (instant) wrap.style.transition = "none";
    wrap.style.transform = "translateY(" + (-(n - 1) * 100) + "vh)";
    if (instant) { wrap.offsetHeight; wrap.style.transition = ""; }
    var fe = document.activeElement, fs = fe && fe.closest && fe.closest(".ch"); if (fs && fs !== secs[n - 1]) fe.blur();   // 숨기는 장 안에 초점이 남지 않게(aria-hidden 경고)
    secs.forEach(function (s, i) { s.classList.toggle("in", i === n - 1); s.setAttribute("aria-hidden", i === n - 1 ? "false" : "true"); });
    $$("a", gnb).forEach(function (a, i) { a.classList.toggle("cur", i === n - 1); if (i === n - 1) a.setAttribute("aria-current", "step"); else a.removeAttribute("aria-current"); });
    $$("button", quick).forEach(function (b, i) { b.classList.toggle("cur", i === n - 1); });
    hideTip(); placePager(); if (dr6 && n !== 6) drawer6(false); if (hw && n !== 7) hist7(false);
    $(".cur", pager).textContent = String(n).padStart(2, "0");
    if (!playing) $(".bar i", pager).style.width = (n / N * 100) + "%";
    if (has3D) { var st = $(".stage", secs[n - 1]); pads(n); if (st && st.clientWidth) S3.attach(st, st.dataset.mode); else S3.detach(); }   // 7장: 경보 탭이 숨겨져 있으면(폭 0) 3D를 붙이지 않는다
    if (history.replaceState) history.replaceState(null, "", "#" + n);
    if (enter[n]) enter[n](prev);
    if (playing) startChapter(n);
  }
  // 3D 칸 왼쪽 위 예시 이름표·왼쪽 아래 도움말이 두 줄로 접히면(1024의 4장) 그만큼 3D 이름표 자리를 민다. 한 줄일 때는 기존 값(44·0) 그대로다
  function pads(n) { var c = $(".cell", secs[n - 1]), tg = c && $(".tag", c), hn = c && $(".cell-hint", c); S3.topPad = tg ? Math.max(44, tg.offsetTop + tg.offsetHeight + 2) : 44; S3.hintPad = hn ? Math.max(0, hn.offsetHeight - 21) : 0; }
  // 장 번호는 전 장·전 크기에서 눈길 줄 오른쪽(style.css .pager). 아래 버튼 줄에는 두지 않는다
  function placePager() {}
  window.addEventListener("wheel", function (e) {
    var sc = e.target.closest && e.target.closest(".info.open, .dw6, .hw7, [data-scroll]");
    if (sc && sc.scrollHeight > sc.clientHeight + 1 && !e.ctrlKey) {  // 장 안에서 스크롤되는 곳: 끝에 닿았을 때만(세로 화면의 6·7장) 장을 넘긴다
      var end = e.deltaY > 0 ? sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 1 : sc.scrollTop <= 0;
      if (!end || !sc.hasAttribute("data-scroll")) return;
    }
    e.preventDefault();
    if (has3D && cur === 6 && e.target.closest && e.target.closest("#b3d")) { S3.predSpin(false); S3.wheel(e.deltaY); return; }  // 6장: 3D 상자 위 휠 = 확대
    if (has3D && cur === 7 && e.target.closest && e.target.closest("#a3d")) { S3.wheel(e.deltaY); return; }  // 7장 경보 탭: 작은 3D 위 휠 = 확대
    if (e.ctrlKey) { if (has3D && cur > 1 && cur < 7) S3.wheel(e.deltaY); return; }
    if (lock || Math.abs(e.deltaY) < 4) return;
    lockFor(); go(cur + (e.deltaY > 0 ? 1 : -1));
  }, { passive: false });
  function lockFor() { lock = true; setTimeout(function () { lock = false; }, 1000); }
  window.addEventListener("keydown", function (e) {
    var t = e.target, k = e.key;
    if (k === "Escape") { hideTip(); if (cur === 6 && dr6) drawer6(false); if (cur === 7 && hw) hist7(false); return; }
    if (t && t.tagName === "INPUT") return;
    if (k === " " && t && (t.tagName === "BUTTON" || t.tagName === "SUMMARY")) return;
    if (k === "ArrowLeft" || k === "ArrowRight") {
      var d = k === "ArrowRight" ? 1 : -1;
      if (cur === 3) selNode(Math.max(0, Math.min(C.nodes3.length - 1, nodeI + d))); else if (cur === 4) selFlow(Math.max(0, Math.min(8, flowI + d))); else if (cur === 5) selLearn(Math.max(0, Math.min(5, learnI + d)));
      else if (cur === 6 && !dr6) step6(d); else if (cur === 7) setT(tI + d); else return;
      e.preventDefault(); return;
    }
    var to = null;
    if (k === "ArrowDown" || k === "PageDown" || k === " ") to = cur + 1; else if (k === "ArrowUp" || k === "PageUp") to = cur - 1;
    else if (k === "Home") to = 1; else if (k === "End") to = N; else if (/^[1-7]$/.test(k)) to = +k;
    if (to !== null) { e.preventDefault(); if (lock && !/^[1-7]$/.test(k)) return; lockFor(); go(to); }
  });
  window.addEventListener("hashchange", function () { var h = parseHash(); if (h.n !== cur) go(h.n); });

  // ---------- 자동 재생: 장마다 투어 뒤 다음 장. 숫자가 든 화면은 다 뜬 뒤 2초 넘게 둔다(단계 간격 3.5초, 2장은 글이 바로 떠서 2.5초) ----------
  var DUR = [10, 44.5, 24.5, 31.5, 21, 18, 23], playing = false, timers = [], chStart = 0, raf = 0, t7timer = 0;
  var autoBtn = $("#autoBtn"), introAuto = $("#introAuto");
  function setBtn() { [autoBtn, introAuto].forEach(function (b) { b.textContent = playing ? "멈춤" : "자동 재생"; b.setAttribute("aria-pressed", playing); }); }
  function clearT() { timers.forEach(clearTimeout); timers.length = 0; }
  function at(ms, f) { timers.push(setTimeout(f, ms)); }
  function play() { playing = true; $$("details[open]").forEach(function (d) { d.open = false; }); setBtn(); go(cur === N ? 1 : cur); }
  function stop() { if (!playing) return; playing = false; clearT(); cancelAnimationFrame(raf); clearInterval(t7timer); quietOff(); set("#help7", C.ch7.help); setBtn(); $(".bar i", pager).style.width = (cur / N * 100) + "%"; }
  [autoBtn, introAuto].forEach(function (b) { b.addEventListener("click", function () { playing ? stop() : play(); }); });
  ["wheel", "keydown", "pointerdown"].forEach(function (ev) { window.addEventListener(ev, function (e) { if (playing && e.target !== autoBtn && e.target !== introAuto) stop(); }, true); });
  function startChapter(n) {
    clearT(); cancelAnimationFrame(raf); clearInterval(t7timer); quietOff(); set("#help7", C.ch7.help); chStart = performance.now();
    var d = DUR[n - 1] * 1000, bar = $(".bar i", pager);
    (function tick() { var k = Math.min(1, (performance.now() - chStart) / d); bar.style.width = (k * 100) + "%"; if (k < 1 && playing) raf = requestAnimationFrame(tick); })();
    if (acts[n]) acts[n]();
    at(d, function () { if (!playing) return; if (n === N) { stop(); return; } go(n + 1); });
  }
  var acts = {
    // 2장: 전체 → 7구역(3.5초씩) → 28초부터 운영 예시(구역 ⑥ 주의 4초 → 이상 대응: 출동조를 밖에서 따라가 도착까지 12초, 이때만 움직임을 3.2배로) → 정상 가동으로 되돌린다
    2: function () { setOps(0); selOv(); C.zones.forEach(function (z, i) { at((i + 1) * 3500, function () { selZone(i); }); }); at(28000, function () { selZone(5); setOps(1); }); at(32000, function () { if (has3D) S3.opsRate(3.2); setOps(2); selCrew(5); }); at(44000, function () { if (has3D) S3.opsRate(1); setOps(0); selCrew(-1); }); },
    3: function () { explode(false); C.nodes3.forEach(function (nd, i) { at(i * 3500, function () { selNode(i); }); }); },
    4: function () { for (var i = 0; i <= 8; i++) (function (j) { at(j * 3500, function () { selFlow(j); }); })(i); },
    5: function () { for (var i = 0; i < 6; i++) (function (j) { at(j * 3500, function () { selLearn(j); }); })(i); },
    // 6장: 지점 0 → (번호 순 다음 두 곳, 김파고 07 문서 5절 규칙) 2 → 3 → 서랍
    6: function () { drawer6(false); view6 = 0; selPt(0); at(3500, function () { view6 = 1; selPt(0); }); at(7000, function () { view6 = 0; }); if (has3D) S3.predSpin(true); at(7000, function () { selPt(2); }); at(10500, function () { selPt(3); }); at(14000, function () { drawer6(true); }); },
    // 7장: 1초 뒤 기본 위치(fit 마지막 표본) → 마지막 표본까지 6초 동안 한 번 움직이고 멈춘다(G_TRY7.slider)
    // 슬라이더가 움직이는 동안(quiet7)은 위험 배너·탭 칩을 숨기고, 멈춘 뒤 그 시각 상태로 한 번만 띄운다(숫자가 뜬 뒤 2초 규칙)
    // 그 뒤 2.5초 멈춤 → 9.5초에 경보 탭 → 10초부터 학습 구간 안 4칸(정상 → 주의 → 경고 → 위험, alSeq)을 2.5초씩 뛰어서 보여 준다. 자동 재생 중에는 경보음을 내지 않는다
    7: function () { var a = idxOf(T7.slider.default_t), b = idxOf(T7.slider.sample_t); quiet7 = true; showTab("g"); setT(a); at(9500, function () { showTab("a"); }); alSeq().forEach(function (i, n) { at(10000 + n * 2500, function () { if (!n) set("#help7", C.ch7.alarm.autoNote.join(" ")); setT(i); }); });   /* 4칸 동안 도움말 자리에 "단계 보기용으로 고른 칸" */ at(reduce ? 0 : 1000, function () { if (reduce) { setT(b); quietOff(); return; } var i = a; t7timer = setInterval(function () { i++; setT(i); if (i >= b) { clearInterval(t7timer); quietOff(); } }, 6000 / (b - a)); }); }
  };
  var enter = {};

  // ---------- 정보 아이콘 툴팁·버튼 채움 ----------
  var tip = $("#tip");
  function showTip(el) { tip.textContent = el.dataset.tip; tip.hidden = false; var r = el.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight; tip.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2)) + "px"; tip.style.top = (r.top - h - 8 < W.innerHeight * 0 + 4 ? r.bottom + 8 : r.top - h - 8) + "px"; el.setAttribute("aria-describedby", "tip"); }
  function hideTip() { tip.hidden = true; }
  document.addEventListener("pointerover", function (e) { var el = e.target.closest && e.target.closest("[data-tip]"); if (el) showTip(el); else if (!tip.hidden && !tipPin) hideTip(); });
  var tipPin = false;
  document.addEventListener("click", function (e) { var el = e.target.closest && e.target.closest("[data-tip]"); if (el) { showTip(el); tipPin = true; } else { tipPin = false; hideTip(); } });
  document.addEventListener("focusin", function (e) { if (e.target.matches && e.target.matches("[data-tip]")) showTip(e.target); });
  document.addEventListener("focusout", function () { if (!tipPin) hideTip(); });
  document.addEventListener("pointermove", function (e) { var b = e.target.closest && e.target.closest(".btn"); if (b) { var r = b.getBoundingClientRect(); b.style.setProperty("--mx", (e.clientX - r.left) + "px"); b.style.setProperty("--my", (e.clientY - r.top) + "px"); } });
  $$("[data-zoom]").forEach(function (b) { b.addEventListener("click", function () { if (has3D) S3.zoom(+b.dataset.zoom); }); });
  if (has3D) S3.onPick = function (mode, key, sec) {   // sec = 뒤 순위(4장: 센서가 아니라 설비 상자를 눌렀다)
    if (mode === "site") { if (typeof key === "string") selCrew(+key.slice(1)); else selZone(key); } else if (mode === "plant") { var i = C.nodes3.findIndex(function (n) { return n.key === key; }); if (i > 0) selNode(i); }
    else if (mode === "flow") { if (key === "next") go(5); else if (key === "next6") go(6); else if (sec) selEquip(key); else selSensor(key); } else if (mode === "learn") go(key); else if (mode === "alarm") selAl(key);
  };
  if (has3D) S3.onHover = function (mode, key, sec) { if (mode === "flow") S3.flowHover(key, !sec, key && !sec ? senName(key).t : ""); };

  // ---------- 패널(3·4·5장 공통): 칩 → 제목 → 핵심 문장 → 3칸 → (다음 단계·전후) → 자세히 → 출처 ----------
  function panel(el, o) {
    var h = (o.link || "") + '<p class="chl"><span class="chip">' + o.chip + "</span>" + (o.job ? '<span class="jb">' + fill(o.job) + "</span>" : "") + "</p><h3>" + fill(o.title) + "</h3>" + (o.core ? '<p class="core">' + fill(o.core) + "</p>" : "");
    if (o.io) h += '<div class="io">' + o.io.map(function (t, i) { return "<div><b>" + o.ioN[i] + "</b><p>" + fill(t) + "</p></div>"; }).join("") + "</div>";
    if (o.extra) h += o.extra;
    if (o.more && o.more.length) h += "<details><summary>자세히</summary>" + o.more.map(function (t) { return "<p>" + fill(t) + "</p>"; }).join("") + "</details>";
    el.innerHTML = h + '<p class="src">' + fill(o.src) + "</p>"; el.classList.remove("open"); el.scrollTop = 0;
  }
  document.addEventListener("toggle", function (e) { var el = e.target.closest && e.target.closest(".info"); if (el) el.classList.toggle("open", e.target.open); }, true);  // 자세히를 펼쳤을 때만 패널 안 스크롤
  function tabsSel(box, i) { $$("button[data-i]", box).forEach(function (b) { b.setAttribute("aria-selected", +b.dataset.i === i); }); }
  var IO = ["입력", "작동 과정", "출력"];
  // 장면 ↔ 패널 연결선(1px 흰 .5 + 장면 쪽 빨강 점)
  setInterval(function () {
    if (!has3D || cur < 3 || cur > 5) return; var sec = secs[cur - 1], cell = $(".cell", sec), inf = $(".info", sec), cn = $(".conn", sec), p = cur === 3 ? S3.plantPt() : cur === 4 ? S3.flowPt() : S3.learnPt();
    var x = cell.offsetLeft + Math.max(8, Math.min(cell.clientWidth - 8, p[0])), y = cell.offsetTop + Math.max(50, Math.min(cell.clientHeight - 8, p[1])), ln = $("line", cn), c = $("circle", cn);
    ln.setAttribute("x1", x); ln.setAttribute("y1", y); ln.setAttribute("x2", inf.offsetLeft); ln.setAttribute("y2", Math.max(inf.offsetTop + 30, Math.min(inf.offsetTop + inf.offsetHeight - 30, y))); c.setAttribute("cx", x); c.setAttribute("cy", y);
  }, 120);

  // ---------- 02 현장 ----------
  var zTabs = $("#zoneTabs"), zInfo = $("#zoneInfo"), zoneI = -1;
  C.zones.forEach(function (z, i) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.setAttribute("aria-selected", "false"); b.dataset.i = i;
    b.innerHTML = "①②③④⑤⑥⑦"[i] + " " + (z.eq && C.eq[z.eq].short || z.tab) + (z.out ? '<span class="chip">' + z.out + "</span>" : ""); if (z.out) b.classList.add("outz");
    b.addEventListener("click", function () { selZone(i); }); zTabs.appendChild(b);
  });
  $("#cap2").innerHTML = "<span>" + C.help2 + "</span><span>" + C.cap2 + "</span>"; $("#zoneCap").textContent = C.dock2[0]; $("#crewCap").textContent = C.dock2[1];
  function bandHtml(ranges) {  // 115칸 띠: 이 구역 칸만 흰색, 범위 밖(서냉·절단)은 빗금
    var out = W.G_ZONES[6].col_ranges, h = "";
    for (var no = 1; no <= M.data_cols; no++) { var on = ranges.some(function (r) { return no >= r[0] && no <= r[1]; }), oz = out.some(function (r) { return no >= r[0] && no <= r[1]; }); h += '<i class="' + (on ? "on" : oz ? "outz" : "") + '"></i>'; }
    return '<div class="band" aria-hidden="true">' + h + "</div>";
  }
  // v6: 카드 맨 위는 운전 상태 줄(#opsSt, opsSync가 채운다) → 구역 번호·종류(+ 3장으로 가기) → 제목 → 115칸 띠 → 위치·경계·동선 3줄 → 자세히 → 출처
  var HEAT = '<svg class="kic" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-4-1-6 1-10z"/></svg>';   // 고열 구역 표시(불꽃 모양 + 글자)
  function card2(eye, o, ranges, link, all) {
    var rows = '<dl class="z2">' + o.rows.map(function (r) { return "<div><dt>" + r[0] + "</dt><dd>" + fill(r[1]) + "</dd></div>"; }).join("") + "</dl>";
    // '자세히': 115칸 띠(이 구역 칸) → 덧붙임 → 낱말 풀이. 사후 판정 재생 중에는 상태 줄이 길어 위치·경계·동선도 여기로 들어간다(.lk)
    zInfo.innerHTML = '<div class="ops-st" id="opsSt"></div><p class="eye2">' + eye + " · " + (/고열/.test(o.kind) ? HEAT : "") + o.kind + "</p><h3>" + fill(o.h3) + "</h3>" + rows +
      "<details><summary>자세히</summary>" + rows + bandHtml(ranges) + '<p class="bn">' + fill(o.band) + "</p>" + (o.more ? "<p>" + fill(o.more) + "</p>" : "") + "<p>" + (all ? C.gloss2all + " " : "") + C.gloss2 + '</p></details><p class="foot2"><span class="src">' + C.zoneSrc + "</span>" + (link || "") + "</p>";
    zInfo.classList.remove("open"); zInfo.scrollTop = 0;
  }
  function selZone(i) {
    zoneI = i; crewI = -1; tabsSel(zTabs, i); var z = C.zones[i];
    card2("구역 " + "①②③④⑤⑥⑦"[i], z, W.G_ZONES[i].col_ranges, z.eq ? '<button type="button" class="xl" data-node="' + C.eq[z.eq].node + '">' + C.toNode + "</button>" : "");
    if (has3D && cur === 2) { if (S3.opsFollow) S3.opsFollow(-1); S3.focusZone(i); } opsSync();
  }
  // 전체 보기: 카드도 개요로 바꾼다(문구 C.zoneAll). 자동 재생 2장 첫 장면도 이 카드다. 다시 들어오면 enter[2]가 구역 ⑤로 연다
  function selOv() {
    zoneI = -1; crewI = -1; tabsSel(zTabs, -1); var o = C.zoneAll, rg = W.G_ENV.col_ranges.concat.apply(W.G_ENV.col_ranges, W.G_ZONES.slice(0, 6).map(function (g) { return g.col_ranges; }));   // 띠: 범위 밖(서냉·절단)만 빗금
    card2(o.eye, o, rg, "", true); if (has3D) { if (S3.opsFollow) S3.opsFollow(-1); S3.overview(1000); } opsSync();
  }
  $("#ovBtn").addEventListener("click", selOv);
  enter[2] = function () { if (playing) return; if (zoneI < 0 && crewI < 0) selZone(4); else if (has3D) { S3.focusZone(zoneI < 0 ? 5 : zoneI, 0); if (crewI >= 0) S3.opsFollow(crewI); else { var st = opsState(); if (st.mode) S3.opsLook(st.zone); } } };

  // ---------- 03 성형 설비 ----------
  var mTabs = $("#modTabs"), mInfo = $("#modInfo"), nodeI = 0;
  function pm(box, nodes, tails, onNode, onTail) {
    var h = tails[0] != null ? '<button type="button" class="tail' + (tails[0].dash ? " dash" : "") + '" data-tail="0"' + (tails[0].tip ? ' data-tip="' + tails[0].tip + '"' : "") + ">" + fill(tails[0].t) + "</button>" : "";
    h += nodes.map(function (n, i) { return '<button type="button" role="tab" data-i="' + i + '" aria-selected="false"><b>' + n[0] + "</b><span>" + n[1] + "</span></button>"; }).join("");
    tails.slice(1).forEach(function (t, k) { h += '<button type="button" class="tail' + (t.dash ? " dash" : "") + '" data-tail="' + (k + 1) + '"' + (t.tip ? ' data-tip="' + t.tip + '"' : "") + ">" + fill(t.t) + "</button>"; });
    box.innerHTML = h;
    box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; if (b.dataset.i != null) onNode(+b.dataset.i); else onTail(+b.dataset.tail); });
  }
  pm(mTabs, C.nodes3.map(function (n) { return [n.id, n.name]; }), [null, { t: C.tail3[0], dash: true, tip: C.tail3tip }, { t: C.tail3[1] }], function (i) { selNode(i); }, function (k) { if (k === 1) { if (has3D) S3.setNode("cool"); } else go(4); });
  function selNode(i) {
    nodeI = i; tabsSel(mTabs, i); var n = C.nodes3[i], e = C.eq[n.key];
    // v6: 설비마다 운전자 시점 두 칸(보는 것 · 이상 징후 예시)과 2장 그 구역으로 가는 단추
    panel(mInfo, { chip: n.id + " " + n.name, job: n.job, title: n.title, core: n.core, io: n.io, ioN: IO, more: n.more, src: C.src3,
      extra: n.ops ? '<div class="op3">' + n.ops.map(function (t, q) { return "<div><b>" + C.op3[q] + "</b><p>" + fill(t) + "</p></div>"; }).join("") + "</div>" : "",
      link: e ? '<button type="button" class="xl" data-zone="' + e.zone + '">' + C.toZone + "</button>" : "" });
    $("#help3").hidden = i !== 0;
    if (has3D && cur === 3) S3.setNode(n.key);
  }
  mInfo.addEventListener("click", function (ev) { var b = ev.target.closest("[data-zone]"); if (b) { go(2); selZone(+b.dataset.zone); } });
  function explode(on) { if (has3D) S3.explode(on); $("#btnExplode").classList.toggle("on", on); $("#btnAssemble").classList.toggle("on", !on); }
  $("#btnExplode").textContent = C.btn3[0]; $("#btnAssemble").textContent = C.btn3[1]; $("#btnExplode").addEventListener("click", function () { explode(true); }); $("#btnAssemble").addEventListener("click", function () { explode(false); });
  var flowOn = true, bf = $("#btnFlow"); bf.textContent = C.btn3[2];
  bf.addEventListener("click", function () { flowOn = !flowOn; bf.textContent = C.btn3[flowOn ? 2 : 3]; bf.setAttribute("aria-pressed", flowOn); if (has3D) S3.flowPlay(flowOn); });
  enter[3] = function () { selNode(nodeI); };

  // ---------- 04 데이터 흐름: 0 = 수집(설비·센서), 1~8 = G_FLOW4 단계 ----------
  var fTabs = $("#flowTabs"), fInfo = $("#flowInfo"), flowI = 0, senKey = "scan", eqKey = null, senShown = false;
  pm(fTabs, C.flow4.map(function (f, i) { return [W.G_FLOW4[i].id, f.tab]; }), [{ t: C.tail4[0] }, { t: C.tail4[1] }], function (i) { selFlow(i + 1); }, function (k) { if (k === 0) selFlow(0); else go(5); });
  // 센서가 채우는 칸: 원료 성질 단말(prop)·공정 값 계기 상자(feed)는 같은 번호 범위를 묶음(G_INPUTS.group)으로 나눈다
  function senCols(k, rr) { return W.G_INPUTS.filter(function (r) { return r.no >= rr[0] && r.no <= rr[1] && (k === "prop" ? /물성/.test(r.group) : k === "feed" ? !/물성/.test(r.group) : true); }); }
  function senName(k) { var z = W.G_ZONES, rr = { env: W.G_ENV.col_ranges[0], prop: z[0].col_ranges[0], feed: z[0].col_ranges[0], t1: z[1].col_ranges[0], t2: z[2].col_ranges[0], t3: z[3].col_ranges[0], scan: z[5].col_ranges[0] }[k];
    return { r: rr, t: fill(C.sensors4[k], false) + "(" + (rr[0] === rr[1] ? rr[0] : rr[0] + "~" + rr[1]) + "번" + (k === "prop" || k === "feed" ? " 중 " + senCols(k, rr).length + "칸" : "") + ")" + (C.sensNote[k] ? " · " + C.sensNote[k] : "") }; }
  function selSensor(k) { senKey = k; eqKey = null; senShown = true; if (flowI === 0) selFlow(0); else if (has3D) S3.flowSensor(k, senName(k).t, true); }
  // 설비를 누르면: 패널 3칸이 주요 부품 | 측정 데이터 | 하는 일로 바뀌고 카메라가 그 설비로 간다(12 지침 4-4)
  function selEquip(k) { var e = C.equip4[k]; if (!e || !e.name) return; eqKey = k; if (e.sen) senKey = e.sen; selFlow(0); }
  function senBtns() { return '<div class="lanes" style="flex-wrap:wrap;margin-top:10px">' + Object.keys(C.sensNote).filter(function (k) { return k !== "out"; }).map(function (k) { return '<button type="button" class="btn sm' + (k === senKey && !eqKey ? " on" : "") + '" data-sen="' + k + '">' + fill(C.sensBtn4[k] || C.sensors4[k]) + "</button>"; }).join("") + "</div>"; }
  function selFlow(i) {
    flowI = i; if (i) eqKey = null; tabsSel(fTabs, i - 1); $('[data-tail="0"]', fTabs).classList.toggle("on", i === 0); $('[data-tail="0"]', fTabs).style.borderColor = i === 0 ? "var(--red)" : "";
    if (i === 0 && eqKey) {
      var e = C.equip4[eqKey], z = W.G_ZONES, rg = { feed: z[0].col_ranges, melt: z[1].col_ranges, fine: z[2].col_ranges, stir: z[3].col_ranges, form: [], meas: z[5].col_ranges, env: W.G_ENV.col_ranges, hub: [[1, M.data_cols]] }[eqKey];
      panel(fInfo, { chip: e.name, title: e.title, io: [e.partsS, e.dataS, e.jobS || e.job], ioN: C.equip4.io, extra: bandHtml(rg) + senBtns(), more: [C.equip4.io[0] + ": " + e.parts, C.equip4.io[1] + ": " + e.data], src: C.src4 });
    } else if (i === 0) {  // 수집: 센서 단추 + 고른 센서 칸의 학습 구간 범위(집계값. 원본 행은 싣지 않는다 — 03 결정 12)
      var s = senName(senKey), cols = senCols(senKey, s.r), rows = "";
      if (senKey === "scan") rows = "<tr><td>지점 0 측정값</td><td class='r'>" + W.G_POINTS[0].fit_min + "~" + W.G_POINTS[0].fit_max + " mm</td></tr>";
      else cols.slice(0, 4).forEach(function (r) { rows += "<tr><td>" + r.no + "번 " + r.group + (r.machine !== "-" ? " " + r.machine + "호" : "") + " <span class='en'>" + r.col.split(".").slice(-3, -1).join(".").replace("AmbientConditions.", "") + "</span></td><td class='r'>" + r.fit_min + "~" + r.fit_max + "</td></tr>"; });
      panel(fInfo, { chip: "수집", title: s.t, extra: senBtns() +
        "<table style='margin-top:10px'><tr><th>칸</th><th class='r'>학습 구간 최소~최대</th></tr>" + rows + "</table>" + (cols.length > 4 ? '<p class="note">' + C.more4.replace("{n}", cols.length) + "</p>" : "") + '<p class="note" style="margin-top:6px">' + C.strip4 + "</p>", src: C.src4 });
    } else {
      var f = C.flow4[i - 1], g = W.G_FLOW4[i - 1];
      panel(fInfo, { chip: g.id + " " + f.tab, title: f.title, core: f.core, io: f.io, ioN: C.io4, extra: '<p class="nx">다음 단계 → ' + f.next + '</p><p class="nx">' + C.ba4 + fill(f.ba) + "</p>", more: f.more.concat([C.code4 + g.code]), src: C.src4 });
    }
    var h4 = C.help4.split(/\. /); set("#help4", i === 0 ? C.help4e + " " + h4[1] : h4[0] + ".");   // 안내 한 줄: 수집 화면 = 설비·센서 누르기, 단계 화면 = 단계 누르기
    if (has3D && cur === 4) { S3.setFlow(i); S3.flowSensor(senKey, senName(senKey).t, senShown); S3.flowEquip(i === 0 ? eqKey : null); }
  }
  fInfo.addEventListener("click", function (e) { var b = e.target.closest("[data-sen]"); if (b) selSensor(b.dataset.sen); });
  $$("#ch4 [data-step]").forEach(function (b) { b.addEventListener("click", function () { selFlow(Math.max(0, Math.min(8, flowI + +b.dataset.step))); }); });
  enter[4] = function () { selFlow(flowI); };

  // ---------- 05 AI 학습 ----------
  var lTabs = $("#learnTabs"), lInfo = $("#learnInfo"), learnI = 0, under5 = $("#under5"), lanes5 = $("#lanes5"), lane = "both";
  pm(lTabs, C.learn5.map(function (f, i) { return ["0" + (i + 1), f.tab]; }), [{ t: C.tail5[0] }, { t: C.tail5[1] }], function (i) { selLearn(i); }, function (k) { go(k === 0 ? 4 : 6); });
  lanes5.innerHTML = ["sup", "unsup", "both"].map(function (k, i) { return '<button type="button" class="btn sm" data-lane="' + k + '">' + C.btn5[i] + "</button>"; }).join("");
  lanes5.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; setLane(b.dataset.lane); });
  function setLane(k) { lane = k; $$("button", lanes5).forEach(function (b) { b.classList.toggle("on", b.dataset.lane === k); }); if (has3D) S3.learnLane(k); }
  function tbl(t, cls) { return "<table class='" + (cls || "") + "'><tr>" + t.head.map(function (h) { return "<th>" + h + "</th>"; }).join("") + "</tr>" + t.rows.map(function (r) { return "<tr>" + r.map(function (c) { return "<td>" + fill(c) + "</td>"; }).join("") + "</tr>"; }).join("") + "</table>"; }
  function selLearn(i) {
    learnI = i; tabsSel(lTabs, i); var f = C.learn5[i];
    var o = { chip: "0" + (i + 1) + " " + f.tab, title: f.title, core: f.core, io: f.io, ioN: IO, more: (f.more || []).slice(), src: C.src5 };
    if (f.cmp) {   // 03: 3칸 자리에 지도·비지도 비교 표(4행). 3칸 글은 자세히 맨 앞으로
      o.extra = "<table class='cmp'><tr>" + f.cmp.head.map(function (h) { return "<th>" + h + "</th>"; }).join("") + "</tr>" + f.cmp.rows.filter(function (r) { return r[0] !== "학습 행"; }).map(function (r) { return "<tr>" + r.map(function (c) { return "<td>" + fill(c) + "</td>"; }).join("") + "</tr>"; }).join("") + "</table>";
      o.more = f.io.map(function (t, q) { return IO[q] + ": " + t; }).concat(o.more); o.io = null;
    }
    if (f.metrics) {   // 05: 지표 카드 2개(MAE·기술점수). MAE의 "왜 중요한가" 줄은 늘 자세히로 보내 합격선 줄(기술점수 셋째 줄)이 화면 크기와 상관없이 카드에 남게 한다(03 결정 25). 95% 구간 행도 자세히로
      var mr = f.metrics.rows, hd = f.metrics.head; o.extra = [mr[0].slice(0, 3), mr[1]].map(function (r) { return '<div class="mc"><b>' + r[0] + "</b>" + r.slice(1).map(function (c) { return "<p>" + fill(c) + "</p>"; }).join("") + "</div>"; }).join("");
      o.more = [mr[0][0] + " — " + hd[3] + ": " + mr[0][3]].concat(mr.slice(2).map(function (r) { return r[0] + ": " + r.slice(1).join(" / "); }), [f.foot], o.more);
    }
    panel(lInfo, o);
    for (var n5 = 0; f.metrics && n5 < 4 && lInfo.scrollHeight > lInfo.clientHeight + 1; n5++) {   // 그래도 안 들어가면 MAE 카드 아래 줄부터 자세히로 옮긴다(합격선 줄은 맨 나중)
      var cs = $$(".mc", lInfo), c = cs[0].children.length > 2 ? cs[0] : cs[1], p = c.lastElementChild; if (c.children.length < 3) break;
      p.textContent = $("b", c).textContent + " — " + hd[c.children.length - 1] + ": " + p.textContent; $("summary", lInfo).after(p);
    }
    lanes5.hidden = i !== 2; $("#help5").hidden = i === 2 || i === 4; $("#ch5 .tag").textContent = C.tag5[i] || C.tag[5];
    if (has3D && cur === 5) { S3.setLearn(i); if (i === 2) setLane(lane); }
  }
  $$("#ch5 [data-step]").forEach(function (b) { b.addEventListener("click", function () { selLearn(Math.max(0, Math.min(5, learnI + +b.dataset.step))); }); });
  enter[5] = function () { selLearn(learnI); };

  // ---------- 06 예측 결과: 지점 단추(평가 불가 지점은 비활성) + 지점 0 세 선(10초 평균) + 패널 + 서랍 표 ----------
  var c6 = C.ch6, pt6 = 0, dr6 = false, view6 = 0, pBox = $("#pts6"), PTS = P6.points;
  pBox.innerHTML = PTS.map(function (p) { var dis = p.n_rows === 0; return '<button type="button" role="tab" data-pt="' + p.point + '" aria-selected="false"' + (dis ? ' disabled data-tip="' + p.text + '"' : "") + ">" + (dis ? "지점 " + p.point + "<br>" + fill(c6.p1Btn, false) : "지점 " + p.point + (p.point === 0 ? '<span class="chip">' + c6.rep + "</span>" : "")) + "</button>"; }).join("");
  pBox.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b && !b.disabled) selPt(+b.dataset.pt); });
  set("#excl6", c6.excl); set("#help6", c6.help); set("#help6b", c6.help3d); set("#ttl6", c6.chartTitle); set("#drop6", c6.endDrop); $("#cond6").innerHTML = gi(fill(c6.cond), fill(c6.condMore, false));
  set("#hd6t", c6.handle); set("#hd6s", c6.handleSub); set("#th6", c6.thNote); set("#lim6", c6.limit); set("#src6d", c6.src);
  function f4(v) { return v.toFixed(4); } function sg(v, d) { return (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(d || 4); }
  function step6(d) { var ok = PTS.filter(function (p) { return p.n_rows; }).map(function (p) { return p.point; }), i = ok.indexOf(pt6) + d; if (ok[i] != null) selPt(ok[i]); }
  function whySvg() {  // 학습 범위 밖 입력 수의 최소·중앙값·최대(val, test). 막대는 0에서 시작, 값은 막대 위, 이름은 막대 아래. 세로축 제목은 svg 위 캡션 줄(whyAxis)
    var o = P6.out_of_range, w = 352, base = 126, ph = 110, h = base + 37, s = '<svg viewBox="0 0 ' + w + " " + h + '" height="' + h + '" role="img" aria-label="' + fill(c6.whyAxis, false) + '">', mxv = Math.max(o.val[2], o.test[2]);
    [o.val, o.test].forEach(function (a, g) { var x0 = 36 + g * 164; s += '<text x="' + (x0 + 61) + '" y="' + (base + 33) + '" text-anchor="middle" class="nm">' + c6.whyBars[g] + "</text>";
      a.slice(0, 3).forEach(function (v, k) { var bh = v / mxv * ph; s += '<rect x="' + (x0 + k * 46) + '" y="' + (base - bh) + '" width="30" height="' + bh + '" fill="' + (k === 1 ? "#fff" : "rgba(255,255,255,.5)") + '"/><text x="' + (x0 + k * 46 + 15) + '" y="' + (base - bh - 5) + '" text-anchor="middle" class="nm">' + v + '</text><text x="' + (x0 + k * 46 + 15) + '" y="' + (base + 16) + '" text-anchor="middle" class="ax">' + c6.barNames[k] + "</text>"; }); });
    return s + '<text x="26" y="' + (base + 4) + '" text-anchor="end">0</text><line x1="30" y1="' + (base + .5) + '" x2="' + w + '" y2="' + (base + .5) + '" stroke="rgba(255,255,255,.5)"/></svg>';
  }
  function selPt(pt) {
    pt6 = pt; $$("button", pBox).forEach(function (b) { b.setAttribute("aria-selected", +b.dataset.pt === pt); });
    var p = PTS.filter(function (q) { return q.point === pt; })[0], cl = c6.cls[p["class"]], h = '<span class="chip">지점 ' + pt + (pt === 0 ? " · " + c6.rep : "") + "</span>", hw;
    // 패널 한 판에 다 넣으면 넘쳐서 두 화면으로 나눴다: 결과 / 왜 어려웠나(범위 밖 사실)
    h += '<div class="lanes v6">' + c6.views.map(function (t, k) { return '<button type="button" class="btn sm' + (k === view6 ? " on" : "") + '" data-v="' + k + '">' + t + "</button>"; }).join("") + "</div><div" + (view6 ? " hidden" : "") + ">";
    if (pt === 0) h += '<div class="big"><div><small>' + c6.bigName + '</small><b class="num">' + P6.p0.hgb.toFixed(3) + '</b> mm</div><div class="base"><small>' + c6.baseName + '</small><b class="num">' + P6.p0.persist.toFixed(3) + "</b> mm</div></div>" +
      '<p class="note">' + c6.maeNote + '</p><p class="tx">' + c6.interp.map(function (t) { return fill(t); }).join(" ") + "</p>";
    else h += '<p class="bigt">' + c6.other[p["class"]].replace("{diff}", p.diff.toFixed(3)).replace("{sdiff}", sg(p.diff, 3)) + '</p><p class="tx"><span data-tip="' + cl[1] + '" tabindex="0"><b>' + cl[0] + "</b></span>" + c6.otherCls + "</p>" + '<p class="tx">' + c6.interp.slice(0, 3).map(function (t) { return fill(t).replace(/<button[^>]*>i<\/button>/, ""); }).join(" ") + "</p>";
    h += '<p class="tx">' + gi(fill(c6.dummy), fill(c6.ridge, false)) + '</p></div><div' + (view6 ? "" : " hidden") + "><h4>" + c6.whyTitle + '</h4><p class="note">' + gi(fill(c6.whyAxis), c6.whyNote.join(" ")) + "</p>" + whySvg() + '<p class="tx fact">' + fill(c6.oor) + '</p><p class="tx">' + fill(c6.after) + " " + fill(c6.lotSeen) + '</p></div><p class="src">' + fill(c6.srcView[view6]) + "</p>";
    $("#p6").innerHTML = h; $("#key6").textContent = c6.chartKey.replace("{hgb}", p.mae_hgb.toFixed(3)); $("#key6s").textContent = c6.chartKeySub.replace("{per}", p.mae_persist.toFixed(3)); $("#drop6").hidden = pt !== 0; drawTl(); if (has3D) S3.predPoint(pt);   // 0.090·0.026mm는 지점 0 숫자라 다른 지점에서는 숨긴다
  }
  $("#p6").addEventListener("click", function (e) { var b = e.target.closest("[data-v]"); if (b) { view6 = +b.dataset.v; selPt(pt6); } });
  var CIR = (function () { var lo = 0, hi = 0; PTS.forEach(function (p) { if (p.n_rows) { lo = Math.min(lo, p.ci[0]); hi = Math.max(hi, p.ci[1]); } }); return [lo, hi]; })();
  function ciSvg(p) { var X = function (v) { return 4 + (v - CIR[0]) / (CIR[1] - CIR[0]) * 152; }; return '<svg class="ci" viewBox="0 0 160 16" width="160" height="16" aria-hidden="true"><line x1="' + X(0) + '" y1="0" x2="' + X(0) + '" y2="16" stroke="rgba(255,255,255,.5)"/><line x1="' + X(p.ci[0]) + '" y1="8" x2="' + X(p.ci[1]) + '" y2="8" stroke="#fff" stroke-width="2"/><circle cx="' + X(p.diff) + '" cy="8" r="4" fill="#fff"/></svg>'; }
  // 서랍 표: 지점 번호 순. 핵심 열(지점·평가 행·차이·구간·분류) + "자세히" 열(유지 오차·HGB 오차)
  $("#tb6").innerHTML = "<tr>" + c6.th.map(function (t, i) { return "<th" + (i && i < 4 ? " class='r'" : "") + ">" + t + "</th>" + (i === 3 ? "<th></th>" : ""); }).join("") + c6.thMore.map(function (t) { return "<th class='r sub'>" + t + "</th>"; }).join("") + "</tr>" +
    PTS.map(function (p) { return p.n_rows ? "<tr><td>지점 " + p.point + "</td><td class='r'>" + num(p.n_rows) + "</td><td class='r'>" + sg(p.diff) + "</td><td class='r'>" + sg(p.ci[0]) + " ~ " + sg(p.ci[1]) + "</td><td>" + ciSvg(p) + "</td><td><span data-tip='" + c6.cls[p["class"]][1] + "' tabindex='0'>" + c6.cls[p["class"]][0] + "</span></td><td class='r sub'>" + f4(p.mae_persist) + "</td><td class='r sub'>" + f4(p.mae_hgb) + "</td></tr>"
      : "<tr><td>지점 " + p.point + "</td><td class='r'>0</td><td class='r'>—</td><td class='r'>—</td><td></td><td>" + p.text + "</td><td class='sub'></td><td class='sub'></td></tr>"; }).join("");
  function more6(on) { $("#dw6").classList.toggle("more", on); $("#more6").setAttribute("aria-expanded", on); }
  $("#more6").addEventListener("click", function () { more6(!$("#dw6").classList.contains("more")); });
  function drawer6(on) { dr6 = on; $("#dw6").hidden = !on; $("#hd6").setAttribute("aria-expanded", on); if (has3D) S3.hold = on && cur === 6; }
  $("#hd6").addEventListener("click", function () { drawer6(!dr6); }); $("#dw6x").addEventListener("click", function () { drawer6(false); });
  // 시계열: 고른 지점의 오차 선 두 개(칸 안 1초 절대 오차의 평균). 세로축은 0부터, 가로축은 데이터 시작부터 지난 분. 강조색은 HGB 선 하나
  function drawTl() {
    var s = $("#tl6"), w = s.clientWidth, h = s.clientHeight; if (!w || !h) return; s.innerHTML = ""; s.setAttribute("viewBox", "0 0 " + w + " " + h);
    var nar = w < 480 /* 좁은 칸: 선 이름 칸 88px(두 줄), 가로축 제목은 눈금 아래 줄 */, L = nar ? 46 : 52, R = nar ? 96 : 176, Tp = 24, Bt = nar ? 36 : 20, ser = P6.series_pts[pt6], ym = P6.axis_pts[pt6].err_max, x0 = ser[0][0], x1 = ser[ser.length - 1][0], X = function (v) { return L + (v - x0) / (x1 - x0) * (w - L - R); }, Y = function (v) { return Tp + (ym - v) / ym * (h - Tp - Bt); };
    s.setAttribute("aria-label", c6.chartTitle);
    sv("line", { x1: L, y1: h - Bt, x2: w - R, y2: h - Bt, stroke: "rgba(255,255,255,.5)" }, s); sv("line", { x1: L, y1: Tp, x2: L, y2: h - Bt, stroke: "rgba(255,255,255,.5)" }, s);
    [0, ym / 2, ym].forEach(function (v) { txt(s, L - 6, Y(v) + 5, String(+v.toFixed(3)), { "text-anchor": "end" }); sv("line", { x1: L, y1: Y(v), x2: w - R, y2: Y(v), stroke: "rgba(255,255,255,.1)" }, s); });
    [x0, (x0 + x1) / 2, x1].forEach(function (v, i) { txt(s, X(v), h - Bt + 16, String(Math.round(v / 60)), { "text-anchor": ["start", "middle", "end"][i] }); });
    txt(s, 0, 14, c6.axY, { "class": "ax" }); if (nar) txt(s, w - 4, h - 4, c6.axX, { "class": "ax", "text-anchor": "end" }); else txt(s, w - R + 8, h - Bt + 16, c6.axX, { "class": "ax" }); s.dataset.plot = h - Tp - Bt; s.dataset.pw = w - L - R;
    var ends = [[5, "rgba(255,255,255,.7)", "5 4", c6.lines[0], "ax"], [6, "#ed1c2a", "", c6.lines[1], "red"]].map(function (a) {
      var d = "", pen = false, last = 0; ser.forEach(function (r) { if (r[a[0]] == null) { pen = false; return; } d += (pen ? "L" : "M") + X(r[0]).toFixed(1) + " " + Y(r[a[0]]).toFixed(1); pen = true; last = r[a[0]]; });   // 빈 칸(측정 누락)에서 선을 끊는다
      sv("path", { d: d, fill: "none", stroke: a[1], "stroke-width": 2, "stroke-dasharray": a[2] }, s); var sp = a[3].lastIndexOf(" "); return { y: Y(last), t: nar && a[3].length > 8 ? [a[3].slice(0, sp), a[3].slice(sp + 1)] : [a[3]], c: a[4] }; });
    ends.sort(function (a, b) { return a.y - b.y; }); ends[0].y = Math.max(Tp + 12, ends[0].y); ends[1].y = Math.min(h - Bt - 6 - (ends[1].t.length - 1) * 16, Math.max(ends[0].y + 2 + 16 * ends[0].t.length, ends[1].y)); ends[0].y = Math.min(ends[0].y, ends[1].y - 2 - 16 * ends[0].t.length);   // 선 끝 이름이 서로·가로축과 겹치지 않게
    ends.forEach(function (e) { e.t.forEach(function (t, k) { txt(s, w - R + 8, e.y + 5 + k * 16, t, { "class": e.c }); }); });
  }
  enter[6] = function () { selPt(pt6); drawTl(); if (has3D) S3.hold = dr6; };

  // ---------- 07 직접 해보기: 시간 슬라이더(60초 간격 표본). 주인공 = 학습 때 못 본 입력 수 ----------
  var c7 = C.ch7, ROWS = T7.rows, COL = {}, tI = 0, sl = $("#tSlider"); T7.cols.forEach(function (c, i) { COL[c] = i; });
  function idxOf(t) { return Math.max(0, Math.min(ROWS.length - 1, Math.round(t / T7.slider.step_sec))); }  // 범위 밖 값은 양 끝으로 막는다
  sl.max = ROWS.length - 1; $("#badge7").textContent = C.tag[7]; set("#lead7", c7.lead); set("#sl7n", c7.slider); set("#help7", c7.help);
  ["r1n", "r2n", "r3n", "r4n"].forEach(function (id, i) { set("#" + id, c7.rows[i]); }); set("#r1x", c7.rowNote[0]); set("#r3x", c7.rowNote[2]); set("#r4x", c7.rowNote[3]);
  set("#gAt", c7.gA.title); set("#gAx", c7.gA.auxNote); $("#gAn").innerHTML = gi(fill(c7.cutNote[0]), fill(c7.cutNote.slice(1).join(" ") + " " + c7.gA.note, false)); set("#gBt", c7.gB.title); set("#gBn", c7.gB.note); $("#src7").textContent = T7.source;
  (function () {  // 트랙 위 구간 띠(G_SPLIT) + 이름
    var tm = T7.slider.max, segs = [["s-fit", SP.fit, fill(c7.band.fit)], ["s-purge", SP.val_purge, fill(c7.band.purge)], ["s-val", SP.val_eval, c7.band.val], ["s-purge", SP.test_purge, ""], ["s-test", [SP.test_eval[0], tm], c7.band.test]], h = "", n = "";
    segs.forEach(function (s) { var a = s[1][0] / tm * 100, b = (Math.min(tm, s[1][1] + 1) - s[1][0]) / tm * 100; h += '<i class="' + s[0] + '" style="width:' + b + '%"' + (s[0] === "s-fit" ? ' data-tip="' + c7.bandTip + '"' : "") + "></i>"; if (s[2] && s[0] !== "s-purge") n += '<span style="left:' + a + '%">' + s[2] + "</span>"; });
    $("#band7").innerHTML = h; $("#bandn7").innerHTML = n;
  })();
  // ---------- 07 경보 패널(고도화. 12 지침 5~7절, 03 결정 27·28·31). 판정 값·경계는 G_ALARM7 그대로다(관리도 규칙, 모델 판정 아님). 여기서는 고르고 칠하기만 한다 ----------
  var AL = W.G_ALARM7, ca = c7.alarm, AC = {}, AP = {}, tab7 = "g", selP = null, hw = false, lineP, snd = false, ac = null, beeps = [], beepT = 0, numsK = "", quiet7 = false;
  AL.cols.forEach(function (c, i) { AC[c] = i; }); AL.points.forEach(function (p) { AP[p.point] = p; });
  if (AL.rows.length !== ROWS.length || AL.rows.some(function (r, i) { return r[AC.t] !== ROWS[i][COL.t]; })) console.error("G_ALARM7.rows와 G_TRY7.rows의 시각이 다르다");
  // 상태 아이콘(모양 4가지 + 값 없음). 바깥 모양 = 상태 색, 안 기호 = #000. 색 바탕 위(on)에서는 바깥 모양을 #000 선으로 그린다
  var ICO = ['<circle cx="12" cy="12" r="11"/><path d="M7 12.5l3.5 3.5 6.5-7.5"/>', '<path d="M12 1 23 12 12 23 1 12z"/><path d="M12 6.5v7M12 17v.6"/>', '<path d="M12 1.5 23 22H1z"/><path d="M12 9.5v6M12 18.4v.6"/>', '<path d="M7.4 1h9.2L23 7.4v9.2L16.6 23H7.4L1 16.6V7.4z"/><path d="M8 8l8 8M16 8l-8 8"/>'];
  function ico(st, px, on) { return '<svg class="ic7 ' + (st == null ? "n" : "s" + st) + (on ? " on" : "") + '" viewBox="0 0 24 24" width="' + px + '" height="' + px + '" aria-hidden="true">' + (st == null ? '<circle cx="12" cy="12" r="10"/><path d="M7 12h10"/>' : ICO[st]) + "</svg>"; }
  function stName(s) { return s == null ? ca.none : AL.states[s]; }
  function stCol(s) { return s == null ? "" : ' style="color:var(--a' + s + ')"'; }
  function rep(s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return k in o ? o[k] : m; }); }
  function at7(t, ss) { var s = t + M.h_sec + (ss || 0); return Math.floor(s / 60) + ":" + ("0" + s % 60).slice(-2); }   // 측정 시각 = 슬라이더 시각 + 60초에 재기 시작(분:초). 결정 32-③
  function mt(s, t) { return s.replace(/\{m\}:(\d\d)/g, function (x, ss) { return at7(t, +ss); }); }   // 문구의 "{m}:00" → 측정 시각(+SS초). 정수 분이 아니어도 분:초 그대로 나온다
  // 화면 숫자(d28·한계 줄)는 G_ALARM7에서 센다. html_plan/14_김파고_비판반영값.md 값과 다르면 콘솔 오류
  (function () {
    var f = [0, 0], a = [0, 0], V = W.V;
    AL.rows.forEach(function (r, i) { var s = r[AC.line_state], p = ROWS[i][COL.part], c = p === "fit" ? f : p === "val" || p === "test" ? a : null; if (c && s != null) { c[0]++; if (s === 3) c[1]++; } });
    V.aFitN = f[0]; V.aFitRisk = f[1]; V.aFitPct = Math.round(f[1] / f[0] * 100); V.aAftN = a[0]; V.aAftRisk = a[1]; V.aAftPct = Math.round(a[1] / a[0] * 100);
    V.aRows = AL.rows.length; V.aChg = AL.history.rows.filter(function (h, i) { return i > 0; }).length; V.aRiskIn = AL.history.rows.filter(function (h, i) { return i > 0 && h[2] === 3; }).length;
    var got = [V.aFitN, V.aFitRisk, V.aFitPct, V.aAftN, V.aAftRisk, V.aAftPct, V.aRows, V.aChg, V.aRiskIn].join(), exp = "139,59,42,80,68,85,235,65,16";
    if (got !== exp || AL.history.rows[0][0] !== 0 || AL.history.rows[0][1] != null) console.error("7장 경보 숫자가 html_plan/14 값과 다르다: " + got + " ≠ " + exp);
  })();
  function mm(v) { return v.toFixed(3); }   // 경계가 소수 셋째 자리라 값도 셋째 자리까지(둘째 자리로 줄이면 경계와 값의 크기가 뒤집혀 보이는 칸이 생긴다)
  set("#tabAt", ca.tabs[0]); set("#tabG", ca.tabs[1]); $("#basis7").innerHTML = ca.basis.map(function (a, n) { return '<span class="r' + n + '">' + fill(a[0]) + (n ? "" : '<i class="s10">' + ca.basisS + "</i>") + '</span><i class="sp">' + a[1] + '</i><span class="r' + n + '">' + (n ? gi(fill(a[2]), ca.sigmaTip) : fill(a[2])) + "</span>"; }).join("<br>");
  $("#d28").innerHTML = [fill(ca.d28[0]), gi(fill(ca.d28[1]), ca.d28[2]), gi(fill(ca.d28[3]), ca.d28[4] + " " + ca.d28[5])].join(" "); $("#rng7").innerHTML = gi(fill(ca.range[0]), ca.range[1]); set("#hlim", ca.limit.join(" ")); set("#histBtn", ca.histBtn); set("#hcap", ca.hcap); set("#hnote", ca.hnote);
  $("#src7").textContent = T7.source + ca.srcPre + AL.source.replace(/^출처:\s*/, "");
  $("#chips7").innerHTML = AL.point_order.map(function (p) { return '<button type="button" data-p="' + p + '" aria-pressed="false"></button>'; }).join("");
  $("#nums7").innerHTML = W.G_POINTS.map(function (p) { return "<span" + (p.eligible ? "" : ' class="ex"') + ">" + p.point + "</span>"; }).join("");
  (function () {   // 슬라이더 아래 상태 띠: 235칸을 라인 상태 색으로(값 없음 = 흰 .1)
    var n = AL.rows.length - 1; $("#st7").style.background = "linear-gradient(90deg," + AL.rows.map(function (r, i) { var s = r[AC.line_state]; return (s == null ? "rgba(255,255,255,.1)" : "var(--a" + s + ")") + " " + Math.max(0, (i - .5) / n * 100).toFixed(3) + "% " + Math.min(100, (i + .5) / n * 100).toFixed(3) + "%"; }).join(",") + ")";
  })();
  function hkind(h) { return h[2] == null ? 3 : h[1] == null ? (h[0] ? 4 : 5) : h[2] > h[1] ? 0 : h[2] > 0 ? 1 : 2; }   // 0 나빠짐 / 1 나아짐(아직 정상 아님) / 2 정상 복귀 / 3 값 없음 / 4 값 다시 생김 / 5 시작(첫 줄). html_plan/14 4절
  function updAlarm(i) {
    var r = AL.rows[i], ln = r[AC.line_state], wp = r[AC.worst_point], per = r[AC.per_point], tn = r[AC.t], o;
    $("#ban7").hidden = quiet7 || ln !== 3;   // 위험 배너는 탭과 상관없이 위험일 때 늘 보인다(자동 재생 슬라이더 이동 중만 빼고)
    if (ln === 3) { o = { p: wp, v: mm(r[AC.worst_value]), lim: mm(r[AC.worst_limit]), at: at7(tn) }; $("#ban7i").innerHTML = ico(3, 24, true); $("#ban7t").textContent = nb(rep(mt(ca.banner, tn), o)); $("#ban7s").textContent = nb(rep(mt(ca.bannerS, tn), o)); }
    $("#tabChip").style.visibility = quiet7 ? "hidden" : ""; if (!quiet7) $("#tabChip").innerHTML = ico(ln, 18) + "<span" + stCol(ln) + ">" + stName(ln) + "</span>";
    var ls = $("#ls7"); ls.className = "ls7" + (ln == null ? " none" : ""); ls.style.background = ln == null ? "" : "var(--a" + ln + ")"; ls.innerHTML = ico(ln, 28, true) + "<span>" + stName(ln) + "</span>";
    $("#lsd7").innerHTML = ca.desc.map(function (s) { return fill(rep(s, { min: tn / 60, at: at7(tn) })); }).join("<br>");
    $$("#chips7 button").forEach(function (b, j) { var p = AL.point_order[j], st = per[j][2]; b.innerHTML = ico(st, 18) + "<span>" + rep(ca.pt, { p: p }) + '</span><span class="sx"' + stCol(st) + ">" + stName(st) + "</span>"; b.setAttribute("aria-pressed", p === selP); });
    var sp = selP != null ? selP : wp, s7 = $("#sel7"); s7.hidden = sp == null;   // 고른 지점이 없으면 가장 나쁜 지점을 보여 준다
    if (sp != null) { var v = per[AL.point_order.indexOf(sp)][0], bd = AP[sp].bands[AL.states[3]]; s7.textContent = nb(v == null ? rep(ca.selNone, { p: sp }) : rep(ca.sel, { p: sp, v: mm(v), lo: mm(bd[0]), hi: mm(bd[1]) })); }
    var last = AL.history.rows.filter(function (h) { return h[0] <= tn; }).pop();
    $("#hist1").textContent = last ? nb(rep(mt(hkind(last) === 5 ? ca.histFirst : last[3] == null ? ca.histNone : ca.hist, last[0]), { first: ca.first, min: last[0] / 60, at: at7(last[0]), from: stName(last[1]), to: stName(last[2]), kind: ca.kinds[hkind(last)], p: last[3] })) : ca.histEmpty;
    if (hw) drawHist(); paint3d();
    // 경보음: 위험이 아니던 상태(값 없음 포함)에서 위험으로 새로 들어갈 때 1번. 자동 재생 중과 소리 꺼짐에서는 내지 않는다
    if (ln === 3 && lineP !== 3 && lineP !== undefined && snd && !playing) beep(tn);
    lineP = ln; if (opsReady && opLink) opsSync();   // 2장이 7장 판정을 따르는 중이면 현장도 같이 바뀐다
  }
  function quietOff() { if (quiet7) { quiet7 = false; updAlarm(tI); } }
  function paint3d() { if (!has3D || tab7 !== "a" || cur !== 7) return; var r = AL.rows[tI]; S3.alarmSet(r[AC.per_point].map(function (q) { return q[2]; }), r[AC.line_state], r[AC.worst_point], selP); }
  function selAl(p) { selP = selP === p ? null : p; updAlarm(tI); }
  // 탭: 경보 탭이 숨겨져 있을 때는 작은 3D를 그리지 않는다(S3.detach)
  function showTab(k) {
    tab7 = k; $("#tabA").setAttribute("aria-selected", k === "a"); $("#tabG").setAttribute("aria-selected", k === "g"); $("#pgA").hidden = k !== "a"; $("#pgG").hidden = k !== "g"; if (hw) hist7(false);
    if (cur !== 7) return; if (k === "g") { if (has3D) S3.detach(); drawG(); } else if (has3D) { S3.attach($("#a3d .stage"), "alarm"); paint3d(); }
  }
  // 지점 번호 줄: 3D 점 15개의 화면 x에 맞춘다(3D가 없으면 같은 간격)
  (function nl() {
    requestAnimationFrame(nl); if (tab7 !== "a" || cur !== 7 || hw) return;   // 서랍이 열려 3D를 안 그릴 때는 번호 자리를 건드리지 않는다
    var sp = $$("#nums7 span"), w = $("#nums7").clientWidth, xs = has3D && S3._.mode() === "alarm" ? S3.alarmPx() : sp.map(function (e, n) { return Math.round((n + .5) / sp.length * w); }), k = xs.join();
    if (k !== numsK) { numsK = k; sp.forEach(function (e, n) { e.style.left = xs[n] + "px"; }); }
  })();
  // 이력 서랍: 지금 슬라이더 시각까지의 행만, 최신이 위. 위 가로 줄 = 바뀐 시점의 점(색 = 바뀐 뒤 상태)
  function hist7(on) { hw = on; $("#hw7").hidden = !on; $("#nums7").style.visibility = on ? "hidden" : ""; $("#histBtn").setAttribute("aria-expanded", on); if (has3D) S3.hold = on && cur === 7; if (on) drawHist(); }
  function drawHist() {
    var tn = AL.rows[tI][AC.t], tm = T7.slider.max, rows = AL.history.rows.filter(function (h) { return h[0] <= tn; }), s = $("#hdots"), w = s.clientWidth || 480, X = function (t) { return 8 + t / tm * (w - 16); };
    s.innerHTML = ""; s.setAttribute("viewBox", "0 0 " + w + " 24"); s.setAttribute("aria-label", fill(ca.hcap, false)); sv("line", { x1: 8, y1: 12, x2: w - 8, y2: 12, stroke: "rgba(255,255,255,.3)" }, s);
    rows.forEach(function (h) { sv("circle", { cx: X(h[0]), cy: 12, r: 4, style: h[2] == null ? "fill:#000;stroke:rgba(255,255,255,.5)" : "fill:var(--a" + h[2] + ")" }, s); });
    sv("line", { x1: X(tn), y1: 2, x2: X(tn), y2: 22, stroke: "#fff" }, s);
    $("#htb").innerHTML = "<tr>" + ca.th.map(function (t, i) { return "<th" + (i % 3 ? "" : ' class="r"') + ">" + t + "</th>"; }).join("") + "</tr>" + rows.slice().reverse().map(function (h) {
      return "<tr" + (h[0] === tn ? ' class="now"' : "") + '><td class="r">' + at7(h[0]) + '</td><td><span class="ch7">' + (hkind(h) === 5 ? ca.first + " · " : ico(h[1], 18) + stName(h[1]) + " → ") + ico(h[2], 18) + stName(h[2]) + "</span></td><td>" + ca.kinds[hkind(h)] + '</td><td class="r">' + (h[3] == null ? "—" : h[3]) + "</td></tr>"; }).join("");
  }
  // 소리: 기본 꺼짐. 사용자의 첫 조작(자동 재생 단추·소리 단추는 빼고) 때 한 번만 켠다. 그 뒤로는 단추로만 바뀐다(끄면 다시 자동으로 켜지지 않는다)
  function sndSet(on) {
    snd = on; var b = $("#snd7"); b.setAttribute("aria-pressed", on); b.setAttribute("aria-label", ca.sndAria[+on]); $("#snd7t").textContent = ca.snd[+on]; $("#snd7s").textContent = ca.sndS[+on];
    if (on) try { ac = ac || new (W.AudioContext || W.webkitAudioContext)(); if (ac.state === "suspended") ac.resume(); } catch (e) { ac = null; }
  }
  function first(e) {
    if (!e.isTrusted || e.target === autoBtn || e.target === introAuto) return; W.removeEventListener("pointerdown", first, true); W.removeEventListener("keydown", first, true);
    if (!(e.target.closest && e.target.closest("#snd7"))) sndSet(true);   // 첫 조작이 소리 단추면 단추가 켠다
  }
  W.addEventListener("pointerdown", first, true); W.addEventListener("keydown", first, true); sndSet(false);
  // 사각파 880 Hz 0.15초 → 0.08초 쉼 → 660 Hz 0.15초, 음량 0.2, 앞뒤 10ms 페이드. 1번만 내고 반복하지 않는다. 화면 글 "경보음 1회"를 2초 같이 띄운다
  function beep(t) {
    beeps.push(t); var e = $("#beep7"), wide; e.textContent = ca.beep; e.hidden = false; wide = getComputedStyle(e).display === "none";   // 넓은 화면: 배너 옆 글 대신 소리 단추 글을 2초 바꾸고, 숨긴 aria-live 글로 읽어 준다
    if (wide) { $("#snd7t").textContent = ca.beep; $("#beepL").textContent = ca.beep; }
    clearTimeout(beepT); beepT = setTimeout(function () { e.hidden = true; $("#snd7t").textContent = ca.snd[+snd]; $("#beepL").textContent = ""; }, 2000);
    if (!ac) return; if (ac.state === "suspended") ac.resume(); var t0 = ac.currentTime + .02;
    [[880, 0], [660, .23]].forEach(function (a) { var o = ac.createOscillator(), g = ac.createGain(), s = t0 + a[1]; o.type = "square"; o.frequency.value = a[0]; g.gain.setValueAtTime(0, s); g.gain.linearRampToValueAtTime(.2, s + .01); g.gain.setValueAtTime(.2, s + .14); g.gain.linearRampToValueAtTime(0, s + .15); o.connect(g); g.connect(ac.destination); o.start(s); o.stop(s + .16); });
  }
  // 자동 재생 4칸(12 지침 7-6, 값을 보기 전에 정한 규칙): 학습(fit) 칸을 앞에서부터 보며 라인 상태 0 → 1 → 2 → 3을 이 순서로 처음 만나는 칸. 못 찾으면 처음 나오는 0과 3
  function alSeq() {
    var need = 0, seq = [], f0 = -1, f3 = -1;
    AL.rows.forEach(function (r, i) { if (ROWS[i][COL.part] !== "fit") return; var s = r[AC.line_state]; if (s === 0 && f0 < 0) f0 = i; if (s === 3 && f3 < 0) f3 = i; if (need < 4 && s === need) { seq.push(i); need++; } });
    return need === 4 ? seq : [f0, f3].filter(function (i) { return i >= 0; });
  }
  $("#tabA").addEventListener("click", function () { showTab("a"); }); $("#tabG").addEventListener("click", function () { showTab("g"); });
  $("#snd7").addEventListener("click", function () { sndSet(!snd); }); $("#histBtn").addEventListener("click", function () { hist7(!hw); }); $("#hw7x").addEventListener("click", function () { hist7(false); });
  $("#chips7").addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) selAl(+b.dataset.p); });

  function setT(i) {
    tI = i = Math.max(0, Math.min(ROWS.length - 1, i | 0)); sl.value = i; sl.style.setProperty("--p", (i / (ROWS.length - 1) * 100) + "%");
    var r = ROWS[i], out = r[COL.n_out], part = r[COL.part], per = r[COL.persist_p0], yr = r[COL.y_p0];
    $("#sl7v").textContent = (r[COL.t] / 60) + "분"; sl.setAttribute("aria-valuetext", (r[COL.t] / 60) + "분");
    $("#rOut").textContent = out; $("#rOutU").textContent = "개 / " + M.n_inputs + "개";
    var ch = $("#rChip"); ch.textContent = out ? c7.chipOut : c7.chipIn; ch.classList.toggle("out", out > 0);
    $("#rGrp").textContent = nb(c7.grp[0] + " " + r[COL.n_out_raw] + " · " + c7.grp[1] + " " + r[COL.n_out_proc] + " · " + c7.grp[2] + " " + r[COL.n_out_comb]);
    $("#rPart").textContent = c7.part[part];
    $("#rPred").textContent = r[COL.pred_p0].toFixed(2) + " mm"; $("#rBase").innerHTML = "<span class='nw'>· " + (yr == null ? (i === ROWS.length - 1 ? c7.noRealEnd : c7.noReal) : c7.real + " " + yr.toFixed(2) + " mm") + " ·</span> <span class='nw'>" + (per == null ? c7.noBase : c7.base + " " + per.toFixed(2) + " mm") + "</span>";   // 세 값 모두 10초 평균
    $("#rTail").textContent = part === "fit" ? c7.fitTail : c7.tail;
    moveG(); updAlarm(i);
  }
  sl.addEventListener("input", function () { setT(+sl.value); });
  var GA = null, GB = null;
  // 그래프 안 이름표: #000 바탕(여백 2px 4px) 위에 글자. top()이 선·현재 위치 선보다 위층으로 올린다(점은 맨 위)
  function tag(s, x, y, t, a) { var e = txt(s, x, y, t, a), b = e.getBBox(), g = sv("g", {}, s); sv("rect", { x: b.x - 4, y: b.y - 2, width: b.width + 8, height: b.height + 4, fill: "#000" }, g); g.appendChild(e); return g; }
  function top(s, d) { $$("g", s).forEach(function (g) { s.appendChild(g); }); s.appendChild(d); }
  function axes(s, w, h, L, Bt, ylab, xlab, X, Y, yt) {
    sv("line", { x1: L, y1: h - Bt, x2: w - 8, y2: h - Bt, stroke: "rgba(255,255,255,.5)" }, s); yt.forEach(function (v) { txt(s, L - 6, Y(v) + 5, String(v), { "text-anchor": "end" }); sv("line", { x1: L, y1: Y(v), x2: w - 8, y2: Y(v), stroke: "rgba(255,255,255,.1)" }, s); });
    [0, 60, 120, 180, 234].forEach(function (m) { if (m * 60 <= T7.slider.max) txt(s, X(m * 60), h - Bt + 16, String(m), { "text-anchor": "middle" }); });
    txt(s, 0, 14, fill(ylab, false), { "class": "ax" }); txt(s, L, h - 2, fill(xlab, false), { "class": "ax" });
  }
  function drawG() {
    var tm = T7.slider.max;
    [["#gA", 0], ["#gB", 1]].forEach(function (g) {
      var s = $(g[0]), w = s.clientWidth, h = s.clientHeight; if (!w || !h) return; s.innerHTML = ""; s.setAttribute("viewBox", "0 0 " + w + " " + h);
      var L = 46, Bt = 34, Tp = 24, X = function (t) { return L + t / tm * (w - L - 12); };
      if (!g[1]) {   // 위: 못 본 입력 수 막대(범위 고정, 0에서 시작) / 아래 띠: 범위를 매초 넓힐 때 60초 중 범위 밖 초 수(자체 축 0~60, 보조라 흐리게)
        var SH = 24, hb = h - Bt - SH - 14, Y = function (v) { return Tp + (mx - v) / mx * (hb - Tp); }, YS = function (v) { return h - Bt - v / 60 * SH; }, bw = Math.max(1, (w - L - 12) / ROWS.length - .6);
        axes(s, w, h, L, Bt, c7.gA.y, c7.gA.x, X, Y, [0, Math.round(mx / 2), mx]); sv("line", { x1: L, y1: hb, x2: w - 8, y2: hb, stroke: "rgba(255,255,255,.5)" }, s);
        ROWS.forEach(function (r) { if (r[COL.n_out]) sv("rect", { x: X(r[COL.t]) - bw / 2, y: Y(r[COL.n_out]), width: bw, height: hb - Y(r[COL.n_out]), fill: "rgba(255,255,255,.6)" }, s); });
        sv("line", { x1: X(SP.fit[1]), y1: Tp, x2: X(SP.fit[1]), y2: h - Bt, stroke: "rgba(255,255,255,.5)", "stroke-dasharray": "3 3" }, s);
        tag(s, X(SP.fit[1]) - 6, Tp + 14, fill(c7.band.fit), { "text-anchor": "end", "class": "ax" }); var fz = tag(s, X(SP.fit[1] / 2), hb - 8, c7.fitZero, { "text-anchor": "middle", "class": "ax" }), cut = c7.fitZero.indexOf("(");
        if (cut > 0 && fz.getBBox().width > X(SP.fit[1]) - L - 8) { s.removeChild(fz); tag(s, X(SP.fit[1] / 2), hb - 28, c7.fitZero.slice(0, cut), { "text-anchor": "middle", "class": "ax" }); tag(s, X(SP.fit[1] / 2), hb - 8, c7.fitZero.slice(cut), { "text-anchor": "middle", "class": "ax" }); }   // 학습 구간 폭보다 길면 괄호 앞에서 두 줄로(세로축 눈금을 가리지 않게)
        tag(s, w - 12, 14, c7.gA.lines[0], { "text-anchor": "end", "class": "ax" });   // 막대 이름은 축 이름 줄 오른쪽(막대 위)
        var t0 = T7.summary.cut_test.T_range_min[0] * 60, e1 = [], e2 = [];   // 처음 몇 분(끊는 시점 검사를 시작한 시각 앞)은 이력이 짧아 더 흐리게
        ROWS.forEach(function (r) { var q = X(r[COL.t]).toFixed(1) + "," + YS(r[COL.new_extreme_sec]).toFixed(1); if (r[COL.t] <= t0) e1.push(q); if (r[COL.t] >= t0) e2.push(q); });
        sv("polyline", { points: e1.join(" "), fill: "none", stroke: "rgba(255,255,255,.25)", "stroke-width": 1.5 }, s); sv("polyline", { points: e2.join(" "), fill: "none", stroke: "rgba(255,255,255,.5)", "stroke-width": 1.5 }, s);
        txt(s, L - 6, YS(60) + 5, "60초", { "text-anchor": "end" }); txt(s, L - 6, YS(0) + 5, "0", { "text-anchor": "end" }); tag(s, X(t0) + 6, YS(60) + 4, c7.gA.short, { "class": "ax" }); tag(s, w - 12, YS(60) + 4, c7.gA.lines[1], { "text-anchor": "end", "class": "ax" });   // 띠 그래프 자체 축: 0~60초
        GA = { X: X, Y: Y, m: sv("line", { y1: Tp, y2: h - Bt, stroke: "#ed1c2a", "stroke-width": 2 }, s), d: sv("circle", { r: 5, fill: "#ed1c2a" }, s) }; top(s, GA.d);
      } else {       // 지점 0, 세 값 모두 10초 평균: 예측(학습에 쓴 구간은 회색, 그 뒤는 빨강) + 직전 값 유지(속 빈 고리) + 실제(흰 점)
        var vs = []; ROWS.forEach(function (r) { [COL.pred_p0, COL.persist_p0, COL.y_p0].forEach(function (c) { if (r[c] != null) vs.push(r[c]); }); }); vs.sort(function (a, b) { return a - b; });
        var lo = Math.floor(vs[Math.round(.01 * (vs.length - 1))] * 10) / 10, hi = Math.ceil(vs[Math.round(.99 * (vs.length - 1))] * 10) / 10 /* 세로축 = 세 값의 1~99% 범위(0.1mm로 넓힘). 밖으로 나간 값(1초 튐이 섞인 칸)은 점 대신 축 끝에 ▲·▼와 값 */, Y2 = function (v) { return Tp + (hi - v) / (hi - lo) * (h - Tp - Bt); };
        axes(s, w, h, L, Bt, c7.gB.y, c7.gB.x, X, Y2, [lo, +((lo + hi) / 2).toFixed(2), hi]);
        var pf = [], pa = [], pp = [], py = []; ROWS.forEach(function (r) { var q = X(r[COL.t]).toFixed(1) + "," + Y2(r[COL.pred_p0]).toFixed(1); if (r[COL.part] === "fit") pf.push(q); else pa.push(q); if (r[COL.persist_p0] != null) pp.push([X(r[COL.t]), Y2(r[COL.persist_p0]), r[COL.persist_p0]]); if (r[COL.y_p0] != null) py.push([X(r[COL.t]), Y2(r[COL.y_p0]), r[COL.y_p0]]); });
        var offs = [], off = function (p, nm) {   // 축 밖 값: 점 대신 이름표("▲ 계열 값 · 축 밖"). 같은 값이 가까이(40px) 있으면 이름표 하나에 계열 이름을 같이 적는다
          if (p[2] <= hi && p[2] >= lo) return false; var up = p[2] > hi, v = p[2].toFixed(2), o = offs.filter(function (q) { return q.up === up && q.v === v && Math.abs(q.x - p[0]) <= 40; })[0];
          if (!o) offs.push(o = { x: p[0], up: up, v: v, n: [] }); if (o.n.indexOf(nm) < 0) o.n.push(nm); return true; };
        py.forEach(function (p) { if (!off(p, c7.gB.lines[2])) sv("circle", { cx: p[0], cy: p[1], r: 1.6, fill: "#fff" }, s); });
        pp.forEach(function (p) { if (!off(p, c7.gB.lines[1])) sv("circle", { cx: p[0], cy: p[1], r: 3, fill: "none", stroke: "rgba(255,255,255,.7)" }, s); });
        sv("polyline", { points: pf.join(" "), fill: "none", stroke: "rgba(255,255,255,.5)", "stroke-width": 2 }, s); sv("polyline", { points: pf.slice(-1).concat(pa).join(" "), fill: "none", stroke: "#ed1c2a", "stroke-width": 2 }, s);
        tag(s, L + 8, Tp + 14, c7.gB.fit, { "class": "ax" }); tag(s, w - 12, Tp + 14, c7.gB.lines[0], { "text-anchor": "end", "class": "red" });
        offs.forEach(function (o) { txt(s, o.x, o.up ? Tp + 12 : h - Bt - 2, o.up ? "▲" : "▼", { "text-anchor": "middle", "class": "nm" }); });   // 축 끝에 표시만, 이름은 축 이름 줄 오른쪽(그래프 밖)에
        // shortcut: 축 밖 이름표를 한 줄에 이어 적는다(지금 데이터는 1건). 여러 건이 되면 줄을 나눠야 한다
        if (offs.length) txt(s, w - 12, 14, offs.map(function (o) { return (o.up ? "▲ " : "▼ ") + o.n.join("·") + " " + o.v; }).join(", ") + " · " + c7.gB.off, { "text-anchor": "end", "class": "nm" });
        tag(s, X(SP.fit[1]) - 8, h - Bt - 6, "● " + c7.gB.lines[2], { "text-anchor": "end", "class": "nm" });   // 이름 둘은 점이 없는 아래 줄에
        var pl7 = tag(s, w - 12, h - Bt - 6, "○ " + c7.gB.lines[1], { "text-anchor": "end", "class": "ax" });
        GB = { X: X, Y: Y2, lab: pl7, lx: w - 12, lw: pl7.getBBox().width, m: sv("line", { y1: Tp, y2: h - Bt, stroke: "#ed1c2a", "stroke-width": 2 }, s), d: sv("circle", { r: 5, fill: "#ed1c2a" }, s) }; top(s, GB.d);
      }
    });
    moveG();
  }
  function moveG() { var r = ROWS[tI]; [[GA, r[COL.n_out]], [GB, r[COL.pred_p0]]].forEach(function (a) { if (!a[0]) return; var x = a[0].X(r[COL.t]); a[0].m.setAttribute("x1", x); a[0].m.setAttribute("x2", x); a[0].d.setAttribute("cx", x); a[0].d.setAttribute("cy", a[0].Y(a[1])); if (a[0].lab) a[0].lab.setAttribute("transform", "translate(" + (x > a[0].lx - a[0].lw - 8 && x < a[0].lx + 8 ? x - 8 - a[0].lx : 0) + ",0)"); }); }
  setT(idxOf(T7.slider.default_t));
  enter[7] = function () { drawG(); paint3d(); };

  // ---------- 02 현장 운영(v6): 운전 상태 3종 + 작업자 6역할. 작업자·대응은 설명용 예시이고, 상태는 ① 사용자가 고른 예시 시나리오 ② 7장 판정(G_ALARM7 라인 상태, 관리도 규칙) 둘 중 하나다 ----------
  // ②에서도 여기서 다시 판정하지 않는다: 슬라이더 시각의 line_state를 읽어 정상 → 정상 가동, 주의·경고 → 주의, 위험 → 이상 대응, 값 없음 → 정상 가동으로 옮기기만 한다. 대상 구역은 측정 구역 ⑥으로 고정
  var OP = C.ops, opMode = 0, opLink = false, crewI = -1, opsReady = false, opLook = "", ZNO = "①②③④⑤⑥⑦", oSeg = $("#opsSeg"), oLink = $("#opsLink"), crewBox = $("#crew"), MI = [0, 1, 3];   // MI = 운전 상태 → 아이콘 모양(정상·주의·위험과 같은 모양)
  $("#opsCap").textContent = OP.cap; oSeg.innerHTML = OP.modes.map(function (t, i) { return '<button type="button" class="btn sm" data-m="' + i + '" aria-pressed="false">' + ico(MI[i], 18) + "<span>" + t + "</span></button>"; }).join("");
  oLink.textContent = OP.link; oLink.dataset.tip = OP.linkTip;
  crewBox.innerHTML = OP.crew.map(function (c, i) { return '<button type="button" data-w="' + i + '" aria-pressed="false"><span class="ci"></span><span>' + c.short + "</span></button>"; }).join("");
  function opsState() {   // mode: 0 정상 가동 / 1 주의 / 2 이상 대응 / -1 값 없음(사후 판정 재생에서 실측이 없는 시각. 정상으로 치지 않는다)
    if (opLink) { var r = AL.rows[tI], ln = r[AC.line_state]; return { link: true, ln: ln, mode: ln == null ? -1 : ln === 0 ? 0 : ln === 3 ? 2 : 1, zone: 5, wp: r[AC.worst_point], t: r[AC.t] }; }
    return { link: false, mode: opMode, zone: zoneI >= 0 ? zoneI : 5 };
  }
  function opsStrip(st) {
    var z = C.zones[st.zone];
    if (!st.link) return '<p class="l1">' + ico(MI[st.mode], 22) + "<b>" + OP.modes[st.mode] + '</b></p><p class="osrc">' + OP.src[0] + '</p><p class="l2">' + nb(st.mode ? rep(OP.stat[st.mode], { z: ZNO[st.zone] + " " + z.tab, sign: z.sign }) : OP.stat[0]) + "</p>";
    var no = st.mode < 0;
    return '<p class="l1">' + ico(st.ln, 22) + "<b>" + (no ? OP.none : rep(OP.line, { st: stName(st.ln) })) + '</b><span class="stp"><button type="button" data-ot="-1" aria-label="' + OP.step[0] + '">◀</button><button type="button" data-go7="1" aria-label="' + OP.step[2] + '">' + (st.t / 60) + '분</button><button type="button" data-ot="1" aria-label="' + OP.step[1] + '">▶</button></span></p><p class="osrc real">' + OP.src[1] + '</p><p class="l2">' + nb(rep(mt(no ? OP.statN : OP.statL, st.t), { p: st.wp })) +
      '</p><p class="l2"><span>' + gi(no ? OP.respN : rep(OP.resp, { mode: OP.modes[st.mode] }), fill(OP.map, false)) + '</span></p><p class="l2 l3">' + rep(OP.predL, { v: ROWS[tI][COL.pred_p0].toFixed(3) }) + "</p>";
  }
  function crewNow(i, st) {
    var c = OP.crew[i], f = has3D && S3.opsInfo ? S3.opsInfo(i) : null, z = C.zones[st.zone]; var T = function (k) { return fill(c.tasks[k] || c.tasks[0]); }; if (!f) return T(0);
    if (f.act === "hold") return f.eng && i === 5 ? (st.zone === 6 ? OP.acts.door : rep(OP.acts.fix, { z: ZNO[st.zone] + " " + z.tab })) : f.eng && f.own ? rep(OP.acts.hold, { check: z.check }) : T(f.task);
    return f.act === "task" || f.act === "wait" ? T(f.task) : OP.acts[f.act];
  }
  function crewPaint(st) {   // 작업자 단추: 아이콘(순회 = 정상 모양, 점검·출동 = 그 운전 상태 모양) + 지금 하는 일(aria-label)
    $$("button", crewBox).forEach(function (b, i) { var f = has3D && S3.opsInfo ? S3.opsInfo(i) : null, k = f && f.eng && st.mode > 0 ? MI[st.mode] : 0, lab = OP.crew[i].name + ": " + crewNow(i, st); if (b.dataset.k !== String(k)) { b.dataset.k = k; b.firstChild.innerHTML = ico(k, 18); } if (b.getAttribute("aria-label") !== lab) b.setAttribute("aria-label", lab); b.setAttribute("aria-pressed", i === crewI); });
    var cn = $("#crewNow"); if (cn && crewI >= 0) { var t = crewNow(crewI, st); if (cn.textContent !== t) cn.textContent = t; }
  }
  function opsSync() {
    if (!opsReady) return; var st = opsState();
    $$("button", oSeg).forEach(function (b, i) { b.setAttribute("aria-pressed", i === st.mode); b.classList.toggle("auto", st.link); }); oLink.setAttribute("aria-pressed", opLink); $("#opsCap").textContent = st.link ? OP.capL : OP.cap;
    if (has3D && S3.opsSet) { S3.opsSet(st.mode, st.zone, zoneI < 0 && crewI < 0); var lk = st.mode + "/" + st.zone; if (st.mode > 0 && lk !== opLook && cur === 2 && crewI < 0) S3.opsLook(st.zone); opLook = lk; }
    var e = $("#opsSt"); if (e) {
      var html = opsStrip(st), ae = document.activeElement, fk = ae && e.contains(ae) ? (ae.dataset.go7 ? "[data-go7]" : '[data-ot="' + ae.dataset.ot + '"]') : null;   // ◀ ▶를 누른 뒤에도 초점이 그 단추에 남게 한다
      e.className = "ops-st " + (st.mode < 0 ? "mn" : "m" + st.mode) + (st.link ? " real" : ""); if (e._h !== html) { e.innerHTML = e._h = html; if (fk && e.querySelector(fk)) e.querySelector(fk).focus(); }
      if (!zInfo.classList.contains("open")) { zInfo.classList.remove("lk"); if (zInfo.scrollHeight > zInfo.clientHeight + 1) zInfo.classList.add("lk"); }   // 넘치면 위치·경계·동선 줄을 '자세히' 안으로
    } crewPaint(st);
  }
  function setOps(m) { opLink = false; opMode = m; opsSync(); }
  function selCrew(i) {
    if (i < 0 || i === crewI) { if (zoneI >= 0) selZone(zoneI); else selOv(); return; }
    crewI = i; var c = OP.crew[i]; tabsSel(zTabs, -1);   // 작업자를 보는 동안 구역 탭 선택과 구역 고리는 끈다(다시 누르면 보던 구역으로 돌아간다)
    zInfo.innerHTML = '<div class="ops-st" id="opsSt"></div><p class="eye2">' + OP.eye + "</p><h3>" + c.name + '</h3><p class="core">' + fill(c.job) + '</p><dl class="z2 wk"><div><dt>' + OP.now + '</dt><dd id="crewNow"></dd></div><div><dt>' + OP.route + "</dt><dd>" + c.route + '</dd></div></dl><p class="src">' + OP.src2 + "</p>";
    zInfo.classList.remove("open"); if (has3D && cur === 2 && S3.opsFollow) S3.opsFollow(i); opsSync();
  }
  oSeg.addEventListener("click", function (e) { var b = e.target.closest("[data-m]"); if (b) setOps(+b.dataset.m); });
  oLink.addEventListener("click", function () { opLink = !opLink; if (opLink && crewI < 0 && zoneI !== 5) selZone(5); else opsSync(); });
  crewBox.addEventListener("click", function (e) { var b = e.target.closest("[data-w]"); if (b) selCrew(+b.dataset.w); });
  zInfo.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    if (b.dataset.ot) setT(tI + +b.dataset.ot); else if (b.dataset.go7) go(7); else if (b.dataset.node) { go(3); selNode(+b.dataset.node); }
  });
  set("#opsBtn7", OP.to2); $("#opsBtn7").addEventListener("click", function () { opLink = true; go(2); selZone(5); });   // 7장 경보 탭 → 2장(이 시각 판정으로 현장 보기)
  setInterval(function () { if (cur === 2 && opsReady) crewPaint(opsState()); }, 400);
  opsReady = true;

  // ---------- 움직임 끄기/켜기(머리줄 단추). 기본은 켬. OS 설정과 상관없이 사용자가 고르고, 선택은 저장한다. 끄면 3D 흐름·작업자·카메라 비행·장 넘김 효과가 멈춘다 ----------
  var mvBtn = $("#mvBtn"), motion = true; try { motion = localStorage.getItem("glassMotion") !== "0"; } catch (e) {}
  function setMotion(on, save) { motion = on; mvBtn.setAttribute("aria-pressed", on); mvBtn.textContent = C.mv[on ? 0 : 1]; document.body.classList.toggle("still", !on); if (has3D && S3.motion) S3.motion(on); if (save) try { localStorage.setItem("glassMotion", on ? "1" : "0"); } catch (e) {} }
  mvBtn.addEventListener("click", function () { setMotion(!motion, true); }); setMotion(motion);

  // ---------- 주소: #장번호&zone=3&mod=5&explode=1&flow=4&sen=t1&card=3&lane=sup&pt=2&st=4&more=1&t=9600&open=1&play=1&check=1 (캡처·확인용) ----------
  function parseHash() { var h = decodeURIComponent(location.hash.slice(1)).split("&"), o = { n: parseInt(h[0], 10) || 1 }; h.slice(1).forEach(function (kv) { var a = kv.split("="); o[a[0]] = a[1]; }); return o; }
  var H = parseHash();
  selNode(0); selFlow(0); selLearn(0); selPt(0);
  go(H.n, true); opsSync();
  if (H.zone && C.zones[+H.zone - 1]) selZone(+H.zone - 1);
  if (H.ops != null && OP.modes[+H.ops]) setOps(+H.ops);
  if (H.mv != null) setMotion(H.mv !== "0");   // 확인용: mv=0 움직임 끔, mv=1 켬(저장하지 않는다)
  if (H.mod != null && C.nodes3[+H.mod]) selNode(+H.mod);
  if (H.explode) explode(true);
  if (H.sen && C.sensNote[H.sen] != null && H.sen !== "out") selSensor(H.sen);
  if (H.eq && C.equip4[H.eq]) selEquip(H.eq);
  if (H.flow != null && +H.flow >= 0 && +H.flow <= 8) selFlow(+H.flow);
  if (H.card && C.learn5[+H.card - 1]) selLearn(+H.card - 1);
  if (H.lane === "sup" || H.lane === "unsup") setLane(H.lane);
  if (H.pt != null && PTS.some(function (p) { return p.point === +H.pt && p.n_rows; })) selPt(+H.pt);
  if (H.st === "4") drawer6(true);
  if (H.v === "1") { view6 = 1; selPt(pt6); }
  if (H.more) more6(true);
  if (H.it != null && has3D) S3.introFreeze = +H.it;   // 캡처용: 인트로 비행을 그 시각(초)에 세운다
  if (H.t != null && isFinite(+H.t)) setT(idxOf(+H.t));
  if (H.tab === "a" || H.hist) showTab("a");
  if (H.sp != null && AP[+H.sp]) selAl(+H.sp);
  if (H.hist) hist7(true);
  if (H.link) { opLink = true; opsSync(); }   // 2장이 7장 판정(t=초 시각)을 따른다
  if (H.ot != null && has3D && S3.opsSkip) S3.opsSkip(+H.ot);   // 캡처용: 작업자 움직임을 그 초만큼 앞으로
  if (H.crew && OP.crew[+H.crew - 1]) selCrew(+H.crew - 1);
  if (H.open) $$("details", secs[H.n - 1]).forEach(function (d) { d.open = true; });
  if (H.play) play();
  // 검증용: #7&check=1 → 슬라이더 235칸을 차례로 넣고 화면 글자를 읽어 #check에 남긴다(화면 표시 ↔ G_TRY7.rows 대조)
  if (H.check) {
    var out = []; for (var i = -2; i < ROWS.length + 2; i++) { setT(i); out.push({ ask: i, i: tI, min: $("#sl7v").textContent, out: $("#rOut").textContent, chip: $("#rChip").textContent, grp: $("#rGrp").textContent, part: $("#rPart").textContent, pred: $("#rPred").textContent, base: $("#rBase").textContent, tail: $("#rTail").textContent, title: $("#ch7 h2").textContent }); }
    $("#check").textContent = JSON.stringify(out); document.title = "CHECK_DONE"; setT(idxOf(T7.slider.default_t));
  }
  var rz = 0;
  window.addEventListener("resize", function () { clearTimeout(rz); rz = setTimeout(function () { placePager(); if (has3D) { pads(cur); S3.resize(); } drawTl(); drawG(); if (hw) drawHist(); if (cur === 5) selLearn(learnI); }, 150); });
  window.__app = { ops: function () { var st = opsState(); return { link: st.link, mode: st.mode, zone: st.zone, ln: st.ln, crew: crewI, now: OP.crew.map(function (c, i) { return crewNow(i, st); }), d3: has3D && S3.opsDbg ? S3.opsDbg() : null }; }, go: go, play: play, stop: stop, cur: function () { return cur; }, playing: function () { return playing; },
    alarm: function () { return { tab: tab7, t: ROWS[tI][COL.t], line: lineP, snd: snd, ac: ac ? ac.state : null, beeps: beeps.slice(), seq: alSeq().map(function (i) { return ROWS[i][COL.t]; }), kinds: AL.history.rows.reduce(function (a, h) { a[hkind(h)]++; return a; }, [0, 0, 0, 0, 0, 0]) }; } };   // 검증용: 소리 조건·자동 재생 4칸
})();
