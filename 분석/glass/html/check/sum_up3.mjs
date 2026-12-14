// 고도화 검사 요약: node sum_up.mjs 1280 1024 extra → 화면에 찍고 up3_summary_<이름>.txt로 남긴다
import fs from "fs"; import path from "path"; import url from "url";
const dir = path.dirname(url.fileURLToPath(import.meta.url)), L = [], say = (...a) => { const s = a.join(" "); console.log(s); L.push(s); };
// 상태 4색 대비(WCAG 상대 휘도). 색 값은 style.css --a0~--a3에서 읽는다
const css = fs.readFileSync(path.join(dir, "..", "style.css"), "utf8"), lum = (h) => { const c = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((v) => (v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4)); return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]; };
const AC = [0, 1, 2, 3].map((i) => new RegExp("--a" + i + ":\\s*(#[0-9a-fA-F]{6})").exec(css)[1]);
for (const name of process.argv.slice(2)) {
  L.length = 0;
  const r = JSON.parse(fs.readFileSync(path.join(dir, `result_up3_${name}.json`), "utf8")), jobs = JSON.parse(fs.readFileSync(path.join(dir, `jobs_up3_${name}.json`), "utf8")).jobs.filter((j) => j.js);
  const errs = r.errors.filter((e) => !/Tracking Prevention/.test(e.text));
  say(`# ${name}: 콘솔 기록 ${r.errors.length}건 중 Tracking Prevention 경고(브라우저가 CDN 저장소 접근을 막았다는 알림)를 뺀 오류·경고 ${errs.length}건`); errs.forEach((e) => say("  ", e.job, e.kind, e.text.slice(0, 300)));
  say("상태 색 대비(#000 바탕 위 글자·아이콘 = 그 색 바탕 위 #000 글자):", ["정상", "주의", "경고", "위험"].map((n, i) => `${n} ${AC[i]} ${((lum(AC[i]) + .05) / .05).toFixed(2)}:1`).join(" / "));
  let tot = { ov: 0, clip: 0, over: 0, minF: 99, minC: 99 };
  r.results.forEach((x, i) => { const j = jobs[i] || {}, nm = (x.job || j.tag || "(이어서 " + i + ")").replace(/^up3_|\.png$/g, ""); let o; try { o = JSON.parse(x.js); } catch (e) { say(nm, "|", String(x.js).slice(0, 1500)); return; }
    if (!o.ch) { say(nm, "|", JSON.stringify(o).slice(0, 3000)); return; }
    tot.ov += o.overlap; tot.clip += o.clipN; tot.over += o.overflow.length; tot.minF = Math.min(tot.minF, o.minFont); tot.minC = Math.min(tot.minC, o.minContrast);
    say(nm, "| 겹침", o.overlap, "| 최소 글자", o.minFont, "| 잘림", o.clipN, "| 넘침", o.overflow.length, "| 최저 대비(검정 바탕)", o.minContrast, o.onColor ? "(색 바탕 위 검정 글자 " + o.onColor + "곳은 위 상태 색 대비)" : "", "| 글 최소", o.textMin, "| 3D", o.s3.draw ? o.s3.mode + " 호출 " + o.s3.draw.calls + " 삼각형 " + o.s3.draw.triangles : o.s3, o.s3.box ? "상자 " + JSON.stringify(o.s3.box) : "");
    if (o.overlap || o.clipN || o.overflow.length) say("    ", JSON.stringify(o.pairs), JSON.stringify(o.clip), JSON.stringify(o.overflow));
    if (o.h3) say("     h3:", JSON.stringify(o.h3[0]), "줄 수", Math.round(o.h3[1] / o.h3[2]), "| 3D 이름표:", JSON.stringify(o.s3.labels || null));
    if (o.al) { const a = o.al; say("     up2:", "번호 줄", a.numsVis, "판 밖 번호", a.numsOut, "| 소리 단추", JSON.stringify(a.sndT), a.sndOver ? "[넘침]" : "", "| 판정 근거 줄 수", a.basisLines, JSON.stringify(a.basisRows), "| 고른 탭 테두리/바탕", a.selTab); say("     7장:", "탭", a.app.tab, "| t", a.app.t, "| 라인", a.ls ?? "(그래프 탭)", "| 탭 칩", a.tab, "| 배너", a.ban ? JSON.stringify(a.rect["#ban7"]) + " 간격 " + JSON.stringify(a.banGap) + " " + a.ban + " / " + a.banS : "없음", "| 배지", JSON.stringify(a.rect["#badge7"]), a.badgeT, "| 범위 줄", a.rng, "| 도움말", a.help, "| 이력 구분 건수", JSON.stringify(a.app.kinds), "| 표 머리", a.th, "| ⓘ", JSON.stringify(a.tips), "| 한계 줄", a.hlim, "| d28", a.d28, "| 설명", a.lsd, "| 근거", a.basis, "| 소리", a.snd, "| 자동 재생 4칸 t", a.app.seq.join("·"), "| 출처 줄", a.srcLines);
      if (a.ls) say("         ", "칩:", a.chips.join(", "), "| 선택 줄:", a.sel, "| 이력:", a.hist, "| 3D:", JSON.stringify(a.d3), "| 번호 x:", a.nums.join(","), a.hrows ? "| 서랍 " + a.hn + "행·점 " + a.hdots + ": " + a.hrows.join(" / ") : ""); } });
  say(`합계: 겹침 ${tot.ov} / 잘림 ${tot.clip} / 넘침 ${tot.over} / 최소 글자 ${tot.minF}px / 최저 대비(검정 바탕 위) ${tot.minC}`);
  fs.writeFileSync(path.join(dir, `up3_summary_${name}.txt`), L.join("\n") + "\n");
}
