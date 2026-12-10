from pathlib import Path
from lxml import html
import json,hashlib,unicodedata
B=Path('/tmp/yk-day/selichot_s206_next');O=B/'review_candidate_H/qa/html';ident='urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/selichot_opening'
def prefix(path):
 t=html.parse(str(path));main=t.xpath('//main')[0];tokens=[]
 def txt(s):
  if s and s.strip():tokens.append(['text',' '.join(unicodedata.normalize('NFC',s).split())])
 def walk(n):
  if n.get('id')==ident:raise StopIteration
  if n.tag in ['script','style']:return
  tokens.append(['open',n.tag,sorted(n.attrib.items())]);txt(n.text)
  for c in n:walk(c);txt(c.tail)
  tokens.append(['close',n.tag])
 try:walk(main)
 except StopIteration:pass
 return tokens
out={'scope':'Whole prefix before the new service, all element tags/attributes and meaningful text INCLUDING note markers and popover payload; ignores all-whitespace formatting nodes only and normalizes whitespace/NFC within meaningful text.','profiles':{}}
for profile in ['documentary_hebrew','documentary_parallel']:
 values={k:prefix(B/('review_candidate_'+k)/'exports_release'/profile/'book.html') for k in ['F','H']};out['profiles'][profile]={'equal':values['F']==values['H'],'tokens':{k:len(v) for k,v in values.items()},'sha256':{k:hashlib.sha256(json.dumps(v,ensure_ascii=False).encode()).hexdigest() for k,v in values.items()}}
(O/'prefix_full_DOM.json').write_text(json.dumps(out,indent=2));print(out)
