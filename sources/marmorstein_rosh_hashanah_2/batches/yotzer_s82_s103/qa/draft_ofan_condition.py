"""Preflight the Ofan's English-only Shabbat variant, without adding Hebrew."""
from copy import deepcopy
import json,re
from pathlib import Path
from opensiddur.importer.marmorstein_rosh_hashanah_2 import PROJECTS
from opensiddur.importer.marmorstein_rosh_hashanah_2.morning_witnesses import witness_document
from opensiddur.importer.scan.authoring import write_documents
from opensiddur.importer.util.validation import validate
r=Path('/tmp/day2-yotzer-review')
u=next(u for u in json.loads((r/'draft_poems_recipe.json').read_text())['units'] if u['stem']=='khevodo_ihel')
old=list(u['languages']['en'])
i=next(i for i,p in enumerate(old) if p['corresp'].endswith('/5'))
base=old[i]
source=base['fragments'][0]['text']
m=re.fullmatch(r'(.+) (Heed the sound .+?) (\(heed the memory .+?\)) (O King\..+)',source)
assert m,m
fall,weekday,shabbat,end=m.groups()
pieces=[]
for idx,(word,setting) in enumerate([(fall,None),(weekday,False),(shabbat,True),(end,None)]):
 part=deepcopy(base) if idx==0 else {'paragraph':base['paragraph'],'fragments':[deepcopy(base['fragments'][0])]}
 part['fragments'][0]['text']=word
 if idx!=0:part['fragments'][0]['page_start']=False
 if setting is not None:part['conditions']=[{'type':'opensiddur:holiday-aggregate','features':{'shabbat':setting}}]
 if idx==2:part['marked']=True
 pieces.append(part)
assert ' '.join(p['fragments'][0]['text'] for p in pieces)==source
# In an undecided rendering the word separator belongs after the
# closing bracket, not inside the marked source alternate.
u['join_source_fragments']=True
pieces[-1]['fragments'][0]['text']=' '+pieces[-1]['fragments'][0]['text']
u['languages']['en'][i:i+1]=pieces
for path in write_documents([(r/'draft_condition'/PROJECTS['en']/'khevodo_ihel.xml',witness_document(u,'en'))],validator=validate):print(path)
(r/'draft_ofan_condition_recipe.json').write_text(json.dumps({
 'status':'prospective_source_variant_pending_independent_order_and_settings_audit',
 'unit':u,'evidence':'Same wording is explicit alternate in this facing English print and in the accepted first-day witness. The Hebrew has no separate alternate line. Only split the English paragraph; do not invent a Hebrew alternative.',
},ensure_ascii=False,indent=2)+'\n')
