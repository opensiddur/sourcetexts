from pathlib import Path
from lxml import html,etree
import json,hashlib,unicodedata
B=Path('/tmp/yk-day/selichot_s206_next');O=B/'review_candidate_H/qa/html';ident='urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/selichot_opening'
def prefix(path):
 t=html.parse(str(path));main=t.xpath('//main')[0];parts=[]
 def walk(n):
  if n.get('id')==ident:raise StopIteration
  if n.tag in ['script','style']or'popover'in n.attrib or 'note-ref'in n.get('class','')or'note-number'in n.get('class',''):return
  if n.text:parts.append(n.text)
  for c in n:
   walk(c)
   if c.tail:parts.append(c.tail)
 try:walk(main)
 except StopIteration:pass
 return ' '.join(unicodedata.normalize('NFC',''.join(parts)).split())
d={'scope':'Every NFC-equivalent displayed prefix text token before the new Selichot section root; frozen F is the immediate prefix comparator linked to accepted205 by the separate manifest proof. Excludes popover payload/note numbering and styles/scripts. No equality claimed for generated whole-book bytes.' ,'profiles':{}}
for name in ['documentary_hebrew','documentary_parallel']:
 p={k:B/('review_candidate_'+k)/'exports_release'/name/'book.html'for k in ['F','H']};v={k:prefix(f)for k,f in p.items()};d['profiles'][name]={'equal':v['F']==v['H'],'chars':{k:len(x)for k,x in v.items()},'normalized_prefix_sha256':{k:hashlib.sha256(x.encode()).hexdigest()for k,x in v.items()},'html_inputs':{k:hashlib.sha256(f.read_bytes()).hexdigest()for k,f in p.items()}}
(O/'prefix_compare.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(d['profiles'],indent=2))
