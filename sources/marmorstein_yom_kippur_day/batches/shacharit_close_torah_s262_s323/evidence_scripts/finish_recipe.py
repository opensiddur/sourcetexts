from pathlib import Path
from copy import deepcopy
import json
B=Path(__file__).parent;p=B/'recipe_draft.json';r=json.loads((B/'recipe_paratext_draft.json').read_text(encoding='utf-8'));ROOT='urn:x-opensiddur:text:siddur:yom_kippur/daytime';choice=ROOT.replace(':text:',':condition:')+'/shacharit/frankfurt_penalty_order'
# An unnamed community that uses the Frankfurt order is a choice, not another city.
for u in r['units']:
 if u['stem']=='confession_al_chet_continuous':
  for segs in u['languages'].values():
   for s in segs:
    if s.get('conditions'):
     value=s['conditions'][0]['features']['frankfurt_am_main']
     s['conditions']=[{'operator':'any'if value else'none','conditions':[{'type':'opensiddur:rite','features':{'frankfurt_am_main':True}},{'type':'opensiddur:variant','features':{choice:True}}]}]
rowconditions={s['corresp']:s.get('conditions',[])for u in r['units']for segs in u['languages'].values()for s in segs}
new=[]
for item in r['order']:
 runs=[]
 for span in item['ranges']:
  cs=rowconditions[span['parts'][0]['target']]
  if runs and runs[-1][0]==cs:runs[-1][1].append(span)
  else:runs.append((cs,[span]))
 for cs,spans in runs:
  v=deepcopy(item);v['ranges']=deepcopy(spans)
  targets={p['target']for span in spans for p in span['parts']}
  v['junction_instructions']=[q for q in v.get('junction_instructions',[])if q['source_target']in targets]
  if cs:v['conditions']=v.get('conditions',[])+cs
  new.append(v)
r['order']=new
# Source root selection owns one scope around a complete alternative; part callers
# above separately gate their exact lexical extents and local role cues.
for u in r['units']:
 for segs in u['languages'].values():
  i=0
  while i<len(segs):
   if not segs[i].get('conditions'):i+=1;continue
   cs=segs[i]['conditions'];z=i
   while z+1<len(segs)and segs[z+1].get('conditions')==cs:z+=1
   if z>i:
    segs[i]['condition_end_corresp']=segs[z]['corresp']
    for j in range(i+1,z+1):segs[j].pop('conditions')
   i=z+1
r['status']='provisional_pending_Metz_endpoint_and_generated_acceptance'
(B/'recipe_preidentity_draft.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Bound conditional row runs to their own source words, source roles and captions; no fake calendar declarations.')
