# 원고 v4 파서: 쪽별로 제목·소제목·본문·표·그림 아래 줄·지시문 라벨을 뽑는다 (count.py, build.py, check.py가 같이 쓴다)
import re, sys
SRC = 'C:/Users/이건열/Desktop/agent/데이콘_해커톤/draft/기획서_원고_v5.md'
def parse():
    L = open(SRC, encoding='utf8').read().split('\n')
    end = L.index('# 작업용 부록 (PDF에 넣지 않음)')
    pages = {}
    for n in range(1, 15):
        i = L.index(f'[쪽 {n}]'); j = L.index(f'[쪽 {n+1}]') if n < 14 else end
        P = dict(chap=None, title=None, h3=[], body=[], tables=[], caps=[], notes=[], dirs=[], other=[])
        k = i + 1; cur_t = None; cap_open = False
        while k < j:
            s = L[k].strip(); k += 1
            if s.startswith('[그림'):
                d = [s]
                while not d[-1].endswith(']'): d.append(L[k].strip()); k += 1
                P['dirs'].append('\n'.join(d)); cap_open = False; continue
            if not s or s == '---':
                if cur_t and cur_t['rows']: cur_t = None
                cap_open = False; continue
            if s.startswith('## '): P['chap'] = s[3:]; continue
            if s.startswith('### '):
                if P['title'] is None: P['title'] = s[4:]
                else: P['h3'].append(s[4:])
                continue
            if s.startswith('(조판:'): continue
            if re.match(r'표 \d+\. ', s): cur_t = dict(title=s, rows=[]); P['tables'].append(cur_t); continue
            if s.startswith('|'):
                if cur_t is None: cur_t = dict(title=None, rows=[]); P['tables'].append(cur_t)
                cells = [c.strip() for c in s[1:-1].split('|')]
                if not all(set(c) <= set('-') for c in cells): cur_t['rows'].append(cells)
                continue
            if re.match(r'그림 \d+\. ', s): P['caps'].append([s]); cap_open = True; continue
            if cap_open: P['caps'][-1].append(s); continue
            if s.startswith('참고 ') or s.startswith('- ') or s == '용어 풀이': P['notes'].append(s); continue
            P['body'].append(s)
        pages[n] = P
    t7 = [t for t in pages[14]['tables'] if t['title'] and t['title'].startswith('표 7.')][0]
    assert len(t7['rows']) == 5, len(t7['rows'])  # v5: 넷째 행이 본문에 들어와 있다
    k = L.index('# 준비 브리핑'); assert L[k+1].startswith('### '); pages[1]['sub'] = L[k+1][4:]
    return pages
    i = 0
    rows = [[c.strip() for c in s.strip()[1:-1].split('|')] for s in L[i:i+12] if s.strip().startswith('|')]
    assert rows[0] == ['제약·위험', '대응'] and len(rows) == 3, rows
    t7 = [t for t in pages[14]['tables'] if t['title'] and t['title'].startswith('표 7.')][0]
    assert len(t7['rows']) == 4; t7['rows'].append(rows[2])
    return pages
plain = lambda s: s.replace('**', '')
if __name__ == '__main__':
    for n, P in parse().items():
        print(n, P['chap'], '|', P['title']); print('  h3', P['h3']); print('  body', [b[:14] for b in P['body']]); print('  tables', [(t['title'], len(t['rows'])) for t in P['tables']]); print('  caps', [[c[:12] for c in cc] for cc in P['caps']]); print('  notes', [x[:10] for x in P['notes']], 'dirs', len(P['dirs']))
