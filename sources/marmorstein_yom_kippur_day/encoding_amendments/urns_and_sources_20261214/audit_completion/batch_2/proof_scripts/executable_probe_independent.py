from pathlib import Path
from lxml import etree as E
import json,hashlib,copy,sys,logging
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sys.path.insert(0,str(R))
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver,ResolvedUrn
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.cache import XMLCache
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_2';O=B/'executable_evidence';Q=O/'candidate_project';P=R.parent.parent/'marmorstein-yom-kippur-day-projects/master/project';T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';X='{http://www.w3.org/XML/1998/namespace}';N={'t':T[1:-1],'j':J[1:-1]};load=lambda p:json.loads(Path(p).read_text());h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();norm=lambda s:' '.join(s.split());Q.mkdir(exist_ok=True);(O/'compiled').mkdir(exist_ok=True);logging.basicConfig(level=logging.ERROR)
report=load(B/'candidate/report.json');sources=load(B/'candidate/amendment/scripture_ownership.json');captions=load(B/'candidate/amendment/speaker_captions.json');changed=set(report['postimage_c14n_sha256']);owners={Path(p).parent.name for p in changed}
for project in P.iterdir():
 q=Q/project.name
 if project.name in owners:
  q.mkdir(exist_ok=True)
  for p in project.iterdir():
   if not(q/p.name).exists():(q/p.name).symlink_to(p)
 elif not q.exists():q.symlink_to(project,target_is_directory=True)
frozen={}
for rel in changed:
 p=B/'candidate/project'/rel;q=Q/rel
 if q.is_symlink():q.unlink()
 q.write_bytes(p.read_bytes());frozen[str(p)]=h(p)
originals={str(P/rel):h(P/rel) for rel in changed};dbs={k:ReferenceDatabase(O/(k+'.db'))for k in ['original','candidate']};bases={'original':P,'candidate':Q}
for kind,db in dbs.items():
 for rel in sorted(changed):db.sync_file(Path(rel).name,Path(rel).parent.name,bases[kind])
res={k:UrnResolver(d) for k,d in dbs.items()}
def state(base,owner,instructions=None):return LinearData(xml_cache=XMLCache(base),project_priority=[owner],instruction_priority=instructions or[owner],annotation_projects=[owner])
def compile_mapping(kind,owner,mapping):
 s=state(bases[kind],owner);parts=ExternalCompilerProcessor(owner,mapping.file_name,from_start=mapping.element_path,to_end=mapping.end_element_path,include_tail_after_end=mapping.end_includes_tail,linear_data=s,reference_database=dbs[kind]).process();root=E.Element('review');root.extend(parts);return root

def words(root):
 r=copy.deepcopy(root)
 for n in r.xpath('.//t:teiHeader|.//t:standOff',namespaces=N):n.getparent().remove(n)
 for n in r.iter():
  if n.tag in{T+'p',T+'l',T+'lg',T+'ab'}:n.tail=(n.tail or'')+' '
 return norm(''.join(r.itertext()))
def semantics(root):
 pos=0;out=[]
 def walk(n):
  nonlocal pos
  if not isinstance(n.tag,str)or n.tag in{T+'teiHeader',T+'standOff'}:return
  if n.tag.startswith(J)or n.tag in{T+'note',T+'pb',T+'choice',T+'sic',T+'corr',T+'orig',T+'reg',T+'fs',T+'f',T+'symbol',T+'string',T+'binary',T+'numeric'}:out.append((n.tag,pos,sorted((k,v)for k,v in n.attrib.items()if k not in{X+'id','target'})))
  if n.text:pos+=len(''.join(n.text.split()))
  for c in n:
   walk(c)
   if c.tail:pos+=len(''.join(c.tail.split()))
 walk(root);return out
ranges=[];findings=[]
for doc in sources['documents']:
 rel=Path(doc['path']);owner=rel.parent.name;a=E.parse(str(P/rel));b=E.parse(str(Q/rel));uris=sorted(set(u for n in a.iter()for u in n.get('corresp','').split()if u.startswith('urn:x-opensiddur:text:bible:')))
 publication=a.findtext('.//'+T+'publicationStmt/'+T+'idno')or''
 if publication.startswith('urn:x-opensiddur:text:bible:'):uris=sorted(set(uris+[publication.partition('@')[0]]))
 for uri in uris:
  mappings={}
  for kind in dbs:
   mapped=[]
   for m in res[kind].resolve_range(uri+'@'+owner):
    if hasattr(m,'start'):
     if m.start.file_name!=rel.name or m.end.file_name!=rel.name:continue
     m=ResolvedUrn(project=m.start.project,file_name=m.start.file_name,urn=uri,element_path=m.start.element_path,end_element_path=m.end.end_element_path,end_includes_tail=m.end.end_includes_tail)
    if m.file_name==rel.name:mapped.append(m)
   mappings[kind]=mapped
  assert mappings['original'] and len(mappings['original'])==len(mappings['candidate']),(rel,uri,mappings)
  for index,(old,new)in enumerate(zip(mappings['original'],mappings['candidate'],strict=True)):
   before=compile_mapping('original',owner,old);after=compile_mapping('candidate',owner,new);same=words(before)==words(after)and semantics(before)==semantics(after);row={'path':str(rel),'uri':uri,'mapping_index':index,'words_equal':words(before)==words(after),'Names_conditions_notes_PBs_choices_equal':semantics(before)==semantics(after),'original_mapping':old.model_dump(),'candidate_mapping':new.model_dump(),'text':words(after)};ranges.append(row)
   if not same:findings.append(row)
print('ranges',len(ranges),'findings',len(findings),flush=True)
# Compare allaffected raw bodies after stripping onlyreviewedsource/quotation associations.
for doc in sources['documents']:
 a=E.parse(str(P/doc['path'])).getroot();b=E.parse(str(Q/doc['path'])).getroot();nodes=list(a.iter())
 for bind in doc['bindings']:
  n=nodes[bind['element']];assert n.get('source')==bind['source'];del n.attrib['source']
  if n.get('type')=='quotation':del n.attrib['type']
 assert E.tostring(a,method='c14n')==E.tostring(b,method='c14n'),doc['path']
# Foreign reusableinstructions distinguish all3delivery/action children.
foreign='independent_composite_instructions-he';(Q/foreign).mkdir(exist_ok=True);f=E.Element(T+'TEI',nsmap={'tei':T[1:-1]});f.set(X+'lang','he');p=E.SubElement(E.SubElement(E.SubElement(f,T+'text'),T+'body'),T+'p');roles={'urn:x-opensiddur:instruction:role/reader','urn:x-opensiddur:instruction:role/reader_and_congregation'}
for doc in captions['documents']:
 for bind in doc['bindings']:
  if bind['attribute']=='corresp':roles.add(bind['after']);roles.add(bind['before'])
for role in sorted(roles):E.SubElement(p,T+'note',type='description',corresp=role,facs='urn:foreign:'+role.rsplit('/',1)[-1]).text='FOREIGN_'+role.partition('role/')[2]
(Q/foreign/'labels.xml').write_bytes(E.tostring(f))
for db in dbs.values():db.sync_file('labels.xml',foreign,Q)
def display(n):
 r=copy.deepcopy(n)
 for c in r.findall('.//'+T+'choice'):
  if c.find(T+'abbr')is not None:
   for x in list(c):
    if x.tag==T+'expan':c.remove(x)
 return ''.join(r.itertext())
caption_checks=[]
for doc in captions['documents']:
 rel=Path(doc['path']);a=E.parse(str(P/rel));b=E.parse(str(Q/rel));aa=list(a.getroot().iter());bb=list(b.getroot().iter())
 for bind in doc['bindings']:
  old,new=aa[bind['element']],bb[bind['element']]
  if old.get(bind['attribute'])==new.get(bind['attribute']):continue
  assert bind['attribute']=='corresp'and old.get('corresp')==bind['before']and new.get('corresp')==bind['after'];assert ''.join(old.itertext())==''.join(new.itertext())and old.get('facs')==new.get('facs');row={'path':str(rel),'ordinal':bind['element'],'before':bind['before'],'after':bind['after'],'priority_compiles':[]}
  for kind,node,tree in [('original',old,a),('candidate',new,b)]:
   for mode,priority in [('own',[rel.parent.name,foreign]),('foreign',[foreign,rel.parent.name])]:
    s=state(bases[kind],rel.parent.name,priority);s.xml_cache.cache[(bases[kind],foreign,'labels.xml')]=E.ElementTree(f);path=tree.getpath(node);parts=ExternalCompilerProcessor(rel.parent.name,rel.name,from_start=path,to_end=path,linear_data=s,reference_database=dbs[kind]).process();root=E.Element('review');root.extend(parts);notes=root.xpath('.//t:note',namespaces=N);assert len(notes)==1;(actual,)=notes;text=''.join(actual.itertext());expected=display(node)if mode=='own'else'FOREIGN_'+node.get('corresp').partition('role/')[2];assert text==expected,(rel,kind,mode,text,expected)
    if mode=='own':assert actual.get('facs')==node.get('facs')and actual.get('type')==node.get('type')
    row['priority_compiles'].append({'phase':kind,'mode':mode,'text':text,'exact':True,'facs':actual.get('facs')})
  caption_checks.append(row)
assert len(caption_checks)==24,len(caption_checks)
# Sharedjointcaptions remain present, notunmappedordeleted.
shared=[]
for rel in changed:
 a=E.parse(str(P/rel));b=E.parse(str(Q/rel));x=a.xpath('//t:note[@corresp="urn:x-opensiddur:instruction:role/reader_and_congregation"]',namespaces=N);y=b.xpath('//t:note[@corresp="urn:x-opensiddur:instruction:role/reader_and_congregation"]',namespaces=N);assert [E.tostring(n,method='c14n')for n in x]==[E.tostring(n,method='c14n')for n in y];shared.append({'path':rel,'retained_joint_caption_count':len(x)})
assert all(h(Path(p))==v for p,v in originals.items())and all(h(Path(p))==v for p,v in frozen.items())
for n,d in [('range_checks.json',ranges),('caption_priority_checks.json',caption_checks),('retained_joint_captions.json',shared)]:(O/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
evidence=[Path(__file__),B/'candidate/report.json',B/'candidate/amendment/scripture_ownership.json',B/'candidate/amendment/speaker_captions.json',O/'range_checks.json',O/'caption_priority_checks.json',O/'retained_joint_captions.json'];result={'status':'APPROVED_EXECUTABLE_RANGES_AND_CAPTIONS'if not findings else'CHANGES_REQUIRED','decision':'approved'if not findings else'changes_required','scope':'28Biblefiles canonicalchapter/verse/wholepublication ranges +24compositecaption actualcompilerselection; no replay/PDFHTMLacceptance.','private_databases':[str(O/'original.db'),str(O/'candidate.db')],'no_production_or_D_database_access':True,'canonical_range_checks':len(ranges),'all_words_Names_conditions_notes_PBs_choices_equal':not findings,'raw41_candidate_source_capsule_changes_bound':True,'raw28Scripturefiles_exact_after_only676sources_and334types':True,'caption_retargets':len(caption_checks),'caption_private_compiles':sum(len(r['priority_compiles'])for r in caption_checks),'own_caption_text_facs_type_preserved':True,'foreign_composite_action_preserved':True,'reusable_joint_caption_count_retained':sum(r['retained_joint_caption_count']for r in shared),'new_instruction_children':['reader/aloud','reader/concludes','reader/prompts'],'findings':findings,'candidate_input_sha256':frozen,'original_input_sha256':originals,'evidence_sha256':{str(p):h(p)for p in evidence},'limits':['Scopewords normalized for comparison; raw28files exactexceptexplicitattributeoperations independently checked.','Foreignprovider examples are synthetic review-only instructions, not neweditionwords.','No newreading/pointing or fullvolumeacceptance.']};(B/'executable_review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('captions',len(caption_checks),'review',h(B/'executable_review.json'),flush=True)
