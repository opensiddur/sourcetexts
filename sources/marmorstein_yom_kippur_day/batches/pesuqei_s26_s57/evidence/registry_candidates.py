from pathlib import Path
from lxml import etree as E
import json
b=Path(__file__).parent
reg=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master/specs/urn_registry')
known={json.loads(l)['urn'] for p in reg.glob('*.jsonl') for l in p.read_text().splitlines() if l.strip()}
root='urn:x-opensiddur:text:siddur:yom_kippur/daytime'
new=set()
for p in (b/'staged/project').glob('*/*.xml'):
 for n in E.parse(str(p)).xpath('//*[@corresp]'):
  for u in n.get('corresp').split():
   if u not in known and ':bible:' not in u:
    if not u.startswith(root+'/'):raise ValueError(('unregistered canonical',u,p))
    new.add(u)
for u in list(new):
 parent=u.rsplit('/',1)[0]
 while parent not in known|new:
  new.add(parent);parent=parent.rsplit('/',1)[0]
records=[{'urn':u,'status':'context','parent':u.rsplit('/',1)[0],'label_en':'Daytime Pesuqei documentary occurrence','note':'Edition structural or quotation alignment scope; canonical prayer and Scripture identities are reused separately.'} for u in sorted(new)]
(b/'registry_additions.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
print(len(records))
