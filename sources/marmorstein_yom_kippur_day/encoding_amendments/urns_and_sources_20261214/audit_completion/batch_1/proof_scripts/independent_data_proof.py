from pathlib import Path
from lxml import etree as E
import json,hashlib,copy,tarfile,collections
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_1';D=B/'candidate';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214');specfile=C/'audit_completion_20261215/ownership/approved_14_whole_work_records.json';spec=json.loads(specfile.read_text());rolesfile=C/'audit_completion_20261215/roles/role_semantic_review.json';roles=json.loads(rolesfile.read_text());stage=json.loads((D/'report.json').read_text());T='http://www.tei-c.org/ns/1.0';J='http://jewishliturgy.org/ns/jlptei/2';ns={'tei':T,'j':J};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();c14=lambda e:E.tostring(e,method='c14n',exclusive=True);dh=lambda e:hashlib.sha256(E.tostring(e,method='c14n')).hexdigest();word=lambda e:' '.join(''.join(e.itertext()).split());proof=[];expectedpaths=set();oldpaths=set();allquotes=set();workset={r['work']for r in spec['specifications']}
def remove(e):
 par=e.getparent();prev=e.getprevious()
 if e.tail:
  if prev is None:par.text=(par.text or '')+e.tail
  else:prev.tail=(prev.tail or '')+e.tail
 par.remove(e)
for s in spec['specifications']:
 for lang,x in s['callers'].items():
  path=x['path'];target=s['providers'][lang]['path'];assert not(P/target).exists();original=E.parse(str(P/path)).getroot();assert dh(original)==x['before_c14n_sha256'];pure=E.parse(str(D/'project'/target)).getroot();wrapper=E.parse(str(D/'project'/path)).getroot();oi=original.find('.//tei:body/tei:div/tei:div',ns);ni=pure.find('.//tei:body/tei:div',ns);assert oi.get('corresp')==ni.get('corresp')==s['work'];exp=copy.deepcopy(oi)
  for e in list(exp.iter('{'+T+'}milestone')):
   if e.get('unit')in ['stanza','prayer-part']and(not e.get('corresp')or e.get('corresp')in [x['source_group'],x['source_part']]):remove(e)
   elif e.get('corresp')in x['quote_corresp']:e.attrib.pop('corresp')
  assert c14(exp)==c14(ni),path+' body';assert word(oi)==word(ni);allquotes.update(x['quote_corresp']);oh=copy.deepcopy(original.find('tei:teiHeader',ns));ph=pure.find('tei:teiHeader',ns);oh.find('.//tei:publicationStmt/tei:idno',ns).text=s['work']+'@'+path.split('/')[0];assert c14(oh)==c14(ph);assert c14(original.find('tei:teiHeader',ns))==c14(wrapper.find('tei:teiHeader',ns));wb=wrapper.find('.//tei:body',ns);assert not word(wb);outer=wb[0];assert outer.get('corresp')==x['structural_root'];calls=wb.findall('.//j:transclude',ns);assert len(calls)==1 and calls[0].get('target')==s['work']+'@'+path.split('/')[0]and calls[0].get('type')=='external';assert [dict(m.attrib)for m in oi.iter('{'+T+'}milestone')if m.get('unit')in ['stanza','prayer-part']]==[dict(m.attrib)for m in wb.iter('{'+T+'}milestone')];assert not ni.xpath('.//*[@corresp[starts-with(.,"urn:x-opensiddur:text:siddur:")]]',namespaces=ns)
  expectedpaths.update([path,target]);oldpaths.add(path);proof.append({'caller':path,'provider':target,'before_sha256':sha(P/path),'after_caller_sha256':sha(D/'project'/path),'after_provider_sha256':sha(D/'project'/target),'exact_expected_subtree':True,'all_names_sources_words_conditions_choices_pages_exact':True,'header_only_publicationidentity_changed':True,'caller_wordless_with_exactoriginalmarkers':True})
captionops=roles['approved_exact_role_corrections']+roles['approved_exact_type_corrections'];byfile=collections.defaultdict(list)
for r in captionops:byfile[r['path'].removeprefix('project/')].append(r)
cap=[]
for path,rs in byfile.items():
 before=E.parse(str(P/path)).getroot();expected=copy.deepcopy(before);actual=E.parse(str(D/'project'/path)).getroot()
 for r in rs:
  assert sha(P/path)==r['sha256'];node=expected.xpath(r['xpath'],namespaces=ns);assert len(node)==1;op=r['operation'];assert node[0].get(op['attribute'])==op['before'];node[0].set(op['attribute'],op['after'])
 assert c14(expected)==c14(actual);rolesbefore=before.xpath('//tei:note[starts-with(@corresp,"urn:x-opensiddur:instruction:role/")]',namespaces=ns);rolesafter=actual.xpath('//tei:note[starts-with(@corresp,"urn:x-opensiddur:instruction:role/")]',namespaces=ns);assert len(rolesbefore)==len(rolesafter);cap.append({'path':path,'before_sha256':sha(P/path),'after_sha256':sha(D/'project'/path),'operations':len(rs),'exact_expected_attribute_only_delta':True,'reusable_roles_before':len(rolesbefore),'reusable_roles_after':len(rolesafter)});expectedpaths.add(path);oldpaths.add(path)
actualpaths={str(p.relative_to(D/'project'))for p in(D/'project').glob('*/*.xml')};assert actualpaths==expectedpaths and len(actualpaths)==58;retired={r['urn']for r in stage['retired_registry_records']};oldreg={r['urn']:r for r in map(json.loads,(R/'specs/urn_registry/siddur.jsonl').read_text().splitlines())};newreg={r['urn']:r for r in map(json.loads,(D/'registry/siddur.jsonl').read_text().splitlines())};assert set(oldreg)-set(newreg)==retired and not set(newreg)-set(oldreg);assert all(oldreg[u]==newreg[u]for u in newreg);assert all(q in retired for q in allquotes);allfiles={str(p.relative_to(P)):p for p in P.glob('*/*.xml')};allfiles.update({str(p.relative_to(D/'project')):p for p in(D/'project').glob('*/*.xml')});incoming=[];defs={}
for path,p in allfiles.items():
 try:t=E.parse(str(p))
 except E.XMLSyntaxError:continue
 for e in t.iter():
  for k,v in e.attrib.items():
   for token in v.split():
    base=token.split('@')[0].split('#')[0]
    if base in retired:incoming.append({'path':path,'attribute':k,'value':v})
    if k=='corresp'and base in workset:defs.setdefault((path.split('/')[0],base),[]).append(path)
assert not incoming
for s in spec['specifications']:
 for lang,x in s['providers'].items():assert defs[(x['path'].split('/')[0],s['work'])]==[x['path']]
titlefile=S/'divine_title_policy/cleanup.json';titles=json.loads(titlefile.read_text());assert not expectedpaths&{r['path']for r in titles['documents']};assert not(D/'amendment/divine_title_policy').exists();oldman=json.loads((S/'managed_outputs.json').read_text());newman=json.loads((D/'amendment/managed_outputs.json').read_text());assert set(newman['managed_xml'])-set(oldman['managed_xml'])==expectedpaths-oldpaths;assert not set(oldman['managed_xml'])-set(newman['managed_xml']);ledger=[]
for path in set(oldman['accepted_c14n_sha256'])|set(newman['accepted_c14n_sha256']):
 a=oldman['accepted_c14n_sha256'].get(path,[]);b=newman['accepted_c14n_sha256'].get(path,[])
 if a!=b:assert b==a+[dh(E.parse(str(D/'project'/path)).getroot())];ledger.append(path)
assert set(ledger)==expectedpaths
pre=[]
with tarfile.open(D/'preimages.tar.gz')as tar:
 for m in tar.getmembers():
  if m.name.startswith('project/'):p=P/m.name.removeprefix('project/')
  elif m.name.startswith('amendment/'):p=S/m.name.removeprefix('amendment/')
  elif m.name=='registry/siddur.jsonl':p=R/'specs/urn_registry/siddur.jsonl'
  else:raise AssertionError(m.name)
  assert p.read_bytes()==tar.extractfile(m).read();pre.append({'member':m.name,'current_sha256':sha(p)})
report={'status':'APPROVED_BOUNDED_ACTUAL_BATCH1_DATA','reviewer':'Independent Codex agent /root/f3_hebrew_html; runtime exact model/effort unavailable','scope':'14existing canonical prayerparts/works,28pureproviders+28wordlesswrappers,8captionattributes in2files; no implementation/replay/schema/PDFHTMLacceptance','work_proof':proof,'caption_proof':cap,'actual_project_files':58,'new_provider_files':28,'title_guard':{'intersections':0,'documents':len(titles['documents']),'wrappers':sum(r['removed_wrappers']for r in titles['documents']),'manifest_sha256':sha(titlefile),'archive_sha256':sha(S/'divine_title_policy/cleanup_preimages.tar.gz'),'untouched_by_candidate':True},'quote_markers_unmapped':len(allquotes),'registry_records_retired':len(retired),'all_other_registry_rows_exact':True,'union_xml_scanned':len(allfiles),'retired_incoming_references':incoming,'all_canonical_owners_unique':True,'managed_ledger_changed_paths':ledger,'all_prior_allowed_images_preserved':True,'all_preimages_match_current_live':pre,'bindings':{str(p):sha(p)for p in [specfile,rolesfile,D/'report.json',D/'preimages.tar.gz',Path(__file__)]},'all_candidate_files':{str(p.relative_to(D)):sha(p)for p in D.rglob('*')if p.is_file()},'remaining_gates':['Full current productionwriter double replay and schema/reference scopes','Independent final PDF/HTML caption/wording/page/condition layout checks','No approval of otherrole/actionownership orsource676pendingtransaction']};(B/'actual_data_review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print({'sha':sha(B/'actual_data_review.json'),'registry':len(retired),'quote':len(allquotes),'proof':len(proof)})
