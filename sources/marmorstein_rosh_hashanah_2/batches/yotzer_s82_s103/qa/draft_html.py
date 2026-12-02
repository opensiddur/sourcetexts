from pathlib import Path
import json
from opensiddur.exporter.html.html import build_book
r=Path('/tmp/day2-yotzer-review')
c=r/'prospective_compilation'
p=r/'prospective_project'
for name,row in json.loads((c/'compile_manifest.json').read_text()).items():
 if name=='night_expanded':continue
 text=build_book(Path(row['electronic']),Path(row['settings']),p)
 out=c/name/'draft.book.html'
 out.write_text(text,encoding='utf-8')
 print(out,out.stat().st_size)
