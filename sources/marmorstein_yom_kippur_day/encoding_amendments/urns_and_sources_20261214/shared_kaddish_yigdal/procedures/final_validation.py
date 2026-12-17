from pathlib import Path
import json,sqlite3,collections,hashlib
from lxml import etree as E
from opensiddur.importer.util.divine_names import check
from opensiddur.importer.util.validation import validate
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.validate_urn_references import main as references
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');D=C/'kaddish_yigdal_final_checks_v1';D.mkdir(exist_ok=True);P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');report=json.loads((C/'yigdal_stage_v1/report.json').read_text());paths=[Path(x['path']).relative_to('project')for x in report['project_files']]+[Path('machzor_expanded-opensiddur-he/kaddish_titqabbal.xml')];owners=sorted({p.parent.name for p in paths});dbpath=D/'reference.db'
with sqlite3.connect(C/'title_final_project_checks/database/reference.db')as a,sqlite3.connect(dbpath)as b:a.backup(b)
with ReferenceDatabase(dbpath)as db:
 for path in paths:db.sync_file(path.name,path.parent.name,P)
result=references(owners+['--project-directory',str(P),'--reference-db',str(dbpath)]);assert result==0
counts=collections.Counter();failures=[];scanned=0
for owner in ['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en','machzor_expanded-opensiddur-he']:
 for path in sorted((P/owner).glob('*.xml')):
  scanned+=1;findings=check(E.parse(str(path)).getroot(),project=owner);counts.update(f.kind for f in findings)
  if findings:failures.append({'path':str(path.relative_to(P)),'findings':[f.__dict__ for f in findings]})
schema=[]
for path in paths:
 valid,errors=validate(P/path);assert valid,(path,errors);schema.append({'path':str(path),'sha256':hashlib.sha256((P/path).read_bytes()).hexdigest(),'valid':valid})
out={'status':'PASS'if not failures else'FAIL','reference_validation_exit_code':result,'changed_schema_validated':schema,'scanned_files':scanned,'finding_counts':dict(counts),'files_with_findings':failures,'limits':'3031ownedcurrentfilescheckedwithsharedchecker;notfullsemanticcompletenessclaimforunrelatedprojects.'};(D/'report.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in out.items()if k not in ['files_with_findings','changed_schema_validated']})
