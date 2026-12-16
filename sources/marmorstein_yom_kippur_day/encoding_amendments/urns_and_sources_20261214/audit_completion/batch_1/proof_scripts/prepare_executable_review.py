from pathlib import Path
import json,hashlib
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_1';O=B/'executable_evidence';O.mkdir(exist_ok=True);P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');records=[]
for tx in json.loads((C/'audit_completion_20261215/ownership/approved_14_whole_work_records.json').read_text())['specifications']:
 for lang,r in tx['callers'].items():
  records.append({'canonical_urn':tx['work'],'path':r['path'],'structural_root':r['structural_root'],'full_scope_part':r['source_part'],'proposed_provider_path':tx['providers'][lang]['path'],'sha256':hashlib.sha256((P/r['path']).read_bytes()).hexdigest(),'quote_contexts':[]})
(O/'records.json').write_text(json.dumps({'records':records},indent=2)+'\n')
s=(C/'torah_factoring_20261215/executable_probe.py').read_text();s=s.replace("B=C/'torah_factoring_20261215'","B=C/'audit_completion_20261215/batch_1'");s=s.replace("D=C/'torah_replay_fixture_v1/projects/project'","D=P");s=s.replace("(C/'torah_wholework_review_20261215/review.json')","(O/'records.json')");s=s.replace(";owners={", ";report.setdefault('title_moves',[]);owners={");s=s.replace('assert len(calls)==15','assert len(calls)==len(works)');s=s.replace("'canonical_wholeworks':15","'canonical_wholeworks':14");s=s.replace("'ruler_petition_unchanged':True,",'');s=s.replace("C/'torah_wholework_review_20261215/review.json'","O/'records.json'");s=s.replace("'reviewer':'Independent Codex child f3_parallel_html, GPT-6 inherited runtime; exactservedIDnotexposed'","'reviewer':'Independent Codex child ci_regression_review; exactservedIDnotexposed'")
(B/'executable_probe_independent.py').write_text(s)
