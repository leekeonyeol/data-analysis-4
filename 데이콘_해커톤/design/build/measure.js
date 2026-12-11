(async () => {
  await document.fonts.ready;
  const mm = px => +(px * 25.4 / 96).toFixed(2);
  const pt = px => +(px * 0.75).toFixed(2);
  const lum = c => { const [r, g, b] = c.match(/[\d.]+/g).slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const b = getComputedStyle(e).backgroundColor; const a = b.match(/[\d.]+/g); if (a.length < 4 || +a[3] === 1) return b; if (+a[3] > 0) return 'rgb(255,255,255)'; } return 'rgb(255,255,255)'; }; // shortcut: semi-transparent white overlay counted as white
  const pages = [...document.querySelectorAll('.page')].map(pg => {
    const body = pg.querySelector('.body'), bb = body.getBoundingClientRect(), pb = pg.getBoundingClientRect();
    let maxBottom = 0, deep = '';
    body.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.height && r.bottom > maxBottom) { maxBottom = r.bottom; deep = e.tagName + '.' + e.className; } });
    const h2 = pg.querySelector('h2');
    const sizes = {}, pairs = {};
    const tw = document.createTreeWalker(pg, NodeFilter.SHOW_TEXT);
    let chars = 0;
    for (let n; n = tw.nextNode();) {
      if (!n.nodeValue.trim()) continue;
      const cs = getComputedStyle(n.parentElement);
      const k = pt(parseFloat(cs.fontSize)); sizes[k] = (sizes[k] || 0) + n.nodeValue.trim().length;
      const bg = bgOf(n.parentElement), key = cs.color + ' on ' + bg;
      const a = lum(cs.color), b = lum(bg); pairs[key] = +((Math.max(a, b) + .05) / (Math.min(a, b) + .05)).toFixed(2);
      if (n.parentElement.closest('.body') && !n.parentElement.closest('table,.fig,.cap,.tt')) chars += n.nodeValue.replace(/\s+/g, ' ').length;
    }
    // 요소가 자기 상자 밖으로 넘치는 곳 (그림 안 글자 겹침 확인용)
    const spills = [];
    pg.querySelectorAll('.fig *, td, th').forEach(e => { if (e.clientWidth && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1)) spills.push(`${e.tagName}.${e.className} "${e.textContent.trim().slice(0, 20)}" sw${e.scrollWidth}/cw${e.clientWidth} sh${e.scrollHeight}/ch${e.clientHeight}`); });
    // 그림 안 직계 자식이 그림 상자 밖으로 나간 곳
    pg.querySelectorAll('.fig').forEach(f => { const fr = f.getBoundingClientRect(); f.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > fr.right + 1 || r.bottom > fr.bottom + 4 || r.left < fr.left - 1 || r.top < fr.top - 1)) spills.push(`OUT-OF-FIG ${e.tagName}.${e.className} "${e.textContent.trim().slice(0, 20)}"`); }); });
    const paras = [...body.querySelectorAll('p')].map(p => { const rg = document.createRange(), cnt = {}; const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); for (let t; t = w.nextNode();) for (let i = 0; i < t.length; i++) { rg.setStart(t, i); rg.setEnd(t, i + 1); const r = rg.getClientRects()[0]; if (r && !t.parentElement.closest('.fn')) { const k = Math.round(r.bottom / 8); cnt[k] = (cnt[k] || 0) + 1; } } const maxLine = Math.max(...Object.values(cnt)); const lh = parseFloat(getComputedStyle(p).lineHeight), lines = Math.round(p.getBoundingClientRect().height / lh); return { maxLine, lines, chars: p.textContent.length, avg: +(p.textContent.length / lines).toFixed(1), widthMm: mm(p.getBoundingClientRect().width) }; });
    const lhBody = parseFloat(getComputedStyle(body).lineHeight);
    return { id: pg.id, pageMm: [mm(pb.width), mm(pb.height)], bodyMm: [mm(bb.width), mm(bb.height)],
      scrollH: body.scrollHeight, clientH: body.clientHeight, overflowMm: mm(maxBottom - bb.bottom), overflowLines: +((maxBottom - bb.bottom) / lhBody).toFixed(1), deepest: deep,
      titleLines: Math.round(h2.getBoundingClientRect().height / parseFloat(getComputedStyle(h2).lineHeight)),
      fontPt: sizes, contrast: pairs, bodyChars: chars, paras, tables: body.querySelectorAll('table').length, figs: body.querySelectorAll('.fig').length, spills,
      figsMm: [...pg.querySelectorAll('.fig')].map(f => [mm(f.getBoundingClientRect().width), mm(f.getBoundingClientRect().height)]),
      cols: [...body.children].map(c => { let m = 0; (c.children.length && !c.matches('.fig,p') ? [...c.querySelectorAll('*')] : [...c.querySelectorAll('span,b'), ...(c.matches('.fig') ? [c] : [])]).forEach(e => { const r = e.getBoundingClientRect(); if (r.height) m = Math.max(m, r.bottom); }); return mm(m - bb.bottom); }), fontFamily: getComputedStyle(body).fontFamily, fontsOk: document.fonts.check('10.5pt "Malgun Gothic"') };
  });
  return pages;
})()
