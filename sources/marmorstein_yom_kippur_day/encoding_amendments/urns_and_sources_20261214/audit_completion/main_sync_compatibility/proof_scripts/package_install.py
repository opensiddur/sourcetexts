from pathlib import Path
import json,hashlib,shutil,gzip,tarfile,io,subprocess
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');Q=C/'audit_completion_20261215';B=Q/'main_sync_compatibility';O=B/'candidate';R=Path.cwd();S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');A=S/'sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214';D=C/'main_sync_compatibility_checkpoint'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(p,rel):q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
def js(rel,v):q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
final=json.loads((B/'final_acceptance_review.json').read_text());assert final['status'].upper().startswith(('ACCEPT','APPROV')),final['status']
r=json.loads((C/'main_sync_compatibility_replay_v1.json').read_text());assert r['status']=='PASS' and len(r['passes'])==2 and not r['input_or_code_drift']
assert json.loads((B/'final_checks/report.json').read_text())['status']=='PASS'
for repo in [S,P]:assert not subprocess.check_output(['git','status','--porcelain'],cwd=repo).strip(),repo
with tarfile.open(O/'preimages.tar.gz')as t:
 for m in t:
  pref,rel=m.name.split('/',1);target={'project':P/'project','amendment':A,'registry':R/'specs/urn_registry'}[pref]/rel
  assert target.read_bytes()==t.extractfile(m).read(),m.name
assert not D.exists();D.mkdir()
for p in B.glob('*.json'):cp(p,'reviews/'+p.name)
for p in B.glob('*.py'):cp(p,'proof_scripts/'+p.name)
for p in B.glob('*.mjs'):cp(p,'proof_scripts/'+p.name)
for p in Q.glob('main_sync*review.json'):cp(p,'merge/'+p.name)
for p in [Q/'main_sync_registry_merge.json',Q/'main_sync_project_merge.json',Q/'main_sync_source_merge.json',Q/'main_sync_inherited_whitespace.json']:cp(p,'merge/'+p.name)
for p in (B/'failed_index_gate').iterdir():
 if p.is_file():cp(p,'rejected_first_replay/'+p.name)
cp(B/'code_review_before_index_integration_fix.json','rejected_first_replay/code_review_before_index_integration_fix.json')
cp(O/'preimages.tar.gz','preimages.tar.gz');cp(O/'report.json','decisions.json');cp(B/'final_checks/report.json','verification/schema_names_registry_features_references.json');cp(C/'main_sync_compatibility_replay_v1.json','verification/replay.json')
manifest=C/'main_sync_compatibility_execution_inputs_v1.json';(D/'verification/execution_inputs.json.gz').write_bytes(gzip.compress(manifest.read_bytes(),mtime=0))
with tarfile.open(D/'postimages.tar.gz','w:gz')as t:
 for p in sorted((O/'project').rglob('*.xml')):
  raw=p.read_bytes();info=tarfile.TarInfo(str(p.relative_to(O/'project')));info.size=len(raw);info.mtime=0;t.addfile(info,io.BytesIO(raw))
js('acceptance.json',{'status':'ACCEPTED_MAIN_SERVICE_REFERENCE_COMPATIBILITY','scope':{'project_files':80,'reference_fields':584,'registry_context_spellings':654,'retained_existing_places_as_context':26},'replay':r,'acceptance_review':'reviews/final_acceptance_review.json','limits':'No broad ownership/genre/source/role audit completion claimed. Frozen source transcriptions unchanged; caption restoration remains next.'})
(D/'README.md').write_text('# Accepted upstream service-reference compatibility\n\nMerge current upstream with accepted audit data. Rename the closed service URI spelling maariv to arvit, and retain 26 existing service-place URNs as contexts rather than text identities. Literal text and condition identities are unchanged. The first replay correctly rejected an index update; a narrowly scoped index guard fixed that integration and both complete replays passed. The independent presentation review accepts the actual nine-page Hebrew after-fast service and its electronic equivalent, not a full-volume review.\n')
js('checksums.json',{str(p.relative_to(D)):sha(p)for p in sorted(D.rglob('*'))if p.is_file() and p.name!='checksums.json'})
dest=A/'audit_completion/main_sync_compatibility';assert not dest.exists()
for p in (O/'project').rglob('*.xml'):shutil.copy2(p,P/'project'/p.relative_to(O/'project'))
for p in (O/'amendment').iterdir():shutil.copy2(p,A/p.name)
for p in (O/'registry').iterdir():shutil.copy2(p,R/'specs/urn_registry'/p.name)
shutil.copytree(D,dest)
progress_path=A/'audit_completion/progress.json';progress=json.loads(progress_path.read_text());progress['accepted_new_batches'].append({'id':'main_sync_compatibility','structural_files':80,'reference_fields':584,'acceptance':'main_sync_compatibility/acceptance.json'});progress['upstream_merge']={'processor':'d606fa961a4f54bef615d390aea885b3f550ea5d','sources':'a2b150a19','projects':'9098aab35','status':'ACCEPTED_COMPATIBILITY_WITH_BROADER_AUDIT_PENDING'};progress_path.write_text(json.dumps(progress,ensure_ascii=False,indent=2)+'\n')
print('Installed accepted compatibility; 80XML, runtime JSON, single SID registry shard and review evidence')
