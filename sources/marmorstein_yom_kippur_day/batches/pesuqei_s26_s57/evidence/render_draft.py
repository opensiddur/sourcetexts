from pathlib import Path
import json,shutil
from lxml import etree as E
from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import edition_contexts,service_document,append_sequence,source_witness
from opensiddur.importer.marmorstein_yom_kippur_day.morning import literal_witness
from opensiddur.importer.marmorstein_yom_kippur_eve.build import normalize_document_names
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS
from opensiddur.importer.scan.authoring import apply_corrections,write_documents
from opensiddur.importer.util.validation import validate
b=Path(__file__).parent
p=b/'staged/project'
if not p.exists():shutil.copytree('/tmp/yk-day/staged',b/'staged')
r=json.loads((b/'candidate_recipe.json').read_text());r['units']=json.loads((b/'adjudication/resolved.json').read_text())['units'];
for u in r['units']:
 if u['stem']=='az_yashir':
  for index,segment in enumerate(u['languages']['he'],1):segment['paragraph']=index
r=edition_contexts(r)
d=[]
for u in r['units']:
 for lang in u['languages']:d.append((p/PROJECTS[lang]/(u['stem']+'.xml'),source_witness(u,lang)))
apply_corrections({str(path.relative_to(p)):root for path,root in d},r['corrections'])
for lang in PROJECTS:
 d.append((p/PROJECTS[lang]/'pesuqei_service.xml',service_document(r,lang)))
 path=p/PROJECTS[lang]/'morning_prayers_service.xml'
 baseline=Path('/tmp/yk-day/staged/project')/PROJECTS[lang]/path.name
 d.append((path,append_sequence(E.parse(str(baseline)).getroot(),lang)))
for path in write_documents(normalize_document_names(d),validator=validate):print(path.name)
