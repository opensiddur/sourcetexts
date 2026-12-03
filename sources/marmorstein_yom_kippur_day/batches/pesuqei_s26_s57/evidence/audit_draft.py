from pathlib import Path
from collections import defaultdict
import json
from lxml import etree as E
from opensiddur.importer.marmorstein_yom_kippur_day.morning import literal_witness,T
r=Path('/tmp/yk-day');b=r/'pesuqei_s26_s57';read=json.loads((b/'primary.json').read_text(encoding='utf-8'));out=b/'draft_xml';out.mkdir(exist_ok=True);allmaps={l:defaultdict(list) for l in ('he','en')}
for p in (r/'staged/project').glob('*/*.xml'):
 lang=E.parse(str(p)).getroot().get('{http://www.w3.org/XML/1998/namespace}lang')
 for n in E.parse(str(p)).xpath('//*[@corresp]'):
  for u in n.get('corresp').split():allmaps[lang][u].append('accepted/'+p.name)
for unit in read['units']:
 for lang in unit['languages']:
  root=literal_witness(unit,lang);p=out/(lang+'-'+unit['stem']+'.xml');p.write_bytes(E.tostring(root,encoding='UTF-8',pretty_print=True))
  for n in root.iter():
   for u in n.get('corresp','').split():allmaps[lang][u].append('new/'+unit['stem'])
d={l:{u:ps for u,ps in m.items() if len(ps)>1} for l,m in allmaps.items()};(b/'duplicate_audit.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(d,ensure_ascii=False,indent=2))
