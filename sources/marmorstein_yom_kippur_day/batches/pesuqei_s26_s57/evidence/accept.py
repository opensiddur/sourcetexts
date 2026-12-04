from pathlib import Path
from hashlib import sha256
import json
b=Path(__file__).parent;v=b/'review';target=Path('/tmp/yk-day/sources/marmorstein_yom_kippur_day/batches/pesuqei_s26_s57')
d=lambda p:sha256(Path(p).read_bytes()).hexdigest()
def write(p,value):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def assert_manifest(path):
 r=json.loads(path.read_text(encoding='utf-8'));bad=[p for p,h in r['files'].items() if d(p)!=h];assert not bad,bad;return r
source=json.loads((b/'adjudication/source_approval.json').read_text(encoding='utf-8'));assert source['status']=='approved_source_only' and source['working_readings_sha256']==d(b/'adjudication/resolved.json')
assert_manifest(b/'encoding_freeze.json');encoding=json.loads((b/'encoding_approval.json').read_text(encoding='utf-8'));assert encoding['status']=='approved_encoding_and_documentary_order_only';assert encoding['freeze']['sha256']==d(b/'encoding_freeze.json')
code=json.loads((b/'code_approval.json').read_text(encoding='utf-8'));assert code['status']=='approved_code_only';assert all(d(p)==h for p,h in code['input_artifact_sha256'].items())
presentation={}
for kind in ['pdf','html']:
 manifest=v/f'frozen_{kind}.json';assert_manifest(manifest)
 rawfile=v/f'{kind}_review.raw.json';raw=json.loads(rawfile.read_text(encoding='utf-8'));assert not raw.get('is_error');text=raw['result'];r=json.loads(text[text.index('{'):text.rindex('}')+1]);assert r['verdict']=='approved' and not r.get('blockers')
 receipt={'status':'approved_'+kind+'_presentation_only','review':r,'model_usage':raw.get('modelUsage'),'requested_model':'claude-opus-5-5','requested_effort':'medium','raw_review_sha256':d(rawfile),'frozen_manifest_sha256':d(manifest),'root_verified_all_frozen_file_hashes':True}
 write(v/f'{kind}_approval.json',receipt);presentation[kind]={'approval_sha256':d(v/f'{kind}_approval.json'),'raw_review_sha256':d(rawfile),'manifest_sha256':d(manifest)}
receipt={'status':'accepted','scope':{'first_scan':26,'last_scan':57,'physical_scans':32,'earlier_accepted':[1,25],'total_book_scans':703,'accepted_total':57,'remaining':646,'next_scan':58,'next_text':'Nishmat'},'source_approval_sha256':d(b/'adjudication/source_approval.json'),'source_resolved_sha256':d(b/'adjudication/resolved.json'),'encoding_approval_sha256':d(b/'encoding_approval.json'),'code_approval_sha256':d(b/'code_approval.json'),'presentation':presentation,'gates':{'all32images_primary_and_blind_independent_read':'passed','all_Hebrew_fine_marks_independently_compared':'passed','human_questions':'both46raisedstrokes classified printing blemishes; no unresolved readings','guidelines_canonical_identity_alignment_documentary_order':'approved','schema':'170XML passed RelaxNG+Schematron through actual guarded build','tests':'16passed plus5subtests;13importer and3UTF8guards','lint_format':'passed;701Pythonfiles formatted','registry':'41302records;0errors/0warnings/0notes including reference database crosscheck','names_features_books':'passed;2of2settings profiles','final_pdf':'independently approved both;22HEpages/51parallelpages','final_html':'independently approved both;390/1280browser coverage and source-link/return/contents/notes/settings checks'},'limited_scope':'Documentary daytime witnesses only; complete/expanded Shacharit remains future work. No missing English is supplied.','exporter_dependency':'PR365 merged17f63399756deac8259958d7db18ece674eab804','durable_output':'/home/efeins/src/opensiddur-repos/output/marmorstein_yom_kippur_day/pesuqei_s26_s57/','approvals_match_current_hashes':True}
write(b/'acceptance.json',receipt);write(target/'acceptance.json',receipt);write(target/'checklist.json',{'status':'accepted','range':[26,57],'gates':receipt['gates'],'acceptance_sha256':d(b/'acceptance.json')})
progress=target.parents[1]/'progress.json';write(progress,{'total_scans':703,'accepted_scans':list(range(1,58)),'in_progress':[],'next_scan':58})
print('Accepted32scans;57of703accepted;646remain; next58Nishmat')
