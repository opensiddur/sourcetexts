from lxml import etree as E
from pathlib import Path
from collections import defaultdict,Counter
import json
F=Path(__file__).resolve().parents[2];out=F/'qa/html'
p=F/'exports_release/documentary_parallel/electronic.xml';doc=E.parse(str(p))
P='http://jewishliturgy.org/ns/processing';T='http://www.tei-c.org/ns/1.0';X='http://www.w3.org/XML/1998/namespace'
parallels=doc.findall('.//{%s}parallel'%P)
rows=[];mapping=defaultdict(lambda:defaultdict(list))
for i,r in enumerate(parallels):
 cols={}
 for c in r.findall('{%s}parallelItem'%P):
  lang={'primary':'he','parallel':'en'}[c.get('role')];parts=[]
  for n in c.iter('{%s}milestone'%T):
   if next(n.iterancestors('{%s}parallelItem'%P),None) is not c:continue
   t=n.get('corresp','')
   if not t.endswith('/part_1'):continue
   if '/close_torah_occurrences/' in t:
    key=t.split('/close_torah_occurrences/')[1].split('@')[0];parts.append(key);mapping[key][lang].append(i)
  cols[lang]=parts
 if any(cols.values()):rows.append(dict(i=i,line=r.sourceline,cols=cols))
print('rowcount',len(rows),'keys',len(mapping))
bad={k:dict(v) for k,v in mapping.items() if 'he' in v and 'en' in v and v['he']!=v['en']}
print('bad',len(bad));print(str(list(bad.items())[:15])[:2000]);print('bad by stem',Counter(k.split('/')[0] for k in bad))
for r in rows:
 if (len(r['cols'].get('en',[]))>12 or len(r['cols'].get('he',[]))>12):print('bigrow',r['i'],r['line'],{l:(len(a),a[:2],a[-2:]) for l,a in r['cols'].items()})
(out/'compiled_rows.json').write_text(json.dumps(dict(rows=rows,membership=mapping,mispaired=bad),ensure_ascii=False,indent=2)+'\n')
