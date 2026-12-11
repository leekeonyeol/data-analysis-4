from build import *

# ---------- 쪽 6
SCH = 84
def p6():
    h = P[6]['h3']
    sc = f'<div class="fig sc col" style="height:{SCH}mm;font-size:10.5pt;justify-content:center;padding:4mm">'
    s1 = (sc + '<div class="row" style="gap:2.5mm;margin-bottom:4mm"><span class="bar" style="width:14mm;height:4mm;background:#767676;flex:none"></span><span>지난 월간 해커톤 6개 159~370팀</span></div><div class="bx">'
          + ''.join(f'<div class="ln3" style="padding:1.75mm 2.5mm"><span class="b">{s}</span>{bar(w)}<span class="lnk">원문 보기</span></div>' for s, w in (('과제', 34), ('낼 것과 마감', 18), ('참가 방식', 26)))
          + '</div><div class="dash b" style="margin-top:3.4mm;padding:2.2mm 2.5mm;background:#F2F2F2">운영진 확인 중 · 원문 두 곳</div></div>')
    s2 = (sc + '<div style="text-align:right;margin-bottom:3.4mm"><span class="dash" style="padding:.5mm 1.8mm;display:inline-block">가정(로그인 후 확인 예정)</span></div>'
          '<div class="row"><div class="bk ctr b" style="width:35mm;height:13.5mm;flex:none">수상 공지의 팀명</div><span style="flex:1;border-top:.75pt solid #000"></span><div class="bk ctr b" style="width:35mm;height:13.5mm;flex:none">갤러리의 결과물</div></div>'
          '<div class="bx" style="margin-top:4mm">' + ''.join(f'<div class="ln3" style="justify-content:flex-start;gap:3mm;padding:1.75mm 2.5mm"><span class="b">{s}</span>{bar(w)}</div>' for s, w in (('문제', 50), ('접근', 42), ('형태', 46)))
          + '<div class="ln3" style="padding:1.75mm 2.5mm">수상 이유는 쓰지 않는다</div></div></div>')
    k = SCH / 84; Y = lambda v: round(v * k, 2)
    sv = pa(f'M25 {Y(42)} H28.7') + f'<path d="M29 {Y(42)} L44 {Y(22)} L59 {Y(42)} L44 {Y(62)} Z" fill="#fff"/>' + pa(f'M44 {Y(22)} V{Y(14)} H61.2') + pa(f'M44 {Y(62)} V{Y(69.5)} H61.2', 'a', dash=True)
    s3 = (f'<div class="fig sc ab" style="padding:0;height:{SCH}mm;font-size:10.5pt">' + SV(85.7, SCH, sv) + A(3, Y(30), 22, Y(24), 'bk ctr b', '지난 대회의 확인된 답', 'padding:0 1mm;') + A(33, Y(33), 22, Y(18), 'ctr', '이번 대회 규칙과 맞는가')
          + A(61.5, Y(5), 21.5, Y(18), 'bk ctr b', '맞음: 첫날 FAQ', 'padding:0 1mm;') + A(61.5, Y(59.5), 21.5, Y(20), 'bk ctr b', '안 맞음: 운영진 확인함', 'padding:0 1mm;border-color:#B3400F;border-style:dashed;')
          + A(5, Y(72), 54, 0, '', '팀 전환 답 — 1인 참가 대회', 'text-align:right;') + '</div>')
    o = ''.join(f'<h3 class="{c} t0">{t}</h3>' for c, t in zip(('c14', 'c58', 'c912'), h))
    o += ''.join(f'<div class="{c}">{s}</div>' for c, s in zip(('c14', 'c58', 'c912'), (s1, s2, s3)))
    o += f'<div class="c12">{cap(6, brk="(설명용 예시).")}</div>'
    o += ''.join(f'<div class="{c} mt">{para(6, i)}</div>' for i, c in enumerate(('c14', 'c58', 'c912')))
    o += f'<div class="c12 aux w5 mt">{T(P[6]["body"][3])}</div>'
    return page(6, o)

# ---------- 쪽 7
def p7():
    t = table(7, 3, [48, 42, 78, 99], rowcls=lambda r: 'hum' if r[1] == '사람(운영진)' else '')
    bx = ['시스템: 요약의 숫자를 원문 글자와 대조', '운영진: 게시 전 확정', "참가자: '원문과 달라요'"]
    fig = ('<div class="fig row" style="width:267mm;height:24mm;font-size:10.5pt">' + AR.join(f'<div class="bk ctr b{" hot" if i == 1 else ""}" style="width:78mm;height:16mm">{s}</div>' for i, s in enumerate(bx)) + '</div>')
    return page(7, f'<div class="c12">{t}</div><div class="c12 aux" style="margin-top:2mm">{T(P[7]["body"][0])}</div><div class="c12 mt">{fig}{cap(7)}</div><div class="c16 mt">{para(7, 1)}</div><div class="c712 mt">{para(7, 2)}</div>')

# ---------- 쪽 8
def p8():
    steps = ['신청한다', '규모를 본다', '할 일을 안다', '직접 확인한다', '미확정을 안다', '눈높이를 잡는다', '다시 온다', '궁금증을 푼다', '제출하러 간다']
    show = ['신청 뒤 첫 구역(제안)', '현황 한 줄', '3줄 요약', '근거가 된 구역', '값이 다른 두 원문 위치', '결과물의 <span class="nw">문제·접근·형태</span>', '"변경 확인 중" 줄', '확인된 답과 근거 글', '제출 구역']
    get = ['먼저 볼 곳을 안다', '대회 크기와 진행 정도', '무엇을 언제까지 내는지', '요약이 맞는지 본다', '틀리게 믿지 않는다', '어떤 형태로 낼지', '바뀐 것만 본다', '답 또는 공식 창구', '첫 제출을 시작한다']
    say = {0: '"신청은 했는데 어디부터 읽지?"', 2: '"기획서 PDF를 내는구나"', 4: '"이건 아직 확인 중이네"', 6: '"그사이 바뀐 게 있나?"', 8: '"이제 내러 가자"'}
    W = 246 / 9; cx = lambda i: round(21 + W * (i + .5), 2)
    sv = ''
    for i in range(8):
        a, b = cx(i) + 3.2, cx(i + 1) - 3.2
        if i == 5: sv += pa(f'M{a} 9.5 ' + 'q1.8 -2.4 3.6 0 t3.6 0 t3.6 0 t3.6 0 ' + f'L{b} 9.5')
        else: sv += pa(f'M{a} 9.5 H{b}')
    x5 = cx(4)
    o = f'<div class="fig" style="width:267mm">{SV(267, 12, sv)}<div class="f8" style="row-gap:2.6mm">'
    o += f'<div style="grid-column:1 / span 10;height:6mm;position:relative;padding:0"><span style="position:absolute;left:{round(21+W*6, 2)}mm;top:0;transform:translateX(-50%);white-space:nowrap">며칠 뒤(기획서 작성)</span></div>'
    o += '<div class="rl" style="padding-top:1mm">참가자</div>' + ''.join(f'<div><span class="num">{i+1}</span><span class="t10" style="margin-top:1.5mm">{s}</span></div>' for i, s in enumerate(steps))
    o += '<div></div>' + ''.join(f'<div><div class="thumb bx">{bar(w1)}{bar(w2)}{bar(w3)}</div></div>' for w1, w2, w3 in [(12, 15, 8), (15, 6, 6), (9, 14, 12), (14, 10, 15), (15, 12, 5), (8, 14, 14), (13, 8, 15), (15, 11, 7), (10, 15, 13)])
    o += '<div class="rl">보여 주는 것</div>' + ''.join(f'<div>{s}</div>' for s in show)
    o += '<div class="rl">얻는 것</div>' + ''.join(f'<div class="b">{s}</div>' for s in get)
    o += '<div></div>' + ''.join(f'<div>{"<span class=say>" + say[i] + "</span>" if i in say else ""}</div>' for i in range(9))
    op = [('초안·값이 다른 항목 도착', 50, ''), ('두 문장 중 고르기', 42, ' hot'), ('게시, 다음 대회로 넘김', 50, '')]
    o += (f'<div style="grid-column:1 / span 10;border-top:.5pt solid #767676;position:relative;height:21mm;padding:0;display:block">'
          f'<span class="b" style="position:absolute;left:0;top:10.5mm">운영진</span>'
          f'<span style="position:absolute;left:{x5}mm;top:-2.6mm;height:9.6mm;border-left:.75pt dashed #000"></span>'
          f'<div class="row" style="position:absolute;left:{x5-21-28-50}mm;top:7mm;width:{50+28+42+28+50}mm;height:12mm">'
          + AR.join(f'<div class="bk ctr b{c}" style="width:{w}mm;height:12mm;flex:none">{s}</div>' for s, w, c in op) + '</div></div>')
    o += '</div></div>'
    return page(8, f'<div class="c12">{o}{cap(8)}</div><div class="c12 mt">{para(8, 0, "w6")}</div>')

# ---------- 쪽 9 (와이어프레임 공통 틀)
def frame_left(new=''):
    q = lambda s: f'<span class="nw">{s}</span>'
    o = '<div class="left col old" style="width:40mm;gap:1.5mm;line-height:4.4mm;flex:none">' + new + '<div class="bx"><div>대회안내</div>'
    o += ''.join(f'<div class="in">{s}</div>' for s in ['대회 개요', '평가 기준', '규칙/가이드라인', '상세 일정', '상금 및 혜택', '동의사항'])
    o += f'<div>제출 {q("?section=submissions")}</div><div>리더보드 {q("?section=leaderboard")}</div><div>갤러리 {q("?section=gallery")}</div><div>게시판 {q("?section=board")}</div></div>'
    return o + '<div class="bx"><div>현재 시간 · 마감 카운트다운</div><div>마감 일정 목록</div><div>참가 가이드 보기</div></div></div>'
def go(s): return f'<span class="go"><span class="ar"></span>{s}</span>'
def p9():
    num = lambda i: f'<span class="num" style="position:absolute;left:-7mm;top:.3mm;width:4.6mm;height:4.6mm">{i}</span>'
    it = lambda i, cls, inner, st='': f'<div class="{cls}" style="position:relative;{st}">{num(i)}{inner}</div>'
    new = '<div class="prop" style="padding:0 1.5mm 1mm;line-height:4.4mm"><span class="tag" style="margin-left:-1.5mm">제안</span><div class="acc" style="font-size:9pt">준비 브리핑</div><div style="color:#000">?section=briefing</div></div>'
    f = '<div class="fig wf" style="width:176.3mm;height:150mm"><div class="menu bx old">' + ''.join(f'<span>{s}</span>' for s in ['해커톤', '팀빌딩', '커뮤니티', '학습', '더보기', '검색창', '로그인']) + '</div>'
    f += '<div class="row" style="flex:1;min-height:0;gap:3mm;align-items:stretch">' + frame_left(new) + '<div class="col" style="flex:1;min-width:0;gap:1.5mm">'
    f += f'<div class="bx old cell">주최 {bar(40)}</div><div class="row old" style="gap:1.2mm;align-items:stretch">' + ''.join(f'<div class="bx" style="flex:1;padding:.5mm 1.2mm;min-height:8mm;line-height:3.6mm">{s}</div>' for s in ['상금', '대회 기간', '참가 신청 기간', '참가 팀수', '총 제출/<wbr>임시저장', '조회수']) + '</div>'
    f += '<div class="prop col" style="flex:1;min-height:0;padding:0 2.5mm 2mm 9mm;gap:1.1mm">'
    f += '<div class="row" style="justify-content:space-between;margin-left:-9mm"><span class="tag">제안</span><span>AI 초안 · 운영진 확인 ○월 ○일</span></div>'
    f += it(1, 'bk cell t10', '다음 마감: 1차 기획서 제출 ○월 ○일 ○시')
    f += it(2, 'bx cell', '참가 ○○팀(팀·개인 합산) · 1차 제출 ○○건 · 지난 월간 해커톤 ○개 참가 <span class="nw">○~○팀</span> · ○월 ○일 ○시 기준')
    L3 = [('과제', ' — AI를 활용한 대회 서비스·운영 개선 기획', '<div style="width:100%;text-align:right">' + go('근거가 된 구역으로') + '</div>'), ('낼 것과 마감', ' — 기획서 PDF 1부(20쪽·20MB 이내), 1월 4일 10:00', ''), ('참가 방식', ' — 1인 팀만', '')]
    f += it(3, 'bx', ''.join(f'<div class="ln3" style="padding:.5mm 2mm;flex-wrap:wrap"><span><b>{a}</b>{b}</span><span class="lnk nw" style="margin-left:2mm">원문 보기</span>{g}</div>' for a, b, g in L3))
    f += it(4, 'dash cell', '평가 비율 — 운영진 확인 중 · 원문 두 곳 보기', 'background:#F2F2F2;')
    f += it(5, 'bx cell', '<div class="b">단계별 낼 것·마감</div>' + ''.join(f'<div class="row" style="gap:3mm;border-top:.5pt solid #767676;padding:0"><span style="width:22mm">{s}</span><span>○</span></div>' for s in ['1차', '2차', '3차', '발표 자료']))
    card = f'<div class="bx col" style="flex:1;padding:1.2mm 2mm;gap:1mm">{bar(30)}{bar(44)}</div>'
    f += it(6, 'bx cell', f'<div class="b">지난 해커톤</div><div class="row" style="gap:2mm;margin-top:.8mm">{card}{card}</div>')
    f += it(7, 'bx cell', f'<div class="row" style="justify-content:space-between"><span class="b">FAQ</span><span><span class="btn">게시판에 질문하기</span> {go("게시판 글쓰기로")}</span></div><div class="col" style="gap:1.3mm;margin:.8mm 0 .4mm">{bar(90)}{bar(74)}{bar(82)}</div>')
    f += it(8, '', f'<span class="btn main">제출 화면으로</span> {go("제출 구역으로")}', 'text-align:right;')
    f += '</div></div></div></div>'
    left = f'<div class="c14 col" style="justify-content:space-between"><div>{para(9, 0)}{para(9, 1)}</div>{cap(9, 0, "figcap rule", "p")}</div>'
    return page(9, left + f'<div class="c512">{f}</div>')

# ---------- 쪽 10
def p10():
    res = lambda g='': ('<div class="bx col" style="padding:.5mm 2mm"><div class="kv">문제 ' + bar(1) + '</div><div class="kv">접근 ' + bar(1) + f'</div><div class="row" style="gap:1.5mm"><span>형태</span><span class="bar" style="flex:1;min-width:4mm"></span><span class="lnk">결과물 보기</span></div>{g}</div>')
    B = ('<div class="col" style="flex:1;min-width:0"><div class="b" style="height:5mm">화면 B</div><div class="prop col" style="flex:1;min-height:0;gap:1mm;padding:0 2mm 1.2mm">'
         '<div class="row" style="justify-content:space-between;margin-left:-2mm"><span class="tag">제안</span><span class="dash" style="padding:0 1.2mm;margin-top:.8mm">가정(로그인 후 확인 예정)</span></div>'
         f'<div class="bx cell">{bar(46)}</div><div class="chipb">운영진이 고른 비슷한 대회</div>' + res('<div style="text-align:right">' + go('갤러리 구역으로') + '</div>') + res() + res()
         + '<div>수상 이유는 공개되지 않아 적지 않았습니다</div></div><div class="old" style="height:5mm;line-height:5mm">?section=gallery</div></div>')
    qrow = f'<div class="bx cell"><div class="kv"><span class="chev"></span>{bar(1)}</div></div>'
    C = ('<div class="col" style="flex:1;min-width:0"><div class="b" style="height:5mm">화면 C</div><div class="prop col" style="flex:1;min-height:0;gap:1mm;padding:0 2mm 1.2mm">'
         '<div class="row" style="margin-left:-2mm"><span class="tag">제안</span></div>'
         f'<div class="bx cell col" style="flex:1;gap:1.6mm;justify-content:center"><div class="kv"><span class="chev open"></span>{bar(1)}</div><div>{bar(50)}</div>'
         '<div class="row" style="gap:3mm"><span class="lnk">근거 글 보기</span><span>운영진 확인 ○월 ○일</span></div><div class="chipb">지난 대회에서 넘어온 답</div>'
         f'<div><span class="btn">원문과 달라요</span> {go("운영진 확인함으로")}</div></div>' + qrow + qrow
         + f'<div>찾는 답이 없나요? <span class="btn">게시판에 질문하기</span></div><div style="text-align:right">{go("게시판 글쓰기로")}</div></div><div class="old" style="height:5mm;line-height:5mm">?section=board</div></div>')
    f10 = f'<div class="fig row" style="width:131mm;height:90mm;gap:5mm;align-items:stretch">{B}{C}</div>'
    two = lambda a, b: f'<div class="bk col" style="flex:1;padding:2mm 2.5mm;justify-content:center;gap:.8mm"><span class="ex">{a}</span><span class="t10">{b}</span></div>'
    D = ('<div class="fig col" style="width:131mm;height:90mm"><div class="b" style="height:5mm">화면 D</div><div class="prop col" style="flex:1;min-height:0;gap:1.6mm;padding:0 3mm 2mm;justify-content:space-between">'
         '<div class="row" style="margin-left:-3mm;gap:3mm"><span class="tag">제안</span><span>확인 대기 ○건 · 참가자 신고 ○건 · 이번 대회 확인에 쓴 시간 ○분</span></div>'
         '<div class="t10">평가 비율 — 두 곳의 표기가 다릅니다</div>'
         f'<div class="row" style="gap:3mm;align-items:stretch;flex:1">{two("대회 개요 구역 표: ", "LLM AI 50% + 심사위원 50%")}{two("단계별 평가 비율 칸: ", "심사위원 100%")}</div>'
         '<div class="row" style="gap:2mm;flex-wrap:wrap">' + ''.join(f'<span class="btn">{s}</span>' for s in ['왼쪽으로 확정', '오른쪽으로 확정', '고쳐서 확정(직접 입력)', '보류']) + '</div>'
         '<div>확정하면 3줄 요약에 반영되고, 고칠 원문 위치가 수정 목록에 오릅니다.</div>'
         f'<div style="border-top:.5pt solid #767676;padding-top:1.2mm"><div class="kv"><span class="nw">새 3줄 초안</span>{bar(1)}</div><div class="kv" style="margin-top:.8mm"><span class="nw">지난 대회에서 넘어온 답 ○건</span>{bar(1)}</div></div></div></div>')
    o = f'<div class="c16">{para(10, 0)}</div><div class="c16 mt">{f10}{cap(10, 0, "figcap", "p")}</div><div class="c712 mt">{D}{cap(10, 1, "figcap", "p")}</div>'
    return page(10, o)

PAGES = [p6, p7, p8, p9, p10]
