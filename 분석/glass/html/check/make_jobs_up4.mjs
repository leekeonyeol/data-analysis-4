// 김따짐 반영 A(up3) 검사: make_jobs_up.mjs를 이름만 up4_로 바꿔 복사하고 2장 구역 3·4, 4장 설비 8개, 번호 줄·소리 단추·판정 근거 줄 수, 자동 재생 배너 기록을 더했다.
// 고도화(12 지침 10절) 캡처·검사 작업 목록. 기존 make_jobs.mjs·make_extra.mjs 결과를 덮어쓰지 않게 이름 앞에 up4_을 붙인다
// 사용: node make_jobs_up.mjs 1280 1280 800 [이름 앞부분,…] → jobs_up4_1280.json / node make_jobs_up.mjs extra → jobs_up4_extra.json (그 뒤 node cdp_cap.mjs jobs_up4_….json, 요약은 node sum_up.mjs)
import fs from "fs"; import path from "path"; import url from "url";
const dir = path.dirname(url.fileURLToPath(import.meta.url)), [name, w, h] = [process.argv[2] || "1280", +(process.argv[3] || 1280), +(process.argv[4] || 800)];
// 겹침 검사 덩어리에 7장 경보 요소를 더한다(probe.js는 그대로 둔다)
const probe = fs.readFileSync(path.join(dir, "probe.js"), "utf8").replace(".b3d-hint\";", ".b3d-hint, .ban7, .badge7, .rng7, .tabs7, .row7, .basis7, .a3d, .nums7, .chips7, .d28, .hist7, .sl7, .res7\";");
if (!probe.includes(".ban7")) throw new Error("probe.js SEL 줄을 못 찾음");
// 대비: probe.js는 검정 바탕 위 글자로 계산한다. 상태 색 바탕 위 검정 글자(배너·라인 상태 칸)는 빼고 개수만 세어 두고, 그 조합의 대비는 sum_up.mjs가 색 값으로 따로 계산한다
const probe2 = probe.replace("var m = /rgba?", 'if (e.closest(".ban7, .ls7:not(.none)")) { out.onColor = (out.onColor || 0) + 1; return; } var m = /rgba?');
if (probe2 === probe) throw new Error("probe.js 대비 줄을 못 찾음");
// 7장 덧붙임: 경보 상태·배너 간격·칩 글 넘침·3D 색
const al = `(function () { var o = JSON.parse(${probe2.trim().replace(/;$/, "")}); if (o.ch !== "ch7") return JSON.stringify(o);
  var q = function (s) { var e = document.querySelector(s); if (!e || e.closest("[hidden]") || !e.getBoundingClientRect().width) return null; var r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; }, tx = function (s) { var e = document.querySelector(s); return e && !e.closest("[hidden]") ? e.textContent : null; };
  var R = {}; ["#ban7", "#ch7 .eye", "#badge7", "#ch7 h2", ".panel7", ".tabs7", "#snd7", "#ls7", "#lsd7", "#basis7", "#a3d", "#nums7", "#chips7", "#d28", ".hist7", "#st7", "#tSlider", "#hw7", "#src7", "#pgG"].forEach(function (s) { R[s] = q(s); });
  var chips = [].map.call(document.querySelectorAll("#chips7 button"), function (b) { return b.textContent + (b.scrollWidth > b.clientWidth ? " [넘침]" : "") + (b.getAttribute("aria-pressed") === "true" ? " [고름]" : ""); });
  var nums = [].map.call(document.querySelectorAll("#nums7 span"), function (e) { return Math.round(e.getBoundingClientRect().left + e.getBoundingClientRect().width / 2); });
  var pr = R[".panel7"], nv = getComputedStyle(document.querySelector("#nums7")).visibility, sb = document.querySelector("#snd7"), bs = document.querySelector("#basis7");
  o.al = { numsVis: nv, numsOut: nv === "hidden" || !R["#nums7"] ? 0 : nums.filter(function (x) { return x < pr[0] || x > pr[2]; }).length, sndT: sb.textContent.trim(), sndOver: sb.scrollWidth > sb.clientWidth, basisLines: bs.offsetParent ? Math.round(bs.getBoundingClientRect().height / 20) : null, basisRows: [].map.call(bs.querySelectorAll("span"), function (e) { return Math.round(e.getBoundingClientRect().height / 20); }), selTab: getComputedStyle(document.querySelector('.tl7 [aria-selected="true"]')).borderColor + " / " + getComputedStyle(document.querySelector('.tl7 [aria-selected="true"]')).backgroundColor, app: __app.alarm(), rect: R, banGap: R["#ban7"] ? { eye: R["#ban7"][0] - R["#ch7 .eye"][2],  h2: R["#ch7 h2"][1] - R["#ban7"][3] } : null, ban: tx("#ban7t") || null, badgeT: tx("#badge7"), rng: tx("#rng7"), help: tx("#help7"), hlim: document.querySelector("#hlim").textContent, th: [].map.call(document.querySelectorAll("#htb th"), function (e) { return e.textContent; }).join("|"), tips: [].map.call(document.querySelectorAll("#basis7 .gi, #d28 .gi, #rng7 .gi"), function (e) { return e.dataset.tip; }), banS: tx("#ban7s"), beep: tx("#beep7"), tab: tx("#tabA"), ls: tx("#ls7"), lsd: tx("#lsd7"), basis: tx("#basis7"), sel: tx("#sel7"), chips: chips, nums: nums, d28: tx("#d28"), hist: tx("#hist1"), snd: document.querySelector("#snd7").getAttribute("aria-label") + "/" + document.querySelector("#snd7").getAttribute("aria-pressed"),
    hrows: document.querySelector("#hw7").hidden ? null : [].map.call(document.querySelectorAll("#htb tr"), function (e) { return e.textContent + (e.className ? " [지금]" : ""); }).slice(0, 4), hn: document.querySelectorAll("#htb tr").length - 1, hdots: document.querySelectorAll("#hdots circle").length,
    srcLines: Math.round(document.querySelector("#src7").getBoundingClientRect().height / 21), d3: window.Scene3D && Scene3D.ok && Scene3D.debug().mode === "alarm" ? Scene3D.alarmDbg() : null };
  return JSON.stringify(o); })()`;
const base = url.pathToFileURL(path.join(dir, "..", "index.html")).href, cap = path.join(dir, "..", "cap");
const out = (nm, jobs) => { fs.writeFileSync(path.join(dir, `jobs_up4_${nm}.json`), JSON.stringify({ port: 9366, base, out_dir: cap, errors_out: `../check/result_up4_${nm}.json`, jobs }, null, 1)); console.log(jobs.length, "jobs →", `jobs_up4_${nm}.json`); };
// 자동 재생 4칸(app.js alSeq 규칙으로 고른 t. __app.alarm().seq와 같은지 sum_up.mjs가 대조한다)
const SEQ = [4680, 4740, 5280, 5400], ST = ["정상", "주의", "경고", "위험"];
if (name !== "extra") {
  const H = [["1", "01_인트로"], ["1&it=0", "01_인트로_비행00초"], ["1&it=3.5", "01_인트로_비행03.5초"], ["1&it=5", "01_인트로_비행05초"], ["1&it=6.5", "01_인트로_비행06.5초"], ["1&it=9.99", "01_인트로_비행10초"],
    ["2", "02_현장_전체"], ["2&zone=1", "02_현장_구역1"], ["2&zone=2", "02_현장_구역2"], ["2&zone=3", "02_현장_구역3"], ["2&zone=4", "02_현장_구역4"], ["2&zone=5", "02_현장_구역5"], ["2&zone=6", "02_현장_구역6"], ["2&zone=7", "02_현장_구역7"],
    ["3", "03_설비_00전체"], ["3&mod=1", "03_설비_01원료투입"], ["3&mod=2", "03_설비_02용해로"], ["3&mod=3", "03_설비_03청징조"], ["3&mod=4", "03_설비_04교반조"], ["3&mod=5", "03_설비_05성형부"], ["3&mod=6", "03_설비_06측정"], ["3&explode=1", "03_설비_분해"],
    ["4", "04_흐름_수집"], ["4&flow=4", "04_흐름_04입력고르기"], ["4&flow=6", "04_흐름_06저장잠금"], ["4&flow=8", "04_흐름_08과거평균"], ["4&eq=feed", "04_흐름_설비_투입기"], ["4&eq=melt", "04_흐름_설비_용해로"], ["4&eq=fine", "04_흐름_설비_청징관"], ["4&eq=stir", "04_흐름_설비_교반조"], ["4&eq=form", "04_흐름_설비_성형부"], ["4&eq=meas", "04_흐름_설비_스캐너바"], ["4&eq=env", "04_흐름_설비_환경센서"], ["4&eq=hub", "04_흐름_설비_수집함"],
    ["5", "05_학습_01입력"], ["5&card=2", "05_학습_02나누기"], ["5&card=3", "05_학습_03나란히"], ["5&card=3&lane=sup", "05_학습_03지도학습만"], ["5&card=3&lane=unsup", "05_학습_03비지도학습만"], ["5&card=4", "05_학습_04예측"], ["5&card=5", "05_학습_05평가"], ["5&card=6", "05_학습_06활용"],
    ["6", "06_예측_지점0"], ["6&pt=9", "06_예측_지점9"], ["6&v=1", "06_예측_학습범위와비교"], ["6&st=4&more=1", "06_예측_서랍"],
    ["7", "07_해보기_그래프탭_기본"], ["7&t=12600", "07_해보기_그래프탭_범위밖_배너"],
    ...SEQ.map((t, i) => [`7&tab=a&t=${t}`, `07_해보기_경보탭_${i}${ST[i]}`]), ["7&tab=a&t=8400", "07_해보기_경보탭_값없음"], ["7&tab=a&t=5400&sp=10", "07_해보기_경보탭_지점고름"], ["7&t=5400&hist=1", "07_해보기_경보탭_이력서랍"]];
  const only = process.argv[5] ? process.argv[5].split(",") : null;
  out(name, H.filter((a) => !only || only.some((o) => a[1].startsWith(o))).flatMap(([hash, n]) => n === "02_현장_전체"   // 2장은 구역 ⑤로 열린다. 전체 보기는 단추를 누른 뒤 찍는다
    ? [{ hash, wait: 5000, w, h, js: `document.querySelector("#ovBtn").click(); "전체 보기 누름"`, jsWait: 3000 }, { keep: true, wait: 500, w, h, out: `up4_${n}_${name}.png`, js: al }]
    : [{ hash, wait: 7000, w, h, out: `up4_${n}_${name}.png`, js: al }]));
} else {
  // 소리 조건(1280×800 좌표). 진짜 조작은 CDP 입력으로 넣는다(스크립트가 만든 이벤트는 첫 조작으로 치지 않는다)
  const move = (i) => `(function(){var s=document.querySelector("#tSlider");s.value=${i};s.dispatchEvent(new Event("input"));return JSON.stringify({a:__app.alarm(),sndT:document.querySelector("#snd7").textContent.trim(),sndOver:document.querySelector("#snd7").scrollWidth>document.querySelector("#snd7").clientWidth,beepShown:getComputedStyle(document.querySelector("#beep7")).display!=="none",live:document.querySelector("#beepL").textContent})})()`;
  const click = (x, y) => [["Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 }, 50], ["Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 }, 200]];
  const I = SEQ.map((t) => t / 60);
  const fps = `(function(){Scene3D.fps();return new Promise(function(r){setTimeout(function(){r(JSON.stringify({fps5s:Scene3D.fps(),mode:Scene3D.debug().mode,draw:Scene3D.debug().draw,ms:Scene3D.debug().ms}))},5000)})})()`;
  // 자동 재생 기록: 0.25초마다 "장 + 고른 탭 + 7장 시간·라인 상태·배너"를 읽어 바뀐 시각만 남긴다
  const play = (ms) => `new Promise(function (res) { var log = [], last = "", t0 = performance.now(); __app.play(); var iv = setInterval(function () {
    var sec = document.querySelector(".ch.in"), sel = [].map.call(sec.querySelectorAll('[aria-selected="true"], .lanes .on'), function (e) { return e.textContent.trim().slice(0, 12); }).join("/");
    var sig = sec.id + "|" + sel + "|" + (document.querySelector("#dw6").hidden ? "" : "서랍") + "|" + (sec.id === "ch7" ? document.querySelector("#sl7v").textContent + " 도움말:" + document.querySelector("#help7").textContent.slice(0, 12) + " 칩:" + (document.querySelector("#tabChip").style.visibility === "hidden" ? "(숨김)" : document.querySelector("#tabChip").textContent) + (document.querySelector("#ban7").hidden ? "" : " 배너:" + document.querySelector("#ban7t").textContent) : "");
    if (sig !== last) { log.push([+((performance.now() - t0) / 1000).toFixed(2), sig]); last = sig; }
    if (!__app.playing() || performance.now() - t0 > ${ms}) { clearInterval(iv); res(JSON.stringify({ end: +((performance.now() - t0) / 1000).toFixed(1), playing: __app.playing(), cur: __app.cur(), alarm: __app.alarm(), log: log })); } }, 100); })`;
  out("extra", [
    // ① 첫 조작 전: 정상 칸에서 위험 칸으로 옮겨도 소리 없음(beeps 0, 소리 꺼짐)
    { hash: `7&tab=a&t=${SEQ[0]}`, wait: 5000, w: 1280, h: 800, js: move(I[3]) },
    // ② 첫 조작(패널 글 위 누름) → 소리 켜짐. 정상 → 위험 1회, 위험에 머물거나 위험 → 위험은 더 울리지 않음
    { keep: true, wait: 300, w: 1280, h: 800, cdp: click(1000, 705), js: move(I[0]) },
    { keep: true, wait: 300, w: 1280, h: 800, js: move(I[3]), out: "up4_07_해보기_경보음1회_1280.png" },
    { keep: true, wait: 300, w: 1280, h: 800, js: move(I[3]) },
    { keep: true, wait: 300, w: 1280, h: 800, js: move(I[3] + 1) },
    { keep: true, wait: 2500, w: 1280, h: 800, js: `JSON.stringify({ beepShown: !document.querySelector("#beep7").hidden, sndT: document.querySelector("#snd7").textContent.trim(), a: __app.alarm() })` },
    // ③ 소리 단추로 끔 → 정상 → 위험에도 소리 없음
    { keep: true, wait: 300, w: 1280, h: 800, cdp: click(1128, 251), js: move(I[0]) },
    { keep: true, wait: 300, w: 1280, h: 800, js: move(I[3]) },
    // ④ 다시 켬 → 값 없음(61분) → 위험(62분)도 1회(값 없음 포함 규칙). 이력 서랍을 주소로 연 뒤 닫아도 번호 줄이 제자리인지
    { keep: true, wait: 300, w: 1280, h: 800, cdp: click(1128, 251), js: move(61) },
    { keep: true, wait: 300, w: 1280, h: 800, js: move(62) },
    { hash: "7&t=5400&hist=1", wait: 5000, w: 1280, h: 800, js: `document.querySelector("#hw7x").click(); "닫음"` },
    { keep: true, wait: 1500, w: 1280, h: 800, js: al },
    // 창 크기 변경(경보 탭), 세로 768, 인터넷 없음
    { hash: "7&tab=a&t=5400", wait: 5000, w: 1280, h: 800, js: al },
    { keep: true, wait: 2500, w: 1024, h: 768, out: "up4_확인_창크기변경_7장_1280→1024.png", js: al },
    { keep: true, wait: 2500, w: 1440, h: 900, out: "up4_확인_창크기변경_7장_1024→1440.png", js: al },
    { hash: "7&tab=a&t=5400", wait: 5000, w: 768, h: 1024, out: "up4_07_해보기_경보탭_세로_768.png", js: al, scroll: "#ch7 .fit" },
    { hash: "7&t=5400", wait: 5000, w: 768, h: 1024, out: "up4_07_해보기_그래프탭_세로_768.png", js: al, scroll: "#ch7 .fit" },
    // 768 세로: 실제로 256px 내린 화면 한 장(이어 붙이지 않음) — 위험 배너가 하나인지
    { hash: "7&tab=a&t=5400", wait: 5000, w: 768, h: 1024, out: "up4_07_해보기_경보탭_세로_768_스크롤256.png", js: `(function(){var f=document.querySelector("#ch7 .fit");f.scrollTop=256;var b=document.querySelector("#ban7").getBoundingClientRect(),h=document.querySelector("#help7").getBoundingClientRect();return JSON.stringify({scrollTop:f.scrollTop,bans:document.querySelectorAll(".ban7").length,ban:[Math.round(b.top),Math.round(b.bottom)],help7:[Math.round(h.top),Math.round(h.bottom)],hd:document.querySelector("#hd").getBoundingClientRect().bottom})})()`, jsWait: 500 },
    // fps(헤드리스, 5초 평균)·그리기 호출·삼각형
    ...[["1", "1장"], ["2", "2장 전체"], ["2&zone=5", "2장 구역5"], ["3", "3장"], ["3&mod=5", "3장 05"], ["4", "4장"], ["5&card=3", "5장 03"], ["6", "6장"], ["7&tab=a&t=5400", "7장 경보"]].map(([hash, n]) => ({ hash, wait: 5000, w: 1280, h: 800, out: null, js: fps, tag: "fps " + n })),
    { hash: "1", wait: 1500, w: 1280, h: 800, cdp: [["Network.enable", {}], ["Network.setCacheDisabled", { cacheDisabled: true }], ["Network.setBlockedURLs", { urls: ["*jsdelivr*"] }]] },
    { hash: "7&tab=a&t=5400", wait: 4000, w: 1280, h: 800, out: "up4_확인_인터넷없음_7장_경보탭.png", js: al },
    { hash: "2", wait: 4000, w: 1280, h: 800, out: "up4_확인_인터넷없음_2장.png", js: `JSON.stringify({ msg: [].map.call(document.querySelectorAll(".ch.in .msg3d"), function (e) { return e.textContent; }), three: typeof THREE })`, cdp: [["Network.setBlockedURLs", { urls: [] }]] },
    // ⑤ 전 장 자동 재생(1 → 7장 끝에서 멈춤). 시작 전에 빈 곳을 눌러 소리를 켜 둔다 → 7장에서 정상 → 위험을 지나도 beeps는 빈 채여야 한다
    { hash: "1", wait: 3000, w: 1280, h: 800, cdp: click(640, 780), js: play(180000) },
  ]);
}
