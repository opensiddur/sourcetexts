from pathlib import Path
from lxml import etree as E
import json,hashlib,copy,tarfile,io,collections,sys,gzip
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sys.path.insert(0,str(R))
from opensiddur.importer.scan.authoring import normalized_xml
Q=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/audit_completion_20261215');B=Q/'roles';O=B/'restoration_candidate';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');Compat=Q/'main_sync_compatibility/candidate';T='{http://www.tei-c.org/ns/1.0}';X='{http://www.w3.org/XML/1998/namespace}';ns={'tei':T[1:-1]};role='urn:x-opensiddur:instruction:role/';sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes());c14n=lambda r:E.tostring(r,method='c14n');dig=lambda r:sha(c14n(r));load=lambda p:json.loads(p.read_text());notehash=lambda n:sha(E.tostring(n,method='c14n',with_tail=False));fullhash=lambda n:sha(E.tostring(n,method='c14n',with_tail=True))
reviews=load(B/'missing_caption_review.json');follow=load(B/'caption_scope_followups.json');contract=load(B/'restoration_api_contract_review.json');O.mkdir(exist_ok=True)
def save(path,raw):p=O/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
def js(path,obj):save(Path(path),(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())
def baseline(rel):
 p=P/rel;overlay=Compat/'project'/rel
 if overlay.is_file():assert dig(E.parse(str(p)).getroot())==dig(E.parse(str(overlay)).getroot()),('current postcompatibility mismatch',rel)
 return p
simple=[x for x in reviews['decisions']if x['decision']in ['RESTORE_EXISTING_ROLE_CORRESP','RESTORE_AFTER_NEW_COMPOSITE_REGISTERED']]
seq=next(x for x in follow['decisions']if x['inventory_ordinal']==379);simple.append({**seq,'node_c14n_sha256':seq['before_node_c14n_sha256'],'operation':{'attribute':'corresp','before':None,'after':role+'reader_then_congregation'}})
fragments=[x for x in follow['decisions']if x['inventory_ordinal']in [254,381,553,664]];assert len(simple)==557 and len(fragments)==4
paths=sorted({x['path']for x in simple+fragments});trees={};pre={};origin={};historical=[];initial_nodes={}
for rel in paths:
 p=baseline(rel);b=p.read_bytes();root=E.fromstring(b);trees[rel]=root;pre['project/'+rel]=b;origin[rel]={'source_path':str(p),'sha256':sha(b),'c14n_sha256':dig(root),'current_postcompatibility_P':True,'matches_compatibility_overlay':(Compat/'project'/rel).is_file()};initial_nodes[rel]=list(root.iter())
untouched=[x for x in reviews['decisions']if x['decision']=='NONROLE_METADATA_RETAIN']+[next(x for x in follow['decisions']if x['inventory_ordinal']==616)]
nonrole_nodes={};nonrole_roots={}
for row in untouched:
 rel=row['path'];root=trees.get(rel)
 if root is None:root=nonrole_roots.setdefault(rel,E.parse(str(baseline(rel))).getroot())
 matches=root.xpath(row['xpath'],namespaces=ns);assert len(matches)==1
 target=row.get('node_c14n_sha256',row.get('before_node_c14n_sha256'));assert fullhash(matches[0])==target
 nonrole_nodes[row['inventory_ordinal']]=matches[0]
# Bind historical selected note identity exactly despite separately approved whole-file structural metadata changes.
selected=[]
for row in simple+fragments:
 root=trees[row['path']];matches=root.xpath(row['xpath'],namespaces=ns);assert len(matches)==1,(row['inventory_ordinal'],'xpath');n=matches[0];assert n.tag==T+'note'and n.get('type')=='description'and n.get('corresp')is None
 historical_hash=row.get('node_c14n_sha256',row.get('before_node_c14n_sha256'));assert fullhash(n)==historical_hash,(row['inventory_ordinal'],'historical node changed');assert n.get(X+'id')is None
 historical.append({'inventory_ordinal':row['inventory_ordinal'],'path':row['path'],'xpath':row['xpath'],'historical_file_sha256':row['file_sha256'],'postcompatibility_file_sha256':origin[row['path']]['sha256'],'same_selected_node_with_tail_c14n_sha256':fullhash(n)})
 selected.append(n)
assert len({id(n)for n in selected})==561
attrs=collections.defaultdict(list);simple_nodes={}
for row in simple:
 rel=row['path'];root=trees[rel];n=root.xpath(row['xpath'],namespaces=ns)[0];ordinal=initial_nodes[rel].index(n);after=row['operation']['after'];assert after.startswith(role)
 attrs[rel].append({'element':ordinal,'attribute':'corresp','before':None,'after':after,'inventory_ordinal':row['inventory_ordinal'],'before_node_c14n_sha256':notehash(n),'before_tail':n.tail,'xpath':row['xpath']});simple_nodes[row['inventory_ordinal']]=n
attrdocs=[];stagememory={};serializer=[]
for rel,bindings in sorted(attrs.items()):
 root=trees[rel];before=dig(root)
 for bind in bindings:initial_nodes[rel][bind['element']].set('corresp',bind['after'])
 after=dig(root);serialized=normalized_xml(root);check=E.fromstring(serialized.encode());assert dig(check)==after,('attribute serializer changed data',rel)
 attrdocs.append({'path':rel,'before_c14n_sha256':before,'after_c14n_sha256':after,'bindings':bindings});stagememory[rel]=c14n(root);save(Path('attribute_stage/project')/rel,serialized.encode());serializer.append({'stage':'attributes','path':rel,'postimage_stable':True})
# Fragment bindings refer to the after-attribute document. Attributes do not change ordinals.
fragdocs=[];fragment_controls=[]
for row in fragments:
 rel=row['path'];root=trees[rel];n=root.xpath(row['xpath'],namespaces=ns)[0];ordinal=list(root.iter()).index(n);before=dig(root);before_body=''.join(root.find('.//'+T+'body').itertext());tail=n.tail;node_before=notehash(n);case=row['inventory_ordinal'];attrs_before=dict(n.attrib);bind={'element':ordinal,'before_node_c14n_sha256':node_before,'before_node_hash_tail_policy':'exclude','before_tail':tail,'inventory_ordinal':case,'xpath':row['xpath']};new=[]
 if case==254:
  assert n.text=='קר״ח'and len(n)==0;nn=copy.deepcopy(n);nn.text='קו״ח';nn.set('corresp',role+'reader_and_congregation');new=[nn];bind.update(kind='correct_transcription',allowed_reading_change={'before':'קר״ח','after':'קו״ח','evidence_sha256':h(B/'caption_s590_dedicated_review.json')})
 elif case in [381,664]:
  assert len(n)==0 and n.text.count('\n')==1
  first,second=n.text.split('\n');roles=[role+'reader/prompts',role+'congregation']if case==381 else[role+'kohanim',role+'congregation'];expected=['הש״ץ מקרא.','הקהל אומר.']if case==381 else['Priests:','Congregation:'];assert[first,second]==expected
  a,b=copy.deepcopy(n),copy.deepcopy(n);a.text=first;b.text=second;a.set('corresp',roles[0]);b.set('corresp',roles[1]);a.tail='\n';b.tail=tail;new=[a,b];bind.update(kind='split_caption',expected_roles=roles,separator='\n')
 elif case==553:
  assert n.text is None and len(n)==1 and n[0].tag==T+'choice'and n[0].tail==' *)';nn=copy.deepcopy(n);nn.set('corresp',role+'reader_and_congregation');nn[0].tail=None;nn.tail=' ';ref=E.Element(T+'ref');ref.set('target',row['actual_footnote']['navigation_target']);ref.text='*)';ref.tail=tail;new=[nn,ref];bind.update(kind='extract_caller',expected_role=role+'reader_and_congregation',reference_target=ref.get('target'),separator=' ')
 for nn in new:
  if nn.tag==T+'note':assert{k:v for k,v in nn.attrib.items()if k!='corresp'}==attrs_before
 fragment=''.join(E.tostring(nn,encoding='unicode',with_tail=i<len(new)-1)for i,nn in enumerate(new));bind['after_fragment_xml']=fragment
 parent=n.getparent();index=parent.index(n);parent.remove(n)
 for off,nn in enumerate(new):parent.insert(index+off,nn)
 after_body=''.join(root.find('.//'+T+'body').itertext());assert after_body==(before_body.replace('קר״ח','קו״ח',1)if case==254 else before_body),(case,'literal/tail drift')
 # The original incoming body may have other identical captions; only the selected note changed.
 serialized=normalized_xml(root);check=E.fromstring(serialized.encode());assert dig(check)==dig(root),('fragment serializer changed data',case)
 fragdocs.append({'path':rel,'before_c14n_sha256':before,'after_c14n_sha256':dig(root),'bindings':[bind]});fragment_controls.append({'case':case,'original_notes':1,'resulting_role_notes':sum(x.tag==T+'note'for x in new),'old_outside_tail':tail,'new_final_outside_tail':new[-1].tail,'all_text_exact_except_sole_accepted_reading':True,'normal_serializer_postimage_stable':True})
# Verify all untouched selected-nonrole notes remain byte-identical through changes.
nonrole_checks=[]
for row in untouched:
 n=nonrole_nodes[row['inventory_ordinal']];target=row.get('node_c14n_sha256',row.get('before_node_c14n_sha256'));assert fullhash(n)==target
 nonrole_checks.append({'inventory_ordinal':row['inventory_ordinal'],'path':row['path'],'historical_xpath':row['xpath'],'unchanged_with_tail_c14n_sha256':target})
assert len(nonrole_checks)==107
# Literal whole-body comparison and exact inverse transformations can be checked against these two authenticated stages.
final_hashes={};role_delta=0
for rel,root in sorted(trees.items()):
 b=E.fromstring(pre['project/'+rel]);before_text=''.join(b.find('.//'+T+'body').itertext());after_text=''.join(root.find('.//'+T+'body').itertext());wanted=before_text.replace('קר״ח','קו״ח',1)if rel==next(x['path']for x in fragments if x['inventory_ordinal']==254)else before_text;assert after_text==wanted
 oldroles=[n for n in b.iter(T+'note')if n.get('corresp','').startswith(role)];newroles=[n for n in root.iter(T+'note')if n.get('corresp','').startswith(role)];role_delta+=len(newroles)-len(oldroles)
 serialized=normalized_xml(root);assert dig(E.fromstring(serialized.encode()))==dig(root);save(Path('project')/rel,serialized.encode());final_hashes[rel]=dig(root)
assert role_delta==563 and len(trees)==142
# New semantic instruction IDs only; do not change any existing instruction definitions.
regpath=R/'specs/urn_registry/instruction.jsonl';reg={r['urn']:r for r in map(json.loads,regpath.read_text().splitlines())};added=reviews['new_semantic_composite_registry_proposals'];assert len(added)==7
for r in added:assert r['urn']not in reg and r['parent']in reg;reg[r['urn']]=r
for ds in [attrdocs,fragdocs]:
 for d in ds:
  for b in d['bindings']:
   for u in ([b['after']]if'after'in b else b.get('expected_roles',[b.get('expected_role',role+'reader_and_congregation')])):assert u in reg
save(Path('registry/instruction.jsonl'),''.join(json.dumps(r,ensure_ascii=False)+'\n'for _,r in sorted(reg.items())).encode());js('registry/additions.json',added);pre['registry/instruction.jsonl']=regpath.read_bytes()
js('amendment/speaker_caption_restorations.json',{'status':'reviewed_speaker_caption_restorations','authority':'Reviewed missing caption identities; postcompatibility stage,557 absent-corresp additions only.','documents':attrdocs})
js('amendment/speaker_caption_scopes.json',{'status':'reviewed_speaker_caption_scopes','authority':'Four individually reviewed caption operations after557 attribute additions; one exact transcription correction, two label splits and an existing footnote caller extraction.','node_hash_tail_policy':'exclude; after_fragment_xml excludes original outside tail; API restores it on final replacement; before_tail and complete document hashes authenticate it','documents':fragdocs})
# Actual reviewed shared APIs must reproduce the independently constructed gold, stage by stage.
from opensiddur.importer.scan.amendments import amend_caption_attributes,amend_caption_notes
api_code=R/'opensiddur/importer/scan/amendments.py';api_code_sha=h(api_code)
api_roots={rel:E.fromstring(pre['project/'+rel])for rel in paths}
api_attributes=amend_caption_attributes([(d['path'],api_roots[d['path']])for d in attrdocs],attrdocs);assert api_attributes==557
for d in attrdocs:assert dig(api_roots[d['path']])==d['after_c14n_sha256']
api_fragments=amend_caption_notes([(d['path'],api_roots[d['path']])for d in fragdocs],fragdocs);assert api_fragments==4
for rel in paths:assert dig(api_roots[rel])==final_hashes[rel] and dig(E.fromstring(normalized_xml(api_roots[rel]).encode()))==final_hashes[rel]
assert h(api_code)==api_code_sha
js('api_gold_proof.json',{'status':'SHARED_APIS_MATCH_PRIVATE_GOLD_NOT_INDEPENDENT_ACCEPTANCE','attribute_operations':api_attributes,'fragment_operations':api_fragments,'all142final_gold_C14N_exact':True,'all140attribute_intermediate_C14N_exact':True,'all142normal_serializer_C14N_exact':True,'code_path':str(api_code),'code_sha256':api_code_sha,'code_unchanged_during_probe':True,'input_current_P_unchanged':all(h(baseline(rel))==origin[rel]['sha256']for rel in paths)})
ledgerpath=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214/managed_outputs.json');ledger=load(ledgerpath);assert ledger==load(Compat/'amendment/managed_outputs.json');pre['amendment/managed_outputs.postcompatibility.json']=ledgerpath.read_bytes();appends=[]
for rel,post in final_hashes.items():
 assert rel in ledger['managed_xml']and origin[rel]['c14n_sha256']in ledger['accepted_c14n_sha256'][rel]
 assert post not in ledger['accepted_c14n_sha256'][rel];ledger['accepted_c14n_sha256'][rel].append(post);appends.append({'path':rel,'after_c14n_sha256':post})
js('amendment/managed_outputs.json',ledger)
archive=io.BytesIO()
with tarfile.open(fileobj=archive,mode='w')as t:
 for name,b in sorted(pre.items()):i=tarfile.TarInfo(name);i.size=len(b);i.mtime=0;t.addfile(i,io.BytesIO(b))
save(Path('preimages.tar.gz'),gzip.compress(archive.getvalue(),mtime=0))
js('historical_selection_rebinding.json',historical);js('nonrole_unchanged.json',nonrole_checks);js('fragment_controls.json',fragment_controls);js('serializer_checks.json',serializer)
report={'status':'PRIVATE_GOLD_DATA_CANDIDATE_NOT_INSTALLED_OR_ACCEPTED','scope':'557 attribute additions followed by4 narrow fragment amendments;561 original caption notes become563 role notes. Seven new shared composite instruction entries. No code or production data edits.','stage_order':'Current accepted B2/Scripture/title/factoring output, then reviewed main compatibility structural stage, THEN caption_restorations, THEN caption_notes. Full stage guards bind this explicit postcompatibility order.','counts':{'attribute_additions':557,'attribute_documents':len(attrdocs),'fragment_amendments':4,'fragment_documents':len(fragdocs),'original_selected_notes':561,'new_role_notes':role_delta,'two_label_splits':2,'role_documents':len(trees),'new_instruction_IDs':7,'unchanged_nonrole_notes':107,'managed_postimages_appended':len(appends)},'fragment_kind_contract':{'correct_transcription':'case254 only; exact independently read קר״ח→קו״ח; no sic/corr','split_caption':'cases381and664; exactly2 description notes preserving newline between, all old attributes and outside tail','extract_caller':'case553; original choice unchanged, space, exact literal *) on adjacent ref to existing qualified footnote row'},'node_hash_tail_policy':'before_node_c14n_sha256 excludes outside tail. after_fragment_xml excludes original outside tail; API must restore original tail onto final replacement. before_tail is explicit; full document hashes include all tails. Historical hashes include tails and were verified separately.','origins':origin,'all_project_postimages':final_hashes,'managed_final_postimage_appends':appends,'all_literal_text_points_Names_controls_pages_conditions_and_choices_preserved_except_case254':True,'all_selected_nodes_bound_to_historical_image_supported_readings':True,'normal_serializer_stable_both_stages':True,'shared_API_implementation_status':'Not implemented by this preparer. Actual separately implemented shared APIs were executed in memory:557 attribute operations and4 fragment operations match every intermediate/final gold C14N exactly; API and serializer proof is in api_gold_proof.json.','registry_before_sha256':h(regpath),'compatibility_candidate_report_sha256':h(Compat/'report.json'),'review_evidence_sha256':{str(p):h(p)for p in [Path(__file__),B/'missing_caption_review.json',B/'caption_scope_followups.json',B/'restoration_api_contract_review.json',B/'caption_s590_dedicated_review.json',Q/'main_sync_compatibility/actual_data_review.json',Q/'main_sync_compatibility/executable_review.json']},'issues':[],'remaining_gates':['Independent actual-data review by a different reviewer.','Shared API implementation/tests and independent code review.','Validate/schema/registry/names/features and complete canonical/caller/conditional scopes after actual pipeline.','Cold complete reproducible source replay twice and managed-output ownership proof.','Final independent PDF/HTML presentation review including captions/action scope and footnote navigation, then authorized production promotion.']};report['artifact_sha256']={str(p.relative_to(O)):h(p)for p in sorted(O.rglob('*'))if p.is_file()and p.name!='report.json'};js('report.json',report);print('Prepared',report['counts']);print('reportSHA',h(O/'report.json'))
