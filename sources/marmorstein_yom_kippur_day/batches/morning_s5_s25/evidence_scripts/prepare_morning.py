from pathlib import Path
from copy import deepcopy
import json,hashlib
r=Path('/tmp/yk-day');old=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_rosh_hashanah_2/batches/morning_s25_s45');new=r/'sources/marmorstein_yom_kippur_day/batches/morning_s5_s25';new.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
resolved=read(r/'morning-adjudication/resolved.json');target={u['stem']:u for u in resolved['units']}
recipe=read(old/'morning_units.json');order=read(old/'morning_order.json')
def remap(x):
 if isinstance(x,dict):
  d={k:remap(v) for k,v in x.items()}
  if isinstance(d.get('scan'),str) and d['scan'].startswith('s') and d['scan'][1:].isdigit():
   n=int(d['scan'][1:]);assert 25<=n<=45,(n,x);d['scan']='s'+str(n-20)
  return d
 if isinstance(x,list):return [remap(v) for v in x]
 if isinstance(x,str):return x.replace('rosh_hashanah/day_two','yom_kippur/daytime').replace('rosh_hashanah/morning_preliminaries','yom_kippur/daytime/morning_preliminaries').replace(':siddur:rosh_hashanah/',':siddur:yom_kippur/daytime/').replace('prayerbook_for_the_new_year_second_day','prayerbook_for_the_day_of_atonement')
 return x
units=remap(recipe['units']);keys={u['stem'] for u in units}
for u in units:
 t=target[u['stem']]
 for lang,segs in u['languages'].items():
  frags=[f for ss in segs for f in ss['fragments']];fresh=[f for ss in t['languages'][lang] for f in ss['fragments']];assert len(frags)==len(fresh)
  for dest,src in zip(frags,fresh):
   assert dest['scan']==src['scan'] and dest['printed_page']==src['printed_page'];dest['text']=src['text']
   for field in ('abbreviations','uncertain_characters'):
    if field in src:dest[field]=deepcopy(src[field])
    else:dest.pop(field,None)
 for lang,cs in u.get('citations',{}).items():
  for i,c in enumerate(cs):
   if u['stem']=='anna_bekhoach' and i==0:c['text']=resolved['source_attributions']['anna_bekhoach']['text']
   # All citation provenance in the original encoding recipe was remapped above.
for stem,t in target.items():
 if stem in keys:continue
 u=deepcopy(t);u.pop('reuse',None);u['map_root']=True;u['publication_context']='urn:x-opensiddur:text:siddur:yom_kippur/daytime/morning_occurrences/'+stem
 if stem in ('morning_entrance_verses','morning_before_prayer'):
  u['urn']=u['publication_context'];u['map_root']=False
 if stem=='morning_shema_yisrael':u['urn']='urn:x-opensiddur:text:prayer:shema/shema_yisrael';u['map_root']=True
 if stem=='qorbanot_barukh_shem':
  u['map_root']=False
  for ss in u['languages']['he']:ss.pop('corresp',None)
 units.append(u)
def rebind_contexts(value):
 if isinstance(value,dict):return {k:rebind_contexts(v) for k,v in value.items()}
 if isinstance(value,list):return [rebind_contexts(v) for v in value]
 if isinstance(value,str):return value.replace(':siddur:rosh_hashanah/',':siddur:yom_kippur/daytime/')
 return value
units=rebind_contexts(units)
# The occurrence keys use prior standard spellings; normalize identifiers only in builder.
plan=remap({k:order[k] for k in ('documentary_order','expanded_order','local_instructions')})
for item in plan['local_instructions']:
 item['source']=deepcopy(resolved['documentary_instructions'][item['key']])
 if item.get('documentary_navigation'):
  item['documentary_navigation']['target_by_language']={lang:('urn:x-opensiddur:text:prayer:elohai_neshamah' if item['key'].startswith('german_rite_elohai') else 'urn:x-opensiddur:text:prayer:birkhot_hatorah/laasoq')+'@prayerbook_for_the_day_of_atonement-'+('heidenheim-1965-he' if lang=='he' else 'marmorstein-1965-en') for lang in ('he','en')}
write(new/'resolved.json',resolved);write(new/'encoding_recipe.json',{'units':units,'corrections':remap(recipe['corrections']),'basis':'Prior reviewed encoding boundaries only, rebound to each target literal fragment and provenance. No night templates copied.','resolved_sha256':hashlib.sha256((new/'resolved.json').read_bytes()).hexdigest()});write(new/'morning_order.json',plan)
print(len(units),'literal source modules prepared; no batch acceptance implied')
