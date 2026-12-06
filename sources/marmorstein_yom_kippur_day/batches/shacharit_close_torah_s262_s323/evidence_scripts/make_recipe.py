"""Build a provisional coordinate-bound recipe, never an acceptance record."""
from pathlib import Path
from collections import defaultdict
from copy import deepcopy
import json,re,hashlib,unicodedata
from lxml import etree
B=Path(__file__).parent
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project')
ROOT='urn:x-opensiddur:text:siddur:yom_kippur/daytime'
CONTEXT=ROOT+'/shacharit/close_and_torah'
PROJECTS={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'}
SOURCE=json.loads((B/'source_pages_resolved.json').read_text(encoding='utf-8'))
BLOCK={x['id']:dict(x,scan=p['scan'],printed_page=p['printed_page'])for p in SOURCE['pages']for x in p['blocks']}
PLAN=json.loads((B/'work_plan_draft.json').read_text(encoding='utf-8'))
WRAPS=json.loads((B/'english_line_wrap_decisions.json').read_text(encoding='utf-8'))['decisions']
ROLE={'reader':'reader','congregation':'congregation','both':'reader_and_congregation','kohanim':'kohanim','reader_then_congregation':'reader_then_congregation'}
ROLE_EXP={'ח׳':'חזן','ק׳':'קהל','קו״ח':'קהל וחזן','חו״ק':'חזן וקהל','קו׳':'קהל וחזן','חזן':'חזן','קהל':'קהל'}
ROLE_RE=re.compile(r'^(קהל וחזן|חו״ק|קו״ח|קו׳|ח׳|ק׳|חזן|קהל)(?:\s+|$)')
UNITS={};ORDER=[];ROW_META=[];LEDGER=[];QUOTES=[]
def unpointed(t):return ''.join(c for c in unicodedata.normalize('NFD',t) if not unicodedata.combining(c))
def facs(n):return f'https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n{n-1}.jpg'
def spans(row,lang,back=False):
 result=[]
 for v in row.get(lang,[]):
  if back:
   block,start,end=v; words=list(re.finditer(r'\S+',BLOCK[block]['text']));a=words[start].start();z=words[end-1].end()
  else:block=v['block'];a,z=v['chars']
  result.append({'block':block,'chars':[a,z]})
 return result

def row_role(row):
 s=row.get('role','')
 if 'both' in s or 'reader and congregation' in s or 'joint' in s:return 'both'
 if 'congregation' in s:return 'congregation'
 if 'reader' in s:return 'reader'
 return None

def role_instruction(label,scan,role):
 d={'text':label,'witnesses':['he'],'language':'he','type':'description','corresp':'urn:x-opensiddur:instruction:role/'+ROLE.get(role or 'reader','reader'),'facs':facs(scan)}
 if label in ROLE_EXP and label not in ['חזן','קהל']:d['abbreviations']=[{'abbr':label,'expan':ROLE_EXP[label]}]
 return d

def unit(stem,urn,title=None,map_root=True,context=None):
 if stem not in UNITS:
  UNITS[stem]={'stem':stem,'urn':urn,'title':title or {'he':stem.replace('_',' '),'en':stem.replace('_',' ')},'languages':{},'reference_groups':{},'poetry':{'he':True},'citations':{},'source_notes':{}}
  if not map_root:UNITS[stem]['map_root']=False
  if context:UNITS[stem]['publication_context']=context
 return UNITS[stem]

def fragments_from_span(ref,lang,uid,rowrole):
 block=BLOCK[ref['block']];a,z=ref['chars'];raw=block['text'][a:z];text=raw
 labels=[];cues=[];variants=[];optional=[]
 # Actual printed roles are moved to the place. Metadata-only role changes retain ana.
 while (m:=ROLE_RE.match(text)):
  label=m.group(1);labels.append(role_instruction(label,block['scan'],rowrole));text=text[m.end():]
 if lang=='en' and text.startswith('(Congregation) '):
  labels.append({'text':'(Congregation)','witnesses':['en'],'language':'en','type':'description','corresp':'urn:x-opensiddur:instruction:role/congregation','facs':facs(block['scan'])});text=text[len('(Congregation) '):]
 if lang=='he' and a==0 and not labels:
  printed=block.get('speaker_if_printed') or ''
  m=re.match(r'(חו״ק|קו״ח|קו׳|ח׳|ק׳|חזן|קהל)(?:\b|;|$)',printed)
  if m:labels.append(role_instruction(m.group(1),block['scan'],rowrole))
 for m in list(re.finditer(r'\(נ״א\s+([^()]*)\)',text)):
  variants.append({'printed':m.group(),'text':'נ״א '+m.group(1),'lemma':text[:m.start()].rstrip().split()[-1] if text[:m.start()].strip() else None,'scan':block['scan']})
 for v in variants:text=text.replace(v['printed'],'',1)
 for m in list(re.finditer(r'\((אנא\s+(סלח|רחום)\.)\)',text)):
  cues.append({'text':m.group(),'target':'urn:x-opensiddur:text:prayer:anna_'+('selach_na' if m.group(2)=='סלח' else 'rachum_kapper'),'witnesses':['he'],'language':'he','type':'instruction','reference':'urn:x-opensiddur:text:prayer:anna_'+('selach_na' if m.group(2)=='סלח' else 'rachum_kapper'),'facs':facs(block['scan'])})
  text=text.replace(m.group(),'',1)
 if '(אך חנון)' in text:
  cues.append({'text':'(אך חנון)','target':ROOT+'/close_torah_occurrences/akh_atim_bechin/stanza_introduction','reference':ROOT+'/close_torah_occurrences/akh_atim_bechin/stanza_introduction','witnesses':['he'],'language':'he','type':'instruction','facs':facs(block['scan'])})
  text=text.replace('(אך חנון)','')
 # Optional additions have independently reviewed extent; English glosses stay literal.
 optmap={('s102-b3','he'):'מָלֵא רַחֲמִים',('s103-b2','en'):'full of compassion',('s120_b24','he'):'וּבְכֵן',('s148_9','he'):'בְּנֵי'}
 if (ref['block'],lang) in optmap:
  opt=optmap[(ref['block'],lang)]; printed='('+opt+')'
  if printed in text:
   suffix={'s102-b3':'misod_full_of_compassion','s103-b2':'misod_full_of_compassion','s120_b24':'akh_atim_connector','s148_9':'ein_mispar_bnei'}[ref['block']]
   optional.append({'printed':printed,'text':opt,'condition':'urn:x-opensiddur:condition:siddur:yom_kippur/daytime/repetition_optional/'+suffix})
 text=re.sub(r'  +',' ',text).strip()
 fragment={'scan':'s'+str(block['scan']),'printed_page':str(block['printed_page']),'page_start':True,'text':text,'source_span':{'block':ref['block'],'chars':[a,z]}}
 if optional:fragment['optional_spans']=optional
 quotations=[]
 for qi,q in enumerate(QUOTES):
  spec=q.get(lang)
  if spec and spec['block']==ref['block'] and max(a,spec['chars'][0]) < min(z,spec['chars'][1]):
   source=q['source'];base='/'.join(source.split('/')[:3])
   if ':bible:' not in base:raise ValueError(source)
   prefix=ROOT+'/close_torah_occurrences/'+uid+'/quote_'+str(qi+1)
   quoted=block['text'][max(a,spec['chars'][0]):min(z,spec['chars'][1])].strip()
   if quoted not in text:raise ValueError('Quotation piece lost during source separation '+ref['block'])
   canonical=q.get('canonical_provider_action','').startswith('one canonical verse')
   quotations.append({'text':quoted,'source_reference':base,'chapter_corresp':prefix+'/chapter','source_reference_corresp':base if canonical else prefix+'/verse','inline_scope':True,'source_quote_index':qi+1})
 if quotations:
  if optional:raise ValueError('Optional/quotation overlap needs explicit split '+ref['block'])
  fragment['quotations']=quotations
 LEDGER.append({'source':ref,'language':lang,'raw':raw,'rendered':text,'roles':labels,'variant_notes':variants,'repeat_cues':cues,'optional_spans':optional,'module':uid})
 return fragment,labels,variants,cues

def add_rows(stem,urn,rows,title=None,back=False,canonical_parts=False,part_base=None,poetry=True,existing=None,group_for=None):
 u=unit(stem,urn,title,map_root=part_base is None,context=ROOT+'/close_torah_occurrences/'+stem if part_base else None)
 if not poetry:u['poetry']={}
 item={'key':stem,'ranges':[],'poetry_wrapper':['he'],'group':CONTEXT}
 if not poetry:item['poetry_wrapper']=[];item['prose_range']=True
 grouped={}; n=0
 for rindex,row in enumerate(rows):
  role=row_role(row)
  if group_for:gid=group_for(rindex,row)
  elif canonical_parts or part_base:gid=row.get('part') or str(rindex+1)
  elif row.get('stanza') is not None:gid=str(row['stanza'])
  else:gid='introduction' if 'prelude' in row.get('section','') else str(rindex+1)
  if gid not in grouped:
   n+=1
   groupcorresp=part_base+'/'+gid if part_base else urn+'/'+gid if canonical_parts else ROOT+'/close_torah_occurrences/'+stem+'/stanza_'+gid
   aligned=ROOT+'/close_torah_alignment/'+stem+'/'+gid
   span={'target':'','parts':[],'witnesses':[],'alignment_corresp':aligned};item['ranges'].append(span);grouped[gid]={'corresp':groupcorresp,'span':span,'members':defaultdict(list),'count':0}
  g=grouped[gid];g['count']+=1
  pid=ROOT+'/close_torah_occurrences/'+stem+'/'+gid+'/part_'+str(g['count'])
  part={'target':pid}
  if role:part['role']='urn:x-opensiddur:instruction:role/'+ROLE[role]
  witnesses=[];labels=[];after=[]
  for lang in ['he','en']:
   refs=spans(row,lang,back)
   if not refs:continue
   fragments=[]
   for ref in refs:
    fragment,ls,vs,cs=fragments_from_span(ref,lang,stem,role)
    labels+=ls;after+=cs
    if fragment['text']:fragments.append(fragment)
    for v in vs:
     cite={'scan':'s'+str(v['scan']),'text':v['text'],'note_type':'explanation','text_type':'variant','target':pid}
     if v['lemma']:cite['anchor_after']=v['lemma']
     u['citations'].setdefault(lang,[]).append(cite)
   if not fragments:continue
   witnesses.append(lang);u['languages'].setdefault(lang,[]).append({'paragraph':n,'corresp':pid,'reference_unit':'prayer-part','source':g['corresp'] if canonical_parts or part_base else urn,'source_type':'prayer','fragments':fragments})
   g['members'][lang].append(pid)
  if not witnesses:continue
  part['witnesses']=witnesses
  if labels:part['instructions']=labels
  g['span']['parts'].append(part)
  g['span']['witnesses']=sorted(set(g['span']['witnesses'])|set(witnesses))
  if not g['span']['target']:g['span']['target']=pid
  if after:g['span'].setdefault('instructions_after',[]).extend(after)
  ROW_META.append({'module':stem,'part':pid,'source_row':row,'back':back,'stanza':g['corresp']})
 for gid,g in grouped.items():
  for lang,members in g['members'].items():u['reference_groups'].setdefault(lang,[]).append({'corresp':g['corresp'],'members':members})
 # Grouped rows must emit at least one word in both languages; pure source notes sit outside.
 ORDER.append(item)
 return u,item

# Current edition providers, including non-prayer namespaces, are authoritative.
owners={lang:defaultdict(list)for lang in PROJECTS}
for lang,project in PROJECTS.items():
 for file in (P/project).glob('*.xml'):
  for node in etree.parse(str(file)).getroot().iter():
   for urn in node.get('corresp','').split():owners[lang][urn].append(str(file))
CLAIMS=[]
def claim(lang,urn,file,complete=True):
 permitted=complete and not owners[lang].get(urn)
 CLAIMS.append({'language':lang,'identity':urn,'file':file,'complete':complete,'action':'canonical_provider'if permitted else'bounded_source_attribution','prior':owners[lang].get(urn,[])})
 if permitted:owners[lang][urn].append(file)
 return permitted

def fs(conditions):
 return [{'type':typ,'features':{key:value}}for typ,key,value in conditions]

def inst(bid,**extra):
 b=BLOCK[bid]
 return {'text':b['text'],'witnesses':['en'if b['scan']%2 else'he'],'language':b.get('language','he'),'facs':facs(b['scan']),**extra}

def sortref(ref):
 bid=ref['block'];b=BLOCK[bid];return (b['scan'],list(x['id']for p in SOURCE['pages']if p['scan']==b['scan']for x in p['blocks']).index(bid),ref['chars'][0])

basefrag=fragments_from_span
QUOTATIONS=[]
booknames={'Hosea':'hosea','Ezekiel':'ezekiel','Ecclesiastes':'ecclesiastes','Job':'job','Genesis':'genesis','Nehemiah':'nehemiah','Isaiah':'isaiah','Psalms':'psalms','Psalm':'psalms','Micah':'micah','Jeremiah':'jeremiah','Daniel':'daniel','Proverbs':'proverbs','Lamentations':'lamentations','Exodus':'exodus','Numbers':'numbers','Deuteronomy':'deuteronomy','Leviticus':'leviticus','1 Chronicles':'chronicles_1','2 Chronicles':'chronicles_2','1 Samuel':'samuel_1','2 Samuel':'samuel_2','1 Kings':'kings_1','2 Kings':'kings_2'}
def biburn(s):
 if s.startswith('urn:'):return s
 m=re.fullmatch(r'(.+?) (\d+):(\d+)',s)
 if not m:return None
 return 'urn:x-opensiddur:text:bible:'+booknames[m[1]]+'/'+m[2]+'/'+m[3]
for q in json.loads((B/'encoding_plan_review_262_281.json').read_text(encoding='utf-8'))['biblical_coordinate_overlays']:
 target=biburn(q['reference'])
 if target:QUOTATIONS.append({'source':target,**{lang:[q[lang]]for lang in ['he','en']if q.get(lang)}})

def flow_text(text,ref,lang):
 if lang!='en':return text
 for d in WRAPS:
  if d['block']!=ref['block']:continue
  a,z=d['span_codepoints'];lo,hi=ref['chars']
  if lo<=a and z<=hi:
   if d['printed'] not in text:continue
   text=text.replace(d['printed'],d['flow_text'],1)
 return text

def fragments_from_span(ref,lang,uid,rowrole):
 saved=BLOCK[ref['block']].get('speaker_if_printed')
 if ref['block']not in VISIBLE_ROLE_BLOCKS:BLOCK[ref['block']]['speaker_if_printed']=None
 try:f,labels,variants,cues=basefrag(ref,lang,uid,rowrole)
 finally:BLOCK[ref['block']]['speaker_if_printed']=saved
 f['text']=flow_text(f['text'],ref,lang)
 # The source apparatus stars are not part of the prayer words.
 if ref['block']in['s308-b1','s312-b1','s314-b1']:f['text']=f['text'].replace('*)','').replace('*','')
 # Standalone short formula retains the source abbreviation.
 if uid=='repetition_oseh_hashalom_early' and lang=='he':f['abbreviations']=[{'abbr':'בא״י','expan':'ברוך אתה יי'}]
 LEDGER[-1]['rendered']=f['text']
 return f,labels,variants,cues

# Intrinsic parentheses require their own reviewed functions, not a blanket rule.
PARENS=json.loads((B/'encoding_plan_review_282_303.json').read_text(encoding='utf-8'))['issues'][-3].get('parentheses',{})
if not PARENS:
 PARENS=next(x['parentheses']for x in json.loads((B/'encoding_plan_review_282_303.json').read_text(encoding='utf-8'))['issues']if'parentheses'in x)
INTRINSIC=[]
for bid in ['s282-b2','s283-b2','s316-b1','s317-b1']:
 text=BLOCK[bid]['text']
 for i,m in enumerate(re.finditer(r'\([^()]+\)',text)):
  if bid in PARENS:
   matches=[x for x in PARENS[bid]if x['chars']==[m.start(),m.end()]]
   assert len(matches)==1,(bid,m.group())
  is_shabbat=not (bid in ['s282-b2','s283-b2']and i==1)
  INTRINSIC.append({'block':bid,'chars':[m.start(),m.end()],'printed':m.group(),'kind':'shabbat'if is_shabbat else'optional','condition':ROOT.replace(':text:',':condition:')+'/shacharit/closing_optional/and_sins'if not is_shabbat else None})
for bid in ['s288-b12','s300-b5','s301-b4']:
 for i,m in enumerate(re.finditer(r'\([^()]+\)',BLOCK[bid]['text'])):
  INTRINSIC.append({'block':bid,'chars':[m.start(),m.end()],'printed':m.group(),'kind':'optional','condition':ROOT.replace(':text:',':condition:')+'/shacharit/closing_optional/'+('family_'+str(i+1)if bid=='s288-b12'else'venora')})

VISIBLE_ROLE_BLOCKS=set()
for name in ['paratext_plan_262_281.json','paratext_plan_282_303.json','paratext_plan_304_323.json']:
 for x in json.loads((B/name).read_text(encoding='utf-8'))['locations']:
  if x['kind']=='speaker':VISIBLE_ROLE_BLOCKS.add(x['source']['block'])
PREPLAN=json.loads((B/'paratext_plan_262_281.json').read_text(encoding='utf-8'))
FRONT_REVIEW=json.loads((B/'encoding_plan_review_262_281.json').read_text(encoding='utf-8'))
for work in PLAN['works']:
 if work['stem'] in ['confession_levaddekha','confession_shimkha']:work['rows'][0]['role']='both'
 if work['stem']=='confession_shimkha':work['canonical']=None;work['bounded_source']='urn:x-opensiddur:text:siddur:yom_kippur/eve/maariv/confession/shimkha/overlook_transgression'
 if work['stem']=='confession_ashamnu':
  work['rows']=[{lang:[x[lang]] for lang in ['he','en']}|{'canonical_part':x['identity']} for x in FRONT_REVIEW['ashamnu_parts']]
 if work['stem']=='confession_al_chet_continuous':
  work['rows'][61]['canonical_part']=FRONT_REVIEW['remaining_al_chet_refrain']['identity']
  work['rows'][62]['canonical_part']='urn:x-opensiddur:text:prayer:vidui/36'
  work['rows'][63]['canonical_part']='urn:x-opensiddur:text:prayer:vidui/37'
  for x in FRONT_REVIEW['al_chet_parts']:
   if 1<=x['row']<=len(work['rows']):work['rows'][x['row']-1]['canonical_part']=x['identity']
identity_review=json.loads((B/'final_identity_review_draft.json').read_text(encoding='utf-8'))
hayom_bounds=next(x['proposed_coda_bounds']for x in identity_review['required_changes']if x['id']=='hayom_bounded_parts')
for work in PLAN['works']:
 if work['stem']=='hayom_teamtzeinu_closing':
  for index,key in [(14,'23'),(15,'24')]:
   work['rows'][index]={lang:hayom_bounds['poem:hayom_teamtseinu/'+key][lang]for lang in ['he','en']}
   work['rows'][index]['canonical_part']='urn:x-opensiddur:text:poem:hayom_teamtseinu/'+key
for x in PREPLAN['locations']:
 if x['kind']=='intrinsic parenthesis':
  INTRINSIC.append({'block':x['source']['block'],'chars':x['source']['chars'],'printed':x['source']['printed'],'kind':'shabbat'if x.get('conditions')else'optional','condition':None if x.get('conditions')else ROOT.replace(':text:',':condition:')+'/shacharit/closing_optional/fast_word'})
for extra in ['scripture_plan_282_303.json','scripture_plan_304_323.json']:
 data=json.loads((B/extra).read_text(encoding='utf-8'))
 if 'quotations'in data:
  for q in data['quotations']:
   QUOTATIONS.append({'source':q['urn'],**{lang:q.get(lang,[]) for lang in ['he','en']},'full':q.get('full_verse',False)})
 else:
  for q in data['quotation_overlays']:
   urn=biburn(q['reference'])
   if urn:QUOTATIONS.append({'source':urn,**{lang:[{'block':q[lang]['block'],'chars':[q[lang]['start'],q[lang]['end']]}]for lang in ['he','en']if q.get(lang)},'full':q.get('extent')=='complete'})

for work in PLAN['works']:
 stem=work['stem'];canonical=work.get('canonical');context=ROOT+'/close_torah_occurrences/'+stem
 # All row identities are local and shared independently of canonical ownership.
 rows=deepcopy(work['rows'])
 u,item=add_rows(stem,canonical or context,rows,title={lang:' '.join(next((BLOCK[ref['block']]['text'][slice(*ref['chars'])].strip()for row in rows for ref in row.get(lang,[])),stem).split()[:8])for lang in ['he','en']},group_for=lambda i,row:str(i+1),poetry=False)
 u['publication_context']=context;u['map_root']=False
 if work.get('new_identity_candidate'):
  u['poetry']={'he':True};item.pop('prose_range',None);item['poetry_wrapper']=['he']
 item['source_sort']=min(sortref(r)for row in rows for lang in ['he','en']for r in row.get(lang,[]))
 item['witnesses']=list(u['languages']);item.pop('align_parts',None)
 if work.get('conditions'):item['conditions']=fs(work['conditions'])
 for lang,segments in u['languages'].items():
  if work.get('source_language_by_witness',{}).get(lang)=='arc':
   for seg in segments:seg['language']='arc'
  if canonical and not work.get('bible_book'):
   if claim(lang,canonical,stem+'.xml'):
    u.setdefault('root_claim_languages',[]).append(lang)
  for i,seg in enumerate(segments):
   # Since absent witnesses omit rows, find by exact source span, never language index.
   row=next(row for row in rows if row.get(lang)and row[lang][0]==seg['fragments'][0]['source_span'])
   row_number=rows.index(row);part=item['ranges'][row_number]['parts'][0]
   if row.get('role_by_language'):part.setdefault('role_by_language',{}).update({l:'urn:x-opensiddur:instruction:role/'+v for l,v in row['role_by_language'].items()})
   if row.get('conditions'):seg['conditions']=fs(row['conditions'])
   if row.get('canonical_part'):seg['source']=row['canonical_part']
   if work.get('bounded_source'):seg['source']=work['bounded_source']
   verse=row.get('source_verse')
   if verse:
    seg['source']=verse;seg['source_type']='quotation';seg['reference_unit']='prayer-part';seg['source_reference']=verse;seg['source_reference_corresp']=seg['corresp']+'/quotation/verse'
    if claim(lang,verse,stem+'.xml',lang not in row.get('partial_translation_languages',[])):seg['canonical_verse']=verse;seg['source_reference_corresp']=verse
    seg['chapter_corresp']=context+'/chapter/'+verse.split(':bible:')[1].rsplit('/',1)[0]
   for f in seg['fragments']:
    a,z=f['source_span']['chars'];bid=f['source_span']['block'];raw=BLOCK[bid]['text']
    for x in INTRINSIC:
     if x['block']!=bid or not(a<=x['chars'][0]and x['chars'][1]<=z):continue
     printed=flow_text(x['printed'],f['source_span'],lang)
     if printed not in f['text']:raise ValueError(('Intrinsic no longer literal',bid,printed))
     f.setdefault('intrinsic_spans',[]).append({**x,'printed':printed,'text':printed[1:-1]})
    quotes=[]
    for qi,q in enumerate(QUOTATIONS if not verse else []):
     for spec in q.get(lang,[]):
      if spec['block']!=bid:continue
      lo=max(a,spec['chars'][0]);hi=min(z,spec['chars'][1])
      if lo>=hi:continue
      text=flow_text(raw[lo:hi].strip(),f['source_span'],lang)
      if text not in f['text']:raise ValueError(('Quote lost',bid,text))
      quotes.append({'text':text,'source_reference':q['source'],'chapter_corresp':seg['corresp']+'/quotation_'+str(qi+1)+'/piece_'+bid.replace('-','_')+'_'+str(a)+'/chapter','source_reference_corresp':seg['corresp']+'/quotation_'+str(qi+1)+'/piece_'+bid.replace('-','_')+'_'+str(a)+'/verse','inline_scope':True})
    if quotes:
     unique=[]
     for q in quotes:
      if any(q['text']==v['text'] and q['source_reference']==v['source_reference'] for v in unique):continue
      unique.append(q)
     f['quotations']=unique
 # Metadata incipits come from the actual flowed lexical source, never a
 # raw physical line wrap or an accidentally cut word.
 for lang,segments in u['languages'].items():u['title'][lang]=' '.join(segments[0]['fragments'][0]['text'].split()[:8])
 # Whole chapters are per witness and may not duplicate earlier providers.
 if work.get('bible_book'):
  for lang in work.get('whole_chapter_languages',[]):
   if claim(lang,canonical,stem+'.xml'):u.setdefault('complete_chapter_claims',{})[lang]=canonical
 # Split items into actual performance rows so Hebrew-only stretches retain explicit pairing.
 item['source_work']=stem

# Strophe identities remain independent of the service's performance row boundaries.
for stem,groups in PREPLAN['stanza_members'].items():
 u=UNITS[stem];u['reference_groups']={}
 work=next(w for w in PLAN['works']if w['stem']==stem)
 for lang,segments in u['languages'].items():
  row_targets={i+1:next((s['corresp']for s in segments if row.get(lang)and s['fragments'][0]['source_span']==row[lang][0]),None) for i,row in enumerate(work['rows'])}
  for gid,members in groups.items():
   identity=(work.get('groups',{}).get(gid)or (u['urn']+'/stanza_'+gid if work.get('new_identity_candidate')else ROOT+'/close_torah_occurrences/'+stem+'/stanza_'+gid))
   if identity.startswith('urn:x-opensiddur:text:prayer:') and not claim(lang,identity,stem+'.xml'):identity=ROOT+'/close_torah_occurrences/'+stem+'/stanza_'+gid
   u['reference_groups'].setdefault(lang,[]).append({'corresp':identity,'members':[row_targets[i]for i in members if row_targets[i]]})

# Initial literal providers can differ by witness; custom renderer binds only allowed roots.
# An anonymous custom is a reader choice, never an inferred city.
custom=lambda tail:ROOT.replace(':text:',':condition:')+'/shacharit/'+tail
for key in ['torah_ein_kamokha','torah_av_harachamim_heitivah']:
 next(i for i in ORDER if i['key']==key)['conditions']=fs([['opensiddur:variant',custom('torah_prelude'),True]])
for key in ['torah_berikh_shemeh','torah_shema','torah_echad']:
 # !(Frankfurt OR anonymous) = not Frankfurt AND not anonymous.
 next(i for i in ORDER if i['key']==key)['conditions']=fs([['opensiddur:rite','frankfurt_am_main',False],['opensiddur:variant',custom('begin_at_gaddelu'),False]])

# Establish physical order first, then explicitly relocate the source footnote alternative.
ORDER.sort(key=lambda i:i['source_sort'])
def move_before(key,before):
 x=next(i for i in ORDER if i['key']==key);ORDER.remove(x);ORDER.insert(next(j for j,i in enumerate(ORDER)if i['key']==before),x)
move_before('repetition_vetearav_closing','repetition_modim_closing');move_before('repetition_sheotekha_closing','repetition_modim_closing')
# Split the interleaved priestly response module at its three inserted prayers.
pr=next(i for i in ORDER if i['key']=='priestly_blessing_responses');idx=ORDER.index(pr);ORDER.remove(pr)
prpieces=[]
for a,z in [(0,6),(6,16),(16,30)]:
 v=deepcopy(pr);v['ranges']=v['ranges'][a:z];v['source_sort']=(286,5+a,0);prpieces.append(v)
for v in reversed(prpieces):ORDER.insert(idx,v)
# Physical range sorting places full modules before insertions; put prayers at their exact calls.
def move_after_item(key,item):
 x=next(i for i in ORDER if i['key']==key);ORDER.remove(x);ORDER.insert(ORDER.index(item)+1,x)
move_after_item('duchaning_dream_prayer',prpieces[0]);move_after_item('duchaning_yehi_ratzon',prpieces[2]);move_after_item('duchaning_congregation_amen',next(i for i in ORDER if i['key']=='duchaning_yehi_ratzon'))
# Return-psalm alternatives preserve printed order, independently of physical columns.
move_before('torah_psalm_29','torah_uvenuchoh');move_before('torah_psalm_24','torah_uvenuchoh')
# Distinct groups keep section boundaries and headings below Shacharit rather than top-level.
for item in ORDER:
 scan=item['source_sort'][0]
 item['group']=CONTEXT+('/confession'if scan<282 else'/amidah_conclusion'if scan<292 else'/avinu_malkenu'if item['key']=='avinu_malkenu_shacharit'else'/kaddish'if item['key'].startswith('shacharit_kaddish')else'/torah_service'if scan>=296 else'/amidah_conclusion')
# Relocated alternatives share the host group.
for key in ['repetition_vetearav_closing','repetition_sheotekha_closing']:next(i for i in ORDER if i['key']==key)['group']=CONTEXT+'/amidah_conclusion'
# Micah is the closing confession-coda, not a third competing arrangement.
next(i for i in ORDER if i['key']=='ahallelkha_micah_coda')['group']=CONTEXT+'/confession'

# A missing translated verse is a genuine one-sided row, not an empty counterpart.
expanded=[]
for item in ORDER:
 if any(set(span['witnesses'])!=set(item['witnesses'])for span in item['ranges']):
  for span in item['ranges']:
   value=deepcopy(item);value['ranges']=[span];value['witnesses']=span['witnesses'];expanded.append(value)
 else:expanded.append(item)
ORDER=expanded

# Source paratext is bound explicitly in the next pass; do not silently discard it.
recipe={'status':'provisional_pending_source_and_encoding_review','title':{'he':'סיום שחרית וקריאת התורה ליום כפור','en':'Conclusion of the Morning Service and Torah Reading for the Day of Atonement'},'units':list(UNITS.values()),'order':ORDER,'corrections':[],'pending':['Metz endpoint question11','complete paratext ownership and exact quotation overlays','generated XML and independent encoding review','final PDF/HTML acceptance']}
for name,value in [('recipe_pristine_draft.json',recipe),('recipe_draft.json',recipe),('source_derivation_ledger.json',{'status':'provisional','entries':LEDGER}),('encoding_rows.json',ROW_META),('canonical_claims_draft.json',CLAIMS),('intrinsic_spans_draft.json',INTRINSIC)]:
 (B/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Provisional recipe',len(UNITS),'works',len(ORDER),'source placements; not acceptance.')
