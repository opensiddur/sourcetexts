"""Independent frozen candidate-E source/range/condition QA; private SQLite only."""
import json,hashlib,re,tempfile,unicodedata,logging,itertools
from pathlib import Path
from copy import deepcopy
from collections import defaultdict
from lxml import etree as E
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.linear import LinearData,ConditionalSettingEntry,ErrorReading,Undefined
from opensiddur.exporter.settings import load_default_settings
from opensiddur.exporter.cache import XMLCache
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
logging.disable(logging.WARNING)
B=Path(__file__).resolve().parent.parent;S=B/'staged/project';D=B/'evidence';Q=B/'qa';T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';NS={'t':T[1:-1],'j':J[1:-1]};ROOT='urn:x-opensiddur:text:siddur:yom_kippur/daytime';SERVICE=ROOT+'/shacharit/selichot_opening';PROJECTS={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'}
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
recipe=json.loads((D/'recipe_draft.json').read_text());units={u['stem']:u for u in recipe['units']};frozen=json.loads((B/'frozen_xml_manifest.json').read_text())['files'];manifest={x['path']:x['sha256'] for x in frozen};report={'status':'running','errors':[],'checks':defaultdict(int),'ranges':[],'routes':[],'bindings':{str(p):sha(p) for p in [D/'recipe_draft.json',D/'human_decisions.json',D/'final_source_decisions.json',B/'frozen_xml_manifest.json',Path(__file__)] if p.exists()}}
def check(ok,kind,**facts):
 report['checks'][kind]+=1
 if not ok:report['errors'].append({'kind':kind,**facts})
def norm(s):return re.sub(r'\s+([.,:;!?])',r'\1',re.sub(r'\s+',' ',unicodedata.normalize('NFKD',s)).strip())
def recited(n):
 n=deepcopy(n)
 for x in n.xpath('.//t:teiHeader|.//t:standOff|.//t:note|.//t:head|.//t:fs',namespaces=NS):
  p=x.getparent();prev=x.getprevious();tail=x.tail or '';p.remove(x)
  if prev is None:p.text=(p.text or '')+tail
  else:prev.tail=(prev.tail or '')+tail
 return norm(''.join(n.itertext()))
def pages(n):
 out=[]
 for x in n.iter(T+'pb'):
  event=[x.get('facs'),x.get('n')]
  if not out or out[-1]!=event:out.append(event)
 return out
def decide(conditions,settings):
 vals=[None if settings.get((fs['type'],k)) is None else settings[(fs['type'],k)]==v for fs in conditions for k,v in fs['features'].items()]
 return False if False in vals else None if None in vals else True
def expected(segs,settings):
 text='';events=[]
 for seg in segs:
  if decide(seg.get('conditions',[]),settings) is False:continue
  for i,f in enumerate(seg['fragments']):
   value=f['text']
   if seg.get('marked'):
    if i==0:value=value.removeprefix('(')
    if i==len(seg['fragments'])-1:value=value.removesuffix(')')
   if text and value and not text.endswith('־') and value[0] not in ',.;:!?)]':text+=' '
   text+=value
   event=[f"https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n{int(f['scan'][1:])-1}.jpg",f.get('printed_page')]
   if not events or events[-1]!=event:events.append(event)
 return norm(text),events
segmentmap={};quotes=[]
for u in recipe['units']:
 for lang,segs in u['languages'].items():
  current=None
  for seg in segs:
   if seg.get('corresp'):current=seg['corresp'];segmentmap[(lang,current)]=[]
   if current:segmentmap[(lang,current)].append(seg)
   for f in seg['fragments']:
    for q in f.get('quotations',[]):quotes.append((u,lang,q))
check(all(sha(S/k)==v for k,v in manifest.items()),'frozen_input_hashes')
# All user decisions, including11–15, explicitly read and bound.
humans=json.loads((D/'human_decisions.json').read_text());report['human_decision_ids']=[x['id'] for x in humans]
report['code_hashes']={str(Path(__import__('opensiddur.exporter.refdb',fromlist=['x']).__file__)):sha(__import__('opensiddur.exporter.refdb',fromlist=['x']).__file__)}
with tempfile.TemporaryDirectory(prefix='yk-C-private-range-') as temp:
 with ReferenceDatabase(Path(temp)/'private.sqlite') as db:
  docs={}
  for rel in manifest:
   project,name=rel.split('/',1);f=S/rel;db.index_file(f,project,name);docs[(project,name)]=E.parse(str(f)).getroot()
  resolver=UrnResolver(db);cache={}
  def extract(identity,lang,settings=None):
   settings=settings or {};key=(identity,lang,tuple(sorted(settings.items())))
   if key in cache:return deepcopy(cache[key])
   maps=resolver.resolve(identity+'@'+PROJECTS[lang]);check(len(maps)==1,'unique_provider',identity=identity,lang=lang,count=len(maps))
   out=E.Element('output')
   if len(maps)!=1:return out
   m=maps[0];state=load_default_settings(PROJECTS[lang],m.file_name,linear_data=LinearData(xml_cache=XMLCache(S),error_reading=ErrorReading.PRINTED),project_directory=S)
   for (ft,k),v in settings.items():
    state.conditional_settings.append(ConditionalSettingEntry(declare_id='private_qa',fs_type=ft,feature_name=k,value=Undefined if v is None else v,source='init'))
   before=list(state.conditional_settings)
   try:out.extend(ExternalCompilerProcessor(PROJECTS[lang],m.file_name,m.element_path,m.end_element_path or m.element_path,include_tail_after_end=m.end_includes_tail,linear_data=state,reference_database=db).process())
   except Exception as exc:check(False,'compiler_exception',identity=identity,lang=lang,error=str(exc))
   check(state.conditional_settings==before,'conditional_stack_restored',identity=identity,lang=lang);cache[key]=deepcopy(out);return out
  def compare(identity,lang,segs,kind,settings=None):
   want,events=expected(segs,settings or {});out=extract(identity,lang,settings);actual=recited(out);pp=pages(out)
   check(actual==want,kind+'_words',identity=identity,lang=lang,expected=want,actual=actual)
   check(pp==events,kind+'_facs',identity=identity,lang=lang,expected=events,actual=pp)
   report['ranges'].append({'kind':kind,'identity':identity,'lang':lang,'words_exact':actual==want,'pages_exact':pp==events})
  for lang,project in PROJECTS.items():
   service=docs[(project,'selichot_opening_service.xml')]
   calls=list(service.iter(J+'transclude'));expectedcalls=[]
   for item in recipe['order']:
    for rr in item.get('ranges',[]):
     for part in rr.get('parts',[{'target':rr['target']}]):
      if lang in part.get('witnesses',rr.get('witnesses',PROJECTS)):
       expectedcalls.append(part['target'])
       segs=segmentmap.get((lang,part['target']))
       if segs is None:check(False,'missing_recipe_segment',identity=part['target'],lang=lang);continue
       compare(part['target'],lang,segs,'service_part')
       matches=[n for n in calls if n.get('target')==part['target']+'@'+project]
       if part.get('role'):check(bool(matches) and all(any(part['role'] in a.get('ana','').split() for a in n.iterancestors()) for n in matches),'service_role',identity=part['target'],lang=lang,role=part['role'])
   check([n.get('target').split('@')[0] for n in calls]==expectedcalls,'actual_service_call_order',lang=lang)
  for u in recipe['units']:
   for lang,segs in u['languages'].items():
    compare(u.get('publication_context',u['urn']),lang,segs,'whole_source')
    for group in u.get('reference_groups',{}).get(lang,[]):
     chosen=[s for member in group['members'] for s in segmentmap[(lang,member)]];compare(group['corresp'],lang,chosen,'outer_stanza')
   if 'en' not in u['languages']:check((PROJECTS['en'],u['stem']+'.xml') not in docs,'absent_English_not_created',stem=u['stem'])
  # Bound quotation expectations; repaired page-join scope keeps first ID.
  joined={(x['file'],x['source']) for x in recipe.get('continuous_quotations',[])};seen=set()
  for u,lang,q in quotes:
   pair=(PROJECTS[lang]+'/'+u['stem']+'.xml',q['source_reference']);same=[z for uu,ll,z in quotes if uu['stem']==u['stem'] and ll==lang and z['source_reference']==q['source_reference']] if pair in joined else [q]
   first=same[0];want=norm(' '.join(z['text'] for z in same))
   for fld in ['chapter_corresp','source_reference_corresp']:
    identity=first[fld];key=(lang,identity)
    if key in seen:continue
    seen.add(key);out=extract(identity,lang);actual=recited(out);check(actual==want,'bounded_Bible_words',identity=identity,lang=lang,source=q['source_reference'],expected=want,actual=actual)
    maps=resolver.resolve(identity+'@'+PROJECTS[lang])
    if maps:
     doc=docs[(PROJECTS[lang],maps[0].file_name)];markers=doc.xpath('.//t:milestone[@corresp=$u]',namespaces=NS,u=identity)
     check(bool(markers) and all(any(a.get('source')==q['source_reference'] for a in n.iterancestors()) for n in markers),'Bible_attribution',identity=identity,lang=lang)
  # Actual tri-state routes: all81 combinations, both languages.
  dims=[('opensiddur:holiday-aggregate','shabbat'),('opensiddur:rite','frankfurt_am_main'),('opensiddur:variant',ROOT+'/full_selichot'),('opensiddur:override','brit-milah')]
  for values in itertools.product([True,False,None],repeat=4):
   settings=dict(zip(dims,values))
   for lang in PROJECTS:
    want=[]
    for item in recipe['order']:
     if decide(item.get('conditions',[]),settings) is False:continue
     for rr in item.get('ranges',[]):
      for part in rr.get('parts',[{'target':rr['target']}]):
       if lang in part.get('witnesses',rr.get('witnesses',PROJECTS)):want.append(expected(segmentmap[(lang,part['target'])],settings)[0])
    out=extract(SERVICE,lang,settings);actual=recited(out);exp=norm(' '.join(want));ok=actual==exp
    check(ok,'conditional_route_words',lang=lang,settings=list(values),expected=exp if not ok else None,actual=actual if not ok else None)
    # Known settings consume their source labels; labels reside only inside unresolved scopes.
    for marker in out.iter(J+'conditional'):
     fss=marker.findall('.//'+T+'fs');features=[(fs.get('type'),f.get('name')) for fs in fss for f in fs.findall(T+'f')]
     check(not features or any(settings.get(k) is None for k in features),'decided_source_label_scope',lang=lang,settings=list(values),features=features)
    if values[0] is False and lang=='he':
     cue_refs=out.xpath('.//t:ref[contains(@target,"/reprises/el_melekh_cycle")]',namespaces=NS);check(bool(cue_refs),'weekday_ElMelekh_cue_survives',lang=lang,settings=list(values))
    report['routes'].append({'lang':lang,'values':list(values),'exact':ok,'unresolved_conditionals':len(list(out.iter(J+'conditional')))})
  for lang in PROJECTS:
   for frank in [True,False,None]:
    settings={('opensiddur:rite','frankfurt_am_main'):frank};out=extract('urn:x-opensiddur:text:prayer:vidui/7',lang,settings);u=units['mechal_veselach'];group=next(g for g in u['reference_groups'][lang] if g['corresp']=='urn:x-opensiddur:text:prayer:vidui/7');ss=[s for k in group['members'] for s in segmentmap[(lang,k)]]
    check(recited(out)==expected(ss,{})[0],'standalone_vidui7_ungated',lang=lang,frankfurt=frank)
   out=extract('urn:x-opensiddur:text:prayer:vidui/15',lang,{});check(bool(list(out.iter(J+'conditional'))),'vidui15_unknown_alternatives_marked',lang=lang)
  # Source-local role labels vanish under public defaults and survive caller-local true.
  for u in recipe['units']:
   for lang in u['languages']:
    identity=u.get('publication_context',u['urn']);out=extract(identity,lang)
    roles=out.xpath('.//t:note[starts-with(@corresp,"urn:x-opensiddur:instruction:role/")]',namespaces=NS)
    check(not roles,'standalone_role_labels_default_false',stem=u['stem'],lang=lang,labels=[''.join(n.itertext()) for n in roles])
  for spec in recipe.get('source_performance_labels',[]):
   project,name=spec['file'].split('/',1);doc=docs[(project,name)];notes=doc.xpath('.//t:note[@corresp=$role]',namespaces=NS,role=spec['role'])
   if spec.get('at_part_start'):
    markers=doc.xpath('//*[@xml:id=$identity]',identity='selichot_performance_'+spec['id']);candidates=[]
    for marker in markers:
     note=marker.getnext();prior=marker.xpath('preceding::t:milestone[@unit="prayer-part"][1]',namespaces=NS)
     if note is not None and note.tag==T+'note' and note.get('corresp')==spec['role'] and spec['printed'] in ''.join(note.itertext()) and prior and prior[0].get('corresp')==spec['at_part_start']:candidates.append(note)
   else:
    candidates=[]
    for marker in doc.xpath('//*[@xml:id=$identity]',identity='selichot_performance_'+spec['id']):
     note=marker.getnext();end=note.getnext() if note is not None else None;following=end.getnext() if end is not None else None
     if note is not None and note.get('corresp')==spec['role'] and spec['printed'] in ''.join(note.itertext()) and end is not None and following is not None and norm((end.tail or '')+''.join(following.itertext())).startswith(norm(spec['before'])):candidates.append(note)
   check(len(candidates)==1,'exact_source_role_label_anchor',file=spec['file'],label=spec['id'],count=len(candidates))
  for lang,project in PROJECTS.items():
   service=docs[(project,'selichot_opening_service.xml')];af=units['af_bemathah_din'];first=af['languages'][lang][0]['corresp'];calls=service.xpath('.//j:transclude[@target=$u]',namespaces=NS,u=first+'@'+project)
   check(bool(calls) and all(any('urn:x-opensiddur:instruction:role/reader_then_congregation' in a.get('ana','').split() for a in n.iterancestors()) for n in calls),'Af_initial_reader_then_congregation',lang=lang)
  # Existing bounded Aseh phrase must keep its own exact page provenance.
  for spec in recipe.get('source_phrase_spans',[]):
   lang=spec['language'];identity=spec['corresp'];out=extract(identity,lang);want=norm(spec['text']);check(recited(out)==want,'bounded_source_phrase_words',identity=identity,lang=lang,expected=want,actual=recited(out))
   unit=units[spec['file'].split('/')[-1][:-4]];wantpages=expected(unit['languages'][lang],{})[1];check(pages(out)==wantpages,'bounded_source_phrase_facs',identity=identity,lang=lang,expected=wantpages,actual=pages(out))
  # Validate canonical Exodus projections and literal subverses without adding a service call.
  for spec in recipe.get('canonical_verse_projections',[]):
   u=units[spec['source_key']];verse=spec['verse']
   for lang,project in PROJECTS.items():
    qq=[q for uu,ll,q in quotes if uu['stem']==u['stem'] and ll==lang and q['source_reference']==verse];intro=norm(qq[0]['text']);body=norm(qq[1]['text']);needle=norm(spec['second_half_starts'][lang]);cut=body.index(needle);a=norm(intro+' '+body[:cut]);b=body[cut:];aa=body[:cut].strip();whole=norm(intro+' '+body)
    for identity,want in [(verse,whole),(verse+'/a',a),(verse+'/b',b),(verse+'/adonai_adonai',aa),(spec['context'],whole)]:
     out=extract(identity,lang);check(recited(out)==want,'Exodus_projection_words',identity=identity,lang=lang,expected=want,actual=recited(out));pp=pages(out);wantpages=expected(u['languages'][lang][:2],{})[1];check(pp==wantpages,'Exodus_projection_facs',identity=identity,lang=lang,expected=wantpages,actual=pp)
    calls=docs[(project,'selichot_opening_service.xml')].xpath('.//j:transclude[contains(@target,$stem)]',namespaces=NS,stem=spec['stem']);check(not calls,'projection_not_service_called',lang=lang)
  for spec in recipe.get('canonical_subverse_printings',[]):
   u=units[spec['source_key']];verse=spec['verse']
   for lang in PROJECTS:
    [q]=[q for uu,ll,q in quotes if uu['stem']==u['stem'] and ll==lang and q['source_reference']==verse];text=norm(q['text']);cut=text.index(norm(spec['last_part_starts'][lang]));wantpages=expected(u['languages'][lang][1:2],{})[1]
    for identity,want in [(verse+'/notzer_chesed',text[:cut].strip()),(verse+'/venakeh',text[cut:])]:
     out=extract(identity,lang);check(recited(out)==want,'Exodus_literal_subverse_words',identity=identity,lang=lang,expected=want,actual=recited(out));check(pages(out)==wantpages,'Exodus_literal_subverse_facs',identity=identity,lang=lang,expected=wantpages,actual=pages(out))
    check(not resolver.resolve(verse+'@'+PROJECTS[lang]),'no_Exodus34_7_whole_provider',lang=lang)
# Accepted205 byte preservation; only two service appends are allowed.
accepted=Path('/tmp/yk-day/selichot_s206_next/accepted205_xml_manifest.json');base=json.loads(accepted.read_text())['files'];report['bindings'][str(accepted)]=sha(accepted);changed=[];missing=[]
for e in base:
 path=e['path']
 if path not in manifest:missing.append(path)
 elif manifest[path]!=e['sha256']:changed.append(path)
check(not missing,'accepted205_missing',files=missing);allowed=[PROJECTS[l]+'/morning_prayers_service.xml' for l in PROJECTS];check(sorted(changed)==sorted(allowed),'accepted205_controlled_changes',changed=changed,allowed=allowed)
for rel in allowed:
 old=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project')/rel
 current=E.parse(str(S/rel));prior=E.parse(str(old));calls=current.xpath('//j:transclude[@target=$u]',namespaces=NS,u=SERVICE+'@'+rel.split('/')[0]);check(len(calls)==1,'exactly_one_new_morning_append',file=rel)
 if calls:calls[0].getparent().remove(calls[0])
 check(E.tostring(current,method='c14n')==E.tostring(prior,method='c14n'),'morning_change_only_append',file=rel)
check(all(sha(S/k)==v for k,v in manifest.items()),'inputs_unchanged_after_QA');report['status']='scoped_XML_range_conditional_QA_passed' if not report['errors'] else 'changes_required';report['scope']='Actual frozen XML/range/conditional QA; no PDF/HTML or whole batch/source acceptance.';report['counts']={k:len(v) for k,v in [('ranges',report['ranges']),('routes',report['routes'])]};report['checks']=dict(report['checks']);(Q/'range_conditional_qa_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':report['status'],'counts':report['counts'],'error_count':len(report['errors']),'first_errors':report['errors'][:8]},ensure_ascii=False,indent=2))
