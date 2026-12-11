(() => { const mm = px => +(px * 25.4 / 96).toFixed(1);
 return [...document.querySelectorAll('.page')].map(pg => { const b = pg.querySelector('.body').getBoundingClientRect();
  const vis = [...pg.querySelectorAll('.body .fig, .body table')].map(e => { const r = e.getBoundingClientRect(); return [e.tagName, mm(r.width), mm(r.height)] });
  const area = vis.reduce((s, v) => s + v[1] * v[2], 0);
  const kids = [...pg.querySelector('.body').children].map(c => [c.className.slice(0, 12), mm(c.getBoundingClientRect().top - b.top), mm(c.getBoundingClientRect().bottom - b.top)]);
  const cells = [...pg.querySelectorAll('td,th')].map(c => Math.round((c.clientHeight - parseFloat(getComputedStyle(c).paddingTop) * 2) / parseFloat(getComputedStyle(c).lineHeight)));
  const lines = {}; cells.forEach(n => lines[n] = (lines[n] || 0) + 1);
  const p14 = pg.id === 'p14' ? [...pg.querySelectorAll('.c912 > *, .c18 > *')].map(c => [c.className || c.tagName, mm(c.getBoundingClientRect().top - b.top), mm(c.getBoundingClientRect().bottom - b.top)]) : undefined;
  return { id: pg.id, vis, ratio: +(area / (mm(b.width) * mm(b.height)) * 100).toFixed(1), cellLines: lines, kids, p14 } }) })()
