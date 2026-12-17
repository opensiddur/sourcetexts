"""Fail closed on hash-bound source, code, rebuild and presentation approval."""
from pathlib import Path
import hashlib,json,re
from pypdf import PdfReader
B=Path('/tmp/yk-day/next_s660');F=B/'final_presentation_v16';R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');reports={}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(rel):
 p=B/rel;assert p.is_file(),f'Missing required evidence: {rel}';reports[rel]=sha(p);return json.loads(p.read_text())
def passed(d):
 s=str(d.get('status',d.get('decision',''))).lower();assert ('approved'in s or s=='pass'or s.startswith('pass_')),s
 assert not d.get('blockers'),d.get('blockers')
 assert not d.get('blocking_findings'),d.get('blocking_findings')
source=bind('source_approval.json');assert source['status']=='approved_source_only_not_batch_acceptance';assert source['scans']==list(range(660,704));assert not source['human_unresolved']
for name,h in source['source_candidates'].items():assert sha(B/'resolved_candidates'/name)==h
recipe=sha(B/'authoring/encoding_recipe.rendering_candidate.json')
passed(bind('canonical_code_review/independent_astra_v16.json'))
for rel in ['shared_maqaf_reflow_review_f10_v4/independent_review.json','shared_writer_equivalence_review_v5_r2/independent_review.json','qualified_source_note_review_v6/independent_review.json']:
 passed(bind(rel))
amend=bind('current_approved_code_amendments.json');passed(amend);patch={v['path']:v for v in amend['files']};assert len(patch)==12
for v in patch.values():assert sha(R/v['path'])==v['candidate_sha256']
m=bind('canonical_code_review/manifest_v16.json')
for v in m['files']:assert sha(R/v['path'])==(patch[v['path']]['candidate_sha256']if v['path']in patch else v['sha256']),v['path']
passed(bind('neilah_name_context_review/independent_review_f8.json'))
m=bind('neilah_name_context_review/manifest_v3.json');assert all(sha(R/v['path'])==v['sha256']for v in m['files'])
for rel in ['final_independent_encoding_review/review_f3.json','final_independent_encoding_review/review_f7_provenance.json','final_independent_encoding_review/review_f10_data.json','final_independent_encoding_review/review_f10_written.json']:
 passed(bind(rel))
bind('final_independent_encoding_review/f10_written/own_classifier.json');bind('final_presentation_v15/whole_volume_reflow_amendment.json')
passed(bind('final_independent_encoding_review/review_f12_punctuation.json'))
passed(bind('final_independent_encoding_review/review_haftarah_annotation_data.json'))
written=bind('final_independent_encoding_review/review_f15_written.json');passed(written);assert written.get('written_corpus_approved') is True
passed(bind('f13_to_f10_data_amendment_equivalence.json'));passed(bind('f15_to_f13_citation_equivalence.json'))
passed(bind('final_independent_encoding_review/review_all_leading_citations_data.json'))
# This binding is constructed only from actual independent reports, with their artifact digests.
binding=bind('final_review_bindings_f16.json');passed(binding)
for rel in binding['independent_reports']:passed(bind(rel))
for profile in ['documentary_hebrew','documentary_parallel','yom_kippur_conclusion_maariv']:
 for name in ['book.pdf','book.html']:assert binding['independently_approved_artifacts'][profile][name]==sha(F/'exports'/profile/name),(profile,name)
for rel in binding['machine_reports']:passed(bind(rel))
inputs=bind('final_presentation_v16/input_manifest.json');assert inputs['recipe_sha256']==recipe;assert all(sha(F/k)==h for k,h in inputs['files'].items())
dep=bind('final_presentation_v16/exporter_asset_dependency.json');assert dep['status']=='SHARED_HTML_FIX_INCLUDED_IN_BRANCH_NO_OVERRIDES';passed(bind('html_note_callers_fix/independent_astra_review_v2_final.json'));passed(bind('html_note_callers_fix/incorporation_review.json'));assert '158 passed' in (B/'html_note_callers_fix/feature_branch_targeted_tests.log').read_text();scope=bind('html_note_callers_fix/test_scope_sufficiency_review.json');passed(scope);assert scope['actual_R_hash_audit']['sha256']==sha(B/'current_approved_code_amendments.json');disposition=bind('html_note_callers_fix/optional_broad_suite_disposition.json');assert disposition['classification']=='INTENTIONALLY_STOPPED_OPTIONAL_DIAGNOSTIC_NOT_PASS' and not disposition['concrete_test_failures'];assert disposition['log_sha256']==sha(B/'html_note_callers_fix/exporter_tests_final.log');assert all(sha(Path(dep['assets_path'])/v['file'])==v['actual_asset_sha256']==sha(R/'opensiddur/exporter/html/assets'/v['file'])for v in dep['files'])
passed(bind('final_presentation_v15/qa/convergence.json'));passed(bind('final_presentation_v16/pdf_carry_equivalence.json'));passed(bind('final_presentation_v16/html_rebuild_receipt.json'))
struct=bind('authoring/full_checkpoint_output_qa.json');assert not struct['xml_issues'];assert all(v['exit_code']==0 for v in struct['checks']);assert struct['recipe_sha256']==recipe
ranges=bind('authoring/actual_normalized_source_range_check.json');assert ranges['status']=='PASS'and ranges['scopes']==394 and not ranges['failures']and ranges['recipe_sha256']==recipe;assert len(ranges['corrected_reading_checks'])==4 and len(ranges['canonical_complete_provider_checks'])==2
coverage=bind('authoring/source_coverage_audit.json');assert coverage['blocks']==525 and coverage['blocks_with_unclaimed_word_chars']==0 and not coverage['gaps']
full=bind('authoring/stage_attempts/full_book_20261215T043715Z/receipt.json');assert full['status']=='FULL_SCHEMA_REBUILD_PASSED_PRIVATE_NOT_ACCEPTED'and full['before']==full['after']
rt=B/'isolated_runtime_f15';runtime=bind('isolated_runtime_f15/runtime_manifest.json')
doc=bind('html_note_callers_fix/scan_guide_amendment_review.json');passed(doc)
for group in ['production','shared_heidenheim','shared_util','shared_scan','registry','features_and_guides']:
 for path,h in full['after'][group].items():
  p=Path(path);assert sha(p)==h;rel=p.relative_to(rt)
  if str(rel)=='specs/SCAN_DIGITIZATION_INSTRUCTIONS.md':assert sha(R/rel)==doc['candidate_sha256'] and h==doc['baseline_sha256']
  else:assert sha(R/rel)==h,(group,rel)
passed(bind('authoring/stage_attempts/full_book_20261215T043715Z/schema_validation/validation.json'))
assert '3 of 3 books ok'in(F/'qa/books_check.log').read_text()
tests=bind('full_tests_final_f8_receipt.json');assert tests['status']=='PASS'and tests['exit_code']==0 and not tests['code_changed_during_tests'];assert tests['log_sha256']==sha(B/'full_tests_final_f8.log')
changed=[]
for p,h in tests['code_sha256'].items():
 if sha(R/p)!=h:
  assert p in patch and h==patch[p]['baseline_sha256']and sha(R/p)==patch[p]['candidate_sha256'],p
  changed.append(p)
assert set(changed)=={p for p,v in patch.items() if v['baseline_sha256'] is not None}
for p,v in patch.items():
 if v['baseline_sha256'] is None:assert p not in tests['code_sha256'] and sha(R/p)==v['candidate_sha256']
log=(B/'full_tests_final_f8.log').read_text(errors='replace');assert re.search(r'^Ran 6708 tests',log,re.M)and re.search(r'^OK(?: \(|$)',log,re.M)and not re.search(r'^(?:FAILED|FAIL:|ERROR: )',log,re.M)
for name,needle in [('f14_broad_current_processor_tests.log','1025 passed'),('shared_writer_equivalence_review_v5_r2/tests.log','74 passed'),('final_ruff_check.log','All checks passed!'),('final_ruff_format.log','already formatted')]:
 assert needle in(B/name).read_text(),name;reports[name]=sha(B/name)

passed(bind('html_note_callers_fix/feature_branch_all_html_tests_receipt.json'));passed(bind('current_all_importer_tests_receipt.json'))
alltests=(B/'current_all_importer_tests.log').read_text(errors='replace');assert 'passed' in alltests.splitlines()[-1] and 'failed' not in alltests.splitlines()[-1];reports['current_all_importer_tests.log']=sha(B/'current_all_importer_tests.log')
bind('project_promotion_plan.json');bind('repository_bases_and_frozen_inputs.json');bind('pr452_closeout.json')
artifacts={profile:{name:sha(F/'exports'/profile/name)for name in ['print.xml','electronic.xml','book.tex','book.html','book.pdf']}for profile in ['documentary_hebrew','documentary_parallel','yom_kippur_conclusion_maariv']}
d={'status':'ALL_ACCEPTANCE_GATES_PASSED','scans':list(range(660,704)),'accepted_prefix':703,'total_scans':703,'remaining_scans':0,'unresolved_source_questions':[],'reports':reports,'artifacts':artifacts,'PDF_pages':{p:len(PdfReader(F/'exports'/p/'book.pdf').pages)for p in artifacts},'limits':['Complete documentary volume; expanded coverage is the bounded after-fast closing module only.','Exact inherited PDF annotation rectangles and metadata BibleURN/bareArchiveidentifier links remain documented nonblocking limitations. No new unresolved reading disputes.','Earlier generated files receive the independently reviewed shared maqaf-reflow amendment; immutable source readings remain unchanged.','Exporter Contents fix PR452 is merged and incorporated. The shared HTML caller fix is incorporated locally as a separate open dependency; merge that fix before processor366 and companions62/122.']};(B/'all_acceptance_gates_passed.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print(d['status'],d['PDF_pages'])
