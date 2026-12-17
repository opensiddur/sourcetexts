from pathlib import Path
import json,hashlib,shutil,gzip,tarfile,io
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_2';D=C/'completion_batch2_checkpoint'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cp(p,rel):q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
def js(rel,x):q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
replay=json.loads((C/'completion_batch2_replay_v1.json').read_text());assert replay['status']=='PASS'and len(replay['passes'])==2 and not replay['input_or_code_drift'];assert all(r['expected_own_files']==3089 and not r['postimage_differences']and r['protected_byte_equal_files']==7 for r in replay['passes'])
final=json.loads((B/'final_acceptance_review.json').read_text());assert final['status'].startswith(('ACCEPT','APPROV'));assert json.loads((B/'final_checks/report.json').read_text())['status']=='PASS'
D.mkdir(exist_ok=True)
for name in ['code_review.json','code_review_initial.json','actual_data_review.json','executable_review.json','final_acceptance_review.json','presentation_review.json','presentation_equivalence.json','presentation_equivalence_v3.json','caption_presentation_review_final.json','replay_independent_review.json']:
 cp(B/name,'reviews/'+name)
for p in (B/'source_checks').glob('*.json'):cp(p,'presentation/source_checks/'+p.name)
for p in (B/'atomic_bible').glob('*.json'):cp(p,'presentation/atomic_bible/'+p.name)
for p in (B/'atomic_bible').glob('sample_*/browser.json'):cp(p,'presentation/atomic_bible/'+str(p.relative_to(B/'atomic_bible')))
for p in B.glob('*.py'):cp(p,'proof_scripts/'+p.name)
for p in B.glob('*.mjs'):cp(p,'proof_scripts/'+p.name)
for name in ['source/source44_semantic_review.json','roles/action_placement_review.json']:cp(C/'audit_completion_20261215'/name,'semantic/'+Path(name).name)
cp(B/'candidate/preimages.tar.gz','preimages.tar.gz');cp(B/'candidate/report.json','decisions.json');cp(C/'completion_batch2_replay_v1.json','verification/replay.json');cp(B/'final_checks/report.json','verification/schema_names_registry_features_references.json')
js('verification/tests.json',{'status':'PASS','tests':29,'subtests':37,'test_files':['opensiddur/tests/importer/scan/test_amendments.py','opensiddur/tests/importer/scan/test_reference_amendments.py','opensiddur/tests/importer/test_marmorstein_speaker_amendment.py','opensiddur/tests/importer/test_marmorstein_yom_kippur_day_factoring.py'],'independent_run':'reviews/code_review.json','ruff':'check and format --check pass all4changed Python files'})
p=C/'completion_batch2_execution_inputs_v1.json';q=D/'verification/execution_inputs.json.gz';q.write_bytes(gzip.compress(p.read_bytes(),mtime=0));assert gzip.decompress(q.read_bytes())==p.read_bytes()
xml={}
for prefix,base in [('postimages',B/'candidate/project'),('executable',B/'executable_evidence')]:
 if base.exists():
  for p in base.rglob('*.xml'):xml[prefix+'/'+str(p.relative_to(base))]=p.read_bytes()
with tarfile.open(D/'xml_evidence.tar.gz','w:gz')as t:
 for name,raw in sorted(xml.items()):i=tarfile.TarInfo(name);i.size=len(raw);i.mtime=0;t.addfile(i,io.BytesIO(raw))
js('xml_evidence_members.json',{name:hashlib.sha256(raw).hexdigest()for name,raw in xml.items()})
js('acceptance.json',{'status':'ACCEPTED_BOUNDED_SCRIPTURE_OWNERSHIP_AND_COMPOSITE_CAPTIONS','scope':{'source_attributes_removed':676,'own_quotation_type_attributes_removed':334,'scripture_files':28,'caption_retargets':24,'caption_files':13,'project_files_changed':41,'new_instruction_identities':3,'canonical_text_identities_created':0},'authority':'Exact independent source44 ownership and action-caption semantic review; full-document pre/postimages. Original accepted scan evidence remains frozen.','preserved':'Every word/point/Name/choice/condition/facsimile/credit/licence and genuine quotation; all450held source candidates. Reusable speaker captions retain their shared instruction correspondences.','independent_execution':{'canonical_ranges':460,'caption_compiles':96,'joint_role_notes_retained_exactly':44},'replay':replay,'limitations':'Bounded metadata acceptance, not complete URN/source/role audit. Missing-caption restoration and other ownership/genre/source work remain outside this batch. Printed Chronicles typos already have sic/corr; the source English omission and parenthesis extent are preserved.'})
(D/'README.md').write_text('# Accepted Scripture ownership and composite speaker captions\n\nThis bounded metadata batch removes only independently proved self-attributions already owned by canonical Bible ranges. It preserves all recitation and documentary text. Twenty-four fuller captions use three semantic instruction children so action or delivery is not replaced by a bare speaker name. Generic reader/congregation labels remain reusable instructions. See final review for presentation scope and explicit inherited-source dispositions. The broader audit remains active.\n')
js('checksums.json',{str(p.relative_to(D)):sha(p)for p in sorted(D.rglob('*'))if p.is_file()and p.name!='checksums.json'})
print('Packaged accepted bounded batch2',D)
