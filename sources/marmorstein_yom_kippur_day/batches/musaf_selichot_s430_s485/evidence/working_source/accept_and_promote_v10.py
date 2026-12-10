"""Promote only final hash-bound, independently accepted source and presentation."""
from pathlib import Path
import hashlib,json,os,re
B=Path(__file__).parent
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master')
P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master')
D=S/'sources/marmorstein_yom_kippur_day/batches/musaf_selichot_s430_s485'
F=B/'presentation_candidate';G=B/'full_private_rebuild_v10';V=B/'private_candidate_v10'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def atomic(p,data):
 p.parent.mkdir(parents=True,exist_ok=True);q=p.with_name(p.name+'.accepting');q.write_bytes(data);os.replace(q,p)
# All required independent closures must exist; no finding is waived by this script.
reports=['pure_structure_closure_v9.json','variant_punctuation_code_review_closure_v10.json','runtime_conditional_review_v10.json','registry_compiled_preservation_review_v10.json','final_guarded_equivalence_review_v10.json','final_presentation_review_v10/summary.json']
for name in reports:
 value=read(B/name);status=str(value.get('status','')).lower();assert status.startswith(('pass','approved','independent_presentation_review_approved')), (name,status)
assert '189 passed, 210 subtests passed' in (B/'full_importer_tests_v10.log').read_text()
assert read(G/'equivalence.json')['status']=='pass'
assert sha(D/'resolved.json')==sha(B/'recipe_candidate_v9.json')==read(D/'source_approval.json')['working_readings_sha256']
originals=read(G/'originals.json');assert len(originals)==1474
for rel,digest in originals.items():assert sha(P/'project'/rel)==digest,rel
new={x['path']:x['sha256']for x in read(V/'validation.json')['results']};assert len(new)==250
all_final={str(p.relative_to(G/'project')):sha(p)for p in(G/'project').rglob('*.xml')};assert len(all_final)==1724
for rel,digest in all_final.items():assert sha(F/'project'/rel)==digest,rel
for rel,digest in new.items():assert all_final[rel]==digest,rel
changed_old=[rel for rel,digest in originals.items()if all_final[rel]!=digest];assert len(changed_old)==2 and all(Path(x).name=='musaf_continuation_service.xml'for x in changed_old)
for rel in new:assert not(P/'project'/rel).exists(),rel
# Final review must directly bind these exact final eight files.
artifacts={str(f):sha(f)for profile in ['documentary_hebrew','documentary_parallel']for name in ['book.pdf','book.html','print.xml','electronic.xml']for f in[F/'exports'/profile/name]}
review=read(B/'final_presentation_review_v10/summary.json')
assert review['artifacts_sha256']==artifacts,'Final presentation receipt must bind exact final artifacts'
for rel in [*new,*changed_old]:atomic(P/'project'/rel,(G/'project'/rel).read_bytes())
for rel,digest in all_final.items():assert sha(P/'project'/rel)==digest,rel
promotion={'status':'pass','new_XML':250,'amended_earlier_service_files':changed_old,'earlier_unchanged_XML':1472,'total_XML':1724,'sha256':all_final,'release_submodule_pointers_untouched':True}
write(B/'production_promotion_receipt_v10.json',promotion)
progress=S/'sources/marmorstein_yom_kippur_day/progress.json';pr=read(progress);assert pr['accepted_scans']==list(range(1,430));pr.update(accepted_scans=list(range(1,486)),in_progress=[],next_scan=486);write(progress,pr)
a=read(D/'source_approval.json');a.update(batch_acceptance='accepted; final Hebrew and parallel PDF/HTML independently approved, exact final XML promoted',runtime_review='evidence/working_source/runtime_conditional_review_v10.json',guarded_rebuild_review='evidence/working_source/final_guarded_equivalence_review_v10.json',rendering_correction_review='evidence/working_source/variant_punctuation_code_review_closure_v10.json',presentation_review='evidence/working_source/final_presentation_review_v10/summary.json',encoding_approval_scope='v7 source/encoding closure plus approved v9 pure-source paragraph/genre mapping and v10 removal of two apparatus-separator spaces in two Hebrew files. Words, pointing, scopes, page events and source evidence unchanged.');write(D/'source_approval.json',a)
c=read(D/'source_reading_checkpoint.json');c.update(status='accepted',accepted_prefix=485,remaining_gates=['Commit and push all three PRs']);c.pop('accepted_prefix_unchanged',None);write(D/'source_reading_checkpoint.json',c)
checks=read(D/'checklist.json');checks.update(status='accepted_publication_pending',accepted_prefix=485,open_human_questions=[]);checks['gates'].update({
 'primary_readings':'complete;56 full pages,268 blocks; original primary records retained',
 'independent_blind_readings':'complete;56 Claude Opus5.5 medium full-page image readings, actual model and raw responses retained',
 'source_collation_and_adjudication':'complete; all56 page collations and16 human decisions; zero open readings',
 'canonical_identity_and_scope':'approved;94 reused exact associations,10 genuine new poem roots,434 bound quotation fragments',
 'encoding_guideline_alignment_order_review':'approved; separate source prose/poetry structure and documentary rows, source-backed regional alternatives',
 'schema_names_features_registry_refdb':'passed;250 new XML; actual refreshed registry/refDB and all22877 indexed bytes checked;0errors/0warnings',
 'conditional_runtime_and_canonical_range_checks':'approved;302 checks in16 actual service compiles,48 standalone transclusions,320 HTML conditional checks',
 'documentary_Hebrew_and_parallel_PDF_HTML':'complete;174-page Hebrew and400-page parallel PDFs; desktop/mobile HTML',
 'independent_final_PDF_HTML_review':'approved; full271-image v9 review plus hash-bound v10 punctuation closure and all-page/HTML equivalence checks',
 'guarded_full_rebuild_equivalence':'passed;1724 files exact,1472 earlier files unchanged,250 new plus2 approved service appends',
 'commit_push_all_three_PRs':'pending'
 });write(D/'checklist.json',checks)
acceptance={'status':'accepted','physical_scans':[430,485],'accepted_prefix':485,'total_scans':703,'remaining_scans':218,'next_scan':486,'source_pages':56,'source_blocks':268,'shared_bilingual_rows':367,'honest_hebrew_only_rows':161,'spoken_source_parts':968,'new_work_roots':10,'reused_existing_associations':94,'registered_contexts':6736,'new_XML':250,'total_XML':1724,'amended_prior_service_XML':2,'earlier_unchanged_XML':1472,'daytime_importer_tests':189,'subtests':210,'runtime_checks':302,'standalone_transclusions':48,'HTML_conditional_checks':320,'PDF_pages':{'documentary_hebrew':174,'documentary_parallel':400},'prior_PDF_pixel_identical_pages':{'documentary_hebrew':150,'documentary_parallel':353},'source_recipe_sha256':sha(D/'resolved.json'),'frozen_source_sha256':sha(D/'source_pages_adjudicated.json'),'artifacts_sha256':artifacts,'independent_final_presentation_review':'evidence/working_source/final_presentation_review_v10/summary.json','required_review_reports':['evidence/working_source/'+x for x in reports],'unresolved_source_readings':[],'translation_gaps':'English absent on476–485; preserved without substitute translations. Mixed English rubrics there belong to the Hebrew witness.','nonblocking_notes':'A nonblocking gap between a fragmented spoken abbreviation and its period, plus ordinary popup/colophon typography, remain documented in baseline visual approvals and source_abbreviation_spacing_review_v10.json. This is a joining artifact, not a source-reading dispute. The apparatus-separator gap identified by final review is corrected and freshly reviewed. This batch provides documentary routes; the incomplete short-Selichot omission notice does not invent a new expanded rite selection.'}
write(D/'acceptance.json',acceptance)
(D/'README.md').write_text('# Accepted Musaf Selichot and confession, scans 430–485\n\nAll56 physical scans are accepted after independent source reading, adjudication, encoding/guideline/alignment/order review, runtime checks and final documentary Hebrew/parallel PDF and HTML review. The volume now has485 of703 scans accepted;218 remain, next486 (יום אתא).\n\nThe source recipe preserves968 parts in87 reusable modules and528 documentary service rows. There are367 paired rows and161 genuinely Hebrew-only rows. Ten new poem roots are registered; existing canonical identities are reused. English translations are prose in the source witnesses, independently of the aligned documentary row rendition.\n\nSee acceptance.json, checklist.json, source_approval.json and evidence manifests. Historical draft/pending reports remain immutable; current acceptance supersedes them. Native images, generated artifacts and raw review image payloads stay outside Git. Portable traces retain all textual review evidence with explicit omitted-image hashes.\n',encoding='utf-8')
spec=R/'specs/MARMORSTEIN_YOM_KIPPUR_DAY.md';s=spec.read_text();s=s.replace('Current accepted coverage: physical scans1–379 of703;324 remain. Continue at scan380.','Current accepted coverage: physical scans1–485 of703;218 remain. Continue at scan486 (יום אתא).');s=s.replace('For every batch, complete and record:', '- [x] Accept the remaining Shacharit material and Torah service, scans262–323.\n- [x] Accept the Musaf opening, scans324–379.\n- [x] Accept the Musaf continuation and Avodah, scans380–429.\n- [x] Accept Musaf Selichot and confession material, scans430–485, including\n  independent final Hebrew/parallel PDF and HTML review.\n\nFor every batch, complete and record:');s+='\n## Accepted Musaf Selichot and confession: scans430–485\n\nAll56 physical scans are accepted, bringing the volume to485/703;218 remain, next486. The batch adds250 XML files and appends the two existing Musaf continuation entries. A guarded full rebuild produces1724 exact files, preserving1472 prior files byte-for-byte and permitting only the two reviewed service appends.\n\nThere are268 source blocks,87 reusable units,968 source parts and528 documentary rows:367 bilingual and161 Hebrew-only. English476–485 is absent; English directions on those leaves belong to the Hebrew witness. Existing prayer identities are reused in94 exact associations; ten genuinely new poem roots and6736 documentary contexts are registered. Biblical quotations have exact chapter/verse scope. Source paragraphs and verse clauses remain independent from documentary alignment, including14 prose English translations and seven Hebrew page-spanning clauses.\n\nFrankfurt alternatives remain complete chains, Ki Anu responses follow horizontal call/response order, and the two penalty orders rejoin one full refrain. Six optional-word settings reuse existing identities; Shabbat and regional controls are checked in true, false and undecided states. The abbreviated short-Selichot notice is preserved without guessing an unprinted omission extent.\n\nAll189 importer tests and210 subtests pass, with302 runtime assertions,48 standalone canonical/projection probes and320 actual HTML conditional checks. Final174-page Hebrew and400-page parallel PDFs and desktop/mobile HTML are independently approved; the prior150/353 PDF pages remain pixel-identical. A late signed-variant separator before a colon was removed without changing source words or points and the affected output was freshly reviewed. Acceptance records bind exact inputs, artifacts and review hashes.\n';spec.write_text(s,encoding='utf-8')
O=Path('/home/efeins/src/opensiddur-repos/output/marmorstein_yom_kippur_day');out=O/'musaf_selichot_s430_s485'
public={}
for profile in ['documentary_hebrew','documentary_parallel']:
 for name,extension in [('book.pdf','.pdf'),('book.html','.html'),('print.xml','_print.xml'),('electronic.xml','_electronic.xml')]:
  src=F/'exports'/profile/name;dst=out/(profile+extension);atomic(dst,src.read_bytes());assert sha(dst)==sha(src);public[str(dst)]=sha(dst)
  if name in ['book.pdf','book.html']:
   top=O/(profile+extension);atomic(top,src.read_bytes());assert sha(top)==sha(src);public[str(top)]=sha(top)
write(out/'acceptance.json',acceptance);write(O/'acceptance.json',acceptance)
inputs={str(p.relative_to(R)):sha(p)for p in [*(R/'opensiddur/importer/marmorstein_yom_kippur_day').glob('*.py'),R/'specs/SCAN_DIGITIZATION_INSTRUCTIONS.md',spec,R/'specs/urn_registry/poem.jsonl',R/'specs/urn_registry/siddur.jsonl',R/'pyproject.toml',R/'uv.lock']}
write(B/'accepted_input_freeze_v10.json',{'status':'accepted','processor_inputs_sha256':inputs,'source_recipe_sha256':sha(D/'resolved.json'),'source_pages_sha256':sha(D/'source_pages_adjudicated.json'),'projects_sha256':all_final,'artifacts_sha256':artifacts,'public_outputs_sha256':public})
print('Accepted430–485;485/703total;218remaining;252XMLpromoted;12publicfileshashverified.')
