# 조판 뒤 검사: PDF 속성·글꼴·이미지·글자 크기·원고 대조·금지 표시·각주·대비·여유
import sys, re, json, os, pymupdf
from collections import Counter
sys.stdout.reconfigure(encoding='utf8')
from ms import parse, plain
pdf, mjson, htmlf = sys.argv[1:4]
doc = pymupdf.open(pdf); P = parse(); M = json.load(open(mjson, encoding='utf8'))
print('== PDF'); print('pages', len(doc), 'sizes mm', sorted({(round(p.rect.width/72*25.4, 1), round(p.rect.height/72*25.4, 1)) for p in doc}), 'bytes', os.path.getsize(pdf), 'encrypted', doc.is_encrypted)
print('meta', doc.metadata)
fonts = set(); imgs = 0
for p in doc:
    imgs += len(p.get_images())
    for f in p.get_fonts(full=True): fonts.add((f[3], f[1], f[2]))
print('fonts(name, ext, type)', sorted(fonts)); print('images', imgs, 'links', sum(len(p.get_links()) for p in doc))
sizes = Counter()
for p in doc:
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip(): sizes[round(s['size'], 1)] += len(s['text'].strip())
print('pdf span sizes pt', dict(sorted(sizes.items())), 'min', min(sizes))
# 원고 대조
norm = lambda s: re.sub(r'\s+', '', s)
txt = {n: norm(doc[n-1].get_text()) for n in range(1, 15)}
miss = []; nfr = 0
def need(n, s, kind):
    global nfr
    s = plain(s).replace('`', '').strip()
    if not s: return
    nfr += 1
    if norm(s) not in txt[n]: miss.append((n, kind, s))
NOT_LABEL = {'≠'}
for n, p in P.items():
    need(n, p['title'], '제목')
    if n == 1: need(1, p['sub'], '문서 띠 부제')
    for s in p['h3']: need(n, s, '소제목')
    for s in p['body']: need(n, s, '본문')
    for cc in p['caps']:
        for s in cc: need(n, s, '그림 아래')
    for s in p['notes']: need(n, s[2:] if s.startswith('- ') else s, '보조')
    for t in p['tables']:
        if t['title']: need(n, t['title'], '표 제목')
        for r in t['rows']:
            for c in r:
                if not (n == 14 and not t['title'] and c in ('#', '출처', 'URL')) : need(n, ('[' + c + ']') if (n == 14 and not t['title'] and c.isdigit()) else c, '표 칸')
    for d in p['dirs']:
        d = d.replace('""총 제출 198건"은 세 단계의 합"', '"\u201c총 제출 198건\u201d은 세 단계의 합"').replace('""변경 확인 중" 줄"', '"\u201c변경 확인 중\u201d 줄"')
        for q in re.findall(r'"([^"]+)"', d):
            q = q.replace('\u201c', '"').replace('\u201d', '"')
            if q in NOT_LABEL: continue
            need(n, q, '라벨')
print('== 원고 대조: 조각', nfr, '빠짐', len(miss)); [print('  MISSING', m) for m in miss]
need_chap = [(n, c) for n, c in [(1, '1. 제안 요약'), (2, '2. 문제 정의 및 근거'), (5, '3. 핵심 기능'), (7, '4. AI 활용 계획'), (8, '5. 사용자 시나리오'), (9, '6. UX/UI 설계 방향'), (11, '7. 구현 계획'), (13, '8. 기대 효과 및 검증 계획')] if norm(c) not in txt[n]]
print('장 이름 빠짐', need_chap)
allt = '\n'.join(p.get_text() for p in doc)
print('== 금지 표시')
for w in ['[쪽', '[그림', '[확인 대기', '작업용 부록', '형님', '김따짐', '김술술', '김고와', '김뚝딱', '김팀장', '김파고', '김꼼꼼', '김샅샅', 'v3', 'v4', 'v5', '조판', '이름표가 없는 곳', '이름표만 붙이면', '두 문장 나란히', '메모를 남깁니다', '지금 화면 그대로', '10곳 중 8곳', '노출을 나눌 수 있다', '먼저 본 절반', '흔한 구간', '2개도 넣는다', '참가 단위 수(곳)', '1곳 가정', '255곳', '300곳', '규칙·가이드라인', '②④는', '관련 글:', '2개는 따로', '값 없는 설명용', '인용·요약의 저작권 해설', '준비 구역', '시안', '≠', '[10]', 'C:', 'Users', '이건열', 'leekeonyeol', '@', 'scratchpad', 'file:', 'Desktop', '지시문', '★', '◆']:
    c = allt.count(w)
    if c: print('  FOUND', repr(w), c)
br = Counter(re.findall(r'\[[^\]]*\]', allt)); print('대괄호', dict(sorted(br.items())))
body_fn = set(re.findall(r'\[(\d+)\]', '\n'.join(doc[i].get_text() for i in range(13)) + doc[13].get_text().split('출처')[0]))
print('본문에서 쓴 각주', sorted(body_fn, key=int), '/ 출처 목록', sorted(set(re.findall(r'\[(\d+)\] ', doc[13].get_text())), key=int))
print('== 남길 표시')
for w in ['가정(로그인 후 확인 예정)', '가정: 플랫폼이 첫 화면을 나눈다', '목표(가정)', '설명용 예시', '(제안)', '제안자 경험(1명)', '2026-12-09 공개 화면 기준', '참고 1.', '참고 2.'] + [f'그림 {i}.' for i in range(1, 15)] + [f'표 {i}.' for i in range(1, 8)]:
    c = norm(allt).count(norm(w))
    if not c: print('  NOT FOUND', w)
    elif w.startswith(('가정', '목표', '설명', '(제', '제안자', '2026')): print('  ', w, c)
h = open(htmlf, encoding='utf8').read()
print('== HTML 금지 속성', {k: len(re.findall(k, h)) for k in [r'overflow:\s*hidden', r'display:\s*none', r'visibility:\s*hidden', r'opacity:\s*0', 'aria-label', ' alt=', ' title=', '<desc', '<img', '<canvas', r'font-size:\s*0', r'http[^"<]*\.(?:js|css|woff)']})
print('== 쪽별 (여유 mm = 본문 영역 아래 끝 - 가장 아래 요소)')
lum = lambda c: (lambda v: .2126*v[0]+.7152*v[1]+.0722*v[2])([x/12.92 if x <= .03928 else ((x+.055)/1.055)**2.4 for x in [int(t)/255 for t in re.findall(r'\d+', c)[:3]]])
pairs = {}
for p in M:
    par = p['paras']
    print(f"  {p['id']:>3} 여유 {-p['overflowMm']:6.2f}mm ({-p['overflowMm']/p['bodyMm'][1]*100:4.1f}%) 제목 {p['titleLines']}줄 그림 {p['figsMm']} 표 {p['tables']} 문단 {len(par)} 줄최장 {max([q['maxLine'] for q in par] or [0])}자 단폭 {sorted({q['widthMm'] for q in par})} 글자크기 {sorted(float(k) for k in p['fontPt'])}")
    pairs.update(p['contrast'])
print('== 대비(계산된 글자색 on 바탕색)')
for k, v in sorted(pairs.items(), key=lambda x: x[1]): print('  ', k, v)
print('fontsOk', {p['fontsOk'] for p in M}, {p['fontFamily'] for p in M})
