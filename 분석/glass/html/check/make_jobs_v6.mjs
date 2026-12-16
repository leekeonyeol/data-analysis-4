// v6(현장 운영·2장/3장 역할 분리·화면 톤) 검사: make_jobs_up5.mjs의 전 장 목록에 2장 운전 상태·작업자·7장 판정 연동을 더했다. 캡처 이름은 v6_로 시작한다
// 사용: node make_jobs_v6.mjs 1280 1280 800 [이름 앞부분,…] → jobs_v6_1280.json → node cdp_cap.mjs jobs_v6_1280.json → node sum_v6.mjs 1280
import fs from "fs"; import path from "path"; import url from "url";
const dir = path.dirname(url.fileURLToPath(import.meta.url)), [name, w, h] = [process.argv[2] || "1280", +(process.argv[3] || 1280), +(process.argv[4] || 800)];
let probe = fs.readFileSync(path.join(dir, "probe.js"), "utf8").replace(".b3d-hint\";", ".b3d-hint, .ban7, .badge7, .rng7, .tabs7, .row7, .basis7, .a3d, .nums7, .chips7, .d28, .hist7, .sl7, .res7, .ops2\";");
if (!probe.includes(".ops2")) throw new Error("probe.js SEL 줄을 못 찾음");
const p2 = probe.replace("var m = /rgba?", 'if (e.closest(".ban7, .ls7:not(.none)")) { out.onColor = (out.onColor || 0) + 1; return; } var m = /rgba?');
// 덧붙임: 2장 운영 상태(화면 글·3D 작업자 자리), 누를 자리 크기(44px 미만 단추)
const js = `(function () { var o = JSON.parse(${p2.trim().replace(/;$/, "")}); var sec = document.querySelector(".ch.in");
  o.small = [].filter.call(sec.querySelectorAll("button"), function (b) { var r = b.getBoundingClientRect(); return r.width && !b.closest("[hidden]") && !b.classList.contains("gi") && !b.classList.contains("lbl") && Math.min(r.height, r.width) < 28; }).map(function (b) { var r = b.getBoundingClientRect(); return (b.id || b.className || b.textContent.slice(0, 8)) + " " + Math.round(r.width) + "x" + Math.round(r.height); });
  if (o.ch === "ch2") { var q = function (s) { var e = document.querySelector(s); return e ? e.textContent.replace(/\\s+/g, " ").trim() : null; }; o.ops = { app: __app.ops(), strip: q("#opsSt"), eye: q("#zoneInfo .eye2"), h3: q("#zoneInfo h3"), rows: [].map.call(document.querySelectorAll("#zoneInfo .z2 > div"), function (e) { return e.textContent; }), seg: [].map.call(document.querySelectorAll("#opsSeg button"), function (b) { return b.textContent + (b.getAttribute("aria-pressed") === "true" ? "[고름]" : ""); }).join(" "), link: document.querySelector("#opsLink").getAttribute("aria-pressed"), crew: [].map.call(document.querySelectorAll("#crew button"), function (b) { return b.getAttribute("aria-label") + (b.getAttribute("aria-pressed") === "true" ? "[고름]" : ""); }), card: (function () { var r = document.querySelector("#zoneInfo").getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; })() }; }
  if (o.ch === "ch3") o.op3 = [].map.call(document.querySelectorAll(".op3 > div"), function (e) { return e.textContent; });
  return JSON.stringify(o); })()`;
const base = url.pathToFileURL(path.join(dir, "..", "index.html")).href, cap = path.join(dir, "..", "cap");
const out = (nm, jobs) => { fs.writeFileSync(path.join(dir, `jobs_v6_${nm}.json`), JSON.stringify({ port: 9366, base, out_dir: cap, errors_out: `../check/result_v6_${nm}.json`, jobs }, null, 1)); console.log(jobs.length, "jobs →", `jobs_v6_${nm}.json`); };
const fps = `(function(){Scene3D.fps();return new Promise(function(r){setTimeout(function(){r(JSON.stringify({fps5s:Scene3D.fps(),mode:Scene3D.debug().mode,draw:Scene3D.debug().draw,ms:Scene3D.debug().ms}))},5000)})})()`;
if (name === "extra") {
  const play = (ms) => `new Promise(function (res) { var log = [], last = "", t0 = performance.now(); __app.play(); var iv = setInterval(function () {
    var sec = document.querySelector(".ch.in"), sel = [].map.call(sec.querySelectorAll('[aria-selected="true"], .lanes .on'), function (e) { return e.textContent.trim().slice(0, 12); }).join("/");
    var sig = sec.id + "|" + sel + "|" + (sec.id === "ch2" ? (document.querySelector("#opsSt") || {}).textContent + "|작업자 " + __app.ops().crew : "") + (sec.id === "ch7" ? document.querySelector("#sl7v").textContent + " 칩:" + (document.querySelector("#tabChip").style.visibility === "hidden" ? "(숨김)" : document.querySelector("#tabChip").textContent) + (document.querySelector("#ban7").hidden ? "" : " 배너") : "");
    if (sig !== last) { log.push([+((performance.now() - t0) / 1000).toFixed(2), sig]); last = sig; }
    if (!__app.playing() || performance.now() - t0 > ${ms}) { clearInterval(iv); res(JSON.stringify({ end: +((performance.now() - t0) / 1000).toFixed(1), playing: __app.playing(), cur: __app.cur(), log: log })); } }, 100); })`;
  out("extra", [
    ...[["1", "1장"], ["2", "2장 구역5"], ["2&ops=2&zone=2&ot=40", "2장 이상 대응"], ["3", "3장"], ["3&mod=5", "3장 05"], ["4", "4장"], ["6", "6장"], ["7&tab=a&t=5400", "7장 경보"]].map(([hash, n]) => ({ hash, wait: 5000, w: 1280, h: 800, out: null, js: fps, tag: "fps " + n })),
    // 7장 경보 탭의 "현장 대응" 단추 → 2장이 그 시각 판정을 따른다. 이어서 2장에서 시각을 한 칸 넘긴다
    { hash: "7&tab=a&t=5280", wait: 5000, w: 1280, h: 800, js: `document.querySelector("#opsBtn7").click(); "현장 대응 누름"`, jsWait: 6000 }, { keep: true, wait: 500, w: 1280, h: 800, out: "v6_확인_7장에서_현장대응_1280.png", js },
    { keep: true, wait: 300, w: 1280, h: 800, js: `document.querySelector('#opsSt [data-ot="1"]').click(); document.querySelector('#opsSt [data-ot="1"]').click(); "두 칸 넘김"`, jsWait: 5000 }, { keep: true, wait: 300, w: 1280, h: 800, out: "v6_확인_2장_판정따르기_시각넘김_1280.png", js },
    // 2장 ↔ 3장 서로 가기, 3D에서 작업자 누르기 대신 단추로 고르기 → 다시 눌러 풀기
    { hash: "2&zone=2", wait: 5000, w: 1280, h: 800, js: `document.querySelector("#zoneInfo .xl").click(); "설비 원리 누름"`, jsWait: 3000 }, { keep: true, wait: 300, w: 1280, h: 800, out: "v6_확인_2장에서_3장으로_1280.png", js },
    { keep: true, wait: 300, w: 1280, h: 800, js: `document.querySelector("#modInfo .xl").click(); "현장 위치 누름"`, jsWait: 3000 }, { keep: true, wait: 300, w: 1280, h: 800, out: "v6_확인_3장에서_2장으로_1280.png", js },
    { hash: "2&ops=1&zone=6", wait: 6000, w: 1280, h: 800, out: "v6_확인_창크기변경_전_1280.png", js }, { keep: true, wait: 2500, w: 1024, h: 768, out: "v6_확인_창크기변경_2장_1280→1024.png", js },
    { hash: "2&ops=2&zone=6&ot=40", wait: 6000, w: 768, h: 1024, out: "v6_확인_2장_세로_768.png", js }, { hash: "7&tab=a&t=5400", wait: 5000, w: 768, h: 1024, out: "v6_확인_7장_경보탭_세로_768.png", js },
    { hash: "1", wait: 1500, w: 1280, h: 800, cdp: [["Network.enable", {}], ["Network.setCacheDisabled", { cacheDisabled: true }], ["Network.setBlockedURLs", { urls: ["*jsdelivr*"] }]] },
    { hash: "2&ops=2&zone=2", wait: 4000, w: 1280, h: 800, out: "v6_확인_인터넷없음_2장.png", js, cdp: [["Network.setBlockedURLs", { urls: [] }]] },
    { hash: "1", wait: 3000, w: 1280, h: 800, js: play(200000) },
  ]);
} else {
  const SEQ = [4680, 4740, 5280, 5400], ST = ["정상", "주의", "경고", "위험"];
  const H = [["1", "01_인트로"], ["1&it=3.5", "01_인트로_비행03.5초"], ["1&it=6.5", "01_인트로_비행06.5초"],
    ["2", "02_현장_전체"], ...[1, 2, 3, 4, 5, 6, 7].map((z) => [`2&zone=${z}`, `02_현장_구역${z}`]),
    ["2&zone=2&ops=1&ot=30", "02_운영_주의_구역2"], ["2&zone=2&ops=2&ot=40", "02_운영_이상대응_구역2"], ["2&zone=6&ops=2&ot=40", "02_운영_이상대응_구역6"], ["2&zone=7&ops=2&ot=40", "02_운영_이상대응_구역7"], ["2&zone=1&ops=2&ot=30", "02_운영_이상대응_구역1"], ["2&zone=5&ops=2&ot=40", "02_운영_이상대응_구역5"],
    ...[1, 2, 3, 4, 5, 6].map((c) => [`2&zone=6&crew=${c}`, `02_작업자${c}`]), ["2&zone=2&ops=2&ot=12&crew=6", "02_작업자6_출동중"], ["2&zone=6&open=1", "02_현장_구역6_자세히"],
    ...SEQ.map((t, i) => [`2&zone=6&t=${t}&link=1&ot=40`, `02_판정따르기_${i}${ST[i]}`]), ["2&zone=6&t=8400&link=1", "02_판정따르기_값없음"], ["2&zone=3&t=12600&link=1&ot=40", "02_판정따르기_시험구간_구역3보기"],
    ["3", "03_설비_00전체"], ["3&mod=1", "03_설비_01원료투입"], ["3&mod=2", "03_설비_02용해로"], ["3&mod=3", "03_설비_03청징조"], ["3&mod=4", "03_설비_04교반조"], ["3&mod=5", "03_설비_05성형부"], ["3&mod=6", "03_설비_06측정"], ["3&explode=1", "03_설비_분해"], ["3&mod=2&open=1", "03_설비_02용해로_자세히"],
    ["4", "04_흐름_수집"], ["4&flow=4", "04_흐름_04입력고르기"], ["4&flow=8", "04_흐름_08과거평균"], ["4&eq=feed", "04_흐름_설비_투입기"], ["4&eq=melt", "04_흐름_설비_용해로"], ["4&eq=meas", "04_흐름_설비_스캐너바"], ["4&eq=hub", "04_흐름_설비_수집함"],
    ["5", "05_학습_01입력"], ["5&card=2", "05_학습_02나누기"], ["5&card=3", "05_학습_03나란히"], ["5&card=4", "05_학습_04예측"], ["5&card=5", "05_학습_05평가"], ["5&card=6", "05_학습_06활용"],
    ["6", "06_예측_지점0"], ["6&pt=9", "06_예측_지점9"], ["6&v=1", "06_예측_학습범위와비교"], ["6&st=4&more=1", "06_예측_서랍"],
    ["7", "07_해보기_그래프탭_기본"], ["7&t=12600", "07_해보기_그래프탭_범위밖_배너"], ...SEQ.map((t, i) => [`7&tab=a&t=${t}`, `07_해보기_경보탭_${i}${ST[i]}`]), ["7&tab=a&t=8400", "07_해보기_경보탭_값없음"], ["7&tab=a&t=5400&sp=10", "07_해보기_경보탭_지점고름"], ["7&t=5400&hist=1", "07_해보기_경보탭_이력서랍"]];
  const only = process.argv[5] ? process.argv[5].split(",") : null;
  out(name, H.filter((a) => !only || only.some((o) => a[1].startsWith(o))).flatMap(([hash, n]) => n === "02_현장_전체"
    ? [{ hash, wait: 5000, w, h, js: `document.querySelector("#ovBtn").click(); "전체 보기 누름"`, jsWait: 3000 }, { keep: true, wait: 500, w, h, out: `v6_${n}_${name}.png`, js }]
    : [{ hash, wait: 7000, w, h, out: `v6_${n}_${name}.png`, js }]));
}
