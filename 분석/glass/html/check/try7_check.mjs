// 7장 대조: 화면에 뜬 글자(#7&check=1 덤프) ↔ glass_data.js G_TRY7.rows(김파고가 model/predict.py로 계산한 표). 235칸 전부 + 범위 밖 요청 4건
// 사용: node try7_check.mjs  (먼저 jobs_try7.json으로 cdp_cap.mjs 실행)
import fs from "fs"; import path from "path"; import url from "url"; import assert from "assert";
const dir = path.dirname(url.fileURLToPath(import.meta.url));
globalThis.window = {}; new Function("window", fs.readFileSync(path.join(dir, "..", "glass_data.js"), "utf8"))(globalThis.window);
const T = window.G_TRY7, C = {}; T.cols.forEach((c, i) => (C[c] = i));
const dom = JSON.parse(fs.readFileSync(path.join(dir, "try7_dom.json"), "utf8"));
let bad = 0, clamp = [];
for (const d of dom) {
  const want = Math.max(0, Math.min(T.rows.length - 1, d.ask)), r = T.rows[want];
  if (d.ask !== want) clamp.push(`요청 ${d.ask} → 표시 ${d.i}칸(${d.min})`);
  const ok = d.i === want && d.min === r[C.t] / 60 + "분" && +d.out === r[C.n_out] && d.pred === r[C.pred_p0].toFixed(2) + " mm" &&
    (r[C.y_p0] == null ? d.base.includes(want === T.rows.length - 1 ? "기록 끝(60초 뒤 값 없음)" : "실제 값 없음") : d.base.includes("실제 " + r[C.y_p0].toFixed(2) + " mm")) &&   // 새 칸 y_p0(실제 10초 평균)
    d.grp.match(/\d+/g).map(Number).join() === [r[C.n_out_raw], r[C.n_out_proc], r[C.n_out_comb]].join() &&
    (r[C.persist_p0] == null ? d.base.includes("기준 없음") : d.base.includes("유지 " + r[C.persist_p0].toFixed(2) + " mm")) && (d.chip === "학습 범위 밖") === (r[C.n_out] > 0);
  if (!ok) { bad++; if (bad < 6) console.log("불일치", JSON.stringify(d), JSON.stringify(r)); }
}
const pick = [0, 60, 140, 141, 150, 187, 210, 234].map((i) => { const d = dom.find((x) => x.ask === i), r = T.rows[i]; return `| ${r[C.t]} | ${r[C.part]} | ${r[C.n_out]} (${r[C.n_out_raw]}/${r[C.n_out_proc]}/${r[C.n_out_comb]}) | ${r[C.pred_p0]} | ${d.out} (${d.grp.match(/\d+/g).join("/")}) | ${d.pred} ${d.base} | ${d.chip} |`; });
const out = { rows: dom.length, mismatch: bad, clamp, sample: pick };
fs.writeFileSync(path.join(dir, "try7_result.json"), JSON.stringify(out, null, 1));
console.log("대조", dom.length, "건 / 불일치", bad); console.log("| t(초) | 구간 | 표: 못 본 입력(원료/공정/온도) | 표: 예측 | 화면: 못 본 입력 | 화면: 예측 | 화면 칩 |\n|---|---|---|---|---|---|---|\n" + pick.join("\n")); console.log(clamp.join("\n"));
assert.strictEqual(bad, 0);
