"""Finalize exact H XML/PDF and independently reviewed HTML-only supplement."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib, shutil
B=Path(__file__).parent
H=B/'review_candidate_H'
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day')
P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master')
D=S/'batches/selichot_s206_s261'
O=Path('/home/efeins/src/opensiddur-repos/output/marmorstein_yom_kippur_day/selichot_s206_s261')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,j):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
def copy(a,b):
 b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
closure=json.loads((B/'final_gate_approvals.json').read_text())
assert closure['status']=='all_final_gates_approved'
required={'source_s206_213','source_s214_223','source_s224_233','source_s234_243','source_s244_255','source_s256_261','source_H_closure','code_H','PDF_hebrew','PDF_parallel','HTML_final','exporter_372','exporter_373'}
assert {x['gate'] for x in closure['approvals']}==required
assert len(closure['approvals'])==len(required)
expected_reports={f'source_s{a}_{b}':B/f'review_candidate_E/encoding_reviews/s{a}_{b}_astra.json' for a,b in [(206,213),(214,223),(224,233),(234,243),(244,255),(256,261)]}
expected_reports.update(source_H_closure=H/'encoding_reviews/source_encoding_closure.json',code_H=H/'encoding_reviews/code_review_astra.json',PDF_hebrew=H/'release_review/documentary_hebrew_presentation_astra.json',PDF_parallel=H/'release_review/documentary_parallel_presentation_astra.json',HTML_final=H/'final_html/qa/final_html_approval.json',exporter_372=B/'qualified_exporter_review.json',exporter_373=B/'html_reader_fixes_review.json')
assert {x['gate']:x['path'] for x in closure['approvals']}=={k:str(v) for k,v in expected_reports.items()}
for gate,path in expected_reports.items():
 review=json.loads(path.read_text())
 if gate=='exporter_372':assert review['status']=='approved_focused_qualified_annotation_lookup_fix_with_documented_parallel_policy_limit'
 elif gate=='exporter_373':assert review['decision']=='APPROVED: corrected narrow HTML-only implementation; no unresolved findings in reviewed diff.'
 else:assert review['status']=='approved'
progress=json.loads((S/'progress.json').read_text());assert progress['accepted_scans']==list(range(1,206))
scope=json.loads((D/'scope.json').read_text());assert (scope['first_scan'],scope['last_scan'])==(206,261)
check=json.loads((D/'checklist.json').read_text());assert 'commit_and_push_three_PRs' in check['gates']
w=json.loads((D/'working_status.json').read_text())
assert json.loads((B/'final_metadata_audit.json').read_text())['status']=='approved'
assert (R/'specs/MARMORSTEIN_YOM_KIPPUR_DAY.md').is_file()
source_approval=json.loads((D/'source_approval.json').read_text())
assert source_approval['status']=='approved_source_only' and source_approval['pending_human_questions']==[]
assert sha(D/'resolved.json')==sha(H/'evidence/recipe_draft.json')==source_approval['working_readings_sha256']
assert sha(D/'source_pages_resolved.json')==sha(H/'evidence/working_source_pages.json')==source_approval['source_pages_sha256']
assert json.loads((D/'encoding_recipe.json').read_text())['resolved_sha256']==sha(D/'resolved.json')
for entry in source_approval['reviews']:
 assert sha(D/entry['path'])==entry['sha256']
for entry in json.loads((H/'inputs.json').read_text())['files']:
 assert sha(H/entry['path'])==entry['sha256']
for name in ['continuation.py','selichot_opening.py']:
 assert sha(R/'opensiddur/importer/marmorstein_yom_kippur_day'/name)==sha(H/'code'/name)
assert sha(R/'opensiddur/tests/importer/test_marmorstein_yom_kippur_day_selichot.py')==sha(H/'code/test_marmorstein_yom_kippur_day_selichot.py')
for entry in closure['approvals']:
 assert sha(Path(entry['path']))==entry['sha256'],entry
html_approval=json.loads((H/'final_html/qa/final_html_approval.json').read_text())
assert html_approval['status']=='approved'
assert html_approval['inputs_sha256']==sha(H/'final_html/inputs.json')
for entry in html_approval['artifacts']:
 assert sha(Path(entry['path']))==entry['sha256']
expected_HTML={str(H/'final_html'/x['profile']/'book.html'):x['final_html_sha256'] for x in json.loads((H/'final_html/inputs.json').read_text())['outputs']}
assert len(html_approval['artifacts'])==2
assert {x['path']:x['sha256'] for x in html_approval['artifacts']}==expected_HTML
actual=[]
for entry in json.loads((H/'frozen_xml_manifest.json').read_text())['files']:
 p=P/'project'/entry['path'];assert sha(p)==entry['sha256'],p
 actual.append(entry)
assert len(actual)==828
for entry in json.loads((H/'production_equality.json').read_text())['settings']:
 assert sha(Path(entry['path']))==entry['sha256']
for prof in ['documentary_hebrew','documentary_parallel']:
 review=json.loads((H/'release_review'/(prof+'_presentation_astra.json')).read_text())
 assert review['status']=='approved' and review['findings']==[]
 assert sha(H/'exports_release'/prof/'book.pdf')==review['pdf']['sha256']
 assert sha(H/'exports_release'/prof/'book.tex')==review['source_TeX']['sha256']
 assert 'Manual loop completed in 3 lualatex pass(es)' in (H/'release_jobs'/(prof+'.log')).read_text()
for entry in json.loads((H/'final_html/inputs.json').read_text())['outputs']:
 assert sha(Path(entry['path']))==entry['final_html_sha256']
 assert sha(H/'exports_release'/entry['profile']/'electronic.xml')==entry['compiled_xml_sha256']
for entry in json.loads((H/'final_html/inputs.json').read_text())['code']:
 assert sha(R/entry['path'])==entry['sha256']
put(D/'review_evidence/final_production_xml_manifest.json',{'status':'all_828_production_XML_byte_identical_to_approved_H','files':actual,'frozen_manifest_sha256':sha(H/'frozen_xml_manifest.json')})
# Preserve every nonimage frozen input at the exact relative path in its manifest.
for entry in json.loads((H/'inputs.json').read_text())['files']:
 src=H/entry['path'];assert src.suffix.lower() not in {'.jpg','.jpeg','.png','.pdf','.sqlite'}
 copy(src,D/'review_evidence/candidate_H'/entry['path'])
# Preserve history and current evidence; no screenshots or source images in Git.
for cand in ['B','C','D','E','F','G','H']:
 root=B/('review_candidate_'+cand)
 for sub in ['encoding_reviews','qa','production_equivalence','release_review']:
  for src in (root/sub).rglob('*'):
   if src.is_file() and src.suffix in {'.json','.py','.mjs','.log','.md'} and src.stat().st_size<10_000_000:
    copy(src,D/'review_evidence'/('candidate_'+cand)/sub/src.relative_to(root/sub))
for name in ['inputs.json','exporter_inputs.json','frozen_xml_manifest.json','compiled_pairing_report.json','code_tests.log','validation_report.json','production_equality.json','production_regeneration.log']:
 copy(H/name,D/'review_evidence/candidate_H'/name)
for src in (H/'code').glob('*.py'):copy(src,D/'review_evidence/candidate_H/code'/src.name)
for src in (H/'final_html').rglob('*'):
 if src.is_file() and src.suffix in {'.json','.log','.py','.mjs','.md'}:
  copy(src,D/'review_evidence/candidate_H/final_html'/src.relative_to(H/'final_html'))
for name in ['qualified_exporter_review.json','html_reader_fixes_review.json','qualified_exporter_tests.log','html_reader_relevant_tests.log','navigation_before_fixed_fixture.log']:
 copy(B/name,D/'review_evidence/exporter_dependencies'/name)
copy(B/'final_gate_approvals.json',D/'review_evidence/final_gate_approvals.json')
copy(B/'final_metadata_audit.json',D/'review_evidence/final_metadata_audit.json')
copy(Path(__file__),D/'review_evidence/acceptance_finalization.py')
O.mkdir(parents=True,exist_ok=True)
for prof in ['documentary_hebrew','documentary_parallel']:
 for name in ['book.pdf','book.tex','print.xml','electronic.xml']:
  copy(H/'exports_release'/prof/name,O/prof/name)
 copy(H/'final_html'/prof/'book.html',O/prof/'book.html')
 copy(H/'exports_release'/prof/'book.html',O/'rejected_original_H'/(prof+'.html'))
for sub in ['release_review','qa/html','final_html/qa']:
 shutil.copytree(H/sub,O/sub,dirs_exist_ok=True)
copy(H/'final_html/inputs.json',O/'final_html/inputs.json')
# The running launcher snapshot is historical; completed logs and PDF hashes govern.
for prof in ['documentary_hebrew','documentary_parallel']:
 copy(H/'release_jobs'/(prof+'.json'),D/'review_evidence/candidate_H/release_jobs'/(prof+'_launcher_snapshot.json'))
 copy(H/'release_jobs'/(prof+'.log'),O/'build_logs'/(prof+'.log'))
 put(D/'review_evidence/candidate_H/release_jobs'/(prof+'_completed.json'),{'status':'finished','passes':3,'pdf_sha256':sha(O/prof/'book.pdf'),'completion_log_sha256':sha(O/'build_logs'/(prof+'.log')),'launcher_snapshot_note':'Launcher JSON remained running after child completion; successful final log, artifact and independent PDF review establish completion.'})
artifacts=[{'path':str(p.relative_to(O)),'sha256':sha(p),'bytes':p.stat().st_size}for p in sorted(O.rglob('*'))if p.is_file() and p.name!='artifact_manifest.json']
put(O/'artifact_manifest.json',{'status':'accepted_documentary_prefix','scope':[206,261],'accepted_total':261,'total_scans':703,'output_directory':str(O),'files':artifacts,'approved_inputs':closure})
copy(O/'artifact_manifest.json',D/'artifact_manifest.json')
progress.update(accepted_scans=list(range(1,262)),in_progress=[],next_scan=262);put(S/'progress.json',progress)
scope.update(status='accepted',accepted_total=261,remaining=442);put(D/'scope.json',scope)
gates={
'full_page_primary_and_independent_blind_readings':'All 56 physical scans; immutable readings and rejected attempts retained',
'source_guidelines_alignment_order':'Six complete E packets plus approved F/G/H source/encoding closures; human1–15 settled',
'canonical_ranges':'1,913 range checks; 162 conditional routes; 10 direct canonical facsimile cases; 16,538 raw per-edition identities without duplicate providers',
'schema':'125 current generated documents validated; all 828 production XML files exactly equal frozen H',
'names_features_registry_books':'all passed',
'book_tests':'118 tests and 150 subtests; focused 20 tests and 35 subtests',
'annotation_exporter_tests':'2,525 tests and 2,363 subtests; independent exact-code approval',
'HTML_exporter_tests':'205 tests and 753 subtests; independent code and browser approval',
'compiled_pairing':'483 expected bilingual spoken parts pair correctly',
'production_equality':'All 828 XML files and both settings byte-identical to approved frozen H; HTML-only373 supplement uses identical compiled electronic XML',
'independent_final_PDF_HTML':'Both PDFs approved through colophons; accepted earlier pages pixel-identical. Both corrected HTML profiles independently approved including whole-section desktop/mobile, navigation, notes and conditional states.'}
acceptance={'status':'accepted','scope':scope,'source_sha256':{n:sha(D/n)for n in ['resolved.json','encoding_recipe.json','source_approval.json','source_pages_resolved.json']},'approvals':closure,'production_manifest_sha256':sha(D/'review_evidence/final_production_xml_manifest.json'),'artifact_manifest_sha256':sha(D/'artifact_manifest.json'),'gates':gates,'exporter_dependencies':[369,370,371,372,373],'merge_order':'exporter369/370/371/372/373 before processor366, then revalidate projects122; sources62 carries source evidence','durable_output':str(O),'limits':'Documentary prefix through 261 only; remaining 442 scans, continuation at 262. Selichot and expanded daytime service remain incomplete. No substitute translations. Earlier accepted critically uncertain teyas(s)ed remains explicitly marked.','historical_status_note':'Immutable provisional snapshots and rejected candidates remain as history; this acceptance and progress.json govern current status. Original H HTML rejected; final_html supplement is the delivered approved HTML.','recorded_utc':datetime.now(timezone.utc).isoformat()}
put(D/'acceptance.json',acceptance)
check.update(status='accepted',accepted_total=261,unresolved=[])
check['gates'].update({k:'completed; see acceptance.json and exact-hash independent review evidence'for k in check['gates'] if k!='commit_and_push_three_PRs'})
check['gates']['commit_and_push_three_PRs']='Accepted source, processor and project content prepared for companion commits and push; GitHub delivery verification recorded separately after push.';put(D/'checklist.json',check)
w.update(status='accepted',accepted_prefix=261,human_questions_pending=[],independent_final_encoding_review='approved',independent_final_pdf_html_review='approved',source_change_requires_regeneration='Complete; production equals reviewed H byte for byte. Current acceptance supersedes historical provisional checkpoints.');put(D/'working_status.json',w)
(D/'README.md').write_text('# Shacharit Selichot, scans 206–261\n\nAll 56 physical scans are accepted after full source, guideline, identity, alignment, order, conditional and independent final PDF/HTML review. The accepted prefix is scans 1–261 of 703; 442 remain. Continue at scan 262 within Selichot.\n\nSee acceptance.json and checklist.json for current gates and image_manifest.json for source-image hashes. Immutable primary/blind readings, rejected candidates and adjudications remain in review_evidence. Images and PDF/HTML proofs remain outside Git. Original H HTML was rejected; the independently approved final_html supplement supplies the delivered HTML. Historical provisional statuses do not override current acceptance.\n')
spec=R/'specs/MARMORSTEIN_YOM_KIPPUR_DAY.md';s=spec.read_text()
s=s.replace('- [x] Accept repetition continuation scans 152–205 (54 physical scans),\n  including independent final documentary Hebrew and parallel PDF/HTML approval.','- [x] Accept repetition continuation scans 152–205 (54 physical scans),\n  including independent final documentary Hebrew and parallel PDF/HTML approval.\n- [x] Accept Shacharit Selichot opening scans 206–261 (56 physical scans),\n  including independent final documentary Hebrew and parallel PDF/HTML approval.')
s=s.replace('Current accepted coverage: physical scans 1–205 of 703; 498 remain. Scan 206 begins Shacharit Selichot.','Current accepted coverage: physical scans 1–261 of 703; 442 remain. Continue at scan 262 within Shacharit Selichot.')
s=s.replace('Current accepted coverage: physical scans 1–205 of 703; 498 remain. Scan 206 begins\nShacharit Selichot. Receipt','At this historical checkpoint, scans 1–205 were accepted; scan 206 began\nShacharit Selichot. Receipt')
s=s.replace('output. Continue at scan 206.','output. The accepted continuation below supersedes that next-scan checkpoint.')
s=s.replace('## In-progress continuation: scans 206–261','## Accepted continuation: scans 206–261').replace('The next larger batch begins','This accepted larger batch begins').replace('end of Selichot. The accepted prefix remains 1–205 until all checklist gates pass.','end of Selichot. All acceptance gates passed; the accepted prefix is now 1–261.')
s=s.replace('These implementation\nrecords do not supersede the acceptance gates or advance the accepted prefix.','These decisions are independently reviewed and bound to the current acceptance record.')
s=s.replace('These repairs are provisional\nuntil the new frozen candidate passes the complete remaining acceptance gates.','These repairs have independent source, encoding and final PDF/HTML approval.\nThe final source/PDF candidate is H; all 828 production XML files and both settings are\nbyte-identical to its frozen manifest. All 483 bilingual spoken parts pair.\nAll 34 documentary reprises have separate paragraphs;122 Hebrew role labels\nstay local, and20 source-caption notes attach at their exact edition targets.\nThe 17 condition-caption contexts retain scope through their explicit closers.\n\nBoth PDFs converged in3 passes and passed independent review through colophons;\nall earlier accepted pages remain pixel-identical. Original H HTML exposed two\nreader-only defects, retained as rejected evidence. Separate PR 373 fixes paired\nheading Contents landings and blank rows under decided conditions. Its final\nHTML-only supplement is independently approved without changing source XML or\nPDFs. PR 372 fixes edition-qualified annotation lookup. These join369/370/371\nas processor dependencies before366, then revalidate projects122.\n\nBook checks pass118tests/150subtests; annotation-exporter suite 2,525 / 2,363;\nHTML-relevant suite 205 / 753. Current acceptance is\n`batches/selichot_s206_s261/acceptance.json`. Continue at scan 262; 442 scans remain.')
spec.write_text(s)
files=[{'path':str(p.relative_to(D)),'sha256':sha(p)}for p in sorted(D.rglob('*'))if p.is_file() and p.name not in {'evidence_manifest.json','working_evidence_manifest.json'}]
put(D/'evidence_manifest.json',{'status':'accepted','accepted_prefix':261,'files':files})
# Retain the old working manifest as a historical snapshot; it is not authoritative.
print('Accepted56newscans;261/703accepted;442remain;durableoutput',O)
