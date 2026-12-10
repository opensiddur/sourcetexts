from pathlib import Path
import json,re,unicodedata
from difflib import SequenceMatcher
B=Path(__file__).parent;p=B/'recipe_draft.json';r=json.loads(p.read_text());source=json.loads((B/'working_source_pages.json').read_text());blocks={b['id']:b for page in source['pages']for b in page['blocks']}
# Reflow Hebrew after maqaf; preserve diplomatic breaks in immutable readings.
flow=[]
for u in r['units']:
 for seg in u['languages'].get('he',[]):
  for f in seg['fragments']:
   if re.search('־\\s+',f['text']):
    old=f['text'];f['text']=re.sub('־\\s+','־',old);flow.append({'source':f['source_span'],'before':old,'after':f['text']})
   for q in f.get('quotations',[]):q['text']=re.sub('־\\s+','־',q['text'])
jerusalem=[]
for u in r['units']:
 for segment in u['languages'].get('he',[]):
  for f in segment['fragments']:
   if f.get('source_span',{}).get('block')not in ['s248-b1','s248-b3']:continue
   old=f['text'];f['text']=old.replace('ָ͏ִ','ָֽ͏ִ')
   if old!=f['text']:jerusalem.append({'source':f['source_span'],'before':old,'after':f['text'],'authority':'Explicit standing AGENTS Jerusalem convention; meteg normalization not an image claim. Human1 s218 exception untouched.'})
   for q in f.get('quotations',[]):q['text']=q['text'].replace('ָ͏ִ','ָֽ͏ִ')
(B/'jerusalem_convention_receipt.json').write_text(json.dumps(jerusalem,ensure_ascii=False,indent=2)+'\n')
for spec in r.get('source_phrase_spans',[]):spec['text']=re.sub('־\\s+','־',spec['text'])
for spec in r.get('source_performance_labels',[]):
 if 'before'in spec:spec['before']=re.sub('־\\s+','־',spec['before'])
# Initial source labels travel with their exact literal source part under the
# explicit local performance-rubrics exception, not as detached parallel rows.
units={u['stem']:u for u in r['units']}
for item in r['order']:
 moved=False
 for span in item.get('ranges',[]):
  for part in span['parts']:
   for instruction in list(part.get('instructions',[])):
    if instruction.get('type')!='description' or ':role/'not in instruction.get('corresp',''):continue
    if instruction.get('witnesses')!=['he']:raise ValueError('Unexpected translated role cue')
    printed=instruction['text'];expansion=printed
    for abbreviation in instruction.get('abbreviations',[]):expansion=expansion.replace(abbreviation['abbr'],abbreviation['expan'])
    r['source_performance_labels'].append({'id':'opening_'+item['key']+'_'+part['target'].rsplit('/',2)[-2]+'_'+part['target'].rsplit('/',1)[-1], 'file':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he/'+item['key']+'.xml','language':'he','at_part_start':part['target'],'printed':printed,'expansion':expansion,'role':instruction['corresp'],'facs':instruction.get('facs')})
    part['instructions'].remove(instruction);moved=True
 if moved:
  declarations=item.setdefault('declarations',[])
  if not any(d['type']=='opensiddur:paratext'for d in declarations):declarations.append({'type':'opensiddur:paratext','features':{'performance-rubrics':True}})
# Each acrostic span contains the complete independently read first grapheme.
r['source_acrostics']=[]
for work,marks in json.loads((B/'all_acrostics_verified.json').read_text()).items():
 for i,mark in enumerate(marks,1):
  a,z=mark['chars'];raw=blocks[mark['block']]['text'];assert raw[a:z]==mark['grapheme']
  matches=[]
  for u in r['units']:
   for seg in u['languages'].get('he',[]):
    for f in seg['fragments']:
     ref=f.get('source_span',{})
     if ref.get('block')==mark['block']and ref['chars'][0]<=a and z<=ref['chars'][1]:matches.append((u,seg,f))
  assert len(matches)==1,(work,mark,matches)
  u,seg,f=matches[0];ref=f['source_span'];piece=raw[slice(*ref['chars'])];mapping={}
  for tag,lo,hi,newlo,newhi in SequenceMatcher(None,piece,f['text'],autojunk=False).get_opcodes():
   if tag=='equal':mapping.update((j,newlo+j-lo)for j in range(lo,hi+1))
   else:mapping[lo]=newlo;mapping[hi]=newhi
  assert a-ref['chars'][0]in mapping and z-ref['chars'][0]in mapping
  offset=mapping[a-ref['chars'][0]];end=mapping[z-ref['chars'][0]];assert f['text'][offset:end]==mark['grapheme'];after=''
  spec={'id':'acrostic_'+work+'_'+str(i),'file':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he/'+u['stem']+'.xml','text':mark['grapheme'],'offset':offset,'fragment_text':f['text'],'xpath':"//tei:milestone[@corresp='"+seg['corresp']+"']/following-sibling::tei:seg[@type='prayer']["+str(seg['fragments'].index(f)+1)+"]",'source':{'block':mark['block'],'chars':mark['chars']}}
  r['source_acrostics'].append(spec)
r['source_attributions']=[]
for q in json.loads((B/'late_quotes_review.json').read_text()):
 if ':bible:'in q['reference']:continue
 candidates=[]
 for u in r['units']:
  for segment in u['languages'].get(q['language'],[]):
   for f in segment['fragments']:
    ref=f.get('source_span',{})
    if ref.get('block')==q['block']and ref['chars'][0]<=q['chars'][0]and q['chars'][1]<=ref['chars'][1]:candidates.append((u,segment,f))
 assert len(candidates)==1
 u,segment,f=candidates[0];assert f['text'].endswith(q['text'])
 r['source_attributions'].append({'file':('prayerbook_for_the_day_of_atonement-heidenheim-1965-he'if q['language']=='he'else'prayerbook_for_the_day_of_atonement-marmorstein-1965-en')+'/'+u['stem']+'.xml','xpath':"//tei:milestone[@corresp='"+segment['corresp']+"']/following-sibling::tei:seg[@type='prayer']["+str(segment['fragments'].index(f)+1)+"]",'text':q['text'],'fragment_text':f['text'],'source':q['reference']})
r['canonical_verse_projections']=[{'stem':'exodus_34_6_printing_206','source_key':'vayaavor_printing_206','verse':'urn:x-opensiddur:text:bible:exodus/34/6','context':'urn:x-opensiddur:text:siddur:yom_kippur/daytime/selichot_projections/exodus_34_6_printing_206','second_half_starts':{'he':'אֶֽרֶךְ','en':'slow to anger'}}]
r['canonical_subverse_printings']=[{'source_key':'vayaavor_printing_206','verse':'urn:x-opensiddur:text:bible:exodus/34/7','last_part_starts':{'he':'וְנַקֵּה','en':'and purifies'}}]
(B/'hebrew_flow_receipt.json').write_text(json.dumps(flow,ensure_ascii=False,indent=2)+'\n')
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('Final semantics:',len(r['source_acrostics']),'acrostic marks;',len(r['source_performance_labels']),'gated source labels;',len(flow),'maqaf joins')
