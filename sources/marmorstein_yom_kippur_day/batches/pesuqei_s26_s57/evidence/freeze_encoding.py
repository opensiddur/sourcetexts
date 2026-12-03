from pathlib import Path
from hashlib import sha256
import json,shutil
b=Path(__file__).parent;p=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
d=lambda f:sha256(f.read_bytes()).hexdigest()
r=json.loads((b/'candidate_recipe.json').read_text());r['units']=json.loads((b/'adjudication/resolved.json').read_text())['units'];r['resolved_sha256']=d(b/'adjudication/resolved.json');(b/'encoding_recipe.pending.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
reg=b/'registry';shutil.copytree(p/'specs/urn_registry',reg,dirs_exist_ok=True)
with (reg/'siddur.jsonl').open('a') as f:f.write((b/'registry_additions.jsonl').read_text())
files=list((b/'staged/project').glob('*/*.xml'))+list((b/'staged/settings').glob('*/*.yaml'))+[b/'encoding_recipe.pending.json',b/'adjudication/resolved.json',b/'adjudication/report.json',b/'registry_additions.jsonl',b/'fine_marks_26_40.json',b/'fine_marks_42_52_astra.json']
(b/'encoding_freeze.json').write_text(json.dumps({'scope':[26,57],'source_status':'two scan46 mark classifications pending; not source acceptance','files':{str(f):d(f) for f in files}},indent=2)+'\n')
print(len(files),'frozen,',len(list((b/'staged/project').glob('*/*.xml'))),'XML')
