// 5차 확인 꼭 고칠 것 3: 2장 7구역+전체, 1장 비행 4시점에서 3D 위 글자(눈길 글자·제목·장 번호)의 대비를 캡처 픽셀로 잰다.
// 글자를 투명하게 한 화면을 check/ctr3/에 찍고 글자 상자(px)를 남긴다 → python up3_contrast.py 가 상자 안 바탕 픽셀로 계산한다
// 사용: node make_jobs_up3_ctr.mjs → node cdp_cap.mjs jobs_up3_ctr.json → python up3_contrast.py
import fs from "fs"; import path from "path"; import url from "url";
const dir = path.dirname(url.fileURLToPath(import.meta.url)), base = url.pathToFileURL(path.join(dir, "..", "index.html")).href;
const js = (ov) => `(function(){${ov ? 'document.querySelector("#ovBtn").click();' : ""}var sec=document.querySelector(".ch.in"),R={},bx=function(e){var g=document.createRange();g.selectNodeContents(e);var r=g.getBoundingClientRect();return [Math.floor(r.left),Math.floor(r.top),Math.ceil(r.right),Math.ceil(r.bottom)]};
  [["eye",sec.querySelector(".eye")],["title",sec.querySelector("h2")],["cur",document.querySelector("#pager .cur")],["tot",document.querySelector("#pager .tot")]].forEach(function(a){if(!a[1])return;R[a[0]]=bx(a[1]);a[1].style.color="transparent"});
  document.querySelector("#pager .bar").style.visibility="hidden";return JSON.stringify(R)})()`;
const V = [["1&it=0", "1장_00초"], ["1&it=3.5", "1장_03.5초"], ["1&it=6.5", "1장_06.5초"], ["1&it=9.99", "1장_10초"], ["2", "2장_전체", 1], ...[1, 2, 3, 4, 5, 6, 7].map((z) => ["2&zone=" + z, "2장_구역" + z])];
const jobs = [[1280, 800], [1024, 768]].flatMap(([w, h]) => V.map(([hash, n, ov]) => ({ hash, wait: 6000, w, h, out: `${n}_${w}.png`, js: js(ov), jsWait: ov ? 3000 : 300 })));
fs.writeFileSync(path.join(dir, "jobs_up3_ctr.json"), JSON.stringify({ port: 9366, base, out_dir: path.join(dir, "ctr3"), errors_out: "../result_up3_ctr.json", jobs }, null, 1)); console.log(jobs.length, "jobs");
