// v6 검사 요약: node sum_v6.mjs 1280 1024 extra → v6_summary_<이름>.txt
import fs from "fs"; import path from "path"; import url from "url";
const dir = path.dirname(url.fileURLToPath(import.meta.url)), L = [], say = (...a) => { const s = a.join(" "); console.log(s); L.push(s); };
for (const name of process.argv.slice(2)) {
  L.length = 0;
  const r = JSON.parse(fs.readFileSync(path.join(dir, `result_v6_${name}.json`), "utf8")), jobs = JSON.parse(fs.readFileSync(path.join(dir, `jobs_v6_${name}.json`), "utf8")).jobs.filter((j) => j.js);
  const errs = r.errors.filter((e) => !/Tracking Prevention/.test(e.text));
  say(`# ${name}: 콘솔 기록 ${r.errors.length}건 중 Tracking Prevention 경고를 뺀 오류·경고 ${errs.length}건`); errs.forEach((e) => say("  ", e.job, e.kind, e.text.slice(0, 300)));
  let tot = { n: 0, ov: 0, clip: 0, over: 0, minF: 99, minC: 99, calls: 0, tri: 0 };
  r.results.forEach((x, i) => { const j = jobs[i] || {}, nm = (x.job || j.tag || "(이어서 " + i + ")").replace(/^v6_|\.png$/g, ""); let o; try { o = JSON.parse(x.js); } catch (e) { say(nm, "|", String(x.js).slice(0, 1500)); return; }
    if (!o.ch) { say(j.tag || nm, "|", JSON.stringify(o).slice(0, 6000)); return; }
    tot.n++; tot.ov += o.overlap; tot.clip += o.clipN; tot.over += o.overflow.length; tot.minF = Math.min(tot.minF, o.minFont); tot.minC = Math.min(tot.minC, o.minContrast); if (o.s3.draw) { tot.calls = Math.max(tot.calls, o.s3.draw.calls); tot.tri = Math.max(tot.tri, o.s3.draw.triangles); }
    say(nm, "| 겹침", o.overlap, "| 최소 글자", o.minFont, "| 잘림", o.clipN, "| 넘침", o.overflow.length, "| 최저 대비", o.minContrast, o.minContrastEl, "| 글 최소", o.textMin, "| 3D", o.s3.draw ? o.s3.mode + " 호출 " + o.s3.draw.calls + " 삼각형 " + o.s3.draw.triangles : o.s3, "| 28px 미만 단추", JSON.stringify(o.small));
    if (o.overlap || o.clipN || o.overflow.length) say("    ", JSON.stringify(o.pairs), JSON.stringify(o.clip), JSON.stringify(o.overflow));
    if (o.ops) say("     2장:", JSON.stringify(o.ops.app.d3 ? { link: o.ops.app.link, mode: o.ops.app.mode, zone: o.ops.app.zone, ln: o.ops.app.ln, crew: o.ops.app.crew } : o.ops.app), "| 상태 줄:", o.ops.strip, "| 눈길:", o.ops.eye, "| 제목:", o.ops.h3, "| 줄:", JSON.stringify(o.ops.rows), "| 단추:", o.ops.seg, "| 따르기", o.ops.link, "| 작업자:", JSON.stringify(o.ops.crew), "| 3D 작업자:", JSON.stringify(o.ops.app.d3 && o.ops.app.d3.crew), "| 카드", JSON.stringify(o.ops.card), "| 이름표", JSON.stringify(o.s3.labels || null));
    if (o.op3 && o.op3.length) say("     3장 운전자 시점:", JSON.stringify(o.op3)); });
  say(`합계 ${tot.n}건: 겹침 ${tot.ov} / 잘림 ${tot.clip} / 넘침 ${tot.over} / 최소 글자 ${tot.minF}px / 최저 대비(검정 바탕 위) ${tot.minC} / 그리기 호출 최대 ${tot.calls} / 삼각형 최대 ${tot.tri}`);
  fs.writeFileSync(path.join(dir, `v6_summary_${name}.txt`), L.join("\n") + "\n");
}
