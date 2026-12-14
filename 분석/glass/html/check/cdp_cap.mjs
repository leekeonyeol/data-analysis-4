// 헤드리스 Edge를 CDP로 조작: 장별 캡처, 콘솔 오류 수집, 창 크기 변경, 7장 검증 DOM 읽기
// 사용: node cdp_cap.mjs jobs.json   (jobs: {port, base, out_dir, jobs:[{hash, wait, out, w, h, js, dump}]})
import fs from "fs";
import path from "path";
const cfg = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let ws, id = 0, cur = "";
const pending = new Map(), errors = [];
function send(method, params = {}) {
  return new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
}
async function main() {
  let list;
  for (let k = 0; k < 40; k++) { try { list = await (await fetch(`http://127.0.0.1:${cfg.port}/json/list`)).json(); if (list.find((t) => t.type === "page")) break; } catch {} await sleep(250); }
  const page = list.find((t) => t.type === "page");
  ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener("open", r));
  ws.addEventListener("message", (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); return; }
    if (m.method === "Runtime.exceptionThrown") errors.push({ job: cur, kind: "exception", text: m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text });
    if (m.method === "Runtime.consoleAPICalled" && (m.params.type === "error" || m.params.type === "warning")) errors.push({ job: cur, kind: "console." + m.params.type, text: m.params.args.map((a) => a.value ?? a.description).join(" ") });
    if (m.method === "Log.entryAdded" && (m.params.entry.level === "error" || m.params.entry.level === "warning")) errors.push({ job: cur, kind: "log." + m.params.entry.level, text: m.params.entry.text + " " + (m.params.entry.url || "") });
  });
  await send("Page.enable"); await send("Runtime.enable"); await send("Log.enable");
  const results = [];
  for (const j of cfg.jobs) {
    cur = j.out || j.hash;
    await send("Emulation.setDeviceMetricsOverride", { width: j.w || 1440, height: j.h || 900, deviceScaleFactor: 1, mobile: false });
    if (!j.keep) { await send("Page.navigate", { url: "about:blank" }); await sleep(200); await send("Page.navigate", { url: cfg.base + "#" + j.hash }); }
    await sleep(j.wait || 3000);
    if (j.cdp) { for (const c of j.cdp) { await send(c[0], c[1]); await sleep(c[2] || 100); } }
    if (j.js) { const r = await send("Runtime.evaluate", { expression: j.js, awaitPromise: true, returnByValue: true }); if (j.jsWait) await sleep(j.jsWait); results.push({ job: cur, js: r.result?.value }); }
    if (j.dump) { const r = await send("Runtime.evaluate", { expression: j.dump, returnByValue: true }); fs.writeFileSync(path.join(cfg.out_dir, j.dumpOut), typeof r.result.value === "string" ? r.result.value : JSON.stringify(r.result.value)); }
    if (j.scroll) {   // 장 안에서 스크롤하는 화면(768 세로): 한 화면씩 내리며 조각(_0, _1 …)을 찍는다. 둘째 조각부터 고정 머리줄은 숨긴다. stitch.py가 이어 붙인다
      const ev = async (x) => (await send("Runtime.evaluate", { expression: x, returnByValue: true })).result.value, q = "document.querySelector(" + JSON.stringify(j.scroll) + ")";
      const H = await ev(q + ".scrollHeight"), vh = await ev(q + ".clientHeight"), tops = [];
      for (let k = 0; k * vh < H; k++) { tops.push(await ev(q + ".scrollTop=" + k * vh + ";document.querySelector('#hd').style.visibility=" + (k ? "'hidden'" : "''") + ";" + q + ".scrollTop")); await sleep(500);
        const s = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(path.join(cfg.out_dir, j.out.replace(".png", "_" + k + ".png")), Buffer.from(s.data, "base64")); }
      await ev(q + ".scrollTop=0;document.querySelector('#hd').style.visibility=''"); results.push({ job: cur + " tiles", js: JSON.stringify({ out: j.out, H, tops }) }); console.log("done", cur, "tiles", tops.length); continue;
    }
    if (j.out) { const s = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(path.join(cfg.out_dir, j.out), Buffer.from(s.data, "base64")); }
    console.log("done", cur);
  }
  fs.writeFileSync(path.join(cfg.out_dir, cfg.errors_out || "console_errors.json"), JSON.stringify({ errors, results }, null, 1));
  console.log("errors:", errors.length);
  ws.close();
}
main().catch((e) => { console.error(e); process.exit(1); });
