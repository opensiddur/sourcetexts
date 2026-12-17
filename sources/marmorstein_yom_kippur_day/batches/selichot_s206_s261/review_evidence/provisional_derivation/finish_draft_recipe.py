"""Place source paratext and local conditions around the span-derived draft."""
from pathlib import Path
from copy import deepcopy
from collections import Counter,defaultdict
import json,re,unicodedata
B=Path(__file__).parent;ROOT='urn:x-opensiddur:text:siddur:yom_kippur/daytime'
PROJECTS={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'}
recipe=json.loads((B/'recipe_draft.json').read_text());plan=json.loads((B/'working_encoding_plan.json').read_text());source=json.loads((B/'working_source_pages.json').read_text());blocks={b['id']:dict(b,scan=p['scan'],printed_page=p['printed_page'])for p in source['pages']for b in p['blocks']};blockorder={bid:i for i,bid in enumerate(blocks)};units={u['stem']:u for u in recipe['units']};workbyid={w['id']:w for w in plan['works']};meta=json.loads((B/'encoding_rows.json').read_text());ledger=json.loads((B/'source_derivation_ledger.json').read_text())['entries'];rowtarget={r['source_row']['id']:r['part']for r in meta};parts={};spans={};items={}
for item in recipe['order']:
 for span in item.get('ranges',[]):
  for part in span['parts']:parts[part['target']]=part;spans[part['target']]=span;items[part['target']]=item
entries=[];annotations=[];editorial_notes=[]
row_conditions={m['part']:m['source_row'].get('conditions',[])for m in meta}
for r in meta:
 for lang in ['he','en']:
  for ref in r['source_row'].get(lang,[]):entries.append({'source':ref,'lang':lang,'target':r['part'],'position':(blocks[ref['block']]['scan'],blockorder[ref['block']],ref['chars'][0])})
def note(text,lang,scan,kind='instruction'):
 return {'text':text,'witnesses':[lang],'language':lang,'type':kind,'facs':f'https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n{scan-1}.jpg'}
def owner(item,lang):
 target=''if item.get('_physical_caption')else item.get('attachment_or_target','');matching=[e for e in entries if e['lang']==lang and e['source']['block']==target.split(':')[0]]
 if matching:return min(matching,key=lambda e:e['position'])
 block=blocks[item['block']];position=(block['scan'],blockorder[item['block']],(item.get('chars')or[0,0])[0])
 following=[e for e in entries if e['lang']==lang and e['position']>=position]
 if following:return min(following,key=lambda e:e['position'])
 return max((e for e in entries if e['lang']==lang),key=lambda e:e['position'])
def dedup_append(seq,entry):
 if not any(x.get('text')==entry['text']and x.get('facs')==entry['facs']and x.get('witnesses')==entry['witnesses']for x in seq):seq.append(entry)
for item in plan['paratext']:
 kind=item['kind'];bid=item['block'];block=blocks[bid];content_language=block.get('language','he');lang='he'if block['scan']%2==0 else'en'
 if kind in {'English_Hebrew_linkage_cue_metadata','abbreviated_recitation_cue'}:continue # evidence only, not translated prayer words
 if bid=='s206-b11' and kind=='speaker':
  ledger.append({'source':{'block':bid,'chars':item['chars']},'language':lang,'raw':block['text'],'rendered_as':'gated midpoint congregation label at s206-b12'})
  continue
 if bid=='s228-b10'and kind=='printed_role_in_layout_metadata':continue # midpoint K is gated at its actual source-word boundary
 ref=item.get('chars');text=block['text'][slice(*ref)]if ref else item.get('text',item.get('printed_text',''))
 if not isinstance(text,str)or not text.strip():continue
 # Spoken invocations have already become their own source frame modules.
 if kind=='invocation':continue
 if kind=='documentary_marker'and bid=='s250-b12':
  editorial_notes.append({'file':PROJECTS['he']+'/adabberah_tachanunim.xml','id':'selichot_asterisk_s250','before':'רִטְפּוּשִׁי','text':'The source prints a superscript asterisk after רטפושי. No corresponding note was found on scans 248–255.','resp':'urn:x-opensiddur:contributor:opensiddur.org/codex'})
  ledger.append({'source':{'block':bid,'chars':ref},'language':lang,'raw':text,'rendered_as':'anchored documentary asterisk note'})
  continue
 caption=kind in {'acrostic_caption','genre_caption','poem_attribution'}or(kind=='rubric'and bool(re.match(r'^(?:פזמון|ע״[ספ]|חתום|עקידה\.|שנייה\.|שניה\.|שלישיה\.)',text)))
 if caption:item={**item,'_physical_caption':True}
 e=owner(item,lang);part=parts[e['target']];caller=items[e['target']]
 if kind in {'speaker','printed_role_in_layout_metadata'}:
  label=text.strip();prefix=label.split()[0];role=item.get('semantic_role')or {'ח׳':'reader','חזן':'reader','קהל':'congregation','ק׳':'congregation','קו״ח':'reader_and_congregation','חו״ק':'reader_and_congregation'}.get(prefix)
  instruction=note(label,lang,block['scan'],'description')
  if role:
   role={'both':'reader_and_congregation'}.get(role,role);instruction['corresp']='urn:x-opensiddur:instruction:role/'+role
  expansion={'ח׳':'חזן','ק׳':'קהל','קו״ח':'קהל וחזן','חו״ק':'חזן וקהל'}.get(prefix)
  if expansion:instruction['abbreviations']=[{'abbr':prefix,'expan':expansion}]
  if len(label.split())>1:
   part['instructions']=[x for x in part.get('instructions',[])if not(x.get('text')==prefix and x.get('facs')==instruction['facs'])]
  dedup_append(part.setdefault('instructions',[]),instruction)
 elif caption:
  instruction=note(text,lang,block['scan'],'commentary');instruction['language']=content_language
  dedup_append(caller.setdefault('instructions',[]),instruction)
  annotations.append({'file':PROJECTS[lang]+'/selichot_opening_service.xml','id':'selichot_caption_'+bid.replace('-','_'),'language':content_language,'facs':instruction['facs'],'text':text})
 elif bid=='s206-b41':
  instruction=note(text,lang,block['scan'],'commentary');instruction['language']='de-Hebr'
  instruction['language_spans']=[{'text':title,'language':'he'}for title in ['אָנָּא הַשֵׁם','אָנָּא הוֹאֵל','אָדוֹן דִּין','אֱמוּנִים בְּנֵי מַאֲמִינִים']]
  dedup_append(caller.setdefault('instructions',[]),instruction)
  annotations.append({'file':PROJECTS[lang]+'/selichot_opening_service.xml','id':'selichot_custom_'+bid.replace('-','_'),'language':'de-Hebr','facs':instruction['facs'],'text':text})
 else:
  instruction=note(text,lang,block['scan'],'explanation'if kind in {'rubric','acrostic_caption','genre_caption','poem_attribution'}else'instruction')
  instruction['language']=content_language
  if content_language=='en':
   foreign_spans=[{'text':term,'language':'he'}for term in ['ברית מילה','רחם']if term in text]
   if foreign_spans:instruction['language_spans']=foreign_spans
  if bid=='s206-b41':instruction['language']='de-Hebr'
  if bid=='s206-b41':instruction['language_spans']=[{'text':title,'language':'he'}for title in ['אָנָּא הַשֵׁם','אָנָּא הוֹאֵל','אָדוֹן דִּין','אֱמוּנִים בְּנֵי מַאֲמִינִים']]
  governing=caller.get('conditions')or row_conditions.get(e['target'])
  condition_label=kind in {'regional_instruction','condition_rubric'}or(kind=='rubric'and('שבת'in ''.join(c for c in unicodedata.normalize('NFD',text)if not unicodedata.combining(c)) or text.strip()=='On Sabbath.'))
  if governing and condition_label:
   instruction['type']='instruction'
   dedup_append(caller.setdefault('_condition_labels_before_target',{}).setdefault(e['target'],[]),instruction)
  else:dedup_append(part.setdefault('instructions',[]),instruction)
 if ref:ledger.append({'source':{'block':bid,'chars':ref},'language':lang,'raw':text,'rendered_as':kind,'target':e['target']})
# Link abbreviated documentary instructions to the actual edition source units.
worktargets={item['source_work_id']:units[item['key']].get('publication_context',units[item['key']]['urn'])for item in recipe['order']}
for rawcue in plan['repeat_cues']:
 cue={**rawcue.get('source',{}),**rawcue}
 bid=cue['block'];block=blocks[bid];lang='he'if block['scan']%2==0 else'en';a,z=cue['chars'];text=block['text'][a:z];position=(block['scan'],blockorder[bid],a);prior=[e for e in entries if e['lang']==lang and e['position']<position];assert prior,'Repeat cue needs preceding source words';e=max(prior,key=lambda e:e['position']);instruction=note(text,lang,block['scan'])
 target=cue.get('target');target=target if isinstance(target,str)else None
 if target in worktargets:instruction['reference']=worktargets[target]
 elif target and target.startswith('urn:'):instruction['reference']=target
 elif target and target.split('/')[0]in worktargets:instruction['reference']=worktargets[target.split('/')[0]]
 unpointed=''.join(c for c in unicodedata.normalize('NFD',text)if not unicodedata.combining(c)).strip('(. ')
 if unpointed.startswith('אל מלך'):instruction['reference']=ROOT+'/shacharit/selichot_opening/reprises/el_melekh_cycle'
 elif unpointed.startswith(('ליי','ליהוה')):instruction['reference']=ROOT+'/shacharit/selichot_opening/reprises/layy_hayeshuah'
 elif unpointed.startswith('שרי'):instruction['reference']=ROOT+'/shacharit/selichot_opening/reprises/sarei_refrain'
 elif unpointed.startswith('שפט'):instruction['reference']=ROOT+'/shacharit/selichot_opening/reprises/shofet_refrain'
 if bid=='s246-b13':
  following=min((x for x in entries if x['lang']==lang and x['position']>position),key=lambda x:x['position'])
  dedup_append(items[following['target']].setdefault('instructions',[]),instruction)
 else:dedup_append(spans[e['target']].setdefault('instructions_after',[]),instruction)
 ledger.append({'source':{'block':bid,'chars':[a,z]},'language':lang,'raw':text,'rendered_as':'documentary repeat cue','target':e['target']})
# A single source module may serve several contiguous aligned witness runs.
# Keep absent English absent and retain every source part in order.
order=[]
for item in recipe['order']:
 work=workbyid[item['source_work_id']];localtargets={m['source_row']['id']:m['part']for m in meta if m['module']==item['key']};rmap={localtargets[r['id']]:r for r in work['rows']};runs=[]
 for span in item['ranges']:
  # Semantic stanza groups remain in the source module. Performance rows can
  # independently carry a local rite/translation condition at their place.
  for part in span['parts']:
   row=rmap[part['target']];witnesses=sorted(part['witnesses']);conditions=row.get('conditions',item.get('conditions',[]));key=(tuple(witnesses),json.dumps(conditions,sort_keys=True))
   if work.get('interleave_by_source_stanza'):key=key+(part['target'],)
   newspan={'target':part['target'],'parts':[part],'witnesses':witnesses,'alignment_corresp':ROOT+'/selichot_alignment/'+item['key']+'/performance_'+str(len(order)+sum(len(x['ranges'])for x in runs)+1)}
   if span.get('instructions_after')and part is span['parts'][-1]:newspan['instructions_after']=deepcopy(span['instructions_after'])
   if not runs or runs[-1]['_key']!=key or item.get('_condition_labels_before_target',{}).get(part['target']):
    run=deepcopy({k:v for k,v in item.items()if k not in {'ranges','conditions','condition_labels','_condition_labels_before_target'}});run.update(ranges=[],witnesses=witnesses,_key=key)
    if runs:run.pop('instructions',None) # one physical caption belongs only to the first run
    if conditions:run['conditions']=deepcopy(conditions)
    if not runs and item.get('condition_labels'):run['condition_labels']=deepcopy(item['condition_labels'])
    labels=item.get('_condition_labels_before_target',{}).get(part['target'])
    if labels:run['condition_labels']=deepcopy(labels)
    if work.get('interleave_by_source_stanza'):
     run['_source_sort']=list(min((blocks[ref['block']]['scan'],blockorder[ref['block']],ref['chars'][0])for ref in row.get('he',row.get('en',[]))))
    runs.append(run)
   runs[-1]['ranges'].append(newspan)
 for i,run in enumerate(runs):
  last=run['ranges'][-1]
  reprises=[x for x in last.get('instructions_after',[])if x.get('reference','').startswith(ROOT+'/shacharit/selichot_opening/reprises/')]
  if reprises:
   run.setdefault('instructions_after',[]).extend(reprises)
   last['instructions_after']=[x for x in last['instructions_after']if x not in reprises]
  run.pop('_key');run['source_sort']=run.pop('_source_sort',list(item['source_sort'])+[i]);order.append(run)
order.sort(key=lambda item:item['source_sort'])
# One bilingual heading, bounded before both languages' first source words.
order[0]['heading']=deepcopy(recipe['title']);order[0]['heading_alignment_corresp']=ROOT+'/shacharit/selichot_opening/section/heading'
order[0]['heading_resp']='urn:x-opensiddur:contributor:opensiddur.org/codex'
for item in order:item['group']=ROOT+'/shacharit/selichot_opening/section'
recipe['order']=order
recipe['source_annotations']=annotations
recipe['editorial_notes']=editorial_notes
recipe['continuous_quotations']=[{'file':project+'/'+stem+'.xml','source':'urn:x-opensiddur:text:bible:isaiah/'+verse}for project in PROJECTS.values()for stem,verse in [('scriptural_petitions_ordinary','1/18'),('scriptural_petitions_frankfurt','43/25')]]
cycle_base=ROOT+'/shacharit/selichot_opening/reprises/'
section=ROOT+'/shacharit/selichot_opening/section'
recipe['documentary_cycles']=[{'corresp':cycle_base+'el_melekh_cycle','section':section,'keys':['el_melekh_yoshev','vayaavor_printing_212','selach_lanu_printing_212','ki_attah_tov_printing_212']},{'corresp':cycle_base+'layy_hayeshuah','section':section,'keys':[workbyid['layy_hayeshuah']['stem']]}]
for workid,alias in [('sarei_qodesh_hayyom','sarei_refrain'),('shofet_kol_haaretz','shofet_refrain')]:
 key=workbyid[workid]['stem'];first=next(item for item in order if item['key']==key)
 recipe['documentary_cycles'].append({'corresp':cycle_base+alias,'section':section,'keys':[key],'parts':[part['target']for part in first['ranges'][0]['parts']]})
# Coverage checks count the immutable raw characters, separately from their
# liturgical/paratext rendering. Whitespace is layout, not an owned source word.
owners=defaultdict(Counter)
for entry in ledger:
 ref=entry['source'];a,z=ref['chars']
 for i in range(a,z):
  if not blocks[ref['block']]['text'][i].isspace():owners[ref['block']][i]+=1
coverage=[]
for bid,block in blocks.items():
 missing=[i for i,c in enumerate(block['text'])if not c.isspace()and owners[bid][i]==0];duplicate=[i for i,c in enumerate(block['text'])if not c.isspace()and owners[bid][i]>1]
 if missing or duplicate:coverage.append({'block':bid,'missing_chars':missing,'duplicate_chars':duplicate,'text':block['text']})
(B/'source_coverage_pending.json').write_text(json.dumps({'status':'pass'if not coverage else'pending','problems':coverage},ensure_ascii=False,indent=2)+'\n')
(B/'source_derivation_ledger.json').write_text(json.dumps({'status':'draft','entries':ledger},ensure_ascii=False,indent=2)+'\n')
(B/'recipe_draft.json').write_text(json.dumps(recipe,ensure_ascii=False,indent=2)+'\n')
print('draft',len(units),'units',len(order),'service runs','coverage problems',len(coverage))
