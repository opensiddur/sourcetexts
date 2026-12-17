from pathlib import Path
from lxml import etree as E
import sys,json,copy,hashlib,logging,tarfile
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sys.path.insert(0,str(R))
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData,ConditionalSettingEntry,Undefined
from opensiddur.exporter.cache import XMLCache
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'torah_factoring_20261215';O=B/'executable_evidence';O.mkdir(exist_ok=True);(O/'compiled').mkdir(exist_ok=True);P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');D=C/'torah_replay_fixture_v1/projects/project';Q=O/'candidate_project';Q.mkdir(exist_ok=True)
T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';PN='{http://jewishliturgy.org/ns/processing}';X='{http://www.w3.org/XML/1998/namespace}';N={'tei':T[1:-1],'j':J[1:-1],'p':PN[1:-1]};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();norm=lambda s:' '.join(s.split());report=json.loads((B/'candidate/report.json').read_text());records=json.loads((C/'torah_wholework_review_20261215/review.json').read_text())['records'];owners={E.parse(str(B/'candidate/project'/r['path'])).getroot().get(X+'lang'):Path(r['path']).parent.name for r in records};frozen={}
# Freeze60candidatebytes; dependencies remain readonly fullcorpus links. No D/R database access.
for project in D.iterdir():
 dest=Q/project.name
 if project.name in owners.values():
  dest.mkdir(exist_ok=True)
  for p in project.iterdir():
   if not(Q/project.name/p.name).exists():(Q/project.name/p.name).symlink_to(p)
 elif not dest.exists():dest.symlink_to(project,target_is_directory=True)
for rel in report['postimage_c14n_sha256']:
 src=B/'candidate/project'/rel;dest=Q/rel
 if dest.is_symlink():dest.unlink()
 dest.write_bytes(src.read_bytes());frozen[str(src)]=sha(src)
old=ReferenceDatabase(O/'original.db');new=ReferenceDatabase(O/'candidate.db');logging.basicConfig(level=logging.ERROR)
for r in records:old.sync_file(Path(r['path']).name,Path(r['path']).parent.name,P)
for rel in report['postimage_c14n_sha256']:new.sync_file(Path(rel).name,Path(rel).parent.name,Q)
resolvers={'old':UrnResolver(old),'new':UrnResolver(new)}
def state(base,owner,route,en=None):
 s=LinearData(xml_cache=XMLCache(base),project_priority=[owner],parallel_projects=[en]if en else[])
 s.conditional_settings.append(ConditionalSettingEntry(declare_id='independent_review',fs_type='opensiddur:holiday-aggregate',feature_name='shabbat',value=Undefined if route=='unknown'else route=='true',source='init'));return s

def compile_range(which,owner,urn,route):
 q=resolvers[which].resolve(urn+'@'+owner);assert len(q)==1,(which,urn,owner,q);q=q[0];s=state(P if which=='old'else Q,owner,route);parts=ExternalCompilerProcessor(owner,q.file_name,from_start=q.element_path,to_end=q.end_element_path,include_tail_after_end=q.end_includes_tail,linear_data=s,reference_database=old if which=='old'else new).process();root=E.Element('review');root.extend(parts);return root,q

def text(root):
 r=copy.deepcopy(root)
 for n in r.xpath('.//tei:teiHeader|.//tei:standOff',namespaces=N):n.getparent().remove(n)
 for n in r.iter():
  if isinstance(n.tag,str)and n.tag in[T+'p',T+'l',T+'lg',T+'ab']:n.tail=(n.tail or'')+' '
 return norm(''.join(r.itertext()))

def semantic(root):
 pos=0;events=[]
 def walk(n):
  nonlocal pos
  if not isinstance(n.tag,str)or n.tag in[T+'teiHeader',T+'standOff']:return
  local=E.QName(n).localname
  if (n.tag.startswith(J)and local!='transclude')or n.tag in[T+'fs',T+'f',T+'binary',T+'numeric',T+'symbol',T+'string',T+'vAlt',T+'vNot']:events.append({'tag':local,'position':pos,'attributes':sorted((k,v)for k,v in n.attrib.items()if k not in[X+'id','target'])})
  if n.text:pos+=len(''.join(n.text.split()))
  for c in n:
   walk(c)
   if c.tail:pos+=len(''.join(c.tail.split()))
 walk(root);return events
checks=[];findings=[];expected={}
for route in['true','false','unknown']:
 for i,r in enumerate(records):
  owner=Path(r['path']).parent.name;lang=E.parse(str(P/r['path'])).getroot().get(X+'lang');baseline,bq=compile_range('old',owner,r['canonical_urn'],route);want=text(baseline);expected[(r['canonical_urn'],lang,route)]=want
  baseline_sem=semantic(baseline)
  refs={'canonical':r['canonical_urn'],'structural-root':r['structural_root'],'structural-stanza':r['structural_root']+'/stanza_1','structural-part':r['full_scope_part']}
  for kind,u in refs.items():
   candidate,q=compile_range('new',owner,u,route);actual=text(candidate);sem=semantic(candidate);allowed_title=(lang=='en'and r['path']in [x['old']for x in report['title_moves']]);sem_equal=sem==baseline_sem
   # Approved title cleanup removes only divineName semantics; control-position offsets remain equal.
   if allowed_title:sem_equal=sem==baseline_sem  # Existing P already contains the approved title cleanup; no semantic exemption.
   ok=actual==want and sem_equal;rec={'work':r['canonical_urn'],'language':lang,'route':route,'kind':kind,'urn':u,'resolution':q.model_dump(),'exact_normalized_words':actual==want,'semantic_controls_and_positions_equal':sem_equal,'approved_title_cleanup':allowed_title,'actual_text':actual,'baseline_text':want};checks.append(rec)
   f=O/'compiled'/f'{i:02}_{lang}_{route}_{kind}.xml';f.write_bytes(E.tostring(candidate,encoding='utf-8'));rec['compiled_path']=str(f);rec['compiled_sha256']=sha(f)
   if not ok:findings.append(rec)
print('range checks',len(checks),'findings',len(findings),flush=True)
# Third project provides no edition-localIDs. Its15calls must pair solely on canonical roots.
pairs=[]
for route in['true','false','unknown']:
 s=state(Q,owners['he'],route,owners['en']);fixture=copy.deepcopy(E.parse(str(Q/owners['he']/'index.xml')));root=fixture.getroot();root.set(X+'lang','he')
 for n in root.findall('.//'+T+'idno'):n.text='urn:x-opensiddur:text:review:torah_wholeworks'
 body=root.find(T+'text');body.clear();body=E.SubElement(body,T+'body');div=E.SubElement(body,T+'div');works=sorted({r['canonical_urn']for r in records})
 for w in works:E.SubElement(div,J+'transclude',target=w)
 ghost='independent_torah_review-he';s.xml_cache.cache[(Q,ghost,'spine.xml')]=fixture;s.xml_cache.cache[(Q,ghost,'index.xml')]=fixture
 compiled=ExternalCompilerProcessor(ghost,'spine.xml',linear_data=s,reference_database=new).process()[0];f=O/'compiled'/f'third_project_{route}.xml';f.write_bytes(E.tostring(compiled,encoding='utf-8'))
 calls=compiled.xpath('.//p:transclude[@target]',namespaces=N);assert len(calls)==15
 for call,w in zip(calls,works):
  assert call.get('target')==w
  cols={role:norm(' '.join(text(x)for x in call.xpath('.//p:parallelItem[@role=$role]',namespaces=N,role=role)))for role in['primary','parallel']};ok=cols['primary']==expected[(w,'he',route)]and cols['parallel']==expected[(w,'en',route)];rec={'work':w,'route':route,'primary':cols['primary'],'parallel':cols['parallel'],'exact_words_align_independent_of_localIDs':ok,'third_project':ghost};pairs.append(rec)
  if not ok:findings.append(rec)
print('thirdproject',len(pairs),'totalfindings',len(findings),flush=True)
# Check no partial/adapted quote attribution was promoted to a wholeBible provider.
quote_checks=[]
for r in records:
 path=Q/r['proposed_provider_path'];tree=E.parse(str(path));newclaims=[n.get('corresp')for n in tree.xpath('//*[@corresp]')if n.get('corresp','').startswith('urn:x-opensiddur:text:bible:')];assert not newclaims,(path,newclaims)
 for q in r['quote_contexts']:
  if q.get('bounded_span_source'):assert tree.xpath('//*[@source=$u]',u=q['bounded_span_source']),(path,q)
 quote_checks.append({'provider':str(path),'new_Bible_corresp_claims':newclaims,'bounded_source_attributes_retained':True})
# Petitionwords andallsemanticcontrols are not normalized/substituted duringfactoring.
rulers=[c for c in checks if c['work']=='urn:x-opensiddur:text:prayer:hanoten_teshuah'];assert all(c['exact_normalized_words']and c['semantic_controls_and_positions_equal']for c in rulers)
assert all(sha(Path(k))==v for k,v in frozen.items())
for r in records:assert sha(P/r['path'])==r['sha256']
(O/'range_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n');(O/'third_project_alignment.json').write_text(json.dumps(pairs,ensure_ascii=False,indent=2)+'\n');(O/'quote_checks.json').write_text(json.dumps(quote_checks,ensure_ascii=False,indent=2)+'\n')
inputs=[B/'candidate/report.json',C/'torah_wholework_review_20261215/review.json',Path(__file__),O/'range_checks.json',O/'third_project_alignment.json',O/'quote_checks.json'];manifest={'files':[{'path':str(p),'sha256':sha(p)}for p in inputs],'candidate_sources':frozen,'original_sources':{str(P/r['path']):r['sha256']for r in records}};(O/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
result={'status':'APPROVED_EXECUTABLE_RANGES_AND_ALIGNMENT'if not findings else'CHANGES_REQUIRED','decision':'approved'if not findings else'changes_required','reviewer':'Independent Codex child f3_parallel_html, GPT-6 inherited runtime; exactservedIDnotexposed','external_model_calls':0,'private_databases':[str(O/'original.db'),str(O/'candidate.db')],'no_R_or_D_replay_DB_access':True,'production_mutations':False,'canonical_wholeworks':15,'languages':2,'selected_range_checks':len(checks),'references_per_witness':['canonical','structural-root','structural-stanza','structural-part'],'calendar_routes':['Shabbattrue','Shabbatfalse','Shabbatunknown'],'all_words_and_semantic_controls_exact':not findings,'third_project_pairs':len(pairs),'all_third_project_canonical_calls_align':all(x['exact_words_align_independent_of_localIDs']for x in pairs),'no_Bible_quotes_promoted':True,'ruler_petition_unchanged':True,'typed_feature_controls_and_positions_compared':True,'findings':findings,'visual_acceptance':False,'scope':'Executable directrange+thirdprojectparallelcompiler only; PDF/HTMLvisual review separate.','manifest':{'path':str(O/'manifest.json'),'sha256':sha(O/'manifest.json')}};(B/'executable_review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':result['status'],'findings':len(findings),'review':str(B/'executable_review.json'),'sha256':sha(B/'executable_review.json')}),flush=True)
