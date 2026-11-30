from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, re, shutil

S = Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2')
B = S / 'batches/pesuqei_close_s64_s81'
P = Path('/home/efeins/.codex/worktrees/marmorstein-day-two-processor/master')
J = Path('/home/efeins/.codex/worktrees/marmorstein-day-two-projects/master/project')
C = Path('/home/efeins/src/opensiddur-repos/output/marmorstein_rosh_hashanah_2/pesuqei_close_s64_s81/exports')
I = S / 'independent/pesuqei_close_s64_s81/final_exports'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, value): p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

for name, filename, expected in [
    ('inventory', 'day2-closing-inventory-equivalence-review.json', 'approved_metadata_equivalence_only'),
    ('navigation_annotation', 'day2-closing-navigation-annotation-review.json', None),
]:
    src = Path('/tmp') / filename
    data = read(src)
    status = data.get('status', data.get('resolution', {}).get('approval', ''))
    assert status.startswith('approved'), (name, status)
    if expected: assert status == expected
    for path, digest in data.get('inputHashes', {}).items(): assert sha(Path(path)) == digest, path
    shutil.copyfile(src, B / 'qa' / filename)

frozen = read(B / 'qa/frozen_exports.json')
checked = 0
for mapping in [*frozen['profiles'].values(), frozen['reports'], frozen['html_screenshots']]:
    for path, digest in mapping.items():
        assert sha(Path(path)) == digest, ('Changed reviewed artifact', path)
        checked += 1
inputs = read(B / 'qa/final_input_freeze.json')
for path, digest in inputs['inputs'].items(): assert sha(Path(path)) == digest, path
for path, digest in inputs['project_files'].items(): assert sha(J / path) == digest, path
for path, digest in inputs['settings'].items(): assert sha(J.parent / 'settings' / path) == digest, path
recipe = read(B / 'pesuqei_units.json')
assert len(inputs['project_files']) == 43
assert len(recipe['protected_files']) == 817
for path, digest in recipe['protected_files'].items(): assert sha(J / path) == digest, path
assert read(B / 'recipe_approval.json')['recipe_sha256'] == sha(B / 'pesuqei_units.json')
assert recipe['source_approval_sha256'] == sha(B / 'source_approval.json')
assert not read(B / 'source_approval.json')['unresolved_readings']
assert not read(B / 'checklist.json')['pending_user_questions']
assert read(B / 'qa/production_checks.json')['status'] == 'passed_production_checks'
assert not read(B / 'qa/production_checks.json')['findings']
assert read(B / 'qa/final_pdf_qa.json')['status'] == 'passed'
assert not read(B / 'qa/final_pdf_qa.json')['findings']
assert not read(B / 'qa/final_browser_qa.json')['errors']
toc = read(B / 'qa/html_toc_review.json')
assert not toc['errors']
for name, profile in toc['profiles'].items():
    assert sha(C / name / 'book.html') == profile['htmlSha256']
    for viewport in profile['viewports']:
        assert sha(Path(viewport['capture'])) == viewport['captureSha256']

reviews = {}
for kind in ['pdf', 'html']:
    raw = read(I / kind / 'response.json')
    assert raw['is_error'] is False
    blocks = re.findall(r'```(?:json)?\s*(\{.*?\})\s*```', raw['result'], re.S)
    report = json.loads(blocks[-1])
    assert report['status'] == 'approved_presentation_scope'
    assert all(f.get('severity') != 'blocking' for f in report.get('findings', []))
    report['raw_response_sha256'] = sha(I / kind / 'response.json')
    report['root_post_verification'] = {'frozen_manifest_sha256': sha(B / 'qa/frozen_exports.json'), 'all_artifacts_unchanged': True}
    write(I / kind / 'review.json', report)
    reviews[kind] = {'path': str((I / kind / 'review.json').relative_to(S)), 'sha256': sha(I / kind / 'review.json')}

now = datetime.now(timezone.utc).isoformat()
limitations = [
    'The documentary Hebrew profile retains its accepted63 settings selecting annotations from both editions. Hebrew prayer text remains Hebrew; shared English citation notes and the English rubric actually printed on Hebrew scan72 are intentional inherited behavior.',
    'Source arrows open the unique Internet Archive scan in a new tab; narrow layouts place arrows inline when no margin is available.',
    'PDF review covers all290 pages in contact overviews and targeted full-resolution samples; mechanical checks cover every page and all376 source-link rectangles. It does not claim full-resolution visual reading of every page.',
    'Six PDF outlines have valid physical-page destinations and unchanged accepted63 hierarchy. These settings do not generate a printed contents page. Four electronic Contents menus were independently checked at wide and narrow widths.',
    'Night print/electronic compiled XML remains byte-identical to accepted63. No claim of PDF byte-identity is made.',
    'Day-one/day-two source-metadata detail differs and some LaTeX overfull warnings persist, without visible clipping in inspected pages or out-of-page text in all-page mechanical checks.',
    'Only scans1–81 of385 are accepted. Yishtabach on82 and later material remain outside this acceptance.',
]
actual = {
    'status': 'accepted_exact_reviewed_artifacts', 'batch': 'pesuqei_close_s64_s81', 'accepted_utc': now,
    'human_questions': {'1024': 'Printing blemish; already omitted.', '1025': 'Printing blemish; provisional accent removed from the exact scan72 occurrence.'},
    'source_approval_sha256': sha(B / 'source_approval.json'), 'recipe_approval_sha256': sha(B / 'recipe_approval.json'),
    'production_xml_sha256': inputs['project_files'], 'frozen_manifest_sha256': sha(B / 'qa/frozen_exports.json'),
    'profiles': frozen['profiles'], 'verified_frozen_paths': checked, 'reviews': reviews,
    'supplemental_reviews': {f: sha(B / 'qa' / f) for f in ['day2-closing-inventory-equivalence-review.json', 'day2-closing-navigation-annotation-review.json', 'html_toc_review.json', 'pdf_navigation.json', 'shared_annotation_clarification.json']},
    'exporter_dependency': {'pr': 349, 'status': 'merged_integrated_closed_out', 'evidence': '../../exporter_pr349_closeout.json'},
    'limitations': limitations,
}
write(C / 'accepted_manifest.json', actual)
write(B / 'qa/accepted_artifacts.json', actual)
acceptance = {
    'status': 'accepted', 'accepted_utc': now, 'batch': 'pesuqei_close_s64_s81', 'scans': list(range(64,82)),
    'scan_count': 18, 'book_total_scans': 385, 'cumulative_accepted_scans': 81, 'remaining_scans': 304, 'next_scan': 82,
    'documentary_source_units': 21, 'documentary_witnesses': 40, 'validated_production_documents': 43, 'protected_existing_files': 817,
    'source_pages_sha256': sha(B / 'working/adjudicated_pages.json'), 'raw_source_sha256': sha(B / 'working/readings.json'),
    'source_approval_sha256': sha(B / 'source_approval.json'), 'recipe_approval_sha256': sha(B / 'recipe_approval.json'),
    'reviews': reviews, 'artifact_manifest': 'qa/accepted_artifacts.json', 'artifact_manifest_sha256': sha(B / 'qa/accepted_artifacts.json'),
    'source_closure': 'human_source_closure.json', 'production_equivalence': 'qa/production_equivalence_review.json',
    'mechanical_checks': 'qa/production_checks.json', 'inventory_metadata_equivalence': 'qa/day2-closing-inventory-equivalence-review.json',
    'server_settings_cases': 27, 'browser_settings_cases': 27, 'pdf_profiles': 6, 'pdf_pages': 290, 'source_link_rectangles': 376, 'html_profiles': 4,
    'pending_user_questions': [], 'unresolved_reading_disputes': [], 'next_question_number': 1026,
    'scope_notes': ['Complete source, guideline, identity, alignment, recitation, code, mechanical and independent presentation gates closed.', 'Source readings cover all18 physical scans, including both languages on scans80–81.', 'Canonical identities reused; repeated transclusions and untranslated English omissions remain explicit and independently verified.'],
    'limitations': limitations,
}
write(B / 'acceptance.json', acceptance)
d = read(B / 'checklist.json')
d.update(status='accepted', accepted=True, acceptance_record='acceptance.json', pending_user_questions=[])
evidence = {
    'adjudication': ['human_source_closure.json', 'human_answers_1024_1025.json', 'source_approval.json'],
    'encoding': ['qa/production_equivalence_review.json', 'qa/production_generation.log'],
    'alignment': ['qa/production_equivalence_review.json', 'qa/production_checks.json'],
    'recitation_conditions': ['qa/production_checks.json', 'qa/frozen_exports.json'],
    'independent_encoding_order_audit': ['qa/final_review_binding.json', 'human_source_closure.json', 'qa/production_equivalence_review.json'],
    'mechanical_checks': ['qa/production_checks.json', 'qa/final_pdf_qa.json', 'qa/final_browser_qa.json'],
    'exports': ['qa/frozen_exports.json', 'qa/accepted_artifacts.json'],
    'independent_presentation_review': ['../../' + r['path'] for r in reviews.values()] + ['qa/day2-closing-navigation-annotation-review.json', 'qa/html_toc_review.json'],
    'acceptance': ['acceptance.json', 'qa/accepted_artifacts.json'],
}
for key, gate in d['gates'].items():
    gate['prior_status'] = gate['status']; gate['status'] = 'passed'
    if key in evidence: gate['evidence'] = evidence[key]
write(B / 'checklist.json', d)
d = read(B / 'active_work_checkpoint.json')
d.update(status='accepted', jobs=[], production_projects_unchanged=False, production_projects_written=True,
         current_pending_source_questions=[], remaining_guideline_amendments=[], next_steps=[],
         source_review_current='human_source_closure.json', acceptance_record='acceptance.json',
         next_scan_page=82, accepted_complete_scans=81, presentation_status='Approved exact frozen artifacts; bounded inventory, annotation and navigation caveats closed.')
write(B / 'active_work_checkpoint.json', d)
d = read(S / 'progress.json')
for key in ['encoded_scan_pages','accepted_scan_pages','independently_reviewed_scan_pages','source_approved_scan_pages']: d[key] = 81
for key in ['accepted_scans','source_reading_approved_scans']: d[key] = list(range(1,82))
for key in ['not_yet_encoded_scan_pages','not_yet_fully_encoded_scan_pages']: d[key] = 304
d.update(pending_user_questions=[], draft_encoded_scans=[], draft_prayer_modules=0, draft_prayer_witnesses=0,
         encoded_prayer_modules=145, encoded_prayer_witnesses=259, next_scan_page=82,
         latest_accepted_batch='batches/pesuqei_close_s64_s81/acceptance.json', active_batch=None,
         conditionally_reviewed_source_scans=[], draft_artifact_scope='No pending draft material in scans1–81.',
         next_work='Start the next substantial batch at scan82, Yishtabach. Close all source, encoding and presentation gates before accepting the batch.',
         independent_review='Scans1–81 accepted through complete source, guideline, alignment/order/condition, mechanical and independent PDF/HTML review. Questions1024/1025 resolved; no pending source readings.',
         encoded_scope='Front matter1–4, second-night5–24, morning opening/study25–45 and Pesuqei deZimrah46–81 through Nishmat/ShokhenAd/Befi/Uvemaqhalot accepted. Missing English stays absent.',
         module_count_scope='Documentary source units47+62+15+21=145 and259 witnesses; service/provider XML are not additional source units.',
         closing_pesuqei_review_note='Scans64–81 accepted:21units40witnesses,43 validated production documents,817 protected files,6PDF/4HTML approvals,27-case server/client settings matrices. See batches/pesuqei_close_s64_s81/acceptance.json.')
write(S / 'progress.json', d)
p = P / 'specs/MARMORSTEIN_ROSH_HASHANAH_2_CHECKLIST.md'
s = p.read_text(encoding='utf-8'); marker = '## Closing Pesuqei deZimrah installment: scans64–81'; at = s.index(marker)
s = s[:at] + '''## Closing Pesuqei deZimrah installment: scans64–81

- [x] Inventory18 physical pages through Nishmat, Shokhen Ad, Befi and Uvemaqhalot; identify both languages on scans80–81.
- [x] Complete primary and blind independent image readings, with the user-selected Sol/medium fallback.
- [x] Close human1024/1025 as printing blemishes; independently approve exact source and recipe hashes.
- [x] Preserve biblical citation notes, source alternatives and English translation gaps; reuse174 actual canonical correspondences.
- [x] Generate and validate43 production XML documents (40 witnesses and3 service spines); independently verify817 protected files.
- [x] Independently approve code, guidelines, alignment, recitation order and conditions; pass37 focused tests plus16 subtests.
- [x] Pass schema, names, features, registry and reference checks, plus27 server and27 browser settings cases.
- [x] Freeze and independently approve six PDFs and four HTML exports; check all290 PDF pages mechanically and376 source links, with contact overviews and targeted visual samples.
- [x] Close source-link, mixed-page provenance, Contents/bookmark and inherited bilingual-annotation checks without changing frozen exports.
- [x] Regenerate global inventory metadata and independently verify all385 rows, unchanged facsimile URLs and unchanged367 other rows.
- [x] Record complete-scan acceptance before advancing.

Current accepted coverage is81/385, with304 scans remaining. Resume at scan82
(Yishtabach). Exact approvals, review scopes, preserved presentation limitations
and artifact hashes live in `batches/pesuqei_close_s64_s81/acceptance.json` and
`qa/accepted_artifacts.json` in the source repository. Hebrew documentary output
retains its existing settings selecting citation annotations from both editions.
Night compiled XML remains byte-identical; PDF byte-identity is not claimed.
Exporter PR349 is merged and integrated; remaining merge order is processor331,
then projects110. No additional exporter fix is required for this batch.
'''
p.write_text(s, encoding='utf-8')
shutil.copyfile('/tmp/day2_accept_closing.py', B / 'qa/tools/day2_accept_closing.py')
shutil.copyfile('/tmp/day2_closing_inventory.py', B / 'qa/tools/day2_closing_inventory.py')
print(f'ACCEPTED64–81;81/385complete;304remaining;next82. Verified {checked} frozen paths,43 production files,817 protected files.')
