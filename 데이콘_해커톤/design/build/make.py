import sys, os, importlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import build
pages = list(build.PAGES)
for m in ('pg2', 'pg3'):
    if os.path.exists(os.path.join(here, m + '.py')): pages += importlib.import_module(m).PAGES
css = open(os.path.join(here, 'style.css'), encoding='utf8').read()
out = ('<!DOCTYPE html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<title>준비 브리핑</title>\n<style>\n' + css + '</style>\n</head>\n<body>\n' + build.DEFS + '\n'
       + '\n'.join(f() for f in pages) + '\n</body>\n</html>\n')
open(sys.argv[1], 'w', encoding='utf8', newline='\n').write(out)
print('written', len(pages), 'pages', len(out))
