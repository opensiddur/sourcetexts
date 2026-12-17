"""Apply bounded intrinsic source alternatives using existing recipe interfaces."""
from pathlib import Path
from copy import deepcopy
import json
B=Path(__file__).parent;r=json.loads((B/'recipe_draft.json').read_text());plan=json.loads((B/'working_encoding_plan.json').read_text());src=json.loads((B/'working_source_pages.json').read_text());blocks={b['id']:b for p in src['pages']for b in p['blocks']};decisions=[]
for unit in r['units']:
 if unit['stem']!='el_melekh_yoshev':continue
 for lang,segments in list(unit['languages'].items()):
  separated=[]
  for segment in segments:
   for index,fragment in enumerate(segment['fragments']):
    part=deepcopy(segment);part['fragments']=[deepcopy(fragment)]
    if index:
     for key in ['corresp','reference_unit','anchor']:part.pop(key,None)
    separated.append(part)
  unit['languages'][lang]=separated
for condition in plan['conditions']:
 if not condition.get('scope')or not condition.get('id','').startswith(('shabbat_s','and_fear_s','supplement_')):continue
 for ref in condition['scope']:
  a,z=ref['chars'];printed=blocks[ref['block']]['text'][a:z];assert printed.startswith('(')and printed.endswith(')'),(condition['id'],printed)
  found=0
  for unit in r['units']:
   for lang,segments in list(unit['languages'].items()):
    out=[]
    for seg in segments:
     matches=[f for f in seg['fragments']if f.get('source_span',{}).get('block')==ref['block']and printed in f['text']]
     if not matches:out.append(seg);continue
     assert len(matches)==1 and len(seg['fragments'])==1,'Condition fragment requires an explicit source split'
     fragment=matches[0];before,_,after=fragment['text'].partition(printed);pieces=[before,printed,after];sourcequotes=fragment.get('quotations',[]);assigned=[];first=True
     original_start,original_end=fragment['source_span']['chars']
     assert original_start<=a<z<=original_end
     exact_spans=[[original_start,a],[a,z],[z,original_end]]
     for i,text in enumerate(pieces):
      if not text.strip():continue
      part=deepcopy(seg);f=deepcopy(fragment);f['text']=text;f['page_start']=bool(fragment.get('page_start',True)and first)
      f['source_span']['chars']=exact_spans[i]
      if not first:
       for key in ['corresp','reference_unit','anchor']:part.pop(key,None)
      first=False
      q=[deepcopy(q)for q in sourcequotes if q['text']in text];assigned.extend(q)
      if q:f['quotations']=q
      else:f.pop('quotations',None)
      part['fragments']=[f]
      if i==1:
       part['marked']=True;part['conditions']=[{'type':'opensiddur:holiday-aggregate','features':{'shabbat':True}}]if condition['id'].startswith('shabbat_s')else[{'type':'opensiddur:variant','features':{condition['existing_condition']:True}}]
      out.append(part)
     assert len(assigned)==len(sourcequotes),'Intrinsic condition crosses a Bible quotation; split the quotation explicitly'
     found+=1;decisions.append({'condition':condition['id'],'module':unit['stem'],'language':lang,'printed':printed,'interpretation':'local known-Shabbat insertion'if condition['id'].startswith('shabbat_s')else'independent source optional wording'})
    unit['languages'][lang]=out
  assert found==1,(condition['id'],'must have exactly one printed source span',found)
# Expose the actual coherent stanza boundaries already identified in the source
# plan, including each complete continuous Shabbat/weekday poem.
for unit in r['units']:
 if unit['stem']in {'sarei_qodesh_hayyom','sarei_qodesh_hayom','shofet_kol_haaretz'}:
  for groups in unit.get('reference_groups',{}).values():
   for group in groups:
    ordinal=group['corresp'].rsplit('_',1)[-1];group['corresp']=unit['urn']+'/stanza_'+ordinal
for work in plan['works']:
 mapping=work.get('canonical_parts_by_stanza',{})
 if not mapping:continue
 unit=next(u for u in r['units']if u['stem']==work['stem'])
 for groups in unit.get('reference_groups',{}).values():
  for group in groups:
   ordinal=group['corresp'].rsplit('_',1)[-1]
   if ordinal in mapping:group['corresp']=mapping[ordinal]
# Regional performance belongs to the composition. A directly reusable
# canonical insert must not inherit the rite of this particular occurrence.
compound=next(u for u in r['units']if u['stem']=='mechal_veselach')
compound['map_root']=False
for segments in compound['languages'].values():
 for segment in segments:
  if any(fs['type']=='opensiddur:rite'for fs in segment.get('conditions',[])):segment.pop('conditions')
r['canonical_wrappers']=[{'stem':'vidui_15','urn':'urn:x-opensiddur:text:prayer:vidui/15','source_key':compound['stem'],'title':deepcopy(compound['title'])}]
r['status']='draft_pending_individual_source_answers_and_independent_encoding_review'
(B/'recipe_draft.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');(B/'intrinsic_condition_decisions.json').write_text(json.dumps(decisions,ensure_ascii=False,indent=2)+'\n');print('intrinsic conditional spans',len(decisions))
