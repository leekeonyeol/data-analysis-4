from build import *

# ---------- 쪽 11
def p11(widths=(50, 115, 102), big=True):
    xs = [28, 80.5, 133, 185.5, 238]; d = 3 if big else 0; H = 48 if big else 42
    D = [('1차 기획서', '1/4 10:00', ['이 문서']), ('2차 UX/UI 설계', '1/12 10:00', ['화면 A~D 설계·이동·상태별 화면']), ('3차 프로토타입', '1/20 10:00', ['예시 대회 1건으로 한 바퀴', '범위 밖: 내부 DB·로그인·알림']),
         ('발표 자료', '1/23 10:00', ['시연 순서, 검증 결과']), ('도입(대회 이후)', '미정', ['내부 DB·운영진 권한·한 곳 시범'])]
    sv = pa(f'M8 {18+d} H{xs[3]}', head=False) + pa(f'M{xs[3]} {18+d} H259', dash=True)
    f = ''
    for i, (x, (nm, dl, dn)) in enumerate(zip(xs, D)):
        f += A(x, 0, 0, 14 + d * .67, 'up', f'<span class="t10">{nm}</span><span>{dl}</span>')
        f += A(x, 16 + d, 0, 0, 'dot', '', 'background:#B3400F;border-color:#B3400F;' if i == 0 else '')
        inner = ''.join(f'<span{" class=b" if k == 0 else ""}>{s}</span>' for k, s in enumerate(dn))
        if i == 2: inner += '<div class="row" style="margin-top:.5mm">' + ARF.join(f'<span class="bk ctr" style="height:6mm;padding:0 1.5mm;white-space:nowrap">{s}</span>' for s in ['① + 확인함', '③', '② 화면만']) + '</div>'
        f += A(x, 22.5 + d * 1.5, 62 if i == 2 else 42, 0, 'dn', inner)
    fig = f'<div class="fig f12 ab" style="width:267mm;height:{H}mm">{SV(267, H, sv)}{f}</div>'
    t = table(11, 4, list(widths))
    return page(11, f'<div class="c12">{fig}{cap(11)}</div><div class="c12 mt">{t}</div><div class="c12 mt">{para(11, 0, "w6")}</div>')

# ---------- 쪽 12
def p12():
    t = table(12, 5, [22, 60, 185])
    rows = [('이 기획서:', ['AI가 쓴다', '사람이 정한다', '원자료와 대조한다']), ('준비 브리핑:', ['AI 초안', '운영진 확인', '게시'])]
    f = '<div class="fig col" style="width:267mm;height:54mm;justify-content:center;gap:14mm;position:relative;font-size:10.5pt">'
    for lb, bs in rows:
        f += f'<div class="row"><span class="b" style="width:30mm;flex:none">{lb}</span>' + AR.join(f'<div class="bk ctr b{" hot" if i == 1 else ""}" style="width:65mm;height:18mm;flex:none">{s}</div>' for i, s in enumerate(bs)) + '</div>'
    f += f'<span style="position:absolute;left:{30 + 65 + 21 + 32.5}mm;top:20mm;height:14mm;border-left:.75pt dashed #000"></span></div>'
    return page(12, f'<div class="c12">{t}</div><div class="c12 mt">{f}{cap(12)}</div><div class="c16 mt">{para(12, 0)}</div><div class="c712 mt">{para(12, 1)}{para(12, 2)}</div>')

# ---------- 쪽 13
def p13():
    rows = tbl(13, 6)['rows'][1:]; prev = {id(r): (rows[i - 1][0][:2] if i else r[0][:2]) for i, r in enumerate(rows)}
    key = lambda r: r[1].startswith('신청 →')
    rowcls = lambda r: 'key' if key(r) else ('layer' if prev[id(r)] != r[0][:2] else '')
    def cell(r, j, c):
        if j == 0: return (T(c).replace('(참고)', '<wbr>(참고)'), '')
        return (T(c), 'acc' if key(r) and j == 1 else '')
    t = table(13, 6, [16, 46, 98, 42, 65], rowcls, cell)
    return page(13, f'<div class="c16">{para(13, 0)}</div><div class="c712">{para(13, 1)}</div><div class="c12 mt">{t}</div><div class="c12 aux" style="margin-top:2mm">{T(P[13]["body"][2])}</div>')

# ---------- 쪽 14
def p14():
    sv = pa('M30 15.25 H36 V7 H41.5') + pa('M36 15.25 V23.5 H41.5') + pa('M100 7 H105.5') + pa('M100 23.5 H105.5') + pa('M151 7 H153 V23.5 H151', head=False)
    f = A(0, 7.25, 30, 16, 'bk ctr b', '한 대회의 신청자', 'padding:0 1mm;')
    f += A(42, 1, 58, 12, 'bk ctr b', '절반: 신청 직후<br>준비 브리핑을 먼저 본다', 'border:1.5pt solid #B3400F;padding:0 2mm;') + A(42, 17.5, 58, 12, 'bk ctr b', '절반: 지금처럼 대회안내가 먼저(브리핑은 메뉴에서 열 수 있다)', 'padding:0 1.5mm;text-wrap:balance;')
    for y in (7, 23.5): f += A(106.5, y - 2.2, 21, 0, '', '첫 제출 비율', 'white-space:nowrap;') + A(128, y - 2.75, 22, 5.5, 'bk', '', 'border-radius:0;')
    f += A(155, 8.5, 21, 0, 'b', '비교') + A(155, 13, 21.3, 0, '', '가릴 수 있는 차이 약 15%p')
    f += A(42, 30.4, 0, 0, 'dash', '가정: 플랫폼이 첫 화면을 나눈다', 'padding:.8mm 1.5mm;white-space:nowrap;')
    fig = f'<div class="fig ab" style="width:176.3mm;height:36mm">{SV(176.3, 36, sv)}{f}</div>'
    b = P[14]['body']
    left = (f'<div class="c18">{fig}<div style="display:grid;grid-template-columns:1fr 1fr;column-gap:5mm;margin-top:3mm">'
            f'<div>{para(14, 0)}{para(14, 1)}</div><div class="col" style="justify-content:space-between">{cap(14, 0, 'cap" style="margin-top:0')}<p class="rule" style="border-top:.75pt solid #000;margin-top:4mm">{T(b[3])}</p></div></div></div>')
    right = f'<div class="c912">{table(14, 7, [30, 55.7])}<div class="aux" style="margin-top:2mm">{T(b[2])}</div></div>'
    src = P[14]['tables'][-1]['rows'][1:]; assert len(src) == 9
    items = ''.join(f'<div>[{n}] {html.escape(nm)}<br><a href="{u}">{u}</a></div>' for n, nm, u in src)
    foot = (f'<div class="c12" style="margin-top:5mm"><div class="row" style="align-items:baseline;gap:4mm;margin-bottom:3pt"><h3 style="margin:0">{P[14]["h3"][0]}</h3>'
            f'<span style="font-size:8pt;line-height:1.35">{html.escape(b[4])}</span></div><div class="src">{items}</div></div>')
    return page(14, left + right + foot)

PAGES = [p11, p12, p13, p14]
