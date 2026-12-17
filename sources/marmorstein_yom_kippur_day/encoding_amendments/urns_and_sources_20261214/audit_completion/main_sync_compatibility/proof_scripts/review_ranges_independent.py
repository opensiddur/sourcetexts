from pathlib import Path
from lxml import etree as E
import json,hashlib,copy,logging,shutil,sys,re,time
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sys.path.insert(0,str(R))
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver,ResolvedUrn
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.compiler import CompilerProcessor
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.cache import XMLCache
B=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/audit_completion_20261215/main_sync_compatibility');O=B/'independent_executable';C=B/'candidate';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');Q=O/'project';O.mkdir(exist_ok=True);Q.mkdir(exist_ok=True);logging.basicConfig(level=logging.ERROR)
T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';X='{http://www.w3.org/XML/1998/namespace}';N={'t':T[1:-1],'j':J[1:-1]};sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes());norm=lambda s:' '.join(s.split());load=lambda p:json.loads(p.read_text());old='urn:x-opensiddur:text:siddur:yom_kippur/daytime/maariv';new=old.replace('/maariv','/arvit');docs=load(C/'amendment/structural_references.json')['documents'];changed={d['path']for d in docs};owner=Path(next(iter(changed))).parent.name
for d in P.iterdir():
 if not d.is_dir():continue
 dest=Q/d.name
 if d.name==owner:
  dest.mkdir(exist_ok=True)
  for p in d.iterdir():
   q=dest/p.name
   if q.exists()or q.is_symlink():continue
   q.symlink_to(p,target_is_directory=p.is_dir())
 elif not(dest.exists()or dest.is_symlink()):dest.symlink_to(d,target_is_directory=True)
for rel in changed:
 q=Q/rel
 if q.is_symlink():q.unlink()
 q.write_bytes((C/'project'/rel).read_bytes())
inputs={str(P/r):h(P/r)for r in changed}|{str(C/'project'/r):h(C/'project'/r)for r in changed};(O/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
# Both DBs are newly created here; never copy/use R's production/default database.
for name in ['baseline.db','candidate.db']:
 assert not(O/name).exists(),name
base=ReferenceDatabase(O/'baseline.db');count=0
for d in sorted(P.iterdir()):
 if not d.is_dir():continue
 for p in sorted(d.rglob('*.xml')):
  base.index_file(p,d.name,str(p.relative_to(d)));count+=1
 if count%200<10:print('indexed',count,flush=True)
assert not base.errors,base.errors
base.close();shutil.copyfile(O/'baseline.db',O/'candidate.db');dbs={'baseline':ReferenceDatabase(O/'baseline.db'),'candidate':ReferenceDatabase(O/'candidate.db')};bases={'baseline':P,'candidate':Q}
for rel in sorted(changed):dbs['candidate'].sync_file(Path(rel).name,owner,Q)
assert not dbs['candidate'].errors
resolvers={k:UrnResolver(v)for k,v in dbs.items()}
print('ALL_INDEXED',count,flush=True)
def state(kind):return LinearData(xml_cache=XMLCache(bases[kind]),project_priority=[owner],instruction_priority=[owner],annotation_projects=[owner],defer_reader_settings=True)
def compile_map(kind,m):
 s=state(kind);p=ExternalCompilerProcessor(m.project,m.file_name,from_start=m.element_path,to_end=m.end_element_path,include_tail_after_end=m.end_includes_tail,linear_data=s,reference_database=dbs[kind]);out=p.process();r=E.Element('review')
 for n in out:
  if isinstance(n,str):r.text=(r.text or'')+n
  elif n is not None:r.append(n)
 return r

def words(r):
 r=copy.deepcopy(r)
 for n in r.xpath('.//t:teiHeader|.//t:standOff',namespaces=N):n.getparent().remove(n)
 for n in r.iter():
  if n.tag in {T+'p',T+'l',T+'lg',T+'ab'}:n.tail=(n.tail or'')+' '
 return norm(''.join(r.itertext()))
def semantic(r):
 # Match exact Names, quoted sources, condition/settings, choices, notes and pages;
 # exporter bookkeeping attributes are not source words or semantic controls.
 out=[];pos=0
 def walk(n):
  nonlocal pos
  if not isinstance(n.tag,str):return
  attrs={k:v.replace(old,new)for k,v in n.attrib.items()if not k.startswith('{http://jewishliturgy.org/ns/jlptei/processor}')}
  if n.tag.startswith(J)or n.tag in{T+'note',T+'pb',T+'choice',T+'sic',T+'corr',T+'orig',T+'reg',T+'fs',T+'f',T+'symbol',T+'string',T+'binary',T+'numeric',T+'seg'}:out.append((n.tag,pos,sorted(attrs.items())))
  if n.text:pos+=len(''.join(n.text.split()))
  for c in n:
   walk(c)
   if c.tail:pos+=len(''.join(c.tail.split()))
 walk(r);return out
checks=[];errors=[];todo=[]
for doc in docs:
 rel=doc['path'];r=E.parse(str(P/rel));uris=sorted({u for n in r.iter()for u in n.get('corresp','').split()if u==old or u.startswith(old+'/')})
 for u in uris:todo.append((rel,u))
for idx,(rel,u)in enumerate(todo):
 v=u.replace(old,new);a=[m for m in resolvers['baseline'].resolve(u+'@'+owner)if m.file_name==Path(rel).name];b=[m for m in resolvers['candidate'].resolve(v+'@'+owner)if m.file_name==Path(rel).name]
 assert a and len(a)==len(b),(rel,u,len(a),len(b))
 for x,y in zip(a,b,strict=True):
  assert x.element_path==y.element_path and x.end_element_path==y.end_element_path and x.end_includes_tail==y.end_includes_tail,(rel,u)
  try:
   before=compile_map('baseline',x);after=compile_map('candidate',y);same=words(before)==words(after);sem=semantic(before)==semantic(after);row={'path':rel,'before_urn':u,'after_urn':v,'before_mapping':x.model_dump(),'after_mapping':y.model_dump(),'words_equal':same,'semantic_controls_Names_pages_notes_choices_equal':sem,'text':words(after),'text_sha256':sha(words(after).encode())};checks.append(row)
   if not same or not sem:errors.append(row)
  except Exception as exc:errors.append({'path':rel,'before_urn':u,'exception':repr(exc)})
 if idx%30==0:print('ranges',idx+1,'of',len(todo),'errors',len(errors),flush=True)
# Actual call targets: include qualified and unqualified neutral-host transclusions;
# no xml:lang is supplied on the call or body to mask a lost-language/missing-text failure.
targets=sorted({n.get('target')for d in docs for n in E.parse(str(P/d['path'])).iter()if old in n.get('target','')})
calls=[];host='independent_compatibility_call_host'
for i,target in enumerate(targets):
 for qualified in [True,False]:
  canonical=target if qualified else target.split('@')[0]
  outputs={}
  for kind in ['baseline','candidate']:
   value=canonical if kind=='baseline'else canonical.replace(old,new);r=E.Element(T+'TEI',nsmap={'tei':T[1:-1],'j':J[1:-1]});r.set(X+'lang','he');b=E.SubElement(E.SubElement(r,T+'text'),T+'body');p=E.SubElement(b,T+'p');E.SubElement(p,J+'transclude',target=value,type='external');s=state(kind);s.xml_cache.cache[(bases[kind],host,'call.xml')]=E.ElementTree(r)
   try:out=CompilerProcessor(host,'call.xml',linear_data=s,reference_database=dbs[kind]).process();outputs[kind]=out
   except Exception as exc:outputs[kind]=exc
  if any(isinstance(x,Exception)for x in outputs.values()):errors.append({'target':target,'qualified':qualified,'exceptions':{k:repr(v)for k,v in outputs.items()if isinstance(v,Exception)}});continue
  a,b=outputs['baseline'],outputs['candidate'];wa,wb=words(a),words(b);same=wa==wb;sem=semantic(a)==semantic(b);row={'target':target,'qualified':qualified,'words_equal':same,'semantic_equal':sem,'before_nonempty':bool(wa),'after_nonempty':bool(wb),'text_sha256':sha(wb.encode()),'text':wb};calls.append(row)
  if not same or not sem or bool(wa)!=bool(wb):errors.append(row)
 print('calls',i+1,'of',len(targets),'errors',len(errors),flush=True)
assert all(h(Path(p))==v for p,v in inputs.items()),'input drift'
for n,obj in [('range_checks.json',checks),('call_checks.json',calls),('findings.json',errors)]: (O/n).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
result={'status':'APPROVED_ACTUAL_COMPILER_RANGES_AND_CALLS'if not errors else'CHANGES_REQUIRED','decision':'approved'if not errors else'changes_required','scope':'Exact current compiler ranges for every renamed HE correspondence plus every renamed actual call target with qualified and unqualified neutral callers. No production DB, source or code edits. Not full replay/PDFHTML acceptance.','indexed_full_project_XML_files':count,'private_databases':[str(O/'baseline.db'),str(O/'candidate.db')],'actual_mapping_compiles':len(checks)*2,'range_checks':len(checks),'actual_target_count':len(targets),'call_checks':len(calls),'actual_neutral_host_call_compiles':len(calls)*2,'all_range_words_equal':all(x['words_equal']for x in checks),'all_range_semantics_equal':all(x['semantic_controls_Names_pages_notes_choices_equal']for x in checks),'missing_text_failures':len([x for x in calls if x['before_nonempty']and not x['after_nonempty']]),'findings':errors,'evidence_sha256':{str(p):h(p)for p in [Path(__file__),B/'actual_data_review.json',C/'report.json',C/'amendment/structural_references.json',O/'inputs.json',O/'range_checks.json',O/'call_checks.json',O/'findings.json']},'source_before_after_inputs_unchanged':True,'limits':['The26registry context restorations do not change XML or content; actual per-emission resolution is separately checked by registry/data review.','Compiler settings defer reader settings and retain conditional semantics. No forced language is added to transclusions or body.','No canonical/poem source identity normalization is applied; legacy genre files0.']};(B/'executable_review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('FINISHED',result['status'],'ranges',len(checks),'calls',len(calls),'errors',len(errors),flush=True)
for db in dbs.values():db.close()
