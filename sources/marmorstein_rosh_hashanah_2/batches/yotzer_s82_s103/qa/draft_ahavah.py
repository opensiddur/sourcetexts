from pathlib import Path
import json
from opensiddur.importer.marmorstein_rosh_hashanah_2 import PROJECTS
from opensiddur.importer.marmorstein_rosh_hashanah_2.morning_witnesses import witness_document
from opensiddur.importer.scan.authoring import write_documents
from opensiddur.importer.util.validation import validate
r=Path('/tmp/day2-yotzer-review')
p=json.loads((r/'primary-94-95.json').read_text())['pages']
urn='urn:x-opensiddur:text:prayer:ahavah_rabbah'
unit={'stem':'ahavah_rabbah','urn':urn,'title':{'he':'אַהֲבָה רַבָּה','en':'Ahavah Rabbah'},'languages':{}}
for lang, page, boundary in zip(('he','en'),p,('וַהֲבִיאֵֽנוּ','Bring us in peace'),strict=True):
 t=page['blocks'][1]['text']
 i=t.index(boundary)
 assert i>0 and t[i-1]==' '
 unit['languages'][lang]=[
  dict(paragraph=1,reference_unit='prayer-part',corresp=urn+'/'+part,
       fragments=[dict(scan=f's{page["scan"]}',printed_page='40',page_start=(j==0),text=words)])
  for j,(part,words) in enumerate([('ahavah',t[:i-1]),('vahavienu',t[i:])])]
(r/'draft_ahavah_recipe.json').write_text(json.dumps(unit,ensure_ascii=False,indent=2)+'\n')
docs=[(r/'draft'/PROJECTS[lang]/'ahavah_rabbah.xml',witness_document(unit,lang)) for lang in unit['languages']]
for path in write_documents(docs,validator=validate):print(path)
