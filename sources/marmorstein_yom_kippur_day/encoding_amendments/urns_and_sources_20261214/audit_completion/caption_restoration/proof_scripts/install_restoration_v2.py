from pathlib import Path
import json,tarfile,hashlib,shutil,subprocess,sqlite3
from lxml import etree as E
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/roles';O=B/'restoration_candidate_v2';D=C/'caption_restoration_v2_checkpoint';R=Path.cwd();S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');A=S/'sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214'
assert json.loads((D/'acceptance.json').read_text())['status'].startswith('ACCEPTED_')
for repo in [S,P]:assert not subprocess.check_output(['git','status','--porcelain'],cwd=repo).strip(),str(repo)
with tarfile.open(O/'preimages.tar.gz')as t:
 for m in t:
  prefix,rel=m.name.split('/',1)
  target={'project':P/'project','amendment':A,'registry':R/'specs/urn_registry'}[prefix]/('managed_outputs.json'if prefix=='amendment'and rel=='managed_outputs.postcompatibility.json'else rel)
  assert target.read_bytes()==t.extractfile(m).read(),m.name
for name in ['speaker_caption_restorations.json','speaker_caption_scopes.json']:assert not(A/name).exists()
dest=A/'audit_completion/caption_restoration';assert not dest.exists()
checks=json.loads((D/'checksums.json').read_text());assert all(hashlib.sha256((D/name).read_bytes()).hexdigest()==h for name,h in checks.items())
for p in(O/'project').rglob('*.xml'):shutil.copy2(p,P/'project'/p.relative_to(O/'project'))
for p in(O/'amendment').iterdir():shutil.copy2(p,A/p.name)
shutil.copy2(O/'registry/instruction.jsonl',R/'specs/urn_registry/instruction.jsonl');shutil.copytree(D,dest)
expected=json.loads((O/'report.json').read_text())['all_project_postimages']
for path,digest in expected.items():assert hashlib.sha256(E.tostring(E.parse(str(P/'project'/path)),method='c14n')).hexdigest()==digest,path
progress_path=A/'audit_completion/progress.json';progress=json.loads(progress_path.read_text());progress['accepted_new_batches'].append({'id':'caption_restoration','attribute_restorations':557,'caption_scope_repairs':4,'resulting_role_notes':563,'files':142,'new_instruction_children':7,'acceptance':'caption_restoration/acceptance.json'});progress['pending']['missing_speaker_captions']={'status':'ACCEPTED_CAPTION_RESTORATION','unassigned_description_notes_reviewed':668,'reusable_role_notes_after_exact_splits':563,'nonrole_metadata_retained_unchanged':107,'source_reading_correction':'Scan590 printed קו״ח replaces misread XML קר״ח; independently adjudicated, not sic/corr.','caller_scope':'Original *) remains literal outside reusable role; first Hayom alternative appears only without optional prelude. No new navigation.'};progress['pending']['next_source_selection']={'status':'READ_ONLY_CONTRACT_REVIEW_NEXT','units':['Bible Jonah complete','Bible Leviticus18 complete'],'held_source_attributes':312,'verse_scopes_HE_EN':156,'requirements':'Generalize the same shared factoring seam; preserve internal page transitions, notes and canonical chapter/verse ownership. No Bible-as-prayer workaround.'};progress['status']='ACTIVE_AUDIT_NOT_COMPLETE';progress['presentation_limits']='Caption restoration accepted on complete selected documentary service-row contexts plus actual seven-page expanded closing regression. Full expanded daytime service remains outside this volume contribution. Rejected linking/capture/scope assumptions are preserved with their corrections.';progress_path.write_text(json.dumps(progress,ensure_ascii=False,indent=2)+'\n')
with sqlite3.connect(B/'restoration_final_checks_v2/reference.db')as source_db,sqlite3.connect(R/'database/reference.db')as target_db:source_db.backup(target_db)
print('Installed accepted caption restoration142XML+2runtime manifests+ledger+7instruction children+evidence; broader audit active')
