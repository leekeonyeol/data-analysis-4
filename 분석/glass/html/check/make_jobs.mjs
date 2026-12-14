// 캡처·검사 작업 목록을 만든다. 사용: node make_jobs.mjs <이름> <폭> <높이> → jobs_<이름>.json (그 뒤 node cdp_cap.mjs jobs_<이름>.json)
import fs from "fs"; import path from "path"; import url from "url";
const dir = path.dirname(url.fileURLToPath(import.meta.url)), [name, w, h] = [process.argv[2] || "1280", +(process.argv[3] || 1280), +(process.argv[4] || 800)];
const probe = fs.readFileSync(path.join(dir, "probe.js"), "utf8");
const base = url.pathToFileURL(path.join(dir, "..", "index.html")).href;
const H = [["1", "01_인트로"], ["2&zone=5", "02_현장_구역5"], ["2&zone=1", "02_현장_구역1"], ["1&it=0", "01_인트로_비행00초"], ["1&it=2.5", "01_인트로_비행02.5초"], ["1&it=5", "01_인트로_비행05초"], ["1&it=7.5", "01_인트로_비행07.5초"], ["1&it=9.99", "01_인트로_비행10초"], ["3", "03_설비_00전체"], ["3&mod=1", "03_설비_01원료투입"], ["3&mod=2", "03_설비_02용해로"], ["3&mod=3", "03_설비_03청징조"], ["3&mod=5", "03_설비_05성형부"], ["3&mod=6", "03_설비_06측정"], ["3&mod=4", "03_설비_04교반조"], ["3&explode=1", "03_설비_분해"],
  ["4", "04_흐름_수집"], ["4&flow=4", "04_흐름_04입력고르기"], ["4&flow=6", "04_흐름_06저장잠금"], ["4&flow=8", "04_흐름_08과거평균"], ["5", "05_학습_01입력"], ["5&card=2", "05_학습_02나누기"], ["5&card=3", "05_학습_03나란히"], ["5&card=3&lane=sup", "05_학습_03지도학습만"], ["5&card=3&lane=unsup", "05_학습_03비지도학습만"], ["5&card=4", "05_학습_04예측"], ["5&card=5", "05_학습_05평가"], ["5&card=6", "05_학습_06활용"],
  ["6", "06_예측_지점0"], ["6&pt=9", "06_예측_지점9"], ["6&v=1", "06_예측_학습범위와비교"], ["6&st=4&more=1", "06_예측_서랍"], ["7", "07_해보기_기본"], ["7&t=12600", "07_해보기_범위밖"]];
const only = process.argv[5] ? process.argv[5].split(",") : null;
const jobs = H.filter((a) => !only || only.some((o) => a[1].startsWith(o))).map(([hash, n]) => ({ hash, wait: 7000, w, h, out: `${n}_${name}.png`, js: probe }));
fs.writeFileSync(path.join(dir, `jobs_${name}.json`), JSON.stringify({ port: 9366, base, out_dir: path.join(dir, "..", "cap"), errors_out: `../check/result_${name}.json`, jobs }, null, 1));
console.log(jobs.length, "jobs", base);
