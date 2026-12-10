from pathlib import Path
import json,hashlib,copy
B=Path(__file__).parent
raw=(B/'recipe_candidate_v7.json').read_bytes();r=json.loads(raw);before=copy.deepcopy(r);m=json.loads((B/'pure_structure_grouping_v9.json').read_text());assert hashlib.sha256(raw).hexdigest()==m['recipe_sha256'];assert len(r['units'])==len(m['units'])
changed=[]
for u,g in zip(r['units'],m['units']):
 assert u['stem']==g['stem'] and set(u['languages'])==set(g['languages'])
 for lang,q in g['languages'].items():
  parts=u['languages'][lang];assert len(parts)==len(q['parts'])
  old=bool(u.get('poetry',{}).get(lang));assert old==q['documentary_poetry']
  if old!=q['poetry']:
   u.setdefault('poetry',{})[lang]=q['poetry'];u.setdefault('documentary_poetry',{})[lang]=old
  for i,(p,t) in enumerate(zip(parts,q['parts'])):
   assert t['part_index']==i and p['corresp']==t['corresp'] and p['paragraph']==t['old_paragraph'] and p['documentary_row']==t['documentary_row']
   p['paragraph']=t['paragraph']
  if q['changed']:changed.append({'stem':u['stem'],'language':lang,'reason':q['reason']})
# Everything but the explicit pure-source hierarchy remains exact.
check=copy.deepcopy(r)
for u,old in zip(check['units'],before['units']):
 u.pop('documentary_poetry',None)
 if 'poetry'in old:u['poetry']=old['poetry']
 else:u.pop('poetry',None)
 for lang,parts in u['languages'].items():
  for p,q in zip(parts,old['languages'][lang]):p['paragraph']=q['paragraph']
assert check==before
r['status']='source_structure_corrected_candidate_v9_not_batch_accepted';r['pure_structure_review_sha256']=hashlib.sha256((B/'pure_structure_grouping_v9.json').read_bytes()).hexdigest()
f=B/'recipe_candidate_v9.json';f.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(B/'pure_structure_delta_v9.json').write_text(json.dumps({'status':'pass','before_recipe_sha256':m['recipe_sha256'],'after_recipe_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'only_changes':['pure-source per-language poetry flags','explicit documentary container override preserving prior value','pure-source paragraph/line groups','preparation status and grouping proof hash'],'part_fragment_payloads_unchanged':968,'order_unchanged':528,'changed_witness_units':changed},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(len(changed),'changed source witnesses; exact words/IDs/rows invariant')
