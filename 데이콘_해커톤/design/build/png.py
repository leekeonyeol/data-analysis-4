import sys, pymupdf
doc = pymupdf.open(sys.argv[1]); out = sys.argv[2]; dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 150
only = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
print('pages', len(doc))
for p in doc:
    if only and p.number + 1 not in only: continue
    p.get_pixmap(dpi=dpi).save(f'{out}/p{p.number+1:02d}.png')
