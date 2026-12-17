"""Normalize reviewed span plans without changing their immutable source records."""
from pathlib import Path
from copy import deepcopy
import json,re
B=Path(__file__).parent;ROOT='urn:x-opensiddur:text:siddur:yom_kippur/daytime';PR='urn:x-opensiddur:text:prayer:'
raw=[json.loads((B/f'alignment_{a}_{z}.json').read_text())for a,z in [(206,225),(226,245),(246,261)]]
decisions={x['work_id']:x for x in json.loads((B/'canonical_identity_decisions.json').read_text())['decisions']}
source=json.loads((B/'raw_primary_pages.json').read_text());blocks={b['id']:dict(b,scan=p['scan'])for p in source['pages']for b in p['blocks']}
works=[];metadata=[];cues=[];quotes=[]
bookmap={'Psalms':'psalms','Psalm':'psalms','Exodus':'exodus','Deuteronomy':'deuteronomy','Numbers':'numbers','Isaiah':'isaiah','Jeremiah':'jeremiah','Ezekiel':'ezekiel','Daniel':'daniel','Micah':'micah','Nehemiah':'nehemiah','I Kings':'kings_1','1 Kings':'kings_1','II Kings':'kings_2','Hosea':'hosea','Joel':'joel','Jonah':'jonah','Zechariah':'zechariah','Lamentations':'lamentations','Job':'job','Ecclesiastes':'ecclesiastes','Proverbs':'proverbs'}
def text(row,lang='he'):return ' '.join(blocks[x['block']]['text'][slice(*x['chars'])]for x in row.get(lang,[]))
def plain(s):return re.sub('[^א-ת]','',s)
def context(identity):return ROOT+'/selichot_frames/'+identity
for plan in raw:
 metadata+=deepcopy(plan['paratext']);cues+=deepcopy(plan['repeat_cues'])
 for q in deepcopy(plan['scriptural_overlays']):
  value=q.get('source',q.get('source_candidate'))
  q['source']=value
  if not value.startswith('urn:'):
   m=re.fullmatch(r'(.+?)\s*(\d+):(\d+)',value)
   if not m:raise ValueError('Unnormalized Scripture reference '+value)
   q['source']='urn:x-opensiddur:text:bible:'+bookmap[m[1]]+'/'+m[2]+'/'+m[3]
  if q['source'].endswith('/6-7'):
   parts=[]
   for verse in [6,7]:
    r=deepcopy(q);r['source']=q['source'].replace('/6-7','/'+str(verse))
    for lang,needle in [('he','נֹצֵר'),('en','He retains')]:
     r[lang]=[]
     for ref in q.get(lang,[]):
      a,z=ref['chars'];rawtext=blocks[ref['block']]['text'];cut=rawtext.index(needle,a,z)
      lo,hi=(a,cut)if verse==6 else(cut,z)
      if lo<hi:r[lang].append({'block':ref['block'],'chars':[lo,hi]})
    parts.append(r)
   quotes.extend(parts)
  else:quotes.append(q)
 for work in deepcopy(plan['works']):
  uid=work['id'];preferred=decisions[uid].get('preferred_urn');work['canonical_identity']=preferred or context(uid)
  work['poetry']=bool(preferred and ':poem:'in preferred)
  if uid.startswith('attributes_printing_'):
   number=uid.rsplit('_',1)[-1]
   for suffix,rows,urn in [('vayaavor',work['rows'][:3],PR+'vayaavor'),('selach_lanu',work['rows'][3:4],PR+'selach_lanu_avinu'),('ki_attah_tov',work['rows'][4:],context('ki_attah_tov_'+number))]:
    w=deepcopy(work);w['id']=suffix+'_'+number;w['stem']=suffix+'_printing_'+number;w['rows']=rows;w['canonical_identity']=urn;w['title']={'he':text(rows[0])[:90],'en':text(rows[0],'en')[:90]};works.append(w)
   continue
  invocations=[]
  while work['rows']and plain(text(work['rows'][0]))=='אלהינוואלהיאבותינו':
   invocations.append(work['rows'].pop(0))
  if invocations:
   invocation=deepcopy(work);invocation.update(id='invocation_'+uid,stem='selichot_invocation_'+uid,canonical_identity=context('invocation_'+uid),poetry=False,rows=invocations,title={'he':'אלהינו ואלהי אבותינו','en':'Our God and God of our fathers'});works.append(invocation)
  if work['rows']:works.append(work)
# Spoken invocations classified as paratext in the first span plan remain
# prayer words at their place. They are not swallowed by a reusable poem root.
owned={ref['block']for work in works for row in work['rows']for lang in ['he','en']for ref in row.get(lang,[])}
for item in metadata:
 if item.get('kind')!='invocation' or item['block'] in owned:continue
 bid=item['block'];uid='invocation_'+bid.replace('-','_');row={'id':uid,'stanza':1,'he':[{'block':bid,'chars':item['chars']}],'en':[]}
 works.append({'id':uid,'stem':'selichot_'+uid,'canonical_identity':context(uid),'poetry':False,'title':{'he':'אלהינו ואלהי אבותינו','en':'Our God and God of our fathers'},'rows':[row]})
# These are physical continuations of one work, not repeated prayers.
merged=[];by_key={}
for work in works:
 key='sarei_qodesh_hayyom'if work['id']in {'sarei_qodesh','sarei_qodesh_hayyom_tail'}else work['id']
 if key in by_key:
  by_key[key]['rows']+=work['rows'];continue
 work['id']=key
 if key=='sarei_qodesh_hayyom':work['stem']=key
 by_key[key]=work;merged.append(work)
for work in merged:
 for row in work['rows']:
  if isinstance(row.get('stanza'),str)and(m:=re.fullmatch(r'stanza_(\d+)(?:_continued)?',row['stanza'])):row['stanza']=int(m[1])
  if 'role' in row and row['role'] is None:row.pop('role')
  row['source_row_id']=row['id']
 work['source_sort']=min((blocks[s['block']]['scan'],list(blocks).index(s['block']),s['chars'][0])for row in work['rows']for s in row.get('he',row.get('en',[])))
 if work['id']in {'sarei_qodesh_hayyom','shofet_kol_haaretz','hinneh_mah_tov_s242'}:work['conditions']=[{'type':'opensiddur:holiday-aggregate','features':{'shabbat':work['id']!='shofet_kol_haaretz'}}]
 if work['id']in {'scriptural_petitions_ordinary','scriptural_petitions_frankfurt'}:work['conditions']=[{'type':'opensiddur:rite','features':{'frankfurt_am_main':work['id']=='scriptural_petitions_frankfurt'}}]
 # Mechal's two geographic alternatives are complete logical rows; shared
 # surrounding rows and their internal Sabbath words remain outside that choice.
 if work['id']=='mechal_veselach':
  for row in work['rows']:
   if row['id']in {'ordinary','frankfurt'}:row['conditions']=[{'type':'opensiddur:rite','features':{'frankfurt_am_main':row['id']=='frankfurt'}}]
 if work['id']=='zekhor_berit_avraham':work['conditions']=[{'type':'opensiddur:override','features':{'brit-milah':True}}]
merged.sort(key=lambda w:w['source_sort'])
# Canonical text identities remain unique within this edition. Each later
# literal printing has its own publication context and source identity; it
# never registers a new canonical prayer merely because wording/page differs.
seen=set()
for work in merged:
 identity=work['canonical_identity']
 if identity.startswith(('urn:x-opensiddur:text:prayer:','urn:x-opensiddur:text:poem:')):
  work['publication_context']=ROOT+'/selichot_printings/'+work['id']
  work['map_root']=identity not in seen;seen.add(identity)
plan={'status':'draft_pending_source_and_encoding_review','works':merged,'paratext':metadata,'repeat_cues':cues,'scriptural_overlays':quotes,'conditions':[c for p in raw for c in p.get('conditions',[])],'source_primary_hashes':[p.get('primary_sha256',p.get('primary'))for p in raw]}
# Rebind immutable primary character spans to the adjudicated source. Every
# boundary must land on an actual alignment boundary; never interpolate inside
# a replaced source word.
from difflib import SequenceMatcher
current=json.loads((B/'working_source_pages.json').read_text());currentblocks={b['id']:b for pg in current['pages']for b in pg['blocks']};maps={};rebinding=[]
def boundary(bid,pos):
 old=blocks[bid]['text'];new=currentblocks[bid]['text']
 if pos==0:return 0
 if pos==len(old):return len(new)
 if old==new:return pos
 if bid not in maps:
  mapping={}
  for tag,a,z,c,v in SequenceMatcher(None,old,new,autojunk=False).get_opcodes():
   if tag=='equal':
    for i in range(a,z+1):mapping[i]=c+i-a
   elif tag=='insert':mapping[a]=v
   else:mapping[a]=c;mapping[z]=v
  maps[bid]=mapping
 if pos not in maps[bid]:raise ValueError('Source-span boundary lies inside a changed reading '+bid+' '+str(pos))
 return maps[bid][pos]
def rebind(value):
 if isinstance(value,dict):
  if value.get('block')in blocks and isinstance(value.get('chars'),list):
   bid=value['block'];old=list(value['chars']);value['chars']=[boundary(bid,i)for i in old]
   if old!=value['chars']:rebinding.append({'block':bid,'primary':old,'adjudicated':value['chars']})
  for k,v in value.items():
   if k!='chars':rebind(v)
 elif isinstance(value,list):
  for v in value:rebind(v)
rebind(plan)
# Independently reviewed exact existing Vidui boundaries, after rebinding.
review=json.loads((B/'canonical_conditional_extent_review.json').read_text())
ready=review['ready_reference_groups']
for work in plan['works']:
 if work['id']=='elohenu_al_taazvenu':
  work['rows']=[];work['canonical_parts_by_stanza']={}
  for ordinal,g in enumerate([g for g in ready if g['work_id']==work['id']],1):
   work['rows'].append({'id':work['id']+'_vidui_'+str(ordinal),'stanza':ordinal,'he':deepcopy(g['he']),'en':deepcopy(g['en'])})
   work['canonical_parts_by_stanza'][str(ordinal)]=g['urn']
 if work['id']=='mechal_veselach':
  work['canonical_identity']=PR+'vidui/15';work['map_root']=True;work['publication_context']=ROOT+'/selichot_printings/mechal_veselach'
  newrows=[];work['canonical_parts_by_stanza']={'3':PR+'vidui/7'}
  for row in work['rows']:
   if row['id']!='frankfurt':newrows.append(row);continue
   g=next(g for g in ready if g['work_id']==work['id'])
   first=deepcopy(row);first.update(id='frankfurt_vidui_7',stanza=3,he=deepcopy(g['he']),en=deepcopy(g['en']))
   tail=deepcopy(row);tail.update(id='frankfurt_extension',stanza=4)
   for lang in ['he','en']:
    assert len(tail[lang])==len(g[lang])==1
    tail[lang][0]['chars'][0]=g[lang][0]['chars'][1]
   newrows.extend([first,tail])
  work['rows']=newrows
(B/'source_span_rebinding.json').write_text(json.dumps({'status':'provisional_exact_boundaries','changes':rebinding},indent=2)+'\n')
# Normalize names before creating publication idno text, not only XML attrs.
from opensiddur.common.validate_names import load_spellings,respell,respell_urns
spellings=load_spellings();namechanges=[]
def normalize(value,path='plan'):
 if isinstance(value,dict):
  for key,item in list(value.items()):
   if key=='stem'and isinstance(item,str):
    revised=respell(item,spellings)
    if item!=revised:namechanges.append({'path':path+'.stem','before':item,'after':revised})
    value[key]=revised
   else:value[key]=normalize(item,path+'.'+key)
 elif isinstance(value,list):return[normalize(item,path+'.'+str(i))for i,item in enumerate(value)]
 elif isinstance(value,str)and value.startswith('urn:x-opensiddur:'):
  revised=respell_urns(value,spellings)
  if revised!=value:namechanges.append({'path':path,'before':value,'after':revised})
  return revised
 return value
normalize(plan)
(B/'name_normalization_receipt.json').write_text(json.dumps(namechanges,indent=2)+'\n')
# First-registration names use the independently reviewed adjudicated incipits.
# These roots have never been published; existing corpus identities stay intact.
name_review=json.loads((B/'new_names_review.json').read_text())
newnames={d['proposed_urn']:d for d in name_review['decisions']}
replacements={old:d['recommended_urn']for old,d in newnames.items()}
wordreplacements={old.rsplit(':',1)[-1]:new.rsplit(':',1)[-1]for old,new in replacements.items()if old!=new}
for work in plan['works']:
 decision=newnames.get(work['canonical_identity'])
 if decision:work['title']['he']=decision['source_incipit'].split('.')[0].strip()
 if not work['title'].get('en'):
  references=next((row.get('en')for row in work['rows']if row.get('en')),[])
  if references:
   opening=' '.join(currentblocks[ref['block']]['text'][slice(*ref['chars'])]for ref in references)
   work['title']['en']=' '.join(opening.split()[:12]).rstrip(',;:')
def new_names(value,key=None):
 if isinstance(value,dict):return{k:new_names(v,k)for k,v in value.items()}
 if isinstance(value,list):return[new_names(v,key)for v in value]
 if isinstance(value,str):
  if value.startswith('urn:x-opensiddur:'):
   for old,new in replacements.items():
    if value==old or value.startswith(old+'/'):value=new+value[len(old):]
   if value.startswith(ROOT):
    for old,new in wordreplacements.items():value=value.replace(old,new)
  elif key=='stem':
   for old,new in wordreplacements.items():value=value.replace(old,new)
 return value
plan=new_names(plan)
(B/'working_encoding_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print('normalized works',len(merged),'raw words preserved, no approval claimed')
