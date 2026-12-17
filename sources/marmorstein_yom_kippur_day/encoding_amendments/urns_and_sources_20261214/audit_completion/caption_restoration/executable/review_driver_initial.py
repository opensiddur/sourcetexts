from pathlib import Path
from collections import Counter
from copy import deepcopy
import json,hashlib,logging,shutil
from lxml import etree as E
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.cache import XMLCache
R=Path.cwd();B=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/audit_completion_20261215/roles');C=B/'restoration_candidate';O=B/'restoration_executable_evidence';O.mkdir(exist_ok=True);P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');Q=O/'project';Q.mkdir(exist_ok=True);T='{http://www.tei-c.org/ns/1.0}';X='{http://www.w3.org/XML/1998/namespace}';N={'t':T[1:-1]};ROLE='urn:x-opensiddur:instruction:role/';load=lambda p:json.loads(Path(p).read_text());h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();logging.basicConfig(level=logging.ERROR);rep=load(C/'report.json');changed=set(rep['all_project_postimages']);owners={Path(p).parent.name for p in changed};inputs={str(P/p):h(P/p)for p in changed}|{str(C/'project'/p):h(C/'project'/p)for p in changed}
for d in P.iterdir():
 if not d.is_dir():continue
 q=Q/d.name
 if d.name in owners:
  q.mkdir(exist_ok=True)
  for p in d.iterdir():
   dest=q/p.name
   if not(dest.exists()or dest.is_symlink()):dest.symlink_to(p,target_is_directory=p.is_dir())
 elif not(q.exists()or q.is_symlink()):q.symlink_to(d,target_is_directory=True)
for path in changed:
 q=Q/path
 if q.is_symlink():q.unlink()
 q.write_bytes((C/'project'/path).read_bytes())
assert not(O/'baseline.db').exists();db=ReferenceDatabase(O/'baseline.db');count=0
for d in sorted(P.iterdir()):
 if not d.is_dir():continue
 for p in sorted(d.rglob('*.xml')):db.index_file(p,d.name,str(p.relative_to(d)));count+=1
assert not db.errors,db.errors;db.close();shutil.copyfile(O/'baseline.db',O/'candidate.db');db=ReferenceDatabase(O/'candidate.db')
for path in sorted(changed):db.sync_file(Path(path).name,Path(path).parent.name,Q)
assert not db.errors;print('INDEXED',count,flush=True)
# All563 newly defined role notes, preserving same-file repeated-caption occurrence.
selected=[]
for path in sorted(changed):
 r=E.parse(str(Q/path));old=Counter(E.tostring(n,method='c14n')for n in E.parse(str(P/path)).iter(T+'note')if n.get('corresp','').startswith(ROLE))
 for n in r.iter(T+'note'):
  if not n.get('corresp','').startswith(ROLE):continue
  sig=E.tostring(n,method='c14n')
  if old[sig]:old[sig]-=1;continue
  selected.append((path,r.getpath(n),n))
assert len(selected)==563
# Preserve44 already accepted joint captions in previously affected batch2 files.
joints=[]
records=load(B.parent/'batch_2/executable_evidence/retained_joint_captions.json')
for v in records:
 if not v['retained_joint_caption_count']:continue
 path=v['path'];r=E.parse(str(Q/path));ns=r.xpath('//t:note[@corresp="'+ROLE+'reader_and_congregation"]',namespaces=N);assert len(ns)==v['retained_joint_caption_count']
 for n in ns:joints.append((path,r.getpath(n),n))
assert len(joints)==44
foreign='independent_restored_caption_instructions-he';(Q/foreign).mkdir(exist_ok=True);f=E.Element(T+'TEI',nsmap={'tei':T[1:-1]});f.set(X+'lang','he');pp=E.SubElement(E.SubElement(E.SubElement(f,T+'text'),T+'body'),T+'p');roles=sorted({n.get('corresp')for _,_,n in selected+joints})
for role in roles:E.SubElement(pp,T+'note',type='description',corresp=role,facs='urn:synthetic:foreign').text='FOREIGN_'+role[len(ROLE):]
(Q/foreign/'labels.xml').write_bytes(E.tostring(f));db.sync_file('labels.xml',foreign,Q)
def display(note,reading):
 r=deepcopy(note)
 for c in list(r.iter(T+'choice')):
  if c.find(T+'abbr')is not None:
   keep=T+('abbr'if reading=='abbreviated'else'expan')
   for n in list(c):
    if n.tag!=keep:c.remove(n)
 return ''.join(r.itertext())
def compile_note(path,xpath,priority,reading):
 owner=Path(path).parent.name;s=LinearData(xml_cache=XMLCache(Q),project_priority=[owner],instruction_priority=priority,annotation_projects=[owner],abbreviation_reading=reading,defer_reader_settings=True);parts=ExternalCompilerProcessor(owner,Path(path).name,from_start=xpath,to_end=xpath,linear_data=s,reference_database=db).process();root=E.Element('review');root.extend(parts);notes=root.xpath('.//t:note',namespaces=N);assert len(notes)==1,(path,xpath,E.tostring(root));return notes[0]
checks=[]
for kind,items in [('new',selected),('existing_joint',joints)]:
 for i,(path,xpath,n)in enumerate(items):
  owner=Path(path).parent.name;row={'kind':kind,'path':path,'xpath':xpath,'role':n.get('corresp'),'compiles':[]}
  for mode,reading in [('own','abbreviated'),('own','expanded'),('foreign','abbreviated')]:
   out=compile_note(path,xpath,[owner,foreign]if mode=='own'else[foreign,owner],reading);actual=''.join(out.itertext());expected=display(n,reading)if mode=='own'else'FOREIGN_'+n.get('corresp')[len(ROLE):];assert actual==expected,(path,xpath,mode,reading,actual,expected)
   if mode=='own':assert out.get('facs')==n.get('facs')and out.get('type')==n.get('type')
   row['compiles'].append({'mode':mode,'reading':reading,'expected_text_exact':True,'text':actual,'facs':out.get('facs')})
  checks.append(row)
  if i%100==0:print(kind,i+1,'of',len(items),flush=True)
# Real target from caller repair remains resolvable in full current/overlay corpus.
scopes=load(C/'amendment/speaker_caption_scopes.json');target=next(v['reference_target']for d in scopes['documents']for v in d['bindings']if v['kind']=='extract_caller');resolver=UrnResolver(db);mapped=resolver.resolve(target);assert mapped;targetproof=[]
for m in mapped:
 s=LinearData(xml_cache=XMLCache(Q),project_priority=[m.project],instruction_priority=[m.project],annotation_projects=[m.project],defer_reader_settings=True);parts=ExternalCompilerProcessor(m.project,m.file_name,from_start=m.element_path,to_end=m.end_element_path,include_tail_after_end=m.end_includes_tail,linear_data=s,reference_database=db).process();root=E.Element('review');root.extend(parts);text=''.join(root.itertext());assert text.strip();targetproof.append({'mapping':m.model_dump(),'text':text,'XML':E.tostring(root,encoding='unicode'),'defer_reader_settings':True})
assert all(h(p)==v for p,v in inputs.items());(O/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n');(O/'caption_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n');(O/'caller_target.json').write_text(json.dumps(targetproof,ensure_ascii=False,indent=2)+'\n');db.close()
result={'status':'APPROVED_ACTUAL_RESTORATION_EXECUTABLE_RANGES','scope':'All563new caption providers +44existing joint captions, owneditionbothabbreviation readings and foreignsemanticinstructionpriority; exactexistingqualifiedAzLifnotcaller target. No optionalomission/fullbookacceptance.','full_current_corpus_XML_indexed':count,'new_caption_occurrences_compiled':563,'existing_joint_captions_compiled':44,'actual_caption_compiles':len(checks)*3,'per_caption_modes':['own_abbreviated','own_expanded','foreign_abbreviated'],'new_composite_IDs_all_exercised':[r['urn']for r in load(C/'registry/additions.json')],'own_literal_text_branches_facs_type_exact':True,'foreign_substitutions_keep_full_action_role_identity':True,'caller_target':target,'caller_target_mapping_compiles':len(targetproof),'input_drift':0,'private_databases':[str(O/'baseline.db'),str(O/'candidate.db')],'no_D_or_productionDB_access':True,'findings':[],'evidence_sha256':{str(p):h(p)for p in[Path(__file__),B/'restoration_actual_data_review.json',C/'report.json',O/'inputs.json',O/'caption_checks.json',O/'caller_target.json']},'runtime_sha256':{str(R/p):h(R/p)for p in['opensiddur/exporter/compiler.py','opensiddur/exporter/external_compiler.py','opensiddur/exporter/refdb.py','opensiddur/exporter/urn.py','opensiddur/exporter/linear.py']},'limits':['Bothreadingbranches are actuallycompiled, not inferredfromstaticchoiceXML.','Foreignlabels are reviewonlysyntheticproviders, not invented bookwords.','AzLifnotroute compiled withdeferred reader settings: provesactualqualifiedpointer/retainedconditionalcontent, not optional omittedroute.','563newcaptionnotes do not mean563source captions; two exactsplits expand561originalselectednotes. Existing44jointcaptions explicitlyretained.']};p=B/'restoration_executable_review.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('FINISHED',h(p),flush=True)
