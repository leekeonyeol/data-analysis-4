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
    $("#hd").classList.toggle("on", n >= 4);
    quick.classList.toggle("black", n === 4 || n === 5 || n === 7);
    pager.className = "pager" + (n === 1 ? " intro" : n >= 4 ? " low" : "") + (n === 4 || n === 5 || n === 7 ? " lt" : "");
    $(".cur", pager).textContent = String(n).padStart(2, "0");
    if (!playing) $(".bar i", pager).style.width = (n / N * 100) + "%";
    if (has3D) { if (n <= 3) S3.attach($(".stage", secs[n - 1]), $(".stage", secs[n - 1]).dataset.mode); else S3.detach(); }
    if (history.replaceState) history.replaceState(null, "", "#" + n + extraHash());
    if (enter[n]) enter[n](prev);
    if (playing) startChapter(n);
  }
  var extra = "";
  function extraHash() { return extra; }

  // 휠 1번 = 1장(1초 잠금), 3D 위에서도 같다. 확대·축소는 +/− 버튼, Ctrl+휠(노트북 터치패드 핀치도 Ctrl+휠로 온다), 두 손가락 핀치
  window.addEventListener("wheel", function (e) {
    e.preventDefault();
    if (e.ctrlKey) { if (has3D && cur <= 3 && cur > 1) S3.wheel(e.deltaY); return; }
    if (lock || Math.abs(e.deltaY) < 4) return;
    lockFor(); go(cur + (e.deltaY > 0 ? 1 : -1));
  }, { passive: false });
  function lockFor() { lock = true; setTimeout(function () { lock = false; }, 1000); }
  window.addEventListener("keydown", function (e) {
    var t = e.target, k = e.key;
    if (t && t.tagName === "INPUT") return;
    if (k === " " && t && t.tagName === "BUTTON") return;
    if (cur === 5 && (k === "ArrowLeft" || k === "ArrowRight")) { learnGo(learnIdx + (k === "ArrowRight" ? 1 : -1)); e.preventDefault(); return; }
    var to = null;
    if (k === "ArrowDown" || k === "PageDown" || k === " ") to = cur + 1;
    else if (k === "ArrowUp" || k === "PageUp") to = cur - 1;
    else if (k === "Home") to = 1; else if (k === "End") to = N;
    else if (/^[1-7]$/.test(k)) to = +k;
    if (to !== null) { e.preventDefault(); if (lock && (k.indexOf("Arrow") === 0 || k.indexOf("Page") === 0 || k === " ")) return; lockFor(); go(to); }
  });
  window.addEventListener("hashchange", function () { var h = parseHash(); go(h.n); });

  // ---------- 자동 재생 ----------
  var DUR = [10, 14, 10, 12, 10, 8, 9], playing = false, timers = [], chStart = 0, raf = 0;
  var autoBtn = $("#autoBtn"), introAuto = $("#introAuto");
  function setBtn() { [autoBtn, introAuto].forEach(function (b) { b.textContent = playing ? "일시정지" : "자동 재생"; b.setAttribute("aria-pressed", playing); }); }
  function clearT() { timers.forEach(clearTimeout); timers.length = 0; }
  function at(ms, f) { timers.push(setTimeout(f, ms)); }
  function play() { playing = true; setBtn(); go(cur === N ? 1 : cur); }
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
    3: function () { selMod("전체"); at(0, function () { explode(true); }); ["팬", "저압 압축기", "고압 압축기", "연소기", "터빈"].forEach(function (k, i) { at(1500 + i * 1600, function () { selMod(k); }); }); },
    4: function () { FLOW.forEach(function (f, i) { at(i * 2000, function () { selFlow(i); }); }); },
    5: function () { LEARN.forEach(function (f, i) { at(i * 2000, function () { learnGo(i); }); }); },
    6: function () { [-1, 0, 1, 2].forEach(function (c, i) { at(i * 2000, function () { selCard6(c); selP6(i); }); }); },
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
  function chips(list, cls) { return list.map(function (c) { return '<span class="chip' + (cls ? " " + cls : "") + (c.indexOf("없음") >= 0 ? " none" : "") + '">' + c + "</span>"; }).join(""); }
  function selZone(i) {
    zoneTouched = true;
    $$("button", zTabs).forEach(function (b, k) { b.setAttribute("aria-selected", k === i ? "true" : "false"); });
    var z = ZONES[i];
    zInfo.innerHTML = '<p class="eng">ZONE 0' + z.no + " · " + z.eng + "</p><h3>" + z.name + '</h3><div class="chips">' + chips(z.columns) + '</div><p class="d">' + z.desc +
      '</p><p class="f">센서·데이터: ' + z.sensors + (z.failure ? " · " + z.failure : "") + "</p>";
    if (has3D) S3.focusZone(i);
  }
  if (has3D) { S3.onPick = function (i) { if (playing) stop(); selZone(i); }; S3.onUser = function () { if (playing) stop(); }; }
  // 처음 들어오면 기지 전체를 보여 주고 구역 순서를 안내
  function siteSummary() {
    zInfo.innerHTML = '<p class="eng">SITE OVERVIEW</p><h3>구역 7개, 한 바퀴 순환</h3><div class="chips">' + chips(["① 비행", "② 감시 센터", "③ 격납고", "④ 입고·분해", "⑤ 모듈 정비", "⑥ 시험동", "⑦ 출고"]) +
      '</div><p class="d">데이터(cycle·sensor)가 연결되는 곳은 ①·② 두 곳뿐이다. 빨간 점 = 사이클 기록 한 줄이 감시 센터로 가는 모습. 트럭은 운반 스탠드에 실린 엔진을 ③→④⑤→⑥→⑦로 옮긴다.</p><p class="f">탭이나 건물을 눌러 구역을 고르면 지붕이 반투명해진다 · 배치는 예시(특정 시설 아님)</p>';
  }
  var zoneTouched = false;
  enter[2] = function () { if (!zoneTouched) { siteSummary(); if (has3D) S3.overview(0); } };
  $$(".zoom [data-zoom]").forEach(function (b) { b.addEventListener("click", function () { if (has3D) S3.zoom(+b.dataset.zoom); }); });

  // ---------- 03 엔진 해부 ----------
  var mTabs = $("#modTabs"), mInfo = $("#modInfo");
  MODULES.forEach(function (m) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.textContent = m.key; b.setAttribute("aria-selected", "false");
    b.addEventListener("click", function () { selMod(m.key); }); mTabs.appendChild(b);
  });
  function selMod(k) {
    var m = MODULES.filter(function (x) { return x.key === k; })[0] || MODULES[0]; k = m.key;
    $$("button", mTabs).forEach(function (b) { b.setAttribute("aria-selected", b.textContent === k ? "true" : "false"); });
    var h = '<p class="eng">' + m.eng + "</p><h3>" + m.title + "</h3>";
    // 센서 11·4 = 5장 "모델이 가장 많이 본 센서"
    if (m.sensors.length) h += '<div class="chips">' + m.sensors.map(function (c) { return /^sensor_(11|4) /.test(c) ? '<span class="chip top">' + c + ' <b>모델이 가장 많이 본 센서</b></span>' : chips([c]); }).join("") + "</div>";
    if (m.calc) h += '<p class="f">점선 칩 = 제어기·계산값(엔진 표면 센서 아님)</p><div class="chips">' + chips(m.calc, "calc") + "</div>";
    h += '<p class="d">' + gtag(m.desc, "g") + "</p>";
    if (m.top) h += '<p class="f">' + gtag(m.top, "g") + "</p>";
    if (m.margin) h += '<ul class="mg">' + m.margin.map(function (t) { return "<li>" + gtag(t, "g") + "</li>"; }).join("") + "</ul>";
    h += '<p class="f">' + m.fail + (m.sensors.length ? ' · 센서 번호와 이름의 대응은 논문 표 순서를 가정한 것이다. <em class="g">[해석 보류]</em>' : "") + "</p>";
    mInfo.innerHTML = h;
    if (has3D) S3.setModule(k);
  }
  var exploded = false;
  function explode(on) { exploded = on; if (has3D) S3.explode(on); }
  $("#btnExplode").addEventListener("click", function () { explode(true); });
  $("#btnAssemble").addEventListener("click", function () { explode(false); });
  selMod("전체");

  // ---------- 04 데이터 흐름 ----------
  var fl = $("#flowList"), flowIdx = 0;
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
      [0, 50, 100].forEach(function (p) { var r = SENS.FD004[p]; sv("circle", { cx: X(p), cy: Y(r[3]), r: 4, fill: "#ff6f37" }, trSvg); txt(trSvg, X(p) + (p === 100 ? -6 : 6), Y(r[3]) - 14, "예측 " + DEG.FD004.points[p][3].toFixed(1), { fill: "#fff", "font-size": 14, "text-anchor": p === 100 ? "end" : "start" }); });
    } else {
      // 처음·마지막 30 cycle 평균 (README "HTML 비판 반영(김파고 몫)" 1번 값)
      [[1, 30, -1.49], [193, 222, 1.40]].forEach(function (m) { sv("line", { x1: X(m[0]), x2: X(m[1]), y1: Y(m[2]), y2: Y(m[2]), stroke: "#ff6f37", "stroke-width": 4 }, trSvg); txt(trSvg, X(m[0]) + (m[0] > 100 ? -6 : 30), Y(m[2]) + (m[2] < 0 ? 24 : -10), "30 cycle 평균 " + (m[2] > 0 ? "+" : "−") + Math.abs(m[2]).toFixed(2), { fill: "#fff", "font-size": 14, "text-anchor": m[0] > 100 ? "end" : "start" }); });
    }
    var lg = sv("g", { transform: "translate(" + L + ",10)" }, trSvg);
    sv("line", { x1: 0, x2: 18, y1: 0, y2: 0, stroke: "#ff6f37", "stroke-width": 2 }, lg); txt(lg, 24, 5, "센서 11 (Ps30 가정)", { fill: "#fff", "font-size": 14 });
    sv("line", { x1: 170, x2: 188, y1: 0, y2: 0, stroke: "#fff", "stroke-width": 1.5 }, lg); txt(lg, 194, 5, "센서 4 (T50 가정)", { fill: "#fff", "font-size": 14 });
  }
  $$("[data-tr]").forEach(function (b) { b.addEventListener("click", function () { drawTrend(b.dataset.tr); }); });
  drawTrend("typ");
  var R = TRAIN_ROW, CONST = ["sensor_1", "sensor_5", "sensor_18", "sensor_19"];
  function shortName(k) { return k.replace("sensor_", "s").replace("op_setting_", "op"); }
  function fz(v, d) { return (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(d); }
  function selFlow(i) {
    flowIdx = i;
    $$(".row", fl).forEach(function (r, k) { r.classList.toggle("sel", k === i); });
    if (i === 4) {
      // 5단계: 실제 모델 입력 예시 (eval/html_model_input_example.json)
      var m = MINPUT, e = m["입력_예시"];
      $("#rowSample").innerHTML = "<h4>모델 입력 예시 — FD001 unit " + m.unit + ", cycle " + m.cycle + " (학습 엔진)</h4><ul class=\"mi\">" +
        ["원본 센서 값이 아래 입력 숫자로 바뀌어 모델에 들어간다. [사실]",
         "센서 11 — 5 cycle 평균 " + fz(e.sensor_11_m5, 3) + " · 30 cycle 평균 " + fz(e.sensor_11_m30, 3) + " · 기울기 " + fz(e.sensor_11_slope, 4) + " [사실]",
         "센서 4 — 5 cycle 평균 " + fz(e.sensor_4_m5, 3) + " · 30 cycle 평균 " + fz(e.sensor_4_m30, 3) + " · 기울기 " + fz(e.sensor_4_slope, 4) + " [사실]",
         "여기에 누적 cycle " + e.cycle + "을 더한다. 입력은 모두 " + Object.keys(m["전체_입력_46개"]).length + "개이고 화면에는 7개만 보인다. [사실]",
         "이 시점의 원본 센서 11 값은 " + m["센서11_원값_이 시점"] + "다. [사실]",
         "이 시점 예측은 " + m.rul_pred_clip125 + ", 실제 남은 수명은 " + m.rul_true + "다. 학습 엔진이라 성능 근거가 아니다. [사실]"].map(function (t) { return "<li>" + gtag(t, "g") + "</li>"; }).join("") + "</ul>";
      return;
    }
    var keys = Object.keys(R), cells = keys.map(function (k) {
      var cls = "cell";
      if (i === 0 && k !== "subset") cls += " hi";
      if (i === 1 && k === "subset") cls += " hi";
      if (i >= 2 && CONST.indexOf(k) >= 0) cls += " off";
      if (i === 3 && k.indexOf("op_setting") === 0) cls += " hi";
      if (i === 5 && (k === "sensor_11" || k === "sensor_4")) cls += " hi";
      return '<span class="' + cls + '">' + shortName(k) + " " + R[k] + "</span>";
    }).join("");
    var note = ["엔진 1대 × 사이클 1개 = 한 줄 (사이클마다 한 번, 연속 측정 아님)", "train 160,359행 / test 104,897행 (README 서브셋 요약)", "줄 그은 4개 = 값이 변하지 않는 센서(전처리 D10)",
      "운전 조건 번호별 평균·표준편차로 센서 값을 맞춘다(전처리 D8) → 위 그림의 세로축(z)", "", "출력: rul_pred(0~125) · recon_error · alarm → 6·7장"][i];
    $("#rowSample").innerHTML = "<h4>한 줄 예시 — cmapss_train.csv 첫 행(원본 값)</h4><div class=\"cells\">" + cells + "</div><p>" + note + "</p>";
  }
  selFlow(0);

  // ---------- 05 AI 학습 ----------
  // 왼쪽 = 지금 단계 글, 오른쪽 위 = 두 모델 도식(고정), 오른쪽 아래 = 단계 그래프
  var learnIdx = 0, lSvg = $("#learnSvg"), lSteps = $("#learnSteps");
  LEARN.forEach(function (c, i) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.textContent = "0" + (i + 1) + " " + c.tag.split("· ")[1]; b.dataset.n = "0" + (i + 1); b.title = b.textContent;
    b.addEventListener("click", function () { learnGo(i); }); lSteps.appendChild(b);
  });
  function learnGo(i) {
    learnIdx = Math.max(0, Math.min(LEARN.length - 1, i));
    var c = LEARN[learnIdx];
    $("#learnDet").innerHTML = '<p class="tg">' + c.tag + "</p><h3>" + c.title + "</h3>" + c.body.map(function (t) { return "<p>" + gtag(t) + "</p>"; }).join("") + '<p class="src">출처: ' + c.src + "</p>";
    $$("button", lSteps).forEach(function (b, k) { b.setAttribute("aria-selected", k === learnIdx ? "true" : "false"); });
    $("#learnCur").textContent = "0" + (learnIdx + 1);
    lSvg.innerHTML = ""; drawLearn(learnIdx, lSvg);
  }
  $("#learnPrev").addEventListener("click", function () { learnGo(learnIdx - 1); });
  $("#learnNext").addEventListener("click", function () { learnGo(learnIdx + 1); });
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
      var cnt = [0, 1, 0, 2, 1, 3, 2, 3, 4, 5], bw = 22, y0 = 184, run = 0;
      sv("line", { x1: 140, x2: 370, y1: y0 - 3 * 24, y2: y0 - 3 * 24, stroke: "#ed1c2a", "stroke-dasharray": "4 3" }, s); txt(s, 146, y0 - 3 * 24 - 6, "범위 밖 센서 3개", K);
      cnt.forEach(function (c, k) {
        run = c >= 3 ? run + 1 : 0; var x = 146 + k * bw;
        sv("rect", { x: x, y: y0 - c * 24, width: bw - 4, height: c * 24, fill: c >= 3 ? "#ed1c2a" : "#999" }, s);
        if (run === 3) { sv("path", { d: "M" + (x + 9) + "," + (y0 - c * 24 - 6) + " l-6,-10 h12z", fill: "#ed1c2a" }, s); txt(s, x + 9, y0 - c * 24 - 20, "경보", Object.assign({ "text-anchor": "middle", "font-weight": 700 }, K)); }
      });
      txt(s, 255, 200, "3 cycle 연속이면 경보", Object.assign({ "text-anchor": "middle" }, F)); txt(s, 255, 214, "(세로 = 범위 밖 센서 수)", Object.assign({ "text-anchor": "middle" }, F));
    } else {
      var st = [["학습 안 검증", 13.46, 18.41], ["확인용(val)", 13.83, 15.93], ["test", 11.67, 16.98]];
      axes(s, 40, 20, 370, 210);
      st.forEach(function (b, k) {
        var x = 62 + k * 105;
        [[b[1], "#ed1c2a"], [b[2], "#333"]].forEach(function (v, j) { var h = v[0] / 20 * 170; sv("rect", { x: x + j * 34, y: 210 - h, width: 30, height: h, fill: v[1] }, s); txt(s, x + j * 34 + 15, 204 - h, v[0].toFixed(2), Object.assign({ "text-anchor": "middle" }, K)); });
        txt(s, x + 32, 228, b[0], Object.assign({ "text-anchor": "middle" }, F));
      });
      sv("rect", { x: 250, y: 22, width: 10, height: 10, fill: "#ed1c2a" }, s); txt(s, 264, 32, "HGB", K);
      sv("rect", { x: 310, y: 22, width: 10, height: 10, fill: "#333" }, s); txt(s, 324, 32, "Ridge", K);
      txt(s, 205, 248, "FD001 RMSE (cycle, 125 상한 기준)", Object.assign({ "text-anchor": "middle" }, F));
      txt(s, 44, 14, "학습 안 검증은 겹 예측을 모아 계산", F); txt(s, 44, 30, "(카드 3의 13.35는 겹 평균)", F);
    }
  }
  learnGo(0);

  // ---------- 06 남은 수명 예측 ----------
  // 산점도 기본값 = 전체 707대(주 지표와 같은 집단). 짧은 관측 19대 ○·학습 범위 밖 80대 ◇는 속 빈 표시로 같이 그린다.
  var c6 = $("#cards6"), scat = $("#scatter"), scTabs = $("#scTabs"), scSel = "ALL";
  ["ALL"].concat(CARDS6.map(function (c) { return c.s; })).forEach(function (k) {
    var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab"); b.dataset.s = k;
    b.textContent = k === "ALL" ? "전체 707대" : k + " " + TEST[k].length + "대";
    b.addEventListener("click", function () { selScat(k); }); scTabs.appendChild(b);
  });
  CARDS6.forEach(function (c, i) {
    var b = document.createElement("button"); b.type = "button"; b.className = "c6"; b.setAttribute("role", "tab"); b.setAttribute("aria-selected", "false");
    b.innerHTML = '<div class="h"><b>' + c.s + '</b><span><em class="g6">[사실(계산)]</em><i>' + c.v + '</i></span></div><div class="r"><strong>RMSE ' + c.rmse + '</strong><span class="tag">125 상한 기준</span></div>' +
      "<p>95% 구간 " + c.ci + "</p><p>상한 미적용 " + c.unc + " · Ridge " + c.ridge + "</p><p>Dummy " + c.dummy + "</p><p>±20 안 " + c.hit + " (125 상한 기준)</p>";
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
  }
  $$("[data-p6]").forEach(function (b) { b.addEventListener("click", function () { selP6(+b.dataset.p6); }); });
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
      else sv("circle", { cx: cx, cy: cy, r: 2.6, fill: "#ff6f37" }, scat);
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
      if (e[0] === "hgb") sv("circle", { cx: 10, cy: yy, r: 3, fill: "#ff6f37" }, lg);
      if (e[0] === "tri") sv("path", { d: "M10," + (yy - 4.6) + " l4,7 h-8z", fill: "#ed1c2a" }, lg);
      if (e[0] === "o") sv("circle", { cx: 10, cy: yy, r: 4, fill: "none", stroke: "#fff", "stroke-width": 1.5 }, lg);
      if (e[0] === "d") sv("path", { d: "M10," + (yy - 5) + " l5,5 l-5,5 l-5,-5z", fill: "none", stroke: "#fff", "stroke-width": 1.5 }, lg);
      txt(lg, 28, yy + 5, e[0] === "o" || e[0] === "d" ? e[1].slice(2) : e[1], { fill: "#fff", "font-size": 14 });
    });
    ["속 빈 표시도 주 성적(RMSE 13.34)에", "들어 있다. 이 집단만의 성적은", "해석하지 않는다. [해석 보류]"].forEach(function (t, k) { txt(lg, 0, 7 * 18 + 10 + k * 18, t, { fill: "#ccc", "font-size": 14 }); });
    scat.dataset.sub = sub; scat.dataset.shown = rows.length; scat.dataset.hollow = nS + nO;
  }
  selScat("ALL"); selP6(0);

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

  // ---------- 주소: #장번호(&sub=FD002&p=90&zone=3&mod=고압 압축기&explode=1&card=2&flow=5&tr=u10&scat=FD004&p6=3&check=1) ----------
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
  if (H.scat && (H.scat === "ALL" || TEST[H.scat])) selScat(H.scat);
  if (H.p6) selP6(+H.p6);
  if (H.tr === "u10") drawTrend("u10");
  if (H.flow) selFlow(+H.flow - 1);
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
  window.addEventListener("resize", function () { clearTimeout(rz); rz = setTimeout(function () { drawTrend(trKind); drawScatter(scSel); drawA(); drawB(); learnGo(learnIdx); }, 150); });
  window.__app = { go: go, play: play, stop: stop, cur: function () { return cur; } };
})();
