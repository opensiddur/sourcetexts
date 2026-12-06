"""Apply independently mapped paratext; retain source ownership decisions."""
from pathlib import Path
from copy import deepcopy
import json,re,hashlib,unicodedata
B=Path(__file__).parent
ROOT='urn:x-opensiddur:text:siddur:yom_kippur/daytime'
r=json.loads((B/'recipe_pristine_draft.json').read_text(encoding='utf-8'));source=json.loads((B/'source_pages_resolved.json').read_text(encoding='utf-8'));blocks={b['id']:dict(b,scan=p['scan'])for p in source['pages']for b in p['blocks']};units={u['stem']:u for u in r['units']};locations=[];record=[]
for name in ['paratext_plan_262_281.json','paratext_plan_282_303.json','paratext_plan_304_323.json']:
 locations+=json.loads((B/name).read_text(encoding='utf-8'))['locations']
role_uri='urn:x-opensiddur:instruction:role/'
roles={'ח׳':'reader','ח':'reader','חזן':'reader','חזן.':'reader','ק׳':'congregation','קהל':'congregation','קו״ח':'reader_and_congregation','חו״ק':'reader_and_congregation','קו׳':'reader_and_congregation','Reader:':'reader','Priests:':'kohanim','Congregation:':'congregation','Cong.':'congregation'}
def fs(c):return [{'type':t,'features':{k:v}}for t,k,v in c]
def facs(n):return 'https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n'+str(n-1)+'.jpg'
def norm(t):return ' '.join(unicodedata.normalize('NFKD',t).split()).rstrip('.:')
def target_for(x):
 u=units[x['work']];lang=x['witness'];a=x.get('anchor_offset',0);bid=x.get('anchor_block')
 matches=[s for s in u['languages'].get(lang,[])if any(f['source_span']['block']==bid and f['source_span']['chars'][0]<=a<f['source_span']['chars'][1]for f in s['fragments'])]
 if not matches:
  matches=[s for s in u['languages'].get(lang,[])if any(f['source_span']['block']==bid and f['source_span']['chars'][1]==a for f in s['fragments'])]
 if len(matches)!=1:
  if x.get('recipe_target'):
   matches=[s for s in u['languages'].get(lang,[])if s['corresp']==x['recipe_target']]
 if len(matches)!=1:raise ValueError(('Paratext target',x['kind'],x['source'],x['work'],len(matches)))
 return matches[0]['corresp']
def findpart(target):
 found=[(item,span,part)for item in r['order']for span in item.get('ranges',[])for part in span.get('parts',[])if part['target']==target]
 if len(found)!=1:raise ValueError(('partowner',target,len(found)))
 return found[0]
for x in locations:
 kind=x['kind'];src=x['source'];bid=src['block'];field=src.get('field','text');text=src.get('printed',src.get('text',''));entry={'source':src,'kind':kind,'work':x.get('work'),'witness':x.get('witness')}
 if kind in ['speaker metadata','translation-linkage cue','running head','printed page number','page head metadata','printed folio']:
  entry['treatment']='source evidence only'if'cue'in kind else'page metadata and source inventory';record.append(entry);continue
 if kind in ['biblical quotation overlay','recited citation introduction','intrinsic parenthesis','prayer','rubric-embedded closing formula','footnote anchor','personal-name placeholder','name placeholder']:
  entry['treatment']='already owned by spoken span or separate structured source mapping';record.append(entry);continue
 if not x.get('work')or x['work']not in units:raise ValueError(('Unknown paratextwork',x))
 if kind=='heading'and x.get('placement')=='inline':entry['treatment']='already part of Bible verse source';record.append(entry);continue
 target=target_for(x);entry['target']=target;item,span,part=findpart(target);u=units[x['work']];lang=x['witness'];scan=blocks[bid]['scan']if bid in blocks else int(re.search(r'\d+',bid)[0]);conditions=fs(x.get('conditions',[]))
 if kind in ['variant','attribution','footnote','citation']:
  # Citation ownership is local and unique; notes are never prayer speech.
  citation={'scan':'s'+str(scan),'text':text,'note_type':'citation'if kind=='citation'else'explanation'if kind=='variant'else'commentary','target':target,'language':x.get('language',lang)}
  if kind=='variant':citation['text_type']='variant'
  citation['source_placement']=x.get('placement','before')
  if x.get('marker_before')or x.get('note_marker'):
   citation['source_markers']={k:x[k]for k in ['marker_before','note_marker']if k in x}
  if conditions:citation['conditions']=conditions
  if x.get('lemma'):citation['anchor_after']=x['lemma']['printed']
  if kind=='citation':
   verses={'torah_leviticus_16':'leviticus/16','torah_isaiah_57_14_21':'isaiah/57/14','torah_ashrei':'psalms/145','torah_psalm_29':'psalms/29','torah_psalm_24':'psalms/24'}
   if x['work']in verses:citation['reference']='urn:x-opensiddur:text:bible:'+verses[x['work']]
  # A source caption may precede the first spoken leaf; preserve its physical source.
  u.setdefault('citations',{}).setdefault(lang,[]).append(citation);entry['source_markers']=citation.get('source_markers',{});entry['treatment']='anchored source note';record.append(entry);continue
 if kind not in ['speaker','speaker metadata','instruction','heading','reprise','aliyah label']:raise ValueError(('Unclassified',kind,x))
 instruction={'text':text,'witnesses':[lang],'language':x.get('language',lang),'facs':facs(scan),'type':'description'if kind in ['speaker','speaker metadata','heading','aliyah label']else'instruction'}
 if kind=='heading':instruction['semantic_heading']=True
 role=x.get('role')or roles.get(text)
 if role=='priests':role='kohanim'
 if role in ['both','reader_and_congregation']:role='reader_and_congregation'
 if kind in ['speaker','speaker metadata']and role:
  if role in ['individual_called_upon']:role='reader'
  instruction['corresp']=role_uri+role
  part['role']=role_uri+role
  if text in ['ח׳','ק׳','קו״ח','חו״ק','קו׳','ח']:
   instruction['abbreviations']=[{'abbr':text,'expan':{'ח׳':'חזן','ח':'חזן','ק׳':'קהל','קו״ח':'קהל וחזן','חו״ק':'חזן וקהל','קו׳':'קהל וחזן'}[text]}]
 # Integral Hebrew words in an English rubric are not translation linkage cues.
 if instruction['language']=='en'and re.search('[א-ת]',text):
  instruction['language_spans']=[{'text':m.group(),'language':'he'}for m in re.finditer(r'[א-ת\u0591-\u05c7\u034f][א-ת\u0591-\u05c7\u034f״׳]*(?:[ \n]+[א-ת\u0591-\u05c7\u034f][א-ת\u0591-\u05c7\u034f״׳]*)*',text)]
 if kind=='reprise':
  if bid=='s270-b25':instruction['reference']=next(s['corresp']for s in units['confession_al_chet_continuous']['languages']['he']if s['fragments'][0]['source_span']['block']=='s272-b1')
  elif bid=='s286-b23':instruction['reference']=units['duchaning_dream_prayer']['languages']['he'][0]['corresp']
  elif bid=='s288-b19':instruction['reference']=units['repetition_sim_shalom_closing']['languages']['he'][0]['corresp']
  elif bid=='s284-b15':instruction['reference']=units['repetition_modim_closing']['languages']['he'][0]['corresp']
 if bid=='s316-b2':
  instruction.pop('language_spans',None);instruction['page_navigation']={'phrase':'(page 162)','prefix':'page ','target':units['torah_ashrei']['languages']['he'][0]['corresp']}
 place='instructions_after'if x.get('placement')in['after','after-response']else'instructions'
 existing=part.setdefault(place,[])
 # Metadata and a separate block may describe the same one physical label.
 same=[v for v in existing if v['witnesses']==[lang]and norm(v['text'])==norm(text)]
 if same:
  if role:same[0]['corresp']=role_uri+role
  if conditions:same[0]['conditions']=conditions
  entry['treatment']='bound to existing one printed label';record.append(entry);continue
 if kind=='speaker metadata':
  existing_role=[v for v in existing if v['witnesses']==[lang]and v.get('corresp')==instruction.get('corresp')]
  if existing_role:entry['treatment']='metadata describes already rendered printed role';record.append(entry);continue
 if conditions:instruction['conditions']=conditions
 # Route guidance must remain visible at the junction even if the next words omit.
 if kind=='instruction'and not conditions and(item.get('conditions')or any(s.get('conditions')for s in u['languages'].get(lang,[]))):
  instruction['source_target']=target;instruction['source_placement']='after'if place=='instructions_after'else'before'
  item.setdefault('junction_instructions',[]).append(instruction)
 else:existing.append(instruction)
 entry['treatment']='service '+place;record.append(entry)
# Full EN footer reprise is documentary, not another spoken refrain.
unit=units['confession_al_chet_continuous'];bid='s271-b24';row=unit['languages']['en'][60];unit.setdefault('citations',{}).setdefault('en',[]).append({'scan':'s271','text':blocks[bid]['text'],'note_type':'commentary','target':row['corresp'],'reference':unit['languages']['en'][61]['corresp']+'@prayerbook_for_the_day_of_atonement-marmorstein-1965-en','conditions':[{'operator':'any','conditions':[{'type':'opensiddur:rite','features':{'frankfurt_am_main':True}},{'type':'opensiddur:variant','features':{ROOT.replace(':text:',':condition:')+'/shacharit/frankfurt_penalty_order':True}}]}]})
record.append({'source':{'block':bid,'field':'text','chars':[0,len(blocks[bid]['text'])]},'treatment':'documentary repeated refrain note; no second recitation'})
# Source marginal readings remain explicit qere/ketiv, not silent replacement.
notes=json.loads((B/'scripture_plan_304_323.json').read_text(encoding='utf-8'))['marginal_notes']
for spec in notes:
 for owner in r['units']:
  for cite in owner.get('citations',{}).get('he',[]):
   if cite['text']==spec['printed_note']['text']:
    cite['source_exact_word']=spec['printed_word']['text'];cite['source_markers']={'marker_before':{'printed':spec['printed_marker']['text']},'note_marker':{'printed':'*)'}}
 if not spec.get('qere_as_printed'):continue
 w=spec['printed_word'];read=spec['qere_as_printed']['text']
 fragments=[f for u in r['units']for seg in u['languages'].get('he',[])for f in seg['fragments']if f['source_span']['block']==w['block']and f['source_span']['chars'][0]<=w['start']<f['source_span']['chars'][1]]
 assert len(fragments)==1;fragments[0].setdefault('qere_ketiv',[]).append({'written':w['text'],'read':read})
u=units['confession_al_chet_continuous']
seg=next(s for s in u['languages']['he']if any(f['source_span']['block']=='s270-b16'for f in s['fragments']))
seg['fragments'].append({'scan':'s270','printed_page':seg['fragments'][-1]['printed_page'],'page_start':False,'text':':','source_span':{'block':'s270-b17','chars':[17,18]}})
for cite in u['citations'].get('he',[]):
 if cite['text'].endswith('):')and'וַעֲרִירוּת'in cite['text']:cite['text']=cite['text'][:-1]
# Apply the same anonymous regional-order choice to subsidiary notes and labels.
for owner in r['units']:
 if owner['stem']!='confession_al_chet_continuous':continue
 for notes in owner.get('citations',{}).values():
  for note in notes:
   if note.get('conditions')and note['conditions'][0].get('type')=='opensiddur:rite':
    value=note['conditions'][0]['features'].get('frankfurt_am_main')
    note['conditions']=[{'operator':'any'if value else'none','conditions':[{'type':'opensiddur:rite','features':{'frankfurt_am_main':True}},{'type':'opensiddur:variant','features':{ROOT.replace(':text:',':condition:')+'/shacharit/frankfurt_penalty_order':True}}]}]
for item in r['order']:
 if item['key']!='confession_al_chet_continuous':continue
 for span in item['ranges']:
  for part in span['parts']:
   for note in part.get('instructions',[])+part.get('instructions_after',[]):
    if note.get('conditions')and note['conditions'][0].get('type')=='opensiddur:rite':
     value=note['conditions'][0]['features'].get('frankfurt_am_main')
     note['conditions']=[{'operator':'any'if value else'none','conditions':[{'type':'opensiddur:rite','features':{'frankfurt_am_main':True}},{'type':'opensiddur:variant','features':{ROOT.replace(':text:',':condition:')+'/shacharit/frankfurt_penalty_order':True}}]}]
# Acrostic graphemes use their exact source offsets, independently of layout.
letters=json.loads((B/'paratext_plan_262_281.json').read_text(encoding='utf-8'))['caption_acrostic_letters']
for owner in r['units']:
 for seg in owner['languages'].get('he',[]):
  for f in seg['fragments']:
   ref=f['source_span'];a,z=ref['chars'];raw=blocks[ref['block']]['text']
   for mark in letters.get(ref['block'],[]):
    lo,hi=mark['chars']
    if a<=lo and hi<=z:
     # These source rows have no inline removed labels or apparatus preceding marks.
     prefix=raw[a:lo];offset=len(prefix)-len(prefix)+lo-a-len(raw[a:z])+len(raw[a:z].lstrip())
     if f['text'][offset:offset+len(mark['printed'])]!=mark['printed']:raise ValueError(('Acrostic coordinate changed',ref,mark))
     f.setdefault('acrostic_spans',[]).append({'kind':'acrostic','printed':mark['printed'],'text_chars':[offset,offset+len(mark['printed'])],'source_chars':mark['chars']})
r['paratext_ownership']=record
(B/'recipe_paratext_draft.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(B/'paratext_application_draft.json').write_text(json.dumps({'status':'provisional_pending_generated_review','entries':record},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Applied source paratext records',len(record),'no acceptance claimed.')
