from pathlib import Path
import json,sqlite3,hashlib
from lxml import etree as E
from opensiddur.importer.util.validation import validate
from opensiddur.importer.util.divine_names import check
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.common.urn_registry import main as registry
from opensiddur.common.validate_names import main as names
from opensiddur.exporter.validate_features import main as features
from opensiddur.exporter.validate_urn_references import main as references
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/roles';D=B/'restoration_final_checks_v2';D.mkdir(exist_ok=True);P=B/'restoration_validation_v2';R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');dbfile=D/'reference.db';candidate=B/'restoration_candidate_v2';rows=json.loads((candidate/'report.json').read_text())['all_project_postimages'];owners=sorted({Path(p).parent.name for p in rows});reg=D/'registry';reg.mkdir(exist_ok=True)
for p in(R/'specs/urn_registry').iterdir():
 if p.is_file():
  q=reg/p.name
  if not q.exists():q.symlink_to(candidate/'registry/instruction.jsonl'if p.name=='instruction.jsonl'else p)
with sqlite3.connect(C/'audit_completion_20261215/main_sync_compatibility/final_checks/reference.db')as a,sqlite3.connect(dbfile)as b:a.backup(b)
with ReferenceDatabase(dbfile)as db:
 for path in sorted(rows,key=lambda p:not(Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project')/p).exists()):db.sync_file(Path(path).name,Path(path).parent.name,P/'project')
results=[]
for relative in rows:
 path=P/'project'/relative;valid,errors=validate(path);assert valid,(relative,errors);findings=check(E.parse(str(path)).getroot(),project=path.parent.name);assert not findings,(relative,findings);results.append({'path':relative,'schema':valid,'name_findings':len(findings),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
result={'documents':results,'references':references([*owners,'--project-directory',str(P/'project'),'--reference-db',str(dbfile)]),'registry':registry(['--check','--registry',str(reg),'--project-directory',str(P/'project'),'--reference-db',str(dbfile)]),'names':names([*owners,'--project-directory',str(P/'project'),'--settings-directory',str(P/'settings'),'--check']),'features':features([*owners,'--project-directory',str(P/'project')])};result['status']='PASS'if all(result[k]==0 for k in ['references','registry','names','features'])else'FAIL';(D/'report.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k!='documents'})
