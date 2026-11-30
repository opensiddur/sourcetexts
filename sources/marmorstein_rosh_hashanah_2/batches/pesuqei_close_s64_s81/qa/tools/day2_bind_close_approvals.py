from pathlib import Path
import json,hashlib,shutil,subprocess
B=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2/batches/pesuqei_close_s64_s81')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
closure=json.loads(Path('/tmp/day2-close-human-source-closure.json').read_text(encoding='utf-8'));assert closure['status']=='approved_source_and_structure_only'
for item in closure['input_hashes'].values():assert sha(Path(item['path']))==item['sha256'],item
shutil.copyfile('/tmp/day2-close-human-source-closure.json',B/'human_source_closure.json')
r=json.loads((B/'pesuqei_units.json').read_text(encoding='utf-8'));unbound=sha(B/'pesuqei_units.json');assert r['source_approval_sha256'] is None
approval={'status':'approved_source_only','batch':'pesuqei_close_s64_s81','reviewer':'GPT-6.2 Sol configured medium; prior Claude Opus5.5 encoding review; authoritative human1024/1025 adjudications','scan_pages':list(range(64,82)),'unit_stems':closure['verification']['ordered_units'],'working_readings_sha256':sha(B/'working/readings.json'),'working_adjudicated_pages_sha256':sha(B/'working/adjudicated_pages.json'),'segmentation_proof_sha256':sha(B/'segmentation_proof.json'),'human_answer_sha256':sha(B/'human_answers_1024_1025.json'),'source_and_structure_closure_sha256':sha(B/'human_source_closure.json'),'unresolved_readings':[]}
write(B/'source_approval.json',approval);r['source_approval_sha256']=sha(B/'source_approval.json');write(B/'pesuqei_units.json',r)
old=json.loads((B/'pesuqei_units.json').read_text(encoding='utf-8'));old['source_approval_sha256']=None;raw=(json.dumps(old,ensure_ascii=False,indent=2)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==unbound
write(B/'recipe_approval.json',{'status':'approved_source_and_structure_only','batch':'pesuqei_close_s64_s81','reviewer':approval['reviewer'],'recipe_sha256':sha(B/'pesuqei_units.json'),'unbound_recipe_sha256':unbound,'source_and_structure_closure_sha256':sha(B/'human_source_closure.json'),'source_approval_sha256':sha(B/'source_approval.json'),'approval_pointer_only':True,'prior_encoding_review_binding':'qa/final_review_binding.json','human_answers':'human_answers_1024_1025.json'})
repo=B.parents[3];rel=str((B/'qa/prospective_v2_documents.json').relative_to(repo));old_manifest=subprocess.check_output(['git','-C',str(repo),'show','HEAD:'+rel]);(B/'qa/previous_reviewed_documents.json').write_bytes(old_manifest)
print('Source and recipe current approval bindings closed; prior43-document review manifest preserved.')
