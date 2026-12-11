# 원고 v4 → 기획서.html (본문·표는 원고에서 그대로 읽고, 그림 라벨만 여기 적는다. 라벨은 check.py가 지시문과 대조한다)
import re, html, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ms import parse
P = parse()
CH = {1: '1. 제안 요약', 2: '2. 문제 정의 및 근거', 3: '2. 문제 정의 및 근거', 4: '2. 문제 정의 및 근거', 5: '3. 핵심 기능', 6: '3. 핵심 기능',
      7: '4. AI 활용 계획', 8: '5. 사용자 시나리오', 9: '6. UX/UI 설계 방향', 10: '6. UX/UI 설계 방향', 11: '7. 구현 계획', 12: '7. 구현 계획',
      13: '8. 기대 효과 및 검증 계획', 14: '8. 기대 효과 및 검증 계획'}
for n in (1, 2, 5, 7, 8, 9, 11, 13): assert P[n]['chap'] == CH[n], n

def T(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return re.sub(r'([^\s<>]+?)((?:\[\d+\])+)', lambda m: f'<span class="nw">{m[1]}<span class="fn">{m[2]}</span></span>', s)
def para(pg, i, cls=''): return f'<p class="{cls}">{T(P[pg]["body"][i])}</p>'
def cap(pg, i=0, cls='cap', tag='div', brk=None):
    out = []
    for k, s in enumerate(P[pg]['caps'][i]):
        if k == 0:
            m = re.match(r'(그림 \d+\.)(.*)', s); s = f'<b>{m[1]}</b>{T(m[2])}'
            if brk: assert brk in s, brk; s = s.replace(brk, brk + '<br>', 1)
        else: s = T(s)
        out.append(f'<{tag}>{s}</{tag}>')
    return f'<div class="{cls}">' + ''.join(out) + '</div>'
def tbl(pg, k):
    return [t for t in P[pg]['tables'] if t['title'] and t['title'].startswith(f'표 {k}.')][0]
def table(pg, k, widths, rowcls=lambda r: '', cell=lambda r, j, c: (T(c), '')):
    t = tbl(pg, k); head, rows = t['rows'][0], t['rows'][1:]
    o = f'<div class="tt">{T(t["title"])}</div><table><colgroup>' + ''.join(f'<col style="width:{w}mm">' for w in widths) + '</colgroup>'
    o += '<thead><tr>' + ''.join(f'<th>{T(c)}</th>' for c in head) + '</tr></thead><tbody>'
    for r in rows:
        o += f'<tr class="{rowcls(r)}">' + ''.join('<td class="{1}">{0}</td>'.format(*cell(r, j, c)) for j, c in enumerate(r)) + '</tr>'
    return o + '</tbody></table>'
def A(x, y, w, h, cls, inner, st=''):
    s = f'left:{x}mm;top:{y}mm;' + (f'width:{w}mm;' if w else '') + (f'height:{h}mm;' if h else '') + st
    return f'<div class="{cls}" style="{s}">{inner}</div>'
def SV(w, h, inner): return f'<svg class="ov" viewBox="0 0 {w} {h}" style="width:{w}mm;height:{h}mm" fill="none" stroke="#000" stroke-width=".265">{inner}</svg>'
def pa(d, kind='k', dash=False, head=True):
    col = {'k': '#000', 'a': '#B3400F', 'g': '#767676'}[kind]
    return f'<path d="{d}" stroke="{col}"' + (' stroke-dasharray="1.2 .9"' if dash else '') + (f' marker-end="url(#m{kind})"' if head else '') + (' stroke-width=".176"' if kind == 'g' else '') + '/>'
DEFS = '<svg width="0" height="0" style="position:absolute"><defs>' + ''.join(
    f'<marker id="m{k}" markerUnits="userSpaceOnUse" markerWidth="2" markerHeight="2" refX="1.9" refY="1" orient="auto"><path d="M0 0 L2 1 L0 2 Z" fill="{c}" stroke="none"/></marker>'
    for k, c in (('k', '#000'), ('a', '#B3400F'), ('g', '#767676'))) + '</defs></svg>'
AR = '<span class="ar"></span>'; ARF = '<span class="ar fx"></span>'
bar = lambda w: f'<span class="bar" style="width:{w}mm"></span>'

def page(n, body, pre=''):
    return (f'<section class="page" id="p{n}">{pre}<div class="chap">{CH[n]}</div><h2>{T(P[n]["title"])}</h2>'
            f'<div class="body">{body}</div><div class="foot"><span>준비 브리핑</span><span>{n} / 14</span></div></section>')

# ---------- 쪽 1
def p1():
    xs = [47.8, 79.6, 111.4, 143.2, 175.0]; names = ['읽기', '어긋남 찾기', '줄이기', '운영진 확인', '게시']
    sv = pa('M40 30 H47.5') + ''.join(pa(f'M{xs[i]+24} 30 H{xs[i+1]-.3}') for i in range(4)) + pa('M199 30 H206.7') + pa('M91.6 38 V53.7') + pa('M155.2 54 V38.3')
    fig = '<div class="fig f1 ab" style="width:267mm;height:84mm">' + SV(267, 84, sv)
    fig += A(0, 0, 40, 5, 'b', '대회 상세 페이지 한 장')
    fig += A(0, 6, 40, 78, 'strip bx ex', ''.join(f'<div>{s}</div>' for s in ['대회 개요', '평가 기준', '규칙/가이드라인', '상세 일정', '상금 및 혜택', '동의사항', '리더보드', '갤러리', '게시판']))
    for x, s in zip(xs, names): fig += A(x, 22, 24, 16, 'bk ctr t10' + (' hot' if s == '운영진 확인' else ''), s)
    fig += A(79.6, 54, 87.6, 12, 'dash ctr', '값이 다르면: 두 원문을 운영진에게 나란히 보여 준다', 'padding:0 2mm;text-wrap:balance;')
    fig += A(207, 6, 60, 70, 'mini prop', '<span class="tag">제안</span><div class="t10">준비 브리핑</div>' + ''.join(f'<div class="bx">{s}</div>' for s in ['현황 한 줄', '3줄 요약', '지난 해커톤 결과물', 'FAQ']))
    fig += '</div>'
    three = '<div class="three c12">'
    for b in P[1]['body']:
        m = re.match(r'\*\*(.+?)\*\* (.*)', b)
        three += f'<div><div class="k{" acc" if m[1] == "제안" else ""}">{m[1]}</div> <p>{T(m[2])}</p></div>'
    three += '</div>'
    nt = P[1]['notes']; assert nt[0] == '용어 풀이' and len(nt) == 6
    it = lambda s: '<div><b>{}</b>: {}</div>'.format(*s[2:].split(': ', 1))
    terms = f'<div class="terms aux c12"><div class="b">{nt[0]}</div><div>{"".join(it(s) for s in nt[1:4])}</div><div>{"".join(it(s) for s in nt[4:])}</div></div>'
    band = '<div class="band"><span class="doc">준비 브리핑</span><span class="sub">' + T(P[1]["sub"]) + '</span></div>'
    return page(1, f'<div class="c12">{fig}{cap(1, brk='처리 흐름.')}</div>{three}{terms}', band)

# ---------- 쪽 2
def p2():
    X0, S, BH = 48, .32, 6.3
    A_ = [('참가 신청 370팀', 370), ('1단계 제출 95건(<b class="acc">26%</b>)', 95), ('2단계 57건(15%)', 57), ('3단계 46건(12%)', 46)]
    B_ = [('참가 신청 280팀', 280), ('1단계 제출 94건(<b class="acc">34%</b>)', 94), ('2단계 51건(18%)', 51)]
    f = A(0, 0, 80, 0, '', '<div style="font-size:12pt;line-height:1.4">신청 대비 첫 제출</div><div class="acc" style="font-size:18pt;line-height:1.3">26% · 34%</div>')
    sv = ''; y = 18
    for gname, rows in (('종료 대회 A(2026년 3~4월)', A_), ('종료 대회 B(2026년 5~6월)', B_)):
        f += A(0, y, 80, 5, 'b', gname); y += 7.4; top = rows[0][1]
        for i, (lb, v) in enumerate(rows):
            f += A(0, y, 46, BH, 'lb', lb, f'line-height:{BH}mm;') + A(X0, y, round(v * S, 2), BH, 'b0' if i == 0 else 'b1', '')
            if i == 1:
                x1, x2 = X0 + v * S, X0 + top * S; cid = 'c' + gname[6]
                lines = ''.join(f'<path d="M{round(x, 2)} {y+BH} l{BH} -{BH}"/>' for x in [x1 - BH + k * 1.5 for k in range(int((x2 - x1 + BH) / 1.5) + 1)])
                sv += (f'<clipPath id="{cid}"><rect x="{x1}" y="{y}" width="{x2-x1}" height="{BH}"/></clipPath><g clip-path="url(#{cid})" stroke="#B3400F" stroke-width=".176">{lines}</g>'
                       f'<rect x="{x1}" y="{y}" width="{x2-x1}" height="{BH}" stroke="#B3400F" stroke-dasharray="1.2 .9"/>')
                f += A((x1 + x2) / 2, y + 1, 0, 0, 'stop', '가장 많이 멈추는 곳', 'white-space:nowrap;')
            y += 9.5
        y = round(y + 3.6, 2)
    ay = y - 1.5
    sv += f'<path d="M{X0} {ay} H176.3"/>' + ''.join(f'<path d="M{X0+t*S} {ay} v1.5"/>' for t in (0, 100, 200, 300))
    for t in (0, 100, 200, 300): f += A(X0 + t * S - 8, ay + 2, 16, 4, '', str(t), 'text-align:center;')
    f += A(150, ay + 2, 26.3, 4, '', '참가 단위 수(팀)', 'text-align:right;white-space:nowrap;')
    fig2 = f'<div class="fig f2 ab" style="width:176.3mm;height:{round(ay+7, 1)}mm">{SV(176.3, round(ay+7, 1), sv)}{f}</div>'
    nt = P[2]['notes']
    left = f'<div class="c18">{fig2}{cap(2, 0)}<div class="aux w5 mt">{T(nt[0])}</div><div class="aux w5" style="margin-top:3pt">{T(nt[1])}</div></div>'
    fig3 = ('<div class="fig" style="width:85.7mm;height:24mm;padding-top:5mm"><div class="dots">' + '<i></i>' * 8 + '<i class="o"></i>' * 2 +
            '</div><div style="margin-top:3mm">10팀 중 8팀이 개인 참가(300/362팀, 225/275팀)</div></div>')
    h = P[2]['h3']
    right = f'<div class="c912">{fig3}{cap(2, 1)}<h3>{h[0]}</h3>{para(2, 0)}<h3>{h[1]}</h3>{para(2, 1)}</div>'
    return page(2, left + right)

# ---------- 쪽 3
def p3():
    N = lambda c, a='': f'<span class="n" {a}>{c}</span>'; G = lambda c, a='': f'<span class="g" {a}>{c}</span>'
    q = lambda s: f'<span class="nw">{s}</span>'
    dg = '<div class="dg"><div class="menu bx">' + ''.join(f'<span>{s}</span>' for s in ['해커톤', '팀빌딩', '커뮤니티', '학습', '더보기', '검색창', '로그인']) + '</div><div class="mainrow"><div class="left"><div class="bx">'
    dg += '<div>대회안내</div>' + ''.join(f'<div class="in">{s}</div>' for s in ['대회 개요', '평가 기준', '규칙/가이드라인', '상세 일정', '상금 및 혜택', '동의사항'])
    dg += f'<div>제출 {q("?section=submissions")}</div><div><span>리더보드 {q("?section=leaderboard")}</span>{N("②")}{G("③")}</div>'
    dg += f'<div><span>갤러리 {q("?section=gallery")}</span>{G("⑤")}</div><div>게시판 {q("?section=board")}</div></div>'
    dg += f'<div class="bx"><div>현재 시간 · 마감 카운트다운</div><div>마감 일정 목록 {G("⑤")}</div><div>참가 가이드 보기</div></div></div>'
    dg += f'<div class="right"><div class="host bx">주최 {bar(30)}</div><div class="g6"><div class="bx">상금</div><div class="bx">대회 기간</div><div class="bx">참가 신청 기간</div>'
    dg += f'<div class="bx">참가 팀수 {N("②", "data-l=2 data-down=1.2 data-x=1.2")}</div><div class="bx">총 제출/<wbr>임시저장 {G("④", "data-l=4 data-down=2.4 data-x=6")}</div><div class="bx">조회수</div></div><div class="strip">'
    secs = [('대회 개요', N('①', 'id="j1"')), ('평가 기준', N('①', 'id="j2" data-l=1 data-x=2.4')), ('규칙/가이드라인', G('③', 'data-l=3 data-x=3.6')), ('상세 일정', G('⑤', 'data-l=5 data-x=4.8')), ('상금 및 혜택', ''), ('동의사항', '')]
    for i, (nm, num) in enumerate(secs):
        w1, w2 = [(22, 14), (25, 12), (16, 24), (24, 13), (20, 25), (25, 17)][i]
        rest = f'{bar(w1)}{bar(w2)}' if i < 4 else '<span class="bar" style="width:3mm"></span>'
        dg += f'<div class="sec"><div class="nm">{nm}</div><div class="rest">{rest}</div><div class="sl">{num}</div></div>'
    dg += '<svg class="wave" viewBox="0 0 58 2" preserveAspectRatio="none" fill="#fff" stroke="#767676" stroke-width=".176"><path d="M0 1 q2.42 -2 4.83 0 t4.83 0 t4.83 0 t4.83 0 t4.83 0 t4.83 0 t4.83 0 t4.83 0 t4.83 0 t4.83 0 t4.83 0 t4.83 0"/></svg>'
    dg += '<div class="pop ctr">처음 열면 참가 가이드 창</div></div></div></div></div>'
    cd = '<div class="cards"><div class="grp g1"><div class="gt acc">값이 다른 곳 2개 — 운영진이 정해야 한다</div>'
    cd += f'<div class="card" data-c=1><div class="nm">{N("①")} 평가 비율</div><div class="pairs" style="grid-template-columns:auto auto"><div class="loc">대회 개요 구역 표</div><div class="loc v">단계별 평가 비율 칸</div><div class="chip">LLM AI 50% + 심사위원 50%</div><div class="chip v">심사위원 100%</div></div></div>'
    cd += (f'<div class="card" data-c=2 style="display:block"><div class="row"><div class="nm">{N("②")} 참가 수</div><div class="pairs"><div></div><div class="loc">요약 칸</div><div class="loc v">리더보드</div>'
           '<div>종료 대회 A</div><div class="chip">370팀</div><div class="chip v">총 362팀</div><div>종료 대회 B</div><div class="chip">280팀</div><div class="chip v">총 275팀</div></div></div><div class="small" style="text-align:right">차이의 이유는 화면에 없다</div></div>')
    cd += '<div class="b">요약하지 않고 운영진 확인함에 올린다</div></div>'
    cd += '<div class="grp g2"><div class="gt">헷갈리게 적힌 곳 3개 — 단위·설명만 붙이면 된다</div>'
    for k, (c, nm, a, b) in enumerate([('③', '참가 방식과 단위', '1인 팀 규칙에 팀 38명 · 개인 217명', '단위를 붙여 한 줄로 적는다'), ('④', '제출 수', '"총 제출 198건"은 세 단계의 합', '단계별로 나눠 적는다'), ('⑤', '일정', '일정이 세 군데에 나뉘어 있다', '다음 마감 하나를 맨 위에 둔다')]):
        cd += f'<div class="card" data-c={k+3} style="display:block"><div class="nm">{G(c)} {nm}</div><div class="to"><span>{a}</span>{ARF}<span class="b">{b}</span></div></div>'
    cd += '</div></div>'
    # 이음선: 구조도의 번호 → 카드 (자리는 조판 결과에서 읽어 그린다)
    js = '''<script>(()=>{const f=document.querySelector('.f4'),R=f.getBoundingClientRect(),k=25.4/96,r=v=>(v*k).toFixed(2);let d='';
const a=document.getElementById('j1').getBoundingClientRect(),b=document.getElementById('j2').getBoundingClientRect();
d+=`M${r(a.left+a.width/2-R.left)} ${r(a.bottom-R.top)} V${r(b.top-R.top)}`;
f.querySelectorAll('[data-l]').forEach(s=>{const A=s.getBoundingClientRect(),C=f.querySelector('[data-c="'+s.dataset.l+'"]').getBoundingClientRect();
const cx=(109.4+ +s.dataset.x).toFixed(2),y2=r(C.top+C.height/2-R.top),x2=r(C.left-R.left);
if(s.dataset.down){const yb=(A.bottom-R.top)*k;d+=`M${r(A.left+A.width/2-R.left)} ${yb.toFixed(2)} V${(yb+ +s.dataset.down).toFixed(2)} H${cx} V${y2} H${x2}`}
else d+=`M${r(A.right-R.left)} ${r(A.top+A.height/2-R.top)} H${cx} V${y2} H${x2}`});
f.insertAdjacentHTML('beforeend',`<svg class="ov" style="width:${R.width}px;height:${R.height}px" viewBox="0 0 ${r(R.width)} ${r(R.height)}" fill="none" stroke="#767676" stroke-width=".176"><path d="${d}"/></svg>`)})()</script>'''
    fig = f'<div class="fig f4 c12" style="height:110mm">{dg}{cd}</div>'
    return page(3, f'<h3 class="c12 t0">{P[3]["h3"][0]}</h3>{fig}<div class="c15">{cap(3)}</div><div class="c612 mt">{para(3, 0, "w6")}</div>') + js

# ---------- 쪽 4
BRK = '<svg viewBox="0 0 9 3" fill="none" stroke="#000" stroke-width=".353"><path d="M.3 1.5 H3.3 M5.3 1.5 H8.4"/><path d="M6.9 .5 L8.6 1.5 L6.9 2.5 Z" fill="#000" stroke="none"/></svg>'
def p4():
    def cell(r, j, c):
        if j == 2: return (BRK, 'brk')
        h = T(c)
        if j == 5:
            for w in ('(그림 4)', '요약·중계'): h = h.replace(w, f'<span class="nw">{w}</span>')
        return (h, 'acc' if j == 4 else '')
    t = table(4, 1, [30, 60, 12, 70, 51, 44], cell=cell)
    return page(4, f'<h3 class="c12 t0">{P[4]["h3"][0]}</h3><div class="c12">{t}</div><div class="c16 mt">{para(4, 0)}</div><div class="c712 mt">{para(4, 1)}</div><div class="c12 aux mt">{T(P[4]["body"][2])}</div>').replace('class="page"', 'class="page pad4"', 1)

# ---------- 쪽 5
def p5():
    bx = [('읽기', 0, 22), ('어긋남 찾기', 31.6, 44), ('줄이기', 85.2, 22), ('운영진 확인', 116.8, 30), ('게시', 156.4, 19.9)]
    sv = pa('M22 21 H31.3') + pa('M107.2 21 H116.5') + pa('M146.8 21 H156.1')
    sv += pa('M66 10 V6 H96.2 V9.7') + pa('M53.6 32 V45.5 H121.8 V32.3', 'a', dash=True) + pa('M140 32 V35', head=False) + pa('M0 53 H176.3', 'g', head=False) + pa('M11 53 V32.3') + pa('M126 38 H92 V32.3')
    f = ''
    for s, x, w in bx:
        inner = s
        if s == '어긋남 찾기': inner = s + '<div class="row" style="gap:1.5mm;font-size:9pt;font-weight:400;text-align:left"><div class="mg">' + '<i></i>' * 9 + '</div><div style="width:27mm">항목 값을 뽑아 표로 만든다</div></div>'
        f += A(x, 10, w, 22, 'st bk ctr' + (' hot' if s == '운영진 확인' else ''), inner, 'top:10mm;')
    f += A(64, .3, 34, 4.5, 'ctr', '같은 항목의 값이 같음', 'white-space:nowrap;')
    f += A(55.5, 35, 0, 0, 'acc', '값이 다름', 'white-space:nowrap;')
    f += A(94, 33.3, 0, 0, '', '확정 → 줄이기', 'white-space:nowrap;')
    f += A(60, 46.6, 61.8, 0, '', '두 원문을 운영진에게 나란히 보여 준다', 'text-align:right;white-space:nowrap;')
    for s, x, w in (('확정', 126, 13), ('고쳐서 확정', 141, 22), ('보류', 165, 11.3)): f += A(x, 35, w, 6, 'sm bk ctr', s, 'top:35mm;')
    for i, s in enumerate(['① 대회 상세 페이지 구역·운영 공지·요약 칸 숫자', '② 수상자 발표 공지·갤러리 결과물', '③ (모으기) 지난 대회 게시판 문의와 답 + 이번 대회 규칙']): f += A(0, 54.4 + i * 4.2, 176, 0, '', s)
    fig = f'<div class="fig f5 ab" style="width:176.3mm;height:67mm">{SV(176.3, 67, sv)}{f}</div>'
    t = table(5, 2, [24, 81, 81, 81])
    return page(5, f'<div class="c14">{para(5, 0)}</div><div class="c512">{fig}{cap(5)}</div><div class="c12 mt">{t}</div>')

PAGES = [p1, p2, p3, p4, p5]
