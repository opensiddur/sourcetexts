"""Publish only after final source/artifact gates and exact promotion have passed."""
from pathlib import Path
import subprocess,json,hashlib,datetime
B=Path('/tmp/yk-day/next_s660');R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');branch='feat/marmorstein-yom-kippur-day'
def git(repo,*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
def run(repo,*args):subprocess.run(['git',*args],cwd=repo,check=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
gate=json.loads((B/'all_acceptance_gates_passed.json').read_text());assert gate['status']=='ALL_ACCEPTANCE_GATES_PASSED'and gate['accepted_prefix']==703
accept=S/'sources/marmorstein_yom_kippur_day/batches/neilah_close_evening_appendices_s660_s703/acceptance.json';a=json.loads(accept.read_text());assert a['status']=='accepted'and a['final_gate_sha256']==sha(B/'all_acceptance_gates_passed.json');assert json.loads((S/'sources/marmorstein_yom_kippur_day/progress.json').read_text())['accepted_scans']==list(range(1,704))
for repo in [R,S,P]:assert git(repo,'branch','--show-current')==branch
plan=json.loads((B/'project_promotion_plan.json').read_text())
for v in plan['files']:assert (sha(P/v['path'])if(P/v['path']).exists()else None)==v['after'],v['path']
for v in json.loads((B/'current_approved_code_amendments.json').read_text())['files']:assert sha(R/v['path'])==v['candidate_sha256']
scopes=[(R,['opensiddur','specs'],'Complete Yom Kippur daytime digitization and shared scan safeguards'),(S,['sources/marmorstein_yom_kippur_day'],'Accept Yom Kippur daytime final scans and review amendments'),(P,['project/prayerbook_for_the_day_of_atonement-heidenheim-1965-he','project/prayerbook_for_the_day_of_atonement-marmorstein-1965-en','project/machzor_expanded-opensiddur-he','settings/prayerbook_for_the_day_of_atonement-heidenheim-1965-he','settings/prayerbook_for_the_day_of_atonement-marmorstein-1965-en','settings/machzor_expanded-opensiddur-he'],'Complete Yom Kippur daytime projects and expanded closing module')]
rows=[]
for repo,paths,message in scopes:
 assert not git(repo,'diff','--cached','--name-only'),'Unexpected preexisting staging: '+str(repo)
 valid_paths=[q for q in paths if (repo/q).exists() or git(repo,'ls-files','--',q)];assert valid_paths
 run(repo,'add','--',*valid_paths)
 staged=git(repo,'diff','--cached','--name-only').splitlines();assert staged
 if repo==R:assert all(p.startswith(('opensiddur/','specs/'))for p in staged),staged
 else:assert all(any(p==q or p.startswith(q+'/')for q in paths)for p in staged)
 run(repo,'commit','-m',message)
 rows.append({'repo':str(repo),'commit':git(repo,'rev-parse','HEAD'),'files':len(staged)})
receipt={'status':'COMMITTED_ALL_THREE_PUSH_PENDING','rows':rows,'accepted_source_sha256':sha(accept),'gate_sha256':sha(B/'all_acceptance_gates_passed.json'),'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(B/'delivery.json').write_text(json.dumps(receipt,indent=2)+'\n')
for row in rows:
 repo=Path(row['repo']);run(repo,'push','origin','HEAD:'+branch);remote=git(repo,'ls-remote','origin','refs/heads/'+branch).split()[0];assert remote==row['commit'];row['remote_head_verified']=remote;(B/'delivery.json').write_text(json.dumps(receipt,indent=2)+'\n')
receipt['status']='COMMITTED_PUSHED_AND_REMOTE_VERIFIED_ALL_THREE';receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(B/'delivery.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt['status'])
