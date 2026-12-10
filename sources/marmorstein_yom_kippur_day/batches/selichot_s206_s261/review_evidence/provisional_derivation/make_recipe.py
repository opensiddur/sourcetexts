"""Source-span-driven draft for the opening Shacharit Selichot installment.

Inputs remain provisional until source and independent encoding review approve.
"""
from pathlib import Path
from collections import defaultdict
from copy import deepcopy
import json,re,hashlib,unicodedata
B=Path(__file__).parent
ROOT='urn:x-opensiddur:text:siddur:yom_kippur/daytime'
PROJECTS={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'}
SOURCE=json.loads((B/('source_pages_resolved.json' if (B/'source_pages_resolved.json').exists() else 'working_source_pages.json')).read_text(encoding='utf-8'))
BLOCK={x['id']:dict(x,scan=p['scan'],printed_page=p['printed_page'])for p in SOURCE['pages']for x in p['blocks']}
PLANS=[json.loads((B/'working_encoding_plan.json').read_text(encoding='utf-8'))]
QUOTES=[];UNITS={};ORDER=[];ROW_META=[];LEDGER=[];DECISIONS=[]
ROLE={'reader':'reader','congregation':'congregation','both':'reader_and_congregation'}
ROLE_EXP={'ח׳':'חזן','ק׳':'קהל','קו״ח':'קהל וחזן','חו״ק':'חזן וקהל','קו׳':'קהל וחזן','חזן':'חזן','קהל':'קהל'}
ROLE_RE=re.compile(r'^(קהל וחזן|חו״ק|קו״ח|קו׳|ח׳|ק׳|חזן|קהל)(?:\s+|$)')
# Reuse the already-reviewed span authoring functions only. Never execute the
# earlier installment's hardcoded source plans or mutate its evidence.
legacy=Path('/tmp/yk-day/repetition_s102_s151/make_recipe.py').read_text(encoding='utf-8')
helpers=legacy[legacy.index('def unpointed'):legacy.index("\nP='urn:x-opensiddur:text:poem:'")]
helpers=helpers.replace('/repetition_occurrences/','/selichot_occurrences/').replace('/repetition_alignment/','/selichot_alignment/').replace("ROOT+'/shacharit/repetition'","ROOT+'/shacharit/selichot_opening'")
exec(helpers)
original_row_role=row_role
def row_role(row):return row['role']if row.get('role')=='reader_then_congregation'else original_row_role(row)
ROLE['reader_then_congregation']='reader_then_congregation'
def role_instruction(label,scan,role):
 semantic={'ח׳':'reader','ק׳':'congregation','קו״ח':'reader_and_congregation','חו״ק':'reader_and_congregation','קו׳':'reader_and_congregation','חזן':'reader','קהל':'congregation'}.get(label.split()[0],ROLE.get(role or'reader','reader'))
 d={'text':label,'witnesses':['he'],'language':'he','type':'description','corresp':'urn:x-opensiddur:instruction:role/'+semantic,'facs':facs(scan)}
 if label in ROLE_EXP and label not in ['חזן','קהל']:d['abbreviations']=[{'abbr':label,'expan':ROLE_EXP[label]}]
 return d
# Quotations use the shared logical row identity in both languages, with each
# physical continuation explicitly bounded in its source fragment.
QUOTATIONS=[]
for plan in PLANS:
 for q in plan.get('scriptural_overlays',[]):QUOTATIONS.append(q)
base_fragments=fragments_from_span
ROW_ID={};PIECES=defaultdict(int)
def fragments_from_span(ref,lang,uid,rowrole):
 global QUOTES
 saved=QUOTES;QUOTES=[]
 try:f,labels,variants,cues=base_fragments(ref,lang,uid,rowrole)
 finally:QUOTES=saved
 a,z=ref['chars'];block=BLOCK[ref['block']];quotes=[]
 # The unresolved source siglum still introduces an apparatus reading. It is
 # never recited as prayer words while its exact letters await human review.
 if ref['block']=='s260-b1':
  for match in list(re.finditer(r'\((כ״[אח])\s+([^()]*)\)',f['text'])):
   before=f['text'][:match.start()].rstrip()
   variants.append({'printed':match.group(),'text':match[1]+' '+match[2],'lemma':before.split()[-1],'scan':block['scan']})
   f['text']=f['text'].replace(match.group(),' ',1)
  f['text']=re.sub(r'  +',' ',f['text']).strip()
  LEDGER[-1]['rendered']=f['text']

 for qi,q in enumerate(QUOTATIONS,1):
  for spec in q.get(lang,[]):
   if spec['block']!=ref['block']:continue
   qa,qz=spec['chars'];lo=max(a,qa);hi=min(z,qz)
   if lo>=hi:continue
   quoted=block['text'][lo:hi].strip()
   if quoted not in f['text']:raise ValueError('Quotation changed during source separation: '+ref['block'])
   source=q['source'];chapter=source.rsplit('/',1)[0];key=ROW_ID[(lang,ref['block'],tuple(ref['chars']))];piece=(uid,qi,key,lang);PIECES[piece]+=1
   context=ROOT+'/selichot_occurrences/'+uid+'/quotation_'+str(qi)+'/row_'+key+'/piece_'+str(PIECES[piece])
   full=q.get('full_canonical_verse') or lang in q.get('full_canonical_verse_languages',[])
   quotes.append({'text':quoted,'source_reference':source,'chapter_corresp':context+'/chapter','source_reference_corresp':source if full else context+'/verse','inline_scope':True,'source_quote_index':qi,'_source_chars':[lo,hi]})
 if quotes:
  merged=[]
  for q in sorted(quotes,key=lambda x:(x['_source_chars'][0],-x['_source_chars'][1])):
   if merged and q['_source_chars'][0]<merged[-1]['_source_chars'][1]:
    previous=merged[-1]
    if q['source_reference']!=previous['source_reference']:raise ValueError('Overlapping different Bible references '+ref['block'])
    previous['_source_chars'][1]=max(previous['_source_chars'][1],q['_source_chars'][1])
    previous['text']=block['text'][slice(*previous['_source_chars'])].strip()
   else:merged.append(q)
  for q in merged:q.pop('_source_chars')
  f['quotations']=merged
 return f,labels,variants,cues

def build():
 for plan in PLANS:
  for work in plan['works']:
   rows=work['rows'];stem=work['stem'];urn=work.get('canonical_identity')or work.get('canonical_identity_or_candidate')
   if not isinstance(urn,str)or not urn.startswith('urn:x-opensiddur:text:'):raise ValueError('Unsettled canonical identity '+stem)
   for i,row in enumerate(rows):
    for lang in ['he','en']:
     for ref in row.get(lang,[]):ROW_ID[(lang,ref['block'],tuple(ref['chars']))]=str(i+1)
   unit,item=add_rows(stem,urn,rows,title=work['title'],poetry=work.get('poetry',True),canonical_parts=work.get('canonical_parts',False))
   unit['map_root']=work.get('map_root',True)
   if work.get('publication_context'):unit['publication_context']=work['publication_context']
   item['source_work_id']=work['id']
   item['source_sort']=work['source_sort']
   if work.get('declarations'):item['declarations']=deepcopy(work['declarations'])
   if work.get('performance_labels'):
    first=item['ranges'][0]['parts'][0]
    first['instructions']=[x for x in first.get('instructions',[])if x.get('text')!='ק׳']
   row_conditions={m['part']:m['source_row'].get('conditions')for m in ROW_META if m['module']==stem and m['source_row'].get('conditions')}
   for language,segments in unit['languages'].items():
    for segment in segments:
     if segment.get('corresp')in row_conditions:segment['conditions']=deepcopy(row_conditions[segment['corresp']])
   item['align_parts']=True
   if work.get('conditions'):item['conditions']=deepcopy(work['conditions'])
   if work.get('condition_labels'):item['condition_labels']=deepcopy(work['condition_labels'])
   DECISIONS.append({'work':stem,'identity':urn,'source_plan':plan.get('scope'),'provisional':True})
 recipe={'status':'draft_pending_review','title':{'he':'סליחות לשחרית של יום כפור','en':'Selichot for the Morning Service of the Day of Atonement'},'units':list(UNITS.values()),'order':ORDER,'corrections':[]}
 recipe['source_phrase_spans']=[{**spec,'file':PROJECTS[spec['language']]+'/'+work['stem']+'.xml'}for plan in PLANS for work in plan['works']for spec in work.get('phrase_correspondences',[])]
 recipe['source_performance_labels']=[{**spec,'file':PROJECTS[spec['language']]+'/'+work['stem']+'.xml'}for plan in PLANS for work in plan['works']for spec in work.get('performance_labels',[])]
 (B/'recipe_draft.json').write_text(json.dumps(recipe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (B/'source_derivation_ledger.json').write_text(json.dumps({'status':'draft','entries':LEDGER},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (B/'encoding_rows.json').write_text(json.dumps(ROW_META,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (B/'encoding_decisions.json').write_text(json.dumps(DECISIONS,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':build()
