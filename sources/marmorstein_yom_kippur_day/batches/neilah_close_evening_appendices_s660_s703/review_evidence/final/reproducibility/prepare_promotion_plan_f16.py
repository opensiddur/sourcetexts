from pathlib import Path
import hashlib,json,subprocess
B=Path('/tmp/yk-day/next_s660');F=B/'final_presentation_v16';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rows=[]
assert not subprocess.check_output(['git','status','--porcelain'],cwd=P,text=True).strip(),'Companion project worktree changed before promotion'
for group in ['project','settings']:
 for name in ['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en','machzor_expanded-opensiddur-he']:
  source=F/group/name;dest=P/group/name
  if not source.exists():continue
  src={p.relative_to(source):p for p in source.rglob('*')if p.is_file()};old={p.relative_to(dest):p for p in dest.rglob('*')if p.is_file()}
  for k in sorted(set(src)|set(old)):
   before=sha(old[k])if k in old else None;after=sha(src[k])if k in src else None
   if before!=after:rows.append({'path':str(Path(group)/name/k),'before':before,'after':after,'operation':'delete'if after is None else 'add'if before is None else'update'})
out={'status':'PLAN_ONLY_NOT_PROMOTED_OR_ACCEPTED','files':rows,'counts':{op:sum(r['operation']==op for r in rows)for op in ['add','update','delete']},'unrelated_projects_untouched':True}
(B/'project_promotion_plan.json').write_text(json.dumps(out,indent=2)+'\n');print(out['counts']);print('Deletes:',[r['path']for r in rows if r['operation']=='delete'])
