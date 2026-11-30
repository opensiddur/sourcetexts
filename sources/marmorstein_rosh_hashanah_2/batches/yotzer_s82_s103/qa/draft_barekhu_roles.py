"""Documentary role labels in the two source leaves, kept distinct if language differs."""
import json
from pathlib import Path
from opensiddur.importer.marmorstein_rosh_hashanah_2 import PROJECTS
from opensiddur.importer.marmorstein_rosh_hashanah_2.morning_witnesses import witness_document
from opensiddur.importer.scan.authoring import write_documents
from opensiddur.importer.util.validation import validate
r=Path('/tmp/day2-yotzer-review')
raw=json.loads((r/'draft_start_recipe.json').read_text())
pages={x['scan']:x for x in json.loads((r/'primary-82-83.json').read_text())['pages']}
units={u['stem']:u for u in raw['units']}
def role(n,i,which,lang=None):
 b=pages[n]['blocks'][i]
 assert b['kind']=='speaker'
 return {'label':b['text'],'role':which,'language':lang or b['language']}
k=units['morning_kaddish']['languages']
k['he'][0]['speaker']=role(82,4,'reader')
b=units['morning_barekhu']['languages']
b['he'][0]['speaker']=role(82,8,'reader','yi')
b['he'][1]['speaker']={'abbr':'קו׳ח','expan':'קהל וחזן'}
b['he'][2]['speaker']=role(82,13,'congregation','yi')
for i,(pos,which) in enumerate([(6,'reader'),(8,'congregation'),(10,'congregation')]):
 b['en'][i]['speaker']=role(83,pos,which)
docs=[(r/'draft_roles'/PROJECTS[l]/(s+'.xml'),witness_document(units[s],l))
 for s in ('morning_barekhu','morning_kaddish') for l in PROJECTS]
for path in write_documents(docs,validator=validate):print(path)
(r/'draft_barekhu_roles_recipe.json').write_text(json.dumps({
 'status':'draft_exact_labels_pending_independent_order_audit',
 'units':[units[x] for x in ('morning_barekhu','morning_kaddish')],
 'notes':['Sequence of source parts follows established first-day correspondence boundaries. The side-column passage is a congregational response, not a second new canonical prayer.',
          'The volume-two German labels and the scan 82 abbreviation follow its own image readings. English prints Congregation rather than the Hebrew combined role. Preserve both as printed and test role display.',
          'Quorum selection belongs to the structural occurrence and should keep the supporting Kaddish quotes, call and response together when a minyan is present.']
},indent=2,ensure_ascii=False)+'\n')
