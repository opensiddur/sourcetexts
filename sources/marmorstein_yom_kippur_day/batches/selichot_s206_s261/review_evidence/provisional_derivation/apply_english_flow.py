"""Flow only independently reviewed physical line-wrap hyphens; raw source stays."""
from pathlib import Path
import json,hashlib
B=Path(__file__).parent;cases=json.loads((B/'english_line_wrap_candidates.json').read_text());dec=json.loads((B/'english_line_wrap_decisions.json').read_text());assert dec['input_sha256']==hashlib.sha256((B/'english_line_wrap_candidates.json').read_bytes()).hexdigest();assert not dec['unresolved'];actions={d['id']:d['action']for d in dec['decisions']};r=json.loads((B/'recipe_draft.json').read_text());receipt=[]
groups={}
for case in cases:groups.setdefault((case['block'],case['printed']),[]).append(case)
for group in groups.values():
 case=group[0];assert len({actions[c['id']]for c in group})==1,'One printed spelling has conflicting reviewed flow actions'
 replacement=case['joined']if actions[case['id']]=='join'else case['retained_hyphen'];count=0
 for u in r['units']:
  for seg in u['languages'].get('en',[]):
   for f in seg['fragments']:
    if f.get('source_span',{}).get('block')!=case['block']:continue
    count+=f['text'].count(case['printed']);f['text']=f['text'].replace(case['printed'],replacement)
    for q in f.get('quotations',[]):q['text']=q['text'].replace(case['printed'],replacement)
 if count!=len(group):raise ValueError('Reviewed physical wrap must occur once in its source fragments: '+str((case['id'],case['block'],count)))
 receipt.append({'cases':[c['id']for c in group],'block':case['block'],'source':case['printed'],'flowed':replacement,'action':actions[case['id']]})
(B/'english_flow_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');(B/'recipe_draft.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print('reviewed English physical wraps flowed',len(receipt))
