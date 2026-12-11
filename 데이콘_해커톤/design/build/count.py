import re, sys
sys.stdout.reconfigure(encoding='utf8')
from ms import parse, plain
P = parse(); n = lambda s: len(plain(s))
sents = lambda s: [x for x in re.split(r'(?<=[.?!])(?:\[\d+\])*\s+', re.sub(r'\*\*', '', s)) if x]
over = []
def chk(pg, what, val, lim):
    f = 'OVER' if val > lim else ''
    print(f'  {what}: {val} / {lim} {f}')
    if f: over.append((pg, what, val, lim))
# 본문 상한 (지침 3-1): 쪽: (덩어리별 상한 목록, 합 상한)
LIM = {2: ([150, 150], 250), 3: ([150], 150), 4: ([150, 150], 300), 5: ([135], 135), 6: ([110, 110, 110], 330), 7: ([150, 150], 300), 8: ([150], 150), 9: ([150, 150], 240), 10: ([100], 100), 11: ([140], 140), 12: ([150, 150], 250), 13: ([108, 108], 216), 14: ([105, 105], 210)}
EXTRA = {4: [(2, '한계 한 줄', 60)], 6: [(3, '확장', 80)], 7: [(0, '표 아래 주', 60)], 12: [(2, '한 줄(상한 없음, 참고)', 999)], 13: [(2, '표 아래 한 줄', 60)], 14: [(2, '표 아래 한 줄', 60), (3, '맺음', 100), (4, '출처 머리 줄(상한 없음)', 999)]}
for pg, p in P.items():
    print(f'[쪽 {pg}]'); chk(pg, '제목', n(p['title']), 44)
    body = list(p['body']); ex = EXTRA.get(pg, [])
    for i, name, lim in ex: chk(pg, name, n(body[i]), lim)
    main = [b for i, b in enumerate(body) if i not in [e[0] for e in ex]]
    if pg == 1:
        for b in main: chk(pg, '세 줄 ' + plain(b)[:5], n(re.sub(r'^\*\*.+?\*\* ', '', b)), 60)
        for t in p['notes'][1:]: chk(pg, '용어 ' + t[2:8], n(t[2:]), 30)
    else:
        for b, lim in zip(main, LIM[pg][0]): chk(pg, '본문 ' + plain(b)[:8], n(b), lim)
        chk(pg, '본문 합', sum(n(b) for b in main), LIM[pg][1])
    for b in body + [c for cc in p['caps'] for c in cc] + p['notes']:
        for s in sents(b):
            if len(s) > 60: chk(pg, '문장 "' + s[:15] + '…"', len(s), 60)
    for cc in p['caps']:
        for c in cc: print(f'  그림 아래 줄 "{c[:12]}…": {n(c)}' + ('  OVER(100)' if pg in (9, 10) and n(c) > 100 else ''))
        if pg in (9, 10):
            for c in cc:
                if n(c) > 100: over.append((pg, '그림 아래 줄 ' + c[:8], n(c), 100))
    if pg == 2: chk(pg, '그림 2 조건', n(p['caps'][0][1]), 80)
# 표 칸 상한: 표 번호: 열별 상한(None=없음)
TL = {1: [24]*6, 2: [50]*4, 3: [None, 20, 45, 50], 4: [40]*3, 5: [None, None, 60], 6: [None, None, 31, None, 20], 7: [20, 45]}
for pg, p in P.items():
    for t in p['tables']:
        if not t['title']: continue
        k = int(re.match(r'표 (\d+)', t['title']).group(1)); print(f'[표 {k}] 쪽 {pg}')
        for r in t['rows'][1:]:
            for c, lim in zip(r, TL[k]):
                if lim is None: continue
                L = lim
                if k == 6 and r[1].startswith('신청 →'): L = {31: 62, 20: 40}[lim]
                if k == 6 and r[0] == '성과(참고)': L = {31: 62, 20: 40}[lim]  # 2줄 허용 행
                if n(c) > L or n(c) >= L - 3: chk(pg, f'표 {k} "{c[:14]}…"', n(c), L)
        if k == 6:
            for r in t['rows'][1:]:
                if r[1].startswith('신고 중'): chk(pg, '표 6 지표 이름 ' + r[1], n(r[1]), 17)
# 그림 라벨 20자
for pg, p in P.items():
    for d in p['dirs']:
        for q in re.findall(r'"([^"]+)"', d):
            if len(q) > 20: print(f'  (라벨 20자 넘음, 쪽 {pg}) {len(q)}자: {q}')
print('\n=== 상한 초과 목록'); [print(o) for o in over]
tot = sum(n(b) for pg, p in P.items() for i, b in enumerate(p['body']) if pg > 1 and i not in [e[0] for e in EXTRA.get(pg, [])]) + sum(n(re.sub(r'^\*\*.+?\*\* ', '', b)) for b in P[1]['body'])
print('본문 합계(쪽 1 세 줄 포함, 한 줄·맺음 제외)', tot)
