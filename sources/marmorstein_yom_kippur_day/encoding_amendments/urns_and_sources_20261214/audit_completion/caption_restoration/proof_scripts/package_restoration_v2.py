from pathlib import Path
import json,hashlib,shutil,gzip,tarfile,io,subprocess
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/roles';O=B/'restoration_candidate_v2';R=Path.cwd();S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');A=S/'sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214';D=C/'caption_restoration_v2_checkpoint'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(p,rel):q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
def js(rel,v):q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
final=json.loads((B/'restoration_final_acceptance_review.json').read_text());assert final['status'].upper().startswith(('ACCEPT','APPROV'))
r=json.loads((C/'caption_restoration_replay_v2.json').read_text());assert r['status']=='PASS'and len(r['passes'])==2 and not r['input_or_code_drift'];assert all(x['expected_own_files']==3089 and x['protected_byte_equal_files']==7 and not x['postimage_differences']for x in r['passes'])
checks=json.loads((B/'restoration_final_checks_v2/report.json').read_text());assert checks['status']=='PASS'and len(checks['documents'])==142
for repo in [S,P]:assert not subprocess.check_output(['git','status','--porcelain'],cwd=repo).strip(),repo
# Actual installation is a separate final action after evidence packaging.
assert not D.exists();D.mkdir()
for name in ['missing_caption_review.json','caption_scope_followups.json','restoration_api_contract_review.json','caption_s590_dedicated_review.json','restoration_code_review_initial.json','restoration_code_review.json','restoration_actual_data_review.json','restoration_executable_review.json','restoration_candidate_reproducibility.json','restoration_candidate_v2_reproducibility.json','restoration_v2_code_review.json','restoration_v2_driver_review.json','restoration_v2_actual_data_review.json','restoration_v2_executable_review.json','restoration_caller_scope_revision.json','restoration_pc_route_scope_correction.json','restoration_missing_composite_fallback_review.json','restoration_v2_completed_gates_review.json','restoration_private_db_history.json','restoration_final_acceptance_review.json']:
 cp(B/name,'reviews/'+name)
for name in ['prepare_restoration_candidate.py','verify_restoration_candidate_reproducibility.py','prepare_restoration_candidate_v2.py','verify_restoration_candidate_v2_reproducibility.py','verify_restoration_replay.py','verify_restoration_replay_v2.py','check_restoration_final.py','check_restoration_final_v2.py','package_restoration.py','package_restoration_v2.py','install_restoration_v2.py']:
 cp(B/name,'proof_scripts/'+name)
for p in B.glob('restoration_*independent*.py'):cp(p,'proof_scripts/'+p.name)
for p in (B/'restoration_presentation').glob('*.json'):cp(p,'presentation/'+p.name)
for p in (B/'restoration_presentation').glob('*.py'):cp(p,'proof_scripts/presentation/'+p.name)
for p in (B/'restoration_presentation').glob('*.mjs'):cp(p,'proof_scripts/presentation/'+p.name)
for p in (B/'restoration_presentation').glob('*/browser.json'):cp(p,'presentation/'+p.parent.name+'/browser.json')
for name in ['report.json','derivation_proof.json','api_gold_proof.json','fragment_controls.json','historical_selection_rebinding.json','nonrole_unchanged.json','serializer_checks.json']:
 cp(O/name,'candidate/'+name)
for p in (B/'restoration_presentation/final_pc').rglob('*.json'):
 if not any(part in {'project','database'} for part in p.relative_to(B/'restoration_presentation/final_pc').parts):cp(p,'presentation/final_pc/'+str(p.relative_to(B/'restoration_presentation/final_pc')))
for p in (B/'superseded_ref_attempt').rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(B/'superseded_ref_attempt')
 if p.name=='caption_restoration_execution_inputs_v1.json':
  q=D/'rejected_ref_attempt/execution_inputs.json.gz';q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
 else:cp(p,'rejected_ref_attempt/'+str(rel))
cp(B/'restoration_presentation/rejected_ref_attempt.json','rejected_ref_attempt/presentation_rejection.json')
cp(C/'caption_restoration_schema_trace_v2.json','verification/schema_success_trace.json')
for p in (B/'proof_history').rglob('*'):
 if p.is_file()and p.suffix in {'.xml','.json','.py'}:cp(p,'proof_history/'+str(p.relative_to(B/'proof_history')))
cp(O/'preimages.tar.gz','preimages.tar.gz');cp(B/'restoration_final_checks_v2/report.json','verification/schema_names_registry_features_references.json');cp(C/'caption_restoration_replay_v2.json','verification/replay.json');(D/'verification/execution_inputs.json.gz').write_bytes(gzip.compress((C/'caption_restoration_execution_inputs_v2.json').read_bytes(),mtime=0))
with tarfile.open(D/'postimages.tar.gz','w:gz')as tar:
 for p in sorted((O/'project').rglob('*.xml')):
  raw=p.read_bytes();info=tarfile.TarInfo(str(p.relative_to(O/'project')));info.size=len(raw);info.mtime=0;tar.addfile(info,io.BytesIO(raw))
js('acceptance.json',{'status':'ACCEPTED_REUSABLE_SPEAKER_CAPTION_RESTORATION','scope':{'attribute_restorations':557,'scope_repairs':4,'original_caption_notes':561,'resulting_role_notes':563,'changed_files':142,'new_shared_instruction_children':7,'nonrole_notes_preserved':107},'policy':'Speaker captions including קהל וחזן are reusable instructions. Printed role abbreviations remain exact. No speaker metadata is added to spoken words. Fuller action/delivery instructions have complete semantic identities.','source_reading_exception':'One independently image-adjudicated transcription correction קר״ח to printed קו״ח on scan590; not sic/corr.','tests':{'tests':165,'subtests':202,'ruff_check':True,'ruff_format_check':True},'replay':r,'limits':'Bounded caption-restoration acceptance. Broader canonical-ownership/genre/source audit remains active. No complete expanded daytime edition is claimed.'})
(D/'README.md').write_text('# Accepted reusable speaker-caption restoration\n\nSpeaker captions such as קהל וחזן are reusable instructions, including their abbreviated equivalents. This batch restores557 missing correspondences, corrects one independently read transcription, splits two combined labels without losing their newlines or prayer-text tails, and separates one existing literal footnote marker from its reusable speaker label. The proposed hyperlink was rejected: its destination is hidden in the route where the marker appears; the marker remains plain punctuation. Seven shared children preserve action/delivery meaning.107nonrole metadata notes stay unchanged. Frozen historical producers still replay their accepted bytes before these reviewed final stages. The whole703-page documentary source acceptance remains unchanged; the broader URN/source/role audit is not yet complete.\n')
js('checksums.json',{str(p.relative_to(D)):sha(p)for p in sorted(D.rglob('*'))if p.is_file()and p.name!='checksums.json'})
print(D)
