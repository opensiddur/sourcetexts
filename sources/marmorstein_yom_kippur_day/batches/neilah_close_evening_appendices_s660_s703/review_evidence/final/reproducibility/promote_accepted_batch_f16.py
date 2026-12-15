from pathlib import Path
import hashlib,json,datetime,shutil,subprocess,os
B=Path('/tmp/yk-day/next_s660');F=B/'final_presentation_v16';R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');D=S/'batches/neilah_close_evening_appendices_s660_s703';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();gate=json.loads((B/'all_acceptance_gates_passed.json').read_text());assert gate['status']=='ALL_ACCEPTANCE_GATES_PASSED';assert not subprocess.check_output(['git','status','--porcelain'],cwd=P,text=True).strip(),'Project worktree changed unexpectedly'
# Freeze final textual evidence. Runtime images/binaries/streams are never copied.
manifest=[]
def cp(p,t):
 raw=p.read_bytes();markers=(b'data:'+b'image/',b'iVBOR'+b'w0KGgo',b'"type":'+b'"image"',b'"type": '+b'"image"');assert not any(v in raw for v in markers),p
 t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(raw);manifest.append({'runtime':str(p),'file':str(t.relative_to(D)),'sha256':sha(t),'bytes':len(raw)})
for folder in ['html_parallel_visual_review_final_f16','html_note_callers_fix','shared_maqaf_reflow_review_f10','shared_maqaf_reflow_review_f10_v2','shared_maqaf_reflow_review_f10_v3','shared_writer_equivalence_review_v5','shared_writer_equivalence_review_v5_r2','qualified_source_note_review_v6','shared_maqaf_reflow_review_f10_v4','pdf_hebrew_visual_review_final_f10','pdf_hebrew_visual_review_final_f12','pdf_hebrew_visual_review_final_f13','pdf_hebrew_visual_review_final_f15','pdf_parallel_visual_review_final_f10','pdf_parallel_visual_review_final_f12','pdf_parallel_visual_review_final_f13','pdf_parallel_visual_review_final_f15','html_parallel_visual_review_final_f10','html_parallel_visual_review_final_f12','html_parallel_visual_review_final_f13','html_parallel_visual_review_final_f15','expanded_final_visual_review_f10','expanded_final_visual_review_f12','expanded_final_visual_review_f13','expanded_final_visual_review_f15','neilah_name_context_review','final_independent_encoding_review','pdf_hebrew_visual_review_final_f8','pdf_parallel_visual_review_final_f8','html_parallel_visual_review_final_f8','pdf_hebrew_visual_review_v1','pdf_hebrew_visual_review_final','pdf_hebrew_visual_review_final_f3','pdf_parallel_visual_review_final_f3','html_hebrew_visual_review_final','html_parallel_visual_review_final','html_hebrew_visual_review_final_f3','html_parallel_visual_review_final_f3','expanded_final_visual_review','expanded_final_visual_review_v3','exporter_bilingual_heading_fix']:
 for p in sorted((B/folder).rglob('*')):
  if p.is_file()and p.suffix in {'.json','.md','.txt','.log','.patch'}:cp(p,D/'review_evidence/final'/folder/p.relative_to(B/folder))
for folder in ['qa']:
 for p in sorted((F/folder).rglob('*')):
  if p.is_file()and p.suffix in {'.json','.log'}:cp(p,D/'review_evidence/final/presentation'/p.relative_to(F))
for n in ['input_manifest.json','exporter_asset_dependency.json','whole_volume_reflow_amendment.json','f15_input_carry.json','pdf_carry_equivalence.json','html_rebuild_receipt.json']:
 cp(F/n,D/'review_evidence/final/presentation'/n)
for p in sorted((B/'canonical_code_review').glob('*.log')):cp(p,D/'review_evidence/canonical_code_review'/p.name)
for n in ['final_ruff_check.log','final_ruff_format.log','full_tests_final_f8.log','f14_broad_current_processor_tests.log','f10_shared_reflow_tests_v8.log','current_all_importer_tests.log','current_all_importer_tests_receipt.json','current_approved_code_amendments.json','all_acceptance_gates_passed.json','project_promotion_plan.json','repository_bases_and_frozen_inputs.json']:
 cp(B/n,D/'review_evidence/final'/n)
for rel in ['authoring/full_checkpoint_output_qa.json','authoring/full_checkpoint_features.log','authoring/full_checkpoint_names.log','authoring/full_checkpoint_registry_refdb.log','authoring/full_checkpoint_refdb.log']:
 cp(B/rel,D/'review_evidence/final'/rel)
for root in [B/'authoring/stage_attempts/full_book_20261215T043715Z/schema_validation']:
 for name in ['validation.json','validation_events.jsonl']:
  cp(root/name,D/'review_evidence/final/schema'/root.parent.name/root.name/name)
cp(B/'authoring/stage_attempts/full_book_20261215T043715Z/build.log',D/'review_evidence/final/full_schema_build.log')
cp(B/'final_presentation_v2/replay_amendment.json',D/'review_evidence/final/earlier_english_empty_wrapper_equivalence.json')
for name in ['check_final_gates_f16.py','promote_accepted_batch_f16.py','prepare_promotion_plan_f16.py','run_full_tests_f8.py','prepare_final_html_v16.py','build_html_v16.py']:
 cp(B/name,D/'review_evidence/final/reproducibility'/name)
# Preserve all failed/superseded full replay receipts as explicitly historical.
for stage in sorted((B/'authoring/stage_attempts').glob('full_book_20261215T*')):
 if stage.name<'full_book_20261215T031440Z' or stage.name=='full_book_20261215T043715Z':continue
 for rel in ['receipt.json','input_manifest.json','build.log','schema_validation/validation.json','schema_validation/validation_events.jsonl']:
  src=stage/rel
  if src.is_file():cp(src,D/'review_evidence/final/history/full_replays'/stage.name/rel)
for phase in ['final_presentation_v10','final_presentation_v13','final_presentation_v15']:
 for rel in ['input_manifest.json','whole_volume_reflow_amendment.json','qa/convergence.json','parallel_superseded_not_accepted.json']:
  src=B/phase/rel
  if src.is_file():cp(src,D/'review_evidence/final/history'/phase/rel)
for script in ['audit_html_note_callers.py','commit_push_accepted_volume.py']:
 cp(B/script,D/'review_evidence/final/reproducibility'/script)
# Preserve the pending F3 snapshot and its manifest as historical, then install the accepted recipe.
old=D/'encoding_recipe.json'; cp(old,D/'review_evidence/history/pending_f3_encoding_recipe.json')
old_manifest=D/'review_evidence/source_text_manifest.json'
if old_manifest.exists():cp(old_manifest,D/'review_evidence/history/pending_f3_source_text_manifest.json')
cp(B/'authoring/encoding_recipe.rendering_candidate.json',D/'encoding_recipe.json')
(D/'review_evidence/source_text_manifest.json').write_text(json.dumps({'status':'SUPERSEDED_PENDING_SOURCE_EVIDENCE_MANIFEST','historical_manifest':'history/pending_f3_source_text_manifest.json','current_authority':'../acceptance.json','reason':'Originalimmutableblind/sourceevidence preserved; finalrecipe and exportapproval are boundbytheacceptedfinalmanifest.'},indent=2)+'\n')
for name in ['pr452_closeout.json','interrupted_checks_f8.json','source_review_f7_to_f8_bindings.json','neilah_name_context_tests_v3.log','full_tests_final_f8_receipt.json','final_review_bindings_f16.json']:
 cp(B/name,D/'review_evidence/final'/name)
for n in ['f11_to_reviewed_f10_corpus_equivalence.json','f12_noop_punctuation_failure.json','f13_to_f10_data_amendment_equivalence.json','f15_to_f13_citation_equivalence.json']:
 cp(B/n,D/'review_evidence/final'/n)
for name in ['actual_normalized_source_range_check.json','source_coverage_audit.json','f5_semantic_and_convention_disposition.json','f6_hebrew_preface_provenance.json']:
 cp(B/'authoring'/name,D/'review_evidence/final/authoring'/name)

cp(B/'authoring/stage_attempts/full_book_20261215T043715Z/receipt.json',D/'review_evidence/final/full_build_receipt_current.json')
cp(B/'isolated_runtime_f15/runtime_manifest.json',D/'review_evidence/final/runtime_manifest_current.json')
# Promote only hash-planned, owned project/settings paths. No unrelated files or release pins.
plan=json.loads((B/'project_promotion_plan.json').read_text());promoted=[]
for v in plan['files']:
 src=F/v['path'];dest=P/v['path'];assert (sha(dest)if dest.exists()else None)==v['before'],dest
 assert (sha(src)if src.exists()else None)==v['after'],src
 if v['operation']=='delete':dest.unlink()
 else:
  dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_name(dest.name+'.digitization-tmp');shutil.copyfile(src,tmp);os.replace(tmp,dest)
 promoted.append(v)
assert all(sha(P/k)==digest for k,digest in json.loads((F/'input_manifest.json').read_text())['files'].items()if k.startswith(('project/prayerbook_for_the_day_of_atonement-','project/machzor_expanded-opensiddur-he/','settings/prayerbook_for_the_day_of_atonement-','settings/machzor_expanded-opensiddur-he/')))
(B/'project_promotion_receipt.json').write_text(json.dumps({'status':'PROMOTED_EXACT_REVIEWED_F16','files':promoted},indent=2)+'\n');cp(B/'project_promotion_receipt.json',D/'review_evidence/final/project_promotion_receipt.json')
inv=json.loads((B/'inventory_candidate/receipt.json').read_text());assert len(inv['rows'])==44
for name in ['pages.json','page_corrections.json']:shutil.copyfile(B/'inventory_candidate/sources/marmorstein_yom_kippur_day'/name,S/name)
cp(B/'inventory_candidate/receipt.json',D/'inventory_update.json')
(D/'review_evidence/final/evidence_manifest.json').write_text(json.dumps({'status':'final_review_evidence_complete','policy':'Textual evidence only; source images, browser/PDF PNGs and binaries remain externally hash-bound. Failed and superseded attempts remain identified.','files':manifest},ensure_ascii=False,indent=2)+'\n')
checklist={'status':'accepted','scope':[660,703],'accepted_prefix':703,'gates':{name:{'status':'passed','evidence':'review_evidence/final/all_acceptance_gates_passed.json'}for name in ['inventory','primary_reading','blind_reading','collation_adjudication','encoding_guidelines_identity_alignment_order','schema_features_names_registry_references','shared_importer_review','documentary_hebrew_pdf_html','documentary_parallel_pdf_html','expanded_closing_pdf_html','independent_final_exports']},'unresolved_source_readings':0,'publication':'Commit/push tracked in linked PRs; no Git merge inferred.'}
(D/'checklist.json').write_text(json.dumps(checklist,ensure_ascii=False,indent=2)+'\n')
(D/'README.md').write_text('''# Accepted Neʿilah conclusion, evening service and appendices

Physical scans 660–703 are accepted. The complete documentary volume now accounts
for all 703 physical scans, including front matter and appendices. Missing English
remains absent. The source instruction on690 has three linked destinations; the
bounded expanded after-fast closing module transcludes their required prayers in
recitation order, with Saturday-night and quorum settings. This is not a complete
expanded Yom Kippur daytime service.

`acceptance.json` binds the exact source recipe, independently adjudicated readings,
encoding/alignment/order review, validation and frozen PDF/HTML approval. Historical
failed and superseded attempts remain evidence; current acceptance is authoritative.
Source-image caches and export binaries remain outside Git and are identified by
path and hash. Independent models/settings are recorded as actually exposed.
The final HTML reader fix from processor PR #452 is merged and incorporated.
Merge the separate shared HTML note-caller fix PR #458 first, then processor PR #366 and companion source/project PRs. Nonblocking inherited PDF annotation
bounds and external metadata/URN-link handling are explicitly recorded.
''')
accept={'status':'accepted','scope':[660,703],'accepted_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physical_scans':44,'source_pages':list(range(660,704)),'accepted_prefix':703,'total_scans':703,'remaining_scans':0,'next_scan':None,'unresolved_source_readings':0,'source_recipe_sha256':sha(D/'encoding_recipe.json'),'file_sha256':{n:sha(D/n)for n in ['encoding_recipe.json','source_approval.json','checklist.json','human_questions.json','inventory_update.json','README.md']},'final_gate_sha256':sha(B/'all_acceptance_gates_passed.json'),'review_files':{str(p.relative_to(D)):sha(p)for p in (D/'review_evidence').rglob('*')if p.is_file()},'artifacts_sha256':gate['artifacts'],'PDF_pages':gate['PDF_pages'],'processor_inputs_manifest':'review_evidence/final/full_build_receipt_current.json','generated_projects_manifest':'review_evidence/final/presentation/input_manifest.json','nonblocking_limitations':gate['limits'],'publication_status':'Accepted; Git transport and merge status are tracked by the linked pull requests.','pull_requests':{'processor':366,'source':62,'projects':122,'merged_exporter_dependency':452,'html_caller_dependency':json.loads((B/'html_note_callers_fix/delivery.json').read_text())['pull_request']}}
(D/'acceptance.json').write_text(json.dumps(accept,ensure_ascii=False,indent=2)+'\n')
p=S/'progress.json';v=json.loads(p.read_text());assert v['accepted_scans']==list(range(1,660));v.update(accepted_scans=list(range(1,704)),in_progress=[],next_scan=None);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
p=S/'README.md';p.write_text('''# Heidenheim–Marmorstein Yom Kippur daytime maḥzor

All 703 physical scans are accepted, including front matter, services and appendices.
The authoritative final batch is `batches/neilah_close_evening_appendices_s660_s703/acceptance.json`;
`progress.json` records complete documentary coverage. Missing English remains absent.
Independent source, encoding/alignment/order and final PDF/HTML review evidence is
preserved per batch. Historical uncertainties and explicitly reconstructed readings
remain in their original evidence; they are not new unresolved disputes.

The expanded project adds a bounded after-fast closing module. It does not claim a
complete expanded Yom Kippur daytime service. The current Divine Name, role, citation,
source-link and conditional conventions apply to the full documentary encoding.
The shared logical maqaf-reflow amendment is recorded in
`conventions/maqaf_line_reflow_2026_12_14/amendment.json`.
See `conventions/divine_names_2026_12_09/amendment.json` for the earlier retrospective
amendment and later batch receipts for its independently reviewed continuation.
''')
p=R/'specs/MARMORSTEIN_YOM_KIPPUR_DAY.md';t=p.read_text().replace('scans660–703','scans 660–703').replace('Current accepted coverage: scans 1–659 of 703. 44 remain; continue at scan 660.','Current accepted coverage: all 703 physical scans. No scans remain. The complete documentary volume is accepted; expanded coverage is the bounded after-fast closing module.').replace('- [ ] Accept Neʿilah conclusion, evening service and appendices, scans 660–703','- [x] Accept Neʿilah conclusion, evening service and appendices, scans 660–703').replace('This batch is in progress; accepted coverage remains659/703 until all gates pass.','All source, encoding, technical and independent final PDF/HTML gates passed; coverage is 703/703.');p.write_text(t+'\n\n## Accepted final installment, scans 660–703\n\nAll 703 physical scans are accepted, including front matter and appendices. The\nfinal 44 scans complete Neʿilah, the after-fast evening service, lunar blessing,\nKaddish appendix and memorial prayers. All human source-reading questions are resolved;\nsource readings, actual canonical ranges, language omissions, local directions,\nquotation/verse boundaries and the bounded expanded closing order have independent\napproval. Earlier English service files lose only empty wrapper divisions, with\nunchanged words, calls and nondivision nodes recorded in the comparison proof.\n\nFinal documentary Hebrew and parallel PDF/HTML, and the seven-page expanded closing\nmodule, have independent hash-bound presentation approval. See the source batch\n`batches/neilah_close_evening_appendices_s660_s703/acceptance.json` for exact counts,\nartifacts, schema/feature/name/registry/reference checks, full test results and\nreview provenance. Images and binaries remain outside Git. The exporter Contents fix PR #452 is merged and incorporated. Merge the separate\nshared HTML note-caller fix PR #458 before processor PR #366, then sources #62 and projects #122. This completes the documentary volume; a complete expanded daytime\nYom Kippur service is not claimed.\n')
amend=S/'conventions/maqaf_line_reflow_2026_12_14';amend.mkdir(parents=True,exist_ok=True)
shutil.copyfile(F/'whole_volume_reflow_amendment.json',amend/'amendment.json')
for convention in ['apparatus_punctuation_2026_12_14','haftarah_citation_placement_2026_12_14','all_scriptural_citation_placement_2026_12_14']:
 punc=S/'conventions'/convention/'amendment.json';m=json.loads(punc.read_text());m.update(status='accepted',final_gate_sha256=sha(B/'all_acceptance_gates_passed.json'));punc.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print('ACCEPTED_AND_PROMOTED703/703',len(promoted),'project/settings changes; commit/push pending')
