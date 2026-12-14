// 그 밖의 확인 작업 목록: 자동 재생 기록, 창 크기 변경, 인터넷 없음(CDN 막기), 세로 화면. 사용: node make_extra.mjs → jobs_extra.json
import fs from "fs"; import path from "path"; import url from "url";
const dir = path.dirname(url.fileURLToPath(import.meta.url)), probe = fs.readFileSync(path.join(dir, "probe.js"), "utf8");
const base = url.pathToFileURL(path.join(dir, "..", "index.html")).href;
// 자동 재생: 0.25초마다 "장 + 고른 탭 + 서랍 + 7장 시간"을 읽어 바뀐 시각만 남긴다
const play = `new Promise(function (res) { var log = [], last = "", t0 = performance.now(); __app.play(); var iv = setInterval(function () {
  var sec = document.querySelector(".ch.in"), sel = [].map.call(sec.querySelectorAll('[aria-selected="true"], .lanes .on'), function (e) { return e.textContent.trim().slice(0, 12); }).join("/");
  var sig = sec.id + "|" + sel + "|" + (document.querySelector("#dw6").hidden ? "" : "서랍") + "|" + (sec.id === "ch7" ? document.querySelector("#sl7v").textContent : "");
  if (sig !== last) { log.push([+((performance.now() - t0) / 1000).toFixed(2), sig]); last = sig; }
  if (!__app.playing() || performance.now() - t0 > 150000) { clearInterval(iv); res(JSON.stringify({ end: +((performance.now() - t0) / 1000).toFixed(1), playing: __app.playing(), cur: __app.cur(), log: log })); } }, 250); })`;
const msg = `JSON.stringify({ msg: [].map.call(document.querySelectorAll(".ch.in .msg3d"), function (e) { return e.textContent; }), three: typeof THREE, panel: document.querySelector("#modInfo h3").textContent })`;
// 툴팁이 화면·패널 밖으로 잘리는지: 툴팁 상자와 화면 크기를 같이 남긴다
function tipJs(sel) { return `(function(){var b=document.querySelector(${JSON.stringify(sel)});b.click();var t=document.querySelector("#tip"),r=t.getBoundingClientRect();return JSON.stringify({tip:t.textContent,box:[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)],win:[innerWidth,innerHeight],hidden:t.hidden})})()`; }
const jobs = [
  { hash: "3&mod=5", wait: 5000, w: 1280, h: 800, out: "../check/tmp_resize_a.png", js: probe },
  { keep: true, wait: 2500, w: 1024, h: 768, out: "확인_창크기변경_1280→1024.png", js: probe },
  { keep: true, wait: 2500, w: 1440, h: 900, out: "확인_창크기변경_1024→1440.png", js: probe },
  { hash: "6", wait: 6000, w: 768, h: 1024, out: "06_예측_세로_768.png", js: probe, scroll: "#ch6 .fit" },
  { hash: "3&mod=5", wait: 5000, w: 1280, h: 800, out: "확인_롤회전_a.png", js: "Scene3D.zoom(-1);Scene3D.zoom(-1);Scene3D.zoom(-1);JSON.stringify({roll:Scene3D.rollRot(),t:performance.now()})", jsWait: 300 },
  { keep: true, wait: 500, w: 1280, h: 800, out: "확인_롤회전_b.png", js: "JSON.stringify({roll:Scene3D.rollRot(),t:performance.now()})" },
  { hash: "6", wait: 5000, w: 1280, h: 800, js: "JSON.stringify({th6:Scene3D.debug().cam.th,t:performance.now()})" },
  { keep: true, wait: 2000, w: 1280, h: 800, js: "JSON.stringify({th6:Scene3D.debug().cam.th,t:performance.now()})" },
  { hash: "7", wait: 4000, w: 768, h: 1024, out: "07_해보기_세로_768.png", js: probe, scroll: "#ch7 .fit" },
  // 툴팁 열린 모습(아이콘을 눌러 고정) + 5장 05·06 "자세히" 펼친 모습
  { hash: "6", wait: 5000, w: 1280, h: 800, out: "확인_툴팁_6장_Ridge_1280.png", js: tipJs('#p6 > div:not([hidden]) .gi[aria-label="자세히"]'), jsWait: 300 },
  { hash: "6&v=1", wait: 5000, w: 1280, h: 800, out: "확인_툴팁_6장_막대읽는법_1280.png", js: tipJs('#p6 > div:not([hidden]) .gi[aria-label="자세히"]'), jsWait: 300 },
  { hash: "7", wait: 4000, w: 1280, h: 800, out: "확인_툴팁_7장_끊는시점_1280.png", js: tipJs("#gAn .gi"), jsWait: 300 },
  { hash: "5&card=5&open=1", wait: 5000, w: 1280, h: 800, out: "확인_5장05_자세히_1280.png", js: probe },
  { hash: "5&card=6&open=1", wait: 5000, w: 1280, h: 800, out: "확인_5장06_자세히_1280.png", js: probe },
  { hash: "1", wait: 1500, w: 1280, h: 800, cdp: [["Network.enable", {}], ["Network.setCacheDisabled", { cacheDisabled: true }], ["Network.setBlockedURLs", { urls: ["*jsdelivr*"] }]] },
  { hash: "3&mod=5", wait: 4000, w: 1280, h: 800, out: "확인_인터넷없음_3장.png", js: msg },
  { hash: "7&t=12600", wait: 3000, w: 1280, h: 800, out: "확인_인터넷없음_7장.png", js: probe, cdp: [["Network.setBlockedURLs", { urls: [] }]] },
  { hash: "1", wait: 3000, w: 1280, h: 800, js: play },
];
fs.writeFileSync(path.join(dir, "jobs_extra.json"), JSON.stringify({ port: 9366, base, out_dir: path.join(dir, "..", "cap"), errors_out: "../check/result_extra.json", jobs }, null, 1));
console.log(jobs.length, "jobs");
