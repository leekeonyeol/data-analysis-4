// 화면 검사(헤드리스에서 실행): 겹침 쌍·최소 글자·잘림·패널 넘침·최저 대비·3D 상태. cdp_cap.mjs의 job.js로 넣는다
(function () {
  var sec = document.querySelector(".ch.in"), vw = innerWidth, vh = innerHeight, out = { ch: sec.id, size: vw + "x" + vh };
  function vis(e) { var s = getComputedStyle(e), r = e.getBoundingClientRect(); return s.display !== "none" && s.visibility !== "hidden" && +s.opacity > .05 && r.width > 0 && r.height > 0 && !e.closest("[hidden]"); }
  function rc(e) { var r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; }
  function nm(e) { return (e.id ? "#" + e.id : e.tagName.toLowerCase() + (e.className && typeof e.className === "string" ? "." + e.className.split(" ")[0] : "")) + ":" + (e.textContent || "").trim().slice(0, 14); }
  // 1) 겹침: 화면 덩어리(제목·탭·3D 칸·패널·버튼 줄·장 번호·점 메뉴·3D 이름표 등)끼리 1px 넘게 겹치는 쌍
  var SEL = "#hd, .quick, #pager, .eye, h1, h2, .sub1, .lead2, .facts, .btns, .intro-src, .tabs, .cell, .under, .info, .row-b, .conn-none, .pts6, .b3d, .tl6, .hd6, .dw6, .badge7, .l7, .panel7, .foot7, .lbl, .tag, .cell-hint, .b3d-hint";
  var bl = [].filter.call(document.querySelectorAll(SEL), function (e) { return (e.closest(".ch") === sec || !e.closest(".ch")) && vis(e); });
  var pairs = [];
  for (var i = 0; i < bl.length; i++) for (var j = i + 1; j < bl.length; j++) {
    var a = bl[i], b = bl[j]; if (a.contains(b) || b.contains(a)) continue;
    var inCell = function (e) { return e.matches(".lbl, .tag, .cell-hint, .b3d-hint"); };
    if ((a.matches(".cell, .b3d") && inCell(b) && a.contains(b.parentNode.parentNode || b)) || (b.matches(".cell, .b3d") && inCell(a))) continue;   // 3D 칸 안의 이름표는 칸과 겹치는 것이 정상
    if (a.matches(".cell, .b3d") && b.closest(".cell, .b3d") === a || b.matches(".cell, .b3d") && a.closest(".cell, .b3d") === b) continue;
    if (sec.id !== "ch1" && sec.id !== "ch2" && (a.matches(".lbl") !== b.matches(".lbl")) && !(inCell(a) && inCell(b))) { /* 이름표는 3D 칸 안에만 있다 → 칸 밖 덩어리와는 칸 경계로 본다 */ }
    var ra = rc(a), rb = rc(b), ox = Math.min(ra[2], rb[2]) - Math.max(ra[0], rb[0]), oy = Math.min(ra[3], rb[3]) - Math.max(ra[1], rb[1]);
    if (ox > 1 && oy > 1) { if (document.querySelector("#dw6:not([hidden])") && (a.id === "dw6" || b.id === "dw6")) continue; pairs.push([nm(a), nm(b), ox, oy]); }
  }
  out.overlap = pairs.length; out.pairs = pairs.slice(0, 12);
  // 2) 글자: 최소 크기, 화면·상자 밖으로 잘린 글, 말줄임
  var minF = 99, minEl = "", clip = [], minC = 99, minCE = "";
  function lum(c) { c = c / 255; return c <= .03928 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4); }
  [].forEach.call(document.querySelectorAll("#hd *, #pager *, .ch.in *"), function (e) {
    if (e.closest("svg.conn, #check, canvas") || !vis(e)) return; var dt = e.closest("details:not([open])"); if (dt && !e.closest("summary")) return;
    var own = [].some.call(e.childNodes, function (n) { return n.nodeType === 3 && n.textContent.trim(); }); if (!own) return;
    var s = getComputedStyle(e), f = parseFloat(s.fontSize); if (f < minF) { minF = f; minEl = nm(e); }
    var r = e.getBoundingClientRect(), sc = e.closest(".info.open, .dw6, [data-scroll]");
    if (!sc && (r.right > vw + 1 || r.bottom > vh + 1 || r.left < -1)) clip.push(["화면 밖", nm(e), rc(e)]);
    if (s.textOverflow === "ellipsis" && e.scrollWidth > e.clientWidth) clip.push(["말줄임", nm(e)]);
    if (e.tagName !== "text" && (s.overflow === "hidden" || s.whiteSpace === "nowrap") && e.scrollWidth > e.clientWidth + 1 && !e.matches("button.lbl, .lbl")) clip.push(["넘침", nm(e), e.scrollWidth, e.clientWidth]);
    // 대비: 글자색(투명도 반영)을 검정 바탕 위 색으로 바꿔 계산. 흰 바탕(버튼 올림)은 제외
    var m = /rgba?\(([^)]+)\)/.exec(s.tagName === "text" ? s.fill : (e.tagName === "text" ? s.fill : s.color)); if (!m) return; var p = m[1].split(",").map(parseFloat), al = p[3] == null ? 1 : p[3];
    var L = .2126 * lum(p[0] * al) + .7152 * lum(p[1] * al) + .0722 * lum(p[2] * al), cr = (L + .05) / .05; if (cr < minC) { minC = +cr.toFixed(2); minCE = nm(e) + " " + s.color; }
  });
  out.minFont = minF; out.minFontEl = minEl; out.clip = clip.slice(0, 10); out.clipN = clip.length; out.minContrast = minC; out.minContrastEl = minCE;
  // 3) 패널·칸 넘침(자세히를 닫은 상태에서 안 스크롤 0이어야 한다)
  out.overflow = [].filter.call(sec.querySelectorAll(".info, .pts6, .l7, .panel7, .tabs button, .io > div"), function (e) { return vis(e) && e.scrollHeight > e.clientHeight + 1 && !e.classList.contains("open"); }).map(function (e) { return [nm(e), e.scrollHeight, e.clientHeight]; });
  // 4) 장 제목이 한 줄인가, 3D 상태
  var h2 = sec.querySelector("h2, h1"); if (h2) { var r2 = h2.getBoundingClientRect(); out.title = [h2.textContent.slice(0, 30), Math.round(r2.width), Math.round(r2.height), Math.round(h2.scrollWidth)]; }
  var h3 = sec.querySelector(".info h3"); if (h3) out.h3 = [h3.textContent, Math.round(h3.getBoundingClientRect().height), parseFloat(getComputedStyle(h3).lineHeight)];
  var cell = sec.querySelector(".cell, .b3d"); if (cell) out.cell = rc(cell);
  out.s3 = window.Scene3D && Scene3D.ok ? Scene3D.debug() : "3D 없음";
  // 5) 3D 이름표 ∩ 주인공 상자(px): 주인공 상자 = 장면이 알려 주는 화면 상자(debug().box). 축 이름(.ax)은 뺀다
  var st = sec.querySelector(".stage"); out.lblHero = [];
  if (st && out.s3.box) { var sr = st.getBoundingClientRect(), b = out.s3.box;
    [].forEach.call(sec.querySelectorAll(".lbl"), function (e) { if (!vis(e) || e.classList.contains("ax")) return; var r = e.getBoundingClientRect(), ox = Math.min(r.right, sr.left + b[2]) - Math.max(r.left, sr.left + b[0]), oy = Math.min(r.bottom, sr.top + b[3]) - Math.max(r.top, sr.top + b[1]); if (ox > 0 && oy > 0) out.lblHero.push([e.textContent.slice(0, 16), Math.round(ox), Math.round(oy)]); }); }
  var tl = document.querySelector("#tl6"); if (sec.id === "ch6" && tl) { out.plot6 = +tl.dataset.plot; out.pw6 = +tl.dataset.pw; if (window.Scene3D && Scene3D.predPx) out.pred6 = Scene3D.predPx(); out.whyBar = Math.round(Math.max.apply(0, [0].concat([].map.call(document.querySelectorAll("#p6 svg rect"), function (e) { return e.getBoundingClientRect().height; })))); out.tb6 = [].map.call(document.querySelectorAll("#tb6 tr"), function (e) { return Math.round(e.getBoundingClientRect().height); }); }
  if (window.Scene3D && Scene3D.rollRot) out.roll = Scene3D.rollRot();
  // 6) 글 요소(p·td·th·li·dd·dt) 글자 크기: 16px 미만인 것은 종류(태그.클래스)별로 모아 적는다(본문인지 딸린 글인지 사람이 가린다)
  out.sub16 = {}; out.textMin = 99;
  [].forEach.call(sec.querySelectorAll("p,td,th,li,dd,dt"), function (e) { if (!vis(e) || !e.textContent.trim()) return; var fs = parseFloat(getComputedStyle(e).fontSize); out.textMin = Math.min(out.textMin, fs); if (fs < 16) { var k = e.tagName.toLowerCase() + (e.className ? "." + String(e.className).split(" ")[0] : "") + (e.id ? "#" + e.id : "") + ":" + fs; out.sub16[k] = (out.sub16[k] || 0) + 1; } });
  var co = sec.querySelector(".info .core"); if (co && vis(co)) out.coreLines = Math.round(co.getBoundingClientRect().height / parseFloat(getComputedStyle(co).lineHeight));
  if (st && window.Scene3D && Scene3D.barsPx && sec.id === "ch5") { var sr2 = st.getBoundingClientRect(), bars = Scene3D.barsPx(); out.lblBar = []; out.bars = bars; out.rowGap5 = Scene3D.rowGap5();
    [].forEach.call(sec.querySelectorAll(".lbl"), function (e) { if (!vis(e)) return; var r = e.getBoundingClientRect(); bars.forEach(function (b) { var ox = Math.min(r.right, sr2.left + b[2]) - Math.max(r.left, sr2.left + b[0]), oy = Math.min(r.bottom, sr2.top + b[3]) - Math.max(r.top, sr2.top + b[1]); if (ox > 0 && oy > 0) out.lblBar.push([e.textContent.slice(0, 12), Math.round(ox), Math.round(oy)]); }); }); }
  return JSON.stringify(out);
})()
