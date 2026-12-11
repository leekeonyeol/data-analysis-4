import json, sys
for p in json.load(open(sys.argv[1], encoding='utf8')):
    print(p['id'], 'body', p['bodyMm'], 'over', p['overflowMm'], p['deepest'], 'title', p['titleLines'], 'figs', p['figsMm'], 'font', p['fontPt'])
    print('   paras(lines,maxChars,wMm)', [(q['lines'], q['maxLine'], q['widthMm']) for q in p['paras']], 'chars', p['bodyChars'])
    for s in p['spills']: print('   SPILL', s)
