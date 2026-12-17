from pathlib import Path
import json,tarfile,hashlib,shutil,subprocess
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_2';checkpoint=C/'completion_batch2_checkpoint';R=Path.cwd();S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');A=S/'sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214';candidate=B/'candidate'
assert json.loads((checkpoint/'acceptance.json').read_text())['status'].startswith('ACCEPTED_')
for repo in [S,P]:assert not subprocess.check_output(['git','status','--porcelain'],cwd=repo).strip(),str(repo)
with tarfile.open(candidate/'preimages.tar.gz','r:gz')as t:
 for m in t.getmembers():
  prefix,rel=m.name.split('/',1)
  if prefix=='registry':assert subprocess.check_output(['git','show','HEAD:specs/urn_registry/'+rel],cwd=R)==t.extractfile(m).read();assert(R/'specs/urn_registry'/rel).read_bytes()==(candidate/'registry'/rel).read_bytes()
  else:assert({'project':P/'project','amendment':A}[prefix]/rel).read_bytes()==t.extractfile(m).read(),m.name
assert not(A/'scripture_ownership.json').exists();dest=A/'audit_completion/batch_2';assert not dest.exists()
for p in(candidate/'project').rglob('*.xml'):shutil.copy2(p,P/'project'/p.relative_to(candidate/'project'))
for p in(candidate/'amendment').iterdir():shutil.copy2(p,A/p.name)
shutil.copytree(checkpoint,dest)
for base,installed in [(candidate/'project',P/'project'),(candidate/'amendment',A)]:
 for p in base.rglob('*'):
  if p.is_file():assert p.read_bytes()==(installed/p.relative_to(base)).read_bytes()
checks=json.loads((dest/'checksums.json').read_text());assert all(hashlib.sha256((dest/name).read_bytes()).hexdigest()==h for name,h in checks.items())
progress_path=A/'audit_completion/progress.json';progress=json.loads(progress_path.read_text());progress['accepted_new_batches'].append({'id':'batch_2','source_attributes_removed':676,'own_quotation_type_attributes_removed':334,'speaker_action_retargets':24,'new_instruction_identities':3,'acceptance':'batch_2/acceptance.json','current_owned_xml':3089});pending=progress['pending'];pending['source_correction_candidates']=842;pending['next_source_selection']['status']='ACCEPTED_BATCH_2';pending['speaker_action_captions']['status']='ACCEPTED_BATCH_2';pending['missing_speaker_captions']={'status':'SEMANTICALLY_REVIEWED_NOT_YET_IMPLEMENTED','unassigned_description_notes':668,'existing_role_additions':546,'composite_role_additions':10,'new_composite_ids_proposed':7,'scope_followups_resolved_for_implementation':6,'nonrole_metadata_retained':106,'source_reading_correction':'Scan 590: correct misread XML קר״ח to the printed קו״ח; no sic/corr.'};pending['genre_and_reuse_review']='267 current families independently reviewed. Five form holds resolved; Im Avoneinu awaits the human genre decision. Shachar, Al Hakol, Even HaRoshah and Hayom Yifneh scope contracts still need implementation. The audit is not complete.';pending['canonical_conflicting_families']+=['Even HaRoshah: poem identity versus the generic day-volume invocation','Hayom Yifneh: incorrect Miro ownership; review the Even Maamasa refrain'];pending['source44_preserved_unmapped_or_partial_attributes']=450;progress['status']='ACTIVE_AUDIT_NOT_COMPLETE';progress['presentation_limits']='Batch 2 atomic Bible and caption excerpts are accepted. The combined sparse harness and whole-volume UX are not covered. Citation-prefix rows and Shema/Echad delimiter ownership remain explicit followups.';progress_path.write_text(json.dumps(progress,ensure_ascii=False,indent=2)+'\n')
print('Installed acceptedbatch2:41XML+3runtimeJSON+evidence; broaderqueueactive')
