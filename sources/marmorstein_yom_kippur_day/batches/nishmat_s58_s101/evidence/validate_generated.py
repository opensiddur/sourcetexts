from pathlib import Path
from lxml import etree as E
from hashlib import sha256
import json
from opensiddur.importer.util.validation import validate
b=Path(__file__).parent;p=b/'staged/project';old=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project')
checked=[];unchanged=[];fail=[]
for f in sorted(p.glob('*/*.xml')):
 baseline=old/f.relative_to(p)
 if baseline.exists() and baseline.read_bytes()==f.read_bytes():unchanged.append(str(f.relative_to(p)));continue
 ok,err=validate(f.read_text(encoding='utf-8'));checked.append({'file':str(f.relative_to(p)),'sha256':sha256(f.read_bytes()).hexdigest(),'passed':ok})
 if not ok:fail.append({'file':str(f),'errors':err});print(str(f),err,flush=True)
(b/'schema_validation.json').write_text(json.dumps({'status':'passed' if not fail else 'failed','checked':checked,'unchanged_previously_accepted':unchanged,'failures':fail,'scope':'Current provisional source9; final guarded generation still required.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(len(checked),'validated',len(unchanged),'unchanged',len(fail),'failures',flush=True)
raise SystemExit(bool(fail))
